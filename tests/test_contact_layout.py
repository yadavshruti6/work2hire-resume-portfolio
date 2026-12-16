import re
import unittest

from portfolio import render_portfolio

PROFILE = {
    "name": "Shruti Yadav",
    "headline": "Full Stack Developer",
    "email": "shrutiyadav7533@gmail.com",
    "phone": "+91 9555579927",
    "location": "Kota, India",
    "links": [
        "https://github.com/yadavshruti6",
        "https://www.linkedin.com/in/shruti-yadav-57108a2a3/",
    ],
    "skills": ["React"],
}


class ContactLayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = render_portfolio(PROFILE)
        cls.contact = re.search(
            r'<section id="contact".*?</section>', cls.html, re.S
        ).group(0)

    def test_no_raw_template_code_anywhere(self):
        for raw in ("_icon(", "{_icon", "{_brand_icon", "cr-ic\")}"):
            self.assertNotIn(raw, self.html)

    def test_label_and_value_are_separate_elements(self):
        self.assertIn(
            '<span class="cr-label">Email</span>'
            '<a class="cr-value" href="mailto:shrutiyadav7533@gmail.com">'
            "shrutiyadav7533@gmail.com</a>",
            self.contact,
        )
        self.assertIn(
            '<span class="cr-label">Phone</span>'
            '<a class="cr-value" href="tel:+919555579927">+91 9555579927</a>',
            self.contact,
        )
        self.assertNotIn("Emailshrutiyadav", self.contact)
        self.assertNotIn("Phone+91", self.contact)

    def test_icon_container_and_stacked_text_css(self):
        self.assertEqual(self.contact.count('class="cr-icon"'), 5)
        self.assertIn(".cr-text{display:flex;flex-direction:column", self.html)
        self.assertIn(".cr-label{display:block", self.html)
        self.assertIn(".cr-value{display:block", self.html)
        self.assertIn("@media(max-width:560px)", self.html)

    def test_copy_email_button_with_feedback(self):
        self.assertEqual(self.contact.count('id="copyEmail"'), 1)
        self.assertIn('data-email="shrutiyadav7533@gmail.com"', self.contact)
        self.assertIn('id="copyEmailStatus"', self.contact)
        self.assertIn('aria-live="polite"', self.contact)
        self.assertIn("navigator.clipboard.writeText", self.html)
        self.assertIn("document.execCommand('copy')", self.html)
        self.assertIn("Email address copied", self.html)

    def test_brand_links_clickable_with_icons(self):
        self.assertIn('href="https://github.com/yadavshruti6"', self.contact)
        self.assertIn(
            'href="https://www.linkedin.com/in/shruti-yadav-57108a2a3/"',
            self.contact,
        )
        self.assertIn(">GitHub &middot; github.com/yadavshruti6 &#8599;</a>", self.contact)
        self.assertIn(">Connect &middot; linkedin.com/in/shruti-yadav-57108a2a3 &#8599;</a>", self.contact)
        self.assertGreaterEqual(self.contact.count('target="_blank"'), 2)
        self.assertIn('rel="noopener noreferrer"', self.contact)


if __name__ == "__main__":
    unittest.main()
