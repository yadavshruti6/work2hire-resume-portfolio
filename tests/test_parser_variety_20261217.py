"""Parser against the layouts real resumes actually use.

Each case here was a real extraction bug found by probing synthetic
resumes, not a hypothetical: unknown headings leaking into the section
before them, bare date ranges becoming job cards, and so on.
"""
import io, unittest, zipfile
from parser import parse_resume_text as P, extract_docx_text

def r(body, head="Asha Rao\nDeveloper\nasha@example.com\n"):
    return P(head + body)

class UnknownHeadings(unittest.TestCase):
    def test_languages_and_interests_are_not_skills(self):
        p = r("Skills\nPython, React\nLanguages\nEnglish, Hindi\n"
              "Interests\nCricket, Chess\nProjects\nChat\n- x")
        self.assertEqual(p["skills"], ["Python", "React"])
        self.assertEqual([e["title"] for e in p["projects"]], ["Chat"])
    def test_references_are_not_projects(self):
        p = r("Projects\nChat\n- realtime\nReferences\nAvailable on request\n"
              "Declaration\nI hereby declare everything is true.")
        self.assertEqual([e["title"] for e in p["projects"]], ["Chat"])
    def test_volunteering_is_not_a_job_card(self):
        p = r("Experience\nAcme 2025\n- Built\nVolunteering\nTech club 2024\n- Ran events")
        self.assertEqual([e["title"] for e in p["experience"]], ["Acme 2025"])
    def test_contact_section_does_not_swallow_skills(self):
        p = r("Contact\nKota, Rajasthan\nSkills\nPython")
        self.assertEqual(p["skills"], ["Python"])
    def test_decorated_headings(self):
        p = r("— SKILLS —\nPython, React\n|| Projects ||\nChat App\n- Realtime")
        self.assertEqual(p["skills"], ["Python", "React"])
        self.assertEqual(p["projects"][0]["title"], "Chat App")
    def test_numbered_headings(self):
        p = r("1. Skills\nPython\n2. Projects\nChat\n- x\n3) Education\nInstitute\nB.Tech 2027")
        self.assertEqual(p["projects"][0]["title"], "Chat")
        self.assertTrue(p["education"])

class Dates(unittest.TestCase):
    def test_role_company_date_stacked(self):
        p = r("Experience\nFrontend Intern\nAcme Corp, Remote\nJun 2025 - Sep 2025\n"
              "- Built UI\nBackend Intern\nBeta Ltd\nOct 2025 - Jan 2026\n- Built APIs")
        self.assertEqual([e["title"] for e in p["experience"]],
                         ["Frontend Intern", "Backend Intern"])
        self.assertIn("Jun 2025", p["experience"][0]["subtitle"])
        self.assertEqual(p["experience"][0]["details"], ["Built UI"])
    def test_date_first_layout(self):
        p = r("Experience\nJun 2025 - Sep 2025\nAcme, Frontend Intern\n- Built UI\n"
              "Oct 2025 - Present\nBeta, Backend Intern\n- Built APIs")
        self.assertEqual(p["experience"][0]["title"], "Acme, Frontend Intern")
        self.assertIn("Jun 2025", p["experience"][0]["subtitle"])
        self.assertEqual(len(p["experience"]), 2)
    def test_odd_date_formats_do_not_become_cards(self):
        for d in ("2023 - 2027", "Sept 2024 to Dec 2024", "2025 – Present", "2024"):
            p = r(f"Experience\nIntern\nAcme\n{d}\n- Built")
            self.assertEqual(len(p["experience"]), 1, d)

class Skills(unittest.TestCase):
    def test_spaced_slash_and_semicolon(self):
        self.assertEqual(r("Skills\nPython / React / Node.js / SQL")["skills"],
                         ["Python", "React", "Node.js", "SQL"])
        self.assertEqual(r("Skills\nPython; React; SQL")["skills"],
                         ["Python", "React", "SQL"])
    def test_ai_ml_and_ci_cd_stay_whole(self):
        s = r("Skills\nAI/ML, CI/CD, UI/UX")["skills"]
        self.assertEqual(s, ["AI/ML", "CI/CD", "UI/UX"])
    def test_star_ratings_stripped(self):
        self.assertIn("Python", r("Skills\nPython ★★★★★\nReact")["skills"])

class Preamble(unittest.TestCase):
    def test_pipe_headline_kept(self):
        p = P("Asha Rao\nFull Stack Developer | React | Python\nasha@example.com\nSkills\nPython")
        self.assertEqual(p["headline"], "Full Stack Developer | React | Python")
    def test_location_is_not_a_headline(self):
        p = P("Asha Rao\nKota, Rajasthan\nDeveloper\nasha@example.com\nSkills\nPython")
        self.assertEqual(p["headline"], "Developer")
    def test_credential_not_part_of_name(self):
        self.assertEqual(P("Asha Rao, B.Tech\nDeveloper\na@e.com\nSkills\nPython")["name"],
                         "Asha Rao")
    def test_all_caps_headline_readable_with_acronyms(self):
        p = P("ASHA RAO\nAI AND ML ENGINEER\na@e.com\nSkills\nPython")
        self.assertEqual(p["name"], "Asha Rao")
        self.assertEqual(p["headline"], "AI And ML Engineer")
    def test_unicode_name(self):
        p = P("José María O'Neill\nEngineer\nj@e.com\nSkills\nPython")
        self.assertEqual(p["name"], "José María O'Neill")
    def test_ticket_number_is_not_a_phone(self):
        p = r("Experience\nAcme 2025\n- Worked 1234567890 tickets for clients")
        self.assertEqual(p["phone"], "")
    def test_real_phones_still_found(self):
        for head, want in (("Asha Rao\nDev\na@e.com | +91 98765 43210\n", "+91 98765 43210"),
                           ("Asha Rao\nDev\na@e.com\n09876543210\n", "09876543210"),
                           ("Asha Rao\nDev\nMobile: 9876543210\n", "9876543210")):
            self.assertEqual(P(head + "Skills\nPython")["phone"], want)

class Docx(unittest.TestCase):
    def _docx(self, paragraphs, rels=""):
        ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
        body = "".join(f"<w:p><w:r><w:t>{t}</w:t></w:r></w:p>" for t in paragraphs)
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("word/document.xml", f"<w:document {ns}><w:body>{body}</w:body></w:document>")
            if rels:
                z.writestr("word/_rels/document.xml.rels", rels)
        return buf.getvalue()
    def test_docx_sections_and_hyperlinks(self):
        data = self._docx(["Asha Rao", "Developer", "asha@example.com", "Skills",
                           "Python, React", "Projects", "Chat", "Realtime chat for students."],
                          '<Relationships><Relationship Target="https://github.com/example/chat"/></Relationships>')
        p = P(extract_docx_text(data))
        self.assertEqual(p["name"], "Asha Rao")
        self.assertEqual(p["skills"], ["Python", "React"])
        self.assertIn("https://github.com/example/chat", p["links"])
    def test_corrupt_docx_is_a_clear_error(self):
        with self.assertRaises(ValueError):
            extract_docx_text(b"not a zip at all, honestly")

class MissingAndLong(unittest.TestCase):
    def test_no_headings_still_finds_name_and_skills(self):
        p = P("Asha Rao\nData Analyst\nasha@example.com +91 9876543210\n"
              "I analyze data with Python and SQL.\nPython SQL Pandas")
        self.assertEqual(p["name"], "Asha Rao")
        self.assertIn("Python", p["skills"])
    def test_long_projects_capped_and_grouped(self):
        body = "Projects\n" + "".join(
            f"Project {i}\n- Built feature {i} with care\n- Tested it thoroughly\n"
            for i in range(20))
        p = r(body)
        self.assertLessEqual(len(p["projects"]), 12)
        self.assertEqual(len(p["projects"][0]["details"]), 2)
    def test_repeated_school_keeps_both_qualifications(self):
        p = r("Education\nSt. Thomas School\nClass XII 94.8%, 2022\n"
              "St. Thomas School\nClass X 93.6%, 2020")
        details = " ".join(d for e in p["education"] for d in e["details"])
        self.assertIn("94.8", details); self.assertIn("93.6", details)

if __name__ == "__main__":
    unittest.main()
