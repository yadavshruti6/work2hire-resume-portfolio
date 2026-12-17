import pathlib, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
class FinalAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT/"index.html").read_text()
        cls.tpl = (ROOT/"templates/index.html").read_text()
    def test_copies_identical(self):
        self.assertEqual(self.html, self.tpl)
    def test_prev_next_respects_filter(self):
        self.assertIn("const pool=THEMES.filter", self.html)
        self.assertIn("studioCat===\"All\"", self.html)
    def test_save_theme_honest_feedback(self):
        self.assertIn("Already saved in Your Favourites.", self.html)
    def test_disabled_contrast_and_fav_size(self):
        self.assertIn("color-mix(in srgb,var(--text) 68%", self.html)
        self.assertIn("width:36px;height:36px", self.html)
if __name__ == "__main__":
    unittest.main()
