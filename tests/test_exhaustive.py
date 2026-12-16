"""Exhaustive regression tests (16 Dec production QA pass)."""
import io, os, sys, unittest, zipfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "api"))
from parser import parse_resume_text, extract_docx_text
from portfolio import render_portfolio, THEMES, LAYOUTS
from generate import generate, UploadError

BASE = "Jane Doe\nDeveloper\njane@example.com\nSkills\nPython, Java\n"

class ParserEdges(unittest.TestCase):
    def test_one_skill_per_bullet(self):
        p = parse_resume_text("Jane Doe\nDev\nSkills\n- Python\n- Rust\n- ObscureToolXYZ\n")
        self.assertEqual(p["skills"], ["Python", "Rust", "ObscureToolXYZ"])
    def test_skill_totals_consistent(self):
        p = parse_resume_text("Jane Doe\nDev\nSkills\nLanguages: Python, Java\nBackend: Python, Flask\n")
        self.assertEqual(len(p["skills"]), sum(len(v) for v in p["skill_groups"].values()))
    def test_project_tech_and_subtitle_lines_not_cards(self):
        p = parse_resume_text("Jane Doe\nDev\nProjects\nAgri App\nReact, Flask, MySQL\n"
                              "• Built crop predictions.\nNext App\nApplicant Tracking System\n• Tracked jobs.\n")
        self.assertEqual([x["title"] for x in p["projects"]], ["Agri App", "Next App"])
        self.assertEqual(p["projects"][0]["subtitle"], "React, Flask, MySQL")
    def test_project_description_sentence_not_card(self):
        p = parse_resume_text("Jane Doe\nDev\nProjects\nCool App\nBuilt it well for many users over time.\n")
        self.assertEqual(len(p["projects"]), 1)
        self.assertTrue(p["projects"][0]["details"])
    def test_unicode_and_long_text(self):
        p = parse_resume_text("José García\nDéveloppeur\nSummary\n" + "word " * 500 + "\nSkills\nPython, Java\n")
        self.assertIn("Python", p["skills"]); self.assertLessEqual(len(p["about"]), 1100)
    def test_docx_zip_bomb_rejected(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("word/document.xml", "<x>" + "A" * 6_000_000 + "</x>")
        with self.assertRaises(ValueError):
            extract_docx_text(buf.getvalue())
    def test_docx_malformed_xml(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("word/document.xml", "<not-xml")
        with self.assertRaises(ValueError):
            extract_docx_text(buf.getvalue())

class RenderEdges(unittest.TestCase):
    def test_attribute_xss_blocked(self):
        p = parse_resume_text(BASE)
        p["photo"] = 'data:image/png" onerror="alert(1)'
        p["github_projects"] = [{"name": "x", "repo": "javascript:alert(2)",
            "screenshots": ['data:image/png" onerror="alert(3)'], "live": "javascript:alert(4)"}]
        h = render_portfolio(p)
        self.assertNotIn('onerror="alert', h); self.assertNotIn('href="javascript:', h)
    def test_no_dead_contact_link(self):
        h = render_portfolio(parse_resume_text("Jane Doe\nDev\nSkills\nPython, Java\n"))
        self.assertNotIn('href="#contact"', h)
    def test_selected_theme_not_overridden_by_storage(self):
        h = render_portfolio(parse_resume_text(BASE), theme="charcoal-orange", layout="bento")
        self.assertIn('data-theme="charcoal-orange"', h); self.assertNotIn("localStorage", h)
    def test_all_theme_layout_combinations(self):
        p = parse_resume_text(BASE)
        for t in THEMES:
            for l in LAYOUTS:
                h = render_portfolio(p, theme=t, layout=l)
                self.assertIn(f'data-theme="{t}"', h); self.assertIn(f'data-layout="{l}"', h)
                self.assertIn("donut", h)
    def test_empty_profile_renders(self):
        h = render_portfolio({})
        self.assertIn("<!DOCTYPE html>", h)
    def test_mobile_menu_present(self):
        self.assertIn("menuBtn", render_portfolio(parse_resume_text(BASE)))

class ApiEdges(unittest.TestCase):
    def _multipart(self, fields):
        b = "----w2hboundary"; body = b""
        for name, (fn, data) in fields.items():
            body += f"--{b}\r\nContent-Disposition: form-data; name=\"{name}\"".encode()
            if fn: body += f"; filename=\"{fn}\"".encode()
            body += b"\r\n\r\n" + data + b"\r\n"
        return f"multipart/form-data; boundary={b}", body + f"--{b}--\r\n".encode()
    def test_wrong_content_type_400(self):
        with self.assertRaises(UploadError) as cm: generate("text/plain", b"hi")
        self.assertEqual(cm.exception.status, 400)
    def test_oversized_body_413(self):
        with self.assertRaises(UploadError) as cm: generate("multipart/form-data; boundary=x", b"A" * 7_000_000)
        self.assertEqual(cm.exception.status, 413)
    def test_concurrent_generations_isolated(self):
        sample = open(os.path.join(os.path.dirname(__file__), "..", "sample", "sample-resume.pdf"), "rb").read()
        ct, body = self._multipart({"resume": ("r.pdf", sample), "enhance": ("", b"0")})
        with ThreadPoolExecutor(8) as ex:
            results = list(ex.map(lambda _: generate(ct, body), range(16)))
        self.assertTrue(all(r["profile"]["name"] for r in results))
        self.assertTrue(all("portfolio_html" in r for r in results))

class FrontendMarkers(unittest.TestCase):
    def test_frontend_safety_and_instant_switch(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        a = open(os.path.join(root, "index.html")).read()
        b = open(os.path.join(root, "templates", "index.html")).read()
        self.assertEqual(a, b)
        self.assertIn('sandbox="allow-scripts', a)
        self.assertIn("applyChoice", a)
        self.assertIn("Popup blocked", a)

if __name__ == "__main__":
    unittest.main()
