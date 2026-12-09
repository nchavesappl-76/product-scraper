"""Scrape product listings (name, price, rating, stock, URL, image) from a
paginated catalogue into CSV and Excel.

Default target is books.toscrape.com, a public site built for scraping practice.
Usage:
    python scraper.py --out products --max-pages 50
"""
import argparse
import csv
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from openpyxl import Workbook

RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
FIELDS = ["name", "price", "currency", "rating", "in_stock", "product_url", "image_url"]


def fetch(session, url, retries=3, delay=1.0):
    """GET a page with simple retry and backoff."""
    for attempt in range(1, retries + 1):
        try:
            r = session.get(url, timeout=20)
            r.raise_for_status()
            r.encoding = r.apparent_encoding or "utf-8"
            return r.text
        except requests.RequestException as exc:
            if attempt == retries:
                raise
            print(f"  retry {attempt} for {url}: {exc}")
            time.sleep(delay * attempt)


def parse_listing(html, page_url):
    """Return (products, next_page_url) from one catalogue page."""
    soup = BeautifulSoup(html, "html.parser")
    products = []
    for card in soup.select("article.product_pod"):
        link = card.select_one("h3 a")
        price_text = card.select_one("p.price_color").get_text(strip=True)
        currency = "".join(ch for ch in price_text if not (ch.isdigit() or ch == "."))
        price = float("".join(ch for ch in price_text if ch.isdigit() or ch == "."))
        rating_tag = card.select_one("p.star-rating")
        rating_word = next((c for c in rating_tag.get("class", []) if c in RATING_WORDS), None)
        stock_text = card.select_one("p.availability").get_text(" ", strip=True)
        img = card.select_one("img")
        products.append({
            "name": link.get("title") or link.get_text(strip=True),
            "price": price,
            "currency": currency.strip(),
            "rating": RATING_WORDS.get(rating_word),
            "in_stock": "in stock" in stock_text.lower(),
            "product_url": urljoin(page_url, link["href"]),
            "image_url": urljoin(page_url, img["src"]) if img else "",
        })
    nxt = soup.select_one("li.next a")
    return products, (urljoin(page_url, nxt["href"]) if nxt else None)


def scrape(start_url, max_pages=50, delay=1.0):
    session = requests.Session()
    session.headers["User-Agent"] = "Mozilla/5.0 (portfolio scraper; polite, 1 req/s)"
    url, page, rows = start_url, 0, []
    while url and page < max_pages:
        page += 1
        print(f"page {page}: {url}")
        items, url = parse_listing(fetch(session, url), url)
        rows.extend(items)
        if url:
            time.sleep(delay)
    return rows


def save(rows, out):
    with open(f"{out}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    wb = Workbook()
    ws = wb.active
    ws.title = "Products"
    ws.append(FIELDS)
    for r in rows:
        ws.append([r[k] for k in FIELDS])
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for col, width in zip("ABCDEFG", (50, 10, 9, 8, 9, 60, 60)):
        ws.column_dimensions[col].width = width
    wb.save(f"{out}.xlsx")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--start-url", default="https://books.toscrape.com/catalogue/page-1.html")
    ap.add_argument("--max-pages", type=int, default=50)
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between pages")
    ap.add_argument("--out", default="products")
    a = ap.parse_args()
    rows = scrape(a.start_url, a.max_pages, a.delay)
    save(rows, a.out)
    print(f"saved {len(rows)} products to {a.out}.csv and {a.out}.xlsx")


if __name__ == "__main__":
    main()
