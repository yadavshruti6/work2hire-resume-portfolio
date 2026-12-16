"""Mobile responsiveness + spacing (17 Dec night): even phone rhythm on
the landing page and in every generated portfolio. Cream-gold palette
and the strictly-circular photo must be preserved."""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
TEMPLATE = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")
PORTFOLIO = (ROOT / "portfolio.py").read_text(encoding="utf-8")


class LandingMobileSpacing(unittest.TestCase):
    def test_mobile_layer_present_and_copies_identical(self):
        self.assertIn("Mobile responsiveness + spacing", INDEX)
        self.assertEqual(INDEX, TEMPLATE)

    def test_phone_rhythm_rules(self):
        for marker in (
            "@media(max-width:760px){",
            ".wrap{padding-left:16px;padding-right:16px}",
            ".hero{padding:26px 0 42px}",
            "h1{font-size:clamp(34px,9.5vw,42px);margin:16px 0 12px}",
            ".upload-card{padding:16px;border-radius:24px;max-width:100%}",
            "section.block{padding:44px 0}",
            ".sec-sub{font-size:16px;margin-bottom:26px}",
            ".studio,.proj-img-panel,.customise{padding:20px 16px",
            ".summary{grid-template-columns:repeat(2,1fr);gap:10px",
            ".frame-wrap{padding:8px;border-radius:22px}",
            "iframe{height:min(68dvh,640px);min-height:480px",
            ".layout-btn{flex:1 1 calc(50% - 5px);padding:12px}",
        ):
            self.assertIn(marker, INDEX)

    def test_small_phone_rules(self):
        for marker in (
            "@media(max-width:420px){",
            "h1{font-size:33px}",
            ".device-group{width:100%}",
            ".gen-row .btn{width:100%}",
        ):
            self.assertIn(marker, INDEX)

    def test_cream_gold_preserved_no_blue(self):
        self.assertIn("--bg:#faf3e3", INDEX)
        self.assertIn("#7a4f22", INDEX)
        self.assertNotIn("#050914", INDEX)
        self.assertNotIn("#77a7ff", INDEX)


class GeneratedMobileSpacing(unittest.TestCase):
    def test_phone_rhythm_rules(self):
        for marker in (
            "Mobile responsiveness + spacing",
            "nav{{inset:10px 12px auto;padding:8px 12px;gap:8px",
            ".hero{{padding:124px 18px 44px}}",
            "main{{padding:6px 18px 54px}}",
            "section{{padding:36px 0}}",
            ".card,.chart-card{{padding:20px;border-radius:22px}}",
            ".stats-band,.cta-band{{width:calc(100% - 36px)}}",
            ".skill-tiles{{grid-template-columns:repeat(auto-fill,minmax(96px,1fr))",
        ):
            self.assertIn(marker, PORTFOLIO)

    def test_cream_gold_and_circular_photo_preserved(self):
        self.assertIn('body.light[data-theme="cream-gold"]', PORTFOLIO)
        self.assertIn("#F8F1E3", PORTFOLIO)
        # mobile avatar override keeps the 1:1 circle
        self.assertIn(
            ".avatar,.avatar.initials{{width:clamp(150px,48vw,190px)!important;"
            "height:clamp(150px,48vw,190px)!important}}",
            PORTFOLIO,
        )
        self.assertIn("border-radius:50%!important", PORTFOLIO)


if __name__ == "__main__":
    unittest.main()
