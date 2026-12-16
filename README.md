# Resume → Portfolio

A full-stack web application that automatically transforms an uploaded PDF
resume into a professional, responsive portfolio website — with **no manual
data entry**.

Built for the Work2Hire Full Stack Technical Screening Assessment
(IIIT Kota campus recruitment).

## Features

- 📄 **PDF resume upload** — drag & drop or file picker (max 4 MB)
- 🔍 **Resume parsing** — extracts name, headline, about, email, phone,
  professional links, skills, experience, projects, education and
  certifications/achievements
- 🎨 **Portfolio generation** — a polished dark-theme portfolio with hero,
  skill chips and section cards; empty sections are hidden automatically and
  no details are invented
- ⬇️ **Download** — the generated portfolio is a single self-contained
  `portfolio.html` file that works anywhere
- 📱 **Responsive** — desktop and mobile layouts
- ⚠️ **Error handling** — invalid files, non-PDF files, oversized files,
  password-protected PDFs and scanned (no-text) PDFs all return friendly
  error messages

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, vanilla JavaScript (no build step) |
| Backend | Python 3 standard-library HTTP server |
| PDF parsing | [pypdf](https://pypi.org/project/pypdf/) |
| Storage | None required — processing is in-memory |

No API keys or environment variables are needed. The optional `PORT`
environment variable changes the port (default `8000`).

## Setup & Run

```bash
# 1. Install the single dependency
pip install -r requirements.txt

# 2. Start the app
python app.py

# 3. Open in your browser
#    http://localhost:8000
```

Then upload a PDF resume (a synthetic one is provided at
`sample/sample-resume.pdf`) and the portfolio is generated instantly.

## Project Structure

```
├── app.py                  # HTTP server + /api/generate endpoint
├── parser.py               # PDF text extraction + structured profile parsing
├── portfolio.py            # Profile -> standalone portfolio HTML
├── templates/index.html    # Upload UI (drag & drop, preview, download)
├── sample/
│   ├── sample-resume.pdf       # Synthetic demo resume
│   └── generated-portfolio.html# Portfolio generated from it
├── screenshots/            # App + generated portfolio screenshots
└── tests/test_app.py       # Parser/renderer tests
```

## How It Works (Implementation Approach)

1. **Upload** — the browser sends the PDF as `multipart/form-data` to
   `POST /api/generate`.
2. **Extract** — `pypdf` pulls the text layer out of every page.
3. **Parse** — `parser.py` splits the text into sections using common resume
   headings (Summary, Skills, Experience, Projects, Education,
   Certifications…) and regexes for email, phone and links. Skills are
   matched against a known-skills list so chips stay clean.
4. **Generate** — `portfolio.py` renders the structured profile into one
   standalone HTML file (inline CSS, no external assets). All resume text is
   HTML-escaped, and sections with no data are omitted.
5. **Preview & download** — the API returns the profile JSON plus the
   portfolio HTML; the UI previews it in an iframe and offers a one-click
   download.

### API

`POST /api/generate` — form field `resume` (PDF file)

```json
{ "profile": { "name": "...", "skills": ["React", "Python"], "...": "..." },
  "portfolio_html": "<!DOCTYPE html>..." }
```

Errors return HTTP 400 with `{ "error": "friendly message" }`.
`GET /health` returns `{ "status": "ok" }`.

## Tests

```bash
python tests/test_app.py   # 3 tests: parsing, empty-section hiding, HTML escaping
```

Verified end-to-end with the sample resume and a real resume: upload →
parse → generate → preview → download, plus invalid-file handling.

## Screenshots

| Upload page | Generated preview |
|---|---|
| ![Upload](screenshots/01-upload.png) | ![Preview](screenshots/02-generated-preview.png) |

| Portfolio (desktop) | Portfolio (mobile) |
|---|---|
| ![Desktop](screenshots/03-portfolio-desktop.png) | ![Mobile](screenshots/04-portfolio-mobile.png) |

## Notes

- Demo data is synthetic/anonymised, as recommended.
- No credentials are committed; there are no secrets in this project.
- Possible future improvements: OCR for scanned resumes, multiple templates,
  LLM-assisted parsing, hosted portfolio URLs.

## Live Deployment (Vercel, free)

The app is Vercel-ready: `index.html` (upload UI) + `api/generate.py`
(Python serverless function, same logic as `app.py`) + `vercel.json`.
Deploy with `vercel deploy --prod` or by importing this repo in Vercel;
no environment variables are required.

## Testing & performance (16 Dec 2026)

- `python -m unittest discover -s tests -v` — 14 tests: 20 synthetic resumes end-to-end,
  missing-section hiding, skills false-positive guard, inline/CAPS headings, XSS escaping,
  and API errors (400/413/415/422: empty, oversized, non-PDF, renamed non-PDF, corrupted,
  scanned/no-text, >20 pages). Plus `python tests/test_app.py` (3 tests).
- Local benchmark (60 runs, synthetic 1–2 page resumes): p50 ≈ 6 ms, p95 ≈ 8 ms backend
  processing (excludes network/cold start). API returns `processing_ms` per request.
- Errors: 400 invalid/empty, 413 >4 MB, 415 non-PDF, 422 unreadable/password/scanned,
  500 generic (no stack traces leaked). Scanned image PDFs get a clear message (no OCR).

## Optional profile photo + GitHub enrichment

- **Profile photo (optional):** JPG/PNG/WebP up to 1.5 MB, validated by file
  signature on the server, shown as a circular hero image. Skip it and the
  portfolio simply has no photo — no fake/default image is used.
- **GitHub project enrichment (optional, on by default):** repository links
  are read from the uploaded resume itself (including clickable PDF links),
  each repo's README is fetched, real screenshots (badges/icons filtered)
  are embedded into the project cards, and Live Demo links are added when
  present in the README or next to the repo link in the resume. Screenshots
  and photo are embedded as data URIs, so the downloaded standalone HTML
  keeps them offline. Fully dynamic per user — nothing is hardcoded; a
  resume with no GitHub links just generates without enrichment.

## Update — 16 Dec 2026 (grouping, themes, DOCX, measured timings)

- **One entry = one card:** the parser now groups each project / job /
  school into a single structured entry (`title`, `subtitle`, `details`).
  Bullet lines and wrapped continuation lines belong to their entry,
  duplicate lines and duplicate links are removed, PDF font glyphs are
  stripped, and skill categories from the resume are preserved
  (e.g. *Languages*, *Frameworks*). Counters count real entries, not lines.
- **Themes & layouts:** existing **Orange, Blue, Purple** themes retained,
  plus Rodic Navy (default) and 14 premium combinations (Arctic Blue,
  Royal Purple, Charcoal Ember, Midnight Mint, Cosmic Violet, Ocean
  Breeze, Obsidian Gold, Sunset Luxe, Rose Amethyst, Emerald Forest,
  Emerald Teal, Crimson, Indigo, Slate). Layouts: Modern, Minimal,
  Bento Grid, Editorial. Light/dark mode included. Switching is instant
  CSS variables — no re-upload, no re-processing — and the choice is
  remembered in the generated portfolio.
- **DOCX support:** `.docx` resumes are parsed with the Python standard
  library (`zipfile` + XML), no extra dependency.
- **Measured timings:** the API returns real per-stage timings
  (`timings_ms.extract / parse / total`) and the UI shows them. Local
  end-to-end on three real resumes: 27–187 ms server-side; generated
  HTML ≈ 17–19 KB without photo/screenshots.
- **Tests:** `python -m unittest discover -s tests` (or `python -m pytest tests/ -q` if pytest is installed) — **all tests pass**, including
  grouping/dedupe regression tests, all 24 themes × 4 layouts, DOCX
  extraction, missing-section hiding and the error-code suite.
- **Architecture:** deterministic heuristic parsing (no LLM calls), one
  reusable template rendered from structured JSON, in-memory processing,
  nothing stored. Known limitation: scanned/image PDFs have no OCR and
  return a clear error asking for a text-based resume.

```mermaid
flowchart TD
    A[Upload PDF/DOCX] --> B{Valid file?}
    B -->|No| C[Friendly error 400/413/415/422]
    B -->|Yes| D[Extract text]
    D --> E[Group into structured JSON]
    E --> F[Render themed portfolio]
    F --> G[Preview / Download HTML]
```

### Visual update — 16 Dec 2026

- Landing page: aurora/grid backdrop, floating orbs, glass browser-style portfolio preview, visual feature cards and hover-lift steps.
- Generated portfolio: animated skills marquee, gradient project covers, skill-category count badges and honest count-based meters, animated stat counters, scroll-progress bar and back-to-top button.
- All visuals are generated from the uploaded resume data; no fake screenshots, photos, skills or metrics are invented.

## Charts & photo visuals — 16 Dec 2026

Generated portfolio now includes an honest skill-category donut chart with legend, category-strength bars, profile-at-a-glance bars (real resume counts only), a gradient-ring profile photo card (initials avatar when no photo is uploaded), and project screenshot covers with a gallery when GitHub README screenshots exist.

## Premium multi-colour themes — 16 Dec 2026 (evening upgrade)

Six new 2–3 colour combination themes were added on top of the existing
18 (Orange / Blue / Purple and Rodic Navy retained), for **24 themes**
total, each switchable instantly in the app and inside the generated
portfolio, in light and dark mode:

| Theme | Palette |
|---|---|
| Royal Blue × White | `#102A56` · `#FFFFFF` · `#3985FF` |
| Charcoal × Orange | `#202124` · `#FF8A35` · `#F5F5F5` |
| Ivory × Champagne Gold | `#FAF7F0` · `#C6A15B` · `#292929` |
| Emerald × Cream | `#145B48` · `#F7F3E8` · `#D7A95B` |
| Deep Purple × Lavender | `#35205D` · `#E8DFFF` · `#FFFFFF` |
| Midnight × Cyan | `#101D35` · `#35D5E8` · `#F5F8FC` |

Charts remain honest: the skill-category donut, category-strength bars
and profile-at-a-glance bars are computed only from the uploaded
resume's real counts — no illustrative percentages are shown as the
candidate's data. Project covers use real GitHub README screenshots
when available and a gradient initials cover otherwise; no AI/stock
image is ever presented as a real screenshot or profile photo.

## Production QA pass — 16 Dec 2026 (exhaustive testing)

- **49 automated tests** (`python -m unittest discover -s tests`): parser,
  grouping, themes×layouts (24×4), photo/GitHub, API error codes,
  concurrency isolation, XSS/attribute-injection, DOCX zip-bomb guard,
  frontend safety markers. (Earlier pytest-style tests are now also
  discovered by unittest.)
- Bugs found & fixed in this pass: one-skill-per-bullet resumes lost
  skills; duplicate skills across categories made chart totals disagree
  with skill counts; project tech-stack/subtitle lines fragmented into
  extra cards; description sentences became project cards; photo/repo/
  screenshot attributes were not fully validated; DOCX decompression was
  uncapped; a dead `#contact` link could render; a stored theme could
  override the selected theme in downloaded HTML; mobile nav had no menu
  and could overflow at 360px; chart/card grids could overflow at 320px;
  theme/layout selects did not update the preview (now instant, no
  re-upload); popup-blocked "Open in New Tab" crashed silently; preview
  iframe is now sandboxed.
- Local E2E: health, home, 404, and 20 multipart uploads of the sample
  resume (p50 ≈ 8 ms local latency, server extract+parse ≈ 5 ms).
- Known limitations: no OCR for scanned PDFs (clear 422 error); heuristic
  parser can still misgroup exotic multi-column layouts; repo screenshots
  predate the latest UI.
