from __future__ import annotations

from datetime import date
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

BASE_URL = "https://sudeene09.github.io"
EXPECTED_SITEMAP_URL = f"{BASE_URL}/sitemap.xml"
EXPECTED_AUTHOR_ID = "B0HR76L39F"
SKIP_DIRS = {".git", ".github", "node_modules", "scripts", "__pycache__"}


class SEOHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_text: list[str] = []
        self.h1_text: list[list[str]] = []
        self.meta: list[tuple[str, str]] = []
        self.canonicals = 0
        self.images: list[tuple[str, str | None]] = []
        self._in_title = False
        self._in_h1 = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {key.lower(): value for key, value in attrs}
        tag = tag.lower()
        if tag == "title":
            self._in_title = True
        elif tag == "h1":
            self._in_h1 = True
            self.h1_text.append([])
        elif tag == "meta":
            self.meta.append((attributes.get("name", "") or "", attributes.get("content", "") or ""))
        elif tag == "link":
            rel = (attributes.get("rel", "") or "").lower().split()
            if "canonical" in rel:
                href = (attributes.get("href", "") or "").strip()
                if href:
                    self.canonicals += 1
        elif tag == "img":
            self.images.append((attributes.get("src", "") or "<unknown src>", attributes.get("alt")))

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self._in_title = False
        elif tag.lower() == "h1":
            self._in_h1 = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_text.append(data)
        if self._in_h1 and self.h1_text:
            self.h1_text[-1].append(data)


def audit_robots(root: Path, errors: list[str]) -> None:
    path = root / "robots.txt"
    if not path.is_file():
        errors.append("Missing required file: robots.txt")
        return

    text = path.read_text(encoding="utf-8")
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]

    has_user_agent = any(line.lower().startswith("user-agent:") for line in lines)
    has_rule = any(line.lower().startswith(("allow:", "disallow:")) for line in lines)
    sitemap_lines = [line for line in lines if line.lower().startswith("sitemap:")]

    if not has_user_agent:
        errors.append("robots.txt is missing a User-agent directive.")
    if not has_rule:
        errors.append("robots.txt is missing an Allow or Disallow directive.")
    if not any(EXPECTED_SITEMAP_URL in line for line in sitemap_lines):
        errors.append(f"robots.txt must declare Sitemap: {EXPECTED_SITEMAP_URL}")


def audit_sitemap(root: Path, errors: list[str]) -> None:
    path = root / "sitemap.xml"
    if not path.is_file():
        errors.append("Missing required file: sitemap.xml")
        return

    raw = path.read_text(encoding="utf-8")
    if raw.lstrip() != raw:
        errors.append("sitemap.xml has leading whitespace before XML declaration.")

    try:
        tree_root = ET.fromstring(raw)
    except ET.ParseError as exc:
        errors.append(f"sitemap.xml is not valid XML: {exc}")
        return

    local_name = tree_root.tag.split("}", 1)[-1]
    if local_name != "urlset":
        errors.append(f"sitemap.xml root element must be 'urlset', found '{local_name}'.")
        return

    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = tree_root.findall("sm:url", ns)
    if not urls:
        errors.append("sitemap.xml contains no <url> entries.")
        return

    expected_host = urlparse(BASE_URL).netloc
    for url_el in urls:
        loc_el = url_el.find("sm:loc", ns)
        if loc_el is None or not (loc_el.text and loc_el.text.strip()):
            errors.append("sitemap.xml has a <url> entry missing <loc>.")
            continue

        loc = loc_el.text.strip()
        parsed = urlparse(loc)
        if parsed.scheme != "https" or parsed.netloc != expected_host:
            errors.append(f"sitemap.xml <loc> must use {BASE_URL}: found '{loc}'")

        lastmod_el = url_el.find("sm:lastmod", ns)
        if lastmod_el is not None and lastmod_el.text:
            lastmod_val = lastmod_el.text.strip()
            try:
                date.fromisoformat(lastmod_val)
            except ValueError:
                errors.append(f"sitemap.xml <lastmod> is not YYYY-MM-DD: '{lastmod_val}'")


def audit_llms(root: Path, errors: list[str]) -> None:
    path = root / "llms.txt"
    if not path.is_file():
        errors.append("Missing required file: llms.txt")
        return

    text = path.read_text(encoding="utf-8").strip()
    if not text:
        errors.append("llms.txt is empty.")
        return

    lines = text.splitlines()
    if not lines[0].startswith("# "):
        errors.append("llms.txt should start with a top-level '# ' title.")
    if not any(line.lstrip().startswith("> ") for line in lines[1:6]):
        errors.append("llms.txt is missing a '> ' summary blockquote near the top.")
    if BASE_URL not in text:
        errors.append(f"llms.txt does not reference {BASE_URL}.")
    if EXPECTED_AUTHOR_ID not in text:
        errors.append(f"llms.txt does not reference Amazon Author ID {EXPECTED_AUTHOR_ID}.")


def iter_html_files(root: Path) -> list[Path]:
    html_files: list[Path] = []
    for path in root.rglob("*.html"):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.read_text(encoding="utf-8").lstrip().startswith("google-site-verification:"):
            continue
        html_files.append(path)
    return sorted(html_files)


def audit_html_files(root: Path, errors: list[str]) -> None:
    html_files = iter_html_files(root)
    if not html_files:
        errors.append("No HTML files found to audit.")
        return

    for html_path in html_files:
        rel = html_path.relative_to(root).as_posix()
        parser = SEOHTMLParser()
        parser.feed(html_path.read_text(encoding="utf-8"))

        if not "".join(parser.title_text).strip():
            errors.append(f"{rel}: missing or empty <title> tag.")

        if not any(name.lower() == "description" and content.strip() for name, content in parser.meta):
            errors.append(f'{rel}: missing or empty <meta name="description">.')

        if len(parser.h1_text) == 0:
            errors.append(f"{rel}: missing <h1> heading.")
        elif len(parser.h1_text) > 1:
            errors.append(f"{rel}: found {len(parser.h1_text)} <h1> tags; expected 1.")

        if parser.canonicals == 0:
            errors.append(f"{rel}: missing canonical <link rel=\"canonical\">.")

        for src, alt in parser.images:
            if alt is None or not alt.strip():
                errors.append(f"{rel}: image '{src.strip()}' is missing non-empty alt text.")


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    errors: list[str] = []

    audit_robots(repo_root, errors)
    audit_sitemap(repo_root, errors)
    audit_llms(repo_root, errors)
    audit_html_files(repo_root, errors)

    if errors:
        print("SEO audit failed:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print("SEO audit passed: crawler files and HTML pages are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
