#!/usr/bin/env python3
"""Refresh data/citations.json from the public Google Scholar profile.

Run weekly by .github/workflows/citations.yml. If Scholar blocks the request or
the page can't be parsed, the file is left unchanged so the site keeps showing
the last verified numbers and their date.
"""
import datetime
import json
import pathlib
import re
import sys
import urllib.request

USER = "xuB6H7AAAAAJ"
URL = f"https://scholar.google.com/citations?user={USER}&hl=en"
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "citations.json"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Safari/605.1.15")


def fetch() -> str:
    req = urllib.request.Request(URL, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def parse(html: str) -> dict:
    # The stats table holds six cells: citations, h-index, i10-index, each as "All" then "Since <year>".
    cells = [int(n) for n in re.findall(r'class="gsc_rsb_std">(\d+)<', html)]
    if len(cells) < 6:
        raise ValueError(f"expected 6 stat cells, found {len(cells)}")
    since = re.search(r'Since (\d{4})', html)
    return {
        "citations": cells[0], "h_index": cells[2], "i10_index": cells[4],
        "citations_recent": cells[1], "recent_since": int(since.group(1)) if since else None,
    }


def main() -> int:
    try:
        stats = parse(fetch())
    except Exception as exc:  # blocked, CAPTCHA page, network error or layout change
        print(f"Scholar not updated, keeping previous values: {exc}")
        return 0
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    if old.get("citations") and stats["citations"] < old["citations"] * 0.5:
        print(f"Refusing a drop from {old['citations']} to {stats['citations']}; keeping previous values")
        return 0
    stats.update(source="Google Scholar", url=URL,
                 checked=datetime.date.today().isoformat())
    OUT.write_text(json.dumps(stats, indent=2) + "\n")
    print("Updated:", stats)
    return 0


if __name__ == "__main__":
    sys.exit(main())
