import json, re, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "api"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from portfolio import THEMES, LAYOUTS, contrast_ratio, _aa_on_light, render_portfolio
from generate import render_profile

PROFILE = {"name": "Asha Rao", "headline": "Developer", "email": "asha@example.com",
 "phone": "+91 9999999999", "skills": ["React", "Python"],
 "links": ["https://github.com/asha", "https://linkedin.com/in/asha"],
 "projects": [{"title": "App", "details": ["Live at https://app.example.com"]}]}

def test_all_themes_aa_contrast_dark_and_light_accent():
    assert len(THEMES) == 30
    for name, (bg, panel, text, muted, a1, a2, a3) in THEMES.items():
        assert contrast_ratio(text, bg) >= 4.5, name
        assert contrast_ratio(muted, bg) >= 4.5, name
        assert contrast_ratio(a1, bg) >= 4.5, name
        assert contrast_ratio(_aa_on_light(a1), "#f6f8fc") >= 4.5, name

def test_240_theme_layout_combos_render():
    for theme in THEMES:
        for layout in LAYOUTS:
            html = render_portfolio(PROFILE, theme=theme, layout=layout)
            assert f'data-theme="{theme}"' in html and f'data-layout="{layout}"' in html

def test_typography_max_two_families_tokens():
    html = render_portfolio(PROFILE)
    fams = set(re.findall(r"font-family:([^;}]+)", html))
    assert fams <= {"var(--font-body)", "var(--font-display)"}, fams
    assert "--font-display:" in html and "--fs-h1:clamp(" in html and "--measure:68ch" in html
    index = open(os.path.join(os.path.dirname(__file__), "..", "index.html")).read()
    fams = set(re.findall(r"font-family:([^;}]+)", index))
    assert fams <= {"var(--font-body)", "var(--font-display)", "inherit"}, fams

def test_offline_no_external_resources():
    html = render_portfolio(PROFILE)
    assert not re.search(r'<(?:script|link|img)[^>]+(?:src|href)="https?://', html)
    assert "fonts.g" not in html and "cdn" not in html.lower().split("no cdn")[0][-200:]

def test_clickable_contact_links():
    html = render_portfolio(PROFILE)
    assert 'href="mailto:asha@example.com"' in html
    assert 'href="tel:' in html
    assert 'href="https://github.com/asha"' in html
    assert 'href="https://app.example.com"' in html

def test_review_edit_dedupe_and_sanitize():
    body = json.dumps({"profile": {"name": "Asha Rao", "skills": ["React", "react", " Go "],
        "links": ["github.com/asha", "javascript:alert(1)", "https://github.com/asha"],
        "projects": [{"title": "P", "details": ["x"]}, {"title": "P", "details": ["x"]}]}}).encode()
    r = render_profile(body)
    assert r["profile"]["skills"] == ["React", "Go"]
    assert r["profile"]["links"] == ["https://github.com/asha"]
    assert len(r["profile"]["projects"]) == 1
    assert "javascript:" not in r["portfolio_html"]

def test_review_panel_and_sample_separation_in_index():
    index = open(os.path.join(os.path.dirname(__file__), "..", "index.html")).read()
    for marker in ("Review Your Profile", "rvApply", "sampleBanner", "FICTIONAL SAMPLE PROFILE",
                   "/api/render-profile", "isSample"):
        assert marker in index, marker

def test_premium_copy_exact():
    INDEX = open(os.path.join(os.path.dirname(__file__), "..", "index.html")).read()
    for marker in ("YOUR WORK DESERVES A PLACE BEYOND YOUR RESUME.","You've built the experience.", "Now build the impression.","One upload. Zero form-filling. A seriously good first impression.","One upload. Zero form-filling. A seriously good first impression.","Create My Portfolio","Explore Designs","Your resume. Our design obsession.","Your resume goes here.","A little personal touch?","Build My Portfolio →","Try the Demo","LIVE DEMO · FICTIONAL SAMPLE PROFILE","Meet the portfolio. Before you build yours.","FICTIONAL SAMPLE PROFILE","From resume to remarkable.","Your work. Your aesthetic. Your rules.","Find your aesthetic...","Your Favourites","Surprise Me","A signature colour goes a long way.","Reset to Original","Fine-tune the details.","Project Screenshots","Serious functionality. Seriously good design.","Your next introduction, looking considerably better.","Build Yours →","STEP 2 · PROFILE REVIEW","The highlights.","Sections included:","Professional Links:","Take the full tour.","Download Your Portfolio","View Full Portfolio","Start a New Portfolio","Copy Portfolio HTML","YOUR PROJECTS HAVE NOTHING TO HIDE.","Screenshots speak louder than descriptions.","Auto-generated project visual is live","Add a Screenshot","You've done the work. Now make it impossible to overlook.","Let's Build Your Portfolio →","A few things worth knowing.","Built with intention. Designed with personality. Made to make an impression."):
        assert marker in INDEX, marker
    for banned in ("Find the Look That Defines You","Generate My Portfolio","Download HTML Portfolio","Open Full Preview","Generate New Portfolio","Sample Preview","Your Portfolio Is Ready","Bring Your Projects to Life","Designed with intention. Built around your work."):
        assert banned not in INDEX, banned


# Allow `python -m unittest discover` to run these pytest-style functions.
import unittest as _unittest
def load_tests(loader, tests, pattern):
    suite = _unittest.TestSuite()
    for _name, _obj in sorted(globals().items()):
        if _name.startswith("test_") and callable(_obj):
            suite.addTest(_unittest.FunctionTestCase(_obj))
    return suite
