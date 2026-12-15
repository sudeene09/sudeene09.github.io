# Theo Sudeene Book Catalog

The searchable author catalog is published at [sudeene09.github.io](https://sudeene09.github.io/). The full machine-readable catalog is available at [data/books.json](https://sudeene09.github.io/data/books.json).

## Catalog data

`data/books.json` is the catalog source of truth. It contains the 11 remaining titles, author details, verified Amazon links, descriptions and categories where those details are available, and relative cover paths. Empty ASIN, Amazon URL, cover path, description, or category values mean that information has not been supplied or verified; do not infer missing values from filenames or other books.

The static homepage, `llms.txt`, `robots.txt`, and `sitemap.xml` are generated from the JSON by running:

```sh
python3 generate.py
```

Commit the regenerated files and push to `main` for GitHub Pages to publish them.

## Product links and covers

The catalog contains Amazon product URLs and cover-image paths for all 11 books. The *Festive Christmas Magic* link uses the confirmed ASIN `B0HT8J3H5X`; its previous short URL redirected to a different ASIN.

## Validation

The catalog can be validated with Python's standard library:

```sh
python3 -m json.tool data/books.json >/dev/null
python3 scripts/audit_seo.py
```

The SEO audit script also verifies the generated pages, sitemap, robots file, and `llms.txt`.
