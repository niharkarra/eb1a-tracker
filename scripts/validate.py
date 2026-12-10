#!/usr/bin/env python3
"""Validate data/entries.json against the evidence folder.

Checks: JSON loads, required fields, unique ids, known criteria and statuses,
date format, every referenced file and preview exists, and no evidence file is
left unreferenced. Exits non-zero on errors; warnings do not fail the run.
Run from the repository root: python3 scripts/validate.py
"""
import json, os, re, sys

CRITERIA = {"awards", "membership", "press", "judging", "contributions", "authorship", "leading", "salary", "other"}
STATUSES = {"ready", "collecting", "idea"}
DATE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")
PHONE = re.compile(r"(?<![\d./])(?:\+1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?![\d.])")

errors, warnings = [], []
data = json.load(open("data/entries.json", encoding="utf-8"))
entries = data["entries"] if isinstance(data, dict) else data
seen, referenced = set(), set()

for n, e in enumerate(entries):
    where = e.get("id") or f"entry #{n}"
    for field in ("id", "title", "criterion", "status"):
        if not e.get(field):
            errors.append(f"{where}: missing '{field}'")
    if e.get("id") in seen:
        errors.append(f"{where}: duplicate id")
    seen.add(e.get("id"))
    if e.get("criterion") not in CRITERIA:
        errors.append(f"{where}: unknown criterion '{e.get('criterion')}'")
    if e.get("status") not in STATUSES:
        errors.append(f"{where}: unknown status '{e.get('status')}'")
    if e.get("date") and not DATE.match(e["date"]):
        errors.append(f"{where}: date '{e['date']}' is not YYYY, YYYY-MM or YYYY-MM-DD")
    text = " ".join(str(e.get(k, "")) for k in ("title", "summary", "impact"))
    if PHONE.search(text):
        warnings.append(f"{where}: text looks like it contains a phone number")
    for f in e.get("files", []):
        for key in ("path", "preview"):
            p = f.get(key)
            if not p:
                continue
            if not p.startswith("evidence/") or ".." in p:
                errors.append(f"{where}: {key} '{p}' must stay inside evidence/")
            elif not os.path.isfile(p):
                errors.append(f"{where}: {key} not found: {p}")
            referenced.add(p)
    for link in e.get("links", []):
        if not str(link).startswith("https://"):
            warnings.append(f"{where}: link is not https: {link}")
    if not e.get("files") and e.get("status") == "ready":
        warnings.append(f"{where}: marked Documented but has no files")

RESPONSES = {"pending", "accepted", "completed", "declined"}
invites = data.get("invites", []) if isinstance(data, dict) else []
for n, v in enumerate(invites):
    where = "invite " + (v.get("id") or f"#{n}")
    for field in ("id", "title", "type", "response"):
        if not v.get(field):
            errors.append(f"{where}: missing '{field}'")
    if v.get("id") in seen:
        errors.append(f"{where}: duplicate id")
    seen.add(v.get("id"))
    if v.get("response") not in RESPONSES:
        errors.append(f"{where}: unknown response '{v.get('response')}'")
    for key in ("received", "due", "completed"):
        if v.get(key) and not DATE.match(v[key]):
            errors.append(f"{where}: {key} '{v[key]}' is not YYYY, YYYY-MM or YYYY-MM-DD")
    if v.get("link") and not str(v["link"]).startswith("https://"):
        warnings.append(f"{where}: link is not https: {v['link']}")
    for f in v.get("files", []):
        for key in ("path", "preview"):
            p = f.get(key)
            if not p:
                continue
            if not p.startswith("evidence/") or ".." in p:
                errors.append(f"{where}: {key} '{p}' must stay inside evidence/")
            elif not os.path.isfile(p):
                errors.append(f"{where}: {key} not found: {p}")
            referenced.add(p)

for root, _, names in os.walk("evidence"):
    for name in names:
        p = os.path.join(root, name).replace(os.sep, "/")
        if name.startswith(".") or name.lower() == "readme.md":
            continue
        if p not in referenced:
            warnings.append(f"unreferenced evidence file: {p}")

for w in warnings:
    print("warning:", w)
for e in errors:
    print("error:", e)
import subprocess
if subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "update_counts.py"), "--check"]).returncode:
    errors.append("resume.html counts do not match data/entries.json (run scripts/update_counts.py)")
print(f"{len(entries)} entries, {len(invites)} invitations, {len(referenced)} referenced files, {len(errors)} errors, {len(warnings)} warnings")
sys.exit(1 if errors else 0)
