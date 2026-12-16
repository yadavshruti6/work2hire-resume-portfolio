"""Tech-specific skill badges + per-project photo upload panel."""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "api"))

from parser import extract_pdf_text, parse_resume_text
from portfolio import _tech_badge, _tech_key, render_portfolio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROFILE = {
    "name": "Jane Doe", "headline": "Full Stack Developer", "about": "Builds apps.",
    "email": "jane@example.com", "phone": "", "links": [],
    "skills": ["React", "Next.js", "Node.js", "MongoDB", "AWS", "Docker",
               "TypeScript", "Python", "PostgreSQL", "Tailwind CSS"],
    "skill_groups": {"Frontend": ["React", "Next.js", "TypeScript", "Tailwind CSS"],
                     "Backend": ["Node.js", "Python", "MongoDB", "PostgreSQL"],
                     "Cloud": ["AWS", "Docker"]},
    "experience": [],
    "projects": [
        {"title": "Cool App (React, Node.js, MongoDB)", "subtitle": "",
         "details": ["A cool app."]},
        {"title": "Cloud Dash (Next.js, AWS, Docker)", "subtitle": "",
         "details": ["Dashboards."]},
    ],
    "education": [], "certifications": [],
}


def index_html():
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as fh:
        return fh.read()


class TechBadges(unittest.TestCase):
    def test_distinct_recognizable_markers(self):
        expected = {
            "React": ("react", "#61dafb"),          # cyan atom
            "Next.js": ("nextjs", 'fill="#000"'),   # black circle, white N
            "Node.js": ("nodejs", "#3c873a"),       # green hexagon
            "Python": ("python", "#3776ab"),        # blue + yellow
            "MongoDB": ("mongodb", "#47a248"),      # green leaf
            "PostgreSQL": ("postgresql", "#336791"),  # blue elephant-ish
            "AWS": ("aws", "#ff9900"),              # orange smile arrow
            "Docker": ("docker", "#2496ed"),        # blue whale/containers
            "TypeScript": ("typescript", "#3178c6"),  # blue TS square
            "JavaScript": ("javascript", "#f7df1e"),  # yellow JS square
            "Git": ("git", "#f05032"),              # orange diamond
            "Tailwind CSS": ("tailwind", "#38bdf8"),  # cyan waves
        }
        seen = set()
        for skill, (key, marker) in expected.items():
            badge = _tech_badge(skill)
            self.assertIn(f'data-tech="{key}"', badge, skill)
            self.assertIn(marker, badge, skill)
            self.assertIn(f'aria-label="{skill}"', badge, skill)
            self.assertNotIn(badge, seen, f"{skill} badge not distinct")
            seen.add(badge)
        # Python is blue AND yellow; AWS carries the dark wordmark + arrow.
        self.assertIn("#ffd343", _tech_badge("Python"))
        self.assertIn(">aws</text>", _tech_badge("AWS"))
        self.assertIn(">TS</text>", _tech_badge("TypeScript"))
        self.assertIn(">JS</text>", _tech_badge("JavaScript"))

    def test_more_required_techs(self):
        for skill, key in [
                ("Figma", "figma"), ("Vue", "vue"), ("Angular", "angular"),
                ("HTML", "html"), ("CSS", "css"), ("Flask", "flask"),
                ("Django", "django"), ("Express", "express"), ("Java", "java"),
                ("MySQL", "mysql"), ("Redis", "redis"), ("Firebase", "firebase"),
                ("Kubernetes", "kubernetes"), ("GitHub", "github"),
                ("Redux", "redux"), ("GraphQL", "graphql"), ("C++", "cplusplus")]:
            self.assertEqual(_tech_key(skill), key, skill)
            self.assertIn(f'data-tech="{key}"', _tech_badge(skill), skill)

    def test_aliases_and_specific_before_generic(self):
        cases = {
            "React.js": "react", "React Native": "react", "NextJS": "nextjs",
            "Node": "nodejs", "Postgres": "postgresql", "Mongo": "mongodb",
            "Amazon Web Services": "aws", "K8s": "kubernetes",
            "Vue.js": "vue", "HTML5": "html", "CSS3": "css", "JS": "javascript",
            "TS": "typescript", "JavaScript": "javascript",  # not java
            "GitHub": "github",  # not git
            "MySQL": "mysql",  # not sql
            "C#": "csharp", "Golang": "go", "Spring Boot": "spring",
        }
        for skill, key in cases.items():
            self.assertEqual(_tech_key(skill), key, skill)

    def test_fallback_initials_chip_and_escaping(self):
        badge = _tech_badge("Underwater Basket Weaving")
        self.assertIn('data-tech="fallback"', badge)
        self.assertIn(">UB</text>", badge)
        evil = _tech_badge('<script>alert(1)</script>')
        self.assertNotIn("<script>alert", evil)
        self.assertIn("&lt;script&gt;", evil)

    def test_badges_in_chips_and_covers_offline(self):
        html = render_portfolio(PROFILE)
        # Skills are listed once (category chips); project tech chips and
        # cover icons carry tech badges too. No duplicate tile list.
        self.assertNotIn('class="skill-tile"', html)
        self.assertIn('class="tech-badge chip-badge" data-tech="react"', html)
        self.assertIn('class="tech-badge chip-badge" data-tech="nextjs"', html)
        self.assertIn('class="tech-badge cover-badge-icon" data-tech="mongodb"', html)
        self.assertIn('class="tech-badge cover-badge-icon" data-tech="aws"', html)
        for key in ("react", "nextjs", "nodejs", "mongodb", "aws", "docker",
                    "typescript", "python", "postgresql", "tailwind"):
            self.assertIn(f'data-tech="{key}"', html, key)
        # Fully offline: inline SVG only, no CDN / external images.
        self.assertNotIn("cdn", html.lower())
        self.assertIsNone(re.search(r'<img[^>]+src="https?://', html))
        self.assertNotIn('<script src=', html)

    def test_kabir_sample_shows_recognizable_badges(self):
        with open(os.path.join(ROOT, "sample", "sample-resume.pdf"), "rb") as fh:
            profile = parse_resume_text(extract_pdf_text(fh.read()))
        self.assertEqual(profile["name"], "Kabir Malhotra")
        html = render_portfolio(profile)
        for key in ("react", "python", "nodejs", "sql", "flask", "git", "docker"):
            self.assertIn(f'data-tech="{key}"', html, key)


class ProjectImagePanel(unittest.TestCase):
    def setUp(self):
        self.index = index_html()

    def test_panel_markup_in_result_area(self):
        self.assertIn('<div class="proj-img-panel" id="projImgPanel" hidden>', self.index)
        self.assertIn('id="projImgList"', self.index)
        self.assertIn('id="projImgCount"', self.index)
        self.assertIn('id="projImgMsg"', self.index)
        self.assertIn("Screenshots speak louder than descriptions.", self.index)
        # Panel sits in the result section, above the preview frame.
        self.assertLess(self.index.index('id="result"'),
                        self.index.index('id="projImgPanel"'))
        self.assertLess(self.index.index('id="projImgPanel"'),
                        self.index.index('id="frameWrap"'))

    def test_rows_from_profile_projects_string_or_object(self):
        for marker in ("renderProjImgPanel", "profileData.projects",
                       "typeof entry==='string'", "entry.title||entry.name",
                       "proj-img-row", "proj-img-thumb", "proj-img-title",
                       "proj-img-status", "'projImgInput'+i", "'projImgAdd'+i",
                       "'projImgRemove'+i", "proj-img-input", "proj-img-add",
                       "proj-img-remove", "Add a Screenshot", "Replace Screenshot",
                       "accept='image/png,image/jpeg,image/webp'",
                       "resetProjImgState();renderProjImgPanel()"):
            self.assertIn(marker, self.index, marker)

    def test_validation_type_and_size(self):
        for marker in ("PROJ_IMG_MAX=1.5*1024*1024",
                       "PROJ_IMG_TOTAL_MAX=6*1024*1024",
                       "['image/png','image/jpeg','image/webp']",
                       "file.size>PROJ_IMG_MAX", "projImgTotalBytes()",
                       "reader.readAsDataURL(file)",
                       r"/^data:image\/(png|jpeg|webp);base64,/"):
            self.assertIn(marker, self.index, marker)

    def test_injection_and_restore_markers(self):
        for marker in ("new DOMParser().parseFromString(portfolio,'text/html')",
                       "querySelectorAll('.card.proj')",
                       "card.querySelector('.proj-cover')",
                       "projImgOriginals[i]=cover.outerHTML",
                       "nc.className='proj-cover img-cover user-img-cover'",
                       "kind.textContent='Your project image'",
                       "cover.replaceWith(nc)",
                       "doc.createElement('template')",
                       "tpl.innerHTML=projImgOriginals[i]",
                       "$('preview').srcdoc=portfolio"):
            self.assertIn(marker, self.index, marker)
        # Download / open / copy all read the same updated `portfolio` var.
        self.assertIn("new Blob([portfolio]", self.index)
        self.assertIn("w.document.write(portfolio)", self.index)
        self.assertIn("navigator.clipboard.writeText(portfolio)", self.index)

    def test_theme_layout_switch_preserves_uploaded_image(self):
        # Simulate a portfolio after a user image was injected, then run the
        # exact applyChoice() replacements the frontend performs.
        html = render_portfolio(PROFILE, theme="deep-space", layout="modern")
        uri = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUg=="
        cover = (f'<div class="proj-cover img-cover user-img-cover">'
                 f'<img src="{uri}" alt="Cool App project image" loading="lazy">'
                 f'<span class="img-kind">Your project image</span>'
                 f'<small>React, Node.js, MongoDB</small></div>')
        html = re.sub(r'<div class="proj-cover art-cover">.*?</small></div>', cover,
                      html, count=1, flags=re.S)
        self.assertIn(uri, html)
        out = re.sub(r'<body([^>]*?)data-theme="[^"]*"',
                     r'<body\1data-theme="charcoal-orange"', html, count=1)
        out = re.sub(r'<body([^>]*?)data-layout="[^"]*"',
                     r'<body\1data-layout="bento"', out, count=1)
        out = re.sub(r'(<option value="[^"]*") selected>', r'\1>', out)
        self.assertIn('<body data-theme="charcoal-orange" data-layout="bento">', out)
        self.assertIn(uri, out)
        self.assertIn("Your project image", out)
        # And the frontend really is body-anchored (never touches covers).
        self.assertIn(r'.replace(/<body([^>]*?)data-theme="', self.index)
        self.assertIn(r'.replace(/<body([^>]*?)data-layout="', self.index)

    def test_index_copies_byte_identical(self):
        with open(os.path.join(ROOT, "index.html"), "rb") as fh:
            a = fh.read()
        with open(os.path.join(ROOT, "templates", "index.html"), "rb") as fh:
            b = fh.read()
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
