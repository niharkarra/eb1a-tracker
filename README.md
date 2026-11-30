# Nihar Reddy Karra · EB-1A Evidence Portfolio

[![Live site](https://img.shields.io/badge/live%20site-niharkarra.github.io%2Feb1a--tracker-4338ca)](https://niharkarra.github.io/eb1a-tracker/)
[![Validate evidence](https://github.com/niharkarra/eb1a-tracker/actions/workflows/validate.yml/badge.svg)](https://github.com/niharkarra/eb1a-tracker/actions/workflows/validate.yml)

A portfolio of Nihar Reddy Karra's judging, publications, awards and contributions, organized under the EB-1A criteria in 8 CFR 204.5(h)(3). It is built for immigration attorneys and other reviewers: every claim links to the documents behind it.

**[Open the portfolio →](https://niharkarra.github.io/eb1a-tracker/)** · **[Resume](https://niharkarra.github.io/eb1a-tracker/resume.html)**

![Portfolio home page](docs/screenshot-home.jpg)

## What a reviewer can do

- **Read the case overview.** Each criterion shows its regulation clause, whether it is claimed, a one-sentence claim, a breakdown by type and links to the strongest evidence.
- **Open any item** to see its summary, significance, documents (with previews of certificates and letters) and source links.
- **Search, filter and sort** across all evidence.
- **Download everything** as one ZIP, organized by criterion and group, with an index file per criterion.
- **Print or save as PDF** with a print layout that keeps each criterion together.

![Case overview with criterion tiles](docs/screenshot-criteria.jpg)

## Repository layout

| Path | Contents |
|---|---|
| `index.html` | The whole site: markup, styles and scripts in one file, no build step or dependencies |
| `resume.html` | Online resume; `assets/Nihar-Reddy-Karra-Resume.pdf` is printed from it |
| `data/entries.json` | One record per evidence item (title, criterion, group, status, date, summary, significance, links, files) |
| `evidence/<criterion>/` | The documents. Folders: `awards`, `membership`, `press`, `judging`, `contributions`, `authorship`, `leading`, `salary`, `other` |
| `evidence/<criterion>/previews/` | First-page images of certificate and letter PDFs |
| `assets/` | Profile icons, company logos and the resume PDF |
| `scripts/validate.py` | Checks the data against the evidence folder |
| `data/citations.json` | Google Scholar citations, h-index and i10-index shown in the banner |
| `scripts/update_citations.py` | Refreshes `data/citations.json`; the **Update citation counts** workflow runs it every Monday and can be run by hand from the Actions tab. If Scholar blocks the request, the last verified numbers and their date stay in place. |

## Adding evidence

1. Put the file in the matching `evidence/<criterion>/` folder. Use a descriptive name, for example `Venue-2026-Reviewer-Certificate.pdf`.
2. Add or update the record in `data/entries.json`:

   ```json
   {
     "id": "venue-2026-reviewer",
     "title": "Venue 2026: reviewed 4 papers",
     "criterion": "judging",
     "group": "Conference and workshop reviewer",
     "status": "ready",
     "date": "2026-05-20",
     "summary": "What Nihar did, in the third person.",
     "impact": "Why it matters for the criterion.",
     "links": ["https://example.org/program-committee"],
     "tags": ["peer-review", "conference"],
     "files": [{ "name": "Venue-2026-Reviewer-Certificate.pdf", "type": "application/pdf", "size": 123456, "path": "evidence/judging/Venue-2026-Reviewer-Certificate.pdf" }]
   }
   ```

   `status` is `ready` (Documented), `collecting` (Documentation in progress) or `idea` (Supporting). `date` may be `YYYY`, `YYYY-MM` or `YYYY-MM-DD`.
3. Run the checks and preview locally:

   ```sh
   python3 scripts/validate.py
   python3 -m http.server 8000 --bind 127.0.0.1
   ```

   Then open http://127.0.0.1:8000/.
4. Open a pull request. The **Validate evidence** workflow runs the same checks, and GitHub Pages publishes `main` after merge.

## What is not published

Confidential records stay out of this repository: the employment verification letter, compensation, employee identifiers, home address, manuscripts reviewed for others, internal Amazon material and third-party personal data. The site notes that originals are available on request.

## Copyright and use

© Nihar Reddy Karra. All rights reserved. See [NOTICE.md](NOTICE.md). The documents are shared to support the review of Nihar's professional record and may not be republished or transferred without his written permission. Third-party names, logos and documents belong to their owners.
