"""Project cards are clean text cards (17 Dec 2026, Shruti's mobile
feedback): no generated illustration covers, no ILLUSTRATION label, no
overlaid tech text. A cover appears only for a real screenshot."""
import unittest
from portfolio import THEMES, LAYOUTS, render_portfolio

PROJECTS = [
    {"title": "AgriSense-AI (Python, OpenCV, Flask)",
     "details": ["Crop leaf disease detection with IoT sensor monitoring"]},
    {"title": "Smart Attendance (Flask, OpenCV)",
     "details": ["Face recognition attendance system", "Reports"]},
    {"title": "Trelloban (React, Node.js)",
     "details": ["Kanban task board with drag and drop"]},
]

class CleanProjectCards(unittest.TestCase):
    def test_no_illustration_anywhere(self):
        h = render_portfolio({"name": "A B", "projects": PROJECTS})
        for gone in ("Illustration", "ILLUSTRATION", "generated-visual",
                     "art-cover", "cover-art", "cover-initials", "cover-icons",
                     "img-kind", "Featured project"):
            self.assertNotIn(gone, h, gone)
    def test_clean_text_cards_keep_all_data(self):
        for n in (1, 3, 5, 8):
            ps=[{"title":f"Project {i} (React, Python)","details":[f"Bullet {i}a",f"Bullet {i}b"]} for i in range(n)]
            h=render_portfolio({"name":"A B","projects":ps})
            self.assertEqual(h.count('class="card proj'), n)
            self.assertNotIn('proj-cover img-cover', h)
            for i in range(n):
                self.assertIn(f"<h3>Project {i}</h3>", h)
                self.assertIn(f"Bullet {i}a", h); self.assertIn(f"Bullet {i}b", h)
    def test_all_themes_layouts_clean(self):
        for theme in THEMES:
            for layout in LAYOUTS:
                h=render_portfolio({"name":"A B","projects":PROJECTS}, theme, layout)
                self.assertNotIn("Illustration", h, f"{theme}/{layout}")
                self.assertEqual(h.count('class="card proj'), 3)
    def test_real_github_screenshot_kept_without_label(self):
        shot="data:image/png;base64,iVBORw0KGgo="
        h=render_portfolio({"name":"A B","projects":PROJECTS[:1],
            "github_projects":[{"name":"AgriSense-AI","repo":"https://github.com/x/agri","description":"crop","screenshots":[shot]}]})
        self.assertIn(shot, h); self.assertIn('proj-cover img-cover', h)
        self.assertNotIn("Real GitHub screenshot", h)
    def test_github_only_card_clean(self):
        h=render_portfolio({"name":"A B","github_projects":[{"name":"solo-repo","repo":"https://github.com/x/solo","description":"d","screenshots":[]}]})
        self.assertIn("<h3>solo-repo</h3>", h); self.assertNotIn("Illustration", h)
    def test_hero_intro_one_sentence_about_full(self):
        about="First sentence stands. "+"Second sentence with plenty of detail. "*4
        h=render_portfolio({"name":"A B","about":about})
        hero=h.split('<section id="about"')[0]
        self.assertIn("First sentence stands.", hero)
        self.assertNotIn("Second sentence", hero)
        self.assertIn("Second sentence", h)  # full text in About
if __name__=="__main__": unittest.main()
