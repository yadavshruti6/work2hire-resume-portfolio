"""Elite futuristic layer: beyond-your-resume headline, Cobalt Glass +
Bento default demo, technical grid/glass, no duplication, no modal."""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
TEMPLATE = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")


class EliteLayer(unittest.TestCase):
    def test_headline_and_positioning(self):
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

    def test_cobalt_bento_default_demo(self):
        self.assertIn("setTheme('blue');setLayout('bento');", INDEX)
        self.assertIn('"Cobalt Glass"', INDEX)
        self.assertIn('"Bento Grid"', INDEX)

    def test_elite_css_layer(self):
        for needle in (
            "Elite futuristic layer",
            "--bg:#050914",
            "44px 44px",  # technical grid
            "backdrop-filter:blur(18px)",  # layered glass
            ".steps{grid-template-columns:1.25fr 1fr 1fr}",  # bento rhythm
            ".dark-band{background:linear-gradient(160deg,#0d1c42",
            "prefers-reduced-motion:reduce",
        ):
            self.assertIn(needle, INDEX)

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
