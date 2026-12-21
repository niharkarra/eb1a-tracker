# Nihar Reddy Karra · EB-1A Evidence Portfolio

[![Live site](https://img.shields.io/badge/live%20site-niharkarra.github.io%2Feb1a--tracker-4338ca)](https://niharkarra.github.io/eb1a-tracker/)
[![Validate evidence](https://github.com/niharkarra/eb1a-tracker/actions/workflows/validate.yml/badge.svg)](https://github.com/niharkarra/eb1a-tracker/actions/workflows/validate.yml)

A portfolio of Nihar Reddy Karra's judging, publications, awards and contributions, organized under the EB-1A criteria in 8 CFR 204.5(h)(3). It is built for immigration attorneys and other reviewers: every claim links to the documents behind it.

**[Open the portfolio →](https://niharkarra.github.io/eb1a-tracker/)** · **[Resume](https://niharkarra.github.io/eb1a-tracker/resume.html)**

![Portfolio home page](docs/screenshot-home.jpg)

## What a reviewer can do

- **See the headline numbers.** The banner shows Google Scholar citations, h-index and i10-index with the date they were checked, and links to Nihar's profiles (LinkedIn, Google Scholar, ORCID, Semantic Scholar, ResearchGate, Scopus, Web of Science, Academia, alphaXiv, ScholarProfiles, Credly).
- **Read the case overview.** Each criterion shows its regulation clause, whether it is claimed, a one-sentence claim, a breakdown by type and links to the strongest evidence.
- **Open any item** to see its summary, significance, documents (with previews of certificates, letters and paper first pages) and source links such as DOIs. Each item has a shareable link.
- **Search, filter and sort** across all evidence.
- **See invitations, work in progress and notes.** Invitations received to review, judge or speak are listed for reference and are not counted as evidence until the work is completed and documented. **Waiting on evidence** lists the certificates and letters still to request, with the date to reach out.
- **Download everything** as one ZIP, organized by criterion and group, with an index file per criterion.
- **Print or save as PDF** with a print layout that keeps each criterion together.

![Case overview with criterion tiles](docs/screenshot-criteria.jpg)

## Repository layout

| Path | Contents |
|---|---|
| `index.html` | The whole site: markup, styles and scripts in one file, no build step or dependencies |
| `resume.html` | Online resume; `assets/Nihar-Reddy-Karra-Resume.pdf` is printed from it (`resume.html?static`, Letter, no margins, backgrounds on, 2 pages) |
| `404.html`, `NOTICE.md` | Not-found page and the copyright and use notice |
| `docs/` | Screenshots used in this README and in link previews |
| `data/entries.json` | One record per evidence item (title, criterion, group, status, date, summary, significance, links, files), plus an `invites` list for invitations |
| `evidence/<criterion>/` | The documents. Folders: `awards`, `membership`, `press`, `judging`, `contributions`, `authorship`, `leading`, `salary`, `other` |
| `evidence/invitations/` | Invitation emails and letters shown in the Invitations section |
| `evidence/<criterion>/previews/` | First-page images of certificate and letter PDFs |
| `assets/` | Profile icons, company logos and the resume PDF |
| `scripts/validate.py` | Checks the data against the evidence folder |
| `data/citations.json` | Google Scholar citations, h-index and i10-index shown in the banner |
| `scripts/update_citations.py` | Refreshes `data/citations.json`; run it locally to refresh the numbers. The **Update citation counts** workflow also tries every Monday, but Google Scholar usually blocks GitHub's servers; when that happens the last verified numbers and their date stay in place. |
| `scripts/update_counts.py` | Keeps the other numbers in step. It writes the resume's publication and judging counts from `data/entries.json` (`validate.py` fails if they are stale), and with `--live` it refreshes re:Post upvotes and views, YouTube likes and views, HackerNoon reads and per-paper Google Scholar citations quoted in entry summaries. The Monday workflow runs `--live` too. Counts on the site itself are computed in the browser from `data/entries.json`. |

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
   python3 scripts/update_counts.py --live
   python3 scripts/validate.py
   python3 -m http.server 8000 --bind 127.0.0.1
   ```

   Then open http://127.0.0.1:8000/.
4. Open a pull request. The **Validate evidence** workflow runs the same checks, and GitHub Pages publishes `main` after merge.

### Adding an invitation

Put the email or letter in `evidence/invitations/` and add a record to the `invites` list in `data/entries.json`:

```json
{
  "id": "venue-2026-reviewer-invitation",
  "title": "Peer Reviewer, Example Journal",
  "type": "journal-review",
  "response": "accepted",
  "venue": "Example Journal (ISSN 1234-5678)",
  "publisher": "Example Publisher",
  "received": "2026-10-05",
  "link": "https://example.org/about",
  "notes": "Who invited Nihar and for what, in the third person.",
  "files": [{ "name": "Example-Invitation-2026-10-05.pdf", "type": "application/pdf", "size": 123456, "path": "evidence/invitations/Example-Invitation-2026-10-05.pdf" }]
}
```

`type` is one of `journal-review`, `conference-review`, `program-committee`, `award-judge`, `hackathon-judge`, `grant-review`, `editorial`, `speaker`, `panel` or `other`. `response` is `pending`, `accepted`, `completed` or `declined`. When the review is done and documented, add it as a Judging entry.

## What is not published

Confidential records stay out of this repository: the employment verification letter, compensation, employee identifiers, home address, manuscripts reviewed for others, internal Amazon material and third-party personal data. The site notes that originals are available on request.

## Copyright and use

© Nihar Reddy Karra. All rights reserved. See [NOTICE.md](NOTICE.md). The documents are shared to support the review of Nihar's professional record and may not be republished or transferred without his written permission. Third-party names, logos and documents belong to their owners.
