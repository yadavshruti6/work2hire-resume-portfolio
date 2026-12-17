# Portfolio Studio — YOUR WORK DESERVES A PLACE BEYOND YOUR RESUME.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/tests-5403%20passing-brightgreen)
![Themes](https://img.shields.io/badge/themes-30%20%C3%97%204%20layouts-C6A15B)
![Dependencies](https://img.shields.io/badge/dependencies-pypdf%20only-blue)
![Offline output](https://img.shields.io/badge/output-standalone%20HTML%2C%20works%20offline-8C5A24)

> **Live demo:** https://work2hire-resume-portfolio.vercel.app ·
> **Repository:** https://github.com/yadavshruti6/work2hire-resume-portfolio
>
> **Fastest way to evaluate it:** open the live demo and tap **“See it work on a sample resume”** on the first screen — a complete portfolio appears in seconds, no file needed. Then try your own PDF/DOCX, switch themes, and download the standalone HTML.

## Problem statement

A resume is a flat document; recruiters skim it in seconds and it cannot
show projects, design sense, or working links the way a personal website
can. Building that website by hand means re-typing everything already in
the resume. Portfolio Studio closes the gap: upload the resume you already
have and get a polished, responsive portfolio website generated from its
actual contents — no manual data entry, nothing invented, missing sections
omitted — as one standalone HTML file you own and can host anywhere or
open offline.

## Tech stack

| Layer | Technology | Why |
|---|---|---|
| Frontend | Vanilla HTML/CSS/JS, single file, no build step | Zero tooling, instant load, works offline |
| Backend (local) | Python 3.10+ standard-library HTTP server (`app.py`) | No framework needed for two JSON endpoints |
| Backend (production) | Vercel Python serverless functions (`api/`) | Same `generate()` logic, deploy = static + functions |
| PDF extraction | `pypdf` (only dependency) | Reliable text extraction, small footprint |
| DOCX extraction | Python `zipfile` + XML parsing (stdlib) | No extra dependency, zip-bomb guarded |
| Rendering | Server-side HTML generation (`portfolio.py`), inline SVG/CSS | Downloaded file needs no CDN, fonts, or network |
| Tests | `unittest` (5403 tests) | Stdlib + pypdf (pip install -r requirements.txt) |

The assessment allows any technology stack; see the stack-choice note at
the end of this README for why this zero-build stack was chosen.

**Your Portfolio Studio** is a premium, developer-focused resume-to-portfolio
studio. Upload a **PDF or DOCX resume** and turn your experience into a
digital presence: a polished personal website with your experience, projects,
skills and achievements together in one professional space — extracted,
structured and designed automatically, with **no manual data entry and no
invented details**. One resume. A complete professional presence. The result
is one standalone HTML file that works fully offline.

Its visual identity is a signature pair. **☀ Light — Cream Gold:**
bright warm cream/ivory (`#faf3e3`) surfaces, beige/taupe and soft
gold-brown (`#8c5a24`, `#96682e`) accents and buttons, serif display
headings, soft rounded cards and arch decorative shapes. **🌙 Dark — Midnight Gold:**
black (`#0a0908`) surfaces, champagne gold (`#e7c58b`, `#c6a15b`)
accents and gold buttons, serif headings and arch shapes. Before a
choice is tapped, the page follows `prefers-color-scheme` into the same
pair; the visible **☀ Light / 🌙 Dark** toggle is in the nav, and
text/background pairs in both appearances meet WCAG AA contrast (≥ 4.5:1).

![Landing page — Cream Gold Light, final build](screenshots/20-landing-botanical-final.png)

![Landing page — Midnight Gold Dark, final build](screenshots/21-landing-dark-final.png)

The botanical watercolour that frames the whole landing page is original
procedural SVG drawn in code — corner sweeps whose vines share one corner
point, feathery palm fronds, and tall stems fanning from a single base on
the bottom edge, with gradient washes, veins and translucent ghost leaves.
Sections reuse the same four motifs, so the page reads as one synced
design and stays light (the whole page is about 54 KB gzipped). It is not
a stock image or an external asset, and it lives only on the landing
page; generated portfolios keep their own clean themes.

There are exactly **30 themes**, built from 30 premium palettes
(Background | Primary | Secondary | Accent, exact codes in the table
below; readable text/surface variants are derived for contrast while
keeping each palette's identity). The signature themes **are** palette
entries renamed/merged, with the signature light theme warmed to
**Cream Gold** (default; bright cream/ivory + beige/taupe/gold-brown,
serif, arch motif, warm dark-brown variant), Black Gold = **Midnight Gold** (black + champagne gold,
serif, arch photo frame, gold buttons, ivory light variant), Champagne =
Warm Editorial, Emerald = Forest Green × Mint, Lavender = Lavender ×
Purple, Mocha = Midnight Mocha – Ice Cream Edition, Navy = White × Navy
Blue, Orange = Black × Orange (Solar Energy merged in), Cobalt =
Cobalt Glass, Cyber Teal = Cyber Tech (Emerald AI merged in), Cosmic
Violet = Iridescent Glow. Every theme carries an original pure-SVG hero
motif (arch-cream, arch-gold, rings, arch, blob, leaves, circle,
mountain, sandstone arch, floral, geometric, aurora, circuit) with
matching photo-frame shapes, floating skill badges, skill icon tiles,
project image cards, a real-count stats band and a CTA band — no
external images, works offline in the download, light and dark.

| Theme (id) | Palette | Background | Primary | Secondary | Accent |
|---|---|---|---|---|---|
| Cream Gold (`cream-gold`, default) | Cream Gold | `#F8F1E3` | `#C6A15B` | `#EAD9B8` | `#33261a` |
| Midnight Gold (`midnight-gold`) | Black Gold | `#0B0B0B` | `#D4AF37` | `#F5E6C8` | `#8C6A2F` |
| Warm Editorial (`ivory-champagne`) | Champagne | `#171411` | `#C6A477` | `#F3E7D3` | `#FFF7EA` |
| Royal Burgundy (`royal-burgundy`) | Royal Burgundy | `#3B101C` | `#8E3548` | `#E8CFC4` | `#D5A66F` |
| Forest Green × Mint (`emerald-forest`) | Emerald | `#082B22` | `#0E6B50` | `#D6C18A` | `#F4EFE2` |
| Midnight Silver (`midnight-silver`) | Midnight Silver | `#101820` | `#AAB7C4` | `#E5E9EF` | `#526579` |
| Bronze (`bronze`) | Bronze | `#211711` | `#A66A43` | `#E6C7A8` | `#F4E8D8` |
| Dusty Rose (`dusty-rose`) | Dusty Rose | `#FAF3F1` | `#C58F91` | `#E8C9C5` | `#75505A` |
| Lavender × Purple (`deep-purple-lavender`) | Lavender | `#F8F5FF` | `#9B8BC5` | `#DCD3F0` | `#44376B` |
| Midnight Mocha (`midnight-mocha`) | Mocha | `#F5EDE4` | `#98745C` | `#D5BBA5` | `#493329` |
| Powder Blue (`powder-blue`) | Powder Blue | `#F1F7FA` | `#8BB8D0` | `#C7DFEA` | `#31566E` |
| Olive (`olive`) | Olive | `#F6F0DF` | `#73784C` | `#D7C69A` | `#39402A` |
| Blue × White (`royal-blue-white`) | Navy | `#0B1F3A` | `#2457A6` | `#DCE6F2` | `#55B7E8` |
| Slate Cyan (`slate-cyan`) | Slate Cyan | `#17212B` | `#526779` | `#D9E3EA` | `#25C6DA` |
| Graphite (`graphite`) | Graphite | `#20272A` | `#63866B` | `#D5E2D5` | `#A6D17B` |
| Cobalt Glass (`blue`) | Cobalt | `#142B62` | `#315DCE` | `#E9EEFF` | `#7DADFF` |
| Indigo (`indigo`) | Indigo | `#20213D` | `#6869A8` | `#DADCF0` | `#A9B8D8` |
| Teal Navy (`teal-navy`) | Teal Navy | `#082D35` | `#087F8C` | `#C8E6E8` | `#44D6C5` |
| Neon Purple (`neon-purple`) | Neon Purple | `#160B2B` | `#7C3AED` | `#D8B4FE` | `#F472B6` |
| Cyberpunk (`cyberpunk`) | Cyberpunk | `#100C24` | `#00F5D4` | `#FF2E93` | `#F9F871` |
| Terracotta (`terracotta`) | Terracotta | `#F7E9DD` | `#B65F46` | `#D9A58D` | `#63392D` |
| Black × Orange (`charcoal-orange`) | Orange | `#171717` | `#F97316` | `#FED7AA` | `#FDBA74` |
| Mustard (`mustard`) | Mustard | `#17291F` | `#D4A72C` | `#E8D9A9` | `#78966A` |
| Coral (`coral`) | Coral | `#F8F4EF` | `#087E8B` | `#FF766B` | `#F3C7AE` |
| Cyber Tech (`midnight-cyan`) | Cyber Teal | `#031824` | `#00D6C9` | `#0B5365` | `#7CFFCB` |
| Deep Space (`deep-space`) | Deep Space | `#080B20` | `#6554F0` | `#252D60` | `#00C8FF` |
| Arctic (`arctic`) | Arctic | `#EAF5FA` | `#287FA5` | `#B8DFEF` | `#173D59` |
| Neon Lime (`neon-lime`) | Neon Lime | `#101810` | `#A3FF12` | `#3B6633` | `#E3FF9B` |
| Iridescent Glow (`cosmic-violet`) | Cosmic Violet | `#170F2E` | `#9B5DE5` | `#37265B` | `#00F5D4` |
| Digital Red (`digital-red`) | Digital Red | `#15151B` | `#F04452` | `#57313C` | `#FFB4A2` |

## What it does

1. **Upload** a resume (PDF/DOCX, up to 4 MB, up to 20 pages) by
   drag-and-drop, file picker, or paste. Optional profile photo
   (JPG/PNG/WebP, up to 1.5 MB; resume + photo together ≤ 4.3 MB).
   No file handy? **Try the Demo** runs the full flow on a clearly
   labelled fictional sample (Kabir Malhotra).
2. **Extract & structure** — name, headline, summary, skills (grouped by
   category), experience, projects, education, achievements and links are
   parsed into clean data. One entry = one card; bullets and wrapped lines
   are grouped; duplicates are removed; missing sections are omitted,
   never filled with invented content.
3. **Customise** — 30 colour themes × 4 layouts (Modern, Minimal,
   Bento Grid, Editorial) × light/dark, with a visual theme studio
   (search, favourites, surprise-me, custom accent colour), section
   visibility toggles and density control. Switching is instant, in the
   preview and inside the downloaded file.
4. **One theme gallery** — a single Design Studio gallery ("Your work. Your aesthetic. Your rules.")
   section (no duplicate style pickers). All 30 themes are preserved:
   the **top 20 are featured first** (Black × Orange, Blue × White,
   Lavender × Purple and Forest Green × Mint lead) and the remaining 10 sit behind
   **Explore More Themes**. Search/filter by category (Minimal /
   Professional / Creative / Developer / Dark) or favourites searches all
   30; every card is a distinct identity preview (motif shape, palette,
   identity line) previewed with your own extracted name, headline and
   skills after generation.
   A sticky action bar keeps the selected theme + layout and the
   Download / Open actions in reach, especially on mobile. Generation has
   no modal, popup, progress screen or skeleton: the Build button itself
   shows a tiny spinner + "Creating…", then the portfolio appears directly.
5. **Preview & download** — device-width preview (desktop/tablet/mobile),
   fullscreen, zoom, copy HTML, print, or download one standalone HTML
   file (no CDN, no webfonts, no external requests) named after the
   candidate.

![Theme studio](screenshots/02-theme-studio.png)

## Highlights

- **Every valid link is clickable** — GitHub, LinkedIn, live demos,
  portfolio, `mailto:` and `tel:` links work in the preview and in the
  downloaded file. Bare domains (`github.com/you`) and `http://` links
  are normalized to `https://`; dangerous schemes (`javascript:`,
  `data:`…) are rejected. Project cards get **GitHub** / **Live Demo**
  buttons from sanitized URLs found in the resume.

- **Honest charts** — skill-category donut (with a screen-reader data
  table), category bars and profile counts computed only from the
  extracted resume. No fake statistics, ever.
- **Real project imagery (opt-in)** — GitHub enrichment reads only
  repositories linked in the resume (or a URL you paste), embeds actual
  README screenshots (badged "Real GitHub screenshot") and live-demo
  links, within a 2.5 MB total image budget.
- **Auto-generated project visuals (default for every project)** — each
  project automatically gets its own project-specific dashboard visual,
  generated at render time from its name, description and tech stack
  (e.g. an agriculture project gets crop-analytics / irrigation /
  weather / IoT-telemetry / AI-prediction panels; an attendance system
  gets a face-recognition dashboard; a Kanban app gets a task board).
  21 domain styles, seeded so every project's chart shapes and hue are
  unique yet deterministic, embedded inline as SVG — no external image
  service, no API key, works offline in the preview and in the
  downloaded standalone HTML. Uploaded screenshots and real GitHub
  screenshots override the generated visual, which stays honestly
  badged "Illustration" — never presented as a real screenshot, and
  with no invented statistics or claims.
- **Tech-specific skill badges** — skills render with recognizable
  original inline-SVG badges (cyan React atom, black Next.js circle,
  green Node.js hexagon, MongoDB leaf, AWS wordmark with orange smile
  arrow, Docker whale, blue TypeScript / yellow JavaScript squares,
  Tailwind waves, Figma shapes and 40+ more) in skill tiles, skill
  chips, project tech chips and project covers. Unknown skills get a
  coloured initials chip. No icon CDN — badges work offline in the
  downloaded file.
- **Reference-rich generated visuals** — the candidate's actual top
  skills (up to five, de-duplicated) float as decorative tech badges
  around the hero photo/avatar with a gentle animation that respects
  reduced-motion; the about section shows the resume's own summary
  as clean copy (the real uploaded photo appears once, in the hero —
  no placeholder illustration reserves empty space); and an icon stats band above the CTA band shows real section counts
  only (skills / projects / experience / education / achievements) —
  never invented percentages or years. Richest in the signature pair —
  Cream Gold light (bright cream/ivory, gold-brown, arch photo, warm-brown
  CTA band) and Midnight Gold dark (black, champagne gold, arch photo,
  gold buttons) — and in the Lavender × Purple light variant; the
  structures work in all 30 themes, light and dark.
- **Your project photos** — after generation, add a screenshot or
  photo to each project (JPG/PNG/WebP, ≤ 1.5 MB each, ≤ 6 MB total).
  It replaces that project's illustration cover in the preview,
  download, full preview and copied HTML, survives theme/layout
  switching and Review-Profile edits, and Remove restores the original cover. Images are
  embedded in your downloaded file and never uploaded to a server.
- **Extraction summary** — counts, sections detected/missing, links
  found and heads-up warnings after every generation, powered by the
  structured profile JSON in the API response.
- **Private by design** — processing happens in memory; nothing is
  stored, no account, no database. Favourites and Light/Dark preferences live in
  your browser's localStorage on the landing page only — the generated
  portfolio contains no storage code.
- **Accessible & responsive** — skip links, visible focus states,
  keyboard shortcuts (`/` upload, `T` surprise theme, `G` generate),
  reduced-motion support, content visible even if JS fails, and
  Light theme accents verified at WCAG AA contrast (≥ 4.5:1).
- **Generated portfolio extras** — active-section nav, mobile menu,
  skill filter/search, experience timeline with date badges, project
  tech chips, copy-email button, print stylesheet, favicon and
  Open Graph tags from the real profile.

![Generated portfolio — Cream Gold light (sample data)](screenshots/08-generated-cream-gold.png)

![Generated portfolio — Midnight Gold dark (sample data)](screenshots/09-generated-midnight-gold.png)

## Run locally

Requires Python 3.10+. No Node, no build step, no API keys.

```bash
git clone https://github.com/yadavshruti6/work2hire-resume-portfolio.git
cd work2hire-resume-portfolio
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt   # one dependency: pypdf
python app.py
# open http://localhost:8000
```

(If you already have Python with pip available, the venv line is
optional — `pip install -r requirements.txt && python app.py` from the
repo root is enough. On systems where Python 3 is `python3`, use
`python3` in place of `python`.) To try it without a resume of your
own, click **Try the Demo**, or upload `sample/sample-resume.pdf`
(fictional).

`PORT` env var overrides the port. Health check: `GET /health` or `GET /api/health` →
`{"status": "ok"}`.

## Tests

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

5403 tests (see `REQUIREMENT-AUDIT.md` for the requirement-by-requirement audit and honest-stack note): parser grouping/dedupe, DOCX extraction and zip-bomb guard,
API error codes (400/413/415/422), combined upload budget, GitHub
image budget, XSS escaping, all 30 themes × 4 layouts rendering,
Light AA contrast, theme-switch regression, 20 synthetic resumes
end-to-end, concurrency isolation, frontend markers, sticky-bar clearance,
section renumbering, query-string routing, sample-data counts,
tech-specific skill badges (React/Next.js/MongoDB/AWS/Docker/TypeScript
and friends, distinct inline-SVG markers), the per-project photo
upload panel (validation, injection and theme-switch preservation),
the reference-rich visuals (floating top-skill badges, copy-only
about section, real-count stats band, Lavender × Purple light
richness, reduced-motion/responsive behaviour), and the Cream Gold /
Midnight Gold retheme (landing Light/Dark identity, visible ☀/🌙
toggle, system following, AA contrast in both appearances, exactly 30
palette themes with signature mapping, rich light+dark variants).

## How the studio is put together

The landing page is a single self-contained HTML file (inline CSS/JS, no
build step) that talks to one JSON API. The backend validates the upload,
extracts text, parses it into a structured profile, optionally enriches
projects with real GitHub README screenshots, and renders a standalone
portfolio HTML document from that profile. Theme/layout/Light-Dark switching is
pure CSS-variable and attribute switching, so it works identically in the
live preview and inside the downloaded file. Nothing is persisted: each
request is processed in memory and the response carries the profile, the
rendered HTML and real server timings.

## Architecture

```
index.html            Landing page (byte-identical copy in templates/)
templates/index.html  Served by app.py locally
app.py                Local dev server (stdlib http.server)
api/generate.py       Vercel serverless function: POST /api/generate-portfolio
api/health.py         Vercel serverless health check: GET /api/health
api/render.py         Vercel serverless function: POST /api/render-profile (Review-Profile edits)
404.html              Styled not-found page (Cream/Midnight aware)
DEBUGGING.md          Debugging checklist: e2e, edge files, security, bugs fixed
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

`POST /api/generate-portfolio` (alias: `POST /api/generate`, multipart/form-data):

| Field | Required | Notes |
|---|---|---|
| `resume` | yes | PDF or DOCX, ≤ 4 MB, ≤ 20 pages |
| `photo` | no | JPG/PNG/WebP, ≤ 1.5 MB (resume + photo ≤ 4.3 MB) |
| `theme` | no | One of the 30 theme keys (default `cream-gold`) |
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

All endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/api/generate-portfolio` | Upload resume (+ optional photo) → profile JSON + portfolio HTML |
| `POST` | `/api/generate` | Alias of the above |
| `POST` | `/api/render-profile` | Re-render after Review-Your-Profile edits (stateless, sanitized) |
| `GET` | `/api/health` | Health check → `{"status": "ok"}` |
| `GET` | `/health` | Alias of the above |

Example request:

```bash
curl -X POST http://localhost:8000/api/generate-portfolio \
  -F "resume=@sample/sample-resume.pdf" \
  -F "theme=cream-gold" \
  -F "layout=modern"
```

Example response (`200`) — this is the real response for
`sample/sample-resume.pdf`, with only `portfolio_html` truncated:

```json
{
  "profile": {
    "name": "Kabir Malhotra",
    "headline": "Full Stack Developer",
    "about": "Full stack developer who builds web apps with React and Python.",
    "email": "kabir@example.com",
    "phone": "+91 98765 43210",
    "links": ["https://github.com/kabirmalhotra"],
    "skills": ["React", "Python", "Node.js", "SQL", "Flask", "Git", "Docker"],
    "skill_groups": {"Skills": ["React", "Python", "Node.js", "SQL", "Flask", "Git", "Docker"]},
    "education": [{"title": "B.Tech Computer Science, Riverdale Institute, 2027",
                   "subtitle": "", "details": []}],
    "experience": [{"title": "Software Intern at Northwind Labs (2025)", "subtitle": "",
                    "details": ["Built city metrics dashboards with React and Flask."]},
                   {"title": "Frontend Intern at PixelWorks (2024)", "subtitle": "",
                    "details": ["Built React UI screens and reusable components."]}],
    "projects": [{"title": "Metro Metrics - React and Flask charts",
                  "subtitle": "", "details": []},
                 {"title": "HireBridge - job matching web app",
                  "subtitle": "", "details": []}],
    "certifications": [{"title": "AWS Cloud Practitioner", "subtitle": "", "details": []}]
  },
  "portfolio_html": "<!DOCTYPE html>... (about 114 KB, fully standalone)",
  "timings_ms": {"extract": 99.1, "parse": 2.9, "total": 106.5},
  "processing_ms": 106.5
}
```

Every section uses one shape — `{"title", "subtitle", "details": []}` — so
one job, project or school always renders as exactly one card, and the
frontend never needs per-section special cases. Timings are measured on the
server for that request; they are never hardcoded.

Real error responses:

```bash
curl -X POST localhost:8000/api/generate-portfolio -F "resume=@bad.pdf"
# 415  {"error": "That file is not a valid PDF"}
curl -X POST localhost:8000/api/generate-portfolio
# 400  {"error": "Please choose a PDF or DOCX resume"}
```

### Design decisions, and why

- **Heuristic parsing instead of an LLM.** The parser is deterministic, free,
  offline, and it cannot hallucinate a job you never had — the assessment
  explicitly says missing information must not be invented. The trade-off is
  exotic layouts, which is exactly why Review Your Profile exists: the user
  sees what was extracted and corrects it before downloading.
- **One entry shape for every section.** Grouping bugs (a date range becoming
  its own job card, "References" becoming a project) were fixed in one place,
  `parser.group_entries`, with a regression test per layout.
- **Server-rendered standalone HTML.** Themes are CSS variables and layouts
  are attributes on the same document, so the preview and the downloaded file
  cannot drift apart, and the file needs no CDN, fonts or network.
- **Standard library plus `pypdf`.** Two JSON endpoints do not need a
  framework. Fewer dependencies means a fresh clone runs with one `pip
  install`, the serverless function stays small, and there is no build step
  to break. DOCX is a zip of XML, so `zipfile` handles it with a zip-bomb guard.
- **Nothing is stored.** Each request is processed in memory; the response
  carries the profile and the HTML. That keeps privacy simple and honest, at
  the cost of hosted shareable links, which the brief does not require.
- **Validation before parsing.** Type by content, size and page limits,
  encrypted and scanned PDFs each get their own status code and message,
  because "something went wrong" helps nobody fix their file.

## Environment variables

None are required and no secrets exist in this project. The single
optional variable is documented in `.env.example`:

| Variable | Default | Purpose |
|---|---|---|
| `PORT` | `8000` | Local dev server port (`python app.py`) |

## Troubleshooting

| Symptom | Cause & fix |
|---|---|
| `422` scanned PDF | Image-only PDF has no text layer (no OCR). Export a text PDF from your resume editor. |
| `422` password-protected | Unlock the PDF before uploading. |
| `413` too large | Resume ≤ 4 MB, photo ≤ 1.5 MB, combined ≤ 4.3 MB. Compress images in the PDF. |
| `415` unsupported type | Only PDF/DOCX resumes and JPG/PNG/WebP photos are accepted. |
| Sections missing in output | They were not detected in the resume; use **Review Your Profile** to correct entries before download. Exotic multi-column layouts parse less reliably — single-column works best. |
| Port already in use | Run with another port: `PORT=8765 python app.py`. |
| GitHub screenshots missing | Enrichment is opt-in and needs public repos + network; the portfolio still generates without it. |

## Future improvements

- OCR fallback for scanned PDFs.
- Optional LLM-assisted parsing behind the same validation contract.
- More layouts and a printable one-page resume view.
- Hosted shareable links (currently the output is deliberately a file you own).

## Continuous integration

`docs/ci.yml` contains a ready GitHub Actions workflow (install, compile
check, full test suite on Python 3.12). To enable it, create
`.github/workflows/ci.yml` in the GitHub web UI and paste that file's
contents — automated pushes cannot create workflow files without the
`workflows` permission, so it is intentionally not committed under
`.github/` from here.

## License

No license has been chosen yet. Until the owner adds one, all rights are
reserved by default; do not assume MIT or any other terms. (Owner: adding
a `LICENSE` file via GitHub's "Add file" flow is a one-minute decision.)

## Deployment

Deployed on Vercel: static `index.html` plus the Python serverless
functions in `api/` (`generate.py`, `render.py`, `health.py`;
`vercel.json` bundles `parser.py`, `portfolio.py` and
`github_enrich.py` into the generate/render functions). No
environment variables or secrets are required. Upload limits are set
below Vercel's ~4.5 MB request-body cap, which is why the combined
resume + photo budget is 4.3 MB.

## Limitations (honest list)

- Scanned/image-only PDFs have no extractable text and are rejected
  with a clear message (no OCR).
- Password-protected PDFs must be unlocked before upload.
- The parser is heuristic. Single-column resumes, ALL-CAPS and decorated
  headings, date-first experience, DOCX and unicode names are all covered by
  tests, but a two-column resume whose sidebar text arrives first can still
  misplace the name — Review Your Profile is the safety net, and the app
  would rather show "Portfolio" than invent a person.
- GitHub enrichment needs network access and public repositories; it
  degrades gracefully to the plain portfolio on any failure.
- There is deliberately no account system, database or hosting of
  generated portfolios — the output is a file you own.

## Assessment mapping

Built for the Work2Hire Full Stack Technical Assessment
(IIIT Kota): end-to-end functionality (upload → parse → generate →
download), UI/UX and portfolio design (30 themes, 4 layouts,
light/dark, charts), backend/API integration (validation, error codes,
timings, GitHub enrichment), code quality (small focused modules,
5403 tests), and documentation (this README, real screenshots, sample
files).

![Style studio — themes previewed with your own data](screenshots/05-style-studio.png)


![Mobile landing](screenshots/04-landing-mobile.png)

![Landing — desktop, refined UI/UX](screenshots/10-landing-desktop-uiux.png)

![Landing — mobile, refined UI/UX](screenshots/11-landing-mobile-uiux.png)

![Generated portfolio preview — mobile (sample data)](screenshots/12-generated-mobile-uiux.png)


## Latest screenshots (17 Dec 2026 build)

![Landing page, desktop — final botanical Cream Gold](screenshots/20-landing-botanical-final.png)
*Landing (desktop, final build): botanical watercolour, Cream Gold.*

![Landing page, desktop — final Midnight Gold dark](screenshots/21-landing-dark-final.png)
*Landing (desktop, final build): Midnight Gold dark.*

![Landing page, mobile — final build](screenshots/22-landing-mobile-final.png)
*Landing (mobile, final build).*

![Landing page, desktop — premium copy, Cream Gold](screenshots/13-landing-desktop-latest.png)
*Landing (desktop): hero, upload card, labelled live demo.*

![Generated sample with Review Your Profile](screenshots/15-generated-sample.png)
*After generation: real counts, sections detected, Review Your Profile, theme studio.*

![Theme selection and review](screenshots/16-theme-review.png)
*Fine-tune the details: 30 themes previewed with extracted data.*

![Landing page, mobile](screenshots/17-landing-mobile-latest.png)
*Landing (mobile, 390 px): responsive, no horizontal overflow.*

![Botanical watercolour across every section](screenshots/19-leaves-across-sections.png)
*One synced background system: corner sweeps and rising stems in a steady cadence, soft behind the copy.*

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


## Stack-choice note

The assessment places no restriction on the technology stack. This
implementation deliberately uses a zero-build stack — vanilla HTML/CSS/JS, Python standard-library HTTP
server + Vercel serverless functions, `pypdf` extraction, and explicit
validation in `api/generate.py` — so the whole app deploys as static
files plus small functions with a single dependency, and the generated
portfolio works fully offline. The contract is the same: upload PDF →
`POST /api/generate-portfolio` → structured profile JSON + rendered
portfolio, missing sections omitted, nothing invented. No API keys
are needed; `.env` is git-ignored and `.env.example` documents the
only optional variable (`PORT`).


## Final correction audit (17 Dec 2026)

- **Review Your Profile**: after generation, name/headline/email/phone/about/
  skills/links are editable and any experience/project/education/achievement
  entry can be removed before download (`POST /api/render-profile`, stateless,
  sanitized, duplicates removed, invalid/`javascript:` links dropped).
- **Sample vs real**: the fictional Kabir Malhotra sample is labelled
  "FICTIONAL SAMPLE PROFILE" in the result; uploading a real resume clears the flag,
  so sample data never mixes into a real portfolio.
- **Typography system**: exactly two font families via tokens
  (`--font-display` Georgia serif stack, `--font-body` Inter/system stack),
  fluid `clamp()` type scale (`--fs-h1/h2/h3/body`), `--lh-tight/--lh-body`,
  `--measure:68ch`, balanced headings. System-font stacks only — no webfont
  download, so no layout shift and the downloaded file works fully offline.
- **Contrast**: all 30 themes verified AA (≥4.5:1) for text, muted and accent
  on their dark background and panel, accent darkened to AA on the light
  background, and the ink on accent surfaces (buttons, badges, initials)
  chosen per mode so it stays readable on a bright dark-theme accent;
  all 30 themes × 4 layouts render in light and dark (240 combinations) — covered by
  `tests/test_final_audit.py`.
- **Claims**: resume processed in memory, never stored/shared; the only
  outbound read is the opt-in GitHub README screenshot enhancement using
  public repo URLs from the resume. Downloaded HTML has no CDN, no webfonts,
  no tracking, no external requests (links are clickable anchors only).
