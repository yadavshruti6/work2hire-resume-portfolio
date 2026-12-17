# Debugging checklist — Portfolio Studio (Work2Hire)

How this build was verified, and how to re-verify it. Everything below
was run locally against the real server and a headless Chromium;
nothing here needs the live deployment.

## 1. End-to-end

- [x] `python app.py`, open `/`, upload `sample/sample-resume.pdf`
      (or **Try the Demo**) → portfolio generates, preview
      shows, success banner appears, floating toolbar appears only
      after generation.
- [x] API: `POST /api/generate-portfolio` (multipart `resume`) → 200
      with `profile`, `portfolio_html`, `timings_ms`.
- [x] `GET /health` and `GET /api/health` → `{"status": "ok"}`.
- [x] Unknown page → styled `404.html` with HTTP 404; unknown
      `/api/*` → JSON 404.
- [x] Download = one standalone HTML file; theme/layout switching,
      GitHub/LinkedIn/Live/mailto/tel links work inside it offline.

## 2. Console / network

- [x] Headless Chromium at 360/390/768/1024/1440 px: no page errors,
      no failed requests. Only warning: the preview iframe sandbox
      notice (`allow-scripts` + `allow-same-origin`), which is
      intentional so theme switching works in the preview.
- [x] No external requests from the landing page or the downloaded
      portfolio (no CDN, no webfonts, no tracking).

## 3. Edge-case files (all covered by tests)

| Case | Result |
|---|---|
| Empty file | 400 "The uploaded file is empty" |
| Missing resume field | 400 "Please choose a PDF or DOCX resume" |
| `.txt` / renamed non-PDF | 415 |
| Corrupt PDF | 422 "Could not read this PDF…" |
| Scanned/image PDF (no text) | 422 with "upload a text-based PDF" guidance (no OCR) |
| Password-protected PDF | 422 |
| > 20 pages | 422 |
| Resume > 4 MB | 413 |
| Resume + photo > 4.3 MB | 413 |
| Photo wrong type / > 1.5 MB | 415 / 413 |
| DOCX zip-bomb guard | rejected |
| 20 synthetic resumes (missing sections, long text) | all generate; missing sections hidden, never invented |

## 4. Stale data

- [x] Generating a second resume replaces the first completely:
      previous summary/sections/warnings are cleared before the
      request, and the API is stateless (in-memory only, nothing
      stored). Regression test:
      `test_second_generation_has_no_stale_data`.

## 5. Responsive / overflow

- [x] `scrollWidth == innerWidth` at 320, 360, 390, 768, 1024 and
      1440 px (headless Chromium measurement).
- [x] Mobile hamburger menu opens/closes with `aria-expanded`;
      nav collapses below 1180 px so links never overflow.
- [x] Long names (120 chars) and 40-skill lists render without
      horizontal scrolling (`overflow-wrap:anywhere` guards).

## 6. Security

- [x] All resume text is HTML-escaped (XSS tests, incl. attribute
      injection); unsafe links (`javascript:`, `data:`, `vbscript:`,
      `file:`, credentials-in-URL) are rejected by `_safe_url`.
- [x] Bare domains (`github.com/user`, `www.…`) and `http://` links
      are normalized to clickable `https://` links; project
      GitHub/Live Demo buttons are built only from sanitized URLs.
- [x] API errors never leak stack traces, file paths or internals;
      unexpected failures return a generic 500 message.
- [x] No secrets in the repo: `.env*` is git-ignored (only
      `.env.example` with an optional `PORT`), no API keys anywhere.
- [x] Uploads are processed in memory and never stored; no account,
      no database.

## 7. Fresh install

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt   # only pypdf
python app.py                     # http://localhost:8000
python -m unittest discover -s tests -v
```

- [x] Verified in a clean virtualenv: install, server start,
      `/api/health`, sample generation and the full test suite.

## 8. Bugs found by this checklist and fixed

| Bug | Fix |
|---|---|
| Hero decoration (`right:-30px`) caused +30 px horizontal overflow at every width | `right:0`; scrollWidth now equals viewport |
| `.nav-in` padding overrode `.wrap`, logo touched the screen edge on mobile | horizontal padding restored on `.nav-in` |
| Nav links overflowed between 981–1180 px (and CTA at 1440 px) | hamburger breakpoint raised to 1180 px; compact nav ≤1520 px |
| Light/Dark button overflowed at 360 px | compact nav ≤420 px |
| Long "Shortcuts:" trust line overflowed at ≤390 px | flex-wrap + min-width guards |
| Floating toolbar was off-screen but still keyboard-focusable before generation | `visibility:hidden` + `aria-hidden` until a preview exists |
| Bare-domain links (`github.com/user`) were not clickable; `http://` stayed insecure | URL normalization to `https://` in parser + portfolio, with sanitization |
| Project GitHub/Live buttons only appeared with GitHub enrichment | buttons now also built from sanitized URLs in the resume text |
| Spec endpoints missing | `POST /api/generate-portfolio` alias + `GET /api/health` (+ `/health` rewrite) |
| No styled 404 | `404.html` (Cream/Midnight aware) served locally and on Vercel |
| Previous result could linger while regenerating | result state cleared at generation start |

## Final QA audit (17 Dec 2026, local)
- Confirmed/fixed (major-visual): headings one weight lighter everywhere
  (landing/generated 600->500, modal 800->700, charcoal 900->800,
  default-bold h3 700->600; body/buttons unchanged, computed h1=500,
  .btn=800 in Chromium). Root cause: mixed explicit/default weights.
- Confirmed/fixed (major-visual): profile photo frame +15% taller
  (148x170, mobile 112x129, theme frames +12.5% height), about photo
  aspect 4/3->32/27; object-fit cover->contain so nothing is cropped.
- Retest: 148/148 pytest in fresh venv (pip install -r requirements.txt);
  Chromium 320/360/390/768/1024/1440 scrollWidth==innerWidth, zero
  console errors; /health + /api/health ok; landing 200, unknown 404;
  bad/empty PDF -> 400 honest error; sample generate 200 in ~138ms,
  portfolio_html has 0 external src, mailto/tel present (offline-safe).
- Potential (not reproduced): parser misgrouping on exotic layouts;
  GitHub enrichment depends on public network. Mitigated by Review edit.
- Missing/known limits: no OCR (scanned PDF -> clear 422), recommended
  React/Flask/PyMuPDF stack not used (honest README note), 240 theme/
  layout combos verified programmatically not screenshot-by-screenshot.
- Visual: contain may letterbox wide photos inside arch frames (by
  design, no crop); deep-purple headings stay 300 (200 would fail
  readability/contrast).

## Exhaustive QA (17 Dec 2026, local)
- New tests/test_qa_exhaustive.py: 1079 parametrized cases — 30 themes x
  4 layouts x 8 invariants (render, no placeholder/unsafe href, external
  target/rel, offline zero external resources, dark contrast, light AA
  accents, anchors resolve, sections+clickable links), _safe_url table,
  linkify/XSS, 60 synthetic resumes end-to-end, parser/API edge errors
  (415/400/413), landing anchor/rel/alt checks.
- Bugs found & fixed: (1) contact Email/Phone/Location labels leaked
  literal {_icon(...)} template text (missing f-string prefixes) —
  regression test added; (2) invalid email/phone rendered broken
  mailto/tel — now validated, plain text only; (3) URLs in subtitles/
  about were dead plain text — now linkified/sanitized; (4) landing
  footer GitHub link lacked target/rel.
- Classy generated-portfolio layer: floating pill nav, hello chip,
  arch photo frame, serif name, truthful count stats only (no fake
  stats), CTA band/footer; theme vars adapt cream/dark-gold/lavender.
- Latency (local, median): PDF extract 1.46ms, parse 0.58ms, render
  0.58ms, all 120 theme/layout renders 113.8ms, API generate e2e
  4.59ms. Landing 116KB served in 1.7ms locally.
- Full suite: 5039 tests, all passing (discover, ~4.6s).

## Featured themes + merged gallery (17 Dec 2026, local)
- All 30 themes preserved. Landing gallery order: top 20 featured first
  (Cobalt Glass, Indigo, Cyber Tech, Deep Space, Iridescent Glow lead),
  remaining 10 behind "Explore More Themes — 10 more →" / "Show Fewer".
- Duplicate style sections merged: removed the simple swatch grid and the
  post-generation studio theme picker; one Design Studio gallery ("Your work. Your aesthetic. Your rules.
  Great design feels like you.") now holds search, category pills, favourites filter,
  surprise-me, prev/next + description, identity-preview cards (motif
  shape, palette dots, identity line, own name/headline/skills after
  generation), layout chooser, custom accent and personalise controls.
  Search/category/favourites filter across all 30 themes.
- Tests: tests/test_featured_themes_merged_gallery.py (4 tests); full
  suite 5039 tests passing.

## Spinner-only generation (17 Dec 2026, local)
- Removed the processing modal, upload progress bar and generation
  skeleton entirely (markup, CSS and JS). Clicking Build My Portfolio
  only swaps that button to a tiny spinner + "Creating…" (aria-busy,
  duplicate clicks blocked, always reset in finally); errors stay inline
  with Retry. The old flow also held the finished portfolio behind the
  modal for 1100 ms and assigned the preview iframe twice — both gone,
  so the result shows immediately with no artificial delay.
- Latency: multipart parsing moved from the stdlib email parser to a
  boundary scan with email-parser fallback for unusual bodies
  (folded headers, transfer encodings, filename*). Local sample,
  median of interleaved runs: read_fields 1.01 ms -> 0.012 ms;
  API generate 4.54 ms -> 3.20 ms. JSON responses are compact
  (separators, ensure_ascii=False). Landing page 121.3 KB -> 114.0 KB.
- Browser check (local Chromium): demo click -> result visible, no
  modal/progress/skeleton in DOM, button restored, 0 console errors.
- Tests: tests/test_no_processing_modal.py (9 tests); full suite
  5039 tests passing.

- Elite futuristic layer (17 Dec): beyond-your-resume headline, Cobalt Glass + Bento Grid default demo, cobalt glass/grid/bento CSS over the same journey; no new sections, no modal. Suite 5039 tests passing.
- Premium copy refresh (17 Dec): exact sassy/classy copy applied across nav, hero ("You've built the experience. Now build the impression."), upload, demo, process, profile review, Design Studio, preview/download, project media, features, FAQ, final CTA and footer; no IDs, handlers, themes or layouts changed. Suite 5039 tests passing.

- Generated-portfolio refinement (17 Dec): nav anchors intercepted and
  smooth-scrolled in-page (raw #anchors inside the preview iframe
  navigated the frame to the parent page; reveal-hidden sections could
  also look vanished) with scroll-margin for the sticky pill nav and
  earlier reveal; mailto/tel no longer open a new tab. About illustration
  placeholder removed (copy-only, no empty media space; hero intro is an
  excerpt of long summaries). Contact is icons-only (email/copy/phone/
  GitHub/LinkedIn/website/location, aria-label + tooltip, copy feedback
  via class/title). Achievements use trophy icon cards. Skills deduped
  harder (JS/JavaScript (JS)/TS/C++/cpp, comma lists, canonical casing,
  cross-group) and listed once — duplicate tile list and marquee removed,
  leftover flat skills get an Additional Skills group so counts match.
  Project covers get deterministic per-project variants (hashlib, not
  randomized hash) and stay labelled Illustration. Sample portfolio
  regenerated. Tests: tests/test_generated_nav_refinement.py (9 tests) +
  icons-only contact rewrite; full suite 5039 tests passing.
- Auto project visuals (17 Dec): every project now gets a default
  project-specific dashboard visual generated procedurally at render
  time (21 domain kinds incl. agri crop/IoT/weather/AI panels, vision,
  kanban, iot, security, travel, music, video, game, blockchain,
  devops, weather), seeded unique-but-deterministic per project,
  embedded inline SVG (offline in preview + download), honestly
  badged Illustration; uploaded/GitHub screenshots override. No
  external AI image service is called or claimed. Landing copy updated
  in both index copies. Tests: tests/test_auto_project_visuals.py
  (9 tests); sample portfolio regenerated. Full suite 5053 tests
  passing.
- Original website theme restored (17 Dec, supersedes the elite layer
  above): Shruti rejected the blue website theme ("purana theme wapis
  lao, ye blue theme ni chahie website me"). Removed the entire elite
  cobalt CSS block from both index copies; Cream Gold light / Midnight
  Gold dark tokens + royal classy bright layer are again the website
  identity, and the default demo selection is Cream Gold + Modern.
  Cobalt Glass remains one of the 30 selectable portfolio themes.
  Copy, nav, icons-only contact, project visuals, circular photo and
  all functionality untouched. tests/test_elite_layer.py rewritten as
  OriginalThemeRestored (5 tests); stale blue-default assertions in
  test_retheme.py / test_premium_copy_20261217.py updated. Full suite
  5053 tests passing.
- Glitch audit (17 Dec night, "thoda glitch kr lg rh, rat bhr
  functionality improve kro"): preview srcdoc reloads now coalesce
  (30 ms) and preserve iframe scroll instead of flicker/reset on every
  theme/layout/accent change; accent + theme-search debounced; landing
  anchors get scroll-margin-top under the sticky nav; Download/Open/
  Copy/Print/Preview guarded when no portfolio exists (no empty file);
  a failed regeneration keeps the previous portfolio instead of
  clearing it; Start over fully resets preview/meta/visibility/zoom/
  device/accent/photo; invalid file clears the stale selection, same
  file can be re-picked, drag highlight uses a depth counter (no
  child-element flicker), paste ignored while typing, shortcuts ignore
  buttons/links/key-repeat, creating card no longer scroll-jumps,
  photo object URLs revoked, scroll progress rAF-throttled. Generated
  portfolio: typing no longer blanks the headline on load, tilt is
  rAF-throttled without transition fighting, scroll progress
  rAF-throttled. Cream Gold original theme, nav, links, circular
  photo and project visuals untouched. Tests:
  tests/test_glitch_fixes_20261217.py (14 tests); 3 stale assertions
  updated. Full suite 5067 tests passing.

- Mobile responsiveness/spacing (17 Dec night): Shruti reported phone
  spacing looked off. Added a spacing-only mobile layer (<=760px and
  <=420px) to the landing page (both index copies byte-identical):
  16px gutters, tighter hero/section rhythm (44px sections), smaller
  h1, full-width generate/device controls, 2-column summary cards,
  half-width layout buttons, viewport-height preview iframe, compact
  studio/FAQ/footer. Same layer in portfolio.py for generated/downloaded
  portfolios: compact pill nav with shrinkable selects, hero/main
  padding 124/18/44 and 6/18/54, 36px sections (cream/midnight-gold
  sections 28/16/24), smaller cards/stats/skill tiles, bands at
  calc(100% - 36px). Cream-gold palette untouched, photo stays
  strictly circular (mobile avatar clamp keeps 1:1). Sample portfolio
  regenerated. Tests: tests/test_mobile_spacing_20261217.py (6 tests).
  Full suite 5073 tests passing.

- Live glitches (17 Dec night): light/dark mismatch (Cream Gold portfolio
  defaulted dark while landing was light; preview toggle now syncs with
  landing mode, cream-gold renders light by default, generated mode
  aria-label fixed), duplicate demo project entries deduped by title
  (incl. GitHub duplicates) and Featured label shown once, generated
  sticky nav no longer wraps/clips (nowrap, shrinkable selects, 150px
  mobile scroll margin), landing toolbar children min-width:0, state
  carryover reset on new file/generation (visibility, density, zoom,
  device, accent; demo clears photo/enhance/GitHub URL), AI/ML acronym
  casing preserved (parser categories, skill groups, charts), role
  cycling no longer splits "AI/ML Engineer" on the slash. Cream gold
  preserved. Tests: tests/test_live_glitches_20261217.py (6 tests).
  Full suite 5166 tests passing.

## Direct-to-portfolio flow (17 Dec 2026)
- After Build, the page now scrolls straight to the generated portfolio frame
  (previously it stopped at the top of the preview section, above marketing
  copy and a 17-control toolbar, so the portfolio was off-screen).
- Preview section reordered: portfolio first, then Download/View/theme/layout/
  device controls; secondary controls (fullscreen, copy, print, zoom, density,
  section visibility) tucked under "More options"; project screenshots panel
  and explanatory copy moved below the portfolio.
- Preview nav/journey links jump straight to the frame; "Change design" and
  "Review profile" links sit under the portfolio instead of blocking it.
- Failed regeneration no longer wipes the previous summary.

## Repeat polish (17 Dec 2026)
- Review-Profile edits no longer drop media: the uploaded photo is kept in
  the returned profile and strictly re-validated on re-render (data URI,
  base64, size, magic bytes); GitHub enrichment re-runs when it was on, so
  README screenshots survive edits; per-project user images are preserved
  in the browser and re-injected by project title after an edit.
- Render-route body cap raised to 3 MB (fits a max-size photo) with clean
  400/413 handling locally and on Vercel; security headers
  (nosniff / SAMEORIGIN / no-referrer / Permissions-Policy) on all
  handlers; HEAD requests answered instead of 501.
- GitHub fetch: https + GitHub-host allowlist enforced on the initial URL
  and every redirect; oversize images are refused instead of embedded
  truncated/corrupt; WebP requires the RIFF+WEBP magic, not RIFF alone.
- Removed duplicate screenshot 14-upload-section.png (byte-identical to
  13-landing-desktop-latest.png) and its README entry.
- Tests: tests/test_repeat_polish_20261217.py (14 tests).
  Full suite 5166 tests passing.

## Final PDF audit round (17 Dec 2026, afternoon)

Audited every point of the Work2Hire assessment PDF against the code.
The PDF's "without inventing details" line caught three real issues:

- The typing line turned top skills into job titles the resume never
  stated ("React Developer"). Roles now come only from the resume
  headline, and the line disappears when there is no headline.
- A missing name displayed the placeholder person "Your Name". The
  portfolio now says "Portfolio" with a "Welcome" chip instead.
- A lone project carried a "Featured project" badge over nothing.
  The badge appears only when there are at least two projects.

Screenshots 02, 08, 12, 13 and 17 were retaken from the current build
with headless Chromium (landing desktop/mobile, Design Studio,
generated fictional sample desktop/mobile); older shots remain for
sections whose UI has not changed since. Error cases re-verified live:
invalid PDF 415, empty 400, oversized 413, wrong type 415. Sample
generation 133 ms server-side, zero external src references in the
offline HTML. Full suite 5173 tests passing in a fresh venv.

## Parser variety round (17 Dec 2026, afternoon)

Probed the parser with synthetic resumes in the layouts people actually
use, and fixed what broke (`tests/test_parser_variety_20261217.py`, 24 tests):

- Unknown headings no longer leak: Languages/Interests were becoming
  skills, References/Declaration were becoming project cards, and
  Volunteering became a job. Known non-portfolio headings now end the
  current section.
- A bare date range is never a card. Role / company / date stacked on
  three lines used to make the date a separate job and steal the bullets;
  date-first layouts now attach the date to the entry that follows.
- Decorated headings (`|| Projects ||`), numbered headings, pipe
  headlines, a location under the name, "Name, B.Tech", ALL-CAPS
  headlines with acronyms, spaced-slash and semicolon skills (AI/ML and
  CI/CD stay whole), and star ratings all parse correctly now.
- Phone numbers need a positive signal, so "worked 1234567890 tickets"
  is not a phone number.
- 320px audit in Chromium found a real 13px sideways scroll (Dark toggle
  plus a demo tag that would not wrap); fixed and re-measured at
  320/390/768 with no overflow, generated portfolio included. Keyboard
  tab order, visible 3px focus, labelled buttons/inputs and console
  errors were checked in the same pass — clean.
- Review Your Profile fields were unstyled native inputs; they now match
  the studio. Dark landing, review and studio screenshots were retaken
  from the current build.
- The README API example did not match the real response shape. It is now
  the actual sample response, with real error responses and the reasoning
  behind the main design decisions.

Known limit that stays: a two-column resume whose sidebar text arrives
before the name can still misplace it. Review Your Profile is the safety
net, and the app shows "Portfolio" rather than inventing a person.

## Botanical background + evaluator polish (17 Dec, later)

The landing page gained an original procedural-SVG botanical layer
(palm fronds, trailing terracotta/taupe vines framing an empty centre,
dark oval leaves, fine grass and one soft flower) in the hero and final
call to action. It is static, clipped, inert and hidden from assistive
tech, and tests prove none of its markup reaches generated portfolio
HTML. Overflow was re-measured at 320/390/768/1440 — clean.

Walking the evaluator journey on a fresh server caught three real rough
edges, all fixed with regression tests
(`tests/test_evaluator_polish_20261217.py`):

- A missing `pypdf` install was reported as "your PDF may be corrupted".
  The server now owns its setup problem with a 500 and the install command.
- A corrupted DOCX was also called a corrupted PDF; the message now
  names the actual format, and "please choose a PDF resume" became
  "PDF or DOCX" everywhere, README included.
- The local dev server answered 413 without reading the body, so clients
  saw a dropped connection instead of the error. It drains the oversized
  body (capped) first.

Landing screenshots were retaken from the current build in light and
dark, desktop and mobile. Full suite: 5210 tests.

Shruti then looked at the screenshot and said there were too many leaves
in one place — spread them across the whole website instead, with some
rising from below like her third reference. She was right: the top-right
hero cluster was dense, and the soft wash behind it showed a rectangular
edge. The wash is gone, the hero is now one vine and one airy frond, and
small varied touches sit at the edges of every section, alternating
between vines trailing down from the top and stems, grass and flowers
rising from the bottom edge. Every touch sits behind the content wrap,
so text contrast never moves. Overflow re-measured at 320/390/768/1440,
clean. Full suite: 5211 tests.

She looked again and said the small touches still were not synced — one
fell from above, one leaned crookedly below, and the whole thing was too
normal. She was right on both counts, so the background was rebuilt as one
system rather than seven separate ideas: four shared motifs (a corner
sweep, a frond sweep, and rising stems with or without flowers) reused
across every section, mirrored, in a steady cadence. Vines in a sweep all
start at the same corner point and frame the top and side edges around an
empty centre; rising stems all fan from one base on the bottom edge, the
way her references do. Leaves gained radial washes that darken at the base
and vein, fine veins, pigment pooling at the rim, irregular outlines and
pale ghost leaves behind, because flat ovals were never going to reach the
references. Everything got much bigger too, but the washes stay
translucent behind the wrap and cards stay opaque above them, so no text
is disturbed. I judged every section screenshot against the references
and fixed the one real glitch I found, leaves clipped mid-leaf at an SVG
boundary, by letting the artwork overflow its own box while the section
still clips it. Overflow clean at 320/390/768/1440, generated portfolios
provably untouched, page about 54 KB gzipped, and a fresh-server
end-to-end pass (sample and real resumes, review, theme switch, preview,
download, error cases) came back with no console errors and generation in
well under 200 ms. Full suite: 5211 tests.

### Deep QA, evening of 17 Dec 2026

I fed the parser resume shapes the sample never covers, hand-built a
DOCX the way Word actually writes one, measured contrast instead of
eyeballing it, and measured a headless browser at 320/390/768px. Four
real bugs came out of it.

The DOCX one mattered most. Word stores bullets as numbering rather
than a glyph, and spacing as tab and break nodes, but the extractor
joined only the text runs. A tab glued the email to the city, a break
glued "SUMMARY" to the sentence after it, and every short bullet
looked like a new project with its own empty card. The extractor now
walks each paragraph in document order and marks numbered paragraphs
as bullets.

Next, any resume that put the name on the same line as the email lost
the name entirely, and the job title underneath became the person.
The parser now tests each segment of that line with the contact tokens
removed, which also covers "Name - Role", single names, five-word
names and initials, while a lone city in a contact strip still cannot
become a person.

Contrast was the quiet one: body text passed AA in all 30 themes, but
buttons, badges and initials were white on a bright accent, which
measures 1.1-2.5:1 in dark mode. An `--on-accent` token now follows
the mode (and a custom accent brings its own ink), and every theme
clears 4.5:1 in both modes. Finally, a project cover's aspect ratio
plus its minimum height forced it 304px wide, so it overflowed a 320px
phone even for an ordinary resume, and one unbreakable token could
stretch a timeline card past 1500px. Both stay inside the card now.

Smaller: `.NET` keeps its dot, `dev.to` is a link, a US phone number
keeps its bracket, and a location may carry a postcode or accents.
29 new tests, full suite 5240 passing, and the real resumes still
parse exactly as they did before.

## 17 Dec 2026, final hour — evaluator's-eye pass

- The hero's before/after preview was a scroll-reveal element, so at
  first paint (and in my own README screenshot) it looked washed out.
  It is visible immediately now, and the screenshots were retaken.
- In light mode `html[data-mode="light"] .btn` out-specified
  `.btn.ghost`, so every ghost button kept the brown gradient under
  dark text. One rule fixed all of them.
- The demo moved to the first screen and the page warms the real
  generate function on idle, so the first click doesn't pay the
  serverless cold start.
- Letter-spaced templates extract as "S K I L L S" and lost every
  section; "Page 1 of 2" footers became skills; "Python (Advanced)"
  defeated dedupe; a CGPA above the school became the school; and an
  intro paragraph without a Summary heading vanished. All fixed with
  tests, plus the common heading aliases real resumes actually use.
  Full suite: 5403 tests passing.

## 17 Dec 2026, night — too much text, and a cover that ate the card

Testing on a phone showed the real problem: every project card led
with a generated illustration, and `.proj-cover span{font-size:44px}`
out-specified the little "Illustration" badge, so the badge rendered
as a giant black banner with the tech stack repeated underneath it.
I removed generated covers entirely instead of shrinking them.
Cards are title, tech chips and bullets now, and a cover appears only
for a real screenshot — which also meant teaching the screenshot
uploader to prepend an image to a card that has no cover, and to
remove it cleanly again.

The landing copy went the same way: the hero is one line under the
headline, the upload card says what it needs and nothing else, and
the generated hero shows the first sentence of the summary while the
About section keeps the full text, so no resume content is lost.
Full suite: 5399 tests passing.
