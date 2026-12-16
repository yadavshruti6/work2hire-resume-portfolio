import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from parser import parse_resume_text
from portfolio import render_portfolio

SAMPLE = """Kabir Malhotra
Full Stack Developer
kabir@example.com | +91 98765 43210 | github.com/kabirmalhotra
Summary
Full stack developer who builds web apps with React and Python.
Technical Skills
React, Python, Node.js, SQL, Flask, Git
Experience
Software Intern at Northwind Labs (2025) - built dashboards
Projects
Metro Metrics - React and Flask charts
Education
B.Tech Computer Science, Riverdale Institute, 2027
Certifications
AWS Cloud Practitioner
"""

def test_parse():
    p = parse_resume_text(SAMPLE)
    assert p["name"] == "Kabir Malhotra"
    assert p["email"] == "kabir@example.com"
    assert "React" in p["skills"] and "Python" in p["skills"]
    assert p["projects"] and p["education"] and p["experience"]

def test_render_hides_empty_sections():
    p = parse_resume_text("Jo Lee\nDesigner\njo@example.com\nSkills\nHTML, CSS\n")
    html = render_portfolio(p)
    assert "Jo Lee" in html and "Projects" not in html and "Education" not in html

def test_render_escapes_html():
    p = parse_resume_text(SAMPLE)
    p["name"] = "<script>alert(1)</script>"
    assert "<script>alert" not in render_portfolio(p)

if __name__ == "__main__":
    test_parse(); test_render_hides_empty_sections(); test_render_escapes_html()
    print("3 tests passed")

import unittest
def load_tests(loader, tests, pattern):
    suite = unittest.TestSuite()
    for name, obj in list(globals().items()):
        if name.startswith("test_") and callable(obj):
            suite.addTest(unittest.FunctionTestCase(obj))
    return suite
