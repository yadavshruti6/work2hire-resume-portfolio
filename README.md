# Resume → Portfolio Generator

Upload a **PDF or DOCX resume** and instantly get a polished, responsive
**portfolio website** — extracted, structured and designed automatically,
with **no manual data entry and no invented details**. The result is one
standalone HTML file that works fully offline.

**Live demo:** https://work2hire-resume-portfolio.vercel.app
**Repository:** https://github.com/yadavshruti6/work2hire-resume-portfolio

![Landing page](screenshots/01-landing-desktop.png)

## What it does

1. **Upload** a resume (PDF/DOCX, up to 4 MB, up to 20 pages) by
   drag-and-drop, file picker, or paste. Optional profile photo
   (JPG/PNG/WebP, up to 1.5 MB; resume + photo together ≤ 4.3 MB).
   No file handy? **Try sample resume (fictional)** runs the full flow on a clearly
   labelled fictional sample (Alex Sharma).
2. **Extract & structure** — name, headline, summary, skills (grouped by
   category), experience, projects, education, achievements and links are
   parsed into clean data. One entry = one card; bullets and wrapped lines
   are grouped; duplicates are removed; missing sections are omitted,
   never filled with invented content.
3. **Customise** — 24 colour themes × 4 layouts (Modern, Minimal,
   Bento Grid, Editorial) × light/dark, with a visual theme studio
   (search, favourites, surprise-me, custom accent colour), section
   visibility toggles and density control. Switching is instant, in the
   preview and inside the downloaded file.
4. **Style studio** — after generation, search/filter all 24 themes by
   category (Minimal / Professional / Creative / Developer / Dark); every
   card is previewed with your own extracted name, headline and skills.
   A sticky action bar keeps the selected theme + layout and the
   Download / Open actions in reach, especially on mobile. A processing
   modal shows honest stages: real upload %, then extraction, then
   generation — a stage is only marked done when it really finishes.
5. **Preview & download** — device-width preview (desktop/tablet/mobile),
   fullscreen, zoom, copy HTML, print, or download one standalone HTML
   file (no CDN, no webfonts, no external requests) named after the
   candidate.

![Theme studio](screenshots/02-theme-studio.png)

## Highlights

- **Honest charts** — skill-category donut (with a screen-reader data
  table), category bars and profile counts computed only from the
  extracted resume. No fake statistics, ever.
- **Real project imagery (opt-in)** — GitHub enrichment reads only
  repositories linked in the resume (or a URL you paste), embeds actual
  README screenshots (badged "Real GitHub screenshot") and live-demo
  links, within a 2.5 MB total image budget. Without a screenshot, a
  clean gradient cover badged "Illustration" is shown — never a fake
  screenshot.
- **Extraction summary** — counts, sections detected/missing, links
  found and heads-up warnings after every generation, powered by the
  structured profile JSON in the API response.
- **Private by design** — processing happens in memory; nothing is
  stored, no account, no database. Favourites/mode preferences live in
  your browser's localStorage on the landing page only — the generated
  portfolio contains no storage code.
- **Accessible & responsive** — skip links, visible focus states,
  keyboard shortcuts (`/` upload, `T` surprise theme, `G` generate),
  reduced-motion support, content visible even if JS fails, and
  light-mode theme accents verified at WCAG AA contrast (≥ 4.5:1).
- **Generated portfolio extras** — active-section nav, mobile menu,
  skill filter/search, experience timeline with date badges, project
  tech chips, copy-email button, print stylesheet, favicon and
  Open Graph tags from the real profile.

![Generated portfolio (sample data)](screenshots/03-generated-portfolio.png)

## Run locally

Requires Python 3.10+.

```bash
pip install -r requirements.txt
python app.py
# open http://localhost:8000
```

`PORT` env var overrides the port. Health check: `GET /health` →
`{"status": "ok"}`.

## Tests

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

78 tests: parser grouping/dedupe, DOCX extraction and zip-bomb guard,
API error codes (400/413/415/422), combined upload budget, GitHub
image budget, XSS escaping, all 24 themes × 4 layouts rendering,
light-mode AA contrast, theme-switch regression, 20 synthetic resumes
end-to-end, concurrency isolation, frontend markers, sticky-bar clearance,
section renumbering, query-string routing, and sample-data counts.

## Architecture

```
index.html            Landing page (byte-identical copy in templates/)
templates/index.html  Served by app.py locally
app.py                Local dev server (stdlib http.server)
api/generate.py       Vercel serverless function: POST /api/generate
parser.py             PDF/DOCX text extraction + resume parsing
portfolio.py          Structured profile -> standalone portfolio HTML
github_enrich.py      Opt-in GitHub README screenshot enrichment
sample/               Fictional sample resume + generated portfolio
screenshots/          Real screenshots of the current UI
tests/                unittest suite
vercel.json           Vercel function config (includes parser/portfolio/enrich)
```

No build step, no frontend framework, no chart library: vanilla
HTML/CSS/JS on the frontend, Python standard library + `pypdf` on the
backend. The same `generate()` logic powers both the local server and
the Vercel function.

### Workflow

```mermaid
flowchart LR
    A[Upload PDF/DOCX] --> B[Validate type/size]
    B --> C[Extract text]
    C --> D[Parse into structured profile]
    D --> E[Optional: photo + GitHub screenshots]
    E --> F[Render portfolio HTML]
    F --> G[Preview / customise / download]
```

### API

`POST /api/generate` (multipart/form-data):

| Field | Required | Notes |
|---|---|---|
| `resume` | yes | PDF or DOCX, ≤ 4 MB, ≤ 20 pages |
| `photo` | no | JPG/PNG/WebP, ≤ 1.5 MB (resume + photo ≤ 4.3 MB) |
| `theme` | no | One of the 24 theme keys (default `rodic`) |
| `layout` | no | `modern` / `minimal` / `bento` / `editorial` |
| `enhance` | no | `1` to enable GitHub screenshot enrichment |
| `github_url` | no | Extra repository URL to enrich from |

Response `200`: `{ profile, portfolio_html, timings_ms, processing_ms }`
where `timings_ms` reports real server extract/parse/total times.
Errors are JSON `{ error }` with honest status codes: `400` missing or
empty file, `413` too large (including the combined budget), `415`
unsupported/invalid file or photo type, `422` corrupted,
password-protected, scanned (no text) or over-page-limit documents.
Internal errors return a generic `500` without leaking details.

## Deployment

Deployed on Vercel: static `index.html` plus the Python serverless
function in `api/generate.py` (`vercel.json` bundles `parser.py`,
`portfolio.py` and `github_enrich.py` into the function). No
environment variables or secrets are required. Upload limits are set
below Vercel's ~4.5 MB request-body cap, which is why the combined
resume + photo budget is 4.3 MB.

## Limitations (honest list)

- Scanned/image-only PDFs have no extractable text and are rejected
  with a clear message (no OCR).
- Password-protected PDFs must be unlocked before upload.
- The parser is heuristic: exotic multi-column layouts may group some
  entries imperfectly. Standard single-column resumes work best.
- GitHub enrichment needs network access and public repositories; it
  degrades gracefully to the plain portfolio on any failure.
- There is deliberately no account system, database or hosting of
  generated portfolios — the output is a file you own.

## Assessment mapping

Built for the Work2Hire Full Stack Technical Assessment
(IIIT Kota): end-to-end functionality (upload → parse → generate →
download), UI/UX and portfolio design (24 themes, 4 layouts,
light/dark, charts), backend/API integration (validation, error codes,
timings, GitHub enrichment), code quality (small focused modules,
78 tests), and documentation (this README, real screenshots, sample
files).

![Style studio — themes previewed with your own data](screenshots/05-style-studio.png)

![Processing modal — honest stages](screenshots/06-processing-modal.png)

![Mobile landing](screenshots/04-landing-mobile.png)


## Preview iframe & sandboxing

The generated portfolio is previewed in an `<iframe srcdoc>` with
`sandbox="allow-scripts allow-same-origin allow-popups
allow-popups-to-escape-sandbox"`. `allow-same-origin` is deliberate:
the srcdoc is our own generated HTML, every resume value inside it is
HTML-escaped on the server, links are restricted to http(s), and images
to validated data URIs — the only scripts that run are the portfolio's
own theme/layout/menu code. Same-origin previewing composites reliably
in every browser (an opaque-origin srcdoc frame renders blank white in
some), exposes the preview to assistive technology, and lets the Print
button work. Reveal animations also have a timeout fallback, so
portfolio content can never stay hidden if IntersectionObserver does
not fire inside the frame.
