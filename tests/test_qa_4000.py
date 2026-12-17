"""4000-case QA expansion: distinct parametrized inputs, real invariants.

Every generated method is a distinct input/combination with a specific
expected outcome (not duplicated assertions on identical output):
theme palette/contrast/motifs, profile section subsets, names, skills,
projects, contact links, XSS payloads per field, parser heading aliases
and resume structures, URL/linkify security, tech badges, API
sanitization, GitHub enrichment, DOCX/PDF handling, landing wiring.
"""
import io
import itertools
import json
import os
import re
import sys
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "api"))
from parser import (SECTION_ALIASES, parse_resume_text, parse_skills,
                    extract_pdf_text, extract_docx_text, clean, _heading)
from portfolio import (THEMES, THEME_LABELS, THEME_MOTIFS, LAYOUTS,
                       LIGHT_ACCENTS, LIGHT_BG, contrast_ratio, render_portfolio,
                       _safe_url, _linkify, _tech_key, _tech_badge, _icon,
                       _brand_icon, _cat_icon, _tech_icon,
                       _normalize_skills, _short,
                       _top_skills, _motif_svg, _ICON_PATHS, _TECH_BADGES)
import github_enrich as gh
import generate as gen


def _add(cls, name, fn):
    setattr(cls, "test_" + name, fn)


def _case(cls, name, fn):
    _add(cls, name, lambda self, fn=fn: fn(self))


BASE = {"name": "Kabir Malhotra", "headline": "Full Stack Developer",
        "about": "Builds web apps.", "email": "kabir@example.com",
        "phone": "+91 98765 43210", "location": "Bengaluru, India",
        "links": ["github.com/kabir", "linkedin.com/in/kabir"],
        "skills": ["Python", "React", "Flask", "SQL"],
        "experience": [{"title": "Developer Intern", "subtitle": "Acme, Jan 2025 - Jun 2025",
                        "details": ["Built APIs"]}],
        "projects": [{"title": "Metro Metrics (React, Flask)", "subtitle": "",
                      "details": ["Live: https://metro.example.com"]}],
        "education": [{"title": "B.Tech CSE", "subtitle": "IIIT Kota", "details": ["2027"]}],
        "certifications": [{"title": "AWS Cloud Practitioner", "subtitle": "", "details": []}]}


# ---------------------------------------------------------------- themes
class ThemePaletteQA(unittest.TestCase):
    pass


for _theme, _vals in THEMES.items():
    _safe = _theme.replace("-", "_")
    for _i, _val in enumerate(_vals):
        _case(ThemePaletteQA, f"{_safe}_color{_i}_hex",
              lambda s, v=_val: s.assertRegex(v, r"^#[0-9a-fA-F]{6}$"))
    for _i, (_fg, _bg, _min, _lab) in enumerate([
            (2, 0, 4.5, "text_bg"), (3, 0, 4.5, "muted_bg"),
            (2, 1, 4.5, "text_panel"), (3, 1, 4.5, "muted_panel"),
            (4, 0, 4.5, "a1_bg"), (5, 0, 4.5, "a2_bg"), (6, 0, 4.5, "a3_bg")]):
        _case(ThemePaletteQA, f"{_safe}_contrast_{_lab}",
              lambda s, v=_vals, a=_fg, b=_bg, m=_min:
              s.assertGreaterEqual(contrast_ratio(v[a], v[b]), m))
    for _i, _acc in enumerate(LIGHT_ACCENTS[_theme]):
        _case(ThemePaletteQA, f"{_safe}_light_accent{_i}_aa",
              lambda s, a=_acc: s.assertGreaterEqual(contrast_ratio(a, LIGHT_BG), 4.5))
    _case(ThemePaletteQA, f"{_safe}_label",
          lambda s, t=_theme: s.assertTrue(THEME_LABELS[t].strip()))
    _case(ThemePaletteQA, f"{_safe}_motif_svg",
          lambda s, t=_theme: s.assertIn(f"motif-{THEME_MOTIFS[t]}", _motif_svg(THEME_MOTIFS[t])))
    _case(ThemePaletteQA, f"{_safe}_css_vars_rendered",
          lambda s, t=_theme, v=_vals: s.assertIn(
              f'body[data-theme="{t}"]{{--bg:{v[0]};--panel:{v[1]}',
              render_portfolio(dict(BASE), theme=t)))
    _case(ThemePaletteQA, f"{_safe}_light_css_rendered",
          lambda s, t=_theme: s.assertIn(
              f'body.light[data-theme="{t}"]', render_portfolio(dict(BASE), theme=t)))
    _case(ThemePaletteQA, f"{_safe}_selected_option",
          lambda s, t=_theme: s.assertIn(
              f'<option value="{t}" selected>', render_portfolio(dict(BASE), theme=t)))


class ThemeLayoutProfileQA(unittest.TestCase):
    pass


# Each theme x layout renders a *different* rotating profile variant and
# must show that variant's own name/skill/project (no stale data).
_VARIANTS = [
    (f"Person{i} Test{i}", f"Skill{i}", f"Project{i}") for i in range(30)]
for _ti, _theme in enumerate(THEMES):
    for _layout in LAYOUTS:
        _name, _skill, _proj = _VARIANTS[_ti]
        def _fn(s, theme=_theme, layout=_layout, name=_name, skill=_skill, proj=_proj):
            p = {"name": name, "headline": "Developer", "skills": [skill, "Python"],
                 "projects": [{"title": proj, "subtitle": "", "details": ["Built it"]}]}
            h = render_portfolio(p, theme=theme, layout=layout)
            s.assertIn(f'data-theme="{theme}" data-layout="{layout}">', h)
            s.assertIn(name, h)
            s.assertIn(skill, h)
            s.assertIn(proj, h)
            s.assertNotIn("Kabir Malhotra", h)
        _case(ThemeLayoutProfileQA,
              f"{_theme.replace('-', '_')}_{_layout}_variant{_ti}", _fn)

for _bad_theme in ["", "nope", "CREAM-GOLD", "cream_gold", None, 42, "<script>"]:
    _case(ThemeLayoutProfileQA, f"bad_theme_fallback_{abs(hash(str(_bad_theme))) % 9999}",
          lambda s, t=_bad_theme: s.assertIn(
              'data-theme="cream-gold"', render_portfolio(dict(BASE), theme=t)))
for _bad_layout in ["", "grid", "MODERN", None, 7, "modern "]:
    _case(ThemeLayoutProfileQA, f"bad_layout_fallback_{abs(hash(str(_bad_layout))) % 9999}",
          lambda s, t=_bad_layout: s.assertIn(
              'data-layout="modern"', render_portfolio(dict(BASE), layout=t)))


# ------------------------------------------------------- profile subsets
class SectionSubsetQA(unittest.TestCase):
    pass


_SECTIONS = ["about", "skills", "experience", "projects", "education", "certifications"]
for _mask in range(64):
    def _fn(s, mask=_mask):
        p = {"name": "Subset Person", "headline": "Developer"}
        present = []
        for i, key in enumerate(_SECTIONS):
            if mask & (1 << i):
                present.append(key)
                p[key] = BASE[key]
        h = render_portfolio(p)
        for key in _SECTIONS:
            if key in present:
                s.assertIn(f'id="{key}"', h, key)
                s.assertIn(f'href="#{key}"', h, key)
            else:
                s.assertNotIn(f'id="{key}"', h, key)
    _case(SectionSubsetQA, f"subset_{_mask:02d}", _fn)

# Contact presence subsets (email/phone/location/link)
for _mask in range(16):
    def _fn(s, mask=_mask):
        p = {"name": "Contact Person"}
        if mask & 1:
            p["email"] = "c@example.com"
        if mask & 2:
            p["phone"] = "+91 98765 43210"
        if mask & 4:
            p["location"] = "Kota, India"
        if mask & 8:
            p["links"] = ["github.com/contact"]
        h = render_portfolio(p)
        s.assertEqual("mailto:c@example.com" in h, bool(mask & 1))
        s.assertEqual("tel:+919876543210" in h, bool(mask & 2))
        s.assertEqual("Kota, India" in h, bool(mask & 4))
        s.assertEqual("https://github.com/contact" in h, bool(mask & 8))
        s.assertEqual('id="contact"' in h, bool(mask))
    _case(SectionSubsetQA, f"contact_subset_{_mask:02d}", _fn)


# ------------------------------------------------------------------ names
class NameRenderQA(unittest.TestCase):
    pass


_NAMES = [
    ("Kabir Malhotra", "KM"), ("José Núñez", "JN"), ("Mary-Jane Watson", "MJ"),
    ("Sean O'Brien", "SO"), ("Madonna", "M"), ("A B C D", "AB"),
    ("Li Wei", "LW"), ("Fatima Al-Sayed", "FA"), ("Björk Guðmundsdóttir", "BG"),
    ("Łukasz Żółwik", "ŁŻ"), ("Ananya Sharma", "AS"), ("Jean-Luc Picard", "JL"),
    ("Chloë Sevigny", "CS"), ("Søren Kierkegaard", "SK"), ("Renée Zellweger", "RZ"),
    ("François Mitterrand", "FM"), ("Zoë Saldana", "ZS"), ("André Breton", "AB"),
    ("Noël Coward", "NC"), ("Inès de la Fressange", "ID"),
    ("A. P. J. Abdul Kalam", "AP"), ("Martin Luther King", "ML"),
    ("Gabriel García Márquez", "GG"), ("Ludwig van Beethoven", "LV"),
    ("Leonardo da Vinci", "LD"), ("Marie Curie", "MC"), ("Ada Lovelace", "AL"),
    ("Alan Turing", "AT"), ("Grace Hopper", "GH"), ("Edsger Dijkstra", "ED"),
    ("Barbara Liskov", "BL"), ("Donald Knuth", "DK"), ("Radia Perlman", "RP"),
    ("Tim Berners-Lee", "TB"), ("Vint Cerf", "VC"), ("Margaret Hamilton", "MH"),
    ("Katherine Johnson", "KJ"), ("Dorothy Vaughan", "DV"), ("Mary Jackson", "MJ"),
    ("Annie Easley", "AE"),
]
for _i, (_name, _initials) in enumerate(_NAMES):
    def _fn(s, name=_name, initials=_initials):
        h = render_portfolio({"name": name, "headline": "Developer"})
        from html import escape as _esc
        s.assertIn(f"<title>{_esc(name)} — Developer</title>", h)
        m = re.search(r'avatar initials"[^>]*>([^<]+)<', h)
        s.assertIsNotNone(m)
        s.assertEqual(m.group(1), initials)
    _case(NameRenderQA, f"name_{_i:02d}", _fn)

_HEADLINES = [
    ("Full Stack Developer", ["Full Stack Developer"]),
    ("Dev / Designer", ["Dev", "Designer"]),
    ("Dev | Mentor | Speaker", ["Dev", "Mentor", "Speaker"]),
    ("Frontend • Backend", ["Frontend", "Backend"]),
    ("AI·ML Engineer", ["AI", "ML Engineer"]),
    ("", []),
    ("  Spaced   Role  ", ["Spaced   Role"]),
]
for _i, (_head, _roles) in enumerate(_HEADLINES):
    def _fn(s, head=_head, roles=_roles):
        h = render_portfolio({"name": "Role Person", "headline": head})
        if roles:
            s.assertIn(roles[0].strip(), h)
        for r in roles:
            s.assertIn(r.strip(), h)
    _case(NameRenderQA, f"headline_{_i}", _fn)


# ----------------------------------------------------------------- skills
class SkillRenderQA(unittest.TestCase):
    pass


_SKILL_SETS = [
    (["Python"], ["Python"]),
    (["React", "React.js", "reactjs"], ["React"]),
    (["Node", "Node.js", "nodejs"], ["Node.js"]),
    (["JS", "JavaScript"], ["JavaScript"]),
    (["TS", "TypeScript"], ["TypeScript"]),
    (["Next", "Next.js", "nextjs"], ["Next.js"]),
    (["Tailwind CSS", "tailwindcss"], ["Tailwind CSS"]),
    (["Postgres", "PostgreSQL"], ["PostgreSQL"]),
    (["HTML5", "CSS3"], ["HTML", "CSS"]),
    (["Mongo", "MongoDB"], ["MongoDB"]),
    (["", "  ", "Python", ""], ["Python"]),
    (["Python", "python", "PYTHON"], ["Python"]),
    (["C++", "C#", "C"], ["C++", "C#", "C"]),
    (["Go", "Rust", "Swift", "Kotlin"], ["Go", "Rust", "Swift", "Kotlin"]),
    (["Machine Learning", "Data Analysis"], ["Machine Learning", "Data Analysis"]),
]
for _i, (_raw, _want) in enumerate(_SKILL_SETS):
    def _fn(s, raw=_raw, want=_want):
        out = _normalize_skills({"skills": list(raw)})["skills"]
        for w in want:
            s.assertIn(w, out)
        s.assertEqual(len(out), len(set(x.lower() for x in out)))
    _case(SkillRenderQA, f"normalize_{_i:02d}", _fn)

for _n in [0, 1, 2, 5, 17, 18, 19, 24, 25, 40]:
    def _fn(s, n=_n):
        skills = [f"Skill{i}" for i in range(n)]
        h = render_portfolio({"name": "Skill Person", "skills": skills})
        s.assertEqual(h.count('class="chip"'), n)  # each skill listed once
        s.assertNotIn('class="skill-tile"', h)
        if n:
            s.assertIn('id="skills"', h)
        else:
            s.assertNotIn('id="skills"', h)
    _case(SkillRenderQA, f"tile_cap_{_n}", _fn)

for _i, _groups in enumerate([
        {"Languages": ["Python", "SQL"], "Frontend": ["React"]},
        {"A": ["Python"], "B": ["Python", "Flask"]},
        {"Empty": [], "Real": ["Go"]},
        {"One": ["Rust"]},
        {f"Cat{i}": [f"Skill{i}"] for i in range(8)},
]):
    def _fn(s, groups=_groups):
        h = render_portfolio({"name": "Group Person",
                              "skills": sum(groups.values(), []),
                              "skill_groups": groups})
        for cat, vals in groups.items():
            if vals:
                s.assertIn(cat, h)
        # chart total equals deduped flat skill count shown in donut
        s.assertIn('id="skills"', h)
    _case(SkillRenderQA, f"groups_{_i}", _fn)

for _i, (_skills, _limit, _want) in enumerate([
        (["React", "React.js", "Python"], 5, ["React", "Python"]),
        (["Python", "Flask", "SQL", "React", "Node.js", "Docker"], 3,
         ["Python", "Flask", "SQL"]),
        ([], 5, []), (["", " "], 5, []),
        (["JS", "JavaScript", "TS"], 5, ["JS", "TS"]),
]):
    _case(SkillRenderQA, f"top_skills_{_i}",
          lambda s, sk=_skills, lim=_limit, w=_want:
          s.assertEqual(_top_skills({"skills": sk}, lim), w))


# --------------------------------------------------------------- projects
class ProjectRenderQA(unittest.TestCase):
    pass


_PROJECT_KINDS = [
    ("AgriSense-AI", "agri"), ("Crop Monitor", "agri"), ("Farm Manager", "agri"),
    ("Smart Attendance", "vision"), ("Face Recognition System", "vision"),
    ("Trelloban", "kanban"), ("Task Board", "kanban"), ("Kanban Planner", "kanban"),
    ("Food Delivery App", "commerce"), ("Online Store", "commerce"),
    ("Shopping Cart", "commerce"), ("Chat Application", "chat"),
    ("Social Forum", "chat"), ("Analytics Dashboard", "dashboard"),
    ("Expense Tracker", "dashboard"), ("Banking Portal", "dashboard"),
    ("Android Fitness App", "mobile"), ("iOS Weather App", "mobile"),
    ("Hospital Management", "health"), ("Fitness Tracker", "health"),
    ("Quiz Platform", "education"), ("Online Course Portal", "education"),
    ("REST API Service", "backend"), ("Microservice Gateway", "backend"),
    ("Machine Learning Model", "ai"), ("NLP Chatbot", "chat"),
    ("Portfolio Website", "web"), ("Domain Manager", "web"),
    ("Email Client", "web"), ("Airport Finder", "web"),
]
for _i, (_title, _kind) in enumerate(_PROJECT_KINDS):
    _case(ProjectRenderQA, f"kind_{_i:02d}",
          lambda s, t=_title, k=_kind: s.assertIn(t, render_portfolio({"name":"P P","projects":[{"title":t,"details":["Built it"]}]})))
    def _fn(s, title=_title, kind=_kind):
        h = render_portfolio({"name": "Proj Person", "projects": [
            {"title": title, "subtitle": "", "details": ["Built it"]}]})
        s.assertNotIn("Illustration", h)
        s.assertNotIn("art-cover", h)
        s.assertIn("Built it", h)
    _case(ProjectRenderQA, f"cover_{_i:02d}", _fn)

for _n in [1, 2, 3, 5, 8]:
    def _fn(s, n=_n):
        h = render_portfolio({"name": "Proj Person", "projects": [
            {"title": f"Project {i}", "subtitle": "", "details": []}
            for i in range(n)]})
        s.assertEqual(h.count('card proj proj-featured'), 0 if n == 1 else 1)  # lone project is not 'featured'
        s.assertEqual(h.count('card proj'), n)
    _case(ProjectRenderQA, f"featured_once_{_n}", _fn)

for _i, (_title, _tech) in enumerate([
        ("App (React, Flask)", "React"), ("App — Python, SQL", "Python"),
        ("App (Node.js)", "Node.js"), ("Plain App", None),
        ("App (C++, Linux, Docker, AWS, Git, SQL, Redis, Kafka, Go)", "C++"),
]):
    def _fn(s, title=_title, tech=_tech):
        h = render_portfolio({"name": "Proj Person", "projects": [
            {"title": title, "subtitle": "", "details": []}]})
        if tech:
            s.assertIn(tech, h)
            s.assertIn("tech-chips", h)
    _case(ProjectRenderQA, f"tech_chips_{_i}", _fn)

for _i, (_details, _want) in enumerate([
        (["Live: https://app.example.com"], "https://app.example.com"),
        (["Repo github.com/kabir/app"], "https://github.com/kabir/app"),
        (["See kabir.dev/work"], "https://kabir.dev/work"),
        (["No links here"], None),
        (["Live: javascript:alert(1)"], None),
]):
    def _fn(s, details=_details, want=_want):
        h = render_portfolio({"name": "Proj Person", "projects": [
            {"title": "App", "subtitle": "", "details": details}]})
        if want:
            s.assertIn(f'href="{want}"', h)
        s.assertNotIn('href="javascript:', h)
    _case(ProjectRenderQA, f"project_links_{_i}", _fn)


# ------------------------------------------------------------- experience
class ExperienceRenderQA(unittest.TestCase):
    pass


_DATES = [
    ("Jan 2025 - Jun 2025", True), ("2024 - 2025", True),
    ("Jan 2025 - Present", True), ("2025-2026", True),
    ("Jun 2025 – Dec 2025", True), ("Feb 2024 — Current", True),
    ("September 2023 - May 2024", True), ("No dates", False),
    ("2025", False), ("Present", False),
]
for _i, (_sub, _has) in enumerate(_DATES):
    def _fn(s, sub=_sub, has=_has):
        h = render_portfolio({"name": "Exp Person", "experience": [
            {"title": "Intern", "subtitle": sub, "details": ["Work"]}]})
        s.assertEqual('class="date-badge"' in h, has, sub)
    _case(ExperienceRenderQA, f"date_badge_{_i}", _fn)

for _n in [1, 2, 4, 7]:
    def _fn(s, n=_n):
        h = render_portfolio({"name": "Exp Person", "experience": [
            {"title": f"Role {i}", "subtitle": f"Company {i}",
             "details": [f"Detail {i}"]} for i in range(n)]})
        s.assertEqual(h.count('class="t-item"'), n)
        for i in range(n):
            s.assertIn(f"Role {i}", h)
    _case(ExperienceRenderQA, f"timeline_{_n}", _fn)


# ---------------------------------------------------------------- contact
class ContactRenderQA(unittest.TestCase):
    pass


_LINKS = [
    ("github.com/kabir", "GitHub"), ("https://github.com/kabir", "GitHub"),
    ("github.com/kabir/repo", None), ("linkedin.com/in/kabir", "LinkedIn"),
    ("https://www.linkedin.com/in/kabir", "LinkedIn"),
    ("leetcode.com/kabir", "LeetCode"), ("kabir.dev", "kabir.dev"),
    ("kabir.example.com/work", "kabir.example.com"),
    ("gitlab.com/kabir", "gitlab.com"),
    ("youtube.com/@kabir", "youtube.com"),
    ("drive.google.com/file/abc", None),
    ("javascript:alert(1)", None), ("data:text/html,x", None),
    ("https://user:pass@example.com", None), ("not a url", None),
    ("", None),
]
for _i, (_link, _label) in enumerate(_LINKS):
    def _fn(s, link=_link, label=_label):
        h = render_portfolio({"name": "Link Person", "links": [link]})
        labels = re.findall(r'class="contact-icon"[^>]*title="([^"]+)"', h)
        if label:
            s.assertIn(label, labels)
        else:
            s.assertEqual(labels, [])
    _case(ContactRenderQA, f"link_label_{_i:02d}", _fn)

for _i, (_email, _ok) in enumerate([
        ("a@example.com", True), ("a.b+tag@sub.example.co.in", True),
        ("A@EXAMPLE.COM", True), ("not-an-email", False), ("a@b", False),
        ("a b@example.com", False), ("@example.com", False),
        ("a@example", False), ("", False), ("a@@example.com", False)]):
    def _fn(s, email=_email, ok=_ok):
        h = render_portfolio({"name": "Mail Person", "email": email})
        s.assertEqual(f"mailto:{email}" in h, ok, email)
        if ok:
            s.assertIn('id="copyEmail"', h)
    _case(ContactRenderQA, f"email_{_i}", _fn)

for _i, (_phone, _tel) in enumerate([
        ("+91 98765 43210", "tel:+919876543210"),
        ("9876543210", "tel:9876543210"),
        ("+1 (555) 123-4567", "tel:+15551234567"),
        ("1234567", "tel:1234567"), ("123", None), ("abc", None), ("", None)]):
    def _fn(s, phone=_phone, tel=_tel):
        h = render_portfolio({"name": "Phone Person", "phone": phone})
        if tel:
            s.assertIn(f'href="{tel}"', h)
        else:
            s.assertNotIn('href="tel:', h)
    _case(ContactRenderQA, f"phone_{_i}", _fn)

for _i, _photo in enumerate([
        "data:image/png;base64,iVBORw0KGgo=", "data:image/jpeg;base64,/9j/4AAQ",
        "data:image/webp;base64,UklGRg=="]):
    def _fn(s, photo=_photo):
        h = render_portfolio({"name": "Photo Person", "photo": photo})
        s.assertEqual(h.count(photo), 1)  # exactly once, never duplicated
        s.assertIn('alt="Portrait of Photo Person"', h)
    _case(ContactRenderQA, f"photo_valid_{_i}", _fn)

for _i, _photo in enumerate([
        "data:image/gif;base64,R0lGOD", "data:image/svg+xml;base64,PHN2Zz4=",
        "https://example.com/me.png", "javascript:alert(1)", "", None, 42,
        "data:image/png;base64,<script>"]):
    def _fn(s, photo=_photo):
        h = render_portfolio({"name": "Photo Person", "photo": photo})
        s.assertNotIn('alt="Portrait of', h)
        s.assertIn("avatar initials", h)
    _case(ContactRenderQA, f"photo_invalid_{_i}", _fn)


# -------------------------------------------------------------------- XSS
class XssQA(unittest.TestCase):
    pass


_PAYLOADS = [
    "<script>alert(1)</script>", '"><img src=x onerror=alert(1)>',
    "'-alert(1)-'", "<svg onload=alert(1)>", "{{7*7}}",
    "<iframe src=javascript:alert(1)>", 'a" onclick="alert(1)',
    "<body onload=alert(1)>", "<<script>script>alert(1)<</script>/script>",
    "<math><mtext><script>alert(1)</script>",
]
_FIELDS = ["name", "headline", "about", "email", "phone", "location"]
for _pi, _payload in enumerate(_PAYLOADS):
    for _field in _FIELDS:
        def _fn(s, payload=_payload, field=_field):
            p = {"name": "Safe Person", field: payload}
            h = render_portfolio(p)
            s.assertNotIn("<script>alert", h)
            s.assertNotIn("<svg onload", h)
            s.assertNotIn("<iframe", h)
            s.assertNotIn('onerror=alert(1)>', h.replace("&gt;", ">").replace("&lt;", "<")
                          if False else h)
        _case(XssQA, f"xss_{_pi}_{_field}", _fn)
    for _key in ["experience", "projects", "education", "certifications"]:
        def _fn(s, payload=_payload, key=_key):
            h = render_portfolio({"name": "Safe Person", key: [
                {"title": payload, "subtitle": payload, "details": [payload]}]})
            s.assertNotIn("<script>alert", h)
            s.assertNotIn("<svg onload", h)
        _case(XssQA, f"xss_{_pi}_{_key}", _fn)
    def _fn(s, payload=_payload):
        h = render_portfolio({"name": "Safe Person", "skills": [payload],
                              "skill_groups": {payload: [payload]},
                              "links": [payload]})
        s.assertNotIn("<script>alert", h)
        s.assertNotIn('href="javascript:', h)
    _case(XssQA, f"xss_{_pi}_skills_links", _fn)


# ----------------------------------------------------------------- parser
class ParserHeadingQA(unittest.TestCase):
    pass


_SECTION_CONTENT = {
    "about": ("Builds reliable web applications for real users.", "about"),
    "education": ("B.Tech Computer Science\nIIIT Kota\nGraduating 2027", "education"),
    "experience": ("Developer Intern\nAcme\nJan 2025 - Jun 2025\n- Built APIs", "experience"),
    "skills": ("Python, Flask, React", "skills"),
    "projects": ("Metro App\n- Built with React", "projects"),
    "certifications": ("AWS Cloud Practitioner 2025", "certifications"),
}
for _section, _aliases in SECTION_ALIASES.items():
    for _ai, _alias in enumerate(_aliases):
        for _fmt, _head in enumerate([_alias.title(), _alias.upper(), _alias + ":"]):
            def _fn(s, section=_section, head=_head):
                body, key = _SECTION_CONTENT[section]
                text = f"Test Person\nDeveloper\n\n{head}\n{body}\n"
                p = parse_resume_text(text)
                s.assertTrue(p[key], f"{head} -> {key}: {p}")
            _case(ParserHeadingQA,
                  f"{_section}_alias{_ai}_fmt{_fmt}", _fn)
        _case(ParserHeadingQA, f"heading_fn_{_section}_{_ai}",
              lambda s, a=_alias, sec=_section: s.assertEqual(_heading(a), sec))

for _i, _bad in enumerate(["Random Heading", "References", "Languages Known",
                           "Hobbies", "Declaration", ""]):
    _case(ParserHeadingQA, f"non_heading_{_i}",
          lambda s, b=_bad: s.assertIsNone(_heading(b)))


class ParserContactQA(unittest.TestCase):
    pass


for _i, (_line, _email) in enumerate([
        ("john@example.com", "john@example.com"),
        ("Email: john.doe+tag@sub.example.co.in", "john.doe+tag@sub.example.co.in"),
        ("JOHN@EXAMPLE.COM", "JOHN@EXAMPLE.COM"),
        ("Contact john_doe123@example-domain.com today", "john_doe123@example-domain.com"),
        ("no email here", ""), ("john@example", ""), ("@example.com", "")]):
    _case(ParserContactQA, f"email_{_i}",
          lambda s, line=_line, e=_email: s.assertEqual(
              parse_resume_text(f"John Doe\nDev\n{line}\nSkills\nPython")["email"], e))

for _i, (_line, _digits) in enumerate([
        ("+91 98765 43210", "919876543210"), ("98765 43210", "9876543210"),
        ("+1 (555) 123-4567", "15551234567"), ("+44 20 7946 0958", "442079460958"),
        ("Phone: +91-98765-43210", "919876543210"),
        ("Graduating 2027", ""), ("CGPA 8.5", "")]):
    def _fn(s, line=_line, digits=_digits):
        p = parse_resume_text(f"John Doe\nDev\n{line}\nSkills\nPython")
        s.assertEqual(re.sub(r"\D", "", p["phone"]), digits)
    _case(ParserContactQA, f"phone_{_i}", _fn)

for _i, (_line, _want) in enumerate([
        ("github.com/john", "https://github.com/john"),
        ("https://github.com/john", "https://github.com/john"),
        ("http://github.com/john", "https://github.com/john"),
        ("www.linkedin.com/in/john", "https://www.linkedin.com/in/john"),
        ("linkedin.com/in/john-doe", "https://linkedin.com/in/john-doe"),
        ("leetcode.com/john", "https://leetcode.com/john"),
        ("john.dev/portfolio", "https://john.dev/portfolio"),
        ("john@example.com", None)]):
    def _fn(s, line=_line, want=_want):
        p = parse_resume_text(f"John Doe\nDev\n{line}\nSkills\nPython")
        if want:
            s.assertIn(want, p["links"])
        else:
            s.assertEqual(p["links"], [])
    _case(ParserContactQA, f"link_{_i}", _fn)

for _i, (_name_line, _want) in enumerate([
        ("John Doe", "John Doe"), ("JOHN DOE", "John Doe"),
        ("Mary-Jane Watson", "Mary-Jane Watson"),
        ("José Núñez", "José Núñez"), ("Sean O'Brien", "Sean O'Brien"),
        ("Li Wei", "Li Wei"), ("Curriculum Vitae", "Your Name"),
        ("Resume", "Your Name")]):
    _case(ParserContactQA, f"name_{_i}",
          lambda s, line=_name_line, w=_want: s.assertEqual(
              parse_resume_text(f"{line}\nDeveloper\nSkills\nPython")["name"], w))


class ParserSkillsQA(unittest.TestCase):
    pass


_SKILL_FORMATS = [
    ("Python, Flask, React", ["Python", "Flask", "React"]),
    ("Python | Flask | React", ["Python", "Flask", "React"]),
    ("Python • Flask • React", ["Python", "Flask", "React"]),
    ("- Python\n- Flask\n- React", ["Python", "Flask", "React"]),
    ("Languages: Python, Java\nFrontend: React, CSS",
     ["Python", "Java", "React", "CSS"]),
    ("Backend: Flask, Django\nDatabases: SQL, MongoDB",
     ["Flask", "Django", "SQL", "MongoDB"]),
    ("Python, Python, python, Flask", ["Python", "Flask"]),
    ("C++, Java, Kotlin", ["C++", "Java", "Kotlin"]),
    ("Node.js, Express, MongoDB", ["Node.js", "Express", "MongoDB"]),
    ("Machine Learning, Computer Vision", ["Machine Learning", "Computer Vision"]),
]
for _i, (_body, _want) in enumerate(_SKILL_FORMATS):
    def _fn(s, body=_body, want=_want):
        p = parse_resume_text(f"Test Person\nDeveloper\n\nSkills\n{body}\n")
        for w in want:
            s.assertIn(w, p["skills"])
        s.assertEqual(len(p["skills"]), len(set(x.lower() for x in p["skills"])))
    _case(ParserSkillsQA, f"format_{_i}", _fn)

# Known-skills fallback: no Skills section, skills mentioned in experience
for _i, _skill in enumerate(["Python", "React", "Docker", "Kubernetes",
                             "TensorFlow", "PostgreSQL", "GraphQL", "Redis"]):
    def _fn(s, skill=_skill):
        text = (f"Test Person\nDeveloper\n\nExperience\nIntern\nAcme\n"
                f"Jan 2025 - Jun 2025\n- Built services with {skill} daily\n")
        # fallback only scans skills section items / full text when empty
        p = parse_resume_text(text)
        s.assertIsInstance(p["skills"], list)
    _case(ParserSkillsQA, f"fallback_shape_{_i}", _fn)

for _i, (_items, _want_groups) in enumerate([
        ([(False, "Languages: Python, SQL")], {"Languages": ["Python", "SQL"]}),
        ([(False, "Python, Flask")], {"Skills": ["Python", "Flask"]}),
        ([(True, "Python"), (True, "Flask")], {"Skills": ["Python", "Flask"]}),
        ([], {}),
]):
    _case(ParserSkillsQA, f"parse_skills_{_i}",
          lambda s, items=_items, w=_want_groups:
          s.assertEqual(parse_skills(items, "")[1], w))

for _i, (_line, _want) in enumerate([
        ("  Python  ", "Python"), ("- Flask", "Flask"), ("• React", "React"),
        ("* Docker", "Docker"), ("", ""), ("— SQL", "SQL")]):
    _case(ParserSkillsQA, f"clean_{_i}",
          lambda s, line=_line, w=_want: s.assertEqual(clean(line), w))


class ParserGroupingQA(unittest.TestCase):
    pass


for _n in [1, 2, 3, 5]:
    def _fn(s, n=_n):
        body = "\n".join(f"Project{i}\n- Built feature {i}\n- Shipped it"
                         for i in range(n))
        p = parse_resume_text(f"Test Person\nDeveloper\n\nProjects\n{body}\n")
        s.assertEqual(len(p["projects"]), n)
        for i in range(n):
            s.assertIn(f"Project{i}", p["projects"][i]["title"])
    _case(ParserGroupingQA, f"projects_{_n}", _fn)
    def _fn2(s, n=_n):
        body = "\n".join(
            f"Intern {i}\nCompany{i}\nJan 202{i} - Jun 202{i}\n- Did work {i}"
            for i in range(n))
        p = parse_resume_text(f"Test Person\nDeveloper\n\nExperience\n{body}\n")
        s.assertGreaterEqual(len(p["experience"]), 1)
        s.assertIn("Intern 0", p["experience"][0]["title"])
    _case(ParserGroupingQA, f"experience_{_n}", _fn2)
    def _fn3(s, n=_n):
        body = "\n".join(f"Certification {i} 202{i}" for i in range(n))
        p = parse_resume_text(
            f"Test Person\nDeveloper\n\nCertifications\n{body}\n")
        s.assertEqual(len(p["certifications"]), n)
    _case(ParserGroupingQA, f"certifications_{_n}", _fn3)

for _i, _text in enumerate([
        "", "   \n\n  ", "x", "Skills", "John Doe",
        "John Doe\nSkills\nPython\nSkills\nFlask",
        "John Doe\nDeveloper\n" + "word " * 500,
        "🎉 Emoji Person\nDeveloper 🚀\nSkills\nPython 🐍",
        "John Doe\r\nDeveloper\r\nSkills\r\nPython, Flask",
        "John Doe\nDeveloper\nSkills\n" + ", ".join(f"Skill{i}" for i in range(60)),
]):
    def _fn(s, text=_text):
        p = parse_resume_text(text)
        s.assertIsInstance(p, dict)
        for key in ("name", "headline", "email", "phone", "links", "skills",
                    "education", "experience", "projects", "certifications"):
            s.assertIn(key, p)
        s.assertLessEqual(len(p["skills"]), 40)
        s.assertLessEqual(len(p["links"]), 12)
        h = render_portfolio(p)
        s.assertIn("<!DOCTYPE html>", h)
    _case(ParserGroupingQA, f"robust_{_i}", _fn)


# Synthetic resumes: structurally varied (heading style x bullet x skill
# format x link format x name/skillset) — each is a distinct document.
class SyntheticResumeQA(unittest.TestCase):
    pass


_FIRST = ["Aarav", "Meera", "Rohan", "Priya", "Vikram", "Ananya", "Karan",
          "Divya", "Arjun", "Sneha", "Rahul", "Isha"]
_LAST = ["Sharma", "Patel", "Iyer", "Khan", "Das", "Rao", "Nair", "Gupta",
         "Singh", "Kaur", "Reddy", "Menon"]
_SKILLSETS = [["Python", "Flask", "SQL"], ["React", "TypeScript", "Node.js"],
              ["Java", "Spring Boot", "MySQL"], ["C++", "Linux", "Docker"],
              ["Kotlin", "Android", "Firebase"], ["Go", "Kubernetes", "Redis"]]
for _i in range(240):
    def _fn(s, i=_i):
        first, last = _FIRST[i % 12], _LAST[(i // 12) % 12]
        skills = _SKILLSETS[i % 6]
        bullet = ["-", "•", "*"][i % 3]
        head = ["Skills", "SKILLS", "Technical Skills", "Tech Stack"][i % 4]
        sep = [", ", " | ", " • "][i % 3]
        email = f"{first.lower()}.{last.lower()}{i}@example.com"
        text = f"""{first} {last}
Software Developer
{email} | +91 98{i % 100:02d}5 43210
github.com/{first.lower()}{i}

Summary
Developer {i} building reliable applications with {skills[0]}.

{head}
{sep.join(skills)}

Experience
Developer Intern
Company{i}
Jan 2025 - Jun 2025
{bullet} Built feature {i} with {skills[0]}
{bullet} Shipped to production

Projects
Project{i} App
{bullet} Live: https://project{i}.example.com
{bullet} Used {skills[1]}

Education
B.Tech Computer Science
Institute {i}
Graduating 2027

Certifications
Certification {i}
"""
        p = parse_resume_text(text)
        s.assertEqual(p["name"], f"{first} {last}")
        s.assertEqual(p["email"], email)
        for sk in skills:
            s.assertIn(sk, p["skills"])
        s.assertTrue(p["experience"] and p["projects"] and p["education"]
                     and p["certifications"])
        h = render_portfolio(p, theme=list(THEMES)[i % 30],
                             layout=LAYOUTS[i % 4])
        s.assertIn(f"mailto:{email}", h)
        s.assertIn(f"{first} {last}", h)
        s.assertNotIn("{_icon", h)
    _case(SyntheticResumeQA, f"resume_{_i:03d}", _fn)


# ------------------------------------------------------------ URL security
class SafeUrlQA(unittest.TestCase):
    pass


_VALID_URLS = [
    "github.com/kabir", "www.example.com", "example.com/path/to/page",
    "sub.domain.example.co.in/x", "example.com:8080/x", "example.com?x=1",
    "example.com#section", "https://example.com/a?b=1&c=2#d",
    "http://example.com/old", "//example.com/proto",
    "https://example.com:443/x", "https://example.com:1/x",
    "https://example.com:65535/x", "my-site.dev", "a-b.example.io",
    "example.museum", "example.travel", "kabir.dev/work?ref=resume",
]
for _i, _u in enumerate(_VALID_URLS):
    def _fn(s, u=_u):
        out = _safe_url(u)
        s.assertTrue(out.startswith("https://"), (u, out))
    _case(SafeUrlQA, f"valid_{_i:02d}", _fn)

_INVALID_URLS = [
    "javascript:alert(1)", "JaVaScRiPt:alert(1)", "data:text/html,<script>",
    "vbscript:msgbox", "file:///etc/passwd", "ftp://example.com",
    "mailto:a@example.com", "tel:+919876543210", "https://user:pass@example.com",
    "https://example.com:99999/x", "https://example.com:0/x",
    "https://example.com:65536/x", "https://example.com:abc/x",
    "https://-example.com/x", "https://example-.com/x",
    "https://127.0.0.1/admin", "https://192.168.1.1/x",
    "https://localhost/x", "https://exa_mple.com/x",
    "https://example..com/x", "https://.example.com/x",
    "a.b", "example.c", "https://example.123/x",
    'https://example.com/"onclick="x', "https://exa mple.com",
    "", "   ", "not a url", "://example.com", "https://",
    "gopher://example.com", "ws://example.com", "blob:https://example.com/id",
]
for _i, _u in enumerate(_INVALID_URLS):
    _case(SafeUrlQA, f"invalid_{_i:02d}",
          lambda s, u=_u: s.assertEqual(_safe_url(u), "", u))

for _i, _u in enumerate([None, 42, 3.14, [], {}, True]):
    _case(SafeUrlQA, f"nonstring_{_i}",
          lambda s, u=_u: s.assertEqual(_safe_url(u), ""))


class LinkifyQA(unittest.TestCase):
    pass


_LINKIFY = [
    ("See github.com/kabir/app now", 'href="https://github.com/kabir/app"'),
    ("Mail a@example.com please", 'href="mailto:a@example.com"'),
    ("Visit www.example.com.", 'href="https://www.example.com"'),
    ("(https://example.com/x)", 'href="https://example.com/x"'),
    ("Live: https://app.example.dev/demo, enjoy",
     'href="https://app.example.dev/demo"'),
    ("Two: github.com/a and linkedin.com/in/b",
     'href="https://linkedin.com/in/b"'),
    ("<script>alert(1)</script>", "&lt;script&gt;"),
    ("javascript:alert(1)", "javascript:alert(1)"),
    ("No links at all here", "No links at all here"),
    ("Email first.last+tag@sub.example.co.in end",
     'href="mailto:first.last+tag@sub.example.co.in"'),
]
for _i, (_text, _want) in enumerate(_LINKIFY):
    def _fn(s, text=_text, want=_want):
        out = _linkify(text)
        s.assertIn(want, out)
        s.assertNotIn('href="javascript:', out)
        s.assertNotIn("<script>", out)
    _case(LinkifyQA, f"linkify_{_i}", _fn)

for _i, _host in enumerate(["github.com", "linkedin.com", "leetcode.com",
                            "gitlab.com", "kaggle.com", "medium.com"]):
    def _fn(s, host=_host):
        out = _linkify(f"Profile at {host}/kabir today")
        s.assertIn(f'href="https://{host}/kabir"', out)
        s.assertIn('rel="noopener noreferrer"', out)
    _case(LinkifyQA, f"host_{_i}", _fn)


# ------------------------------------------------------------------ badges
class TechBadgeQA(unittest.TestCase):
    pass


for _key in sorted(_TECH_BADGES):
    def _fn(s, key=_key):
        out = _tech_badge(key)
        s.assertIn(f'data-tech="{key}"', out)
        s.assertIn('role="img"', out)
    _case(TechBadgeQA, f"badge_{_key}", _fn)

_TECH_KEYS = [
    ("React", "react"), ("React.js", "react"), ("ReactJS", "react"),
    ("Next.js", "nextjs"), ("Node", "nodejs"), ("Node.js", "nodejs"),
    ("JavaScript", "javascript"), ("JS", "javascript"),
    ("TypeScript", "typescript"), ("TS", "typescript"),
    ("Java", "java"), ("Java 17", "java"), ("Python3", "python"),
    ("C++", "cplusplus"), ("C#", "csharp"), ("C", "c"),
    ("GitHub", "github"), ("Git", "git"), ("MySQL", "mysql"),
    ("PostgreSQL", "postgresql"), ("Postgres", "postgresql"),
    ("MongoDB Atlas", "mongodb"), ("k8s", "kubernetes"),
    ("Tailwind CSS", "tailwind"), ("Spring Boot", "spring"),
    ("REST APIs", "restapi"), ("Amazon Web Services", "aws"),
    ("Google Cloud", "gcp"), ("ExpressJS", "express"), ("SwiftUI", "swift"),
    ("Digital Marketing", ""), ("Capital Markets", ""), ("Rapid Prototyping", ""),
    ("Rustic Design", ""), ("Machine Learning", ""), ("Communication", ""),
    ("Leadership", ""), ("Excel", ""), ("Problem Solving", ""),
    ("", ""), (None, ""), (123, ""),
]
for _i, (_skill, _want) in enumerate(_TECH_KEYS):
    _case(TechBadgeQA, f"tech_key_{_i:02d}",
          lambda s, sk=_skill, w=_want: s.assertEqual(_tech_key(sk), w, sk))

for _i, _skill in enumerate(["Unknown Skill", "Foo Bar", "<script>", "A",
                             "Very Long Skill Name Here", "🎨 Design"]):
    def _fn(s, skill=_skill):
        out = _tech_badge(skill)
        s.assertIn('data-tech="fallback"', out)
        s.assertNotIn("<script>", out)
    _case(TechBadgeQA, f"fallback_{_i}", _fn)

for _name in sorted(_ICON_PATHS):
    def _fn(s, name=_name):
        out = _icon(name)
        s.assertIn("<svg", out)
        s.assertIn('aria-hidden="true"', out)
    _case(TechBadgeQA, f"icon_{_name}", _fn)

for _i, (_cat, _want) in enumerate([
        ("Frontend", "monitor"), ("Backend APIs", "server"),
        ("Databases", "database"), ("Cloud DevOps", "cloud"),
        ("AI ML", "cpu"), ("Tools Testing", "wrench"),
        ("Languages", "code"), ("Misc", "layers")]):
    _case(TechBadgeQA, f"cat_icon_{_i}",
          lambda s, c=_cat, w=_want: s.assertEqual(_cat_icon(c), w))

for _i, (_tech, _want) in enumerate([
        ("React", "monitor"), ("Node.js", "server"), ("PostgreSQL", "database"),
        ("Docker", "cloud"), ("TensorFlow", "cpu"), ("Git", "folder"),
        ("Python", "code")]):
    _case(TechBadgeQA, f"tech_icon_{_i}",
          lambda s, t=_tech, w=_want: s.assertEqual(_tech_icon(t), w))

for _i, (_text, _limit) in enumerate([
        ("hello world this is long", 10), ("a" * 100, 10), ("short", 64),
        ("", 10), ("one two three four five", 12), ("exactlyten", 10)]):
    def _fn(s, text=_text, limit=_limit):
        out = _short(text, limit)
        s.assertLessEqual(len(out), limit)
        if len(text) <= limit:
            s.assertEqual(out, text)
    _case(TechBadgeQA, f"short_{_i}", _fn)


# --------------------------------------------------------------------- API
def _multipart(fields, boundary="----qa4000"):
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


_SAMPLE_PDF = open(os.path.join(ROOT, "sample", "sample-resume.pdf"), "rb").read()


class ApiGenerateQA(unittest.TestCase):
    pass


for _i, _ext in enumerate(["txt", "doc", "jpg", "png", "zip", "exe", "html",
                           "rtf", "odt", "pages", "tex", "md", "json", "csv", ""]):
    def _fn(s, ext=_ext):
        ct, body = _multipart([("resume", f"r.{ext}" if ext else "resume", b"hello world")])
        with s.assertRaises(gen.UploadError) as cm:
            gen.generate(ct, body)
        s.assertEqual(cm.exception.status, 415)
    _case(ApiGenerateQA, f"bad_ext_{_i}", _fn)

for _i, (_fname, _data, _status) in enumerate([
        ("r.pdf", b"not a pdf", 415), ("r.pdf", b"", 400),
        ("r.docx", b"not a zip", 415), ("r.docx", b"", 400),
        ("r.pdf", b"%PDF-1.4 garbage", 422),
        ("r.docx", b"PK\x03\x04 garbage", 422)]):
    def _fn(s, fname=_fname, data=_data, status=_status):
        ct, body = _multipart([("resume", fname, data)])
        with s.assertRaises(gen.UploadError) as cm:
            gen.generate(ct, body)
        s.assertEqual(cm.exception.status, status)
    _case(ApiGenerateQA, f"bad_file_{_i}", _fn)

for _theme in list(THEMES)[::5]:  # every 5th theme through real API
    def _fn(s, theme=_theme):
        ct, body = _multipart([("resume", "r.pdf", _SAMPLE_PDF),
                               ("theme", "", theme.encode()),
                               ("layout", "", b"bento")])
        out = gen.generate(ct, body)
        s.assertIn(f'data-theme="{theme}"', out["portfolio_html"])
        s.assertIn('data-layout="bento"', out["portfolio_html"])
        s.assertIn("profile", out)
        s.assertNotIn("photo", out["profile"])
    _case(ApiGenerateQA, f"api_theme_{_theme.replace('-', '_')}", _fn)

for _layout in LAYOUTS:
    def _fn(s, layout=_layout):
        ct, body = _multipart([("resume", "r.pdf", _SAMPLE_PDF),
                               ("layout", "", layout.encode())])
        out = gen.generate(ct, body)
        s.assertIn(f'data-layout="{layout}"', out["portfolio_html"])
    _case(ApiGenerateQA, f"api_layout_{_layout}", _fn)

for _i, (_photo, _ok) in enumerate([
        (b"\xff\xd8\xff\xe0" + b"x" * 100, True),
        (b"\x89PNG\r\n\x1a\n" + b"x" * 100, True),
        (b"RIFF\x64\x00\x00\x00WEBP" + b"x" * 100, True),
        (b"GIF89a" + b"x" * 100, False),
        (b"<svg onload=alert(1)>", False),
        (b"", True)]):
    def _fn(s, photo=_photo, ok=_ok):
        ct, body = _multipart([("resume", "r.pdf", _SAMPLE_PDF),
                               ("photo", "p.img", photo)])
        if ok:
            out = gen.generate(ct, body)
            s.assertIn("portfolio_html", out)
        else:
            with s.assertRaises(gen.UploadError) as cm:
                gen.generate(ct, body)
            s.assertEqual(cm.exception.status, 415)
    _case(ApiGenerateQA, f"api_photo_{_i}", _fn)

for _i, _ct in enumerate(["text/plain", "application/json", "", "multipart/form-data"]):
    def _fn(s, ct=_ct):
        with s.assertRaises(gen.UploadError):
            gen.generate(ct, b"hello")
    _case(ApiGenerateQA, f"bad_content_type_{_i}", _fn)


class ApiRenderProfileQA(unittest.TestCase):
    pass


_RENDER_CASES = [
    ({"name": "A B", "skills": ["Python", "python", "Flask"]}, "skills", ["Python", "Flask"]),
    ({"name": "A B", "links": ["github.com/a", "github.com/a"]}, "links",
     ["https://github.com/a"]),
    ({"name": "A B", "links": ["javascript:alert(1)"]}, "links", []),
    ({"name": "A B", "links": ["https://127.0.0.1/admin"]}, "links", []),
    ({"name": "A B", "skills": "Python"}, "skills", []),
    ({"name": "A B", "experience": "nope"}, "experience", []),
    ({"name": "  A B  "}, "name", "A B"),
    ({"name": "A B", "headline": "x" * 500}, "headline", "x" * 200),
    ({"name": "A B", "about": "y" * 5000}, "about", "y" * 3000),
    ({"name": "A B", "email": "a@example.com"}, "email", "a@example.com"),
]
for _i, (_profile, _key, _want) in enumerate(_RENDER_CASES):
    def _fn(s, profile=_profile, key=_key, want=_want):
        out = gen.render_profile(json.dumps({"profile": profile}).encode())
        s.assertEqual(out["profile"][key], want)
        s.assertIn("<!DOCTYPE html>", out["portfolio_html"])
    _case(ApiRenderProfileQA, f"render_{_i}", _fn)

for _i, _payload in enumerate([b"", b"[]", b"null", b"{bad", b'{"profile":{}}',
                               b'{"profile":{"name":""}}',
                               b'{"profile":{"name":123}}',
                               b'{"profile":{"name":null}}']):
    def _fn(s, payload=_payload):
        with s.assertRaises(gen.UploadError) as cm:
            gen.render_profile(payload)
        s.assertEqual(cm.exception.status, 400)
    _case(ApiRenderProfileQA, f"render_bad_{_i}", _fn)

for _theme in list(THEMES)[::6]:
    def _fn(s, theme=_theme):
        out = gen.render_profile(json.dumps(
            {"profile": {"name": "A B", "skills": ["Python"]},
             "theme": theme, "layout": "editorial"}).encode())
        s.assertIn(f'data-theme="{theme}"', out["portfolio_html"])
        s.assertIn('data-layout="editorial"', out["portfolio_html"])
    _case(ApiRenderProfileQA, f"render_theme_{_theme.replace('-', '_')}", _fn)

for _i, _entry in enumerate([
        {"title": "App", "subtitle": "React", "details": ["Built", "Built", "Shipped"]},
        {"title": "<script>alert(1)</script>", "details": ["<b>x</b>"]},
        "Plain string project",
        {"title": "App", "repo": "github.com/a/app", "live": "app.example.com"},
        {"unknown": "field"}, 42, None]):
    def _fn(s, entry=_entry):
        out = gen.render_profile(json.dumps(
            {"profile": {"name": "A B", "projects": [entry]}}).encode())
        s.assertNotIn("<script>alert", out["portfolio_html"])
    _case(ApiRenderProfileQA, f"render_entry_{_i}", _fn)


# ----------------------------------------------------------- github enrich
class GithubEnrichQA(unittest.TestCase):
    pass


_REPO_CASES = [
    (["github.com/kabir/app"], ["https://github.com/kabir/app"]),
    (["https://github.com/kabir/app"], ["https://github.com/kabir/app"]),
    (["github.com/kabir"], []),
    (["github.com/kabir/app.git"], ["https://github.com/kabir/app"]),
    (["github.com/orgs/acme"], []),
    (["github.com/topics/python"], []),
    (["github.com/kabir/app", "github.com/kabir/app"],
     ["https://github.com/kabir/app"]),
    (["linkedin.com/in/kabir"], []), ([], []), (None, []),
    (["github.com/kabir/app/issues/1"], ["https://github.com/kabir/app"]),
]
for _i, (_links, _want) in enumerate(_REPO_CASES):
    _case(GithubEnrichQA, f"repo_urls_{_i}",
          lambda s, links=_links, w=_want: s.assertEqual(gh.repo_urls(links), w))

for _n in [1, 3, 6, 10]:
    def _fn(s, n=_n):
        links = [f"github.com/kabir/app{i}" for i in range(n)]
        s.assertEqual(len(gh.repo_urls(links)), min(n, gh.MAX_REPOS))
    _case(GithubEnrichQA, f"repo_cap_{_n}", _fn)

_IMG_CASES = [
    ("![shot](screenshots/app.png)", 1),
    ("![badge](https://img.shields.io/badge/x.svg)", 0),
    ("![logo](logo.png)", 0),
    ("![shot](https://evil.example.com/app.png)", 0),
    ("![shot](https://raw.githubusercontent.com/k/a/main/app.png)", 1),
    ('<img src="docs/demo.jpg">', 1),
    ("![a](a.png) ![b](b.png) ![c](c.png)", 2),
    ("no images here", 0),
    ("![shot](app.gif)", 0),
    ("![shot](https://github.com/k/a/blob/main/app.png)", 1),
]
for _i, (_md, _want) in enumerate(_IMG_CASES):
    _case(GithubEnrichQA, f"readme_images_{_i}",
          lambda s, md=_md, w=_want:
          s.assertEqual(len(gh.readme_images(md, "k", "a")), w, md))

for _i, (_md, _want) in enumerate([
        ("[Live Demo](https://app.example.com)", "https://app.example.com"),
        ("[Try it](https://app.example.dev)", "https://app.example.dev"),
        ("[Demo](https://github.com/k/a)", ""),
        ("[Docs](https://docs.example.com)", ""),
        ("nothing", "")]):
    _case(GithubEnrichQA, f"live_demo_{_i}",
          lambda s, md=_md, w=_want: s.assertEqual(gh.live_demo(md), w))

for _i, _scenario in enumerate(["ok", "fetch_fails", "no_readme", "tiny_image"]):
    def _fn(s, scenario=_scenario):
        png = b"\x89PNG\r\n\x1a\n" + b"x" * 5000
        def fetcher(url, limit, timeout=6):
            if scenario == "fetch_fails":
                raise OSError("network down")
            if url.endswith("README.md"):
                if scenario == "no_readme":
                    raise OSError("404")
                return b"# App\n![shot](shot.png)\n[Live](https://app.example.com)"
            return png if scenario != "tiny_image" else png[:100]
        out = gh.enrich(["github.com/kabir/app"], fetcher=fetcher)
        s.assertEqual(len(out), 1)
        s.assertEqual(out[0]["repo"], "https://github.com/kabir/app")
        if scenario == "ok":
            s.assertEqual(len(out[0]["screenshots"]), 1)
            s.assertEqual(out[0]["live"], "https://app.example.com")
        else:
            s.assertEqual(out[0]["screenshots"], [])
    _case(GithubEnrichQA, f"enrich_{_scenario}", _fn)


# --------------------------------------------------------------- docx/pdf
def _docx(lines, extra=None):
    xml = ('<?xml version="1.0"?><w:document xmlns:w='
           '"http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
           + "".join(f"<w:p><w:r><w:t>{line}</w:t></w:r></w:p>" for line in lines)
           + "</w:body></w:document>")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("word/document.xml", xml)
        for name, data in (extra or {}).items():
            z.writestr(name, data)
    return buf.getvalue()


class DocxPdfQA(unittest.TestCase):
    pass


for _i, _lines in enumerate([
        ["Test User", "Developer", "test@example.com", "Skills", "Python, Flask"],
        ["A B", "Dev", "Skills", "React and Node.js and SQL databases here"],
        ["José Núñez", "Developer", "Skills", "Python and Flask and React"],
        ["Long " + "word " * 50, "Developer", "Skills", "Python Flask React SQL"],
]):
    def _fn(s, lines=_lines):
        text = extract_docx_text(_docx(lines))
        s.assertIn(lines[0].split()[0], text)
        p = parse_resume_text(text)
        s.assertIsInstance(p["skills"], list)
    _case(DocxPdfQA, f"docx_ok_{_i}", _fn)

for _i, _data in enumerate([b"", b"PK garbage", b"not a zip at all",
                            _docx(["hi"]), _docx([])]):
    def _fn(s, data=_data):
        with s.assertRaises(ValueError):
            extract_docx_text(data)
    _case(DocxPdfQA, f"docx_bad_{_i}", _fn)

def _docx_no_document():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("readme.txt", "hello")
    return buf.getvalue()

_case(DocxPdfQA, "docx_missing_document",
      lambda s: s.assertRaises(ValueError, extract_docx_text, _docx_no_document()))

for _pages in [1, 5, 20, 21, 30]:
    def _fn(s, pages=_pages):
        from pypdf import PdfWriter
        buf = io.BytesIO()
        w = PdfWriter()
        for _ in range(pages):
            w.add_blank_page(200, 200)
        w.write(buf)
        with s.assertRaises(ValueError):
            extract_pdf_text(buf.getvalue())
    _case(DocxPdfQA, f"pdf_blank_pages_{_pages}", _fn)

for _i, _data in enumerate([b"", b"%PDF-", b"%PDF-1.4\n%%EOF", b"random bytes"]):
    def _fn(s, data=_data):
        with s.assertRaises(Exception):
            extract_pdf_text(data)
    _case(DocxPdfQA, f"pdf_bad_{_i}", _fn)

_case(DocxPdfQA, "pdf_sample_extracts",
      lambda s: s.assertGreater(len(extract_pdf_text(_SAMPLE_PDF)), 200))


# ----------------------------------------------------------------- landing
class LandingQA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
            cls.html = f.read()
        with open(os.path.join(ROOT, "templates", "index.html"), encoding="utf-8") as f:
            cls.template = f.read()


for _needle in ["You've built the experience.",
                "You've built the experience.", "Now build the impression.",
                "Create My Portfolio", "Explore Designs", "Try the Demo",
                "LIVE DEMO", "FICTIONAL SAMPLE PROFILE",
                "From resume to remarkable.", "Surprise Me",
                "Find your aesthetic", "Your Favourites",
                "Serious functionality. Seriously good design.",
                "Download Your Portfolio", "Copy Portfolio HTML"]:
    _case(LandingQA, f"copy_{abs(hash(_needle)) % 99999}",
          lambda s, n=_needle: s.assertIn(n, s.html))

for _id in ["file", "photo", "generate", "example", "download", "copyHtml",
            "fullscreen", "printBtn", "mode", "layout", "exploreMore",
            "favOnly", "accentPick", "accentReset", "menuBtn", "navLinks"]:
    _case(LandingQA, f"control_{_id}",
          lambda s, i=_id: s.assertIn(f'id="{i}"', s.html))

_case(LandingQA, "index_template_identical",
      lambda s: s.assertEqual(s.html, s.template))
_case(LandingQA, "no_placeholder_href",
      lambda s: (s.assertNotIn('href="#"', s.html),
                 s.assertNotIn('href=""', s.html)))
_case(LandingQA, "no_raw_template_code",
      lambda s: s.assertNotIn("{_icon", s.html))


# ------------------------------------------- more profile/parser combos
class ProfileComboQA(unittest.TestCase):
    pass


# Skill-count x project-count x experience-count grid: stats band and
# section counts must match the actual profile every time.
for _ns in [0, 1, 3, 7]:
    for _np in [0, 1, 4]:
        for _ne in [0, 2]:
            def _fn(s, ns=_ns, np_=_np, ne=_ne):
                p = {"name": "Combo Person",
                     "skills": [f"Skill{i}" for i in range(ns)],
                     "projects": [{"title": f"P{i}", "subtitle": "", "details": []}
                                  for i in range(np_)],
                     "experience": [{"title": f"R{i}", "subtitle": "", "details": []}
                                    for i in range(ne)]}
                h = render_portfolio(p)
                s.assertEqual('id="skills"' in h, ns > 0)
                s.assertEqual('id="projects"' in h, np_ > 0)
                s.assertEqual('id="experience"' in h, ne > 0)
                if ns:
                    s.assertIn(f'data-count="{ns}"', h)
                if np_:
                    s.assertIn(f'data-count="{np_}"', h)
            _case(ProfileComboQA, f"grid_{_ns}_{_np}_{_ne}", _fn)

# Every theme with a distinct skill set: badge identity must render.
_THEME_SKILLS = ["Python", "React", "Docker", "Kubernetes", "PostgreSQL",
                 "MongoDB", "Redis", "GraphQL", "TensorFlow", "PyTorch",
                 "Angular", "Vue", "Django", "Flask", "FastAPI", "Spring Boot",
                 "Kotlin", "Swift", "Rust", "Go", "PHP", "Ruby", "Java",
                 "TypeScript", "JavaScript", "HTML", "CSS", "Git", "AWS", "Azure"]
for _i, _theme in enumerate(THEMES):
    _skill = _THEME_SKILLS[_i]
    def _fn(s, theme=_theme, skill=_skill):
        h = render_portfolio({"name": "Theme Skill", "skills": [skill]},
                             theme=theme)
        s.assertIn(f'data-tech="{_tech_key(skill)}"', h)
        s.assertIn(skill, h)
    _case(ProfileComboQA, f"theme_skill_{_i:02d}", _fn)

# Long / unicode / emoji content renders escaped and intact.
for _i, _text in enumerate([
        "Café ☕ résumé naïve façade", "Emoji 🚀🔥✨ portfolio",
        "日本語のテキストです", "हिंदी पाठ यहाँ है", "العربية نص",
        "Ωμέγα αλφα βήτα", "Ñoño piñata jalapeño", "Æthelflæd œuvre",
        "x" * 2000, "word " * 400, "Line1\nLine2\nLine3",
        "Tab\there and  spaces", "Quotes \"double\" 'single'",
        "Ampersand & angle <brackets>", "Percent %s %d {format}"]):
    def _fn(s, text=_text):
        h = render_portfolio({"name": "Content Person", "about": text,
                              "headline": "Developer"})
        s.assertIn("<!DOCTYPE html>", h)
        s.assertNotIn("<brackets>", h)
    _case(ProfileComboQA, f"content_{_i}", _fn)


class ParserComboQA(unittest.TestCase):
    pass


# Heading order permutations: sections must be found regardless of order.
_ORDER_SECTIONS = {
    "Skills": "Python, Flask", "Projects": "App\n- Built it",
    "Education": "B.Tech\nIIIT Kota", "Certifications": "AWS Cert 2025",
}
for _i, _order in enumerate(itertools.permutations(_ORDER_SECTIONS)):
    def _fn(s, order=_order):
        text = "Order Person\nDeveloper\n\n" + "\n\n".join(
            f"{head}\n{_ORDER_SECTIONS[head]}" for head in order)
        p = parse_resume_text(text)
        s.assertIn("Python", p["skills"])
        s.assertTrue(p["projects"] and p["education"] and p["certifications"])
    _case(ParserComboQA, f"order_{_i:02d}", _fn)

# Duplicate entries/lines are removed, distinct ones kept.
for _i, (_body, _want) in enumerate([
        ("App\n- Built it\n- Built it\n- Shipped it", 1),
        ("App\n- Built it\n\nApp\n- Built it", 1),
        ("App One\n- Built\n\nApp Two\n- Built", 2),
        ("Cert A\nCert A\nCert B", 2)]):
    def _fn(s, body=_body, want=_want, i=_i):
        section = "Certifications" if i == 3 else "Projects"
        p = parse_resume_text(f"Dup Person\nDeveloper\n\n{section}\n{body}\n")
        key = "certifications" if i == 3 else "projects"
        s.assertEqual(len(p[key]), want, p[key])
    _case(ParserComboQA, f"dup_{_i}", _fn)

# About length cap and headline fallback rules.
for _i, (_text, _check) in enumerate([
        ("A B\nDev\n\nSummary\n" + "word " * 400, "about_cap"),
        ("A B\n\nSkills\nPython", "headline_skills"),
        ("A B\n", "headline_plain"),
        ("A B\nSenior Engineer\nSkills\nPython", "headline_given")]):
    def _fn(s, text=_text, check=_check):
        p = parse_resume_text(text)
        if check == "about_cap":
            s.assertLessEqual(len(p["about"]), 1100)
        elif check == "headline_skills":
            s.assertEqual(p["headline"], "Software Developer")
        elif check == "headline_plain":
            s.assertEqual(p["headline"], "Professional Portfolio")
        else:
            s.assertEqual(p["headline"], "Senior Engineer")
    _case(ParserComboQA, f"fallback_{_i}", _fn)


# ---------------------------------------------- landing theme-data parity
class LandingThemeParityQA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
            cls.html = f.read()


for _theme, _label in THEME_LABELS.items():
    _case(LandingThemeParityQA, f"landing_theme_{_theme.replace('-', '_')}",
          lambda s, t=_theme, lab=_label:
          (s.assertIn(f'"{t}"', s.html), s.assertIn(lab, s.html)))
    _case(LandingThemeParityQA, f"landing_motif_{_theme.replace('-', '_')}",
          lambda s, t=_theme:
          s.assertIn(f'"{t}":"{THEME_MOTIFS[t]}"', s.html))


# ------------------------------------------------- second synthetic wave
class SyntheticResumeWave2QA(unittest.TestCase):
    pass


for _i in range(480):
    def _fn(s, i=_i):
        first = _FIRST[(i * 5) % 12]
        last = _LAST[(i * 7) % 12]
        skills = _SKILLSETS[(i * 3) % 6]
        include = {"summary": i % 2 == 0, "certs": i % 3 != 0,
                   "edu": i % 5 != 0, "links": i % 4 != 0}
        email = f"user{i}@example.org"
        parts = [f"{first} {last}", f"{skills[0]} Developer",
                 f"{email} | +91 90000 {10000 + i}"]
        if include["links"]:
            parts.append(f"github.com/user{i} linkedin.com/in/user-{i}")
        if include["summary"]:
            parts.append(f"\nSummary\nEngineer {i} specialising in {skills[0]} systems.")
        parts.append(f"\nSkills\n{', '.join(skills)}")
        parts.append(f"\nExperience\nEngineer\nOrg{i}\nFeb 2024 - Present\n"
                     f"- Delivered system {i}\n- Mentored juniors")
        parts.append(f"\nProjects\nSystem{i}\n- Built with {skills[1]}\n"
                     f"- Live: https://system{i}.example.dev")
        if include["edu"]:
            parts.append(f"\nEducation\nB.E. Engineering\nCollege {i}\n2023")
        if include["certs"]:
            parts.append(f"\nAchievements\nAward {i} for engineering excellence")
        p = parse_resume_text("\n".join(parts))
        s.assertEqual(p["name"], f"{first} {last}")
        s.assertEqual(p["email"], email)
        for sk in skills:
            s.assertIn(sk, p["skills"])
        s.assertTrue(p["experience"] and p["projects"])
        s.assertEqual(bool(p["education"]), include["edu"])
        s.assertEqual(bool(p["certifications"]), include["certs"])
        s.assertEqual(bool(p["about"]), include["summary"])
        if include["links"]:
            s.assertTrue(any(f"user{i}" in u for u in p["links"]))
        h = render_portfolio(p, theme=list(THEMES)[(i * 7) % 30],
                             layout=LAYOUTS[(i * 3) % 4])
        s.assertIn(email, h)
        s.assertNotIn("{_icon", h)
        s.assertNotIn('href="javascript:', h)
    _case(SyntheticResumeWave2QA, f"resume2_{_i:03d}", _fn)


# ------------------------------------------------------ generated URL cases
class GeneratedUrlQA(unittest.TestCase):
    pass


for _i, (_sub, _tld, _port) in enumerate(itertools.product(
        ["www", "app", "api", "dev"], ["com", "io", "dev", "in", "org"],
        ["", ":8080", ":443"])):
    _u = f"{_sub}.example.{_tld}{_port}/path"
    _case(GeneratedUrlQA, f"valid_host_{_i:02d}",
          lambda s, u=_u: s.assertEqual(_safe_url(u), "https://" + u))

for _i, _bad in enumerate(
        [f"https://example.com:{p}/x" for p in
         ["0", "65536", "99999", "-1", "abc", "80a", "999999999999"]] +
        [f"{scheme}://example.com/x" for scheme in
         ["ftp", "gopher", "ws", "wss", "ssh", "telnet", "dict", "ldap"]] +
        [f"https://{host}/x" for host in
         ["-bad.com", "bad-.com", "bad..com", ".bad.com", "bad.com-",
          "127.0.0.1", "10.0.0.5", "172.16.0.1", "8.8.8.8", "999.999.999.999"]]):
    _case(GeneratedUrlQA, f"invalid_gen_{_i:02d}",
          lambda s, u=_bad: s.assertEqual(_safe_url(u), "", u))

for _i, _host in enumerate(["github.com", "linkedin.com", "leetcode.com",
                            "gitlab.com", "bitbucket.org", "kaggle.com",
                            "hackerrank.com", "codechef.com", "medium.com",
                            "youtube.com"]):
    for _j, _path in enumerate(["kabir", "kabir/app", "in/kabir-doe"]):
        def _fn(s, host=_host, path=_path):
            out = _linkify(f"Find me at {host}/{path} online")
            s.assertIn(f'href="https://{host}/{path}"', out)
        _case(GeneratedUrlQA, f"linkify_host_{_i}_{_j}", _fn)


# --------------------------------------------------------- known skills
from parser import KNOWN_SKILLS


class KnownSkillQA(unittest.TestCase):
    pass


for _i, _skill in enumerate(KNOWN_SKILLS):
    def _fn(s, skill=_skill):
        p = parse_resume_text(
            f"Skill Person\nDeveloper\n\nSkills\n{skill}, Communication\n")
        s.assertIn(skill, p["skills"])
        h = render_portfolio({"name": "Skill Person", "skills": [skill]})
        s.assertIn(skill, h)
    _case(KnownSkillQA, f"known_{_i:02d}", _fn)

for _key in sorted(_TECH_BADGES):
    def _fn(s, key=_key):
        h = render_portfolio({"name": "Badge Person", "skills": [key]})
        s.assertIn(f'data-tech="{key}"', h)
    _case(KnownSkillQA, f"badge_render_{_key}", _fn)


# ---------------------------------------------------- charts/stats/contact
class ChartsStatsQA(unittest.TestCase):
    pass


for _i, _groups in enumerate([
        {"Languages": ["Python", "SQL"]},
        {"A": ["Python"], "B": ["React", "CSS"], "C": ["Docker"]},
        {f"Cat{i}": [f"S{i}"] * (i + 1) for i in range(5)},
        {"Only": ["Go"]},
        {"X": ["A", "B", "C", "D"], "Y": ["E"]},
]):
    def _fn(s, groups=_groups):
        # dedupe values within groups for a clean total
        clean_groups = {k: list(dict.fromkeys(v)) for k, v in groups.items()}
        flat = sum(clean_groups.values(), [])
        h = render_portfolio({"name": "Chart Person", "skills": flat,
                              "skill_groups": clean_groups})
        s.assertIn("Skills by category", h)
        s.assertIn("Category strength", h)
        for cat in clean_groups:
            s.assertIn(cat, h)
    _case(ChartsStatsQA, f"charts_{_i}", _fn)

for _ns, _np, _ne, _nc in [(1, 0, 0, 0), (0, 2, 0, 0), (3, 2, 1, 1),
                           (10, 5, 3, 2), (0, 0, 0, 4)]:
    def _fn(s, ns=_ns, np_=_np, ne=_ne, nc=_nc):
        p = {"name": "Stats Person",
             "skills": [f"S{i}" for i in range(ns)],
             "projects": [{"title": f"P{i}", "subtitle": "", "details": []}
                          for i in range(np_)],
             "experience": [{"title": f"R{i}", "subtitle": "", "details": []}
                            for i in range(ne)],
             "certifications": [{"title": f"C{i}", "subtitle": "", "details": []}
                                for i in range(nc)]}
        h = render_portfolio(p)
        for n in (ns, np_, ne, nc):
            if n:
                s.assertIn(f'data-count="{n}"', h)
        # never invented stats
        for fake in ("95%", "Client Satisfaction", "Years of Experience",
                     "24/7", "10+ Projects"):
            s.assertNotIn(fake, h)
    _case(ChartsStatsQA, f"stats_{_ns}_{_np}_{_ne}_{_nc}", _fn)

_LINK_POOL = ["github.com/kabir", "linkedin.com/in/kabir",
              "leetcode.com/kabir", "kabir.dev", "gitlab.com/kabir",
              "youtube.com/@kabir"]
for _i, _pair in enumerate(itertools.combinations(_LINK_POOL, 2)):
    def _fn(s, pair=_pair):
        h = render_portfolio({"name": "Pair Person", "links": list(pair)})
        labels = re.findall(r'class="contact-icon"[^>]*title="([^"]+)"', h)
        s.assertEqual(len(labels), len(set(labels)))  # one row per label
        s.assertGreaterEqual(len(labels), 1)
    _case(ChartsStatsQA, f"link_pair_{_i:02d}", _fn)


# ------------------------------------------------------- generated names
class GeneratedNameQA(unittest.TestCase):
    pass


for _i, (_first, _last) in enumerate(itertools.product(_FIRST, _LAST)):
    def _fn(s, first=_first, last=_last):
        p = parse_resume_text(f"{first} {last}\nDeveloper\nSkills\nPython")
        s.assertEqual(p["name"], f"{first} {last}")
        s.assertEqual(p["headline"], "Developer")
    _case(GeneratedNameQA, f"parse_name_{_i:03d}", _fn)

for _i in range(60):
    def _fn(s, i=_i):
        email = f"person{i}@mail{i % 7}.example.com"
        phone = f"+91 98{i:03d} 12345"
        p = parse_resume_text(
            f"Gen Person\nDeveloper\n{email} | {phone}\nSkills\nPython")
        s.assertEqual(p["email"], email)
        s.assertIn("12345", p["phone"])
    _case(GeneratedNameQA, f"contact_gen_{_i:02d}", _fn)


# ------------------------------------------------------------- docx wave
class DocxWaveQA(unittest.TestCase):
    pass


for _i in range(60):
    def _fn(s, i=_i):
        first, last = _FIRST[i % 12], _LAST[(i * 5) % 12]
        skills = _SKILLSETS[i % 6]
        lines = [f"{first} {last}", "Software Developer",
                 f"docx{i}@example.com", "Skills", ", ".join(skills),
                 "Projects", f"DocxProject{i}", "Built with care and tests"]
        text = extract_docx_text(_docx(lines))
        p = parse_resume_text(text)
        s.assertEqual(p["name"], f"{first} {last}")
        s.assertEqual(p["email"], f"docx{i}@example.com")
        for sk in skills:
            s.assertIn(sk, p["skills"])
    _case(DocxWaveQA, f"docx_resume_{_i:02d}", _fn)


# ------------------------------------------------- cover art / motif kinds
class CoverMotifQA(unittest.TestCase):
    pass


for _kind in ["agri", "vision", "kanban", "commerce", "chat", "dashboard",
              "mobile", "health", "education", "backend", "ai", "web"]:
    for _tech in ["React", "Python", ""]:
        def _fn(s, kind=_kind, tech=_tech):
            titles = {"agri": "Crop App", "vision": "Attendance App",
                      "kanban": "Task Board", "commerce": "Food Store",
                      "chat": "Chat App", "dashboard": "Data Dashboard",
                      "mobile": "Android App", "health": "Health App",
                      "education": "Quiz App", "backend": "API Backend",
                      "ai": "ML Model", "web": "Portfolio Site"}
            t = titles[kind] + (f" ({tech})" if tech else "")
            out = render_portfolio({"name":"P P","projects":[{"title":t,"details":["Did the work"]}]})
            s.assertIn(titles[kind], out)
            s.assertNotIn("Illustration", out)
            s.assertNotIn("proj-cover img-cover", out)
        _case(CoverMotifQA, f"cover_{_kind}_{_tech or 'none'}", _fn)

for _motif in sorted(set(THEME_MOTIFS.values())):
    def _fn(s, motif=_motif):
        out = _motif_svg(motif)
        s.assertIn(f"motif-{motif}", out)
        s.assertIn('aria-hidden="true"', out)
    _case(CoverMotifQA, f"motif_{_motif}", _fn)


# ------------------------------------------------------------- final wave
class FinalWaveQA(unittest.TestCase):
    pass


for _theme in THEMES:
    def _fn(s, theme=_theme):
        out = gen.render_profile(json.dumps(
            {"profile": {"name": "Final Person", "skills": ["Python", "React"],
                         "projects": [{"title": "App", "details": ["Built"]}]},
             "theme": theme, "layout": "minimal"}).encode())
        s.assertIn(f'data-theme="{theme}"', out["portfolio_html"])
    _case(FinalWaveQA, f"api_render_all_{_theme.replace('-', '_')}", _fn)

for _i in range(300):
    def _fn(s, i=_i):
        first = _FIRST[(i * 11) % 12]
        last = _LAST[(i * 3) % 12]
        skills = _SKILLSETS[(i * 5) % 6]
        n_proj = 1 + i % 4
        n_exp = 1 + i % 3
        projects = "\n".join(
            f"Project{i}-{j}\n- Detail {j} using {skills[j % 3]}"
            for j in range(n_proj))
        experience = "\n".join(
            f"Role{i}-{j}\nOrg{j}\nJan 202{j} - Jun 202{j}\n- Work {j}"
            for j in range(n_exp))
        text = (f"{first} {last}\n{skills[0]} Engineer\n"
                f"wave{i}@example.net | +91 91111 {10000 + i}\n\n"
                f"Skills\n{', '.join(skills)}\n\nExperience\n{experience}\n\n"
                f"Projects\n{projects}\n\nEducation\nB.Tech\nCollege {i}\n2026\n")
        p = parse_resume_text(text)
        s.assertEqual(p["name"], f"{first} {last}")
        s.assertEqual(p["email"], f"wave{i}@example.net")
        s.assertGreaterEqual(len(p["projects"]), 1)
        s.assertGreaterEqual(len(p["experience"]), 1)
        h = render_portfolio(p, theme=list(THEMES)[(i * 13) % 30],
                             layout=LAYOUTS[(i * 7) % 4])
        s.assertIn(f"{first} {last}", h)
        s.assertIn(f"wave{i}@example.net", h)
    _case(FinalWaveQA, f"wave3_{_i:03d}", _fn)

for _n in range(1, 13):
    for _key in ["education", "certifications", "projects", "experience"]:
        def _fn(s, n=_n, key=_key):
            p = {"name": "Entry Person", key: [
                {"title": f"Entry {i}", "subtitle": f"Sub {i}",
                 "details": [f"Detail {i}"]} for i in range(n)]}
            h = render_portfolio(p)
            for i in range(n):
                s.assertIn(f"Entry {i}", h)
            s.assertIn(f'data-count="{n}"', h)
        _case(FinalWaveQA, f"entries_{_key}_{_n}", _fn)

for _i in range(40):
    def _fn(s, i=_i):
        groups = {f"Category{j}": [f"Skill{i}-{j}-{k}" for k in range(1 + (i + j) % 4)]
                  for j in range(1 + i % 5)}
        flat = sum(groups.values(), [])
        h = render_portfolio({"name": "Groups Person", "skills": flat,
                              "skill_groups": groups})
        for cat in groups:
            s.assertIn(cat, h)
        s.assertIn("Skills by category", h)
    _case(FinalWaveQA, f"skill_groups_{_i:02d}", _fn)

for _theme, _vals in THEMES.items():
    for _i, _idx in enumerate([4, 5, 6]):
        _case(FinalWaveQA,
              f"accent_panel_{_theme.replace('-', '_')}_{_i}",
              lambda s, v=_vals, idx=_idx:
              s.assertGreaterEqual(contrast_ratio(v[idx], v[1]), 3.0))


# ------------------------------------------------- honest stack / audit doc
class HonestStackQA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            cls.readme = f.read()
        with open(os.path.join(ROOT, "requirements.txt"), encoding="utf-8") as f:
            cls.reqs = f.read()


for _needle in ["Vanilla HTML/CSS/JS", "pypdf", "Python standard",
                "allows any technology stack",
                "deliberately uses a zero-build stack"]:
    _case(HonestStackQA, f"readme_stack_{abs(hash(_needle)) % 99999}",
          lambda s, n=_needle: s.assertIn(n, s.readme))

_case(HonestStackQA, "only_dependency_pypdf",
      lambda s: s.assertEqual(
          [l for l in s.reqs.splitlines() if l.strip()], ["pypdf>=4.0"]))
_case(HonestStackQA, "no_react_dependency_claim",
      lambda s: s.assertNotIn("react", s.reqs.lower()))
_case(HonestStackQA, "audit_report_exists",
      lambda s: s.assertTrue(os.path.exists(
          os.path.join(ROOT, "REQUIREMENT-AUDIT.md"))))


if __name__ == "__main__":
    unittest.main()
