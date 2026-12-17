# Explaining Portfolio Studio in the interview

The assessment (§06, §10) says AI tools are welcome, and the interview
checks that I understand the code, can demo it, and can make a minor
change live. This is my own walkthrough, in the order the data moves.

## The five-minute walkthrough

1. **Upload.** The user drops in a PDF or DOCX, with an optional photo.
   The page checks size and type immediately, so a bad file fails fast
   with a clear message instead of a broken page.
2. **Validation.** The server doesn't trust the browser. It re-checks
   size, page count and the actual file signature, and every failure
   comes back as a specific error — empty, too large, wrong type,
   corrupt, password-protected, or scanned.
3. **Extraction.** `pypdf` pulls text out of PDFs. DOCX files are read
   with Python's standard library, because a DOCX is a zip of XML.
   Everything happens in memory, and nothing gets stored.
4. **Parsing.** The parser splits text into sections using heading
   aliases, then extracts contact details, skills, education,
   experience, projects and certifications. If something isn't in the
   resume we hide it rather than invent it, and the Review step lets
   the user correct anything before downloading.
5. **Rendering.** The renderer turns that structured profile into one
   self-contained HTML file, with 30 themes, 4 layouts and light or
   dark. The download needs no server and makes zero external requests.

## Where things live

| File | Job |
|---|---|
| `index.html` | The whole frontend: upload, demo, review, themes, download |
| `api/generate.py` | Validation, limits, error codes, request timings |
| `parser.py` | PDF/DOCX extraction and resume text → structured profile |
| `portfolio.py` | Structured profile → standalone portfolio HTML |
| `app.py` | Local server; the same logic runs on Vercel in `api/` |
| `tests/` | 5,399 tests, including synthetic resumes end to end |

## Decisions I can defend

- **Heuristic parsing, not an LLM.** It's deterministic, free and
  offline, and it can't hallucinate a job you never had. The brief
  says missing information must not be invented, and Review Your
  Profile covers the exotic layouts a heuristic can misread.
- **One entry shape everywhere.** Every section is a list of
  `{title, subtitle, details}`, so one job or project always becomes
  exactly one card.
- **Standard library plus `pypdf`.** Two JSON endpoints don't need a
  framework. A fresh clone runs with one `pip install`.
- **Nothing is stored.** Each request lives in memory, so privacy
  stays simple and honest. The cost is hosted shareable links, which
  the brief doesn't require.

## Bugs worth talking about

- A DOCX resume with normal Word bullets produced empty project
  cards, because Word stores bullets as numbering rather than a
  glyph. The extractor now walks each paragraph in document order.
- Letter-spaced Canva templates extract as "S K I L L S" and lost
  every section. Headings are de-spaced before matching now.
- Buttons were white on a bright accent in dark themes, around
  1.1–2.5:1 contrast. An `--on-accent` token follows the mode, and
  tests check every theme against AA.
- The project illustration banner ballooned because a CSS rule
  out-specified the badge's own size. I removed generated covers
  entirely; cards stay clean unless you add a real screenshot.

## Two safe live modifications

- **Change a theme's accent colour.** Themes are data in
  `portfolio.py`, so one value recolours the whole portfolio
  consistently, and the contrast tests say whether it still passes.
- **Tighten a validation limit or its message.** For example lower
  the maximum resume size in `api/generate.py`, upload a bigger file,
  and the friendly 413 error appears right away.

Both are small, visible and hard to break, which is what you want
with an interviewer watching.

## Honest limits

Scanned PDFs have no text layer, so they get a clear 422 instead of
OCR. A two-column resume whose sidebar arrives before the name can
still misplace it; the app would rather show "Portfolio" than invent
a person, and Review is the safety net. I'd add OCR and hosted links
next, in that order.
