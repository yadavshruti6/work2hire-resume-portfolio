"""All 30 themes preserved; top 20 featured (first 5 named), 10 Explore More;
duplicate style sections merged into one gallery with identity previews."""
import os, re, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from portfolio import THEMES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST5 = ["charcoal-orange", "royal-blue-white", "deep-purple-lavender", "emerald-forest", "cream-gold"]
FEATURED20 = FIRST5 + ["midnight-gold", "blue", "indigo", "midnight-cyan",
    "deep-space", "cosmic-violet", "royal-burgundy", "dusty-rose", "olive",
    "ivory-champagne", "midnight-mocha", "terracotta", "teal-navy",
    "neon-purple", "coral"]
EXPLORE10 = ["midnight-silver", "bronze", "powder-blue", "slate-cyan",
    "graphite", "cyberpunk", "mustard", "arctic", "neon-lime", "digital-red"]


class FeaturedThemes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as fh:
            cls.index = fh.read()
        cls.js_order = re.findall(r'^\["([a-z0-9-]+)",', cls.index, re.M)

    def test_all_30_preserved_featured_order(self):
        self.assertEqual(len(THEMES), 30)
        self.assertEqual(self.js_order, FEATURED20 + EXPLORE10)
        self.assertEqual(self.js_order[:5], FIRST5)
        self.assertEqual(set(self.js_order), set(THEMES))
        for label in ("Black × Orange", "Blue × White", "Lavender × Purple",
                      "Forest Green × Mint", "Cream Gold"):
            self.assertIn(label, self.index)

    def test_explore_more_reveals_remaining_10(self):
        for marker in ('id="exploreMore"', "Explore More Themes — 10 more →",
                       "FEATURED_COUNT=20", "matched.slice(0,FEATURED_COUNT)",
                       "20 Featured Designs · 10 More Worth Discovering", "30 of 30 themes",
                       "showAllThemes=!showAllThemes"):
            self.assertIn(marker, self.index, marker)

    def test_single_merged_gallery_with_filters(self):
        self.assertEqual(self.index.count('id="studioGrid"'), 1)
        self.assertEqual(self.index.count('id="themeSearch"'), 1)
        self.assertEqual(self.index.count('id="catPills"'), 1)
        self.assertEqual(self.index.count("Your work. Your aesthetic. Your rules."), 1)
        self.assertEqual(self.index.count("<h3>Fine-tune the details.</h3>"), 1)
        for gone in ('id="swatches"', 'id="studioSearch"', 'id="studioCount"',
                     'id="studio"', "filterThemes"):
            self.assertNotIn(gone, self.index, gone)
        # filtering/favourites search all 30, not just featured
        self.assertIn("const filtering=!!q||studioCat!==\"All\"||favOnly",
                      self.index)
        self.assertIn("(!favOnly||favs.includes(t[0]))", self.index)
        self.assertIn('data-fav="', self.index)
        # gallery inside the single #themes section, before Features
        self.assertLess(self.index.index('id="themes"'),
                        self.index.index('id="studioGrid"'))
        self.assertLess(self.index.index('id="studioGrid"'),
                        self.index.index('id="features"'))

    def test_distinct_identity_previews(self):
        for marker in ("THEME_MOTIF", "MOTIF_SHAPES", "sm-motif",
                       "studio-identity", "const identity="):
            self.assertIn(marker, self.index, marker)
        motif_keys = re.findall(r'"([a-z0-9-]+)":"(?:arch|archcream|archgold|'
                                r'sandstone|floral|leaves|mountain|rings|'
                                r'circle|blob|circuit|glass|geometric|solar|'
                                r'aurora|bubbles)"', self.index)
        self.assertEqual(set(motif_keys), set(THEMES))


if __name__ == "__main__":
    unittest.main()
