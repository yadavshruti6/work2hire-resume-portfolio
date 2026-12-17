"""Repeat-polish round (17 Dec 2026): Review edits must not drop media.

- Uploaded photo survives generate -> Review-Profile re-render.
- Invalid/mismatched/oversize photo data URIs are dropped, never rendered.
- GitHub enrichment re-runs on re-render when enhance=1 (screenshots
  survive edits without shipping data URIs back and forth).
- Render body cap fits a max-size photo; oversize is a clean 413.
- GitHub fetch refuses non-GitHub hosts/redirects and truncated images;
  WebP magic must be RIFF+WEBP, not RIFF alone.
- Security headers on API/local handlers; duplicate screenshot removed.
- Frontend preserves per-project user images across Review edits.
"""
import base64
import hashlib
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "api"))

import generate as gen
import github_enrich as gh

PNG = b"\x89PNG\r\n\x1a\n" + b"x" * 5000
PHOTO_URI = "data:image/png;base64," + base64.b64encode(PNG).decode()


def render(profile, **extra):
    return gen.render_profile(json.dumps({"profile": profile, **extra}).encode())


class PhotoPreserved(unittest.TestCase):
    def test_photo_survives_review_edit(self):
        out = render({"name": "A B", "headline": "Dev", "photo": PHOTO_URI})
        self.assertEqual(out["profile"]["photo"], PHOTO_URI)
        self.assertIn('class="avatar"', out["portfolio_html"])
        self.assertIn(PHOTO_URI, out["portfolio_html"])

    def test_invalid_photo_dropped_not_rendered(self):
        bad = [
            "data:image/png;base64,not!!base64",
            "data:image/png;base64," + base64.b64encode(b"not a png at all").decode(),
            "data:image/jpeg;base64," + base64.b64encode(PNG).decode(),  # magic mismatch
            "https://evil.example.com/x.png",
            "data:image/svg+xml;base64,PHN2Zz48L3N2Zz4=",
            "data:image/png;base64," + base64.b64encode(
                b"\x89PNG\r\n\x1a\n" + b"x" * (gen.PHOTO_MAX + 1)).decode(),
        ]
        for uri in bad:
            out = render({"name": "A B", "photo": uri})
            self.assertNotIn("photo", out["profile"], uri[:60])
            self.assertNotIn('class="avatar"', out["portfolio_html"], uri[:60])

    def test_render_cap_fits_max_photo_and_413s_beyond(self):
        self.assertGreaterEqual(gen.RENDER_MAX, gen.PHOTO_MAX * 4 // 3 + 100_000)
        with self.assertRaises(gen.UploadError) as cm:
            gen.render_profile(b"x" * (gen.RENDER_MAX + 1))
        self.assertEqual(cm.exception.status, 413)


class GithubReenrich(unittest.TestCase):
    def test_enhance_reruns_on_render(self):
        calls = []

        def fake_enrich(links, extra=""):
            calls.append((list(links), extra))
            return [{"repo": "https://github.com/a/app", "name": "app",
                     "live": "", "screenshots": [PHOTO_URI]}]

        orig = gen.github_enrich
        gen.github_enrich = fake_enrich
        try:
            out = render({"name": "A B", "projects": [{"title": "App"}],
                          "links": ["https://github.com/a/app"]},
                         enhance="1", github_url="https://github.com/a/app")
        finally:
            gen.github_enrich = orig
        self.assertEqual(calls, [(["https://github.com/a/app"],
                                  "https://github.com/a/app")])
        self.assertIn("Real GitHub screenshot", out["portfolio_html"])
        # Screenshots are not shipped back in the profile payload.
        self.assertNotIn("github_projects", out["profile"])

    def test_no_enhance_no_fetch(self):
        def boom(links, extra=""):
            raise AssertionError("must not fetch")

        orig = gen.github_enrich
        gen.github_enrich = boom
        try:
            out = render({"name": "A B"}, enhance="0")
        finally:
            gen.github_enrich = orig
        self.assertIn("<!DOCTYPE html>", out["portfolio_html"])


class GithubFetchGuards(unittest.TestCase):
    def test_fetch_refuses_non_github_host(self):
        for url in ("https://evil.example.com/x.png",
                    "http://raw.githubusercontent.com/a/b/main/x.png",
                    "https://127.0.0.1/admin"):
            with self.assertRaises(ValueError):
                gh._fetch(url, 1000)

    def test_redirect_guard_refuses_off_host(self):
        handler = gh._GuardedRedirect()
        with self.assertRaises(ValueError):
            handler.redirect_request(None, None, 302, "Found", {},
                                     "https://evil.example.com/x.png")

    def test_truncated_image_not_embedded(self):
        def fake(url, limit, allow_truncate=False):
            if url.endswith("README.md"):
                return b"![Screenshot](s.png)"
            raise ValueError("response larger than limit")

        got = gh.enrich(["https://github.com/alice/cool-app"], fetcher=fake)
        self.assertEqual(got[0]["screenshots"], [])

    def test_riff_without_webp_not_embedded(self):
        def fake(url, limit, allow_truncate=False):
            if url.endswith("README.md"):
                return b"![Screenshot](s.webp)"
            return b"RIFF" + b"x" * 5000  # no WEBP marker

        got = gh.enrich(["https://github.com/alice/cool-app"], fetcher=fake)
        self.assertEqual(got[0]["screenshots"], [])


class HeadersAndAssets(unittest.TestCase):
    def test_security_headers_defined_and_wired(self):
        names = {k for k, _ in gen.SECURITY_HEADERS}
        self.assertTrue({"X-Content-Type-Options", "X-Frame-Options",
                         "Referrer-Policy"} <= names)
        for rel in ("app.py", "api/generate.py", "api/render.py", "api/health.py"):
            src = open(os.path.join(ROOT, rel), encoding="utf-8").read()
            self.assertIn("X-Content-Type-Options", src if rel == "api/health.py"
                          else src + str(gen.SECURITY_HEADERS), rel)
            self.assertTrue("SECURITY_HEADERS" in src or "nosniff" in src, rel)

    def test_render_route_length_validation(self):
        for rel in ("app.py", "api/render.py"):
            src = open(os.path.join(ROOT, rel), encoding="utf-8").read()
            self.assertIn("RENDER_MAX", src, rel)
            self.assertIn("413", src, rel)

    def test_no_duplicate_screenshots(self):
        shots = os.path.join(ROOT, "screenshots")
        hashes = {}
        for name in sorted(os.listdir(shots)):
            digest = hashlib.md5(open(os.path.join(shots, name), "rb").read()).hexdigest()
            self.assertNotIn(digest, hashes, f"{name} duplicates {hashes.get(digest)}")
            hashes[digest] = name
        readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
        self.assertNotIn("14-upload-section", readme)

    def test_frontend_preserves_project_images_on_review(self):
        for rel in ("index.html", "templates/index.html"):
            src = open(os.path.join(ROOT, rel), encoding="utf-8").read()
            self.assertIn("savedProjImgs", src, rel)
            self.assertIn("enhance:$('enhance').checked?'1':'0'", src, rel)
            self.assertIn("delete p.github_projects", src, rel)
        a = open(os.path.join(ROOT, "index.html"), "rb").read()
        b = open(os.path.join(ROOT, "templates/index.html"), "rb").read()
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()


class HeadRequests(unittest.TestCase):
    def test_head_handlers_present(self):
        for rel in ("app.py", "api/generate.py", "api/health.py"):
            src = open(os.path.join(ROOT, rel), encoding="utf-8").read()
            self.assertIn("def do_HEAD", src, rel)
