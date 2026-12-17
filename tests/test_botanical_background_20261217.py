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

    def test_hero_and_cta_layers_present(self):
        self.assertEqual(INDEX.count('class="w2h-leaves"'), 2)
        self.assertIn('class="lf-hero-l"', INDEX)
        self.assertIn('class="block final-cta"', INDEX)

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
        self.assertIn("@media(max-width:760px){.lf-hero{width:250px;opacity:.5}", INDEX)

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
