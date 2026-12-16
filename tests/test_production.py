"""Production-upgrade regression tests (16 Dec evening)."""
import os, re, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "api"))
from parser import parse_resume_text
from portfolio import render_portfolio, THEMES, LIGHT_ACCENTS, LIGHT_BG, contrast_ratio
from github_enrich import enrich, TOTAL_EMBED_BUDGET
from generate import generate, UploadError, COMBINED_MAX

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = ("Jane Doe\nDeveloper\njane@example.com\nSummary\nBuilds web apps.\n"
        "Skills\nLanguages: Python, Java\nFrontend: React, CSS\n"
        "Experience\nAcme Jun 2025 - Sep 2025\nIntern\n- Built things.\n"
        "Projects\nCool App (React, Flask)\n- A cool app.\n"
        "Education\nB.Tech, XYZ, 2027\nCertifications\nCloud Cert\n")

def multipart(fields):
    b = "----w2hboundary"; body = b""
    for name, (fn, data) in fields.items():
        body += f"--{b}\r\nContent-Disposition: form-data; name=\"{name}\"".encode()
        if fn: body += f"; filename=\"{fn}\"".encode()
        body += b"\r\n\r\n" + data + b"\r\n"
    return f"multipart/form-data; boundary={b}", body + f"--{b}--\r\n".encode()

class ThemeSwitch(unittest.TestCase):
    def test_apply_choice_body_anchored(self):
        html = render_portfolio(parse_resume_text(BASE), theme="deep-space", layout="modern")
        # Simulate the frontend applyChoice() replacements exactly.
        out = re.sub(r'<body([^>]*?)data-theme="[^"]*"', r'<body\1data-theme="charcoal-orange"', html, count=1)
        out = re.sub(r'<body([^>]*?)data-layout="[^"]*"', r'<body\1data-layout="bento"', out, count=1)
        self.assertIn('<body data-theme="charcoal-orange" data-layout="bento">', out)
        # CSS theme rules must be untouched (the old bug corrupted them).
        self.assertIn('body[data-theme="deep-space"]{--bg:#080B20', out)
        self.assertIn('body[data-theme="charcoal-orange"]{--bg:#171717', out)
        index = open(os.path.join(ROOT, "index.html")).read()
        self.assertIn(r"/<body([^>]*?)data-theme=", index)
        self.assertNotIn(r"replace(/data-theme=", index)

    def test_light_accents_meet_wcag_aa(self):
        for theme, accents in LIGHT_ACCENTS.items():
            for accent in accents:
                self.assertGreaterEqual(contrast_ratio(accent, LIGHT_BG), 4.5,
                                        f"{theme} {accent}")

    def test_all_48_theme_mode_renders(self):
        p = parse_resume_text(BASE)
        for t in THEMES:
            h = render_portfolio(p, theme=t, layout="modern")
            self.assertIn(f'body.light[data-theme="{t}"]', h)
            self.assertIn("donut", h)

class Budgets(unittest.TestCase):
    def test_combined_resume_photo_budget(self):
        resume = b"%PDF" + b"0" * (3 * 1024 * 1024)
        photo = b"\x89PNG\r\n\x1a\n" + b"x" * (1400 * 1024)
        self.assertGreater(len(resume) + len(photo), COMBINED_MAX)
        with self.assertRaises(UploadError) as cm:
            generate(*multipart({"resume": ("r.pdf", resume), "photo": ("p.png", photo)}))
        self.assertEqual(cm.exception.status, 413)
        self.assertIn("4.3 MB combined", str(cm.exception))

    def test_github_embedded_image_budget(self):
        big_png = b"\x89PNG\r\n\x1a\n" + b"x" * (900 * 1024)
        def fake(url, limit):
            if url.endswith("README.md"):
                return b"![Screenshot](a.png)\n![Screenshot](b.png)"
            return big_png
        links = [f"https://github.com/alice/repo{i}" for i in range(6)]
        got = enrich(links, fetcher=fake)
        total = sum(len(s) for g in got for s in g["screenshots"])
        self.assertLessEqual(total, TOTAL_EMBED_BUDGET)
        self.assertGreater(total, 0)
        # First-screenshot-per-repo priority: no repo gets 2 while another has 0
        counts = [len(g["screenshots"]) for g in got]
        if 0 in counts:
            self.assertLessEqual(max(counts), 1)

class GeneratedQuality(unittest.TestCase):
    def setUp(self):
        self.html = render_portfolio(parse_resume_text(BASE))

    def test_neutral_titles_and_no_invented_claims(self):
        for banned in ("Engineer first", "Proof, not promises",
                       "A stack I have actually shipped with",
                       "Built end-to-end, deployed for real"):
            self.assertNotIn(banned, self.html)
        for title in ("About me", "Technical skills", "Selected projects",
                      "Achievements &amp; certifications", "Get in touch"):
            self.assertIn(title, self.html)

    def test_accessibility_and_offline(self):
        self.assertIn('class="skip"', self.html)
        self.assertIn(":focus-visible", self.html)
        self.assertIn('class="sr-only"', self.html)  # chart data table
        self.assertIn("Skills by category</caption>", self.html)
        self.assertIn("@media print", self.html)
        self.assertIn('rel="icon"', self.html)
        # Standalone: no external scripts/styles/images/fonts.
        self.assertNotIn('<script src=', self.html)
        self.assertNotIn('<link rel="stylesheet"', self.html)
        self.assertIsNone(re.search(r'<img[^>]+src="https?://', self.html))
        self.assertNotIn("fonts.googleapis", self.html)

    def test_hero_identity_not_duplicated(self):
        # Name once in h1 (+ title/meta/nav initials); photo card has no name block.
        self.assertNotIn('class="photo-meta"', self.html)
        self.assertEqual(self.html.count("<h1>Jane Doe"), 1)

    def test_date_badge_and_tech_chips(self):
        self.assertIn('class="date-badge"', self.html)
        self.assertIn("Jun 2025", self.html)
        self.assertIn('small-chip">', self.html)

class Landing(unittest.TestCase):
    def setUp(self):
        self.index = open(os.path.join(ROOT, "index.html")).read()

    def test_upload_ux_and_honest_defaults(self):
        self.assertIn('id="generate" class="btn btn-lg" type="button" disabled', self.index)
        self.assertIn('<input type="checkbox" id="enhance">', self.index)  # off by default
        self.assertNotIn('id="enhance" checked', self.index)
        self.assertIn("4.3*1024*1024", self.index)  # combined budget, frontend
        self.assertIn("XMLHttpRequest", self.index)  # direct generate request
        self.assertIn("FICTIONAL SAMPLE PROFILE", self.index)  # labelled synthetic sample
        self.assertIn('id="studioGrid"', self.index)  # one merged theme gallery
        self.assertNotIn('id="swatches"', self.index)
        self.assertIn('data-device="390px"', self.index)

if __name__ == "__main__":
    unittest.main()

class ExtraFunctions(unittest.TestCase):
    def setUp(self):
        self.index = open(os.path.join(ROOT, "index.html")).read()
        self.html = render_portfolio(parse_resume_text(BASE))

    def test_landing_extras_present(self):
        for marker in ('id="themeSearch"', 'id="favOnly"', 'id="randomTheme"',
                       'id="accentPick"', 'id="accentReset"', 'id="sampleDemo"',
                       'id="copyHtml"', 'id="printBtn"', 'id="zoomSel"',
                       'id="densitySel"', 'class="vis"', 'id="toast"',
                       'id="backTop"', 'id="scrollProgress"', 'id="retry"',
                       'id="replaceFile"', 'id="githubFeedback"',
                       "w2h-fav-themes", "applyCustom", "aaOnLight",
                       "addEventListener('paste'", "dataset.modePref"):
            self.assertIn(marker, self.index, marker)
        # favourites/customisation storage stays on landing, never generated
        self.assertNotIn("localStorage", self.html)
        self.assertNotIn("w2h-fav-themes", self.html)

    def test_generated_extras_present(self):
        for marker in ('property="og:title"', 'id="copyEmail"', 'id="skillSearch"',
                       'id="skillCount"', "Illustration"):
            self.assertIn(marker, self.html, marker)
        with_shot = render_portfolio({**parse_resume_text(BASE),
            "github_projects": [{"repo": "https://github.com/a/cool-app", "name": "cool-app",
                                 "live": "", "screenshots": ["data:image/png;base64,BB"]}]})
        self.assertIn("Real GitHub screenshot", with_shot)

    def test_custom_style_injection_shape(self):
        # Simulate applyCustom(): injected style lands before </head>, removable.
        css = "body{--a1:#ff0000}#projects{display:none}"
        out = self.html.replace("</head>", f'<style id="w2h-custom">{css}</style></head>', 1)
        self.assertIn('<style id="w2h-custom">body{--a1:#ff0000}', out)
        cleaned = re.sub(r'<style id="w2h-custom">[\s\S]*?</style>', "", out)
        self.assertEqual(cleaned, self.html)

class PreviewStudioModal(unittest.TestCase):
    """Regression tests: blank preview, nav toggle, sample label,
    spinner-only generation (no processing modal), style studio, contact rows."""
    def setUp(self):
        self.index = open(os.path.join(ROOT, "index.html")).read()
        self.templates = open(os.path.join(ROOT, "templates", "index.html")).read()
        self.html = render_portfolio(parse_resume_text(BASE))

    def test_index_copies_identical(self):
        self.assertEqual(self.index, self.templates)

    def test_preview_iframe_wiring(self):
        # srcdoc assigned on generate + every re-skin path
        self.assertGreaterEqual(self.index.count('setPreview();'), 4)  # coalesced, scroll-preserving srcdoc
        self.assertIn('id="preview" title="Generated portfolio preview"', self.index)
        # same-origin srcdoc composites reliably (opaque-origin rendered
        # blank white in some browsers); reasoning documented in markup
        self.assertIn('sandbox="allow-scripts allow-same-origin allow-popups '
                      'allow-popups-to-escape-sandbox"', self.index)
        self.assertIn("allow-same-origin is deliberate", self.index)

    def test_reveal_never_stays_hidden(self):
        # generated portfolio: IO threshold 0 (tall sections), IO guard,
        # timeout fallback, no-JS visible
        self.assertIn("{threshold:0,rootMargin:'0px 0px 18% 0px'}", self.html)
        self.assertIn("'IntersectionObserver' in window", self.html)
        self.assertIn("reveals.forEach(function(el)", self.html)
        self.assertIn("html:not(.js) .reveal{opacity:1", self.html)
        self.assertNotIn("{threshold:.08}", self.html)

    def test_section_toggle_hides_nav_link(self):
        # applyCustom must hide the nav anchor with its section, in the
        # injected style that ships in preview AND download
        self.assertIn('nav .links a[href="#\'+c.value+\'"]{display:none}', self.index)
        css = '#projects{display:none}nav .links a[href="#projects"]{display:none}'
        out = self.html.replace("</head>",
              f'<style id="w2h-custom">{css}</style></head>', 1)
        self.assertIn('nav .links a[href="#projects"]{display:none}', out)
        self.assertIn('<a href="#projects">Projects</a>', out)  # link exists to hide

    def test_sample_button_labelled_fictional(self):
        self.assertIn("Try the Demo</button>", self.index)

    def test_no_processing_modal_button_spinner_only(self):
        for gone in ('id="processModal"', 'id="stage1"', "Connecting the dots…",
                     'id="progressWrap"', 'id="genSkeleton"', "showProcess(",
                     "setStage(", "aria-modal"):
            self.assertNotIn(gone, self.index, gone)
        for marker in ("btn-spin", "Creating…", "setCreating(true)",
                       "setCreating(false)", "aria-busy"):
            self.assertIn(marker, self.index, marker)

    def test_style_studio(self):
        for marker in ('id="themes"', 'id="themeSearch"', 'id="catPills"',
                       'id="studioGrid"', 'id="themeCount"', 'id="favOnly"',
                       'id="exploreMore"', 'id="prevTheme"', 'id="nextTheme"',
                       'id="startOver"', 'id="stickyBar"', 'id="stickyDownload"',
                       "Your work. Your aesthetic. Your rules.", "20 Featured Designs · 10 More Worth Discovering",
                       "THEME_META", "renderStudio", "syncStudioSelection",
                       "escHtml(name)", "escHtml(head)"):
            self.assertIn(marker, self.index, marker)
        # duplicate style sections merged into one gallery
        self.assertEqual(self.index.count('id="studioGrid"'), 1)
        self.assertEqual(self.index.count("Your work. Your aesthetic. Your rules."), 1)
        self.assertNotIn('id="studioSearch"', self.index)
        self.assertNotIn('id="swatches"', self.index)
        # every theme has categories + an original description
        meta = re.findall(r'^\s*"?([\w-]+)"?:\{c:\[', self.index, re.M)
        for theme in THEMES:
            self.assertIn(theme, meta, theme)
        for cat in ("Minimal", "Professional", "Creative", "Developer", "Dark"):
            self.assertIn(f'"{cat}"', self.index)

    def test_contact_icons_only_present_fields(self):
        p = parse_resume_text(BASE)
        p["phone"] = "+91 9876543210"
        p["links"] = ["https://linkedin.com/in/jane", "https://github.com/jane"]
        h = render_portfolio(p)
        for marker in ('title="Email"', 'title="Phone"',
                       'title="LinkedIn"', 'title="GitHub"',
                       'class="contact-icons"', 'href="tel:+919876543210"'):
            self.assertIn(marker, h, marker)
        self.assertEqual(h.count('id="copyEmail"'), 1)
        # absent fields are omitted, never invented
        bare = render_portfolio(parse_resume_text(BASE))
        self.assertNotIn('title="Phone"', bare)
        self.assertNotIn('aria-label="Location:', bare)
        self.assertNotIn('title="LinkedIn"', bare)


class TestPortfolioStudioRebrand(unittest.TestCase):
    """Original Portfolio Studio identity, distinct from any reference site."""
    @classmethod
    def setUpClass(cls):
        cls.index = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

    def test_brand_copy_and_palette(self):
        for marker in (
            "Portfolio<b> Studio</b>",
            "Portfolio Studio",
            "YOUR WORK DESERVES A PLACE BEYOND YOUR RESUME.",
            "You've built the experience.", "Now build the impression.",
            "One upload. Zero form-filling. A seriously good first impression.",
            "One upload. Zero form-filling. A seriously good first impression.",
            "Build My Portfolio →", "Explore Designs", "Try the Demo",
            "Your resume. Our design obsession.",
            "The Process", "Design Studio", "Your Experience",
            "Preview", "FAQs", "Create My Portfolio",
            "THREE STEPS. ZERO NONSENSE.", "From resume to remarkable.",
            "Drop Your Resume", "Your Story, Thoughtfully Organised.", "Make It Unmistakably Yours.",
            "Find your aesthetic...",
            "NOT JUST ANOTHER PRETTY WEBSITE.",
            "Serious functionality. Seriously good design.",
            "Your Style, Your Signature.", "Your Story, Without the Clutter.",
            "Let Your Work Do the Talking.", "Looks Good. Everywhere.",
            "Yours to Take Anywhere.", "Real Experience. Zero Fiction.",
            "The highlights.",
            "Your next introduction, looking considerably better.",
            "You've done the work. Now make it impossible to overlook.",
            "Built with intention. Designed with personality. Made to make an impression.",
            "#faf3e3", "#fffaf0", "#8c5a24", "#7a4f22", "#241a10",  # Cream Gold light
            "#0a0908", "#171410", "#e7c58b", "#c6a15b", "#f7ecd7",  # Midnight Gold dark
            "Georgia", "hero-decor", "Cream Gold", "Midnight Gold",
        ):
            self.assertIn(marker, self.index, marker)

    def test_no_copied_or_false_copy(self):
        for banned in ("Your resume, reborn", "Alex Sharma",
                       "Ananya Mehta", "Riya Sharma",  # reference-image names
                       "#101426", "#202944", "#25D5C5", "#8B7CFF", "#FF9C78",
                       "PDF documents · Maximum 5 MB", "max 5 MB",
                       "Building your portfolio", "Choose your portfolio style"):
            self.assertNotIn(banned, self.index, banned)
        # factual limits stay truthful
        self.assertIn("PDF or DOCX", self.index)
        self.assertIn("4.3 MB", self.index)
        self.assertIn("processed in memory and is not stored", self.index)


class TestIconImageRichAndSignatureThemes(unittest.TestCase):
    def setUp(self):
        self.p = parse_resume_text(BASE)
        import os; self.index = open(os.path.join(ROOT, "index.html")).read()

    def test_30_themes_incl_midnight_mocha(self):
        self.assertEqual(len(THEMES), 30)
        self.assertIn("midnight-mocha", THEMES)
        from portfolio import THEME_LABELS
        self.assertEqual(THEME_LABELS["midnight-mocha"], "Midnight Mocha – Ice Cream Edition")
        self.assertEqual(THEME_LABELS["charcoal-orange"], "Charcoal × Orange")
        self.assertEqual(THEME_LABELS["royal-blue-white"], "White × Navy Blue")
        self.assertEqual(THEME_LABELS["deep-purple-lavender"], "Lavender × Purple")
        self.assertEqual(THEME_LABELS["cream-gold"], "Cream Gold")
        self.assertEqual(THEME_LABELS["midnight-gold"], "Midnight Gold")
        for marker in ("midnight-mocha", "Midnight Mocha – Ice Cream Edition",
                       "Thirty carefully crafted themes", "of 30 themes", "30 × 4 × 2",
                       "Charcoal × Orange", "White × Navy Blue",
                       "Lavender × Purple", "Cream Gold", "Midnight Gold",
                       "cream-gold", "midnight-gold"):
            self.assertIn(marker, self.index, marker)
        self.assertNotIn("25 themes", self.index)

    def test_mocha_alternating_cream_midnight(self):
        h = render_portfolio(self.p, theme="midnight-mocha")
        for marker in ('data-theme="midnight-mocha"', "nth-child(odd)", "nth-child(even)",
                       "#F5EDE4", "#121110", "#6f4527", "#98745C", "Georgia"):
            self.assertIn(marker, h, marker)

    def test_every_project_card_has_image_and_icons(self):
        h = render_portfolio(self.p)
        self.assertGreaterEqual(h.count("proj-cover"), 1)
        self.assertIn("cover-art", h)          # generated illustration art
        self.assertIn("Illustration", h)       # honestly labelled
        self.assertIn("cover-icons", h)
        self.assertIn("skill-tiles", h)        # icon tiles for actual skills
        self.assertIn("tile-ic", h)
        self.assertGreater(h.count("<svg"), 12)  # icons throughout, inline
        self.assertNotIn("http://cdn", h)
        self.assertNotIn("https://cdn", h)

    def test_photo_prominent_and_in_contact(self):
        self.assertIn("Add your photo", self.index)
        self.assertIn('id="photoAdd"', self.index)
        self.assertIn("Replace photo", self.index)
        p = dict(self.p)
        p["photo"] = "data:image/png;base64,iVBORw0KGgo="
        h = render_portfolio(p)
        self.assertIn("avatar-sm", h)          # contact/about photo
        self.assertIn("Portrait of", h)

    def test_signature_themes_distinct_css(self):
        h = render_portfolio(self.p)
        for marker in ('body[data-theme="charcoal-orange"] h1',
                       'body[data-theme="royal-blue-white"] .btn',
                       'body[data-theme="deep-purple-lavender"] .card',
                       'body[data-theme="cream-gold"] .btn',
                       'body[data-theme="midnight-gold"] .btn'):
            self.assertIn(marker, h, marker)

    def test_hero_motifs_all_themes_and_reference_mapping(self):
        from portfolio import THEME_MOTIFS
        self.assertEqual(set(THEME_MOTIFS), set(THEMES))
        # reference motifs represented among the 30 palette themes
        expected = {"charcoal-orange": "solar", "royal-blue-white": "arch",
                    "cosmic-violet": "bubbles", "cream-gold": "archcream",
                    "midnight-gold": "archgold",
                    "dusty-rose": "circle", "slate-cyan": "mountain",
                    "terracotta": "sandstone", "emerald-forest": "leaves",
                    "digital-red": "geometric", "arctic": "geometric",
                    "cyberpunk": "circuit", "neon-lime": "circuit",
                    "powder-blue": "circle", "olive": "leaves"}
        for theme, motif in expected.items():
            self.assertEqual(THEME_MOTIFS[theme], motif, theme)
            h = render_portfolio(self.p, theme=theme)
            self.assertIn("hero-motifs", h)
            self.assertIn(f"motif-{motif}", h)
            self.assertIn(f'body[data-theme="{theme}"] .motif-{motif}', h)
            self.assertNotIn("Portify", h)

    def test_cta_band_and_photo_frame_shapes(self):
        h = render_portfolio(self.p, theme="royal-blue-white")
        self.assertIn("cta-band", h)
        self.assertIn("build something great together", h)
        for marker in ('body[data-theme="royal-blue-white"] .avatar',
                       'body[data-theme="cosmic-violet"] .avatar',
                       'body[data-theme="cream-gold"] .avatar',
                       'body[data-theme="midnight-gold"] .avatar',
                       'body[data-theme="charcoal-orange"] .avatar',
                       'body[data-theme="digital-red"] .avatar'):
            self.assertIn(marker, h, marker)

    def test_six_premium_named_themes(self):
        from portfolio import THEME_LABELS, THEME_MOTIFS
        expected = {"midnight-cyan": ("Cyber Tech", "circuit"),
                    "ivory-champagne": ("Warm Editorial", "sandstone"),
                    "emerald-forest": ("Forest Green × Mint", "leaves"),
                    "blue": ("Cobalt Glass", "glass"),
                    "charcoal-orange": ("Charcoal × Orange", "solar"),
                    "cosmic-violet": ("Iridescent Glow", "bubbles")}
        self.assertEqual(len(THEMES), 30)
        for key, (label, motif) in expected.items():
            self.assertEqual(THEME_LABELS[key], label)
            self.assertEqual(THEME_MOTIFS[key], motif)
            self.assertIn(label, self.index)
            h = render_portfolio(self.p, theme=key)
            self.assertIn(f"motif-{motif}", h)
            self.assertNotIn("Portify", h)
