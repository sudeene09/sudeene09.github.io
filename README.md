# Theo Sudeene Book Catalog

The searchable author catalog is published at [sudeene09.github.io](https://sudeene09.github.io/). The full machine-readable catalog is available at [data/books.json](https://sudeene09.github.io/data/books.json).

## Catalog data

`data/books.json` is the catalog source of truth. It contains the 9 listed titles, author details, Amazon links, descriptions, categories, and relative cover paths.

The static homepage, `llms.txt`, `robots.txt`, and `sitemap.xml` are generated from the JSON by running:

```sh
python3 generate.py
```

Commit the regenerated files and push to `main` for GitHub Pages to publish them.

## Product links and covers

The catalog contains Amazon product URLs and cover-image paths for all 9 books. The *Festive Christmas Magic* link uses the confirmed ASIN `B0HT8J3H5X`; its previous short URL redirected to a different ASIN.

## Validation

The catalog can be validated with Python's standard library:

```sh
python3 -m json.tool data/books.json >/dev/null
python3 scripts/audit_seo.py
```

The SEO audit script also verifies the generated pages, sitemap, robots file, and `llms.txt`.
