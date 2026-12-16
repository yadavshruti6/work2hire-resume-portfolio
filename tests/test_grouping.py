"""Regression tests: grouping, dedupe, themes, DOCX (16 Dec forwarded review)."""
import io
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from parser import parse_resume_text, extract_docx_text
from portfolio import render_portfolio, THEMES, LAYOUTS

RESUME = """Aarav Mehta
Full Stack Developer
aarav@example.com | +91 9876543210 | https://github.com/aarav
https://github.com/aarav
Summary
Full stack developer building React and Flask apps.
Education
Example Institute of Technology 2023 - 2027
B.Tech Computer Science CGPA: 8.5/10
Experience
Acme Jun 2025 - Sep 2025
Frontend Intern
• Built React screens with Redux.
• Built React screens with Redux.
• Improved load time by 20% through code
splitting and lazy loading.
Projects
Cool App (React, Flask) Link
• A cool app that does things for users.
• Added JWT authentication and dashboards.
Second App — Python, FastAPI
Built a long description paragraph for the second application that explains
the whole system in detail for evaluators reading the portfolio output here.
Technical Skills
Languages: Python, JavaScript, SQL
Frontend: React, Tailwind
Achievements
• Won a hackathon in 2025.
"""


def test_grouping_one_card_per_entry():
    p = parse_resume_text(RESUME)
    assert p["name"] == "Aarav Mehta"
    assert len(p["experience"]) == 1
    assert p["experience"][0]["subtitle"] == "Frontend Intern"
    # duplicate bullet removed, wrapped line joined
    assert len(p["experience"][0]["details"]) == 2
    assert "code splitting" in p["experience"][0]["details"][1]
    assert len(p["projects"]) == 2
    assert len(p["projects"][0]["details"]) == 2
    assert len(p["education"]) == 1
    assert p["skill_groups"]["Languages"] == ["Python", "JavaScript", "SQL"]


def test_no_duplicate_links_or_headline():
    p = parse_resume_text(RESUME)
    assert p["links"].count("https://github.com/aarav") == 1
    html = render_portfolio(p)
    # contact card row: exactly one GitHub profile link (label + View code)
    assert html.count('href="https://github.com/aarav"') == 1
    assert html.count('>GitHub<') >= 1
    assert "Full Stack Developer<br>" not in html  # headline once, in hero grad
    assert html.count('class="card proj"') == 2


def test_themes_and_layouts_render():
    p = parse_resume_text(RESUME)
    for theme in THEMES:
        html = render_portfolio(p, theme=theme, layout="bento")
        assert f'data-theme="{theme}"' in html
    for layout in LAYOUTS:
        assert f'data-layout="{layout}"' in render_portfolio(p, layout=layout)
    # existing themes retained
    for t in ("charcoal-orange", "blue", "neon-purple", "deep-space"):
        assert t in THEMES
    # invalid values fall back safely
    assert 'data-theme="cream-gold"' in render_portfolio(p, theme="nope", layout="nope")


def test_missing_sections_hidden():
    p = parse_resume_text("Jo Ray\nDeveloper\njo@example.com\nSkills\nPython, Flask\n")
    html = render_portfolio(p)
    assert 'id="projects"' not in html and 'id="experience"' not in html


def test_docx_extraction():
    xml = ('<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/'
           'wordprocessingml/2006/main"><w:body>'
           '<w:p><w:r><w:t>Jo Ray</w:t></w:r></w:p>'
           '<w:p><w:r><w:t>Developer with Python and Flask experience building web apps.</w:t></w:r></w:p>'
           '</w:body></w:document>')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("word/document.xml", xml)
    assert "Jo Ray" in extract_docx_text(buf.getvalue())

import unittest
def load_tests(loader, tests, pattern):
    suite = unittest.TestSuite()
    for name, obj in list(globals().items()):
        if name.startswith("test_") and callable(obj):
            suite.addTest(unittest.FunctionTestCase(obj))
    return suite
