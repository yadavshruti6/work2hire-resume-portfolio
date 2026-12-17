"""Final polish: buttons/links wiring and the latency fixes.

Latency story these tests pin down: the warm server was never slow
(sample ~4 ms, a real 125 KB resume ~40 ms locally). What people felt
was (1) the preview iframe fully reloading on every theme tap,
(2) opt-in GitHub enrichment running its round trips sequentially and
again on every Review-Profile edit, (3) ~108 KB of uncompressed JSON,
and (4) a warm-up ping that didn't import pypdf, so the first upload
paid that import itself.
"""
import gzip
import json
import os
import re
import sys
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "api"))

import github_enrich as gh  # noqa: E402
import generate as gen  # noqa: E402
from portfolio import render_portfolio  # noqa: E402

INDEX = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()


def slow_fetcher(delay=0.25):
    def fetch(url, limit, allow_truncate=False):
        time.sleep(delay)
        if "README" in url:
            if "/main/" not in url:
                raise Exception("no master")
            return b"# x\n![shot](a.png)\n![shot2](b.png)"
        return b"\x89PNG\r\n\x1a\n" + b"0" * 5000
    return fetch


class EnrichmentIsParallel(unittest.TestCase):
    def test_six_repos_do_not_cost_the_sum_of_round_trips(self):
        links = [f"https://github.com/u/repo{i}" for i in range(6)]
        started = time.perf_counter()
        got = gh.enrich(links, fetcher=slow_fetcher(0.25))
        elapsed = time.perf_counter() - started
        # Sequentially this is 18 fetches x 0.25 s = 4.5 s. Parallel
        # READMEs then parallel screenshots is about two rounds.
        self.assertLess(elapsed, 2.0)
        self.assertEqual([g["name"] for g in got],
                         [f"repo{i}" for i in range(6)])
        self.assertEqual(sum(len(g["screenshots"]) for g in got), 12)

    def test_order_and_budget_survive_parallelism(self):
        def fetch(url, limit, allow_truncate=False):
            if "README" in url:
                return b"![s](a.png)\n![s](b.png)" if "/main/" in url else b""
            return b"\x89PNG\r\n\x1a\n" + b"x" * 700_000
        got = gh.enrich([f"https://github.com/u/r{i}" for i in range(6)],
                        fetcher=fetch)
        used = sum(len(s) for g in got for s in g["screenshots"])
        self.assertLessEqual(used, gh.TOTAL_EMBED_BUDGET)
        # Round 0 first: no repo gets a second shot while an earlier
        # repo in the list has none, even though fetches raced.
        counts = [len(g["screenshots"]) for g in got]
        self.assertEqual(counts, sorted(counts, reverse=True))

    def test_one_slow_or_broken_repo_never_blocks_the_others(self):
        def fetch(url, limit, allow_truncate=False):
            if "broken" in url:
                raise Exception("boom")
            if "README" in url:
                return b"![s](a.png)" if "/main/" in url else b""
            return b"\x89PNG\r\n\x1a\n" + b"0" * 5000
        got = gh.enrich(["https://github.com/u/broken",
                         "https://github.com/u/fine"], fetcher=fetch)
        self.assertEqual(len(got[0]["screenshots"]), 0)
        self.assertEqual(len(got[1]["screenshots"]), 1)

    def test_fetch_timeout_is_capped(self):
        import inspect
        self.assertEqual(inspect.signature(gh._fetch).parameters["timeout"].default, 2.5)

    def test_warm_cache_serves_review_edits(self):
        # Default-fetcher results are cached per exact link list, so a
        # Review-Profile re-render doesn't re-fetch GitHub. Injected
        # fetchers (tests) are never cached.
        gh._CACHE.clear()
        calls = []

        def fake_default(url, limit, allow_truncate=False):
            calls.append(url)
            if "README" in url:
                return b"![s](a.png)" if "/main/" in url else b""
            return b"\x89PNG\r\n\x1a\n" + b"0" * 5000

        original = gh._fetch
        gh._fetch = fake_default
        try:
            # enrich's default argument still points at the original
            # function object, so pass it explicitly via __defaults__.
            gh.enrich.__defaults__ = ("", fake_default)
            first = gh.enrich(["https://github.com/u/cached"])
            n = len(calls)
            second = gh.enrich(["https://github.com/u/cached"])
            self.assertEqual(len(calls), n)  # no new network work
            self.assertEqual(first, second)
            second[0]["screenshots"].append("mutated")
            self.assertNotIn("mutated",
                             gh.enrich(["https://github.com/u/cached"])[0]["screenshots"])
        finally:
            gh._fetch = original
            gh.enrich.__defaults__ = ("", original)
            gh._CACHE.clear()


class PayloadAndWarmup(unittest.TestCase):
    def test_large_json_gzips_to_about_a_quarter(self):
        obj = {"portfolio_html": render_portfolio({"name": "A B", "skills": ["React"]})}
        plain, enc = gen.encode_json(obj, "")
        self.assertIsNone(enc)
        packed, enc = gen.encode_json(obj, "gzip, deflate, br")
        self.assertEqual(enc, "gzip")
        self.assertLess(len(packed), len(plain) * 0.4)
        self.assertEqual(json.loads(gzip.decompress(packed)), obj)

    def test_small_json_is_left_alone(self):
        data, enc = gen.encode_json({"status": "ok"}, "gzip")
        self.assertIsNone(enc)
        self.assertEqual(json.loads(data), {"status": "ok"})

    def test_warm_ping_imports_pypdf(self):
        gen.warm_runtime()
        self.assertIn("pypdf", sys.modules)
        src = open(os.path.join(ROOT, "api", "generate.py")).read()
        self.assertIn("warm_runtime()  # the idle warm-up ping", src)

    def test_render_function_answers_warm_ping(self):
        src = open(os.path.join(ROOT, "api", "render.py")).read()
        self.assertIn("def do_GET", src)  # was a bare 501 before
        self.assertIn("warmRender()", INDEX)

    def test_rewarm_after_idle_minute(self):
        self.assertIn("Date.now()-apiWarmedAt<60000", INDEX)


class PreviewPatching(unittest.TestCase):
    def test_attribute_changes_patch_instead_of_reloading(self):
        for marker in ("patchPreviewChoice()", "patchPreviewMode(previewLight)",
                       "patchPreviewCustom(css)"):
            self.assertIn(marker, INDEX)
        # Every patch keeps the srcdoc reload as its fallback.
        self.assertGreaterEqual(INDEX.count("setPreview();"), 4)

    def test_new_portfolio_always_reloads_the_frame(self):
        # Without this, a second generation would patch the old
        # document's attributes and keep showing the previous person.
        self.assertEqual(INDEX.count("portfolio=data.portfolio_html;previewPending=true;"), 2)
        self.assertIn("if(previewPending||!portfolio)return null;", INDEX)

    def test_iframe_controls_sync_back_to_download(self):
        self.assertIn("bindPreviewControls()", INDEX)
        self.assertIn("setTheme(t.value)", INDEX)
        self.assertIn("setLayout(l.value)", INDEX)

    def test_review_edit_keeps_chosen_light_dark(self):
        self.assertIn("renderProjImgPanel();syncPreviewMode(previewLight);applyCustom();",
                      INDEX)

    def test_review_apply_cannot_double_fire(self):
        self.assertIn("$('rvApply').disabled)return;", INDEX)
        self.assertIn("finally{$('rvApply').disabled=false;}", INDEX)

    def test_invalid_photo_clears_stale_preview(self):
        self.assertIn("const dropPhoto=msg=>", INDEX)


class LinksAndButtons(unittest.TestCase):
    def test_every_landing_anchor_exists(self):
        ids = set(re.findall(r'\bid="([^"]+)"', INDEX))
        for href in re.findall(r'<a[^>]+href="(#[^"]+)"', INDEX):
            self.assertIn(href[1:], ids, href)

    def test_no_dead_or_placeholder_links(self):
        self.assertNotIn('href="#"', INDEX)
        self.assertNotIn("javascript:", INDEX)
        for tag in re.findall(r'<a[^>]+href="https?://[^>]*>', INDEX):
            self.assertIn('target="_blank"', tag)
            self.assertIn("noopener", tag)

    def test_every_button_has_a_handler(self):
        buttons = set(re.findall(r'<button[^>]+id="([^"]+)"', INDEX))
        for bid in buttons:
            wired = (f"$('{bid}').onclick" in INDEX
                     or f"$('{bid}').addEventListener" in INDEX
                     or bid in ("backTop", "photoremove"))  # backTop.onclick / dynamic
            self.assertTrue(wired, bid)
        self.assertIn("backTop.onclick", INDEX)
        self.assertIn("$('photoremove').onclick", INDEX)

    def test_generated_anchors_and_external_links(self):
        for profile in ({},
                        {"name": "Only Name"},
                        {"name": "A B", "email": "a@b.com",
                         "links": ["github.com/x/y", "https://example.com",
                                   "javascript:alert(1)"],
                         "skills": ["React"],
                         "projects": [{"title": "P", "details": ["d"]}]}):
            html = render_portfolio(profile)
            ids = set(re.findall(r'\bid="([^"]+)"', html))
            for href in re.findall(r'<a[^>]+href="(#[^"]+)"', html):
                self.assertIn(href[1:], ids, href)
            self.assertNotIn("javascript:", html)
            for tag in re.findall(r'<a[^>]+href="https?://[^>]*>', html):
                self.assertIn('target="_blank"', tag)
                self.assertIn("noopener", tag)

    def test_templates_copy_is_identical(self):
        other = open(os.path.join(ROOT, "templates", "index.html"),
                     encoding="utf-8").read()
        self.assertEqual(INDEX, other)


if __name__ == "__main__":
    unittest.main()
