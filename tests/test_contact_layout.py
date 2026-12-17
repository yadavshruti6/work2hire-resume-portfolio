import re
import unittest

from portfolio import render_portfolio

PROFILE = {
    "name": "Sample Candidate",
    "headline": "Full Stack Developer",
    "email": "candidate@example.com",
    "phone": "+91 9999999999",
    "location": "Kota, India",
    "links": [
        "https://github.com/yadavshruti6",
        "https://www.linkedin.com/in/shruti-yadav-57108a2a3/",
    ],
    "skills": ["React"],
}


class ContactIconsOnlyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = render_portfolio(PROFILE)
        cls.contact = re.search(
            r'<section id="contact".*?</section>', cls.html, re.S
        ).group(0)

    def test_no_raw_template_code_anywhere(self):
        for raw in ("_icon(", "{_icon", "{_brand_icon", 'cr-ic")}', "cr-label"):
            self.assertNotIn(raw, self.html)

    def test_icons_only_no_visible_labels_or_urls(self):
        self.assertIn('class="contact-icons"', self.contact)
        self.assertNotIn("cr-label", self.contact)
        self.assertNotIn("cr-value", self.contact)
        visible = re.sub(r"<[^>]+>", " ", self.contact)
        self.assertNotIn("candidate@example.com", visible)
        self.assertNotIn("github.com/yadavshruti6", visible)
        self.assertNotIn("+91 9999999999", visible)
        # email, copy, phone, GitHub, LinkedIn, location = 6 icon items
        self.assertEqual(len(re.findall(r'class="contact-icon[" ]', self.contact)), 6)

    def test_every_icon_clickable_with_label_and_tooltip(self):
        self.assertIn(
            '<a class="contact-icon" href="mailto:candidate@example.com" '
            'aria-label="Email candidate@example.com" title="Email">',
            self.contact,
        )
        self.assertIn(
            '<a class="contact-icon" href="tel:+919999999999" '
            'aria-label="Call +91 9999999999" title="Phone">',
            self.contact,
        )
        self.assertIn('aria-label="Location: Kota, India"', self.contact)
        self.assertIn(".contact-icon{width:54px;height:54px", self.html)
        self.assertIn(".contact-icon:focus-visible", self.html)
        self.assertIn("@media(max-width:560px)", self.html)

    def test_copy_email_button_with_feedback(self):
        self.assertEqual(self.contact.count('id="copyEmail"'), 1)
        self.assertIn('data-email="candidate@example.com"', self.contact)
        self.assertIn('id="copyEmailStatus"', self.contact)
        self.assertIn('aria-live="polite"', self.contact)
        self.assertIn("navigator.clipboard.writeText", self.html)
        self.assertIn("document.execCommand('copy')", self.html)
        self.assertIn("Email address copied", self.html)
        self.assertNotIn("ce.textContent='Copied!'", self.html)

    def test_brand_links_clickable_with_icons(self):
        self.assertIn('href="https://github.com/yadavshruti6"', self.contact)
        self.assertIn(
            'href="https://www.linkedin.com/in/shruti-yadav-57108a2a3/"',
            self.contact,
        )
        self.assertIn('aria-label="Open GitHub profile" title="GitHub"', self.contact)
        self.assertIn('aria-label="Open LinkedIn profile" title="LinkedIn"', self.contact)
        self.assertGreaterEqual(self.contact.count('target="_blank"'), 2)
        self.assertIn('rel="noopener noreferrer"', self.contact)
        self.assertNotIn('href="mailto:candidate@example.com" target=', self.contact)
        self.assertNotIn('href="tel:+919999999999" target=', self.contact)


if __name__ == "__main__":
    unittest.main()
