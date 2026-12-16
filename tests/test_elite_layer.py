"""Original website theme restored (17 Dec): the blue elite/cobalt
landing layer is removed; Cream Gold light / Midnight Gold dark +
royal classy layer is the website identity again. Copy, nav, contact
icons, project visuals and all 30 portfolio themes are preserved —
Cobalt Glass remains one selectable portfolio theme, it is just no
longer the website theme or the default demo."""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
TEMPLATE = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")
HEAD = INDEX[:INDEX.index("</style>")]


class OriginalThemeRestored(unittest.TestCase):
    def test_headline_and_positioning_kept(self):
        for needle in (
            "You've built the experience.",
            "Now build the impression.",
            "One upload. Zero form-filling. "
            "A seriously good first impression.",
            "Your projects have stories. Your skills have substance.",
            "YOUR WORK DESERVES A PLACE BEYOND YOUR RESUME.",
            "Your resume. Our design obsession.",
            "Drop in your existing resume.",
        ):
            self.assertIn(needle, INDEX)
        self.assertNotIn("Your work speaks.", INDEX)

    def test_original_default_demo_not_blue(self):
        self.assertIn("setTheme('cream-gold');setLayout('modern');", INDEX)
        self.assertNotIn("setTheme('blue')", INDEX)
        # Cobalt Glass still exists as one of the 30 portfolio themes
        self.assertIn('"Cobalt Glass"', INDEX)
        self.assertIn('"Bento Grid"', INDEX)

    def test_no_blue_elite_css_original_tokens_win(self):
        for banned in (
            "Elite futuristic layer",
            "--bg:#050914", "--bg:#eef3ff", "--panel:#0d1730",
            "#77a7ff", "#315dce", "#0d1c42", "44px 44px",
            ".steps{grid-template-columns:1.25fr 1fr 1fr}",
        ):
            self.assertNotIn(banned, HEAD, banned)
        for needle in (
            # Midnight Gold dark / Cream Gold light original tokens
            "--bg:#0a0908", "--panel:#1a1712", "--a1:#e7c58b",
            'html[data-mode="light"]{--bg:#faf3e3', "--panel:#fffaf0",
            "--a1:#8c5a24",
            # royal classy bright layer restored on top
            "Royal classy bright layer",
            "linear-gradient(180deg,#fffaf0,#faf3e3 34%,#f6ead2)",
            "linear-gradient(180deg,#14100b,#0a0908 36%,#100b12)",
            # original features band / steps
            ".dark-band{background:linear-gradient(160deg,#171208,#0a0908)",
            ".steps{display:grid;grid-template-columns:repeat(3,1fr)",
            "prefers-reduced-motion:reduce",
        ):
            self.assertIn(needle, HEAD, needle)

    def test_no_duplication_no_modal(self):
        self.assertEqual(INDEX.count('id="studioGrid"'), 1)
        self.assertEqual(INDEX.count("<h1>"), 1)
        for banned in ("processModal", "progressWrap", "genSkeleton"):
            self.assertNotIn(banned, INDEX)
        self.assertIn("Creating…", INDEX)

    def test_templates_identical(self):
        self.assertEqual(INDEX, TEMPLATE)


if __name__ == "__main__":
    unittest.main()
