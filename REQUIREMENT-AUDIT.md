# Requirement Audit — Portfolio Studio (Work2Hire)

Honest audit of the assessment requirements against the actual
implementation. Nothing here claims evaluator marks; it records what
is implemented, how it is verified, and where the implementation
deviates or is limited.

## Honest stack

The brief (§05) places **no restriction on the technology stack** — any
frontend framework or library, any backend language or framework,
open-source parsing tools, third-party/LLM APIs and any cloud platform
are all allowed, and a database is not mandatory. It does not
recommend any particular stack. What this project actually uses:

| Layer | Actually used |
|---|---|
| Frontend | Vanilla HTML/CSS/JS, single file, no build step |
| Backend | Python standard-library HTTP server (`app.py`) + Vercel serverless functions (`api/`) |
| PDF extraction | `pypdf` (the only dependency, see `requirements.txt`) |
| DOCX extraction | Python `zipfile` + XML parsing (stdlib) |
| Validation | Explicit validation/sanitization in `api/generate.py` and `portfolio.py` |
| Tests | Python `unittest` (stdlib + `pypdf`) |

The contract is the same (upload → structured profile → rendered
portfolio → standalone download), but the stack is deliberately
zero-build so the app deploys as static files plus serverless
functions and the downloaded portfolio works fully offline. The
No framework is claimed that is not used (no React, Flask, PyMuPDF,
Node/Express or Pydantic in the app itself — those names appear only
as resume skills the parser can recognise and badge); a test
(`HonestStackQA`) guards that.

## Requirement-by-requirement

| Requirement | Status | Evidence |
|---|---|---|
| Upload PDF resume (drag-drop + browse) | Done | Landing upload card; `POST /api/generate` and `/api/generate-portfolio` |
| DOCX support (bonus) | Done | `extract_docx_text`, zip-bomb guard (5 MB document.xml cap) |
| File validation (type/size/empty/corrupt) | Done | Magic-byte checks; 400 empty, 413 oversize (>4 MB, 4.3 MB combined with photo), 415 wrong type, 422 unreadable/scanned/password/too-many-pages (>20) |
| Extract name, headline, about, education, experience, skills, projects, certifications, contact, links | Done (heuristic) | `parser.py`; section aliases, grouping (one entry = one card), dedupe |
| Structured profile JSON | Done | API returns `profile` + `portfolio_html` + timings |
| Never invent missing data; hide empty sections | Done | Section-subset tests (all 64 combinations) |
| Generated portfolio sections (hero/about/skills/experience/projects/education/achievements/contact) | Done | `render_portfolio` |
| Themes + layouts + light/dark | Done | 30 themes (20 featured + 10 Explore More), 4 layouts, light/dark/system on landing; light/dark in generated portfolio |
| Review/edit extracted profile before download | Done | `POST /api/render-profile`, sanitized + deduped |
| Sample demo clearly labelled fictional | Done | "FICTIONAL SAMPLE PROFILE" labelling; sample never mixes into real output |
| Profile photo (optional, once, larger) | Done | Magic-byte validation, 1.5 MB cap, embedded once in hero |
| Project images upload/replace/remove + embedding | Done | Per-project panel; data-URI embedding in preview + download |
| GitHub screenshot enrichment (opt-in) | Done | Only resume-linked public repos; SSRF host allowlist; embed budget |
| Download standalone HTML, offline | Done | No CDN/webfonts/tracking; inline CSS/JS/SVG; verified by offline tests |
| Every link clickable + safe | Done | `_safe_url` + `_linkify`; unsafe schemes/credentials/IP literals/invalid ports rejected; external links `target=_blank rel="noopener noreferrer"`; mailto/tel |
| Responsive, no horizontal overflow | Done | Fluid layout, hamburger nav; checked at multiple widths in prior QA |
| Accessibility basics | Done | Labels, aria-live status, focus styles, reduced-motion, AA contrast (all themes, dark + light accents) |
| Privacy: no storage of resume/photo | Done | In-memory processing only; nothing persisted server-side |
| Health endpoint | Done | `GET /health` and `/api/health` → `{"status": "ok"}` |
| README with setup/API/screenshots | Done | `README.md` |
| Debugging/QA documentation | Done | `DEBUGGING.md`, this audit |

## Known limitations (honest)

- **No OCR**: scanned/image PDFs return a clear 422 error instead of
  a fake profile.
- **Heuristic parser**: exotic resume layouts can misgroup entries;
  mitigated by Review Your Profile editing before download.
- **No accounts/database/custom domains**: not required by the brief;
  portfolios are downloaded standalone HTML files.
- **GitHub enrichment** needs public repos and network access; any
  failure degrades gracefully to the plain portfolio.
- **Theme/layout combinations** are verified programmatically
  (rendering, contrast, links, offline), not screenshot-inspected
  one by one.
- **Browser coverage**: automated tests are Python-side plus static
  landing checks; live browser verification is done separately at
  deploy time, not inside this suite.

## Test suite

- Runner: `python -m unittest discover -s tests`
- Count: see README badge / Tests section (updated each release).
- The 5000-case expansion (`tests/test_qa_4000.py`) adds distinct
  parametrized inputs: theme palette/contrast/motifs, theme×layout
  with rotating profiles, all 64 section subsets, contact subsets,
  names/headlines, skill normalization/caps/groups, project kinds and
  covers, date badges, contact link labelling, photo validation,
  XSS payloads per field, parser heading aliases × formats, contact
  extraction, skill formats, grouping, 1020 structurally varied
  synthetic resumes, URL/linkify security, tech badges/icons,
  API generate/render errors and sanitization, GitHub enrichment,
  DOCX/PDF handling, landing copy/controls/theme-data parity,
  generated names/contacts/URLs, charts/stats, and honest-stack guards.
- Every case asserts a specific expected outcome for its distinct
  input; counts are whatever `unittest` discovery reports — no
  duplicated-assertion inflation.

## Bugs found and fixed in the 5000-case pass

1. `_safe_url` accepted invalid ports (>65535, 0), malformed host
   labels (`-example.com`), single-char TLDs, and IP literals
   (`127.0.0.1`) while rejecting `localhost` — now all rejected.
2. Tech-badge false positives from substring matching:
   "Digital" → Git, "Capital"/"Rapid" → REST API, "Rustic" → Rust.
   Matching is now token-based.
3. Project-cover false positives: "Dashboard" → kanban (via "board"),
   "Domain"/"Email"/"Airport" → AI (via "ai"). Classification is now
   whole-word/phrase based.
4. Skill normalization did not dedupe Node vs Node.js (alias missing).
5. Parser dropped unicode names (José Núñez → "Your Name") and
   parenthesized phone numbers (+1 (555) …) — both now extracted;
   hyphen/apostrophe names preserved.
6. Single-letter skill "C" was dropped by the skill-length filter.
7. `_short` could exceed its length limit by the ellipsis character.
