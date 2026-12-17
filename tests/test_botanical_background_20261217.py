import unittest
from pathlib import Path
from portfolio import render_portfolio

ROOT = Path(__file__).resolve().parent.parent
INDEX = (ROOT / "index.html").read_text()
MARKERS = ("w2h-leaves", "w2h-frond", "w2h-vine", "w2h-flower",
           "w2h-grass", "w2h-euc", "lf-hero", "lf-cta", "--lf-rust")


class LandingLeaves(unittest.TestCase):
    def test_both_copies_identical(self):
        self.assertEqual(INDEX, (ROOT / "templates/index.html").read_text())

    def test_spread_across_the_whole_page(self):
        # Shruti: not many leaves in one place — different touches in
        # different sections, some trailing down, some rising from below.
        self.assertEqual(INDEX.count('class="w2h-leaves"'), 7)
        for cls in ("lf-hero-l", "lf-hero", "lf-how", "lf-themes",
                    "lf-example", "lf-features", "lf-faq", "lf-cta-r",
                    "lf-cta-f"):
            self.assertIn(f'class="{cls}"', INDEX, cls)
        # rising from the bottom edge, like her third reference
        for cls in ("lf-how", "lf-themes", "lf-features", "lf-faq"):
            self.assertRegex(INDEX, rf"\.{cls}\{{[^}}]*bottom:0")
        # trailing down from the top
        for cls in ("lf-hero", "lf-example", "lf-cta-r"):
            self.assertRegex(INDEX, rf"\.{cls}\{{[^}}]*top:0")

    def test_hero_is_one_airy_frond_and_no_wash_rectangle(self):
        hero = INDEX.split('class="lf-hero"')[1].split("</svg>")[0]
        self.assertEqual(hero.count("<use"), 1)
        self.assertIn("#w2h-frond", hero)
        # the wash ellipse's edge showed as a rectangle; nothing uses it now
        self.assertNotIn("w2h-lg-wash", INDEX.split("</defs>")[1])

    def test_decorative_only(self):
        # clipped, inert, hidden from assistive tech, no motion at all
        self.assertIn(".w2h-leaves{position:absolute;inset:0;overflow:hidden;"
                      "pointer-events:none;z-index:0}", INDEX)
        for layer in INDEX.split('class="w2h-leaves"')[1:]:
            self.assertTrue(layer.startswith(' aria-hidden="true">'))
        css = INDEX.split("Botanical watercolor")[1].split("</style>")[0]
        self.assertNotIn("animation", css)
        self.assertNotIn("@keyframes", css)

    def test_no_external_assets_and_no_uploaded_image(self):
        self.assertNotIn("media_library", INDEX)
        self.assertNotIn("d7f70a26", INDEX)
        self.assertNotIn("1fc8fcd7", INDEX)
        self.assertNotIn("fb333f4d", INDEX)
        layer = INDEX.split('class="w2h-leaf-defs"')[1].split("</svg>")[0]
        self.assertNotIn("http", layer.replace("http://www.w3.org", ""))
        self.assertNotIn("<image", INDEX)

    def test_dark_mode_has_own_palette(self):
        self.assertIn('html[data-mode="dark"]{--lf-cream:', INDEX)
        self.assertIn('html[data-mode="dark"] .w2h-leaves{opacity:.72}', INDEX)

    def test_mobile_tones_it_down(self):
        self.assertIn("@media(max-width:760px){.lf-hero{width:200px;opacity:.5}", INDEX)
        self.assertIn(".lf-how,.lf-themes,.lf-example,.lf-features,.lf-faq"
                      "{width:110px;opacity:.38}", INDEX)

    def test_generated_portfolio_untouched(self):
        profiles = [
            {"name": "Asha Rao", "headline": "Data Analyst", "skills": ["Python"]},
            {"name": "Kabir Malhotra", "projects": [{"title": "One"}, {"title": "Two"}],
             "experience": [{"title": "Intern", "company": "Acme"}],
             "education": [{"title": "B.Tech"}], "email": "a@b.com"},
            {},
        ]
        for p in profiles:
            for theme in ("cream-gold", "midnight-gold", "black-orange"):
                try:
                    h = render_portfolio(p, theme=theme)
                except TypeError:
                    h = render_portfolio(p)
                for m in MARKERS:
                    self.assertNotIn(m, h, f"{m} leaked into generated HTML")

    def test_sample_download_untouched(self):
        h = (ROOT / "sample/generated-portfolio.html").read_text()
        for m in MARKERS:
            self.assertNotIn(m, h)


if __name__ == "__main__":
    unittest.main()
