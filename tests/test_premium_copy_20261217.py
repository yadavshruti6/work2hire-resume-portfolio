"""Exact premium copy (17 Dec 2026): sassy/classy voice, function preserved."""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
TEMPLATE = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")


class PremiumCopy20261217(unittest.TestCase):
    def test_exact_copy_all_sections(self):
        for needle in (
            "Skip to Portfolio Studio ↑",
            "The Process", "Design Studio", "Your Experience", "Preview", "FAQs",
            "☀", "Create My Portfolio",
            "YOUR WORK DESERVES A PLACE BEYOND YOUR RESUME.",
            "You've built the experience.", "Now build the impression.",
            "Your projects have stories. Your skills have substance.",
            "One upload. Zero form-filling. A seriously good first impression.",
            "LET'S GIVE YOUR EXPERIENCE A BETTER ADDRESS.",
            "Your resume. Our design obsession.",
            "Your resume goes here.",
            "Drag, drop or browse. PDF and DOCX supported · Up to 4 MB · Resume + photo together under 4.3 MB · Up to 20 pages",
            "Browse Resume", "File selected ·",
            "A little personal touch?",
            "We don't believe in inventing faces — or anything else.",
            "Build My Portfolio →", "Explore Designs", "Try the Demo",
            "Your work stays yours. No account, no unnecessary storage, no sharing.",
            "THE JOURNEY", "No manual data entry. Just the good stuff.",
            "DON'T JUST TAKE OUR WORD FOR IT. TAKE A LOOK.",
            "Meet the portfolio. Before you build yours.",
            "LIVE DEMO · FICTIONAL SAMPLE PROFILE",
            "A fictional profile, a real preview of the possibilities.",
            "THREE STEPS. ZERO NONSENSE.", "From resume to remarkable.",
            "Drop Your Resume.", "Your Story, Thoughtfully Organised.",
            "Make It Unmistakably Yours.",
            "STEP 2 · PROFILE REVIEW",
            "The details are in. Let's make sure they're right.",
            "Your portfolio is taking shape beautifully.", "The highlights.",
            "Sections included:", "Professional Links:", "Review Your Profile →",
            "STEP 3 · THE DESIGN STUDIO",
            "GOOD TASTE IS PERSONAL. YOUR PORTFOLIO SHOULD BE TOO.",
            "Your work. Your aesthetic. Your rules.",
            "Find your aesthetic...", "Your Favourites", "Surprise Me",
            "20 Featured Designs · 10 More Worth Discovering",
            "Explore More Themes — 10 more →",
            "Make it yours.", "A signature colour goes a long way.",
            "Reset to Original", "Choose your layout.",
            "Same story. Four very different ways to tell it.",
            "Fine-tune the details.", "Colour Theme", "Project Screenshots",
            "STEPS 4–5 · THE FINAL LOOK", "THE MOMENT OF TRUTH.",
            "Your next introduction, looking considerably better.",
            "Only what matters.", "Clean by design.", "Ready to go places.",
            "Your story deserves the spotlight. Not placeholder content.",
            "Build Yours →", "Take the full tour.",
            "THE FINISHING TOUCH. THE FREEDOM TO TAKE IT ANYWHERE.",
            "Your portfolio is ready. Your next move is yours.",
            "Preview Portfolio", "Download Your Portfolio", "Save Theme",
            "View Full Portfolio", "Start a New Portfolio", "Start over",
            "Copy Portfolio HTML", "Print", "Show what matters.",
            "YOUR PROJECTS HAVE NOTHING TO HIDE.",
            "Screenshots speak louder than descriptions.",
            "Add a Screenshot", "Auto-generated project visual is live",
            "NOT JUST ANOTHER PRETTY WEBSITE.",
            "Serious functionality. Seriously good design.",
            "Your Style, Your Signature.", "Your Story, Without the Clutter.",
            "Let Your Work Do the Talking.", "Looks Good. Everywhere.",
            "Yours to Take Anywhere.", "Real Experience. Zero Fiction.",
            "THE QUESTIONS YOU WERE PROBABLY ABOUT TO ASK.",
            "A few things worth knowing.",
            "No mystery. No fine print surprises. Just straight answers.",
            "Is my resume stored anywhere?",
            "What file types and sizes are supported?",
            "Will the generator invent skills, projects or achievements?",
            "What can I do with my downloaded portfolio?",
            "What if something is extracted incorrectly?",
            "Can I change the theme after generating?",
            "YOUR NEXT MOVE DESERVES A BETTER INTRODUCTION.",
            "You've done the work. Now make it impossible to overlook.",
            "Go on. Give your work its own spotlight.",
            "Let's Build Your Portfolio →",
            "A better way to put your work out there.",
            "Built with intention. Designed with personality. "
            "Made to make an impression.",
            "Work2Hire Full Stack Technical Assessment",
        ):
            self.assertIn(needle, INDEX, needle)

    def test_old_copy_gone(self):
        for banned in (
            "Your resume is the source. <span",
            "Less resume. More presence.",
            "Your work speaks. Now give it a stage.",
            "Good design looks good on everyone.",
            "Find your vibe",
            "THREE STEPS. THAT'S IT.",
            "MORE THAN A PRETTY PAGE.",
            "Everything you need. Nothing you don't.",
            "THE QUICK ANSWERS",
            "Looking good,",
            "Start with the document that defines your experience.",
            "Make it personal.",
            "Fine-tune your look.",
            "Take a closer look.",
            "Give Your Projects a Visual Upgrade",
            "Show the work, not just the words.",
            "No screenshot yet",
            "READY FOR YOUR NEXT MOVE?",
            "20 featured of 30 themes",
        ):
            self.assertNotIn(banned, INDEX, banned)

    def test_function_preserved_and_templates_identical(self):
        self.assertEqual(INDEX, TEMPLATE)
        self.assertEqual(INDEX.count('id="studioGrid"'), 1)
        self.assertEqual(INDEX.count("<h1>"), 1)
        for marker in ('id="generate"', 'id="sampleDemo"', 'id="download"',
                       'id="exploreMore"', "Creating…",
                       "setTheme('cream-gold')",
                       "setLayout('modern')"):
            self.assertIn(marker, INDEX, marker)
        for banned in ("processModal", "progressWrap", "genSkeleton"):
            self.assertNotIn(banned, INDEX)


if __name__ == "__main__":
    unittest.main()
