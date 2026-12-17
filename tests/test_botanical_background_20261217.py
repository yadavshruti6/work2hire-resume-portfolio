import re
import unittest
from pathlib import Path
from portfolio import render_portfolio

ROOT = Path(__file__).resolve().parent.parent
INDEX = (ROOT / "index.html").read_text()
MARKERS = ("w2h-leaves", "w2h-sweep", "w2h-rise", "w2h-g-rust",
           "lf-hero", "lf-cta", "--lf-rust", "lf-vein")


class LandingLeaves(unittest.TestCase):
    def test_both_copies_identical(self):
        self.assertEqual(INDEX, (ROOT / "templates/index.html").read_text())

    def test_one_synced_system_across_the_whole_page(self):
        # Shruti: big, synced as one whole, never disturbing the text.
        # Every section reuses the same four motifs (corner sweep / frond
        # sweep / rising stems with or without flowers), mirrored, so scale,
        # opacity and line weight cannot drift between sections.
        self.assertEqual(INDEX.count('class="w2h-leaves"'), 7)
        for motif in ("w2h-sweep", "w2h-sweep-f", "w2h-rise", "w2h-rise-p"):
            self.assertEqual(INDEX.count(f'id="{motif}"'), 1, motif)
            self.assertGreaterEqual(INDEX.count(f'href="#{motif}"'), 1, motif)
        for cls in ("lf-hero-l", "lf-hero", "lf-hero-b", "lf-how",
                    "lf-themes-t", "lf-themes", "lf-example", "lf-features",
                    "lf-faq", "lf-cta-r", "lf-cta-f"):
            self.assertRegex(INDEX, rf'class="{cls}( lf-flip)?"', cls)
        # anchored bases: rising stems sit on the bottom edge, sweeps on the
        # top corner; nothing floats or leans at a stray angle
        # one grouped rule each, so sizes/anchors cannot drift per section
        self.assertIn(".lf-hero-b,.lf-how,.lf-themes,.lf-faq,.lf-cta-f"
                      "{bottom:0;width:min(500px,36vw)", INDEX)
        self.assertIn(".lf-hero-l,.lf-hero,.lf-themes-t,.lf-example,"
                      ".lf-features,.lf-cta-r{top:0;width:min(640px,46vw)",
                      INDEX)
        # dense corners sit off-canvas; the centre column stays empty and
        # the old hero decor (which showed a pale rectangle) is gone
        self.assertIn(".hero-decor{display:none}", INDEX)
        for off in ("left:-210px", "right:-150px", "right:-110px",
                    "left:-110px"):
            self.assertIn(off, INDEX)
        # presence, not timid sprigs: every desktop width is >= 450px cap
        widths = [int(w) for w in re.findall(r"\.lf-[a-z-]+\{[^}]*width:min\((\d+)px", INDEX)]
        self.assertTrue(widths and min(widths) >= 450, widths)
        # watercolour language: washes, veins, pooling, ghost leaves
        for marker in ("w2h-g-rust", "w2h-g-ghost", "lf-vein", "lf-pool",
                       "lf-pet", "lf-grass", "feDisplacementMap"):
            self.assertIn(marker, INDEX, marker)
        # the wash ellipse is still gone; its edge showed as a rectangle
        self.assertNotIn("w2h-lg-wash", INDEX)

    def test_background_stays_light(self):
        # Sections <use> shared motifs instead of redrawing leaves, and the
        # whole page stays small enough to load instantly.
        import gzip
        layers = ''.join(re.findall(r'<div class="w2h-leaves".*?</div>', INDEX))
        self.assertLess(len(layers), 2000)          # 11 placements, no artwork
        self.assertEqual(layers.count("<use"), 11)
        self.assertLess(len(gzip.compress(INDEX.encode(), 9)), 65000)

    def test_decorative_only(self):
        # clipped, inert, hidden from assistive tech, no motion at all
        self.assertIn(".w2h-leaves{position:absolute;inset:0;overflow:hidden;"
                      "pointer-events:none;z-index:0}", INDEX)
        for layer in INDEX.split('class="w2h-leaves"')[1:]:
            self.assertTrue(layer.startswith(' aria-hidden="true">'))
        css = INDEX.split("Botanical watercolour")[1].split("</style>")[0]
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
        self.assertIn('html[data-mode="dark"] .w2h-leaves{opacity:.78}', INDEX)

    def test_mobile_tones_it_down(self):
        # mobile keeps the presence, just softer behind the copy
        self.assertIn(".lf-hero-l{width:78vw;opacity:.5;left:-38vw}", INDEX)
        self.assertIn(".lf-hero-b,.lf-how,.lf-themes,.lf-faq,.lf-cta-f"
                      "{width:80vw;opacity:.5}", INDEX)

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
