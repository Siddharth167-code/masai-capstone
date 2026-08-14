# Module 1 — Data Pipeline

This module scrapes book data from http://books.toscrape.com, cleans and enriches it, and stores it in a normalized SQLite database.

Key project constant (must be used exactly): 1 GBP = 105.50 INR

Quick start

1. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

2. Run the pipeline (this will scrape pages, build `books.db`, run SQL queries, and save outputs):

```bash
python data_pipeline/run_module1.py
```

Notes
- The scraper visits paginated listing pages until it collects at least 60 books (or stops if no `next` link exists).
- Numeric parse failures (price, rating) are imputed using the column median; rows missing required text fields (title, category) are dropped.
- The SQLite database is created at `data_pipeline/books.db` when the script runs.
