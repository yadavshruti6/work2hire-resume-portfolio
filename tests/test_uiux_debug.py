"""UI/UX checklist + debugging-checklist regression tests.

Covers: premium landing markers, upload drag/drop + file info +
remove/replace, spinner-only generation (no modal/progress/skeleton),
spec endpoints (/api/generate-portfolio, /api/health), styled 404,
favicon/footer, accessibility focus, responsive overflow guards,
stale-data isolation between generations, and security headers of the
error contract (no stack traces / internals in API errors).
Run: python -m unittest discover -s tests -v
"""
import json
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "api"))
from generate import generate, UploadError  # noqa: E402
from test_full import make_pdf, multipart  # noqa: E402

INDEX = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
TEMPLATE = open(os.path.join(ROOT, "templates", "index.html"),
                encoding="utf-8").read()


class TestLandingUiux(unittest.TestCase):
    def test_index_copies_byte_identical(self):
        self.assertEqual(INDEX, TEMPLATE)

    def test_hero_and_cta(self):
        self.assertIn("You've built the experience.", INDEX)
        self.assertIn("One upload. Zero form-filling. A seriously good first impression.", INDEX)
        self.assertIn("Build My Portfolio →", INDEX)
        self.assertIn("now build the impression", INDEX.lower())

    def test_upload_drag_drop_file_info_remove_replace(self):
        for marker in ('id="drop"', "dragenter", "dragover", "drop",
                       "Browse Resume", "Up to 4 MB",
                       'id="fileName"', 'id="fileMeta"',
                       'id="replaceFile"', 'id="removeFile"',
                       "Replace selected resume", "Remove selected resume"):
            self.assertIn(marker, INDEX, marker)

    def test_spinner_only_no_modal_progress_skeleton(self):
        for gone in ("Uploading Resume", "Extracting Information",
                     "Organising Profile", 'id="stage4"', 'id="genSkeleton"',
                     'id="processModal"', 'id="progressWrap"'):
            self.assertNotIn(gone, INDEX, gone)
        for marker in ("success-banner", "Your portfolio is ready.",
                       "btn-spin", "Creating…"):
            self.assertIn(marker, INDEX, marker)

    def test_accessibility_and_responsive_guards(self):
        for marker in (":focus-visible", "prefers-reduced-motion",
                       "overflow-x:hidden", "overflow-wrap:anywhere",
                       'aria-live="polite"', 'role="alert"',
                       'aria-expanded', "skip"):
            self.assertIn(marker, INDEX, marker)

    def test_favicon_logo_footer(self):
        self.assertIn('rel="icon"', INDEX)
        self.assertIn("Portfolio<b> Studio</b>", INDEX)
        self.assertIn("<footer>", INDEX)

    def test_frontend_uses_spec_endpoint(self):
        self.assertIn("/api/generate-portfolio", INDEX)

    def test_stale_result_cleared_before_generate(self):
        self.assertIn("$('summary').innerHTML=''", INDEX)
        self.assertNotIn("busy=true;portfolio='';", INDEX)  # failure keeps previous portfolio


class TestEndpointsAnd404(unittest.TestCase):
    def test_health_module(self):
        import health  # api/health.py
        self.assertTrue(hasattr(health, "handler"))

    def test_vercel_rewrites(self):
        cfg = json.load(open(os.path.join(ROOT, "vercel.json")))
        pairs = {(r["source"], r["destination"]) for r in cfg["rewrites"]}
        self.assertIn(("/api/generate-portfolio", "/api/generate"), pairs)
        self.assertIn(("/health", "/api/health"), pairs)

    def test_styled_404_page(self):
        page = open(os.path.join(ROOT, "404.html"), encoding="utf-8").read()
        self.assertIn("404", page)
        self.assertIn('href="/"', page)
        self.assertIn('rel="icon"', page)

    def test_app_routes_health_and_404(self):
        app = open(os.path.join(ROOT, "app.py"), encoding="utf-8").read()
        self.assertIn('"/api/health"', app)
        self.assertIn('"404.html"', app)


class TestDebuggingChecklist(unittest.TestCase):
    """Edge PDFs, stale data, security of the error contract."""

    def test_second_generation_has_no_stale_data(self):
        ct, body = multipart(make_pdf(
            ["Alice First\nSoftware Developer\nalice@example.com\nSummary\nDeveloper building web applications with Python.\nSkills\nPython, Flask, SQL\nEducation\nB.Tech, Institute A, 2027\n"]))
        first = generate(ct, body)
        ct, body = multipart(make_pdf(
            ["Bob Second\nFrontend Developer\nbob@example.com\nSummary\nDeveloper building web interfaces with React.\nSkills\nReact, JavaScript, CSS\nEducation\nB.Tech, Institute B, 2027\n"]))
        second = generate(ct, body)
        self.assertIn("Alice First", first["portfolio_html"])
        self.assertIn("Bob Second", second["portfolio_html"])
        self.assertNotIn("Alice First", second["portfolio_html"])
        self.assertNotIn("alice@example.com", second["portfolio_html"])

    def test_error_messages_leak_no_internals(self):
        for data, name in ((b"", "resume.pdf"),
                           (b"%PDF-1.4 garbage", "resume.pdf"),
                           (b"hello", "resume.txt")):
            with self.assertRaises(UploadError) as cm:
                generate(*multipart(data, name))
            msg = str(cm.exception)
            for leak in ("Traceback", "File \"", "site-packages", "/home/"):
                self.assertNotIn(leak, msg)

    def test_long_name_and_skills_render(self):
        name = "A" * 60 + " " + "B" * 60
        ct, body = multipart(make_pdf(
            [f"{name}\nSoftware Developer\ndev@example.com\nSummary\nDeveloper building many web applications.\nSkills\n" +
             ", ".join(f"Skill{i}" for i in range(40)) + "\n"]))
        html = generate(ct, body)["portfolio_html"]
        self.assertIn("overflow-x:hidden", html.replace(" ", ""))


if __name__ == "__main__":
    unittest.main()


class TestClickableUrls(unittest.TestCase):
    RESUME = (
        "Url Tester\nSoftware Developer\nurl@example.com | +91 95555 79927\n"
        "github.com/urltester | linkedin.com/in/url-tester | "
        "www.urltester.dev\n"
        "Summary\nDeveloper building web applications.\n"
        "Skills\nPython, React, SQL\n"
        "Projects\nCool App (React, Flask)\n"
        "- Code at github.com/urltester/cool-app and live at "
        "cool-app.vercel.app/home\n"
        "- Mirror http://example.com/cool and mail me at url@example.com\n"
        "Education\nB.Tech, Institute U, 2027\n")

    def test_parser_bare_domains_become_https(self):
        from parser import parse_resume_text
        p = parse_resume_text(self.RESUME)
        self.assertIn("https://github.com/urltester", p["links"])
        self.assertIn("https://linkedin.com/in/url-tester", p["links"])
        self.assertIn("https://www.urltester.dev", p["links"])

    def test_download_html_all_links_clickable(self):
        ct, body = multipart(make_pdf([self.RESUME]))
        html = generate(ct, body)["portfolio_html"]  # = downloaded file
        for href in ('href="mailto:url@example.com"',
                     'href="tel:+919555579927"',
                     'href="https://github.com/urltester"',
                     'href="https://linkedin.com/in/url-tester"',
                     'href="https://github.com/urltester/cool-app"',
                     'href="https://cool-app.vercel.app/home"',
                     'href="https://example.com/cool"'):
            self.assertIn(href, html, href)
        self.assertIn(">GitHub", html)
        self.assertIn(">Live Demo", html)
        self.assertIn("cursor:pointer", html)
        self.assertNotIn('href="http://', html)  # https fix everywhere

    def test_sanitize_rejects_dangerous_urls(self):
        from portfolio import _safe_url
        for bad in ("javascript:alert(1)", "data:text/html;base64,x",
                    "vbscript:x", "file:///etc/passwd",
                    'https://example.com/"onclick="x',
                    "https://user:pass@example.com/",
                    "https://nodot/path", "", None, 42):
            self.assertEqual(_safe_url(bad), "", bad)
        self.assertEqual(_safe_url("github.com/a/b"),
                         "https://github.com/a/b")
        self.assertEqual(_safe_url("http://example.com"),
                         "https://example.com")
        self.assertEqual(_safe_url("//example.com/x"),
                         "https://example.com/x")
