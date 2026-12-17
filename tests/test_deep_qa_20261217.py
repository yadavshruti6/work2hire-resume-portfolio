"""Deep QA pass, 17 Dec 2026 evening.

Every test here started as a reproduced bug: a fictional resume shape,
a hand-built DOCX, a contrast calculation or a headless-browser
measurement at 320/390/768px. Nothing is a style preference.
"""
import io
import pathlib
import sys
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from parser import extract_docx_text, parse_resume_text
from portfolio import LIGHT_ACCENTS, THEMES, contrast_ratio, render_portfolio

ROOT = pathlib.Path(__file__).resolve().parent.parent


def profile(text):
    return parse_resume_text(text + "\nSKILLS\nPython\n")


class NameOnTheContactLine(unittest.TestCase):
    def test_name_and_email_share_a_line(self):
        p = profile("Asha Rao | asha.rao@example.com | +91 98765 43210\n"
                    "Full Stack Developer")
        self.assertEqual(p["name"], "Asha Rao")  # was "Full Stack Developer"
        self.assertEqual(p["headline"], "Full Stack Developer")

    def test_bullet_separated_contact_strip(self):
        p = profile("Asha Rao • asha@example.com\nBackend Developer")
        self.assertEqual((p["name"], p["headline"]), ("Asha Rao", "Backend Developer"))

    def test_email_without_any_separator(self):
        p = profile("Asha Rao asha@example.com\nBackend Developer")
        self.assertEqual(p["name"], "Asha Rao")

    def test_name_dash_role(self):
        for dash in ("-", "—"):
            p = profile(f"Asha Rao {dash} Software Engineer")
            self.assertEqual((p["name"], p["headline"]),
                             ("Asha Rao", "Software Engineer"), dash)

    def test_a_city_in_a_contact_strip_is_not_a_person(self):
        p = profile("Kota | asha@example.com\nAsha Rao\nDeveloper")
        self.assertEqual(p["name"], "Asha Rao")

    def test_contact_strip_above_the_name(self):
        p = profile("asha@example.com | +91 98765 43210\nAsha Rao\nDeveloper")
        self.assertEqual(p["name"], "Asha Rao")


class NameShapes(unittest.TestCase):
    def test_single_name(self):
        self.assertEqual(profile("Madhavan\nBackend Developer")["name"], "Madhavan")

    def test_five_word_name(self):
        p = profile("Sri Venkata Naga Sai Kumar\nData Analyst")
        self.assertEqual(p["name"], "Sri Venkata Naga Sai Kumar")

    def test_initials(self):
        p = profile("A. P. J. Abdul Kalam\nAerospace Engineer")
        self.assertEqual(p["name"], "A. P. J. Abdul Kalam")

    def test_unicode_names_survive(self):
        for name in ("José María Fernández-López", "Nguyễn Văn An", "田中 太郎"):
            self.assertEqual(profile(f"{name}\nSoftware Engineer")["name"], name)

    def test_a_job_title_never_becomes_the_name(self):
        p = profile("Software Engineer")
        self.assertEqual(p["name"], "Your Name")
        self.assertEqual(p["headline"], "Software Engineer")  # not invented

    def test_document_titles_are_not_people(self):
        for title in ("Curriculum Vitae", "Resume", "LinkedIn"):
            self.assertEqual(profile(title)["name"], "Your Name", title)

    def test_shouted_mcdonald(self):
        self.assertEqual(profile("SEAN MCDONALD\nSoftware Engineer")["name"],
                         "Sean McDonald")


class ContactDetails(unittest.TestCase):
    def test_dev_to_is_a_link(self):
        # dev\.to sat inside the .com group, so only dev.to.com matched
        p = profile("Asha Rao\nDev\ndev.to/asharao github.com/asha")
        self.assertIn("https://dev.to/asharao", p["links"])

    def test_dev_to_linkifies_in_a_bullet(self):
        p = parse_resume_text("Asha Rao\nDev\nPROJECTS\nBlog\n• Wrote at dev.to/asharao\n")
        self.assertIn('href="https://dev.to/asharao"', render_portfolio(p))

    def test_us_phone_keeps_its_bracket(self):
        p = profile("John Smith\nDeveloper\n(555) 123-4567 | john@example.com")
        self.assertEqual(p["phone"], "(555) 123-4567")

    def test_location_with_a_postcode(self):
        p = profile("Asha Rao\nBackend Developer\n"
                    "Bengaluru, Karnataka 560001 | asha@example.com")
        self.assertEqual(p["location"], "Bengaluru, Karnataka 560001")

    def test_unicode_location(self):
        p = profile("José María\nSoftware Engineer\nSão Paulo, Brazil")
        self.assertEqual(p["location"], "São Paulo, Brazil")


class Skills(unittest.TestCase):
    def test_dotnet_keeps_its_dot(self):
        p = parse_resume_text("Asha Rao\nDev\nSKILLS\n"
                              "Languages: C#, .NET, .NET Core, ASP.NET\n"
                              "Frontend: Vue.js.\n")
        self.assertEqual(p["skills"], ["C#", ".NET", ".NET Core", "ASP.NET", "Vue.js"])

    def test_category_casing(self):
        p = parse_resume_text("Asha Rao\nDev\nSKILLS\nDevOps & Cloud: Docker\niOS: Swift\n")
        self.assertEqual(list(p["skill_groups"]), ["DevOps & Cloud", "iOS"])


def docx(body):
    ns = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("word/document.xml",
                   f'<?xml version="1.0"?><w:document {ns}><w:body>{body}</w:body></w:document>')
    return buf.getvalue()


def para(text, bullet=False):
    pr = ('<w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/>'
          '</w:numPr></w:pPr>') if bullet else ''
    return f'<w:p>{pr}<w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'


class DocxStructure(unittest.TestCase):
    """Word stores bullets as numbering and spacing as tab/break nodes."""

    def setUp(self):
        body = "".join([
            para("Asha Rao"), para("Full Stack Developer"),
            '<w:p><w:r><w:t>Bengaluru, Karnataka</w:t></w:r><w:r><w:tab/></w:r>'
            '<w:r><w:t>asha@example.com</w:t></w:r></w:p>',
            '<w:p><w:r><w:t>SUMMARY</w:t></w:r><w:r><w:br/></w:r>'
            '<w:r><w:t>Builds reliable web applications for real users.</w:t></w:r></w:p>',
            para("SKILLS"), para("Python", 1), para("React", 1),
            para("PROJECTS"), para("ShopKart"), para("React, Node"),
            para("Built cart", 1), para("Added payments", 1),
            para("ChatApp"), para("Socket.io"), para("Real time chat", 1),
        ])
        self.text = extract_docx_text(docx(body))
        self.p = parse_resume_text(self.text)

    def test_a_tab_does_not_glue_the_email_to_the_city(self):
        self.assertEqual(self.p["email"], "asha@example.com")
        self.assertEqual(self.p["location"], "Bengaluru, Karnataka")

    def test_a_line_break_ends_the_heading(self):
        self.assertEqual(self.p["about"],
                         "Builds reliable web applications for real users.")

    def test_numbered_paragraphs_are_bullets(self):
        # seven empty cards before: every bullet looked like a project
        self.assertEqual([e["title"] for e in self.p["projects"]],
                         ["ShopKart", "ChatApp"])
        self.assertEqual(self.p["projects"][0]["subtitle"], "React, Node")
        self.assertEqual(self.p["projects"][0]["details"],
                         ["Built cart", "Added payments"])


class AccentContrast(unittest.TestCase):
    def test_button_text_is_readable_in_every_theme_and_mode(self):
        # White on a dark theme's bright accent measured 1.1-2.5:1, so
        # "Email me" was close to invisible outside the gold themes.
        for name, v in THEMES.items():
            for mode, accents, ink in (("dark", v[4:7], "#111111"),
                                       ("light", LIGHT_ACCENTS[name], "#ffffff")):
                for pair in (accents[:2], (accents[0], accents[2])):
                    for colour in pair:
                        self.assertGreaterEqual(
                            contrast_ratio(ink, colour), 4.5,
                            f"{name} {mode} {colour}")

    def test_the_token_is_what_paints_accent_surfaces(self):
        html = render_portfolio({"name": "Asha Rao", "skills": ["Python"]})
        self.assertIn("--on-accent:#111111", html)
        self.assertIn("--on-accent:#ffffff", html)
        for selector in (".btn{", ".count-badge{", "#topBtn{",
                         ".avatar.initials{", ".cover-badge{", ".initials-sm{"):
            rule = html[html.index(selector):html.index("}", html.index(selector))]
            self.assertIn("color:var(--on-accent)", rule, selector)

    def test_accent_text_meets_aa_on_the_panel_too(self):
        for name, v in THEMES.items():
            self.assertGreaterEqual(contrast_ratio(v[4], v[1]), 4.5, name)
            self.assertGreaterEqual(contrast_ratio(v[3], v[1]), 4.5, name)

    def test_a_custom_accent_brings_its_own_ink(self):
        index = (ROOT / "index.html").read_text()
        self.assertIn("--on-accent:'+(lum(customAccent)>0.18", index)


class MobileOverflow(unittest.TestCase):
    def test_long_tokens_and_covers_stay_inside_the_card(self):
        html = render_portfolio({"name": "Asha Rao", "skills": ["Python"]})
        self.assertIn("h1,h2,h3,p,li,b,.chip,.sub,.tech{overflow-wrap:anywhere}", html)
        self.assertIn(".grid>*,.timeline>*,.stats>*{min-width:0}", html)
        # aspect-ratio plus min-height:190px forced a 304px cover, which
        # overflowed a 320px phone even for an ordinary resume
        self.assertIn(".proj-cover{max-width:100%}", html)


class DocsMatchTheBuild(unittest.TestCase):
    def test_readme_screenshots_exist_and_the_top_ones_are_final(self):
        readme = (ROOT / "README.md").read_text()
        import re
        for shot in re.findall(r"\]\((screenshots/[^)]+)\)", readme):
            self.assertTrue((ROOT / shot).exists(), shot)
        self.assertLess(readme.index("20-landing-botanical-final"),
                        readme.index("## What it does"))


if __name__ == "__main__":
    unittest.main()
