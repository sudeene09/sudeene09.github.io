import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
with (ROOT / "data" / "books.json").open(encoding="utf-8") as source:
    catalog = json.load(source)

author_name = catalog["author"]
author_store_url = catalog["author_store"]
site_title = "Theo Sudeene — Official KDP Book Catalog"
site_description = (
    "Explore books by Theo Sudeene, including children's storybooks, "
    "coloring books, puzzles, workbooks, and journals."
)
site_url = "https://sudeene09.github.io/"
books = catalog["books"]
social_image = next(
    (site_url + book["cover_image"] for book in books if book["cover_image"]),
    "",
)
with (ROOT / "Books.json").open(encoding="utf-8") as source:
    legacy_books = {book["title"]: book for book in json.load(source)["books"]}


def esc(value):
    return html.escape(str(value), quote=True)


cards = []
all_faqs = []
item_list = []

for position, book in enumerate(books, start=1):
    title = esc(book["title"])
    description = esc(book["description"])
    asin = book["asin"]
    amazon_url = esc(book["amazon_url"])
    image_path = esc(book["cover_image"])
    legacy = legacy_books.get(book["title"], {})
    faq_items = "".join(
        (
            '<div class="faq-item">'
            f'<h3>{esc(faq["question"])}</h3>'
            f'<p>{esc(faq["answer"])}</p>'
            "</div>"
        )
        for faq in legacy.get("faq", [])
    )

    loading = "eager" if position == 1 else "lazy"
    cover = (
        f'<img src="{image_path}" alt="{esc(book["cover_image_alt"])}" '
        f'loading="{loading}" decoding="async" itemprop="image">'
        if image_path
        else '<p class="cover-missing">Cover image not yet available</p>'
    )
    metadata = " · ".join(
        esc(value)
        for value in (book["category"], ", ".join(book["format"]))
        if value
    )
    description_display = description if description else "Not provided"
    language_display = esc(book["language"]) if book["language"] else "Not provided"
    url_display = amazon_url if amazon_url else "Not provided"
    amazon_link = (
        f'<a class="btn" href="{amazon_url}" target="_blank" rel="noopener sponsored" '
        f'itemprop="url" aria-label="View {title} on Amazon">View on Amazon '
        '<span aria-hidden="true">&rarr;</span></a>'
        if amazon_url
        else '<p class="unlisted">Amazon link not yet provided</p>'
    )
    identifier = (
        f'<meta itemprop="identifier" content="{esc(asin)}">' if asin else ""
    )
    keywords = book.get("keywords") or legacy.get("keywords") or []
    keywords_html = (
        '<ul class="tags" aria-label="Keywords" style="list-style:none;padding:0;">'
        + " ".join(f'<li class="tag">{esc(kw)}</li>' for kw in keywords)
        + "</ul>"
        if keywords
        else ""
    )
    cards.append(
        f"""
    <article class="book-card" itemscope itemtype="https://schema.org/Book">
      <div class="cover">
        {cover}
      </div>
      <div class="book-details">
        <p class="book-number">Book {position}</p>
        <h2 itemprop="name">{title}</h2>
        {f'<p class="meta">{metadata}</p>' if metadata else ''}
        <dl class="book-data">
          <dt>Description</dt>
          <dd itemprop="description">{description_display}</dd>
          <dt>URL</dt>
          <dd>{f'<a href="{url_display}" target="_blank" rel="noopener sponsored" itemprop="url">{url_display}</a>' if amazon_url else url_display}</dd>
          <dt>Language</dt>
          <dd itemprop="inLanguage">{language_display}</dd>
        </dl>
        {keywords_html}
        <div class="faq-list">{faq_items}</div>
        {amazon_link}
        {identifier}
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
                    "name": book["author"],
                    "url": author_store_url,
                },
                **({"genre": book["category"]} if book["category"] else {}),
                **({"description": book["description"]} if book["description"] else {}),
                **({"image": site_url + book["cover_image"]} if book["cover_image"] else {}),
                **({"url": book["amazon_url"]} if book["amazon_url"] else {}),
                **({"identifier": asin} if asin else {}),
                "inLanguage": book["language"],
                "publisher": {"@type": "Organization", "name": book["publisher"]},
            },
        }
    )

    for faq in legacy.get("faq", []):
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
]
if all_faqs:
    structured_data.append(
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": all_faqs}
    )

index_html = <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Theo Sudeene — Official Book Catalog | Coloring Books, Kids Stories & Journals</title>
  <meta name="description" content="Explore the official book catalog of author Theo Sudeene. Browse children's coloring books, bedtime stories, teen journals, puzzle books, and holiday activity collections available on Amazon.">
  <meta name="author" content="Theo Sudeene">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="https://sudeene09.github.io/">

  <!-- Open Graph -->
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://sudeene09.github.io/">
  <meta property="og:site_name" content="Theo Sudeene Books">
  <meta property="og:title" content="Theo Sudeene — Official Book Catalog">
  <meta property="og:description" content="Discover coloring books, bedtime stories, teen mindfulness journals, and activity books by Theo Sudeene.">
  <meta property="og:image" content="https://sudeene09.github.io/b0hq2f1btf.jpg">

  <!-- Twitter / X -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Theo Sudeene — Official Book Catalog">
  <meta name="twitter:description" content="Browse children's coloring books, bedtime stories, teen journals, and activity books by Theo Sudeene.">
  <meta name="twitter:image" content="https://sudeene09.github.io/b0hq2f1btf.jpg">

  <!-- Structured Data (JSON-LD) -->
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "Person",
        "@id": "https://sudeene09.github.io/#author",
        "name": "Theo Sudeene",
        "url": "https://sudeene09.github.io/",
        "sameAs": [
          "https://www.amazon.com/stores/author/B0HR76L39F",
          "https://www.youtube.com/@sudeet09",
          "https://github.com/sudeene09"
        ]
      },
      {
        "@type": "WebSite",
        "@id": "https://sudeene09.github.io/#website",
        "url": "https://sudeene09.github.io/",
        "name": "Theo Sudeene — Official Book Catalog",
        "description": "Official catalog of coloring books, children's stories, journals, and activity books by Theo Sudeene.",
        "publisher": {
          "@id": "https://sudeene09.github.io/#author"
        }
      },
      {
        "@type": "ItemList",
        "name": "Published Books by Theo Sudeene",
        "itemListElement": [
          {
            "@type": "ListItem",
            "position": 1,
            "item": {
              "@type": "Book",
              "name": "One More Story, Please!",
              "author": { "@id": "https://sudeene09.github.io/#author" },
              "identifier": "B0HQ2F1BTF",
              "url": "https://www.amazon.com/dp/B0HQ2F1BTF"
            }
          },
          {
            "@type": "ListItem",
            "position": 2,
            "item": {
              "@type": "Book",
              "name": "My First ABC-123 Coloring Book",
              "alternateName": "My First ABC & 123 Coloring Book",
              "author": { "@id": "https://sudeene09.github.io/#author" },
              "identifier": "B0HQCBZVKD",
              "url": "https://www.amazon.com/dp/B0HQCBZVKD"
            }
          },
          {
            "@type": "ListItem",
            "position": 3,
            "item": {
              "@type": "Book",
              "name": "The Quiet Mind: A Coloring & Journaling Book for Teens",
              "author": { "@id": "https://sudeene09.github.io/#author" },
              "identifier": "[REPLACE_WITH_QUIET_MIND_ASIN]",
              "url": "https://www.amazon.com/stores/author/B0HR76L39F"
            }
          },
          {
            "@type": "ListItem",
            "position": 4,
            "item": {
              "@type": "Book",
              "name": "Festive Christmas Magic: A Cozy Christmas Coloring Book and Activity Collection for Relaxation, Mindfulness, and Holiday Cheer",
              "author": { "@id": "https://sudeene09.github.io/#author" }
            }
          },
          {
            "@type": "ListItem",
            "position": 5,
            "item": {
              "@type": "Book",
              "name": "21 Things Before 21: The Unofficial Adulting Cheat Sheet",
              "author": { "@id": "https://sudeene09.github.io/#author" }
            }
          },
          {
            "@type": "ListItem",
            "position": 6,
            "item": {
              "@type": "Book",
              "name": "How NOT to Freeze Your Knees!",
              "author": { "@id": "https://sudeene09.github.io/#author" }
            }
          }
        ]
      }
    ]
  }
  </script>

  <link rel="stylesheet" href="styles.css">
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
    .cover {{ display: flex; align-items: center; justify-content: center; min-height: 120px; }}
    .cover img {{ width: 100%; height: auto; max-height: 430px; object-fit: contain; border-radius: 8px; }}
    .cover-missing {{ color: var(--muted); font-style: italic; text-align: center; }}
    .book-details {{ min-width: 0; }}
    .search {{ margin: 0 auto 24px; max-width: 680px; }}
    .search label {{ display: block; font-weight: 700; margin-bottom: 6px; }}
    .search input {{ width: 100%; padding: 12px; border: 1px solid var(--line); border-radius: 8px; font: inherit; }}
    .search-count {{ color: var(--muted); margin: 6px 0 0; font-size: 0.9rem; }}
    .book-card[hidden] {{ display: none; }}
    .book-number {{ color: #a16207; font-size: 0.82rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.12em; margin: 0 0 4px; }}
    h2 {{ margin: 0; font-size: clamp(1.55rem, 3vw, 2.15rem); line-height: 1.2; letter-spacing: -0.025em; }}
    .subtitle {{ color: var(--muted); margin: 8px 0 16px; font-weight: 600; }}
    .meta {{ font-size: 0.94rem; }}
    .book-data {{ display: grid; grid-template-columns: 86px 1fr; gap: 6px 12px; margin: 14px 0 18px; }}
    .book-data dt {{ font-weight: 800; }}
    .book-data dd {{ margin: 0; min-width: 0; overflow-wrap: anywhere; }}
    .book-data dd a {{ color: #1d4ed8; }}
    .tags {{ list-style: none; padding: 0; margin: 14px 0 18px; }}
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
      <p><a href="data/books.json">View the machine-readable JSON catalog</a></p>
    </header>
    <main>
      <div class="search">
        <label for="book-search">Search the book catalog</label>
        <input id="book-search" type="search" placeholder="Search by title, category, description, URL, or language">
        <p id="search-count" class="search-count" aria-live="polite">{len(books)} books</p>
      </div>
{"".join(cards)}
    </main>
    <footer><p>&copy; Theo Sudeene. Published by Amazon KDP.</p></footer>
  </div>
  <script>
    const searchInput = document.getElementById("book-search");
    const searchCount = document.getElementById("search-count");
    const bookCards = [...document.querySelectorAll(".book-card")];
    searchInput.addEventListener("input", () => {{
      const query = searchInput.value.trim().toLowerCase();
      let visible = 0;
      for (const card of bookCards) {{
        const matches = card.textContent.toLowerCase().includes(query);
        card.hidden = !matches;
        if (matches) visible += 1;
      }}
      searchCount.textContent = `${{visible}} book${{visible === 1 ? "" : "s"}}`;
    }});
  </script>
</body>
</html>
"""

index_html = "\n".join(line.rstrip() for line in index_html.splitlines()) + "\n"
(ROOT / "index.html").write_text(index_html, encoding="utf-8")

sitemap_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{esc(site_url)}</loc>
    <lastmod>{catalog["catalog_updated"]}</lastmod>
  </url>
  <url>
    <loc>{esc(site_url + "data/books.json")}</loc>
    <lastmod>{catalog["catalog_updated"]}</lastmod>
  </url>
</urlset>
"""
(ROOT / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")

robots_txt = f"""User-agent: *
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
    f"Machine-readable catalog: {site_url}data/books.json",
    "",
]
for book in books:
    llms_lines.append(f"## {book['title']}")
    if book["asin"]:
        llms_lines.append(f"- ASIN: {book['asin']}")
    if book["amazon_url"]:
        llms_lines.append(f"- Amazon Link: {book['amazon_url']}")
    if book["category"]:
        llms_lines.append(f"- Category: {book['category']}")
    llms_lines.append(f"- Description: {book['description'] or 'Not provided'}")
    llms_lines.append(f"- Language: {book['language'] or 'Not provided'}")
    llms_lines.append(f"- Cover image: {book['cover_image'] or 'Not provided'}")
    llms_lines.append("")
(ROOT / "llms.txt").write_text("\n".join(llms_lines), encoding="utf-8")
