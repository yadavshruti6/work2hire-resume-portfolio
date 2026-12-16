"""Glitch audit fixes (17 Dec night): preview reload flicker, anchor offset,
empty-portfolio guards, stale state, drag flicker, typing blank-flash.
Cream Gold original theme must remain the default."""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
PORTFOLIO = (ROOT / "portfolio.py").read_text(encoding="utf-8")


class LandingGlitches(unittest.TestCase):
    def test_anchor_scroll_margin_under_sticky_nav(self):
        self.assertIn("section[id],main[id],#create{scroll-margin-top:96px}", INDEX)

    def test_preview_reload_preserves_scroll_and_coalesces(self):
        self.assertIn("function setPreview()", INDEX)
        self.assertIn("previewScrollY", INDEX)
        self.assertNotIn("$('preview').srcdoc=portfolio;", INDEX)
        self.assertGreaterEqual(INDEX.count("setPreview();"), 4)

    def test_accent_and_search_debounced(self):
        self.assertIn("accentTimer=setTimeout(applyCustom,140)", INDEX)
        self.assertIn("searchTimer=setTimeout(renderStudio,120)", INDEX)

    def test_empty_portfolio_actions_guarded(self):
        for marker in ("if(!portfolio){toast('Build a portfolio first');return;}",
                       "if(portfolio&&w){w.focus();w.print();}"):
            self.assertIn(marker, INDEX)

    def test_generate_failure_keeps_previous_portfolio(self):
        self.assertNotIn("busy=true;portfolio='';profileName='';", INDEX)

    def test_start_over_full_reset(self):
        for marker in ("$('preview').srcdoc='';", "$('meta').textContent='';",
                       "customAccent='';", "$('frameInner').style.maxWidth='100%';"):
            self.assertIn(marker, INDEX)

    def test_invalid_file_clears_stale_selection(self):
        self.assertEqual(INDEX.count("clearFile();$('err').textContent="), 3)

    def test_same_file_reselect_and_drag_counter(self):
        self.assertIn("e.target.value='';selectFile(f);", INDEX)
        self.assertIn("dragDepth", INDEX)

    def test_creating_card_no_scroll_jump(self):
        self.assertNotIn("c.scrollIntoView", INDEX)
        self.assertIn("Your resume is converting into your portfolio", INDEX)

    def test_shortcuts_ignore_buttons_and_repeat(self):
        self.assertIn("e.repeat", INDEX)
        self.assertIn("tag==='button'", INDEX)

    def test_cream_gold_default_preserved(self):
        self.assertIn("setTheme('cream-gold');setLayout('modern');", INDEX)
        self.assertIn("--bg:#faf3e3", INDEX)


class GeneratedGlitches(unittest.TestCase):
    def test_typing_does_not_blank_headline_on_load(self):
        self.assertNotIn("ci=0;tr.textContent='';", PORTFOLIO)
        self.assertIn("del=true;setTimeout(typeTick,1700)", PORTFOLIO)

    def test_tilt_and_scroll_raf_throttled(self):
        self.assertIn("will-change:transform", PORTFOLIO)
        self.assertIn("var sTick=false", PORTFOLIO)

    def test_circular_photo_rule_intact(self):
        self.assertIn("border-radius:50%!important", PORTFOLIO)


if __name__ == "__main__":
    unittest.main()
