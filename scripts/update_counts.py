#!/usr/bin/env python3
"""Keep every number on the site and resume in step with the data.

Offline (default): recompute counts from data/entries.json and write them into
the resume.html elements marked data-count="...". Run it before every commit.

  python3 scripts/update_counts.py            # update resume.html
  python3 scripts/update_counts.py --check    # exit 1 if anything is stale (used by validate.py / CI)
  python3 scripts/update_counts.py --live     # also refresh outside counts (re:Post upvotes,
                                              # YouTube likes/views, per-paper Google Scholar citations)

The site itself (index.html) computes its counts in the browser from entries.json,
and the banner totals come from data/citations.json (scripts/update_citations.py).
A failed or blocked fetch in --live leaves the old value in place.
"""
import datetime
import time
import json
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENTRIES = ROOT / "data" / "entries.json"
RESUME = ROOT / "resume.html"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Safari/605.1.15")
SCHOLAR = "https://scholar.google.com/citations?user=xuB6H7AAAAAJ&hl=en&cstart=0&pagesize=100"
PEER_REVIEWED = ("Journal articles", "Conference papers", "Book chapters")


def counts(entries):
    by = lambda pred: sum(1 for e in entries if pred(e))
    return {
        "peer_reviewed": by(lambda e: e["criterion"] == "authorship" and e.get("group") in PEER_REVIEWED),
        "judging": by(lambda e: e["criterion"] == "judging"),
    }


def apply_resume(html, c):
    def sub(m):
        key = m.group(2)
        return m.group(1) + str(c[key]) + m.group(3) if key in c else m.group(0)
    return re.sub(r'(<b data-count="(\w+)">)[^<]*(</b>)', sub, html)


def fetch(url, tries=3):
    """Fetch a page, retrying: re:Post sometimes returns a stripped page on the first hit."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        except Exception:
            if attempt == tries - 1:
                raise
            time.sleep(2 * (attempt + 1))


def long_date(d):
    return f"{d.day} {d.strftime('%B %Y')}"


def refresh_live(entries):
    today = datetime.date.today()
    when = long_date(today)
    notes = []

    def first_int(url, pattern):
        # re:Post sometimes serves a stripped page without the count; retry before giving up.
        for attempt in range(3):
            m = re.search(pattern, fetch(url))
            if m:
                return int(m.group(1))
            time.sleep(2 * (attempt + 1))
        raise ValueError(f"count not found on {url}")

    def update(e, label, pattern_text, value, repl):
        """Rewrite one quoted number in the summary; note the change."""
        m = re.search(pattern_text, e["summary"])
        if not m:
            return
        old = int(m.group("n").replace(",", ""))
        if old != value:
            notes.append(f"{e['id']}: {label} {old} -> {value}")
        e["summary"] = e["summary"][:m.start()] + repl + e["summary"][m.end():]

    page_of = lambda e, host: next((l for l in e.get("links", []) if host in l), None)
    for e in entries:
        try:
            v = e.get("upvotes")
            kc = page_of(e, "repost.aws/knowledge-center/")
            if kc and re.search(r"shows \d+ upvotes", e["summary"]):
                n = first_int(kc, r"(\d+) votes")
                if v:
                    v.update(count=n, as_of=today.isoformat())
                update(e, "re:Post upvotes", r"As of [^,.]*?\d{4} the (?P<what>(?:AWS Knowledge Center )?page) shows (?P<n>\d+) upvotes",
                       n, f"As of {when} the {re.search(r'the ((?:AWS Knowledge Center )?page) shows', e['summary']).group(1)} shows {n} upvotes")
            art = page_of(e, "repost.aws/articles/")
            if art and re.search(r"shows [\d,]+ views on AWS re:Post", e["summary"]):
                n = first_int(art, r'"views":(\d+)')
                update(e, "re:Post views", r"As of [^,.]*?\d{4} the article shows (?P<n>[\d,]+) views on AWS re:Post",
                       n, f"As of {when} the article shows {n:,} views on AWS re:Post")
            y = e.get("video_likes")
            if y:
                page = fetch(y["url"])
                likes = int(re.search(r'"likeCount":"(\d+)"', page).group(1))
                views = int(re.search(r'"viewCount":"(\d+)"', page).group(1))
                y.update(count=likes, as_of=today.isoformat(), views=views)
                update(e, "YouTube likes", r"which has (?P<n>\d+) likes and [\d,]+ views on YouTube as of [^.]*?\d{4}",
                       likes, f"which has {likes} likes and {views:,} views on YouTube as of {when}")
            hn = page_of(e, "hackernoon.com/")
            if hn and "/u/" not in hn and re.search(r"[\d,]+ reads\)", e["summary"]):
                n = first_int(hn, r'pageviews":(\d+)')
                e["_reads"] = n
                update(e, "HackerNoon reads", r"(?P<n>[\d,]+) reads\)", n, f"{n:,} reads)")
        except Exception as exc:
            notes.append(f"{e['id']}: not updated ({exc})")
    # The HackerNoon writer profile quotes the stories' combined reads.
    reads = [e.pop("_reads") for e in entries if "_reads" in e]
    for e in entries:
        if reads and re.search(r"[\d,]+ reads combined", e["summary"]):
            update(e, "HackerNoon combined reads", r"(?P<n>[\d,]+) reads combined", sum(reads), f"{sum(reads):,} reads combined")
    # Per-paper Google Scholar citations, matched by the citation id in the entry's Scholar link.
    try:
        page = fetch(SCHOLAR)
        cites = {}
        for row in page.split('class="gsc_a_tr"')[1:]:
            cid = re.search(r'citation_for_view=xuB6H7AAAAAJ:([\w-]+)', row)
            n = re.search(r'class="gsc_a_ac[^"]*"[^>]*>(\d*)<', row)
            if cid and n:
                cites[cid.group(1)] = int(n.group(1) or 0)
        if not cites:
            raise ValueError("no article rows found")
        stamp = today.strftime("%b %Y")
        for e in entries:
            # "scholar_cites_id" overrides the link, e.g. a chapter whose summary quotes the whole book's count.
            ids = [e["scholar_cites_id"]] if e.get("scholar_cites_id") else \
                [m.group(1) for l in e.get("links", []) for m in [re.search(r'citation_for_view=xuB6H7AAAAAJ:([\w-]+)', l)] if m]
            if not ids or ids[0] not in cites:
                continue
            n = cites[ids[0]]
            new = re.sub(r'([Cc]ited by )\d+( \(Google Scholar, )[A-Z][a-z]{2} \d{4}\)', rf'\g<1>{n}\g<2>{stamp})', e["summary"])
            if new != e["summary"]:
                old = re.search(r'[Cc]ited by (\d+)', e["summary"]).group(1)
                if int(old) != n:
                    notes.append(f"{e['id']}: Scholar cites {old} -> {n}")
                e["summary"] = new
    except Exception as exc:
        notes.append(f"Scholar per-paper counts not updated ({exc})")
    return notes


def main():
    check = "--check" in sys.argv
    data = json.loads(ENTRIES.read_text())
    if "--live" in sys.argv and not check:
        for n in refresh_live(data["entries"]):
            print(n)
        ENTRIES.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    c = counts(data["entries"])
    html = RESUME.read_text()
    new = apply_resume(html, c)
    if check:
        if new != html:
            print(f"resume.html counts are stale; expected {c}. Run: python3 scripts/update_counts.py")
            return 1
        return 0
    if new != html:
        RESUME.write_text(new)
        print("resume.html updated:", c, "-> regenerate assets/Nihar-Reddy-Karra-Resume.pdf")
    else:
        print("resume.html counts already current:", c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
