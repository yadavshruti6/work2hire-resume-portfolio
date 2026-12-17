"""Every project gets an auto-generated, project-specific dashboard
visual by default — embedded inline (offline), honestly labelled, with
uploaded/real screenshots still overriding it."""
import re
import unittest

from portfolio import THEMES, LAYOUTS, _project_cover_art, _project_kind, render_portfolio

SHRUTI_PROJECTS = [
    {"title": "AgriSense-AI (Python, OpenCV, Flask)",
     "details": ["Crop leaf disease detection with IoT sensor monitoring "
                 "and AI prediction for farmers"]},
    {"title": "Smart Attendance (Flask, OpenCV)",
     "details": ["Face recognition attendance system"]},
    {"title": "Trelloban (React, Node.js)",
     "details": ["Kanban task board with drag and drop"]},
]


class AutoProjectVisuals(unittest.TestCase):
    def test_agrisense_agriculture_dashboard(self):
        art = _project_cover_art("AgriSense-AI", "Python, OpenCV, Flask",
                                 ["Crop leaf disease detection"])
        self.assertIn('data-visual-kind="agri"', art)
        for label in ("Crop analytics", "Crop health", "Irrigation",
                      "Weather", "IoT telemetry", "AI prediction",
                      "AgriSense-AI"):
            self.assertIn(label, art)
        # embedded/offline: no external references at all
        self.assertNotIn("http://", art)
        self.assertNotIn("https://", art)
        self.assertNotIn("<image", art)

    def test_domain_classification(self):
        cases = {
            "AgriSense-AI crop prediction": "agri",      # agri beats ai
            "Smart Attendance face recognition": "vision",
            "Trelloban kanban board": "kanban",
            "Smart home sensor hub": "iot",
            "Password manager security": "security",
            "Flight booking travel": "travel",
            "Music playlist player": "music",
            "Video streaming platform": "video",
            "Chess game": "game",
            "Crypto blockchain wallet": "blockchain",
            "Food delivery store": "commerce",
            "Chat messaging app": "chat",
            "Android mobile app": "mobile",
            "Hospital patient records": "health",
            "Online course quiz": "education",
            "Cloud deployment pipeline": "devops",
            "Analytics dashboard": "dashboard",
            "REST API backend": "backend",
            "Machine learning model": "ai",
            "Weather forecast": "weather",
            "Portfolio website": "web",
            "iOS Weather App": "mobile",                 # platform wins
            "Domain Manager": "web",                     # not "ai"
        }
        for text, kind in cases.items():
            self.assertEqual(_project_kind(text), kind, text)

    def test_tech_stack_does_not_override_domain(self):
        # A store built with Docker is still a store, not DevOps.
        art = _project_cover_art("ShopKart", "React, Docker, Kubernetes",
                                 ["Ecommerce store with cart"])
        self.assertIn('data-visual-kind="commerce"', art)
        # Tech is only a fallback hint when name/description are generic.
        art = _project_cover_art("Helper", "Android, Kotlin", ["Utility"])
        self.assertIn('data-visual-kind="mobile"', art)

    def test_every_project_has_visual_by_default(self):
        for n in (1, 3, 5, 8):
            projects = [{"title": f"Project {i} (React)",
                         "details": ["A web application"]} for i in range(n)]
            h = render_portfolio({"name": "A B", "projects": projects})
            self.assertEqual(h.count("generated-visual"), n)
            self.assertEqual(h.count(">Illustration</span>"), n)
            self.assertEqual(h.count('class="card proj'), n)

    def test_shruti_projects_distinct_dashboard_visuals(self):
        h = render_portfolio({"name": "Sample Candidate",
                              "projects": SHRUTI_PROJECTS})
        for kind in ("agri", "vision", "kanban"):
            self.assertIn(f'data-visual-kind="{kind}"', h)
        self.assertEqual(h.count("generated-visual"), 3)
        arts = [_project_cover_art(p["title"], "", p["details"])
                for p in SHRUTI_PROJECTS]
        self.assertEqual(len(set(arts)), 3)  # never the same image twice

    def test_unique_per_project_and_deterministic(self):
        a = _project_cover_art("Crop Monitor", "Python", ["Soil sensors"])
        b = _project_cover_art("Crop Monitor", "Python", ["Soil sensors"])
        c = _project_cover_art("Farm Vision", "Python", ["Soil sensors"])
        self.assertEqual(a, b)       # stable across renders/themes
        self.assertNotEqual(a, c)    # unique per project

    def test_all_themes_layouts_keep_visual(self):
        p = {"name": "A B", "projects": SHRUTI_PROJECTS}
        for theme in THEMES:
            for layout in LAYOUTS:
                h = render_portfolio(p, theme, layout)
                self.assertEqual(h.count("generated-visual"), 3,
                                 f"{theme}/{layout}")
                self.assertIn("Crop analytics", h)

    def test_title_escaped_and_truncated(self):
        art = _project_cover_art("<script>alert(1)</script> " + "x" * 60,
                                 "<b>React</b>", [])
        self.assertNotIn("<script>", art)
        self.assertNotIn("<b>React</b>", art)
        self.assertIn("&lt;script&gt;", art)

    def test_uploaded_screenshot_still_overrides(self):
        shot = "data:image/png;base64,iVBORw0KGgo="
        p = {"name": "A B", "projects": SHRUTI_PROJECTS[:1],
             "github_projects": [{"name": "AgriSense-AI",
                                  "repo": "x/agrisense-ai",
                                  "description": "crop",
                                  "screenshots": [shot]}]}
        h = render_portfolio(p)
        self.assertIn("Real GitHub screenshot", h)
        self.assertIn(shot, h)


if __name__ == "__main__":
    unittest.main()
