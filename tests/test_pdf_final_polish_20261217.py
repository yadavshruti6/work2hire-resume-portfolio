import unittest
from portfolio import render_portfolio

class MissingData(unittest.TestCase):
    def test_no_invented_name(self):
        h = render_portfolio({"skills": ["Python"]})
        self.assertNotIn("Your Name", h)
        self.assertIn("<h1>Portfolio</h1>", h)
        self.assertIn("Welcome", h)
    def test_parser_placeholder_name_not_displayed(self):
        h = render_portfolio({"name": "Your Name", "skills": ["Python"]})
        self.assertNotIn("Your Name", h)
    def test_skills_never_become_job_titles(self):
        h = render_portfolio({"name": "Asha Rao", "skills": ["React", "Python"]})
        self.assertNotIn("typingRole", h.split("</style>")[1].split("<script>")[0])
        self.assertNotIn("React Developer", h)
    def test_headline_roles_kept_without_skill_roles(self):
        h = render_portfolio({"name": "Asha Rao", "headline": "Data Analyst",
                              "skills": ["React"]})
        self.assertIn("Data Analyst", h)
        self.assertNotIn("React Developer", h)
    def test_single_project_not_featured(self):
        h = render_portfolio({"name": "Asha Rao", "projects": [{"title": "Only"}]})
        self.assertNotIn("Featured project", h)
    def test_two_projects_first_featured_once(self):
        h = render_portfolio({"name": "Asha Rao",
            "projects": [{"title": "One"}, {"title": "Two"}]})
        self.assertEqual(h.count("card proj proj-featured"), 1)
    def test_missing_sections_hidden(self):
        h = render_portfolio({"name": "Asha Rao", "skills": ["Python"]})
        for sid in ("experience", "projects", "education", "certifications", "contact"):
            self.assertNotIn(f'id="{sid}"', h)
if __name__ == "__main__":
    unittest.main()
