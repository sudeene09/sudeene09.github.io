import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
with (ROOT / "Books.json").open(encoding="utf-8") as source:
    catalog = json.load(source)

author_name = catalog["author_name"]
author_store_url = catalog["author_store_url"]
site_title = catalog["site_title"]
site_description = catalog["site_description"]
site_url = catalog["site_url"].rstrip("/") + "/"
books = catalog["books"]


def esc(value):
    return html.escape(str(value), quote=True)


cards = []
all_faqs = []
item_list = []

for position, book in enumerate(books, start=1):
    title = esc(book["title"])
    subtitle = esc(book["subtitle"])
    genre = esc(book["genre"])
    audience = esc(book["target_audience"])
    summary = esc(book["summary"])
    asin = esc(book["asin"])
    amazon_url = esc(book["amazon_url"])
    image_url = esc(site_url + book["image_url"])
    image_path = esc(book["image_url"])

    tags = "".join(
        f'<span class="tag">{esc(keyword)}</span>'
        for keyword in book["keywords"]
    )
    faq_items = "".join(
        (
            '<div class="faq-item">'
            f'<h3>{esc(faq["question"])}</h3>'
            f'<p>{esc(faq["answer"])}</p>'
            "</div>"
        )
        for faq in book["faq"]
    )

    width, height = (1024, 765) if asin == "B0HQ2F1BTF" else (1824, 2336)
    loading = "eager" if position == 1 else "lazy"
    cards.append(
        f"""
    <article class="book-card" itemscope itemtype="https://schema.org/Book">
      <div class="cover">
        <img src="{image_path}" alt="{title} book cover"
             width="{width}" height="{height}" loading="{loading}"
             decoding="async" itemprop="image">
      </div>
      <div class="book-details">
        <p class="book-number">Book {position}</p>
        <h2 itemprop="name">{title}</h2>
        <p class="subtitle" itemprop="description">{subtitle}</p>
        <p class="meta"><strong>Category:</strong> {genre}<br><strong>Best for:</strong> {audience}</p>
        <p itemprop="abstract">{summary}</p>
        <div class="tags" aria-label="Topics">{tags}</div>
        <div class="faq-list">{faq_items}</div>
        <a class="btn" href="{amazon_url}" target="_blank" rel="noopener sponsored"
           itemprop="url" aria-label="View {title} on Amazon">View on Amazon <span aria-hidden="true">&rarr;</span></a>
        <meta itemprop="identifier" content="{asin}">
      </div>
    </article>
"""
    )

    item_list.append(
        {
            "@type": "ListItem",
            "position": position,
            "item": {
                "@type": "Book",
                "name": book["title"],
                "author": {
                    "@type": "Person",
                    "name": author_name,
                    "url": author_store_url,
                },
                "genre": book["genre"],
                "description": book["summary"],
                "image": site_url + book["image_url"],
                "url": book["amazon_url"],
                "identifier": book["asin"],
                "keywords": ", ".join(book["keywords"]),
            },
        }
    )

    for faq in book["faq"]:
        all_faqs.append(
            {
                "@type": "Question",
                "name": faq["question"],
                "acceptedAnswer": {"@type": "Answer", "text": faq["answer"]},
            }
        )

structured_data = [
    {
        "@context": "https://schema.org",
        "@type": "Person",
        "@id": site_url + "#author",
        "name": author_name,
        "url": site_url,
        "sameAs": [author_store_url],
    },
    {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": site_url + "#website",
        "url": site_url,
        "name": site_title,
        "description": site_description,
        "inLanguage": "en",
        "publisher": {"@id": site_url + "#author"},
    },
    {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "Theo Sudeene KDP Book Catalog",
        "itemListElement": item_list,
    },
    {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": all_faqs},
]

index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(site_title)}</title>
  <meta name="description" content="{esc(site_description)}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="canonical" href="{esc(site_url)}">
  <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='12' fill='%2326334d'/%3E%3Ctext x='32' y='44' text-anchor='middle' font-size='38' font-family='Arial' font-weight='700' fill='%23f59e0b'%3ETS%3C/text%3E%3C/svg%3E">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="en_US">
  <meta property="og:title" content="{esc(site_title)}">
  <meta property="og:description" content="{esc(site_description)}">
  <meta property="og:url" content="{esc(site_url)}">
  <meta property="og:image" content="{esc(site_url + books[0]["image_url"])}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(site_title)}">
  <meta name="twitter:description" content="{esc(site_description)}">
  <meta name="twitter:image" content="{esc(site_url + books[0]["image_url"])}">
  <script type="application/ld+json">{json.dumps(structured_data, ensure_ascii=False)}</script>
  <style>
    :root {{
      --ink: #172033; --muted: #5d6678; --paper: #f6f7fb;
      --card: #ffffff; --line: #e4e7ef; --accent: #f59e0b; --navy: #26344d;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; background: var(--paper); color: var(--ink);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.65;
    }}
    .container {{ max-width: 980px; margin: 0 auto; padding: 48px 20px 72px; }}
    header {{ text-align: center; max-width: 760px; margin: 0 auto 38px; }}
    h1 {{ margin: 0 0 10px; font-size: clamp(2rem, 5vw, 3.25rem); line-height: 1.12; letter-spacing: -0.04em; }}
    header p {{ color: var(--muted); font-size: 1.08rem; }}
    .author-link {{ display: inline-block; margin-top: 8px; }}
    .btn-secondary {{
      display: inline-block; color: #fff; background: var(--navy); text-decoration: none;
      font-weight: 700; padding: 11px 18px; border-radius: 8px;
    }}
    .book-card {{
      display: grid; grid-template-columns: minmax(220px, 310px) 1fr; gap: 34px;
      background: var(--card); border: 1px solid var(--line); border-radius: 16px;
      padding: 28px; margin-bottom: 28px; box-shadow: 0 8px 28px rgba(27, 39, 64, 0.07);
    }}
    .cover {{ display: flex; align-items: center; }}
    .cover img {{ width: 100%; height: auto; max-height: 430px; object-fit: contain; border-radius: 8px; }}
    .book-details {{ min-width: 0; }}
    .book-number {{ color: #a16207; font-size: 0.82rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.12em; margin: 0 0 4px; }}
    h2 {{ margin: 0; font-size: clamp(1.55rem, 3vw, 2.15rem); line-height: 1.2; letter-spacing: -0.025em; }}
    .subtitle {{ color: var(--muted); margin: 8px 0 16px; font-weight: 600; }}
    .meta {{ font-size: 0.94rem; }}
    .tags {{ margin: 14px 0 18px; }}
    .tag {{ display: inline-block; margin: 0 6px 6px 0; padding: 4px 9px; border-radius: 999px; background: #eef2ff; color: #3730a3; font-size: 0.78rem; }}
    .faq-list {{ display: grid; gap: 8px; margin: 18px 0; }}
    .faq-item {{ background: #f4f6f9; border-radius: 8px; padding: 12px 14px; }}
    .faq-item h3 {{ margin: 0 0 2px; font-size: 0.95rem; }}
    .faq-item p {{ margin: 0; color: var(--muted); font-size: 0.92rem; }}
    .btn {{ display: inline-block; margin-top: 4px; padding: 11px 17px; border-radius: 8px; background: var(--accent); color: #1f2937; text-decoration: none; font-weight: 800; }}
    .btn:hover, .btn-secondary:hover {{ filter: brightness(0.96); }}
    .btn:focus-visible, .btn-secondary:focus-visible, a:focus-visible {{ outline: 3px solid #2563eb; outline-offset: 3px; }}
    footer {{ text-align: center; color: var(--muted); font-size: 0.88rem; }}
    @media (max-width: 720px) {{
      .container {{ padding-top: 32px; }}
      .book-card {{ grid-template-columns: 1fr; gap: 20px; padding: 20px; }}
      .cover {{ max-width: 340px; width: 100%; margin: 0 auto; }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <h1>{esc(site_title)}</h1>
      <p>{esc(site_description)}</p>
      <p class="author-link"><a class="btn-secondary" href="{esc(author_store_url)}" target="_blank" rel="noopener">Visit Theo Sudeene's Amazon Author Store &rarr;</a></p>
    </header>
    <main>
{"".join(cards)}
    </main>
    <footer><p>&copy; Theo Sudeene. Published by Amazon KDP.</p></footer>
  </div>
</body>
</html>
"""

(ROOT / "index.html").write_text(index_html, encoding="utf-8")

sitemap_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{esc(site_url)}</loc>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
"""
(ROOT / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")

robots_txt = f"""User-agent: *
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

Sitemap: {site_url}sitemap.xml
"""
(ROOT / "robots.txt").write_text(robots_txt, encoding="utf-8")

llms_lines = [
    f"# {site_title}",
    f"> {site_description}",
    f"Author: {author_name}",
    f"Amazon Author Store: {author_store_url}",
    f"Catalog URL: {site_url}",
    "",
]
for book in books:
    llms_lines.extend(
        [
            f"## {book['title']}: {book['subtitle']}",
            f"- ASIN: {book['asin']}",
            f"- Amazon Link: {book['amazon_url']}",
            f"- Genre: {book['genre']}",
            f"- Target Audience: {book['target_audience']}",
            f"- Summary: {book['summary']}",
            f"- Topics: {', '.join(book['keywords'])}",
            "",
        ]
    )
(ROOT / "llms.txt").write_text("\n".join(llms_lines), encoding="utf-8")
