"""Top reference-style themes first; hero like references; circular photo."""
import os, re, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portfolio import THEMES, THEME_LABELS, render_portfolio
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = ["charcoal-orange","royal-blue-white","deep-purple-lavender","emerald-forest"]
class TopReferenceThemes(unittest.TestCase):
    def test_top_order_everywhere(self):
        self.assertEqual(list(THEMES)[:4], TOP)
        for fn in ("index.html", os.path.join("templates","index.html")):
            s=open(os.path.join(ROOT,fn),encoding="utf-8").read()
            self.assertEqual(re.findall(r'^\["([a-z0-9-]+)",',s,re.M)[:4], TOP, fn)
        self.assertEqual(THEME_LABELS["charcoal-orange"],"Black × Orange")
        self.assertEqual(THEME_LABELS["royal-blue-white"],"Blue × White")
        self.assertEqual(len(THEMES),30)
    def test_hero_reference_style_circular(self):
        h=render_portfolio({"name":"Alex Sharma","headline":"Full Stack Developer",
            "about":"Builds web apps.","skills":["React","Python"],
            "photo":"data:image/png;base64,iVBORw0KGgo="}, theme="charcoal-orange")
        for m in ("Top reference-style hero",".hero h1:after",".photo-card:before",
                  "border-radius:50%!important","aspect-ratio:1/1","Hello, I"):
            self.assertIn(m,h,m)
        self.assertEqual(h.count('class="avatar"'),1)
    def test_top_themes_render(self):
        for t in TOP:
            h=render_portfolio({"name":"Test User","headline":"Developer"},theme=t)
            self.assertIn(f'data-theme="{t}"',h)
if __name__=="__main__": unittest.main()
