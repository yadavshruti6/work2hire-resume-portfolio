"""Long project titles with a tech stack must start a new card.

Found from a real test resume on 17 Dec 2026: an 80-character
"Name — tech, tech, tech" title tripped the >=75-char details rule,
so the whole project was swallowed by the previous one and its
GitHub repo rendered as an empty card with only a button.
"""
import sys
import pathlib
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import parser  # noqa: E402

TEXT = """Asha Rao
asha@example.com
Projects
Hiring Portal — Java, Spring Boot, Kafka, PostgreSQL, Docker
• Built microservices with a gateway and service discovery.
• Secured the REST endpoints with JWT and role based access.
MealRoute — Java 21, Spring Boot, Spring AI, Gemini, React, MySQL, Kafka, Redis
• Built a full-stack food delivery platform for three user types.
• Added conversational restaurant discovery with Spring Security.
ChatApp — Kotlin, Firebase, Firestore
A longer description paragraph that ends properly and belongs to ChatApp as detail text.
• Delivered real-time messaging with offline sync.
"""


class LongProjectTitle(unittest.TestCase):
    def test_long_tech_title_starts_new_project(self):
        p = parser.parse_resume_text(TEXT)
        titles = [e["title"] for e in p["projects"]]
        self.assertEqual(len(titles), 3, titles)
        self.assertTrue(titles[1].startswith("MealRoute"))
        self.assertEqual(len(p["projects"][1]["details"]), 2)
        self.assertIn("food delivery", p["projects"][1]["details"][0])
        # previous project keeps only its own bullets
        self.assertEqual(len(p["projects"][0]["details"]), 2)

    def test_description_paragraph_still_detail(self):
        p = parser.parse_resume_text(TEXT)
        chat = p["projects"][2]
        # Shown on the ChatApp card (as its subtitle), not a new card
        self.assertIn("description paragraph", chat["subtitle"] + " ".join(chat["details"]))


if __name__ == "__main__":
    unittest.main()
