"""Dynamic GitHub project enrichment.

Only repositories linked in the uploaded resume (or explicitly given by
the user) are read. README screenshots are embedded as data URIs so the
downloaded standalone HTML keeps them. Nothing is hardcoded per user;
any failure degrades gracefully to the plain portfolio.
"""
import base64
import copy
import re
import time
from concurrent.futures import ThreadPoolExecutor
import urllib.request
from urllib.parse import urljoin, urlparse

REPO_RE = re.compile(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", re.I)
IMG_MD = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)[^)]*\)")
IMG_HTML = re.compile(r'<img[^>]+src=["\']([^"\']+)["\'][^>]*>', re.I)
BADGE = re.compile(r"badge|shield|shields\.io|img\.shields|codecov|travis|circleci|actions/workflows|/workflows/|logo|icon|avatar|contrib", re.I)
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp")
ALLOWED_IMG_HOSTS = ("raw.githubusercontent.com", "user-images.githubusercontent.com",
                     "github.com", "camo.githubusercontent.com", "private-user-images.githubusercontent.com")
MAX_REPOS, MAX_SHOTS, MAX_IMG = 6, 2, 1500 * 1024  # full image, never truncated
# Total budget for embedded (base64) screenshots across all repos, so the
# standalone HTML stays a sane size. First screenshot per repo wins.
TOTAL_EMBED_BUDGET = int(1.5 * 1024 * 1024)


def repo_urls(links, extra=""):
    """Repo URLs from resume links (+ optional user-supplied URL).

    A bare profile URL (github.com/user) is not a repo and is skipped:
    we never guess which of a person's repos belong in the portfolio.
    """
    out = []
    for link in list(links or []) + ([extra] if extra else []):
        m = REPO_RE.search(link or "")
        if not m:
            continue
        owner, repo = m.group(1), m.group(2).removesuffix(".git").rstrip(".")
        if owner.lower() in ("orgs", "topics", "features", "sponsors") or not repo:
            continue
        url = f"https://github.com/{owner}/{repo}"
        if url not in out:
            out.append(url)
    return out[:MAX_REPOS]


class _GuardedRedirect(urllib.request.HTTPRedirectHandler):
    """Follow redirects only to https GitHub image hosts (SSRF guard)."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urlparse(newurl)
        if parsed.scheme != "https" or (parsed.hostname or "") not in ALLOWED_IMG_HOSTS:
            raise ValueError("redirect to non-GitHub host refused")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_GuardedRedirect)


def _fetch(url, limit, timeout=2.5, allow_truncate=False):
    parsed = urlparse(url)
    if parsed.scheme != "https" or (parsed.hostname or "") not in ALLOWED_IMG_HOSTS:
        raise ValueError("only https GitHub hosts are fetched")
    req = urllib.request.Request(url, headers={"User-Agent": "Resume2Portfolio/1.0"})
    with _OPENER.open(req, timeout=timeout) as r:
        data = r.read(limit + 1)
    if len(data) > limit and not allow_truncate:
        # Never embed a silently truncated (corrupt) screenshot.
        raise ValueError("response larger than limit")
    return data[:limit]


def _call_fetcher(fetcher, url, limit, allow_truncate=False):
    try:
        return fetcher(url, limit, allow_truncate=allow_truncate)
    except TypeError:
        return fetcher(url, limit)


def readme_images(markdown, owner, repo, branch="main"):
    """Screenshot URLs from README markdown (badges/icons filtered)."""
    base = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/"
    found = []
    for alt, src in IMG_MD.findall(markdown):
        found.append((alt, src))
    for src in IMG_HTML.findall(markdown):
        found.append(("", src))
    urls = []
    for alt, src in found:
        src = src.strip().strip("<>")
        if BADGE.search(src) or BADGE.search(alt or ""):
            continue
        if src.startswith("github.com") or src.startswith("www.github.com"):
            src = "https://" + src
        # github.com/.../blob/... image links -> raw content
        src = re.sub(r"https://github\.com/([^/]+/[^/]+)/blob/",
                     r"https://raw.githubusercontent.com/\1/", src)
        url = urljoin(base, src)
        host = urlparse(url).hostname or ""
        if host not in ALLOWED_IMG_HOSTS:  # SSRF guard: GitHub hosts only
            continue
        if not urlparse(url).path.lower().endswith(IMG_EXT):
            continue
        if url not in urls:
            urls.append(url)
    return urls[:MAX_SHOTS]


def live_demo(markdown):
    m = re.search(r"\[(?:[^\]]*(?:live|demo|deployed|try it)[^\]]*)\]\((https?://[^)\s]+)\)",
                  markdown, re.I)
    if m and "github.com" not in m.group(1):
        return m.group(1).rstrip(".,")
    return ""


# Warm-instance cache (default fetcher only): Review-Profile edits
# re-run enrichment so screenshots survive, and without this every
# edit paid the full GitHub round trips again. Keyed by the exact repo
# list, 10-minute TTL, tiny cap. Serverless instances are ephemeral,
# so this is a latency cache, never storage of user data.
_CACHE, _CACHE_TTL, _CACHE_MAX = {}, 600, 8


def enrich(links, extra="", fetcher=_fetch):
    """Return [{repo, name, screenshots:[data-uri], live}] for resume repos.

    Network work runs in parallel (READMEs together, then screenshots
    together): sequentially, six repos cost the sum of up to 24 round
    trips, which was seconds of pure waiting. Results are assembled in
    the original repo/round order, so the embed budget still gives
    every repo its first screenshot before any repo gets a second.
    """
    urls = repo_urls(links, extra)
    if not urls:
        return []
    cache_key = (tuple(urls), tuple(links or ())) if fetcher is _fetch else None
    if cache_key and cache_key in _CACHE:
        stamp, cached = _CACHE[cache_key]
        if time.monotonic() - stamp < _CACHE_TTL:
            return copy.deepcopy(cached)
    # A live-demo link often sits right after its repo link in the resume.
    paired_live = {}
    seq = list(links or [])
    for i, link in enumerate(seq[:-1]):
        if REPO_RE.search(link or ""):
            nxt = seq[i + 1] or ""
            if nxt.startswith("http") and not re.search(
                    r"github|linkedin|drive\.google|leetcode", nxt, re.I):
                paired_live[link.rstrip("/")] = nxt

    def readme(url):
        owner, repo = REPO_RE.search(url).groups()
        item = {"repo": url, "name": repo, "screenshots": [], "live": ""}
        images = []
        for branch in ("main", "master"):
            try:
                md = _call_fetcher(
                    fetcher,
                    f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/README.md",
                    512 * 1024, allow_truncate=True).decode("utf-8", "ignore")
            except Exception:
                continue
            if not md:
                continue
            item["live"] = live_demo(md)
            images = readme_images(md, owner, repo, branch)
            break
        if not item["live"]:
            item["live"] = paired_live.get(url, "")
        return item, images

    with ThreadPoolExecutor(max_workers=min(6, len(urls))) as pool:
        pending = list(pool.map(readme, urls))
    projects = [item for item, _ in pending]
    # Fetch every candidate screenshot at once; budget below stays ordered.
    wanted = [(n, img) for n, (_, images) in enumerate(pending)
              for img in images[:MAX_SHOTS]]

    def grab(entry):
        _, img = entry
        try:
            return _call_fetcher(fetcher, img, MAX_IMG)
        except Exception:
            return None

    fetched = {}
    if wanted:
        with ThreadPoolExecutor(max_workers=min(8, len(wanted))) as pool:
            for (n, img), data in zip(wanted, pool.map(grab, wanted)):
                fetched[(n, img)] = data
    # Embed within a total budget; round 0 gives every repo its first
    # screenshot before any repo gets a second.
    used = 0
    for round_no in range(MAX_SHOTS):
        for n, (item, images) in enumerate(pending):
            if round_no >= len(images) or used >= TOTAL_EMBED_BUDGET:
                continue
            data = fetched.get((n, images[round_no]))
            if not data:
                continue
            mime = ("image/png" if data[:8] == b"\x89PNG\r\n\x1a\n" else
                    "image/jpeg" if data[:3] == b"\xff\xd8\xff" else
                    "image/webp" if data[:4] == b"RIFF" and data[8:12] == b"WEBP" else "")
            if not mime or len(data) <= 3000:  # skip tiny icons/spacers
                continue
            uri = f"data:{mime};base64," + base64.b64encode(data).decode()
            if used + len(uri) > TOTAL_EMBED_BUDGET:
                continue  # a later, smaller image may still fit
            item["screenshots"].append(uri)
            used += len(uri)
    if cache_key:
        if len(_CACHE) >= _CACHE_MAX:
            _CACHE.pop(next(iter(_CACHE)))
        _CACHE[cache_key] = (time.monotonic(), copy.deepcopy(projects))
    return projects
