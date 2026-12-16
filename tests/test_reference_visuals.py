"""Reference-rich generated visuals: floating tech badges, about image
card + feature rows, real-count stats band (Lavender x Purple richest)."""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "api"))

from portfolio import THEMES, _floating_badges, _top_skills, render_portfolio

PROFILE = {
    "name": "Jane Doe", "headline": "Full Stack Developer",
    "about": "Builds web apps end to end.", "email": "jane@example.com",
    "phone": "", "links": [],
    "skills": ["React", "React.js", "Next.js", "Node.js", "MongoDB",
               "AWS", "Docker"],
    "skill_groups": {"Frontend": ["React", "Next.js"],
                     "Backend": ["Node.js", "MongoDB"]},
    "experience": [{"title": "Software Intern at Northwind Labs",
                    "subtitle": "", "details": ["Built dashboards."]}],
    "projects": [{"title": "Cool App (React, Node.js)", "subtitle": "",
                  "details": ["A cool app."]},
                 {"title": "Cloud Dash (Next.js, AWS)", "subtitle": "",
                  "details": ["Dashboards."]}],
    "education": [{"title": "B.Tech Computer Science, Riverdale, 2027",
                   "subtitle": "", "details": []}],
    "certifications": [{"title": "AWS Cloud Practitioner", "subtitle": "",
                        "details": []}],
}


def band(html):
    return html[html.index('<div class="stats-band"'):
                html.index('<div class="cta-band">')]


class FloatingBadges(unittest.TestCase):
    def test_top_five_actual_skills_deduped_decorative(self):
        # React + React.js collapse to one badge; order is resume order.
        self.assertEqual(_top_skills(PROFILE),
                         ["React", "Next.js", "Node.js", "MongoDB", "AWS"])
        html = render_portfolio(PROFILE, theme="deep-purple-lavender")
        self.assertEqual(html.count('class="float-badge float-badge-'), 5)
        keys = re.findall(r'float-badge-\d"><svg[^>]*data-tech="(\w+)"', html)
        self.assertEqual(keys, ["react", "nextjs", "nodejs", "mongodb", "aws"])
        # Decorative cluster: aria-hidden, badges carry no role/label of
        # their own (skill names are announced in the skills section).
        cluster = html[html.index('<div class="floating-badges"'):]
        cluster = cluster[:cluster.index("</div></div>")]
        self.assertIn('aria-hidden="true"', cluster)
        self.assertNotIn('role="img"', cluster)
        self.assertNotIn("aria-label", cluster)
        self.assertIn("float-badge-icon", cluster)
        # Badges sit inside the hero photo card, around the frame.
        self.assertLess(html.index('class="photo-card"'),
                        html.index('<div class="floating-badges"'))
        self.assertLess(html.index('<div class="floating-badges"'),
                        html.index("</header>"))

    def test_fewer_or_no_skills_and_initials_avatar(self):
        two = {**PROFILE, "skills": ["Python", "Git"]}
        html = render_portfolio(two)  # no photo -> initials avatar
        self.assertIn('class="avatar initials"', html)
        self.assertEqual(html.count('class="float-badge float-badge-'), 2)
        none = {**PROFILE, "skills": [], "skill_groups": {}}
        self.assertEqual(_floating_badges(none), "")
        self.assertNotIn('<div class="floating-badges"',
                         render_portfolio(none))


class AboutCard(unittest.TestCase):
    def test_illustration_card_and_truthful_feature_rows(self):
        html = render_portfolio(PROFILE, theme="deep-purple-lavender")
        self.assertIn('class="about-grid"', html)
        self.assertIn('class="about-media about-media-illo"', html)
        self.assertIn('class="about-illo"', html)
        self.assertIn('<span class="img-kind illo">Illustration</span>', html)
        self.assertNotIn('class="about-photo"', html)
        rows = re.findall(r'about-feature-text"><b>(.*?)</b><small>(.*?)</small>',
                          html)
        self.assertEqual(rows, [
            ("7 technical skills", "React, Next.js, Node.js and more"),
            ("2 projects", "Cool App (React, Node.js)"),
            ("1 experience entry", "Software Intern at Northwind Labs"),
        ])
        self.assertEqual(html.count('class="about-feature"'), 3)
        self.assertIn("about-feature-icon", html)

    def test_uploaded_photo_shown_in_about_card(self):
        uri = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUg=="
        html = render_portfolio({**PROFILE, "photo": uri})
        self.assertIn('class="about-media about-media-photo"', html)
        self.assertIn(f'<img class="about-photo" src="{uri}" '
                      f'alt="Portrait of Jane Doe"', html)
        self.assertNotIn('class="about-media about-media-illo"', html)
        # Invalid photo data never reaches the about card (or anywhere).
        evil = render_portfolio({**PROFILE,
                                 "photo": 'data:image/png" onerror="x'})
        self.assertNotIn("onerror", evil)
        self.assertIn('class="about-media about-media-illo"', evil)

    def test_feature_text_escaped_and_singular_labels(self):
        p = {**PROFILE, "skills": ["Python"], "skill_groups": {},
             "projects": [{"title": "<script>alert(1)</script> App",
                           "subtitle": "", "details": []}],
             "experience": [], "education": [], "certifications": []}
        html = render_portfolio(p)
        self.assertNotIn("<script>alert(1)</script> App", html)
        self.assertIn("1 technical skill<", html)
        self.assertIn("1 project<", html)


class StatsBand(unittest.TestCase):
    def test_real_counts_with_icons_before_cta_no_fake_claims(self):
        html = render_portfolio(PROFILE, theme="deep-purple-lavender")
        seg = band(html)
        self.assertEqual(seg.count('class="stats-band-item"'), 5)
        self.assertEqual(seg.count("stats-band-icon"), 5)
        for count, label in ((7, "Technical skills"), (2, "Projects"),
                             (1, "Experience entries"),
                             (1, "Education entries"), (1, "Achievements")):
            self.assertIn(f'<strong data-count="{count}">{count}</strong>'
                          f'<span>{label}</span>', seg)
        for fake in ("95%", "24/7", "Years of Experience",
                     "Client Satisfaction", "Always Learning", "%"):
            self.assertNotIn(fake, seg)
        # Band sits between the sections and the CTA band.
        self.assertLess(html.index("</main>"),
                        html.index('<div class="stats-band"'))
        self.assertLess(html.index('<div class="stats-band"'),
                        html.index('<div class="cta-band">'))
        self.assertIn("cta-band-btn", html)

    def test_empty_sections_omitted_everywhere(self):
        html = render_portfolio({"name": "A B"})
        self.assertNotIn('id="about"', html)
        self.assertNotIn('<div class="stats-band"', html)
        self.assertNotIn('<div class="floating-badges"', html)
        only_skills = render_portfolio({**PROFILE, "projects": [],
                                        "experience": [], "education": [],
                                        "certifications": []})
        self.assertEqual(band(only_skills).count('class="stats-band-item"'), 1)


class LavenderRichness(unittest.TestCase):
    def test_lavender_light_css_and_generic_all_themes(self):
        html = render_portfolio(PROFILE, theme="deep-purple-lavender")
        for marker in (
                'body.light[data-theme="deep-purple-lavender"] .float-badge{width:64px',
                'body.light[data-theme="deep-purple-lavender"] .skill-tile{background:#fff',
                'body.light[data-theme="deep-purple-lavender"] .tile-badge{width:54px',
                'body.light[data-theme="deep-purple-lavender"] .about-feature{',
                'body.light[data-theme="deep-purple-lavender"] .stats-band{',
                'body.light[data-theme="deep-purple-lavender"] .cta-band{background:linear-gradient(120deg,#1d0f3d,#3b1d78)',
                ".skill-tiles", "skill-tile", "proj-cover", "cta-band"):
            self.assertIn(marker, html, marker)
        # Generic structures render in every one of the 30 themes.
        self.assertEqual(len(THEMES), 30)
        for theme in THEMES:
            h = render_portfolio(PROFILE, theme=theme)
            self.assertIn('<div class="floating-badges"', h, theme)
            self.assertIn('class="about-grid"', h, theme)
            self.assertIn('<div class="stats-band"', h, theme)

    def test_float_animation_reduced_motion_and_responsive(self):
        html = render_portfolio(PROFILE, theme="deep-purple-lavender")
        self.assertIn("@keyframes floaty", html)
        self.assertIn("animation:floaty 5.2s ease-in-out infinite alternate",
                      html)
        self.assertIn("@media(prefers-reduced-motion:reduce)"
                      "{.float-badge,.float-spark{animation:none}}", html)
        # Narrow screens: smaller badges, fifth badge + a spark hidden.
        self.assertIn(".float-badge-5,.float-spark-2{display:none}", html)
        self.assertIn(".photo-card{position:relative", html)
        self.assertIn("@media print{.floating-badges{display:none!important}",
                      html)


if __name__ == "__main__":
    unittest.main()
