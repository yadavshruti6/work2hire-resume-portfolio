import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "api"))
from github_enrich import repo_urls, readme_images, live_demo, enrich
from generate import _photo_data_uri, UploadError
from portfolio import render_portfolio

PNG = b"\x89PNG\r\n\x1a\n" + b"x" * 5000
JPG = b"\xff\xd8\xff" + b"x" * 5000

class Photo(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(_photo_data_uri("a.jpg", JPG).startswith("data:image/jpeg"))
        self.assertTrue(_photo_data_uri("a.png", PNG).startswith("data:image/png"))
    def test_invalid_and_oversize(self):
        with self.assertRaises(UploadError): _photo_data_uri("a.jpg", b"not an image")
        with self.assertRaises(UploadError): _photo_data_uri("a.jpg", JPG + b"x" * 2_000_000)
    def test_empty_is_skip(self):
        self.assertEqual(_photo_data_uri("", b""), "")

class Github(unittest.TestCase):
    def test_repo_urls_dynamic(self):
        links = ["https://github.com/alice/cool-app", "https://github.com/alice",
                 "https://linkedin.com/in/alice", "https://github.com/bob/other.git"]
        self.assertEqual(repo_urls(links),
                         ["https://github.com/alice/cool-app", "https://github.com/bob/other"])
    def test_readme_images_filters_badges(self):
        md = ("![build](https://img.shields.io/badge/x-y-green) "
              "![Screenshot](docs/shot.png) "
              '<img src="https://user-images.githubusercontent.com/1/a.jpg"> '
              "![evil](https://evil.example.com/x.png)")
        imgs = readme_images(md, "alice", "cool-app")
        self.assertEqual(imgs, ["https://raw.githubusercontent.com/alice/cool-app/main/docs/shot.png",
                                "https://user-images.githubusercontent.com/1/a.jpg"])
    def test_live_demo(self):
        self.assertEqual(live_demo("[Live Demo](https://app.example.com/)"),
                         "https://app.example.com/")
    def test_enrich_embeds_and_isolates(self):
        def fake(url, limit):
            if url.endswith("README.md"):
                return b"![Screenshot](s.png)\n[Live](https://demo.example.com)"
            return PNG
        got = enrich(["https://github.com/alice/cool-app"], fetcher=fake)
        self.assertEqual(got[0]["name"], "cool-app")
        self.assertTrue(got[0]["screenshots"][0].startswith("data:image/png"))
        self.assertEqual(got[0]["live"], "https://demo.example.com")
        self.assertEqual(enrich(["https://github.com/alice"], fetcher=fake), [])

class Render(unittest.TestCase):
    def test_photo_and_shots_and_no_photo(self):
        base = {"name": "Alice Ray", "headline": "Dev", "projects": ["Cool App - thing"]}
        html = render_portfolio({**base, "photo": "data:image/jpeg;base64,AA",
                                 "github_projects": [{"repo": "https://github.com/alice/cool-app",
                                                      "name": "cool-app", "live": "",
                                                      "screenshots": ["data:image/png;base64,BB"]}]})
        self.assertIn('class="avatar"', html); self.assertIn('class="shot"', html)
        self.assertNotIn('class="avatar"', render_portfolio(base))

if __name__ == "__main__":
    unittest.main()
