import os, re, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(*a): return open(os.path.join(ROOT, *a), encoding="utf-8").read()
class LiveGlitches(unittest.TestCase):
    def test_cream_gold_defaults_light_matching_landing(self):
        from portfolio import render_portfolio
        h = render_portfolio({"name": "A B", "skills": ["Python"]})
        self.assertIn('<body class="light" data-theme="cream-gold"', h)
        self.assertIn('aria-label="Switch to Dark"', h)
        self.assertIn("🌙 Dark</button>", h)
        d = render_portfolio({"name": "A B"}, theme="midnight-gold")
        self.assertIn('<body data-theme="midnight-gold"', d)
        self.assertIn("☀ Light</button>", d)
    def test_preview_mode_synced_with_landing_and_state_reset(self):
        i = read("index.html")
        self.assertIn("function syncPreviewMode(light)", i)
        self.assertIn("syncPreviewMode(next==='light')", i)
        self.assertIn("resetPerPortfolioState();syncPreviewMode(", i)
        self.assertIn("selectedFile=f;warmApi();resetPerPortfolioState();", i)
        self.assertIn("$('photo').value='';$('photoprev').innerHTML=''", i)  # demo clears photo
        self.assertEqual(i, read("templates/index.html"))
    def test_duplicate_demo_project_once_featured_label_once(self):
        from portfolio import render_portfolio
        h = render_portfolio({"name": "Kabir Malhotra", "projects": [
            {"title": "Metro Metrics"}, {"title": "Metro Metrics"},
            {"title": "HireBridge"}],
            "github_projects": [{"name": "Metro Metrics", "repo": "x/y"}]})
        self.assertEqual(h.count('class="card proj'), 2)
        self.assertEqual(h.count("card proj proj-featured"), 1)
    def test_ai_ml_casing_and_role_cycling(self):
        from portfolio import render_portfolio
        h = render_portfolio({"name": "Sample Candidate", "headline": "AI/ML Engineer",
            "skills": ["Python"], "skill_groups": {"Ai/Ml": ["Python"]}})
        self.assertNotIn("Ai/Ml", h); self.assertIn("AI/ML", h)
        roles = re.search(r'data-roles="([^"]*)"', h).group(1)
        self.assertIn("AI/ML Engineer", roles)
        self.assertNotIn("&quot;AI&quot;", roles)
    def test_parser_category_acronyms(self):
        from parser import parse_resume_text
        p = parse_resume_text("Test Person\nAI/ML Engineer\nTechnical Skills\nAI/ML: Python, Flask\n")
        self.assertIn("AI/ML", p.get("skill_groups", {}))
    def test_sticky_and_toolbar_no_clip(self):
        from portfolio import render_portfolio
        h = render_portfolio({"name": "A B"})
        self.assertIn("nav{flex-wrap:nowrap", h.replace("{", "{{", 0) or h)
        self.assertIn("scroll-margin-top:150px", h)
        i = read("index.html")
        self.assertIn(".toolbar>*{min-width:0;max-width:100%}", i)
if __name__ == "__main__":
    unittest.main()
