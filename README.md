# Product listing scraper → CSV + Excel

Collects every product in a paginated online catalogue: name, price, currency, star rating, stock status, product URL and image URL. Saves one CSV and one formatted Excel file with filters and frozen headers.

Need this for your own site? [Order it on Fiverr](https://www.fiverr.com/nchaves_1/do-python-web-scraping-and-deliver-clean-excel-or-csv-data), from USD 30.

The demo target is [books.toscrape.com](https://books.toscrape.com), a public site built for scraping practice. It has 1,000 products on 50 pages.

## Run
```bash
pip install -r requirements.txt
python scraper.py --out products            # all 50 pages, about 1 minute
python scraper.py --max-pages 2 --out sample
```

## What a client gets
- A script they can re-run any time, plus a 1-page README like this one.
- Polite crawling: 1 request per second, retries with backoff, and no login, paywall or CAPTCHA bypass.
- `tests/test_scraper.py` runs the whole pipeline offline against saved pages (`python -m pytest tests`).

## Adapting it to a new site
Only `parse_listing()` changes: the CSS selectors for the product card, its fields and the "next page" link.
