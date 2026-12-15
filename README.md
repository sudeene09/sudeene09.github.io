# Theo Sudeene Book Catalog

The searchable author catalog is published at [sudeene09.github.io](https://sudeene09.github.io/). The full machine-readable catalog is available at [data/books.json](https://sudeene09.github.io/data/books.json).

## Catalog data

`data/books.json` is the catalog source of truth. It contains the 11 remaining titles, author details, verified Amazon links, descriptions and categories where those details are available, and relative cover paths. Empty ASIN, Amazon URL, cover path, description, or category values mean that information has not been supplied or verified; do not infer missing values from filenames or other books.

The static homepage, `llms.txt`, `robots.txt`, and `sitemap.xml` are generated from the JSON by running:

```sh
python3 generate.py
```

Commit the regenerated files and push to `main` for GitHub Pages to publish them.

## Missing assets and identifiers

Verified product links are present for five books: *My First ABC-123 Coloring Book*, *One More Story, Please!*, *Focus & Flow*, *The Quiet Mind*, and *The Ultimate Christmas Puzzle & Activity Book for Kids*. ASINs are still needed for:

- Festive Christmas Magic
- How NOT to Freeze Your Knees!
- 21 Things Before 21
- Wild Nature Trivia
- Thriving Indoors
- Office Notes Book

Two original cover images were available and copied without alteration: *One More Story, Please!* and *The Quiet Mind*. Covers are still needed for the other 9 titles. In particular, the existing portrait image is visibly the *The Quiet Mind* cover despite its old filename containing the *Focus & Flow* ASIN; it is assigned only to *The Quiet Mind*.

## Validation

The catalog can be validated with Python's standard library:

```sh
python3 -m json.tool data/books.json >/dev/null
python3 scripts/audit_seo.py
```

The SEO audit script also verifies the generated pages, sitemap, robots file, and `llms.txt`.
