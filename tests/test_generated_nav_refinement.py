"""Generated-portfolio refinement: nav anchors, links, empty About media,
icons-only contact, trophy achievements, skill dedupe, project visuals."""
import re
import unittest

from portfolio import THEMES, LAYOUTS, render_portfolio, _normalize_skills

P = {
    "name": "Shruti Yadav",
    "headline": "Full Stack Developer",
    "about": ("I build web applications with React and Python. "
              "I enjoy turning ideas into reliable products. " * 8),
    "email": "shrutiyadav7533@gmail.com",
    "phone": "+91 9555579927",
    "location": "Kota, India",
    "links": ["github.com/yadavshruti6",
              "www.linkedin.com/in/shruti-yadav-57108a2a3",
              "https://yadavshruti6.github.io/portfolio/"],
    "skills": ["JS", "JavaScript", "JavaScript (JS)", "TS", "TypeScript",
               "C++", "cpp", "C++", "React.js", "react"],
    "skill_groups": {"Languages": ["javascript", "C++"],
                     "Frontend": ["JS", "React", "TypeScript"]},
    "experience": [{"title": "Intern", "details": ["Built things"]}],
    "projects": [
        {"title": "AgriSense-AI (Python, OpenCV)",
         "details": ["Crop disease detection"]},
        {"title": "Smart Attendance (Flask, Python)",
         "details": ["Face recognition attendance"]},
        {"title": "Analytics Dashboard (React, react.js)",
         "details": ["Charts https://example.com/demo"]},
    ],
    "education": [{"title": "B.Tech, IIIT Kota, 2027"}],
    "certifications": [{"title": "AWS Cloud Practitioner",
                        "details": ["https://example.com/cert/123"]}],
}


class NavAnchors(unittest.TestCase):
    def test_every_nav_anchor_has_unique_section_and_offset(self):
        h = render_portfolio(P)
        nav = re.search(r'<div class="links" id="navLinks">(.*?)</div>', h).group(1)
        targets = re.findall(r'href="#([\w-]+)"', nav)
        self.assertEqual(
            targets,
            ["about", "skills", "experience", "projects",
             "education", "certifications", "contact"])
        for sid in targets:
            self.assertEqual(h.count(f'<section id="{sid}"'), 1, sid)
        self.assertIn("scroll-margin-top:118px", h)

    def test_click_intercepted_reveals_and_smooth_scrolls(self):
        h = render_portfolio(P)
        # Raw #anchors inside a preview iframe would navigate the frame to
        # the parent page; clicks are intercepted and scroll in-page.
        self.assertIn("a[href^=\"#\"]", h)
        self.assertIn("ev.preventDefault()", h)
        self.assertIn("target.classList.add('in')", h)
        self.assertIn("scrollIntoView", h)
        self.assertIn("navLinks.classList.remove('open')", h)
        self.assertIn("rootMargin:'0px 0px 18% 0px'", h)

    def test_nav_present_all_themes_layouts(self):
        for theme in THEMES:
            for layout in LAYOUTS:
                h = render_portfolio(P, theme=theme, layout=layout)
                self.assertIn('href="#contact"', h, (theme, layout))
                self.assertIn("scroll-margin-top", h, (theme, layout))


class Links(unittest.TestCase):
    def test_bare_domains_normalized_external_safe(self):
        h = render_portfolio(P)
        self.assertIn('href="https://github.com/yadavshruti6" target="_blank" '
                      'rel="noopener noreferrer"', h)
        self.assertIn('href="https://www.linkedin.com/in/shruti-yadav-57108a2a3" '
                      'target="_blank"', h)
        self.assertIn('title="Portfolio / Link"', h)  # globe icon for website
        self.assertIn('href="mailto:shrutiyadav7533@gmail.com"', h)
        self.assertNotIn('mailto:shrutiyadav7533@gmail.com" target=', h)
        self.assertIn('href="tel:+919555579927"', h)
        self.assertNotIn('href="#"', h)

    def test_invalid_links_never_rendered(self):
        h = render_portfolio({"name": "A B", "links": [
            "javascript:alert(1)", "not a url", "https://github.com/a/repo"]})
        self.assertNotIn("javascript:", h)
        self.assertNotIn('id="contact"', h)  # repo link alone is not contact


class AboutAndSkills(unittest.TestCase):
    def test_no_empty_about_media_and_hero_excerpt(self):
        h = render_portfolio(P)
        body = h.split("</style>")[1]
        self.assertNotIn("about-media", body)
        self.assertIn("about-no-media", body)
        intro = re.search(r'<p class="intro">(.*?)</p>', h).group(1)
        self.assertLess(len(intro), len(P["about"]))  # excerpt, not repeat

    def test_skills_deduped_listed_once_count_matches(self):
        out = _normalize_skills(P)
        self.assertEqual(out["skills"],
                         ["JavaScript", "C++", "React", "TypeScript"])
        h = render_portfolio(P)
        grid = h.split('id="skillGrid"')[1].split("</section>")[0]
        for skill in ("JavaScript", "TypeScript", "C++", "React"):
            self.assertEqual(grid.count(f">{skill}</span>"), 1, skill)
        self.assertNotIn('class="skill-tile"', h)
        self.assertNotIn('class="marquee"', h.split("</style>")[1])
        self.assertIn('data-count="4"', h)  # stats match displayed skills


class AchievementsAndProjects(unittest.TestCase):
    def test_trophy_achievements_clickable_cert(self):
        h = render_portfolio(P)
        self.assertIn('class="card achievement-card"', h)
        self.assertIn("trophy-ic", h)
        self.assertIn('href="https://example.com/cert/123" target="_blank"', h)
        bare = render_portfolio({"name": "A B"})
        self.assertNotIn('id="certifications"', bare)

    def test_project_visuals_labelled_distinct_variants(self):
        h = render_portfolio(P)
        self.assertEqual(h.count(">Illustration</span>"), 3)
        for kind in ("cover-agri", "cover-vision", "cover-dashboard"):
            self.assertIn(kind, h)
        self.assertRegex(h, r"cover-v[0-3]")
        # tech chips deduped: React once on the dashboard card
        card = h.split("<h3>Analytics Dashboard</h3>")[1].split("</article>")[0]
        self.assertEqual(card.count(">React</span>"), 1)
        self.assertIn('href="https://example.com/demo" target="_blank"', h)


if __name__ == "__main__":
    unittest.main()
