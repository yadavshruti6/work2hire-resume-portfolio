"""Minor-polish regression tests (live-found issues, 16 Dec night)."""
import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "api"))
from parser import extract_pdf_text, parse_resume_text
from portfolio import render_portfolio

BASE = ("Jane Doe\nDeveloper\njane@example.com\nSummary\nBuilds web apps.\n"
        "Skills\nPython, React\n"
        "Experience\nAcme (2025)\n- Built things.\n"
        "Projects\nCool App (React)\n- A cool app.\n"
        "Education\nB.Tech, XYZ, 2027\n")


def index_html():
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as fh:
        return fh.read()


class StickyBarClearance(unittest.TestCase):
    def test_page_spacer_and_toast_above_bar(self):
        html = index_html()
        self.assertIn("--sticky-clearance:124px", html)
        self.assertIn("body.has-sticky{padding-bottom:var(--sticky-clearance)}", html)
        self.assertIn("body.has-sticky #toast{bottom:calc(var(--sticky-clearance) + 28px)}", html)
        self.assertIn("body.has-sticky #backTop{bottom:calc(var(--sticky-clearance) - 14px)}", html)
        self.assertIn("scroll-padding-bottom:var(--sticky-clearance)", html)
        # show/hide keeps the body spacer in sync with the bar
        self.assertIn("function setSticky(on)", html)
        self.assertIn("document.body.classList.toggle('has-sticky',on)", html)
        self.assertIn("setSticky(true);", html)
        self.assertIn("setSticky(false);", html)
        self.assertNotIn("$('stickyBar').classList.add('show')", html)

    def test_toast_hidden_state_never_overlaps_sticky_bar(self):
        # Regression (live bug): toast hid only by sliding down 80px, so with
        # the sticky bar raising its bottom it settled ON the bar, visible
        # forever. Hidden state must be invisible + non-interactive.
        html = index_html()
        self.assertIn("opacity:0;visibility:hidden;pointer-events:none", html)
        self.assertIn("#toast.show{transform:translate(-50%,0);opacity:1;visibility:visible", html)
        self.assertNotIn("translate(-50%,80px)", html)
        self.assertNotIn("#toast{bottom:150px", html)
        # auto-dismiss well under 3.5s, timer reset on re-trigger
        self.assertIn("clearTimeout(toastTimer);toastTimer=setTimeout(()=>t.classList.remove('show'),2600)", html)


class GeneratedOverflowAndSelects(unittest.TestCase):
    def test_no_horizontal_overflow_and_full_theme_names(self):
        html = render_portfolio(parse_resume_text(BASE))
        self.assertIn("html,body{overflow-x:hidden}", html)
        self.assertIn("@supports(overflow:clip){html,body{overflow-x:clip}}", html)
        self.assertIn("#themeSel{min-width:min(198px,72vw);max-width:min(224px,80vw)}", html)
        self.assertIn("nav{flex-wrap:wrap;row-gap:8px}", html)
        # landing preview toolbar select also fits the longest label
        self.assertIn("#theme2{min-width:min(198px,86vw);max-width:232px}", index_html())


class SectionRenumbering(unittest.TestCase):
    def test_kicker_numbers_are_css_counters(self):
        html = render_portfolio(parse_resume_text(BASE))
        # No hard-coded numbers: display:none sections do not increment
        # CSS counters, so hiding one renumbers the rest automatically
        # in both the preview and the downloaded file.
        self.assertNotIn("01 &middot;", html)
        self.assertNotIn("04 &middot;", html)
        self.assertIn('<span class="k-num" aria-hidden="true"></span> &middot; Experience', html)
        self.assertIn("main{counter-reset:w2h-sec}", html)
        self.assertIn("main section{counter-increment:w2h-sec}", html)
        self.assertIn(".k-num:before{content:counter(w2h-sec,decimal-leading-zero)}", html)
        # the hide toggle still ships display:none into preview + download
        self.assertIn("nav .links a[href=\"#'+c.value+'\"]{display:none}", index_html())


class QueryStringRouting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app as app_module
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), app_module.Handler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=5) as r:
            return r.status, r.read()

    def test_root_and_health_with_query_string(self):
        status, body = self.get("/?v=5097317")
        self.assertEqual(status, 200)
        self.assertIn(b"Resume", body)
        status, body = self.get("/health?x=1")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"status": "ok"})
        status, body = self.get("/sample/sample-resume.pdf?v=2")
        self.assertEqual(status, 200)
        self.assertTrue(body.startswith(b"%PDF"))

    def test_generate_post_with_query_string_not_404(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/generate?x=1",
            data=b"hi", headers={"Content-Type": "text/plain"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as cm:
            urllib.request.urlopen(req, timeout=5)
        self.assertNotEqual(cm.exception.code, 404)  # routed; validation error instead

    def test_vercel_root_rewrite(self):
        with open(os.path.join(ROOT, "vercel.json"), encoding="utf-8") as fh:
            cfg = json.load(fh)
        self.assertIn({"source": "/", "destination": "/index.html"}, cfg.get("rewrites", []))
        self.assertIn("api/generate.py", cfg["functions"])


class SampleExperience(unittest.TestCase):
    def test_sample_has_two_experience_entries(self):
        with open(os.path.join(ROOT, "sample", "sample-resume.pdf"), "rb") as fh:
            profile = parse_resume_text(extract_pdf_text(fh.read()))
        self.assertEqual(len(profile["experience"]), 2)
        titles = [e["title"] for e in profile["experience"]]
        self.assertIn("Northwind", titles[0])
        self.assertIn("PixelWorks", titles[1])
        self.assertTrue(all(e["details"] for e in profile["experience"]))
        self.assertEqual(len(profile["skills"]), 7)
        self.assertEqual(len(profile["projects"]), 2)


if __name__ == "__main__":
    unittest.main()


class ModeToggleVisibility(unittest.TestCase):
    def test_landing_mode_toggle_prominent(self):
        index = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
        self.assertIn('id="modeIcon"', index)
        self.assertIn('id="modeLabel"', index)
        self.assertIn("MODE_ICONS", index)
        self.assertIn("#mode{display:inline-flex", index)
        self.assertIn("border:1.5px solid var(--a1)", index)

    def test_generated_mode_toggle_prominent(self):
        from portfolio import render_portfolio
        html = render_portfolio({"name": "Test Person", "headline": "Dev",
                                 "skills": ["Python"], "projects": [],
                                 "experience": [], "education": []})
        self.assertIn("☀ Light", html)
        self.assertIn("🌙 Dark", html)
        self.assertIn("nav button#mode", html)
