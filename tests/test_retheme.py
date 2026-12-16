"""Cream Gold (light) / Midnight Gold (dark) retheme regression tests.

Landing: light = warm cream/ivory + gold-brown, dark = black + champagne
gold, serif display headings, arch decorative SVG, system mode
following prefers-color-scheme. Generated portfolios: the two signature
themes (Cream Gold / Black Gold signature entries, 30 total) are
rich in both light and dark variants.
"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portfolio import (render_portfolio, THEMES, THEME_LABELS, THEME_MOTIFS,
                       contrast_ratio)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROFILE = {
    "name": "Kabir Malhotra", "headline": "Full Stack Developer",
    "about": "Builds web apps with React and Python.",
    "skills": ["React", "Python", "Flask", "Node.js", "SQL", "Git"],
    "experience": [{"title": "Frontend Intern", "subtitle": "Northwind",
                    "details": ["Built dashboards."]}],
    "projects": [{"title": "Metro Metrics", "subtitle": "React, Flask",
                  "details": ["Charts for transit data."]}],
    "education": [{"title": "B.Tech", "subtitle": "Example Institute",
                   "details": []}],
}


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


class LandingRetheme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = read("index.html")

    def test_templates_byte_identical(self):
        self.assertEqual(self.index, read("templates", "index.html"))

    def test_light_cream_gold_dark_midnight_gold(self):
        for marker in (
                # dark (Midnight Gold) is the :root palette
                "--bg:#0a0908", "--panel:#1a1712", "--a1:#e7c58b",
                "--a2:#c6a15b", "--text:#f7ecd7", "--muted:#d8c9a8",
                # light (Cream Gold)
                'html[data-mode="light"]{--bg:#faf3e3', "--panel:#fffaf0",
                "--a1:#8c5a24", "--a2:#7a4f22", "--text:#33261a",
                "--muted:#6f5a44",
                # serif display headings + arch decoration
                "Georgia,'Playfair Display','Times New Roman',serif",
                'class="hero-decor"', ".ba:before",
                "border-radius:999px 999px 34px 34px",
                # warm-brown features/footer in light, black/gold in dark
                'html[data-mode="light"] .dark-band{background:linear-gradient(160deg,#7a4f22,#241a10)',
                'html[data-mode="light"] footer{background:#241a10',
                # gold buttons in dark, gold-brown buttons in light
                'html[data-mode="light"] .btn{color:#fff8ec;background:linear-gradient(135deg,#7a4f22,#96682e)}'):
            self.assertIn(marker, self.index, marker)
        # old navy/teal identity is gone as the landing default
        for gone in ("#101426", "#202944", "#25D5C5", "#8B7CFF", "#FF9C78",
                     "Rodic Navy (default)", "setTheme('rodic')"):
            self.assertNotIn(gone, self.index, gone)
        # original signature default restored; blue elite layer removed
        self.assertIn("setTheme('cream-gold')", self.index)
        self.assertNotIn("setTheme('blue')", self.index)

    def test_light_dark_toggle_labelled_and_system_follows_os(self):
        for marker in ('id="mode"', 'id="modeIcon" aria-hidden="true">☀</span>',
                       'id="modeLabel">Light</span>',
                       "APPEARANCE_ICONS={light:'☀',dark:'🌙'}",
                       "matchMedia('(prefers-color-scheme: light)')",
                       "addEventListener('change'",
                       "dataset.modePref==='system'"):
            self.assertIn(marker, self.index, marker)
        for banned in ("Mode:", "Colour mode", "light mode", "dark mode"):
            self.assertNotIn(banned, self.index)

    def test_landing_contrast_aa_both_modes(self):
        pairs = [  # (foreground, background) actually paired in the CSS
            ("#33261a", "#faf3e3"), ("#6f5a44", "#faf3e3"),
            ("#6f5a44", "#fffaf0"), ("#8c5a24", "#faf3e3"),
            ("#7a4f22", "#faf3e3"), ("#fff8ec", "#7a4f22"),
            ("#fff8ec", "#96682e"), ("#faf3e3", "#241a10"),
            ("#e7c58b", "#241a10"), ("#e8dcc0", "#241a10"),
            ("#f7ecd7", "#0a0908"), ("#d8c9a8", "#0a0908"),
            ("#d8c9a8", "#1a1712"), ("#e7c58b", "#0a0908"),
            ("#c6a15b", "#0a0908"), ("#1a1408", "#e7c58b"),
            ("#1a1408", "#c6a15b"), ("#e8dcc0", "#0a0908"),
        ]
        for fg, bg in pairs:
            self.assertGreaterEqual(contrast_ratio(fg, bg), 4.5, f"{fg} on {bg}")


class SignatureThemes(unittest.TestCase):
    def test_30_themes_top_reference_first(self):
        self.assertEqual(len(THEMES), 30)
        self.assertEqual(list(THEMES)[:4], ["charcoal-orange", "royal-blue-white", "deep-purple-lavender", "emerald-forest"])
        self.assertEqual(THEME_LABELS["cream-gold"], "Cream Gold")
        self.assertEqual(THEME_LABELS["midnight-gold"], "Midnight Gold")
        self.assertEqual(THEME_MOTIFS["cream-gold"], "archcream")
        self.assertEqual(THEME_MOTIFS["midnight-gold"], "archgold")
        for gone in ("emerald-cream", "obsidian-gold", "rodic", "orange",
                     "purple", "emerald-teal"):
            self.assertNotIn(gone, THEMES)
        # signature themes are palette entries renamed/merged
        self.assertEqual(THEME_LABELS["ivory-champagne"], "Warm Editorial")
        self.assertEqual(THEME_LABELS["emerald-forest"], "Forest Green × Mint")
        self.assertEqual(THEME_LABELS["charcoal-orange"], "Black × Orange")
        self.assertEqual(THEME_LABELS["blue"], "Cobalt Glass")
        self.assertEqual(THEME_LABELS["cosmic-violet"], "Iridescent Glow")
        self.assertEqual(THEME_LABELS["midnight-cyan"], "Cyber Tech")
        self.assertEqual(THEME_LABELS["royal-blue-white"], "Blue × White")
        index = read("index.html")
        for marker in ('["cream-gold","Cream Gold"', '["midnight-gold","Midnight Gold"',
                       '"cream-gold":{c:["Minimal", "Professional", "Creative"]',
                       '"midnight-gold":{c:["Professional", "Creative", "Dark"]'):
            self.assertIn(marker, index, marker)
        for gone in ("emerald-cream", "obsidian-gold"):
            self.assertNotIn(gone, index, gone)
        self.assertIn("Thirty carefully crafted themes", index)
        self.assertIn("30 × 4 × 2", index)

    def test_default_and_fallback_are_cream_gold(self):
        self.assertIn('<body class="light" data-theme="cream-gold"',
                      render_portfolio(PROFILE))
        self.assertIn('<body class="light" data-theme="cream-gold"',
                      render_portfolio(PROFILE, theme="nope"))

    def test_both_themes_rich_in_light_and_dark(self):
        for theme in ("cream-gold", "midnight-gold"):
            html = render_portfolio(PROFILE, theme=theme)
            for marker in (
                    (f'<body class="light" data-theme="{theme}"' if theme=="cream-gold" else f'<body data-theme="{theme}"'),
                    f'body[data-theme="{theme}"] h1',
                    f'body.light[data-theme="{theme}"]{{--bg:',
                    f'body[data-theme="{theme}"] .btn{{background:linear-gradient',
                    f'body.light[data-theme="{theme}"] .btn{{background:linear-gradient',
                    f'body[data-theme="{theme}"] .float-badge{{',
                    f'body.light[data-theme="{theme}"] .float-badge{{',
                    f'body.light[data-theme="{theme}"] .skill-tile{{',
                    f'body.light[data-theme="{theme}"] .stats-band{{',
                    f'body.light[data-theme="{theme}"] .cta-band{{',
                    f'body[data-theme="{theme}"] .cta-band{{',
                    "border-radius:50%!important",  # circular photo (global rule)
                    # rich structures actually rendered from real data
                    '<div class="floating-badges"', "skill-tile",
                    "proj-cover", '<div class="stats-band"',
                    "stats-band-item", "cta-band-btn"):
                self.assertIn(marker, html, f"{theme}: {marker}")
        cream = render_portfolio(PROFILE, theme="cream-gold")
        self.assertIn('body.light[data-theme="cream-gold"]{--bg:#F8F1E3', cream)
        self.assertIn("motif-archcream", cream)
        gold = render_portfolio(PROFILE, theme="midnight-gold")
        self.assertIn('body[data-theme="midnight-gold"]{--bg:#0B0B0B', gold)
        self.assertIn("linear-gradient(135deg,#F5E6C8,#D4AF37);color:#1a1408",
                      gold)  # champagne gold buttons
        self.assertIn("motif-archgold", gold)

    def test_generated_contrast_aa_both_variants(self):
        pairs = [
            # Cream Gold light / dark
            ("#33261a", "#faf3e3"), ("#6f5a44", "#faf3e3"),
            ("#8c5a24", "#faf3e3"), ("#fff8ec", "#7a4f22"),
            ("#faf3e3", "#1d150e"), ("#d8c9a8", "#1d150e"),
            ("#e0bd85", "#1d150e"), ("#1d150e", "#e0bd85"),
            ("#faf3e3", "#241a10"), ("#e8dcc0", "#241a10"),
            # Midnight Gold dark / light
            ("#f7ecd7", "#0a0908"), ("#d8c9a8", "#0a0908"),
            ("#e7c58b", "#0a0908"), ("#1a1408", "#c6a15b"),
            ("#211a10", "#faf6ec"), ("#5d4f38", "#faf6ec"),
            ("#7a5a1e", "#faf6ec"), ("#8a6a2a", "#faf6ec"),
        ]
        for fg, bg in pairs:
            self.assertGreaterEqual(contrast_ratio(fg, bg), 4.5, f"{fg} on {bg}")


if __name__ == "__main__":
    unittest.main()
