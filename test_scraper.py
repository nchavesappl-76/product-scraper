"""Offline test: serves fixture pages on localhost and runs the full scraper."""
import functools, http.server, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scraper

def test_end_to_end(tmp_path):
    d = os.path.join(os.path.dirname(__file__), "fixtures")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=d)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        rows = scraper.scrape(f"http://127.0.0.1:{srv.server_port}/page-1.html", delay=0)
    finally:
        srv.shutdown()
    assert len(rows) == 7                                  # 3 pages followed
    assert rows[0]["name"] == "A Light in the Attic"       # full title, not truncated text
    assert rows[0]["price"] == 51.77 and rows[0]["currency"] == "£"
    assert [r["rating"] for r in rows[:5]] == [3, 1, 1, 4, 5]
    assert rows[2]["in_stock"] is False
    assert rows[0]["product_url"].endswith("/item-1-0/index.html")
    scraper.save(rows, str(tmp_path / "out"))
    assert (tmp_path / "out.xlsx").exists() and (tmp_path / "out.csv").read_text(encoding="utf-8-sig").count("\n") == 8
