"""Final-hour evaluator pass: spaced headings, footers, demo fast path."""
import os, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from parser import parse_resume_text as P, _heading
INDEX = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

class Parser(unittest.TestCase):
    def test_letter_spaced_sections(self):
        p = P("ASHA RAO\nS O F T W A R E  D E V E L O P E R\nasha@x.com\n"
              "S K I L L S\nPython, React\nP R O J E C T S\nShopApp\n• Built cart")
        self.assertEqual(p["skills"], ["Python", "React"])
        self.assertEqual(p["projects"][0]["title"], "ShopApp")
        self.assertEqual(p["headline"], "Software Developer")
        self.assertEqual(p["location"], "")
    def test_page_footers_dropped(self):
        p = P("Asha Rao\nDeveloper\nSkills\nPython\nPage 1 of 2\nProjects\nShop\n• x\nPage 2 of 2")
        self.assertEqual(p["skills"], ["Python"]); self.assertEqual(len(p["projects"]), 1)
    def test_common_headings(self):
        for h, sec in [("Technical Proficiency","skills"),("Key Skills","skills"),
                       ("Relevant Experience","experience"),("Project Experience","projects"),
                       ("Honors & Awards","certifications"),("Professional Profile","about"),
                       ("Education & Training","education"),("Work Experience & Projects","experience")]:
            self.assertEqual(_heading(h), sec, h)
    def test_skill_levels_dedupe(self):
        p = P("Asha Rao\nDeveloper\nSkills\nPython (Advanced), React - Intermediate, SQL 4/5, Docker 80%\nLanguages: Python, C++ (proficient)")
        self.assertEqual(p["skills"], ["Python","React","SQL","Docker","C++"])
    def test_score_above_school(self):
        p = P("Asha Rao\nDeveloper\nEducation\nCGPA 8.5/10\nIIIT Kota\nB.Tech 2027\nSkills\nPython")
        self.assertEqual(p["education"][0]["title"], "IIIT Kota")
    def test_intro_without_heading_becomes_about(self):
        intro = "I am a final year B.Tech student who builds full stack web applications with React and Flask and I am looking for software internships."
        p = P(f"Asha Rao\nasha@x.com\n{intro}\nSkills\nPython")
        self.assertEqual(p["about"], intro)
    def test_long_about_ends_on_sentence(self):
        p = P("Asha Rao\nDeveloper\nSummary\n" + "I build reliable web products for students. " * 40 + "\nSkills\nPython")
        self.assertTrue(p["about"].endswith(".") or p["about"].endswith("…"))
        self.assertLessEqual(len(p["about"]), 1101)

class Landing(unittest.TestCase):
    def test_hero_preview_visible_at_first_paint(self):
        self.assertIn('<div class="ba" aria-label="Sample before and after preview">', INDEX)
        self.assertNotIn('class="ba reveal"', INDEX)
    def test_demo_on_first_screen(self):
        self.assertLess(INDEX.index('id="heroDemo"'), INDEX.index('class="upload-card"'))
        self.assertIn("$('heroDemo').onclick=()=>$('sampleDemo').click();", INDEX)
    def test_api_warmed_on_idle(self):
        self.assertIn("requestIdleCallback(()=>warmApi()", INDEX)
        self.assertIn("fetch('/api/generate'", INDEX)
    def test_light_ghost_buttons_not_brown(self):
        self.assertIn('html[data-mode="light"] .btn.ghost{color:var(--text);background:transparent', INDEX)

if __name__ == "__main__":
    unittest.main()
