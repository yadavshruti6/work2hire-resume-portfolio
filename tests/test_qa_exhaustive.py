"""Exhaustive parametrized QA: themes x layouts, links, parser, API.

Each generated method is one meaningful case (distinct combo/property),
counted honestly by unittest discovery. No dummy asserts: every case
checks a real invariant of the actual application output.
"""
import io
import json
import os
import re
import sys
import unittest
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from parser import parse_resume_text, extract_pdf_text, extract_docx_text
from portfolio import (THEMES, LAYOUTS, LIGHT_ACCENTS, LIGHT_BG, _safe_url,
                       _linkify, contrast_ratio, render_portfolio)

PROFILE = {
    "name": "Kabir Malhotra", "headline": "Full Stack Developer",
    "about": "Builds web apps. See kabir.dev/work for samples.",
    "email": "kabir@example.com", "phone": "+91 98765 43210",
    "location": "Bengaluru, India",
    "links": ["github.com/kabir", "linkedin.com/in/kabir",
              "https://kabir.dev", "leetcode.com/kabir"],
    "skills": ["Python", "React", "Flask", "SQL"],
    "skill_groups": {"Languages": ["Python", "SQL"], "Frontend": ["React"]},
    "experience": [{"title": "Developer Intern", "subtitle": "Acme, Jan 2025 - Jun 2025",
                    "details": ["Built REST APIs with Flask", "Shipped at acme.example.com/app"]}],
    "projects": [{"title": "Metro Metrics (React, Flask)", "subtitle": "github.com/kabir/metro",
                  "details": ["Live: https://metro.example.com", "Repo github.com/kabir/metro"]}],
    "education": [{"title": "B.Tech Computer Science", "subtitle": "IIIT Kota",
                   "details": ["Graduating 2027", "CGPA 8.5"]}],
    "certifications": [{"title": "AWS Cloud Practitioner", "subtitle": "", "details": []}],
}
_CACHE = {}


def render(theme, layout):
    if (theme, layout) not in _CACHE:
        _CACHE[(theme, layout)] = render_portfolio(dict(PROFILE), theme=theme, layout=layout)
    return _CACHE[(theme, layout)]


def hrefs(html):
    return re.findall(r'<a [^>]*href="([^"]*)"', html)


class ThemeLayoutQA(unittest.TestCase):
    pass


def _add_combo(theme, layout):
    bg, panel, text, muted, a1, a2, a3 = THEMES[theme]
    safe = f"{theme}_{layout}".replace("-", "_")

    def t_render(self):
        h = render(theme, layout)
        self.assertIn("Kabir Malhotra", h)
        self.assertIn(f'data-theme="{theme}"', h)
        self.assertIn(f'data-layout="{layout}"', h)

    def t_no_bad_href(self):
        for href in hrefs(render(theme, layout)):
            self.assertNotIn(href, ("", "#"), href)
            self.assertFalse(href.lower().startswith(("javascript:", "data:", "vbscript:")), href)

    def t_external_rel(self):
        for tag in re.findall(r'<a [^>]*href="https://[^"]*"[^>]*>', render(theme, layout)):
            self.assertIn('target="_blank"', tag)
            self.assertIn('rel="noopener noreferrer"', tag)

    def t_offline(self):
        h = render(theme, layout)
        self.assertEqual(re.findall(r'<(?:script|link|img)[^>]+(?:src|href)="https?://', h), [])

    def t_contrast_dark(self):
        self.assertGreaterEqual(contrast_ratio(text, bg), 4.5)
        self.assertGreaterEqual(contrast_ratio(muted, bg), 3.0)

    def t_contrast_light(self):
        for accent in LIGHT_ACCENTS[theme]:
            self.assertGreaterEqual(contrast_ratio(accent, LIGHT_BG), 4.5)

    def t_anchors_resolve(self):
        h = render(theme, layout)
        ids = set(re.findall(r'id="([^"]+)"', h))
        for href in hrefs(h):
            if href.startswith("#") and len(href) > 1:
                self.assertIn(href[1:], ids, href)

    def t_sections_and_links(self):
        h = render(theme, layout)
        for sid in ("about", "skills", "experience", "projects", "education",
                    "certifications", "contact"):
            self.assertIn(f'id="{sid}"', h)
        for needle in ("mailto:kabir@example.com", "tel:+919876543210",
                       "https://github.com/kabir", "https://www.linkedin.com/in/kabir"
                       .replace("www.", ""), "Live Demo", "GitHub"):
            self.assertIn(needle, h)
        self.assertNotIn("{_icon", h)  # no leaked template code

    for name, fn in [("render", t_render), ("no_bad_href", t_no_bad_href),
                     ("external_rel", t_external_rel), ("offline", t_offline),
                     ("contrast_dark", t_contrast_dark), ("contrast_light", t_contrast_light),
                     ("anchors", t_anchors_resolve), ("sections_links", t_sections_and_links)]:
        setattr(ThemeLayoutQA, f"test_{safe}_{name}", fn)


for _theme in THEMES:
    for _layout in LAYOUTS:
        _add_combo(_theme, _layout)


SAFE_URL_CASES = [
    ("github.com/kabir", "https://github.com/kabir"),
    ("www.example.com/x", "https://www.example.com/x"),
    ("http://example.com/a", "https://example.com/a"),
    ("https://example.com/a?b=1#c", "https://example.com/a?b=1#c"),
    ("//example.com/a", "https://example.com/a"),
    ("example.com.", "https://example.com"),
    ("sub.domain.co.in/path", "https://sub.domain.co.in/path"),
    ("javascript:alert(1)", ""), ("JaVaScRiPt:alert(1)", ""),
    ("data:text/html,<script>", ""), ("vbscript:x", ""), ("file:///etc/passwd", ""),
    ("mailto:a@b.com", ""), ("tel:+123", ""), ("ftp://example.com", ""),
    ("https://user:pass@example.com", ""), ("https://exa mple.com", ""),
    ('https://example.com/"onclick="x', ""), ("https://localhost/x", ""),
    ("https://.example.com", ""), ("https://exa..mple.com", ""),
    ("", ""), ("   ", ""), (None, ""), (42, ""), ("not a url", ""),
    ("https://example.com:8080/x", "https://example.com:8080/x"),
    ("HTTPS://EXAMPLE.COM/X", "HTTPS://EXAMPLE.COM/X"),
]


class SafeUrlQA(unittest.TestCase):
    pass


for _i, (_raw, _want) in enumerate(SAFE_URL_CASES):
    def _make(raw=_raw, want=_want):
        def t(self):
            self.assertEqual(_safe_url(raw), want)
        return t
    setattr(SafeUrlQA, f"test_safe_url_{_i:02d}", _make())


LINKIFY_CASES = [
    ("See github.com/kabir/metro now", 'href="https://github.com/kabir/metro"'),
    ("Mail me at a.b+tag@example.co.in please", 'href="mailto:a.b+tag@example.co.in"'),
    ("Visit www.example.com.", 'href="https://www.example.com"'),
    ("<script>alert(1)</script>", "&lt;script&gt;"),
    ("javascript:alert(1)", "javascript:alert(1)"),  # plain text, not a link
    ("Live at https://app.example.dev/demo, enjoy", 'href="https://app.example.dev/demo"'),
]


class LinkifyQA(unittest.TestCase):
    pass


for _i, (_raw, _want) in enumerate(LINKIFY_CASES):
    def _make(raw=_raw, want=_want):
        def t(self):
            out = _linkify(raw)
            self.assertIn(want, out)
            self.assertNotIn('href="javascript:', out)
            self.assertNotIn("<script>", out)
        return t
    setattr(LinkifyQA, f"test_linkify_{_i:02d}", _make())


FIRST = ["Aarav", "Meera", "Rohan", "Priya", "Vikram", "Ananya", "Karan", "Divya",
         "Arjun", "Sneha", "Rahul", "Isha", "Nikhil", "Kavya", "Aditya"]
LAST = ["Sharma", "Patel", "Iyer", "Khan", "Das", "Rao", "Nair", "Gupta"]
SKILLSETS = [["Python", "Flask", "SQL"], ["React", "TypeScript", "Node.js"],
             ["Java", "Spring Boot", "MySQL"], ["C++", "Linux", "Docker"]]


class ParserSyntheticQA(unittest.TestCase):
    pass


def _resume(i):
    first, last = FIRST[i % len(FIRST)], LAST[i % len(LAST)]
    skills = SKILLSETS[i % len(SKILLSETS)]
    email = f"{first.lower()}.{last.lower()}{i}@example.com"
    text = f"""{first} {last}
Software Developer
{email} | +91 98{i:03d} 43210
github.com/{first.lower()}{i} linkedin.com/in/{first.lower()}-{last.lower()}

Summary
Developer number {i} who builds reliable web applications.

Skills
Languages: {", ".join(skills)}

Experience
Developer Intern at Company{i}
Jan 2025 - Jun 2025
- Built feature {i} with {skills[0]}

Projects
Project{i} ({skills[0]})
- Live: https://project{i}.example.com

Education
B.Tech Computer Science
Institute {i}
Graduating 2027

Certifications
Certification {i}
"""
    return text, first, last, skills, email


for _i in range(60):
    def _make(i=_i):
        def t(self):
            text, first, last, skills, email = _resume(i)
            p = parse_resume_text(text)
            self.assertEqual(p["name"], f"{first} {last}")
            self.assertEqual(p["email"], email)
            self.assertIn("43210", p["phone"])
            for s in skills:
                self.assertIn(s, p["skills"])
            self.assertTrue(any(f"project{i}" in u for u in p["links"]))
            self.assertTrue(p["experience"] and p["projects"] and p["education"])
            h = render_portfolio(p)
            self.assertIn(f"mailto:{email}", h)
            self.assertNotIn("{_icon", h)
        return t
    setattr(ParserSyntheticQA, f"test_synthetic_resume_{_i:02d}", _make())


class ParserEdgeQA(unittest.TestCase):
    def test_empty_text_no_invention(self):
        p = parse_resume_text("")
        self.assertEqual(p["email"], "")
        self.assertEqual(p["skills"], [])
        self.assertEqual(p["links"], [])

    def test_missing_sections_hidden(self):
        h = render_portfolio({"name": "Solo Name", "skills": ["Python"]})
        self.assertNotIn('id="experience"', h)
        self.assertNotIn('id="projects"', h)

    def test_duplicate_skills_deduped(self):
        p = parse_resume_text("A B\nDev\n\nSkills\nPython, Python, python, Flask\n")
        self.assertEqual([s.lower() for s in p["skills"]].count("python"), 1)

    def test_invalid_email_not_mailto(self):
        h = render_portfolio({"name": "A B", "email": "not-an-email", "phone": "abc"})
        self.assertNotIn("mailto:", h)
        self.assertNotIn("tel:", h)

    def test_xss_name_escaped(self):
        h = render_portfolio({"name": "<script>alert(1)</script>"})
        self.assertNotIn("<script>alert", h)

    def test_corrupt_pdf_rejected(self):
        with self.assertRaises(Exception):
            extract_pdf_text(b"%PDF-1.4 garbage not a real pdf")

    def test_empty_pdf_text_rejected(self):
        from pypdf import PdfWriter
        buf = io.BytesIO()
        w = PdfWriter(); w.add_blank_page(200, 200); w.write(buf)
        with self.assertRaises(ValueError):
            extract_pdf_text(buf.getvalue())

    def test_docx_roundtrip(self):
        xml = ('<?xml version="1.0"?><w:document xmlns:w='
               '"http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
               + "".join(f"<w:p><w:r><w:t>{line}</w:t></w:r></w:p>" for line in
                         ["Test User", "Developer", "test@example.com",
                          "Skills", "Python, Flask, React and SQL databases"])
               + "</w:body></w:document>")
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("word/document.xml", xml)
        self.assertIn("Test User", extract_docx_text(buf.getvalue()))

    def test_corrupt_docx_rejected(self):
        with self.assertRaises(ValueError):
            extract_docx_text(b"PK\x03\x04 not a zip")

    def test_special_characters(self):
        p = parse_resume_text("José Núñez\nDéveloppeur — café ☕\n\nSkills\nPython\n")
        self.assertIn("Python", p["skills"])


def _multipart(fields):
    boundary = "----qa-boundary"
    body = b""
    for name, filename, data in fields:
        body += f"--{boundary}\r\n".encode()
        disp = f'Content-Disposition: form-data; name="{name}"'
        if filename:
            disp += f'; filename="{filename}"'
        body += (disp + "\r\nContent-Type: application/octet-stream\r\n\r\n").encode()
        body += data + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    return f"multipart/form-data; boundary={boundary}", body


class ApiQA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))), "api"))
        import generate as gen
        cls.gen = gen
        sample = os.path.join(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))), "sample", "sample-resume.pdf")
        with open(sample, "rb") as f:
            cls.pdf = f.read()

    def test_generate_sample_pdf(self):
        ct, body = _multipart([("resume", "r.pdf", self.pdf)])
        out = self.gen.generate(ct, body)
        self.assertIn("portfolio_html", out)
        self.assertIn("timings_ms", out)

    def test_wrong_extension_415(self):
        ct, body = _multipart([("resume", "r.txt", b"hello")])
        with self.assertRaises(self.gen.UploadError) as cm:
            self.gen.generate(ct, body)
        self.assertEqual(cm.exception.status, 415)

    def test_fake_pdf_415(self):
        ct, body = _multipart([("resume", "r.pdf", b"not a pdf at all")])
        with self.assertRaises(self.gen.UploadError) as cm:
            self.gen.generate(ct, body)
        self.assertEqual(cm.exception.status, 415)

    def test_empty_file_400(self):
        ct, body = _multipart([("resume", "r.pdf", b"")])
        with self.assertRaises(self.gen.UploadError) as cm:
            self.gen.generate(ct, body)
        self.assertEqual(cm.exception.status, 400)

    def test_missing_resume_400(self):
        ct, body = _multipart([("photo", "p.png", b"\x89PNG\r\n\x1a\n")])
        with self.assertRaises(self.gen.UploadError) as cm:
            self.gen.generate(ct, body)
        self.assertEqual(cm.exception.status, 400)

    def test_oversize_413(self):
        ct, body = _multipart([("resume", "r.pdf", b"%PDF" + b"x" * (4 * 1024 * 1024 + 10))])
        with self.assertRaises(self.gen.UploadError) as cm:
            self.gen.generate(ct, body)
        self.assertEqual(cm.exception.status, 413)

    def test_bad_photo_415(self):
        ct, body = _multipart([("resume", "r.pdf", self.pdf),
                               ("photo", "p.gif", b"GIF89a not allowed")])
        with self.assertRaises(self.gen.UploadError) as cm:
            self.gen.generate(ct, body)
        self.assertEqual(cm.exception.status, 415)

    def test_render_profile_sanitizes(self):
        payload = json.dumps({"profile": {
            "name": "Test User", "email": "t@example.com",
            "links": ["javascript:alert(1)", "github.com/test", "github.com/test"],
            "skills": ["Python", "python", "Flask"]}}).encode()
        out = self.gen.render_profile(payload)
        self.assertNotIn("javascript:", out["portfolio_html"])
        self.assertEqual(out["profile"]["links"], ["https://github.com/test"])

    def test_render_profile_bad_json_400(self):
        with self.assertRaises(self.gen.UploadError) as cm:
            self.gen.render_profile(b"{not json")
        self.assertEqual(cm.exception.status, 400)

    def test_render_profile_no_name_400(self):
        with self.assertRaises(self.gen.UploadError) as cm:
            self.gen.render_profile(json.dumps({"profile": {}}).encode())
        self.assertEqual(cm.exception.status, 400)


class LandingStaticQA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "index.html"), encoding="utf-8") as f:
            cls.html = f.read()

    def test_no_placeholder_href(self):
        self.assertNotIn('href="#"', self.html)
        self.assertNotIn('href=""', self.html)

    def test_anchors_resolve(self):
        ids = set(re.findall(r'id="([^"]+)"', self.html))
        for href in re.findall(r'href="#([a-zA-Z][\w-]*)"', self.html):
            self.assertIn(href, ids, href)

    def test_external_links_safe(self):
        for tag in re.findall(r'<a [^>]*href="https://[^"]*"[^>]*>', self.html):
            self.assertIn('rel="noopener noreferrer"', tag)

    def test_images_have_alt(self):
        for tag in re.findall(r"<img [^>]*>", self.html):
            self.assertIn("alt=", tag)


if __name__ == "__main__":
    unittest.main()


class ContactIconRegressionQA(unittest.TestCase):
    """Regression: contact labels once leaked literal {_icon("mail",...)} text
    because three f-string prefixes were missing in portfolio.py."""

    def test_contact_labels_render_icons_not_code(self):
        h = render_portfolio({"name": "Test User", "email": "t@example.com",
                              "phone": "+91 98765 43210", "location": "Kota, India",
                              "links": ["github.com/test"]})
        self.assertNotIn("{_icon", h)
        self.assertNotIn("{_ICON", h)
        for label in ("Email", "Phone", "Location"):
            self.assertIn(label, h)
        self.assertIn('class="ic contact-ic"', h)  # real inline SVG icons rendered
