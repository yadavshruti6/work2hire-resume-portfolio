"""Structured profile -> premium standalone portfolio HTML.

Fully dynamic: every word comes from the uploaded resume. One entry =
one card. Missing sections are omitted, nothing is invented.
Theme system: 30 themes led by the two signature looks — Cream Gold
(warm cream/ivory, beige/taupe + soft gold-brown, serif, arch shapes; the default)
and Midnight Gold (black + champagne gold, serif, arch photo frame, gold
buttons) — plus the retained colour combinations. Layouts:
Modern, Minimal, Bento, Editorial. Switching is instant (CSS vars),
no re-processing. Light/Dark included.
"""
import json
import re
from html import escape

# name -> (bg, panel, text, muted, accent, accent2, accent3, light_bg, light_text)
THEMES = {
    "charcoal-orange": ("#171717", "#242424", "#FFF3E0", "#d8c4ae", "#F97316", "#FDBA74", "#FED7AA"),
    "royal-blue-white": ("#0B1F3A", "#122c52", "#DCE6F2", "#a9c0da", "#55B7E8", "#7db1ff", "#DCE6F2"),
    "deep-purple-lavender": ("#2c2145", "#3a2d5c", "#FFFFFF", "#DCD3F0", "#B8A9E0", "#DCD3F0", "#9B8BC5"),
    "emerald-forest": ("#082B22", "#0d3d30", "#F4EFE2", "#c8d8c8", "#D6C18A", "#3fae8a", "#F4EFE2"),
    "cream-gold": ("#1d150e", "#2a2016", "#faf3e3", "#d8c9a8", "#e0bd85", "#d9c9a3", "#c6a15b"),
    "midnight-gold": ("#0B0B0B", "#171410", "#F5E6C8", "#d8c9a8", "#D4AF37", "#F5E6C8", "#B08A45"),
    "blue": ("#142B62", "#1d3a7d", "#E9EEFF", "#b9c8f0", "#7DADFF", "#a9c4ff", "#E9EEFF"),
    "indigo": ("#20213D", "#2c2d52", "#DADCF0", "#b4b8d8", "#A9B8D8", "#9a9bd0", "#DADCF0"),
    "midnight-cyan": ("#031824", "#082a3a", "#E0FFFA", "#9fd8d4", "#00D6C9", "#7CFFCB", "#5eead4"),
    "deep-space": ("#080B20", "#12163a", "#EEF0FF", "#aab4e0", "#00C8FF", "#8b7cff", "#B8B0FF"),
    "cosmic-violet": ("#170F2E", "#241845", "#F3EFFF", "#c4b8e8", "#00F5D4", "#B78BFF", "#D8B4FE"),
    "royal-burgundy": ("#3B101C", "#4d1826", "#F7E8E0", "#e0c0b4", "#D5A66F", "#e8a9b4", "#E8CFC4"),
    "dusty-rose": ("#2e1f24", "#3f2a30", "#FAF3F1", "#dcc0c4", "#D2919C", "#E8C9C5", "#d8a7ab"),
    "olive": ("#23281a", "#30371f", "#F6F0DF", "#cfc9a8", "#D7C69A", "#a8b07a", "#9aa06a"),
    "ivory-champagne": ("#171411", "#241e18", "#FFF7EA", "#d8c9b4", "#C6A477", "#F3E7D3", "#e0c9a3"),
    "midnight-mocha": ("#121110", "#1e1a17", "#F5EDE4", "#D5BBA5", "#D5BBA5", "#b08a6a", "#F5EDE4"),
    "terracotta": ("#2e1a12", "#40241a", "#F7E9DD", "#e0bfa8", "#D9A58D", "#e08a6a", "#F0C8ae"),
    "teal-navy": ("#082D35", "#0d3f4a", "#C8E6E8", "#9fc8cc", "#44D6C5", "#7fe0d4", "#C8E6E8"),
    "neon-purple": ("#160B2B", "#221243", "#F3E8FF", "#cdb8e8", "#C084FC", "#D8B4FE", "#F472B6"),
    "coral": ("#0d2b30", "#143a40", "#F8F4EF", "#bcd8d4", "#FF766B", "#2fb3c0", "#F3C7AE"),
    "midnight-silver": ("#101820", "#1a242f", "#E5E9EF", "#b8c4d0", "#AAB7C4", "#E5E9EF", "#7d93a8"),
    "bronze": ("#211711", "#2f2018", "#F4E8D8", "#d8bfa4", "#d99a68", "#E6C7A8", "#c98a5a"),
    "powder-blue": ("#122a3a", "#1a3a4f", "#F1F7FA", "#b8d4e2", "#8BB8D0", "#C7DFEA", "#a8cfe0"),
    "slate-cyan": ("#17212B", "#22303d", "#D9E3EA", "#aebfcc", "#25C6DA", "#8fd8e8", "#D9E3EA"),
    "graphite": ("#20272A", "#2b3438", "#D5E2D5", "#b4c4b4", "#A6D17B", "#8fb598", "#D5E2D5"),
    "cyberpunk": ("#100C24", "#1a1538", "#F0FDFA", "#a8c8d8", "#00F5D4", "#FF2E93", "#F9F871"),
    "mustard": ("#17291F", "#21382a", "#F7F0D8", "#c8d0ae", "#D4A72C", "#E8D9A9", "#9ab87f"),
    "arctic": ("#102a3d", "#173D59", "#EAF5FA", "#b8d4e2", "#B8DFEF", "#5aa7c9", "#EAF5FA"),
    "neon-lime": ("#101810", "#1a2618", "#F2FFE0", "#b8d8a8", "#A3FF12", "#E3FF9B", "#7ee83a"),
    "digital-red": ("#15151B", "#22222c", "#FFF0EC", "#d8b8b0", "#FF8A7A", "#FFB4A2", "#ff6b78"),
}
THEME_LABELS = {
    "cream-gold": "Cream Gold",
    "midnight-gold": "Midnight Gold",
    "ivory-champagne": "Warm Editorial",
    "royal-burgundy": "Royal Burgundy",
    "emerald-forest": "Forest Green × Mint",
    "midnight-silver": "Midnight Silver",
    "bronze": "Bronze",
    "dusty-rose": "Dusty Rose",
    "deep-purple-lavender": "Lavender × Purple",
    "midnight-mocha": "Midnight Mocha – Ice Cream Edition",
    "powder-blue": "Powder Blue",
    "olive": "Olive",
    "royal-blue-white": "Blue × White",
    "slate-cyan": "Slate Cyan",
    "graphite": "Graphite",
    "blue": "Cobalt Glass",
    "indigo": "Indigo",
    "teal-navy": "Teal Navy",
    "neon-purple": "Neon Purple",
    "cyberpunk": "Cyberpunk",
    "terracotta": "Terracotta",
    "charcoal-orange": "Black × Orange",
    "mustard": "Mustard",
    "coral": "Coral",
    "midnight-cyan": "Cyber Tech",
    "deep-space": "Deep Space",
    "arctic": "Arctic",
    "neon-lime": "Neon Lime",
    "cosmic-violet": "Iridescent Glow",
    "digital-red": "Digital Red",
}

# Per-theme hero visual motif (pure inline SVG shapes, no external images).
# 30 palette themes; signature themes are palette entries renamed/merged.
THEME_MOTIFS = {
    "cream-gold": "archcream",
    "midnight-gold": "archgold",
    "ivory-champagne": "sandstone",
    "royal-burgundy": "floral",
    "emerald-forest": "leaves",
    "midnight-silver": "mountain",
    "bronze": "rings",
    "dusty-rose": "circle",
    "deep-purple-lavender": "blob",
    "midnight-mocha": "arch",
    "powder-blue": "circle",
    "olive": "leaves",
    "royal-blue-white": "arch",
    "slate-cyan": "mountain",
    "graphite": "circuit",
    "blue": "glass",
    "indigo": "geometric",
    "teal-navy": "leaves",
    "neon-purple": "blob",
    "cyberpunk": "circuit",
    "terracotta": "sandstone",
    "charcoal-orange": "solar",
    "mustard": "solar",
    "coral": "circle",
    "midnight-cyan": "circuit",
    "deep-space": "aurora",
    "arctic": "geometric",
    "neon-lime": "circuit",
    "cosmic-violet": "bubbles",
    "digital-red": "geometric",
}

def _motif_svg(kind):
    """Original decorative hero motif per theme family (aria-hidden)."""
    shapes = {
      "rings": '<circle cx="330" cy="190" r="150" class="m-fill2"/><circle cx="330" cy="190" r="112" class="m-fill1"/><circle cx="330" cy="190" r="74" class="m-fill3"/><path d="M60 360a270 270 0 0 1 420-120" class="m-stroke"/>',
      "arch": '<path d="M190 430V210a140 140 0 0 1 280 0v220Z" class="m-fill2"/><path d="M240 430V225a90 90 0 0 1 180 0v205Z" class="m-fill1"/><circle cx="470" cy="90" r="34" class="m-fill3"/>',
      "blob": '<path d="M330 40c95 0 165 70 165 160s-60 175-155 190-190-55-205-145S235 40 330 40Z" class="m-fill2"/><path d="M355 95c62 0 108 46 108 104s-42 112-102 122-124-36-133-94 65-132 127-132Z" class="m-fill1"/><circle cx="120" cy="110" r="26" class="m-fill3"/><circle cx="500" cy="360" r="18" class="m-fill3"/>',
      "leaves": '<path d="M430 30c60 70 55 160-10 230-60-70-55-160 10-230Z" class="m-fill1"/><path d="M500 120c45 55 40 125-8 180-45-55-40-125 8-180Z" class="m-fill2"/><path d="M350 90c40 50 36 112-6 160-40-50-36-112 6-160Z" class="m-fill3"/><path d="M430 45v200M492 135v150" class="m-stroke"/>',
      "circle": '<circle cx="340" cy="215" r="175" class="m-fill2"/><circle cx="340" cy="215" r="128" class="m-fill1"/><circle cx="340" cy="215" r="82" class="m-fill3"/><circle cx="110" cy="90" r="20" class="m-fill1"/>',
      "mountain": '<path d="M0 430 150 190l80 105 95-165 215 300Z" class="m-fill2"/><path d="M120 430 265 245l70 80 70-110 135 215Z" class="m-fill1"/><path d="M325 130l32 52-32-16-30 16Z" class="m-fill3"/><circle cx="470" cy="85" r="36" class="m-fill3"/>',
      "sandstone": '<path d="M150 430V250a180 180 0 0 1 360 0v180h-70V255a110 110 0 0 0-220 0v175Z" class="m-fill2"/><path d="M215 430V270a115 115 0 0 1 230 0v160h-48V275a67 67 0 0 0-134 0v155Z" class="m-fill1"/><circle cx="105" cy="120" r="42" class="m-fill3"/>',
      "cubes": '<g class="m-fill1"><path d="M330 60l85 48v96l-85 48-85-48V108Z"/></g><path d="M330 60v96l85 48M330 156l-85 48" class="m-stroke"/><g class="m-fill2"><path d="M450 230l62 35v70l-62 35-62-35v-70Z"/></g><g class="m-fill3"><path d="M205 275l52 30v60l-52 30-52-30v-60Z"/></g>',
      "floral": '<g class="m-fill1"><ellipse cx="340" cy="110" rx="62" ry="105"/><ellipse cx="445" cy="190" rx="105" ry="62"/><ellipse cx="340" cy="295" rx="62" ry="105"/><ellipse cx="235" cy="190" rx="105" ry="62"/></g><circle cx="340" cy="200" r="58" class="m-fill3"/><circle cx="340" cy="200" r="30" class="m-fill2"/>',
      "geometric": '<g class="m-fill2"><path d="M360 45l95 55v110l-95 55-95-55V100Z"/></g><g class="m-fill1"><path d="M455 205l72 42v84l-72 42-72-42v-84Z"/></g><g class="m-fill3"><path d="M240 255l58 34v68l-58 34-58-34v-68Z"/></g><path d="M360 45v110l95 55M455 205v84l72 42" class="m-stroke"/>',
      "circuit": '<path d="M180 120h150l40 40h110M180 230h110l45 45h145M250 340h130l40-40h80" class="m-stroke"/><g class="m-fill1"><circle cx="180" cy="120" r="13"/><circle cx="480" cy="160" r="13"/><circle cx="180" cy="230" r="13"/><circle cx="480" cy="275" r="13"/><circle cx="250" cy="340" r="13"/><circle cx="500" cy="300" r="13"/></g><rect x="300" y="185" width="90" height="90" rx="16" class="m-fill2"/><circle cx="345" cy="230" r="24" class="m-fill3"/>',
      "nodes": '<path d="M345 90v70M345 300v60M255 165l-70 55M435 165l70 55M275 290l-65 45M415 290l65 45M345 160l-90 5M345 160l90 5" class="m-stroke"/><circle cx="345" cy="230" r="72" class="m-fill2"/><circle cx="345" cy="230" r="44" class="m-fill1"/><g class="m-fill3"><circle cx="345" cy="82" r="20"/><circle cx="345" cy="368" r="20"/><circle cx="175" cy="228" r="20"/><circle cx="515" cy="228" r="20"/><circle cx="200" cy="343" r="16"/><circle cx="490" cy="343" r="16"/></g>',
      "glass": '<g class="m-fill2"><path d="M330 55l88 50v102l-88 50-88-50V105Z"/></g><g class="m-fill1"><path d="M438 200l66 38v76l-66 38-66-38v-76Z"/></g><path d="M40 385c70-38 130 22 200-12s130 18 200-14 80 4 100-8v80H40Z" class="m-fill3"/><path d="M330 55v102l88 50M438 200v76l66 38" class="m-stroke"/>',
      "solar": '<circle cx="350" cy="215" r="88" class="m-fill1"/><circle cx="350" cy="215" r="58" class="m-fill3"/><g class="m-stroke"><path d="M350 55v52M350 323v52M190 215h52M458 215h52M237 102l37 37M426 291l37 37M463 102l-37 37M274 291l-37 37"/></g><rect x="105" y="300" width="58" height="108" rx="12" class="m-fill2"/><rect x="520" y="285" width="58" height="108" rx="12" class="m-fill2"/>',
      "bubbles": '<g class="m-fill2"><circle cx="330" cy="200" r="128"/><circle cx="470" cy="105" r="62"/><circle cx="155" cy="300" r="72"/></g><g class="m-fill1"><circle cx="390" cy="285" r="82"/><circle cx="205" cy="115" r="48"/></g><g class="m-fill3"><circle cx="300" cy="155" r="26"/><circle cx="455" cy="85" r="16"/><circle cx="135" cy="275" r="18"/></g>',
      "aurora": '<path d="M40 330c110-150 210-40 300-150 70-85 150-70 200-20v270H40Z" class="m-fill2"/><path d="M40 390c120-120 230-25 330-120 65-62 125-55 170-18v178H40Z" class="m-fill1"/><circle cx="455" cy="90" r="30" class="m-fill3"/>',
      "archcream": '<path d="M205 430V215a125 125 0 0 1 250 0v215Z" class="m-fill2"/><path d="M250 430V232a80 80 0 0 1 160 0v198Z" class="m-fill1"/><path d="M150 430V300a180 180 0 0 1 360 0v130" class="m-stroke"/><path d="M108 108l7 22 22 7-22 7-7 22-7-22-22-7 22-7Z" class="m-fill3"/><path d="M472 150l5 16 16 5-16 5-5 16-5-16-16-5 16-5Z" class="m-fill3"/><circle cx="140" cy="250" r="9" class="m-fill3"/><circle cx="492" cy="300" r="7" class="m-fill3"/>',
      "archgold": '<path d="M205 430V215a125 125 0 0 1 250 0v215Z" class="m-fill2"/><path d="M250 430V232a80 80 0 0 1 160 0v198Z" class="m-fill1"/><path d="M150 430V300a180 180 0 0 1 360 0v130" class="m-stroke"/><path d="M108 108l7 22 22 7-22 7-7 22-7-22-22-7 22-7Z" class="m-fill3"/><path d="M472 150l5 16 16 5-16 5-5 16-5-16-16-5 16-5Z" class="m-fill3"/><circle cx="140" cy="250" r="9" class="m-fill3"/><circle cx="492" cy="300" r="7" class="m-fill3"/>',
    }
    return (f'<svg class="motif motif-{kind}" viewBox="0 0 540 440" '
            f'preserveAspectRatio="xMidYMid meet" aria-hidden="true" focusable="false">'
            f'{shapes.get(kind, shapes["aurora"])}</svg>')

LAYOUTS = ["modern", "minimal", "bento", "editorial"]
LIGHT_BG = "#f6f8fc"


def _lum(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast_ratio(fg, bg):
    l1, l2 = sorted((_lum(fg), _lum(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def _aa_on_light(hex_color, target=4.5):
    """Darken an accent until it meets WCAG AA text contrast on LIGHT_BG."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    for _ in range(60):
        cand = f"#{r:02x}{g:02x}{b:02x}"
        if contrast_ratio(cand, LIGHT_BG) >= target:
            return cand
        r, g, b = int(r * 0.92), int(g * 0.92), int(b * 0.92)
    return "#111827"


# Per-theme light-mode accents (a1, a2, a3), each >= 4.5:1 on LIGHT_BG.
LIGHT_ACCENTS = {k: tuple(_aa_on_light(v[i]) for i in (4, 5, 6))
                 for k, v in THEMES.items()}
def _entry(e):
    if isinstance(e, dict):
        return e.get("title", ""), e.get("subtitle", ""), list(e.get("details", []))
    return str(e), "", []


def _safe_url(u):
    """Normalize + sanitize a resume URL for href use.

    Bare domains and www. links get https://, http:// is upgraded to
    https://, protocol-relative URLs get https:. Anything else
    (javascript:, data:, vbscript:, file:, credentials-in-URL, spaces,
    quotes, angle brackets, host without a dot) is rejected -> "".
    """
    if not isinstance(u, str):
        return ""
    u = u.strip().rstrip(".,;:!?")
    if not u or any(c in u for c in ' \t\r\n<>"' + "'"):
        return ""
    low = u.lower()
    if low.startswith(("javascript:", "data:", "vbscript:", "file:", "mailto:", "tel:")):
        return ""
    if low.startswith("//"):
        u = "https:" + u
    elif low.startswith("http://"):
        u = "https://" + u[7:]
    elif not low.startswith("https://"):
        if "://" in u:
            return ""
        u = "https://" + u
    host = u[8:].split("/")[0].split("?")[0].split("#")[0]
    if "@" in host or "." not in host or ".." in host:
        return ""
    m = re.fullmatch(r"([A-Za-z0-9.-]+)(?::(\d+))?", host)
    if not m:
        return ""
    hostname, port = m.group(1).rstrip("."), m.group(2)
    if port is not None and not (1 <= int(port) <= 65535):
        return ""
    labels = hostname.split(".")
    # Reject IP literals (incl. 127.0.0.1) and malformed labels/TLDs:
    # resume links are public profile/project pages, never raw IPs.
    if all(label.isdigit() for label in labels):
        return ""
    if len(labels[-1]) < 2 or not labels[-1].isalpha():
        return ""
    if any(not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?", label)
           for label in labels):
        return ""
    return u


URL_RE = re.compile(
    r"https?://[^\s<>\"')\]}]+"
    r"|www\.[a-z0-9-]+(?:\.[a-z0-9-]+)+[^\s<>\"')\]}]*"
    r"|dev\.to/[^\s<>\"')\]}]+"
    r"|(?:github|linkedin|leetcode|gitlab|bitbucket|kaggle|hackerrank|"
    r"codechef|codeforces|medium|youtube|twitter|x)\.com/[^\s<>\"')\]}]+"
    r"|[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|io|dev|in|app|site|me|co|ai|xyz|net|org)/[^\s<>\"')\]}]+"
    r"|[\w.+-]+@[\w-]+\.[\w.-]+", re.I)


def _linkify(text):
    """Escape text, turning every valid URL / email into a clickable link."""
    parts, last = [], 0
    for m in URL_RE.finditer(text):
        raw = m.group(0).rstrip(".,;:!?")
        if "@" in raw and "://" not in raw and "/" not in raw:
            href = "mailto:" + raw
        else:
            href = _safe_url(raw)
        if not href:
            continue
        parts.append(escape(text[last:m.start()]))
        if href.startswith("mailto:"):
            parts.append(f'<a class="ext-link" href="{escape(href)}">{escape(raw)}</a>')
        else:
            parts.append(f'<a class="ext-link" href="{escape(href)}" target="_blank" '
                         f'rel="noopener noreferrer">{escape(raw)}</a>')
        last = m.start() + len(raw)
    parts.append(escape(text[last:]))
    return "".join(parts)


def _details(details):
    if not details:
        return ""
    return "<ul>" + "".join(f"<li>{_linkify(d)}</li>" for d in details) + "</ul>"


_DATA_URI = re.compile(r"data:image/(?:png|jpeg|webp);base64,[A-Za-z0-9+/=]+$")

def _shots(e):
    out = ""
    imgs = [s for s in e.get("screenshots", []) if isinstance(s, str) and _DATA_URI.match(s)][:2]
    if imgs:
        out += '<div class="shots">' + "".join(
            f'<img class="shot" src="{s}" alt="{escape(e["name"])} screenshot" loading="lazy">' for s in imgs) + "</div>"
    repo = _safe_url(e.get("repo", ""))
    btns = [f'<a class="btn ghost small" href="{escape(repo)}" target="_blank" rel="noopener noreferrer">{_brand_icon(chr(103)+"ithub", "ic btn-ic brand-ic")}GitHub &#8599;</a>'] if repo else []
    live = _safe_url(e.get("live", ""))
    if live:
        btns.append(f'<a class="btn small" href="{escape(live)}" target="_blank" rel="noopener noreferrer">Live Demo &#8599;</a>')
    return out + f'<div class="cta">{"".join(btns)}</div>'


# Original inline-SVG icon set (no CDN; standalone download works offline).
_ICON_PATHS = {
 "code": '<path d="m8 7-5 5 5 5M16 7l5 5-5 5"/>',
 "layers": '<path d="m12 3 9 5-9 5-9-5 9-5Z"/><path d="m3 13 9 5 9-5"/>',
 "briefcase": '<rect x="3" y="8" width="18" height="12" rx="2"/><path d="M9 8V6a3 3 0 0 1 6 0v2M3 13h18"/>',
 "cap": '<path d="m2 9 10-5 10 5-10 5L2 9Z"/><path d="M6 11v5c0 1.5 2.7 3 6 3s6-1.5 6-3v-5M22 9v6"/>',
 "award": '<circle cx="12" cy="9" r="6"/><path d="m8.5 14-2 7 5.5-3 5.5 3-2-7"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 "phone": '<path d="M5 4h4l2 5-2.5 1.5a12 12 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2Z"/>',
 "pin": '<path d="M12 21s7-5.5 7-11a7 7 0 1 0-14 0c0 5.5 7 11 7 11Z"/><circle cx="12" cy="10" r="2.5"/>',
 "link": '<path d="M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1.5 1.5"/><path d="M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7L12.5 18.5"/>',
 "folder": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7Z"/>',
 "monitor": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M9 20h6M12 16v4"/>',
 "server": '<rect x="4" y="4" width="16" height="7" rx="2"/><rect x="4" y="13" width="16" height="7" rx="2"/><path d="M8 7.5h.01M8 16.5h.01"/>',
 "database": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
 "cloud": '<path d="M7 18h10a4 4 0 0 0 .5-8A6 6 0 0 0 6 8.5 4.5 4.5 0 0 0 7 18Z"/>',
 "cpu": '<rect x="7" y="7" width="10" height="10" rx="2"/><path d="M10 2v3M14 2v3M10 19v3M14 19v3M2 10h3M2 14h3M19 10h3M19 14h3"/>',
 "wrench": '<path d="M14.5 6.5a4 4 0 0 1 5.6-3.6l-3 3 1.4 2.6 3-.6a4 4 0 0 1-5 4.6L7 22l-3-3 9.5-9.5a4 4 0 0 1 1-3Z"/>',
 "chart": '<path d="M4 20V10M10 20V4M16 20v-8M2 20h20"/>',
 "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6 8-6s8 2 8 6"/>',
 "check": '<path d="m4 12.5 5 5L20 6.5"/>',
 "image": '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m5 19 5-5 3 3 3-3 3 3"/>',
 "rocket": '<path d="M12 15c5-3.5 7-8.5 7-13-4.5 0-9.5 2-13 7l-3 7 2-1-1 3 3-1 1 2 4-4Z"/><circle cx="14.5" cy="9.5" r="1.8"/><path d="M5 15c-1.5.5-2.5 2-3 5 3-.5 4.5-1.5 5-3"/>',
 "trophy": '<path d="M7 4h10v5a5 5 0 0 1-10 0V4Z"/><path d="M7 5H4a3 3 0 0 0 3 5M17 5h3a3 3 0 0 1-3 5M12 14v4M8.5 21h7M10 18h4l.7 3H9.3L10 18Z"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.7 3.8 9S14.5 18.4 12 21c-2.5-2.6-3.8-5.7-3.8-9S9.5 5.6 12 3Z"/>',
 "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
 "bulb": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 1 3.5 10.9c-.7.5-1 1.2-1 2.1h-5c0-.9-.3-1.6-1-2.1A6 6 0 0 1 12 3Z"/>',
}
def _icon(name, cls="ic"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{_ICON_PATHS.get(name, _ICON_PATHS["code"])}</svg>')
def _brand_icon(name, cls="ic brand-ic"):
    if name=="github":
        body='<path fill="currentColor" d="M12 .5A11.5 11.5 0 0 0 .5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.55v-2.15c-3.2.7-3.87-1.36-3.87-1.36-.52-1.33-1.28-1.68-1.28-1.68-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.19 1.76 1.19 1.03 1.76 2.69 1.25 3.35.96.1-.75.4-1.25.72-1.54-2.55-.29-5.24-1.28-5.24-5.68 0-1.26.45-2.28 1.19-3.09-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11 11 0 0 1 5.8 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.83 1.19 3.09 0 4.41-2.69 5.38-5.25 1.28.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.55A11.51 11.51 0 0 0 23.5 12 11.5 11.5 0 0 0 12 .5Z"/>'
    elif name=="linkedin":
        body='<path fill="currentColor" d="M20.45 20.45h-3.55v-5.57c0-1.33-.03-3.04-1.85-3.04-1.86 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.47-.9 1.63-1.85 3.36-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28ZM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12ZM7.12 20.45H3.56V9h3.56v11.45ZM22.22 0H1.77C.79 0 0 .77 0 1.72v20.55C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.72C24 .77 23.2 0 22.22 0Z"/>'
    else:
        return _icon(name,cls)
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{body}</svg>'

def _cat_icon(cat):
    c = cat.lower()
    for keys, icon in [(("front", "ui", "web", "design"), "monitor"),
                       (("back", "server", "api"), "server"),
                       (("data", "database", "sql"), "database"),
                       (("cloud", "devops", "deploy"), "cloud"),
                       (("ai", "ml", "machine", "vision"), "cpu"),
                       (("tool", "test", "qa"), "wrench"),
                       (("language", "programming", "core"), "code")]:
        if any(k in c for k in keys):
            return icon
    return "layers"
def _tech_icon(t):
    x = t.lower()
    for keys, icon in [(("react", "next", "vue", "angular", "html", "css", "tailwind", "frontend"), "monitor"),
                       (("node", "express", "flask", "django", "api", "backend", "spring"), "server"),
                       (("sql", "mongo", "postgres", "mysql", "redis", "database"), "database"),
                       (("aws", "azure", "gcp", "docker", "kubernetes", "cloud"), "cloud"),
                       (("tensorflow", "pytorch", "opencv", "ml", "ai"), "cpu"),
                       (("git", "github"), "folder")]:
        if any(k in x for k in keys):
            return icon
    return "code"


# --- Tech-specific skill badges -------------------------------------------
# Original inline-SVG approximations (recognizable shape + brand-ish colour),
# drawn by hand for this project. No external CDN / icon font, so the
# downloaded portfolio keeps working fully offline. Unknown skills get a
# deterministic coloured initials chip instead of a generic icon.
def _tb_text(txt, x, y, size, fill, weight="800", style=""):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" '
            f'font-family="Georgia,serif" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}"{style}>{txt}</text>')

_TECH_BADGES = {
 "react": '<g fill="none" stroke="#61dafb" stroke-width="2.6"><ellipse cx="24" cy="24" rx="20" ry="8"/><ellipse cx="24" cy="24" rx="20" ry="8" transform="rotate(60 24 24)"/><ellipse cx="24" cy="24" rx="20" ry="8" transform="rotate(120 24 24)"/></g><circle cx="24" cy="24" r="4.2" fill="#61dafb"/>',
 "nextjs": '<circle cx="24" cy="24" r="21" fill="#000" stroke="#ffffff66" stroke-width="1.5"/><path d="M17 34V14l14 20V14" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>',
 "nodejs": '<path d="M24 3 42 13.5v21L24 45 6 34.5v-21Z" fill="#3c873a"/><path d="M24 3 42 13.5 24 24 6 13.5Z" fill="#68a063" opacity=".65"/>' + _tb_text("JS", 24, 33, 15, "#fff"),
 "python": '<rect x="7" y="5" width="21" height="21" rx="7" fill="#3776ab"/><rect x="20" y="22" width="21" height="21" rx="7" fill="#ffd343"/><rect x="20" y="18" width="8" height="12" fill="#3776ab"/><rect x="20" y="18" width="8" height="6" fill="#ffd343"/><circle cx="14.5" cy="12" r="2.6" fill="#fff"/><circle cx="33.5" cy="36" r="2.6" fill="#3776ab"/>',
 "mongodb": '<path d="M25 3c10 8 14 19 10 30-3 8-13 12-20 7C8 32 12 13 25 3Z" fill="#47a248"/><path d="M24 7v36" stroke="#116149" stroke-width="2.6" stroke-linecap="round"/><path d="M24 18c4-3 7-3 10-1M24 28c-4-2-7-2-9 0" fill="none" stroke="#b8e6c3" stroke-width="2"/>',
 "postgresql": '<circle cx="24" cy="24" r="21" fill="#336791"/><ellipse cx="21" cy="22" rx="11" ry="10.5" fill="#dbeafe"/><ellipse cx="15.5" cy="22" rx="5" ry="7.5" fill="#93c5fd"/><path d="M29 23q9 1 7.5 10-.8 5.5-6.5 4.5" fill="none" stroke="#dbeafe" stroke-width="5.5" stroke-linecap="round"/><circle cx="20" cy="19.5" r="1.9" fill="#1e3a5f"/><path d="M13 34q11 5 22 0" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>',
 "aws": '<rect x="2" y="7" width="44" height="34" rx="8" fill="#fff"/><text x="24" y="27" text-anchor="middle" font-family="Georgia,serif" font-size="17" font-weight="800" letter-spacing="-1" fill="#232f3e">aws</text><path d="M11 31q13 8 26 0" fill="none" stroke="#ff9900" stroke-width="3.2" stroke-linecap="round"/><path d="M37 31l-6-1.4 2.4 5.4Z" fill="#ff9900"/>',
 "docker": '<g fill="#2496ed" stroke="#fff" stroke-width="1.4"><rect x="14" y="17" width="7.5" height="6.5"/><rect x="22.5" y="17" width="7.5" height="6.5"/><rect x="31" y="17" width="7.5" height="6.5"/><rect x="18" y="9.5" width="7.5" height="6.5"/><rect x="26.5" y="9.5" width="7.5" height="6.5"/></g><path d="M5 29q1 11 16 11 17 0 22-13l-5 1.5Q36 24 29 24H14q-7 0-9 5Z" fill="#2496ed"/><circle cx="15" cy="31" r="1.8" fill="#fff"/><path d="M7 43q5-3 10 0t10 0 10 0" fill="none" stroke="#2496ed" stroke-width="2.4" stroke-linecap="round"/>',
 "git": '<rect x="11" y="11" width="26" height="26" rx="4" transform="rotate(45 24 24)" fill="#f05032"/><path d="M19 31V19m0 6q0 5 6 5h3" fill="none" stroke="#fff" stroke-width="2.6"/><g fill="#fff"><circle cx="19" cy="17" r="3.2"/><circle cx="19" cy="33" r="3.2"/><circle cx="30" cy="30" r="3.2"/></g>',
 "typescript": '<rect x="5" y="5" width="38" height="38" rx="6" fill="#3178c6"/>' + _tb_text("TS", 29, 37, 18, "#fff"),
 "javascript": '<rect x="5" y="5" width="38" height="38" rx="6" fill="#f7df1e"/>' + _tb_text("JS", 29, 37, 18, "#111"),
 "tailwind": '<g fill="none" stroke="#38bdf8" stroke-width="4.6" stroke-linecap="round"><path d="M5 19q6-10 12 0t12 0 12 0"/><path d="M5 32q6-10 12 0t12 0 12 0" opacity=".65"/></g>',
 "figma": '<path d="M24 4h-6a8 8 0 0 0 0 16h6Z" fill="#f24e1e"/><path d="M24 4h6a8 8 0 0 1 0 16h-6Z" fill="#ff7262"/><path d="M24 20h-6a8 8 0 0 0 0 16h6Z" fill="#a259ff"/><circle cx="32" cy="28" r="8" fill="#1abcfe"/><path d="M24 36h-6a8 8 0 1 0 8 8v-8Z" fill="#0acf83"/>',
 "vue": '<path d="M3 7 24 43 45 7H34L24 25 14 7Z" fill="#42b883"/><path d="M14 7 24 25 34 7h-6.5L24 14.5 20.5 7Z" fill="#35495e"/>',
 "angular": '<path d="M24 3 43 9.5 40 34 24 45 8 34 5 9.5Z" fill="#dd1b16"/><path d="M24 3v42l16-11 3-24.5Z" fill="#c3002f"/><path d="M24 12 34 36h-5l-1.8-5h-6.4L19 36h-5Z" fill="#fff"/><rect x="20.6" y="27" width="6.8" height="2.6" fill="#dd1b16"/>',
 "html": '<path d="M8 4h32l-3 34L24 44 11 38Z" fill="#e34f26"/><path d="M24 8v32l10-4 2.4-28Z" fill="#f06529"/>' + _tb_text("5", 24, 33, 25, "#fff"),
 "css": '<path d="M8 4h32l-3 34L24 44 11 38Z" fill="#1572b6"/><path d="M24 8v32l10-4 2.4-28Z" fill="#33a9dc"/>' + _tb_text("3", 24, 33, 25, "#fff"),
 "flask": '<rect x="4" y="4" width="40" height="40" rx="10" fill="#f8fafc"/><path d="M19 9h10M21.5 9v11L12 37a3 3 0 0 0 2.7 4.5h18.6A3 3 0 0 0 36 37L26.5 20V9" fill="#e0f2fe" stroke="#111827" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.5 30h15l3.4 6.5H13.1Z" fill="#38bdf8"/><circle cx="21" cy="35" r="1.7" fill="#fff"/><circle cx="27" cy="33" r="1.3" fill="#fff"/>',
 "django": '<rect x="5" y="5" width="38" height="38" rx="7" fill="#092e20"/>' + _tb_text("Dj", 24, 33, 21, "#fff") + '<circle cx="36" cy="13" r="3" fill="#44b78b"/>',
 "express": '<rect x="4" y="4" width="40" height="40" rx="10" fill="#fff"/>' + _tb_text("ex", 24, 33, 22, "#111", style=' font-style="italic"'),
 "java": '<path d="M17 6q4 5 0 10M26 6q4 5 0 10" fill="none" stroke="#e11d48" stroke-width="3" stroke-linecap="round"/><path d="M11 20h24l-2.5 17a4 4 0 0 1-4 3.5h-11a4 4 0 0 1-4-3.5Z" fill="#5382a1"/><path d="M35 23h3a6 6 0 0 1 0 12h-4" fill="none" stroke="#5382a1" stroke-width="3.4"/><path d="M9 44h30" stroke="#f89820" stroke-width="3.4" stroke-linecap="round"/>',
 "mysql": '<rect x="4" y="4" width="40" height="40" rx="10" fill="#fff"/><path d="M8 31Q17 12 37 13q-7 4-6 10 6-1 9 3-9 12-24 10-6-.7-8-5Z" fill="#00758f"/><path d="M14 34q10 4 20-2" fill="none" stroke="#f29111" stroke-width="3.4" stroke-linecap="round"/><circle cx="29" cy="19" r="2" fill="#fff"/>',
 "redis": '<path d="M24 5 43 15 24 25 5 15Z" fill="#d82c20"/><path d="M5 15v9l19 10V25Z" fill="#a41e11"/><path d="M43 15v9L24 34v-9Z" fill="#f05032"/><path d="M5 28l19 10 19-10v7L24 45 5 35Z" fill="#c02a1e" opacity=".85"/>',
 "firebase": '<path d="M14 42 22 8l6 14 4-7 4 27Z" fill="#ffa000"/><path d="M14 42 30 20l6 22Z" fill="#f57c00"/><path d="M14 42h22l-8-10Z" fill="#ffca28"/>',
 "kubernetes": '<path d="M24 3l15 7 6 15-6 15-15 5-15-5L3 25l6-15Z" fill="#326ce5"/><g stroke="#fff" stroke-width="2.6"><path d="M24 24V10M24 24l12-7M24 24l12 8M24 24v14M24 24l-12 8M24 24l-12-7"/></g><circle cx="24" cy="24" r="5" fill="#fff"/><circle cx="24" cy="24" r="2.4" fill="#326ce5"/>',
 "github": '<circle cx="24" cy="24" r="21" fill="#111" stroke="#ffffff66" stroke-width="1.5"/><path d="M14 15l-2-6 7 3.5a16 16 0 0 1 10 0L36 9l-2 6a13 13 0 0 1 3 9c0 6-4 10-9 11v5h-8v-5c-5-1-9-5-9-11a13 13 0 0 1 3-9Z" fill="#fff"/>',
 "redux": '<g fill="none" stroke="#764abc" stroke-width="3.4"><circle cx="17" cy="18" r="8"/><circle cx="32" cy="17" r="7"/><circle cx="25" cy="32" r="8"/></g><g fill="#764abc"><circle cx="17" cy="18" r="2.6"/><circle cx="32" cy="17" r="2.4"/><circle cx="25" cy="32" r="2.6"/></g>',
 "graphql": '<path d="M24 4 42 14v20L24 44 6 34V14Z" fill="none" stroke="#e10098" stroke-width="2.8"/><path d="M24 4v20L6 34M24 24l18-10M24 24v20M6 14l18 10 18 10" fill="none" stroke="#e10098" stroke-width="1.8"/><g fill="#e10098"><circle cx="24" cy="4" r="3.4"/><circle cx="42" cy="14" r="3.4"/><circle cx="42" cy="34" r="3.4"/><circle cx="24" cy="44" r="3.4"/><circle cx="6" cy="34" r="3.4"/><circle cx="6" cy="14" r="3.4"/><circle cx="24" cy="24" r="3.4"/></g>',
 "cplusplus": '<path d="M24 3 42 13.5v21L24 45 6 34.5v-21Z" fill="#00599c"/>' + _tb_text("C++", 24, 31, 16, "#fff"),
 "c": '<path d="M24 3 42 13.5v21L24 45 6 34.5v-21Z" fill="#5c6bc0"/>' + _tb_text("C", 24, 33, 21, "#fff"),
 "csharp": '<path d="M24 3 42 13.5v21L24 45 6 34.5v-21Z" fill="#68217a"/>' + _tb_text("C#", 24, 32, 18, "#fff"),
 "php": '<ellipse cx="24" cy="24" rx="22" ry="15" fill="#777bb4"/>' + _tb_text("php", 24, 31, 16, "#fff", style=' font-style="italic"'),
 "ruby": '<path d="M13 8h22l8 13L24 43 5 21Z" fill="#cc342d"/><path d="M5 21h38M13 8l7 13 4 22 4-22 7-13" fill="none" stroke="#ff8a80" stroke-width="2"/>',
 "go": '<circle cx="24" cy="25" r="19" fill="#00add8"/><circle cx="13" cy="9" r="5" fill="#00add8"/><circle cx="35" cy="9" r="5" fill="#00add8"/>' + _tb_text("Go", 24, 33, 19, "#fff"),
 "rust": '<circle cx="24" cy="24" r="15" fill="#111" stroke="#dea584" stroke-width="8" stroke-dasharray="6.5 5.2"/><circle cx="24" cy="24" r="9" fill="#111"/>' + _tb_text("R", 24, 30, 15, "#dea584"),
 "swift": '<rect x="5" y="5" width="38" height="38" rx="9" fill="#f05138"/><path d="M36 13q-13 1-20 10-4 5-4 12 5-7 12-9-6 5-7 11 9-2 15-9 5-7 4-15Z" fill="#fff"/>',
 "kotlin": '<path d="M8 6h32L24 24Z" fill="#7f52ff"/><path d="M8 6v36l16-18Z" fill="#c711e1"/><path d="M8 42h32L24 24Z" fill="#e44857"/><path d="M40 6v36L24 24Z" fill="#f88909" opacity=".9"/>',
 "sql": '<ellipse cx="24" cy="11" rx="16" ry="6" fill="#38bdf8"/><path d="M8 11v24c0 3.3 7.2 6 16 6s16-2.7 16-6V11c0 3.3-7.2 6-16 6s-16-2.7-16-6Z" fill="#2563eb"/><path d="M8 23c0 3.3 7.2 6 16 6s16-2.7 16-6" fill="none" stroke="#93c5fd" stroke-width="2.4"/>',
 "sqlite": '<ellipse cx="24" cy="11" rx="16" ry="6" fill="#0f80cc"/><path d="M8 11v24c0 3.3 7.2 6 16 6s16-2.7 16-6V11c0 3.3-7.2 6-16 6s-16-2.7-16-6Z" fill="#003b57"/><path d="M33 8q-12 8-13 24" fill="none" stroke="#7dd3fc" stroke-width="2.6" stroke-linecap="round"/>',
 "azure": '<path d="M18 5 40 42H27L18 22 10 42H3Z" fill="#0078d4"/><path d="M18 5l9 17-9 20Z" fill="#50e6ff" opacity=".8"/>',
 "gcp": '<path d="M15 38a9 9 0 0 1-1-18 13 13 0 0 1 24-3 9 9 0 0 1-3 21Z" fill="#fff"/><path d="M14 20a13 13 0 0 1 12-9" fill="none" stroke="#ea4335" stroke-width="4.4" stroke-linecap="round"/><path d="M26 11a13 13 0 0 1 12 6" fill="none" stroke="#fbbc05" stroke-width="4.4" stroke-linecap="round"/><path d="M38 17a9 9 0 0 1 0 21" fill="none" stroke="#34a853" stroke-width="4.4" stroke-linecap="round"/><path d="M14 38h21" stroke="#4285f4" stroke-width="4.4" stroke-linecap="round"/>',
 "tensorflow": '<path d="M6 9h36l-7 9H27v24h-9V18H10Z" fill="#ff6f00"/><path d="M27 18h8l-8 9Z" fill="#ffa000"/>',
 "pytorch": '<circle cx="24" cy="24" r="17" fill="none" stroke="#ee4c2c" stroke-width="6" stroke-dasharray="88 20" transform="rotate(35 24 24)"/><circle cx="35" cy="12" r="4.5" fill="#ee4c2c"/>',
 "opencv": '<g fill="none" stroke-width="6"><circle cx="24" cy="15" r="9" stroke="#22c55e"/><circle cx="15" cy="31" r="9" stroke="#2563eb"/><circle cx="33" cy="31" r="9" stroke="#ef4444"/></g>',
 "linux": '<ellipse cx="24" cy="25" rx="15" ry="19" fill="#111"/><ellipse cx="24" cy="30" rx="9" ry="13" fill="#fff"/><circle cx="18.5" cy="15" r="2.2" fill="#fff"/><circle cx="29.5" cy="15" r="2.2" fill="#fff"/><path d="M20 20h8l-4 4Z" fill="#fbbf24"/><ellipse cx="15" cy="45" rx="6" ry="2.6" fill="#fbbf24"/><ellipse cx="33" cy="45" rx="6" ry="2.6" fill="#fbbf24"/>',
 "sass": '<circle cx="24" cy="24" r="20" fill="#cd6799"/>' + _tb_text("S", 24, 35, 27, "#fff", style=' font-style="italic"'),
 "bootstrap": '<rect x="5" y="5" width="38" height="38" rx="9" fill="#7952b3"/>' + _tb_text("B", 24, 35, 26, "#fff"),
 "spring": '<circle cx="24" cy="24" r="20" fill="#6db33f"/><path d="M34 13q-17 0-21 15-2 7 3 9 14 4 19-9 3-8-1-15Z" fill="#fff"/><path d="M15 35q7-12 17-19" fill="none" stroke="#6db33f" stroke-width="2.6"/>',
 "fastapi": '<circle cx="24" cy="24" r="20" fill="#009688"/><path d="M27 7 13 27h9l-3 14 16-21h-10Z" fill="#fff"/>',
 "supabase": '<path d="M27 3 10 28h11l-3 17 20-27H26Z" fill="#3ecf8e"/>',
 "kafka": '<circle cx="24" cy="24" r="21" fill="#111" stroke="#ffffff66" stroke-width="1.5"/><path d="M17 15l14 9-13 9M17 15v18" stroke="#fff" stroke-width="2.6"/><g fill="#fff"><circle cx="17" cy="15" r="4"/><circle cx="17" cy="33" r="4"/><circle cx="32" cy="24" r="4"/></g>',
 "pandas": '<rect x="5" y="5" width="38" height="38" rx="7" fill="#150458"/><g fill="#fff"><rect x="12" y="12" width="6" height="24"/><rect x="21" y="12" width="6" height="15"/><rect x="30" y="12" width="6" height="20"/></g><rect x="21" y="30" width="6" height="6" fill="#e70488"/>',
 "numpy": '<path d="M24 4 42 14v20L24 44 6 34V14Z" fill="#4dabcf"/><path d="M24 4v20L6 14M24 24l18-10M24 24v20" fill="none" stroke="#fff" stroke-width="2.4"/>',
 "scikitlearn": '<path d="M8 34a17 17 0 0 1 28-18" fill="none" stroke="#f89939" stroke-width="6" stroke-linecap="round"/><path d="M40 14a17 17 0 0 1-28 18" fill="none" stroke="#3499cd" stroke-width="6" stroke-linecap="round"/><circle cx="24" cy="24" r="4" fill="#fff"/>',
 "langchain": '<g fill="none" stroke="#16a34a" stroke-width="4.4"><rect x="6" y="17" width="22" height="14" rx="7" transform="rotate(-35 17 24)"/><rect x="20" y="17" width="22" height="14" rx="7" transform="rotate(-35 31 24)"/></g>',
 "prisma": '<path d="M24 5 43 41H5Z" fill="none" stroke="#2dd4bf" stroke-width="4" stroke-linejoin="round"/><path d="M24 5v36" stroke="#2dd4bf" stroke-width="2.4"/>',
 "android": '<path d="M13 20a11 11 0 0 1 22 0Z" fill="#3ddc84"/><path d="M15 9l-4-5M33 9l4-5" stroke="#3ddc84" stroke-width="3" stroke-linecap="round"/><circle cx="19" cy="15" r="1.8" fill="#063"/><circle cx="29" cy="15" r="1.8" fill="#063"/><rect x="12" y="22" width="24" height="17" rx="4" fill="#3ddc84"/><rect x="6" y="23" width="4.5" height="13" rx="2.2" fill="#3ddc84"/><rect x="37.5" y="23" width="4.5" height="13" rx="2.2" fill="#3ddc84"/>',
 "restapi": '<rect x="4" y="7" width="40" height="34" rx="9" fill="#7c3aed"/>' + _tb_text("&lt;/&gt;", 24, 32, 17, "#fff"),
}
_TECH_ALIASES = {
 "reactjs": "react", "reactnative": "react", "next": "nextjs",
 "node": "nodejs", "mongo": "mongodb", "postgres": "postgresql",
 "amazonwebservices": "aws", "amazonaws": "aws", "googlecloud": "gcp",
 "googlecloudplatform": "gcp", "k8s": "kubernetes", "tailwindcss": "tailwind",
 "angularjs": "angular", "js": "javascript", "ts": "typescript",
 "html5": "html", "css3": "css", "golang": "go", "cpp": "cplusplus",
 "rest": "restapi", "restapis": "restapi", "restfulapi": "restapi",
 "sklearn": "scikitlearn", "springboot": "spring", "expressjs": "express",
 "swiftui": "swift", "vuejs": "vue",
}
# Ordered substring rules: specific names before the generic ones they
# contain (javascript before java, github before git, mysql before sql...).
_TECH_CONTAINS = [
 ("nextjs", "nextjs"), ("react", "react"), ("typescript", "typescript"),
 ("javascript", "javascript"), ("tailwind", "tailwind"),
 ("postgresql", "postgresql"), ("postgres", "postgresql"),
 ("mongodb", "mongodb"), ("mongo", "mongodb"), ("mysql", "mysql"),
 ("sqlite", "sqlite"), ("kubernetes", "kubernetes"), ("docker", "docker"),
 ("github", "github"), ("nodejs", "nodejs"), ("node", "nodejs"),
 ("express", "express"), ("django", "django"), ("flask", "flask"),
 ("fastapi", "fastapi"), ("spring", "spring"), ("angular", "angular"),
 ("vue", "vue"), ("figma", "figma"), ("firebase", "firebase"),
 ("supabase", "supabase"), ("graphql", "graphql"), ("redux", "redux"),
 ("amazonwebservices", "aws"), ("aws", "aws"), ("azure", "azure"),
 ("googlecloud", "gcp"), ("gcp", "gcp"), ("tensorflow", "tensorflow"),
 ("pytorch", "pytorch"), ("opencv", "opencv"),
 ("scikitlearn", "scikitlearn"), ("pandas", "pandas"), ("numpy", "numpy"),
 ("langchain", "langchain"), ("prisma", "prisma"), ("kafka", "kafka"),
 ("android", "android"), ("kotlin", "kotlin"), ("swift", "swift"),
 ("rust", "rust"), ("ruby", "ruby"), ("php", "php"), ("python", "python"),
 ("java", "java"), ("html", "html"), ("sass", "sass"),
 ("bootstrap", "bootstrap"), ("css", "css"), ("linux", "linux"),
 ("redis", "redis"), ("git", "git"), ("sql", "sql"),
 ("restapi", "restapi"), ("api", "restapi"),
]
_FALLBACK_COLORS = ["#2563eb", "#7c3aed", "#db2777", "#ea580c",
                    "#059669", "#0891b2", "#4f46e5", "#b45309"]

def _tech_key(skill):
    """Canonical badge key for a skill string, or '' for the fallback chip.

    Token-based matching: a needle must be a whole token (or a token with
    a known suffix like js/css/ui), so "Digital" never matches Git and
    "Capital" never matches API.
    """
    raw = str(skill or "").strip().lower()
    if raw in ("c++", "c ++"):
        return "cplusplus"
    if raw in ("c#", "c #"):
        return "csharp"
    norm = re.sub(r"[^a-z0-9+#]", "", raw)
    norm = re.sub(r"(?<=[a-z])\d+$", "", norm)  # React 18 / HTML5 -> react/html
    if norm in _TECH_BADGES:
        return norm
    if norm in _TECH_ALIASES:
        return _TECH_ALIASES[norm]
    needles = dict(_TECH_CONTAINS)
    if norm in needles:  # joined multi-word, e.g. googlecloud, amazonwebservices
        return needles[norm]
    tokens = [re.sub(r"(?<=[a-z])\d+$", "", t)
              for t in re.findall(r"[a-z0-9+#]+", raw)]
    for tok in tokens:
        if tok in _TECH_BADGES:
            return tok
        if tok in _TECH_ALIASES:
            return _TECH_ALIASES[tok]
        if tok in needles:
            return needles[tok]
        for needle, key in _TECH_CONTAINS:
            if tok.startswith(needle) and tok[len(needle):] in ("js", "css", "ui", "db", "sql"):
                return key
    return ""

def _tech_badge(skill, cls="tech-badge", decorative=False):
    """Recognizable inline-SVG badge for one skill (offline, no CDN).

    decorative=True renders it aria-hidden with no role/label, for purely
    visual repeats (e.g. floating hero badges) whose skill names are
    already announced in the skills section.
    """
    label = str(skill or "").strip() or "Skill"
    key = _tech_key(label)
    if key:
        inner = _TECH_BADGES[key]
    else:
        key = "fallback"
        words = re.findall(r"[A-Za-z0-9]+", label)
        initials = "".join(w[0] for w in words[:2]).upper() or "?"
        color = _FALLBACK_COLORS[sum(ord(c) for c in label.lower())
                                 % len(_FALLBACK_COLORS)]
        inner = (f'<rect x="4" y="4" width="40" height="40" rx="11" fill="{color}"/>'
                 + _tb_text(escape(initials), 24, 32, 17, "#fff"))
    a11y = ('aria-hidden="true"' if decorative
            else f'role="img" aria-label="{escape(label)}"')
    return (f'<svg class="{cls}" data-tech="{key}" viewBox="0 0 48 48" '
            f'{a11y} focusable="false">{inner}</svg>')

CHART_COLORS=["var(--a1)","var(--a2)","var(--a3)","#f59e0b","#10b981","#ec4899","#06b6d4","#84cc16"]

def _charts(p, groups):
    """Honest charts from real resume counts only: skill-category donut + bars."""
    cats=[(k,len(v)) for k,v in groups.items() if v]
    if not cats:
        return ""
    total=sum(c for _,c in cats) or 1
    # donut via stroke-dasharray segments on circle r=70, circumference ~439.8
    import math
    C=2*math.pi*70; off=0; segs=""; legend=""
    for i,(k,c) in enumerate(cats):
        frac=c/total; col=CHART_COLORS[i%len(CHART_COLORS)]
        gap=2.5 if len(cats)>1 else 0
        segs+=f'<circle cx="90" cy="90" r="70" fill="none" stroke="{col}" stroke-width="26" stroke-dasharray="{max(frac*C-gap,0.5):.1f} {C:.1f}" stroke-dashoffset="{-off*C:.1f}" transform="rotate(-90 90 90)"><title>{escape(k)}: {c} skills ({round(frac*100)}%)</title></circle>'
        off+=frac
        legend+=f'<li><span class="dotc" style="background:{col}"></span>{escape(k)} <b>{c}</b> <span class="muted">({round(frac*100)}%)</span></li>'
    sr_rows="".join(f"<tr><th scope=\"row\">{escape(k)}</th><td>{c}</td><td>{round(c/total*100)}%</td></tr>" for k,c in cats)
    sr_table=(f'<table class="sr-only"><caption>Skills by category</caption>'
              f'<thead><tr><th scope="col">Category</th><th scope="col">Skills</th><th scope="col">Share</th></tr></thead>'
              f'<tbody>{sr_rows}</tbody></table>')
    donut=(f'<div class="chart-card"><h3>Skills by category</h3>{sr_table}<div class="donut-wrap">' 
           f'<svg viewBox="0 0 180 180" class="donut" role="img" aria-label="Skill category chart">{segs}'
           f'<text x="90" y="86" text-anchor="middle" class="donut-num">{total}</text>'
           f'<text x="90" y="106" text-anchor="middle" class="donut-lab">skills</text></svg>'
           f'<ul class="legend">{legend}</ul></div></div>')
    mx=max(c for _,c in cats)
    bars="".join(
        f'<div class="bar-row"><span class="bar-lab">{escape(k)}</span>'
        f'<span class="bar-track"><span class="bar-fill" style="width:{round(c/mx*100)}%;background:{CHART_COLORS[i%len(CHART_COLORS)]}"></span></span>'
        f'<b>{c}</b></div>' for i,(k,c) in enumerate(cats))
    comp=[("Skills",len(p.get("skills",[]))),("Projects",len(p.get("projects",[]))),
          ("Experience",len(p.get("experience",[]))),("Achievements",len(p.get("certifications",[])))]
    comp=[x for x in comp if x[1]]
    cmx=max((c for _,c in comp),default=1)
    cbars="".join(
        f'<div class="bar-row"><span class="bar-lab">{escape(k)}</span>'
        f'<span class="bar-track"><span class="bar-fill" style="width:{round(c/cmx*100)}%"></span></span><b>{c}</b></div>'
        for k,c in comp)
    return (f'<div class="charts">{donut}'
            f'<div class="chart-card"><h3>Category strength</h3>{bars}'
            f'<h3 style="margin-top:22px">Profile at a glance</h3>'
            f'<p class="muted chart-note">Counts of entries in each resume section.</p>{cbars}</div></div>')


def _valid_photo(p):
    photo = p.get("photo", "")
    return photo if isinstance(photo, str) and _DATA_URI.match(photo) else ""


def _top_skills(p, limit=5):
    """Candidate's actual top skills, in resume order, de-duplicated by
    badge identity so e.g. React + React.js never float twice."""
    out, seen = [], set()
    for s in p.get("skills", []):
        label = str(s or "").strip()
        if not label:
            continue
        key = _tech_key(label) or re.sub(r"[^a-z0-9]", "", label.lower())
        if key in seen:
            continue
        seen.add(key)
        out.append(label)
        if len(out) >= limit:
            break
    return out


def _floating_badges(p):
    """Decorative tech badges floating around the hero photo/avatar.

    Purely visual repeat of the top skills (named in the skills section),
    so the whole cluster is aria-hidden and non-interactive.
    """
    top = _top_skills(p, 5)
    if not top:
        return ""
    return ('<div class="floating-badges" aria-hidden="true">'
            + "".join(
                f'<span class="float-badge float-badge-{i}">'
                f'{_tech_badge(s, "tech-badge float-badge-icon", decorative=True)}</span>'
                for i, s in enumerate(top, 1))
            + '<span class="float-spark float-spark-1"></span>'
              '<span class="float-spark float-spark-2"></span></div>')


def _short(text, limit=64):
    text = " ".join(str(text or "").split())
    if len(text) <= limit:
        return text
    cut = text[:max(limit - 1, 0)].rsplit(" ", 1)[0].rstrip(" ,;-")
    return (cut or text[:max(limit - 1, 0)]) + "…"


def _count_rows(p):
    """Real resume counts only: (count, label, icon) per non-empty section."""
    rows = []
    for key, label, icon in (("skills", "Technical skills", "code"),
                             ("projects", "Projects", "folder"),
                             ("experience", "Experience entries", "briefcase"),
                             ("education", "Education entries", "cap"),
                             ("certifications", "Achievements", "award")):
        n = len(p.get(key) or [])
        if n:
            rows.append((n, label, icon))
    return rows


def _about_features(p):
    """Up to 3 truthful feature rows for the about section, derived from
    real counts plus the first actual entry/skill names as the sub-line."""
    feats = []
    skills = [str(s).strip() for s in p.get("skills", []) if str(s).strip()]
    if skills:
        shown = _top_skills(p, 3)
        sub = ", ".join(shown) + (" and more" if len(skills) > len(shown) else "")
        feats.append(("bulb",
                      f'{len(skills)} technical skill{"s" if len(skills) != 1 else ""}',
                      sub))
    for key, icon, singular, plural in (
            ("projects", "rocket", "project", "projects"),
            ("experience", "chart", "experience entry", "experience entries"),
            ("education", "cap", "education entry", "education entries"),
            ("certifications", "award", "achievement", "achievements")):
        entries = p.get(key) or []
        if entries:
            n = len(entries)
            feats.append((icon, f"{n} {plural if n != 1 else singular}",
                          _short(_entry(entries[0])[0])))
    feats = feats[:3]
    if not feats:
        return ""
    return ('<ul class="about-features">' + "".join(
        f'<li class="about-feature"><span class="about-feature-ic">'
        f'{_icon(icon, "ic about-feature-icon")}</span>'
        f'<span class="about-feature-text"><b>{escape(title)}</b>'
        + (f'<small>{escape(sub)}</small>' if sub else "")
        + "</span></li>"
        for icon, title, sub in feats) + "</ul>")


def _stats_band(p):
    """Icon stats band above the CTA band — real section counts only,
    never invented percentages, years or availability claims."""
    rows = _count_rows(p)
    if not rows:
        return ""
    return ('<div class="stats-band" aria-label="Profile counts">' + "".join(
        f'<div class="stats-band-item"><span class="stats-band-ic">'
        f'{_icon(icon, "ic stats-band-icon")}</span>'
        f'<span class="stats-band-text">'
        f'<strong data-count="{n}">{n}</strong><span>{escape(label)}</span>'
        f'</span></div>'
        for n, label, icon in rows) + "</div>")


def _project_kind(text):
    """Classify a project by whole words/phrases only, so "Dashboard"
    is not kanban (board) and "Domain"/"Email" are not AI. Domain rules
    run before generic ones, so an agriculture AI project is agri (not
    ai) and a face-recognition attendance system is vision."""
    x = " " + re.sub(r"[^a-z0-9]+", " ", str(text or "").lower()) + " "
    words = set(x.split())
    if any((" " + k + " ") in x for k in
           ("machine learning", "deep learning", "neural network")):
        return "ai"
    rules = [(("agri", "agrisense", "agriculture", "farm", "farming", "crop", "plant", "soil", "leaf", "irrigation", "harvest"), "agri"),
    (("attendance", "face", "facial", "biometric", "recognition"), "vision"),
    (("trello", "trelloban", "kanban", "task", "board", "todo", "project manager", "workflow"), "kanban"),
    (("iot", "sensor", "sensors", "smart home", "arduino", "raspberry", "embedded", "telemetry"), "iot"),
    (("security", "cyber", "encryption", "authentication", "fraud", "password manager"), "security"),
    (("travel", "hotel", "flight", "booking", "trip", "tourism"), "travel"),
    (("music", "audio", "song", "playlist", "podcast"), "music"),
    (("video", "streaming", "movie", "movies", "cinema"), "video"),
    (("game", "gaming", "chess", "snake", "puzzle"), "game"),
    (("blockchain", "crypto", "nft", "web3", "ethereum"), "blockchain"),
    (("shop", "cart", "commerce", "store", "food", "restaurant", "delivery", "ecommerce"), "commerce"),
    (("chat", "chatbot", "message", "messaging", "social", "forum"), "chat"),
    (("mobile", "android", "ios", "flutter", "react native"), "mobile"),
    (("health", "medical", "hospital", "fitness", "patient", "clinic"), "health"),
    (("learn", "learning", "education", "course", "quiz", "school", "student", "classroom"), "education"),
    (("devops", "kubernetes", "deployment", "cloud", "ci cd", "infrastructure"), "devops"),
    (("dashboard", "analytics", "chart", "data", "metric", "metrics", "finance", "expense", "bank", "banking", "stock", "trading"), "dashboard"),
    (("api", "backend", "server", "microservice", "microservices", "database"), "backend"),
    (("ai", "ml", "machine learning", "vision", "model", "nlp", "prediction", "predictive"), "ai"),
    (("weather", "forecast", "climate"), "weather")]
    for keys, kind in rules:
        for k in keys:
            if (" " + k + " ") in x if " " in k else k in words:
                return kind
    return "web"


# Domain presentation for the auto-generated project visual: a dashboard
# label plus three KPI panel labels. Labels only — never invented numbers,
# statistics or claims about the project.
_PROJECT_VISUAL_LABELS = {
    "agri": ("Crop analytics", ("Crop health", "Irrigation", "Weather"), "IoT telemetry \u00b7 AI prediction"),
    "vision": ("Face recognition", ("Attendance", "Face scan", "Records"), "Live verification"),
    "kanban": ("Task board", ("To do", "In progress", "Done"), "Team workflow"),
    "iot": ("IoT monitoring", ("Devices", "Sensors", "Alerts"), "Live telemetry"),
    "security": ("Security console", ("Access", "Threats", "Audit"), "Protection status"),
    "travel": ("Travel planner", ("Trips", "Bookings", "Explore"), "Journey overview"),
    "music": ("Music player", ("Tracks", "Playlists", "Queue"), "Now playing"),
    "video": ("Video streaming", ("Library", "Player", "Queue"), "Watch overview"),
    "game": ("Game interface", ("Levels", "Players", "Progress"), "Game overview"),
    "blockchain": ("Web3 dashboard", ("Wallet", "Blocks", "Transactions"), "Chain activity"),
    "commerce": ("Storefront", ("Orders", "Products", "Cart"), "Sales overview"),
    "chat": ("Messaging", ("Chats", "Messages", "Community"), "Conversation activity"),
    "mobile": ("Mobile app", ("Screens", "Activity", "Settings"), "App overview"),
    "health": ("Health dashboard", ("Vitals", "Activity", "Records"), "Wellness overview"),
    "education": ("Learning platform", ("Courses", "Lessons", "Progress"), "Learning overview"),
    "devops": ("Cloud console", ("Deploys", "Services", "Pipelines"), "System status"),
    "dashboard": ("Analytics", ("Overview", "Trends", "Reports"), "Insights"),
    "backend": ("API console", ("Requests", "Services", "Database"), "System activity"),
    "ai": ("AI workspace", ("Models", "Predictions", "Data"), "Model activity"),
    "weather": ("Weather insights", ("Forecast", "Rain", "Wind"), "Conditions"),
    "web": ("Web application", ("Pages", "Performance", "Content"), "Site overview"),
}


def _project_cover_art(title, tech="", details=None):
    """Auto-generated, project-specific dashboard visual for EVERY project.

    Generated procedurally at render time from the project's own name,
    description and tech stack — no external image service, no network,
    no API key — and embedded inline as SVG, so it is the default cover
    in the live preview and survives in the downloaded standalone HTML
    offline. A user-uploaded screenshot or a real GitHub screenshot still
    overrides it; the visual is honestly badged "Illustration" in the
    card and never presented as a real screenshot. The seed (title +
    tech + details) makes chart shapes, bars and hue variant unique per
    project while staying deterministic across renders/themes.
    """
    # Classify on name + description first (domain truth); tech stack is
    # only a fallback hint, so e.g. a web app built with Docker does not
    # get a DevOps visual and AgriSense-AI stays agriculture, not "AI".
    kind = _project_kind(" ".join([title] + list(details or [])))
    if kind == "web" and tech:
        kind = _project_kind(tech)
    import hashlib as _hl
    seed_src = "|".join([title, tech] + list(details or []))
    _digest = _hl.md5(seed_src.encode()).hexdigest()
    uid = re.sub(r"[^a-z0-9]", "", title.lower())[:18] or "project"
    uid = f"{kind}-{uid}-{_digest[:5]}"
    variant = int(_digest[:2], 16) % 4
    label, kpis, panel_title = _PROJECT_VISUAL_LABELS.get(
        kind, _PROJECT_VISUAL_LABELS["web"])
    # Seeded chart geometry: unique per project, identical on re-render.
    nums = [int(_digest[i:i + 2], 16) for i in range(0, 32, 2)]
    pts = " ".join(f"{452 + i * 22},{300 - (n % 64)}" for i, n in enumerate(nums[:7]))
    bars = "".join(
        f'<rect x="{452 + i * 22}" y="{356 - 14 - (n % 34)}" width="13" '
        f'height="{14 + (n % 34)}" rx="4" fill="var(--a{1 + i % 3})" opacity=".85"/>'
        for i, n in enumerate(nums[7:14]))
    kpi_cards = ""
    for i, kpi in enumerate(kpis):
        kx = 112 + i * 168
        spark = " ".join(
            f"{kx + 14 + j * 26},{128 - (nums[(i * 5 + j) % 16] % 22)}"
            for j in range(5))
        kpi_cards += (
            f'<rect x="{kx}" y="84" width="152" height="56" rx="14" fill="var(--panel)" '
            f'fill-opacity=".9" stroke="var(--line)"/>'
            f'<circle cx="{kx + 20}" cy="104" r="7" fill="var(--a{1 + i % 3})"/>'
            f'<text x="{kx + 34}" y="109" font-size="14" font-weight="700" '
            f'fill="var(--text)">{escape(kpi)}</text>'
            f'<polyline points="{spark}" fill="none" stroke="var(--a{1 + i % 3})" '
            f'stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    scenes = {
 "agri": '<circle cx="262" cy="34" r="22" fill="var(--a2)"/><ellipse cx="70" cy="36" rx="34" ry="16" fill="var(--panel)" fill-opacity=".9"/><ellipse cx="96" cy="30" rx="24" ry="13" fill="var(--panel)" fill-opacity=".9"/><path d="M0 138Q80 104 160 132T320 122v78H0Z" fill="var(--a3)" opacity=".55"/><path d="M0 166q90-32 180-8t140-4v46H0Z" fill="var(--a1)" opacity=".45"/><g stroke="var(--text)" stroke-opacity=".4" stroke-width="3"><path d="M20 196l70-52M84 200l58-56M196 200l50-54M254 196l46-48"/></g><g><path d="M86 150c0-26 2-44 0-64" stroke="var(--text)" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M86 108c-24 3-38-11-41-31 24-2 38 11 41 31Zm0-17c21-8 30-24 28-42-21 6-30 21-28 42Z" fill="var(--a2)"/><path d="M196 156c0-22 2-38 0-56" stroke="var(--text)" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M196 120c-20 3-32-9-35-26 20-1 32 10 35 26Zm0-14c18-7 25-20 24-36-18 5-25 18-24 36Z" fill="var(--a1)"/></g><g fill="var(--a3)"><path d="M138 62c6 9 9 14 9 19a9 9 0 1 1-18 0c0-5 3-10 9-19Z"/><path d="M164 78c5 7 7 11 7 15a7 7 0 1 1-14 0c0-4 2-8 7-15Z"/></g><g><circle cx="42" cy="118" r="7" fill="var(--a1)"/><path d="M32 106a14 14 0 0 1 20 0M26 96a24 24 0 0 1 32 0" fill="none" stroke="var(--a1)" stroke-width="4" stroke-linecap="round"/><circle cx="282" cy="112" r="7" fill="var(--a2)"/><path d="M272 100a14 14 0 0 1 20 0M266 90a24 24 0 0 1 32 0" fill="none" stroke="var(--a2)" stroke-width="4" stroke-linecap="round"/></g><rect x="214" y="140" width="92" height="48" rx="13" fill="var(--panel)" fill-opacity=".9"/><path d="M228 174l16-18 14 9 22-24" fill="none" stroke="var(--a1)" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="280" cy="141" r="5" fill="var(--a3)"/>',
 "vision": '<rect x="104" y="24" width="112" height="152" rx="28" fill="var(--panel)" fill-opacity=".75"/><circle cx="160" cy="88" r="42" fill="var(--a2)"/><circle cx="144" cy="80" r="6" fill="var(--bg)"/><circle cx="176" cy="80" r="6" fill="var(--bg)"/><path d="M140 108q20 16 40 0" fill="none" stroke="var(--bg)" stroke-width="6" stroke-linecap="round"/><path d="M84 52V34a10 10 0 0 1 10-10h18M208 24h18a10 10 0 0 1 10 10v18M236 148v18a10 10 0 0 1-10 10h-18M112 176H94a10 10 0 0 1-10-10v-18" fill="none" stroke="var(--a1)" stroke-width="7" stroke-linecap="round"/><path d="M84 104h152" stroke="var(--a3)" stroke-width="4" stroke-dasharray="8 7"/><g><rect x="24" y="128" width="86" height="24" rx="12" fill="var(--panel)" fill-opacity=".9"/><circle cx="40" cy="140" r="7" fill="var(--a1)"/><path d="m36 140 3 3 6-6" fill="none" stroke="var(--bg)" stroke-width="3" stroke-linecap="round"/><path d="M54 140h42" stroke="var(--text)" stroke-opacity=".55" stroke-width="5" stroke-linecap="round"/><rect x="212" y="44" width="86" height="24" rx="12" fill="var(--panel)" fill-opacity=".9"/><circle cx="228" cy="56" r="7" fill="var(--a2)"/><path d="m224 56 3 3 6-6" fill="none" stroke="var(--bg)" stroke-width="3" stroke-linecap="round"/><path d="M242 56h42" stroke="var(--text)" stroke-opacity=".55" stroke-width="5" stroke-linecap="round"/></g>',
 "kanban": '<g><rect x="34" y="34" width="76" height="138" rx="16" fill="var(--panel)" fill-opacity=".85"/><rect x="122" y="34" width="76" height="138" rx="16" fill="var(--panel)" fill-opacity=".7"/><rect x="210" y="34" width="76" height="138" rx="16" fill="var(--panel)" fill-opacity=".85"/></g><g fill="var(--a1)"><rect x="48" y="54" width="48" height="34" rx="9"/><rect x="136" y="54" width="48" height="48" rx="9" opacity=".75"/><rect x="224" y="54" width="48" height="28" rx="9"/></g><g fill="var(--a2)"><rect x="48" y="100" width="48" height="28" rx="9"/><rect x="224" y="94" width="48" height="42" rx="9"/></g><rect x="136" y="114" width="48" height="30" rx="9" fill="var(--a3)"/><g fill="var(--bg)"><circle cx="60" cy="66" r="5"/><circle cx="148" cy="66" r="5"/><circle cx="236" cy="66" r="5"/></g><path d="M48 146h48M224 150h48" stroke="var(--text)" stroke-opacity=".5" stroke-width="6" stroke-linecap="round"/>',
 "iot": '<circle cx="160" cy="100" r="34" fill="var(--a1)"/><path d="M160 84v32M144 100h32" stroke="var(--bg)" stroke-width="7" stroke-linecap="round"/><g stroke="var(--a2)" stroke-width="4" fill="none"><path d="M160 66 74 48M160 84l-84 44M160 116l72 40M160 76l84-28M160 124l-18 54"/></g><g fill="var(--panel)" stroke="var(--a2)" stroke-width="3"><circle cx="66" cy="46" r="20"/><circle cx="66" cy="134" r="20"/><circle cx="242" cy="162" r="20"/><circle cx="252" cy="44" r="20"/><circle cx="140" cy="186" r="16"/></g><g fill="var(--a3)"><circle cx="66" cy="46" r="7"/><circle cx="66" cy="134" r="7"/><circle cx="242" cy="162" r="7"/><circle cx="252" cy="44" r="7"/><circle cx="140" cy="186" r="6"/></g><path d="M48 30a24 24 0 0 1 36 0M234 28a24 24 0 0 1 36 0" fill="none" stroke="var(--a1)" stroke-width="4" stroke-linecap="round"/>',
 "security": '<path d="M160 22l74 26v54c0 48-32 78-74 96-42-18-74-48-74-96V48Z" fill="var(--panel)" fill-opacity=".9" stroke="var(--a1)" stroke-width="5"/><path d="M160 42l54 19v42c0 36-24 59-54 74-30-15-54-38-54-74V61Z" fill="var(--a1)" opacity=".28"/><rect x="132" y="98" width="56" height="44" rx="12" fill="var(--a1)"/><path d="M144 98V82a16 16 0 0 1 32 0v16" fill="none" stroke="var(--a2)" stroke-width="8"/><circle cx="160" cy="118" r="8" fill="var(--bg)"/><path d="M160 124v10" stroke="var(--bg)" stroke-width="6" stroke-linecap="round"/><g fill="var(--a3)"><circle cx="52" cy="62" r="9"/><circle cx="268" cy="62" r="9"/><circle cx="52" cy="150" r="9"/><circle cx="268" cy="150" r="9"/></g>',
 "travel": '<path d="M28 158c56-64 104-18 150-58 34-30 72-34 114-20" fill="none" stroke="var(--a1)" stroke-width="6" stroke-dasharray="12 10" stroke-linecap="round"/><circle cx="34" cy="152" r="13" fill="var(--a2)"/><path d="M282 52c14 0 24 10 24 23 0 18-24 38-24 38s-24-20-24-38c0-13 10-23 24-23Z" fill="var(--a3)"/><circle cx="282" cy="75" r="9" fill="var(--bg)"/><path d="M118 66l74-28-20 62-16-24-30 10 12-18Z" fill="var(--a1)"/><g fill="var(--panel)" fill-opacity=".92"><rect x="36" y="36" width="88" height="52" rx="14"/><rect x="196" y="132" width="96" height="52" rx="14"/></g><path d="M52 58h56M52 74h36M212 154h64M212 170h40" stroke="var(--a2)" stroke-width="6" stroke-linecap="round"/><circle cx="160" cy="176" r="10" fill="var(--a1)"/>',
 "music": '<circle cx="128" cy="104" r="66" fill="var(--panel)" fill-opacity=".92"/><circle cx="128" cy="104" r="44" fill="none" stroke="var(--a1)" stroke-width="5" opacity=".6"/><circle cx="128" cy="104" r="20" fill="var(--a1)"/><circle cx="128" cy="104" r="7" fill="var(--bg)"/><g fill="var(--a2)"><rect x="218" y="76" width="12" height="52" rx="6"/><rect x="240" y="58" width="12" height="70" rx="6" opacity=".8"/><rect x="262" y="88" width="12" height="40" rx="6" opacity=".65"/><rect x="284" y="68" width="12" height="60" rx="6"/></g><path d="M218 158h84" stroke="var(--text)" stroke-opacity=".5" stroke-width="6" stroke-linecap="round"/><circle cx="244" cy="158" r="9" fill="var(--a3)"/><path d="M52 44q14-12 28 0M40 30q26-20 52 0" fill="none" stroke="var(--a3)" stroke-width="5" stroke-linecap="round"/>',
 "video": '<rect x="36" y="34" width="248" height="132" rx="20" fill="var(--panel)" fill-opacity=".92"/><circle cx="160" cy="100" r="34" fill="var(--a1)"/><path d="M150 84l30 16-30 16Z" fill="var(--bg)"/><path d="M56 184h208" stroke="var(--text)" stroke-opacity=".4" stroke-width="7" stroke-linecap="round"/><path d="M56 184h118" stroke="var(--a2)" stroke-width="7" stroke-linecap="round"/><circle cx="174" cy="184" r="9" fill="var(--a3)"/><g fill="var(--a2)"><rect x="56" y="52" width="44" height="28" rx="8" opacity=".75"/><rect x="220" y="52" width="44" height="28" rx="8" opacity=".55"/></g>',
 "game": '<rect x="52" y="58" width="216" height="104" rx="52" fill="var(--panel)" fill-opacity=".92"/><path d="M104 92v40M84 112h40" stroke="var(--a1)" stroke-width="11" stroke-linecap="round"/><g><circle cx="216" cy="94" r="12" fill="var(--a2)"/><circle cx="244" cy="120" r="12" fill="var(--a3)"/><circle cx="188" cy="120" r="12" fill="var(--a1)"/><circle cx="216" cy="146" r="12" fill="var(--a2)" opacity=".7"/></g><g fill="var(--a3)"><path d="M160 22l6 14 15 2-11 10 3 15-13-8-13 8 3-15-11-10 15-2Z"/><circle cx="54" cy="38" r="7"/><circle cx="272" cy="36" r="7"/></g><path d="M128 184h64" stroke="var(--text)" stroke-opacity=".5" stroke-width="7" stroke-linecap="round"/>',
 "blockchain": '<g stroke="var(--a2)" stroke-width="5"><path d="M96 66l64 34 64-34M160 100v62M96 66v62l64 34 64-34V66"/></g><path d="M160 28l64 38-64 34-64-34Z" fill="var(--a1)" opacity=".85"/><path d="M96 66l64 34v62l-64-34Z" fill="var(--a2)" opacity=".65"/><path d="M224 66l-64 34v62l64-34Z" fill="var(--a3)" opacity=".7"/><g fill="var(--panel)" stroke="var(--a1)" stroke-width="3"><circle cx="52" cy="52" r="17"/><circle cx="272" cy="52" r="17"/><circle cx="52" cy="158" r="17"/><circle cx="272" cy="158" r="17"/></g><g fill="var(--a1)"><circle cx="52" cy="52" r="6"/><circle cx="272" cy="52" r="6"/><circle cx="52" cy="158" r="6"/><circle cx="272" cy="158" r="6"/></g>',
 "commerce": '<path d="M58 58h34l18 92h126l20-72H92" fill="none" stroke="var(--text)" stroke-width="9" stroke-linejoin="round"/><path d="M96 92h148l-10 42H106Z" fill="var(--a1)" opacity=".85"/><circle cx="126" cy="172" r="15" fill="var(--a2)"/><circle cx="222" cy="172" r="15" fill="var(--a2)"/><rect x="196" y="24" width="82" height="54" rx="16" fill="var(--panel)" fill-opacity=".88"/><path d="M214 51h46M214 64h30" stroke="var(--a1)" stroke-width="6" stroke-linecap="round"/><circle cx="72" cy="42" r="20" fill="var(--a3)"/><path d="M72 30v24M63 37q9-7 18 0M63 47q9 7 18 0" stroke="var(--bg)" stroke-width="4" fill="none"/>',
 "chat": '<rect x="38" y="42" width="158" height="82" rx="24" fill="var(--a1)"/><path d="m74 122-8 34 48-32" fill="var(--a1)"/><rect x="128" y="96" width="154" height="72" rx="24" fill="var(--panel)" fill-opacity=".92"/><path d="m248 166 8 30-46-28" fill="var(--panel)"/><g fill="var(--bg)"><circle cx="78" cy="82" r="9"/><circle cx="116" cy="82" r="9"/><circle cx="154" cy="82" r="9"/></g><path d="M156 124h92M156 144h62" stroke="var(--a2)" stroke-width="7" stroke-linecap="round"/><circle cx="272" cy="48" r="22" fill="var(--a3)"/><path d="m262 48 7 7 14-15" fill="none" stroke="var(--bg)" stroke-width="5" stroke-linecap="round"/>',
 "mobile": '<rect x="118" y="16" width="92" height="172" rx="26" fill="var(--panel)" stroke="var(--a1)" stroke-width="5"/><rect x="132" y="42" width="64" height="42" rx="14" fill="var(--a1)"/><g fill="var(--a2)"><rect x="132" y="98" width="64" height="14" rx="7"/><rect x="132" y="122" width="46" height="14" rx="7" opacity=".7"/></g><circle cx="164" cy="164" r="10" fill="var(--a3)"/><circle cx="72" cy="72" r="30" fill="var(--a3)" opacity=".8"/><circle cx="252" cy="126" r="38" fill="var(--a2)" opacity=".65"/><path d="M58 72h28M72 58v28M236 126h32M252 110v32" stroke="var(--bg)" stroke-width="6" stroke-linecap="round"/>',
 "health": '<path d="M160 168S58 118 58 66c0-28 22-46 46-46 24 0 42 14 56 34 14-20 32-34 56-34 24 0 46 18 46 46 0 52-102 102-102 102Z" fill="var(--a1)"/><path d="M82 96h42l14-28 24 52 16-24h62" fill="none" stroke="var(--bg)" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/><circle cx="264" cy="44" r="24" fill="var(--a2)"/><path d="M264 30v28M250 44h28" stroke="var(--bg)" stroke-width="7" stroke-linecap="round"/>',
 "education": '<path d="M160 52C128 30 82 28 48 42v118c34-14 80-12 112 10 32-22 78-24 112-10V42c-34-14-80-12-112 10Z" fill="var(--panel)" fill-opacity=".92"/><path d="M160 52v118" stroke="var(--a1)" stroke-width="6"/><path d="M72 70q42-12 70 4M72 98q42-12 70 4M178 74q28-16 70-4M178 102q28-16 70-4" fill="none" stroke="var(--a2)" stroke-width="6" stroke-linecap="round"/><path d="m112 30 48-18 48 18-48 18Z" fill="var(--a1)"/><path d="M208 38v34" stroke="var(--a3)" stroke-width="6" stroke-linecap="round"/><circle cx="208" cy="80" r="8" fill="var(--a3)"/>',
 "devops": '<ellipse cx="138" cy="86" rx="66" ry="42" fill="var(--panel)" fill-opacity=".94"/><ellipse cx="196" cy="72" rx="52" ry="36" fill="var(--panel)" fill-opacity=".94"/><rect x="84" y="80" width="150" height="40" rx="20" fill="var(--panel)" fill-opacity=".94"/><g><rect x="58" y="140" width="62" height="34" rx="12" fill="var(--a1)"/><rect x="132" y="140" width="62" height="34" rx="12" fill="var(--a2)" opacity=".85"/><rect x="206" y="140" width="62" height="34" rx="12" fill="var(--a3)" opacity=".85"/></g><path d="M120 157h12M194 157h12M160 120v20" stroke="var(--text)" stroke-opacity=".55" stroke-width="5"/><g fill="var(--bg)"><circle cx="80" cy="157" r="6"/><circle cx="154" cy="157" r="6"/><circle cx="228" cy="157" r="6"/></g><path d="M138 66l16 16-16 16M182 66l-16 16 16 16" fill="none" stroke="var(--a1)" stroke-width="6" stroke-linecap="round"/>',
 "dashboard": '<rect x="34" y="30" width="252" height="142" rx="20" fill="var(--panel)" fill-opacity=".88"/><path d="M34 62h252" stroke="var(--line)" stroke-width="3"/><g fill="var(--a1)"><rect x="58" y="116" width="28" height="38" rx="7"/><rect x="100" y="94" width="28" height="60" rx="7" opacity=".8"/><rect x="142" y="106" width="28" height="48" rx="7" opacity=".65"/></g><path d="M196 142l28-34 24 18 34-48" fill="none" stroke="var(--a2)" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><circle cx="282" cy="78" r="8" fill="var(--a3)"/><circle cx="224" cy="108" r="7" fill="var(--a3)"/><path d="M58 82h70M58 96h44" stroke="var(--text)" stroke-opacity=".55" stroke-width="6" stroke-linecap="round"/>',
 "backend": '<g fill="var(--panel)" fill-opacity=".9"><rect x="54" y="38" width="212" height="46" rx="16"/><rect x="54" y="96" width="212" height="46" rx="16"/></g><g fill="var(--a1)"><circle cx="84" cy="61" r="10"/><circle cx="84" cy="119" r="10" opacity=".75"/></g><path d="M112 56h92M112 72h58M112 114h92M112 130h58" stroke="var(--text)" stroke-opacity=".55" stroke-width="6" stroke-linecap="round"/><path d="M160 84v12M92 142v18h136v-18" fill="none" stroke="var(--a2)" stroke-width="6"/><circle cx="92" cy="168" r="12" fill="var(--a3)"/><circle cx="160" cy="168" r="12" fill="var(--a1)"/><circle cx="228" cy="168" r="12" fill="var(--a2)"/>',
 "ai": '<circle cx="160" cy="100" r="58" fill="var(--panel)" fill-opacity=".9"/><circle cx="160" cy="100" r="34" fill="var(--a1)"/><g stroke="var(--a2)" stroke-width="5"><path d="M160 42V18M160 182v-24M102 100H72M248 100h-30M119 59 98 38M222 141l21 21M201 59l21-21M98 162l21-21"/></g><g fill="var(--a3)"><circle cx="160" cy="14" r="10"/><circle cx="160" cy="188" r="10"/><circle cx="66" cy="100" r="10"/><circle cx="254" cy="100" r="10"/><circle cx="94" cy="34" r="8"/><circle cx="226" cy="166" r="8"/><circle cx="226" cy="34" r="8"/><circle cx="94" cy="166" r="8"/></g><circle cx="146" cy="92" r="7" fill="var(--bg)"/><circle cx="174" cy="92" r="7" fill="var(--bg)"/><path d="M142 116q18 14 36 0" fill="none" stroke="var(--bg)" stroke-width="6" stroke-linecap="round"/>',
 "weather": '<circle cx="104" cy="70" r="36" fill="var(--a2)"/><g stroke="var(--a2)" stroke-width="6" stroke-linecap="round"><path d="M104 18v-8M58 34l-7-7M150 34l7-7M44 70H34M174 70h-10"/></g><ellipse cx="196" cy="112" rx="72" ry="38" fill="var(--panel)" fill-opacity=".95"/><ellipse cx="240" cy="94" rx="48" ry="32" fill="var(--panel)" fill-opacity=".95"/><g stroke="var(--a1)" stroke-width="6" stroke-linecap="round"><path d="M164 162l-8 20M204 162l-8 20M244 162l-8 20"/></g><path d="M44 168h84M44 186h56" stroke="var(--a3)" stroke-width="7" stroke-linecap="round"/>',
 "web": '<rect x="38" y="30" width="244" height="142" rx="20" fill="var(--panel)" fill-opacity=".9"/><path d="M38 64h244" stroke="var(--line)" stroke-width="3"/><g fill="var(--a1)"><circle cx="60" cy="47" r="6"/><circle cx="80" cy="47" r="6" opacity=".7"/><circle cx="100" cy="47" r="6" opacity=".45"/></g><rect x="60" y="84" width="104" height="18" rx="9" fill="var(--a1)"/><path d="M60 120h132M60 140h96" stroke="var(--text)" stroke-opacity=".5" stroke-width="7" stroke-linecap="round"/><rect x="214" y="82" width="48" height="62" rx="16" fill="var(--a2)"/><path d="m228 100-12 13 12 13M248 100l12 13-12 13" fill="none" stroke="var(--bg)" stroke-width="5" stroke-linecap="round"/>',
    }
    shown_title = title.strip()
    if len(shown_title) > 26:
        shown_title = shown_title[:25].rstrip() + "\u2026"
    chip_w = 26 + len(label) * 8
    tech_line = ""
    if tech.strip():
        t = tech.strip()
        if len(t) > 24:
            t = t[:23].rstrip() + "\u2026"
        tech_line = (f'<text x="452" y="382" font-size="13" font-weight="600" '
                     f'fill="var(--muted)">{escape(t)}</text>')
    return (f'<svg class="cover-svg cover-{kind} cover-v{variant} generated-visual" '
      f'data-visual-kind="{kind}" viewBox="0 0 640 400" preserveAspectRatio="xMidYMid slice" '
      f'aria-hidden="true" focusable="false">'
      f'<defs><linearGradient id="{uid}" x1="0" y1="0" x2="1" y2="1">'
      f'<stop offset="0" stop-color="var(--a1)" stop-opacity=".42"/>'
      f'<stop offset=".55" stop-color="var(--a3)" stop-opacity=".24"/>'
      f'<stop offset="1" stop-color="var(--a2)" stop-opacity=".46"/></linearGradient></defs>'
      f'<rect width="640" height="400" fill="url(#{uid})"/>'
      '<circle cx="596" cy="22" r="110" fill="var(--a2)" opacity=".18"/>'
      '<circle cx="22" cy="384" r="96" fill="var(--a1)" opacity=".16"/>'
      '<rect x="28" y="24" width="584" height="352" rx="26" fill="var(--panel)" '
      'fill-opacity=".72" stroke="var(--line)"/>'
      '<g><circle cx="56" cy="52" r="7" fill="var(--a3)"/><circle cx="80" cy="52" r="7" '
      'fill="var(--a2)"/><circle cx="104" cy="52" r="7" fill="var(--a1)"/></g>'
      f'<text x="128" y="60" font-size="20" font-weight="800" fill="var(--text)">'
      f'{escape(shown_title)}</text>'
      f'<rect x="{612 - chip_w}" y="36" width="{chip_w}" height="30" rx="15" '
      f'fill="var(--a1)" fill-opacity=".9"/>'
      f'<text x="{612 - chip_w / 2:.0f}" y="56" font-size="14" font-weight="700" '
      f'text-anchor="middle" fill="var(--bg)">{escape(label)}</text>'
      '<g><rect x="44" y="84" width="52" height="268" rx="16" fill="var(--panel)" '
      'fill-opacity=".85" stroke="var(--line)"/>'
      '<circle cx="70" cy="112" r="11" fill="var(--a1)"/>'
      '<circle cx="70" cy="152" r="11" fill="var(--a2)" opacity=".8"/>'
      '<circle cx="70" cy="192" r="11" fill="var(--a3)" opacity=".8"/>'
      '<circle cx="70" cy="232" r="11" fill="var(--a1)" opacity=".55"/>'
      '<path d="M58 286h24M58 306h24M58 326h16" stroke="var(--text)" '
      'stroke-opacity=".45" stroke-width="6" stroke-linecap="round"/></g>'
      f'{kpi_cards}'
      '<rect x="112" y="154" width="316" height="214" rx="18" fill="var(--panel)" '
      'fill-opacity=".55" stroke="var(--line)"/>'
      f'<g transform="translate(110,161) scale(0.98)">{scenes[kind]}</g>'
      '<rect x="440" y="154" width="172" height="214" rx="18" fill="var(--panel)" '
      'fill-opacity=".85" stroke="var(--line)"/>'
      f'<text x="452" y="184" font-size="14" font-weight="700" fill="var(--text)">'
      f'{escape(panel_title)}</text>'
      '<g stroke="var(--text)" stroke-opacity=".14"><path d="M452 224h148M452 262h148M452 300h148"/></g>'
      f'<polyline points="{pts}" fill="none" stroke="var(--a1)" stroke-width="5" '
      f'stroke-linecap="round" stroke-linejoin="round"/>'
      f'{bars}{tech_line}</svg>')


def _normalize_skills(p):
    aliases={"react.js":"React","reactjs":"React","node":"Node.js","node.js":"Node.js","nodejs":"Node.js","node js":"Node.js","next":"Next.js","next.js":"Next.js","nextjs":"Next.js","js":"JavaScript","es6":"JavaScript","ts":"TypeScript","tailwind css":"Tailwind CSS","tailwindcss":"Tailwind CSS","tailwind":"Tailwind CSS","postgres":"PostgreSQL","postgre sql":"PostgreSQL","mongo":"MongoDB","mongo db":"MongoDB","html5":"HTML","css3":"CSS","rest api":"REST APIs","rest apis":"REST APIs","restful apis":"REST APIs","cpp":"C++","c plus plus":"C++","csharp":"C#","c sharp":"C#","golang":"Go","vue.js":"Vue","vuejs":"Vue","angular.js":"Angular","angularjs":"Angular","express.js":"Express","expressjs":"Express","amazon web services":"AWS","google cloud platform":"Google Cloud","ms excel":"Excel","microsoft excel":"Excel"}
    def canon(x):
        x=" ".join(str(x).split()).strip(" ,;")
        x=re.sub(r"\s*\((?:[A-Za-z+#.]{1,12})\)\s*$","",x).strip()
        x=aliases.get(x.lower(),x)
        return {"javascript":"JavaScript","typescript":"TypeScript","python":"Python","java":"Java","react":"React","flask":"Flask","django":"Django","sql":"SQL","html":"HTML","css":"CSS","git":"Git","github":"GitHub","docker":"Docker","kubernetes":"Kubernetes","aws":"AWS","mongodb":"MongoDB","postgresql":"PostgreSQL","mysql":"MySQL","redis":"Redis","linux":"Linux","tensorflow":"TensorFlow","pytorch":"PyTorch","opencv":"OpenCV","next.js":"Next.js","node.js":"Node.js","tailwind css":"Tailwind CSS","rest apis":"REST APIs","vue":"Vue","angular":"Angular","express":"Express","rust":"Rust","swift":"Swift","kotlin":"Kotlin","php":"PHP","ruby":"Ruby"}.get(x.lower(),x)
    def key(x):
        return re.sub(r"[^a-z0-9+#]","",x.lower())
    def clean(vals):
        out=[];seen=set()
        for v in vals or []:
            for piece in re.split(r"[,;\u2022|]",str(v)):
                x=canon(piece)
                if not x: continue
                k=key(x)
                if k and k not in seen: seen.add(k);out.append(x)
        return out
    p=dict(p);p["skills"]=clean(p.get("skills"))
    if p.get("skill_groups"):
        groups={};shown=set()
        for cat,vals in p["skill_groups"].items():
            vals=[v for v in clean(vals) if key(v) not in shown]
            shown.update(key(v) for v in vals)
            if vals: groups[cat]=vals
        leftovers=[v for v in p["skills"] if key(v) not in shown]
        if leftovers:
            groups["Additional Skills"]=leftovers
        p["skill_groups"]=groups
        if groups: p["skills"]=clean(sum(groups.values(),[]))
    return p

_ACRONYMS={"ai":"AI","ml":"ML","ai/ml":"AI/ML","ui":"UI","ux":"UX","ui/ux":"UI/UX","api":"API","sql":"SQL","aws":"AWS","gcp":"GCP","iot":"IoT","dsa":"DSA","html":"HTML","css":"CSS"}
def _canon_acronym(v):
    v=str(v or "").strip()
    return _ACRONYMS.get(v.lower(), re.sub(r"\b(ai|ml|ui|ux|api|sql|aws|iot)\b", lambda m:_ACRONYMS[m.group(1).lower()], v, flags=re.I))
def render_portfolio(p, theme="cream-gold", layout="modern"):
    p=_normalize_skills(p)
    theme = theme if theme in THEMES else "cream-gold"
    layout = layout if layout in LAYOUTS else "modern"
    _raw_name = str(p.get("name") or "").strip()
    # Missing name: never display an invented person ("Your Name").
    name_missing = (not _raw_name) or _raw_name.lower() in ("your name", "resume", "curriculum vitae")
    name = "Portfolio" if name_missing else _raw_name
    headline = str(p.get("headline") or "").strip()
    first = name.split()[0] if name.split() else name
    sections, nav = [], []

    def add(sid, label, kicker, title, inner):
        if inner:
            nav.append((sid, label))
            _sec_icons = {"about": "user", "skills": "code", "experience": "briefcase",
                          "projects": "folder", "education": "cap",
                          "certifications": "trophy", "contact": "mail"}
            sections.append(
                f'<section id="{sid}" class="reveal"><div class="sec-head">'
                f'<span class="kicker">{_icon(_sec_icons.get(sid, "layers"), "ic kic")}'
                f'<span class="k-num" aria-hidden="true"></span> &middot; {escape(kicker)}</span>'
                f'<h2>{escape(title)}</h2></div>{inner}</section>')

    # About: copy only. No illustration/photo placeholder reserving empty
    # space (the real photo, when uploaded, appears once in the hero).
    if p.get("about"):
        about_copy = ""
        if headline:
            about_copy += f'<p class="about-role">{escape(headline)}</p>'
        about_copy += f'<p class="lead">{_linkify(p["about"])}</p>'
        add("about", "About", "About", "About me",
            f'<div class="about-grid about-no-media"><div class="about-copy">{about_copy}</div></div>')
    stats_band = _stats_band(p)

    groups = {_canon_acronym(k): v for k, v in (p.get("skill_groups") or {}).items()}
    if not groups and p.get("skills"):
        groups = {"Technical Skills": p["skills"]}
    if groups:
        max_count = max((len(vals) for vals in groups.values() if vals), default=1)
        cards = "".join(
            f'<div class="card skill-card"><div class="card-top"><h3>{_icon(_cat_icon(cat), "ic card-ic")} {escape(_canon_acronym(cat))}</h3>'
            f'<span class="count-badge">{len(vals)}</span></div>'
            f'<div class="meter" aria-hidden="true"><span style="width:{round(len(vals) / max_count * 100)}%"></span></div>'
            '<div class="chips">'
            + "".join(f'<span class="chip">{_tech_badge(s, "tech-badge chip-badge")}{escape(s)}</span>' for s in vals) + "</div></div>"
            for cat, vals in groups.items() if vals)
        add("skills", "Skills", "Skills", "Technical skills",
            '<div class="skill-tools"><label class="sr-only" for="skillSearch">Filter skills</label>'
            '<input id="skillSearch" type="search" placeholder="Filter skills…" autocomplete="off">'
            '<span class="muted" id="skillCount" aria-live="polite"></span></div>'
            + _charts(p, groups) + f'<div class="grid" id="skillGrid">{cards}</div>')

    if p.get("experience"):
        items = ""
        for e in p["experience"]:
            t, sub, det = _entry(e)
            dm = re.search(r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+)?(20\d\d)\s*[-\u2013\u2014to]+\s*((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+)?(20\d\d|Present|Current)",
                           " ".join([t, sub] + det), re.I)
            badge = f'<span class="date-badge">{escape(dm.group(0))}</span>' if dm else ""
            items += (f'<article class="t-item"><span class="dot">{_icon("briefcase", "ic dot-ic")}</span><div class="card">'
                      f'<div class="card-top"><h3>{_linkify(t)}</h3>{badge}</div>'
                      + (f'<p class="sub">{_linkify(sub)}</p>' if sub else "")
                      + _details(det) + "</div></article>")
        add("experience", "Experience", "Experience", "Professional experience",
            f'<div class="timeline">{items}</div>')

    enriched = {re.sub(r"[^a-z0-9]", "", e.get("name", "").lower()): e
                for e in p.get("github_projects", [])}
    if p.get("projects") or enriched:
        cards, shown, seen_titles = [], set(), set()
        for proj in p.get("projects", []):
            t, sub, det = _entry(proj)
            title = re.split(r"\s+[-–—|]\s+|\s*\(", t, maxsplit=1)[0] or t
            tech = ""
            m = re.search(r"\(([^)]{3,120})\)", t)
            if m:
                tech = m.group(1)
            elif "—" in t:
                tech = t.split("—", 1)[1].strip()
            core = re.sub(r"[^a-z0-9]", "", title.lower())
            if core and core in seen_titles:
                continue  # duplicate project entry (e.g. demo listed twice)
            seen_titles.add(core)
            match = next((e for k, e in enriched.items()
                          if k and core and (k.startswith(core) or core.startswith(k) or k in core or core in k)), None)
            extra = ""
            if match and match["repo"] in shown:
                match = None
            if match:
                shown.add(match["repo"])
                extra = _shots(match)
            initials = "".join(w[0] for w in re.findall(r"[A-Za-z0-9]+", title)[:2]).upper() or "P"
            shot0 = ""
            if match:
                _im=[x for x in match.get("screenshots",[]) if isinstance(x,str) and _DATA_URI.match(x)]
                shot0=_im[0] if _im else ""
            if shot0:
                cover = (f'<div class="proj-cover img-cover"><img src="{shot0}" alt="{escape(title)} screenshot" loading="lazy">'
                         f'<span class="img-kind">Real GitHub screenshot</span>'
                         f'<span class="cover-badge">{escape(initials)}</span>'
                         f'<small>{escape(tech or "Project")}</small></div>')
            else:
                _tech_parts = [x.strip() for x in re.split(r"[,/]", tech) if x.strip()][:4]
                _cover_icons = "".join(_tech_badge(x, "tech-badge cover-badge-icon") for x in _tech_parts) or _icon("code", "ic cover-ic")
                cover = (f'<div class="proj-cover art-cover"><span class="cover-art" aria-hidden="true">{_project_cover_art(title, tech, det)}</span>'
                         f'<span class="cover-initials" aria-hidden="true">{escape(initials)}</span>'
                         f'<span class="img-kind illo">Illustration</span>'
                         f'<span class="cover-icons">{_cover_icons}</span>'
                         f'<small>{escape(tech or "Project")}</small></div>')
            tech_chips = ""
            if tech:
                parts = _normalize_skills({"skills": [x.strip() for x in re.split(r"[,/]", tech) if x.strip()]})["skills"][:8]
                tech_chips = '<div class="chips tech-chips">' + "".join(
                    f'<span class="chip small-chip">{_tech_badge(x, "tech-badge chip-badge")}{escape(x)}</span>' for x in parts) + "</div>"
            proj_btns = ""
            if not extra:
                found = []
                for raw in URL_RE.findall(" ".join([t, sub] + det)):
                    u = _safe_url(raw)
                    if u and u not in found:
                        found.append(u)
                btns = []
                for u in found:
                    if "github.com/" in u and len([x for x in u.split("/") if x]) > 3:
                        btns.append(f'<a class="btn ghost small" href="{escape(u)}" target="_blank" rel="noopener noreferrer">{_brand_icon("github", "ic btn-ic brand-ic")}GitHub &#8599;</a>')
                    elif "github.com" not in u and "linkedin.com" not in u:
                        btns.append(f'<a class="btn small" href="{escape(u)}" target="_blank" rel="noopener noreferrer">Live Demo &#8599;</a>')
                if btns:
                    proj_btns = f'<div class="cta">{"".join(btns[:3])}</div>'
            cards.append(f'<article class="card proj{" proj-featured" if len(cards)==0 else ""}">{cover}{"<span class=\"featured-badge\">Featured project</span>" if len(cards)==0 else ""}<h3>{escape(title)}</h3>'
                         + (f'<p class="sub">{_linkify(sub)}</p>' if sub else '')
                         + tech_chips
                         + extra + _details(det) + proj_btns + "</article>")
        for e in p.get("github_projects", []):
            _gk = re.sub(r"[^a-z0-9]", "", e.get("name", "").lower())
            if e["repo"] not in shown and _gk not in seen_titles:
                initials = "".join(w[0] for w in re.findall(r"[A-Za-z0-9]+", e["name"])[:2]).upper() or "P"
                cards.append(f'<article class="card proj"><div class="proj-cover art-cover"><span class="cover-art" aria-hidden="true">{_project_cover_art(e["name"], "GitHub", [e.get("description","")])}</span><span class="cover-initials" aria-hidden="true">{escape(initials)}</span><span class="img-kind illo">Illustration</span><span class="cover-icons">{_tech_badge("GitHub", "tech-badge cover-badge-icon")}</span><small>GitHub project</small></div><h3>{escape(e["name"])}</h3>{_shots(e)}</article>')
        if len(cards) == 1:
            # One project is not "featured" over anything.
            cards[0] = cards[0].replace(' proj-featured"', '"').replace(
                '<span class="featured-badge">Featured project</span>', "")
        add("projects", "Projects", "Projects", "Selected projects",
            f'<div class="grid">{"".join(cards)}</div>')

    for key, sid, label, title in [
            ("education", "education", "Education", "Education"),
            ("certifications", "certifications", "Achievements", "Achievements & certifications")]:
        if p.get(key):
            cards = ""
            for e in p[key]:
                t, sub, det = _entry(e)
                _ei = "cap" if key == "education" else "trophy"
                _cls = "card" if key == "education" else "card achievement-card"
                cards += (f'<div class="{_cls}"><h3>{_icon(_ei, "ic card-ic trophy-ic")} {_linkify(t)}</h3>'
                          + (f'<p class="sub">{_linkify(sub)}</p>' if sub else "")
                          + _details(det) + "</div>")
            add(sid, label, label, title, f'<div class="grid">{cards}</div>')

    _photo_early = p.get("photo", "")
    _initials_early = "".join(w[0] for w in re.findall(r"[^\W\d_]+", name, re.UNICODE)[:2]).upper() or "P"
    # Contact: exactly one button per platform, repo/drive links excluded
    contact, seen_label = [], set()
    _email_ok = bool(p.get("email")) and bool(re.fullmatch(r"[\w.+-]+@[\w-]+\.[\w.-]+", str(p["email"]).strip()))
    if _email_ok:
        contact.append(f'<a class="btn" href="mailto:{escape(p["email"])}">{_icon("mail", "ic btn-ic")} Email me</a>')
        seen_label.add("Email")
    for link in p.get("links", []):
        u = _safe_url(link)
        if not u or "drive.google" in u:
            continue
        if "github.com" in u:
            if len([x for x in u.split("/") if x]) > 3:
                continue  # repo link, belongs on project card
            label = "GitHub"
        elif "linkedin.com" in u:
            label = "LinkedIn"
        elif "leetcode.com" in u:
            label = "LeetCode"
        else:
            label = "Portfolio / Link"
        if label in seen_label:
            continue
        seen_label.add(label)
        _btn_icon = _brand_icon("github", "ic btn-ic brand-ic") if label == "GitHub" else _brand_icon("linkedin", "ic btn-ic brand-ic") if label == "LinkedIn" else _icon("link", "ic btn-ic")
        contact.append(f'<a class="btn ghost" href="{escape(u)}" target="_blank" rel="noopener noreferrer">{_btn_icon}{label} &#8599;</a>')
    # Contact: icons only — a clean social-links bar. Every icon is a real
    # clickable link (or the copy-email button) with aria-label + tooltip;
    # no visible URL/label text, nothing rendered for absent fields.
    icons = []
    if _email_ok:
        icons.append(
            f'<a class="contact-icon" href="mailto:{escape(p["email"])}" '
            f'aria-label="Email {escape(p["email"])}" title="Email">'
            f'{_icon("mail", "ic contact-ic")}</a>')
        icons.append(
            f'<button class="contact-icon copy-email" type="button" id="copyEmail" '
            f'data-email="{escape(p["email"])}" aria-label="Copy email address" '
            f'title="Copy email">{_icon("copy", "ic contact-ic")}</button>'
            '<span class="copy-status sr-only" id="copyEmailStatus" role="status" aria-live="polite"></span>')
    if p.get("phone") and len(re.sub(r"\D", "", str(p["phone"]))) >= 7:
        tel = re.sub(r"[^+0-9]", "", str(p["phone"]))
        icons.append(
            f'<a class="contact-icon" href="tel:{escape(tel)}" '
            f'aria-label="Call {escape(p["phone"])}" title="Phone">'
            f'{_icon("phone", "ic contact-ic")}</a>')
    _seen_icon = set()
    for link in p.get("links", []):
        u = _safe_url(link)
        if not u or "drive.google" in u:
            continue
        if "linkedin.com" in u:
            label, icon_html = "LinkedIn", _brand_icon("linkedin", "ic contact-ic brand-ic")
        elif "github.com" in u:
            if len([x for x in u.split("/") if x]) > 3:
                continue  # repo link, belongs on the project card
            label, icon_html = "GitHub", _brand_icon("github", "ic contact-ic brand-ic")
        elif "leetcode.com" in u:
            label, icon_html = "LeetCode", _icon("code", "ic contact-ic")
        else:
            label, icon_html = (re.sub(r"^www\.", "", u.split("/")[2]) if len(u.split("/")) > 2 else "Portfolio / Link"), _icon("globe", "ic contact-ic")
        if label in _seen_icon:
            continue
        _seen_icon.add(label)
        icons.append(
            f'<a class="contact-icon" href="{escape(u)}" target="_blank" '
            f'rel="noopener noreferrer" aria-label="Open {escape(label)} profile" '
            f'title="{escape(label)}">{icon_html}</a>')
    if p.get("location"):
        icons.append(
            f'<span class="contact-icon contact-static" role="img" '
            f'aria-label="Location: {escape(p["location"])}" '
            f'title="{escape(p["location"])}">{_icon("pin", "ic contact-ic")}</span>')
    if icons:
        _avatar_small = f'<span class="avatar-sm initials-sm" aria-hidden="true">{escape(_initials_early)}</span>'
        _contact_head = (f'<div class="contact-head">{_avatar_small}<div><b>{escape(name)}</b>'
                         + (f'<span>{escape(headline)}</span>' if headline else "") + "</div></div>")
        contact_inner = ('<div class="card contact-card">' + _contact_head
                         + '<div class="contact-icons">' + "".join(icons) + "</div></div>")
    else:
        contact_inner = ""
    add("contact", "Contact", "Contact", "Get in touch", contact_inner)

    photo = p.get("photo", "")
    initials_all = "".join(w[0] for w in re.findall(r"[^\W\d_]+", name, re.UNICODE)[:2]).upper() or "P"
    if isinstance(photo, str) and _DATA_URI.match(photo):
        photo_html = (f'<div class="photo-card"><div class="photo-ring">'
                      f'<img class="avatar" src="{photo}" alt="Portrait of {escape(name)}"></div>'
                      f'{_floating_badges(p)}</div>')
    else:
        photo_html = (f'<div class="photo-card"><div class="photo-ring">'
                      f'<div class="avatar initials" aria-hidden="true">{escape(initials_all)}</div></div>'
                      f'{_floating_badges(p)}</div>')
    nav_html = "".join(f'<a href="#{sid}">{escape(label)}</a>' for sid, label in nav)
    _about_txt = " ".join(str(p.get("about") or "").split())
    if len(_about_txt) > 240:
        _sent = re.split(r"(?<=[.!?])\s+", _about_txt)
        intro = escape(" ".join(_sent[:2]) if len(_sent) > 1 else _about_txt[:237].rsplit(" ", 1)[0] + "\u2026")
    else:
        intro = escape(_about_txt)
    theme_opts = "".join(
        f'<option value="{k}"{" selected" if k == theme else ""}>{escape(THEME_LABELS[k])}</option>'
        for k in THEMES)
    layout_opts = "".join(
        f'<option value="{k}"{" selected" if k == layout else ""}>{k.title()}</option>' for k in LAYOUTS)
    marquee = ""  # skills are listed once, in the skills section
    theme_css = "\n".join(
        f'body[data-theme="{k}"]{{--bg:{v[0]};--panel:{v[1]};--text:{v[2]};--muted:{v[3]};--a1:{v[4]};--a2:{v[5]};--a3:{v[6]}}}'
        for k, v in THEMES.items())
    theme_css += "\n" + "\n".join(
        f'body.light[data-theme="{k}"]{{--a1:{a[0]};--a2:{a[1]};--a3:{a[2]}}}'
        for k, a in LIGHT_ACCENTS.items())
    theme_css += "\n" + "\n".join(
        f'body[data-theme="{k}"] .motif-{THEME_MOTIFS[k]}{{display:block}}'
        for k in THEMES)
    _roles=[]
    for _r in re.split(r"\s+[/|•·]\s+|[|•·]", headline or ""):
        _r=_r.strip()
        if _r and _r not in _roles: _roles.append(_r)
    # Roles come only from the resume headline. Skills never become
    # invented job titles ("React Developer") the resume did not state.
    typing_html=(f'<p class="typing-line" aria-label="{escape(headline)}"><span id="typingRole" data-roles="{escape(json.dumps(_roles), quote=True)}">{escape(_roles[0])}</span><span class="typing-caret" aria-hidden="true"></span></p>' if _roles else "")
    hero_motifs = ('<div class="hero-motifs" aria-hidden="true">'
                   + "".join(_motif_svg(k) for k in
                             ("rings", "arch", "blob", "leaves", "circle",
                              "mountain", "sandstone", "cubes", "floral",
                              "geometric", "aurora", "circuit", "nodes",
                              "glass", "solar", "bubbles", "archcream",
                              "archgold")) + "</div>")

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(name)} — {escape(headline or 'Portfolio')}</title>
<meta name="description" content="{escape((headline + ' portfolio of ' + name).strip())}">
<meta property="og:type" content="profile">
<meta property="og:title" content="{escape(name)} — {escape(headline or 'Portfolio')}">
<meta property="og:description" content="{escape((headline + ' portfolio of ' + name).strip())}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230a0908'/%3E%3Cpath d='M18 54V30a14 14 0 0 1 28 0v24Z' fill='%23f7f1e3'/%3E%3Cpath d='M32 46c-6-7-6-15 0-22 6 7 6 15 0 22Z' fill='%23c6a15b'/%3E%3Ccircle cx='50' cy='14' r='5' fill='%23e7c58b'/%3E%3C/svg%3E">
<script>document.documentElement.className+=' js';</script>
<style>
{theme_css}
body{{--card:#ffffff0a;--line:#ffffff22;--on-accent:#111111;background:var(--bg);color:var(--text)}}
body.light{{--bg:#f6f8fc;--panel:#fff;--card:#0f172a08;--line:#0f172a22;--text:#0f172a;--muted:#475569;--on-accent:#ffffff}}
*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}
:root{{--font-display:'Playfair Display','Didot','Bodoni MT',Georgia,'Times New Roman',serif;--font-body:'Manrope',Inter,system-ui,-apple-system,'Segoe UI',Arial,sans-serif;--fs-h1:clamp(42px,8vw,84px);--fs-h2:clamp(27px,4.5vw,40px);--fs-h3:clamp(17px,2vw,19px);--fs-body:16px;--fs-small:14px;--lh-tight:1.04;--lh-body:1.65;--measure:68ch}}
body{{margin:0;font-family:var(--font-body);font-size:var(--fs-body);line-height:var(--lh-body);transition:background .3s,color .3s}}
a{{color:var(--a1);cursor:pointer}}a:hover{{text-decoration:underline;text-underline-offset:3px}}.ext-link{{overflow-wrap:anywhere;font-weight:650}}
nav{{position:fixed;inset:0 0 auto 0;z-index:10;display:flex;align-items:center;gap:16px;padding:12px clamp(14px,4vw,44px);background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}}
.logo{{font-weight:800;color:var(--text);text-decoration:none}}
.logo b{{background:linear-gradient(90deg,var(--a1),var(--a2),var(--a3));-webkit-background-clip:text;background-clip:text;color:transparent}}
nav .links{{margin-left:auto;display:flex;gap:16px;flex-wrap:wrap}}
nav .links a{{color:var(--muted);text-decoration:none;font-size:14px;font-weight:600}}
nav .links a:hover{{color:var(--a1)}}
nav select,nav button{{background:var(--panel);border:1px solid var(--line);color:var(--text);border-radius:999px;padding:6px 10px;cursor:pointer;font-weight:600;font-size:13px;max-width:150px}}
nav button#mode{{display:inline-flex;align-items:center;gap:6px;border:1.5px solid var(--a1);background:color-mix(in srgb,var(--a1) 16%,var(--panel));font-weight:800;padding:7px 14px;max-width:none;white-space:nowrap}}
.hero{{padding:150px clamp(20px,6vw,72px) 70px;max-width:1120px;margin:auto;position:relative}}
.hero:before{{content:"";position:absolute;inset:-120px -20% auto;height:520px;background:radial-gradient(560px 300px at 25% 20%,color-mix(in srgb,var(--a1) 22%,transparent),transparent),radial-gradient(560px 320px at 80% 10%,color-mix(in srgb,var(--a3) 22%,transparent),transparent);pointer-events:none}}
.eyebrow{{color:var(--a1);font-weight:700;letter-spacing:.18em;text-transform:uppercase;font-size:13px}}
h1{{font-weight:600;font-family:var(--font-display);font-size:var(--fs-h1);line-height:var(--lh-tight);text-wrap:balance;margin:14px 0 10px;letter-spacing:-.02em}}
h1 .grad{{background:linear-gradient(90deg,var(--a1),var(--a2),var(--a3));-webkit-background-clip:text;background-clip:text;color:transparent}}
.intro{{max-width:680px;color:var(--muted);font-size:17px}}
.cta{{display:flex;gap:12px;flex-wrap:wrap;margin-top:24px}}
.btn{{display:inline-block;padding:12px 24px;border-radius:999px;background:linear-gradient(135deg,var(--a1),var(--a2));color:var(--on-accent);font-weight:800;text-decoration:none}}
.btn.ghost{{background:transparent;color:var(--text);border:1px solid var(--line)}}
.btn.small{{padding:8px 18px;font-size:14px}}
main{{max-width:1120px;margin:auto;padding:10px clamp(20px,6vw,72px) 90px}}
section{{padding:52px 0 8px}}
.kicker{{color:var(--a1);font-family:var(--font-body);font-weight:700;font-size:13px;letter-spacing:.08em}}
h2{{font-weight:600;font-family:var(--font-display);font-size:var(--fs-h2);line-height:1.12;text-wrap:balance;margin:8px 0 24px}}
.lead{{font-size:18px;color:var(--muted);max-width:var(--measure);text-wrap:pretty}}p{{text-wrap:pretty}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-top:26px}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px}}
.stat strong{{display:block;font-size:34px;color:var(--a1)}}
.stat span{{color:var(--muted);font-size:14px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:24px;transition:transform .25s,border-color .25s}}
.card:hover{{transform:translateY(-4px);border-color:var(--a1)}}
.card h3{{font-weight:600;margin:0 0 8px;font-size:19px;overflow-wrap:anywhere}}
.card p,.card li{{color:var(--muted)}}
.card ul{{margin:8px 0 0;padding-left:18px}}
.sub{{font-weight:700;color:var(--a2)!important;margin:0}}
.tech{{font-family:var(--font-body);font-weight:700;font-size:12.5px;letter-spacing:.04em;text-transform:uppercase;color:var(--a3)!important}}
.chips{{display:flex;flex-wrap:wrap;gap:9px}}
.chip{{padding:7px 14px;border-radius:999px;background:color-mix(in srgb,var(--a1) 12%,transparent);border:1px solid var(--a1);font-size:14px;font-weight:600}}
.timeline{{position:relative;margin-left:10px;padding-left:30px;border-left:2px solid var(--line);display:grid;gap:16px}}
.t-item{{position:relative}}.dot{{position:absolute;left:-39px;top:26px;width:16px;height:16px;border-radius:50%;background:linear-gradient(135deg,var(--a1),var(--a3))}}
.muted{{color:var(--muted);overflow-wrap:anywhere}}
.avatar{{width:150px;height:150px;border-radius:50%;object-fit:cover;border:3px solid var(--a1);margin-bottom:22px}}
.shots{{margin:12px 0}}.shot{{width:100%;border-radius:14px;border:1px solid var(--line);display:block}}
footer{{text-align:center;color:var(--muted);padding:34px 20px;border-top:1px solid var(--line)}}
.reveal{{opacity:0;transform:translateY(18px);transition:opacity .6s,transform .6s}}
.reveal.in{{opacity:1;transform:none}}
body[data-layout="minimal"] .card{{border-radius:6px;box-shadow:none}}
body[data-layout="minimal"] .hero:before{{display:none}}
body[data-layout="minimal"] h1{{font-size:clamp(36px,6vw,60px)}}
body[data-layout="bento"] .grid{{grid-template-columns:repeat(auto-fit,minmax(230px,1fr))}}
body[data-layout="bento"] .card{{border-radius:28px}}
body[data-layout="bento"] .card:nth-child(3n+1){{grid-column:span 2}}
body[data-layout="editorial"] body,body[data-layout="editorial"]{{font-family:var(--font-display)}}
body[data-layout="editorial"] h1,body[data-layout="editorial"] h2{{font-family:var(--font-display);letter-spacing:-.01em}}
body[data-layout="editorial"] .card{{border-radius:2px;border-left:4px solid var(--a1)}}
#menuBtn{{display:none}}
@media(max-width:820px){{nav{{gap:7px;padding:10px 12px}}#themeSel{{min-width:0;flex:1 1 92px}}#layoutSel{{min-width:0;flex:0 1 86px}}nav button#mode{{padding:7px 10px}}#menuBtn{{display:block;flex:none}}nav .links{{display:none;position:absolute;top:100%;left:0;right:0;flex-direction:column;padding:14px 20px;background:var(--panel);border-bottom:1px solid var(--line)}}nav .links.open{{display:flex}}nav{{flex-wrap:wrap;gap:8px}}nav select{{max-width:104px}}nav button{{padding:6px 8px}}}}
@media(max-width:700px){{.hero{{padding-top:118px}}section{{padding-top:40px}}body[data-layout="bento"] .card:nth-child(3n+1){{grid-column:span 1}}}}

body{{background-image:radial-gradient(900px 520px at 8% -5%,color-mix(in srgb,var(--a1) 16%,transparent),transparent),radial-gradient(820px 500px at 96% 12%,color-mix(in srgb,var(--a3) 16%,transparent),transparent)}}
#progress{{position:fixed;inset:0 auto auto 0;height:3px;width:0;background:linear-gradient(90deg,var(--a1),var(--a2),var(--a3));z-index:30}}
.hero:after{{content:"";position:absolute;inset:80px -10% auto;height:420px;background-image:linear-gradient(color-mix(in srgb,var(--text) 5%,transparent) 1px,transparent 1px),linear-gradient(90deg,color-mix(in srgb,var(--text) 5%,transparent) 1px,transparent 1px);background-size:46px 46px;mask-image:linear-gradient(to bottom,black,transparent);pointer-events:none}}
.hero>*{{position:relative;z-index:1}}
.marquee{{overflow:hidden;border-block:1px solid var(--line);padding:13px 0;mask-image:linear-gradient(90deg,transparent,black 8%,black 92%,transparent)}}
.marquee-track{{display:flex;gap:12px;width:max-content;animation:marquee 34s linear infinite}}.marquee span{{padding:7px 15px;border:1px solid var(--line);border-radius:999px;color:var(--muted);background:var(--card);font-weight:650;white-space:nowrap}}
@keyframes marquee{{to{{transform:translateX(-50%)}}}}
.card{{position:relative;overflow:hidden;box-shadow:0 18px 50px #0003}}.card:before{{content:"";position:absolute;inset:0 0 auto;height:3px;background:linear-gradient(90deg,var(--a1),var(--a2),var(--a3));opacity:.85}}
.card-top{{display:flex;justify-content:space-between;gap:12px;align-items:start}}.count-badge{{min-width:34px;height:34px;display:grid;place-items:center;border-radius:50%;background:linear-gradient(135deg,var(--a1),var(--a3));color:var(--on-accent);font-weight:800}}
.meter{{height:7px;border-radius:99px;background:color-mix(in srgb,var(--text) 12%,transparent);overflow:hidden;margin:4px 0 16px}}.meter span{{display:block;height:100%;border-radius:inherit;background:linear-gradient(90deg,var(--a1),var(--a2),var(--a3))}}
.proj-cover{{min-height:128px;border-radius:16px;margin:-6px -6px 18px;padding:20px;display:flex;flex-direction:column;justify-content:space-between;background:radial-gradient(260px 150px at 85% 10%,color-mix(in srgb,var(--a3) 55%,transparent),transparent),linear-gradient(135deg,color-mix(in srgb,var(--a1) 42%,var(--panel)),color-mix(in srgb,var(--a2) 30%,var(--panel)));border:1px solid var(--line)}}
.proj-cover span{{font-size:44px;line-height:1;font-weight:900;letter-spacing:-.04em}}.proj-cover small{{font-family:var(--font-body);font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}}
.stat{{position:relative;overflow:hidden}}.stat:after{{content:"";position:absolute;width:90px;height:90px;border-radius:50%;right:-38px;top:-38px;background:color-mix(in srgb,var(--a3) 28%,transparent)}}
#topBtn{{position:fixed;right:18px;bottom:18px;z-index:20;width:46px;height:46px;border-radius:50%;border:1px solid var(--line);background:linear-gradient(135deg,var(--a1),var(--a3));color:var(--on-accent);font-size:20px;cursor:pointer;box-shadow:0 14px 35px #0006}}
@media(prefers-reduced-motion:reduce){{.marquee-track{{animation:none}}}}

.charts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:16px;margin-bottom:16px}}
.chart-card{{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:24px;box-shadow:0 18px 50px #0003}}
.chart-card h3{{font-weight:600;margin:0 0 16px;font-size:17px}}
.donut-wrap{{display:flex;gap:20px;align-items:center;flex-wrap:wrap}}
.donut{{width:180px;height:180px;flex:none;filter:drop-shadow(0 10px 24px #0006)}}
.donut circle{{transition:stroke-dasharray .8s}}
.donut-num{{font-size:34px;font-weight:900;fill:var(--text)}}
.donut-lab{{font-size:13px;fill:var(--muted)}}
.legend{{list-style:none;margin:0;padding:0;display:grid;gap:8px;font-size:14.5px}}
.legend .dotc{{display:inline-block;width:12px;height:12px;border-radius:4px;margin-right:9px}}
.bar-row{{display:grid;grid-template-columns:minmax(110px,1fr) 2fr 28px;gap:12px;align-items:center;margin:10px 0;font-size:14px}}
.bar-lab{{color:var(--muted);overflow-wrap:anywhere}}
.bar-track{{height:12px;border-radius:99px;background:color-mix(in srgb,var(--text) 10%,transparent);overflow:hidden}}
.bar-fill{{display:block;height:100%;border-radius:inherit;background:linear-gradient(90deg,var(--a1),var(--a2),var(--a3));animation:barGrow 1s ease both}}
@keyframes barGrow{{from{{width:0}}}}
.photo-card{{display:flex;align-items:center;gap:20px;margin-bottom:26px;flex-wrap:wrap}}
.photo-ring{{padding:5px;border-radius:50%;background:conic-gradient(from 210deg,var(--a1),var(--a2),var(--a3),var(--a1));box-shadow:0 18px 44px #0007}}
.avatar{{width:148px;height:170px;aspect-ratio:148/170;border-radius:50%;object-fit:contain;background:var(--panel);display:block;border:4px solid var(--bg);margin:0}}
.avatar.initials{{display:grid;place-items:center;font-size:52px;font-weight:900;color:var(--on-accent);background:linear-gradient(135deg,var(--a1),var(--a3))}}
.photo-meta{{display:grid;gap:2px}}.photo-meta b{{font-size:20px}}.photo-meta span{{color:var(--muted)}}
.proj-cover.img-cover{{padding:0;overflow:hidden;position:relative;min-height:190px}}
.proj-cover.img-cover img{{width:100%;height:190px;object-fit:cover;display:block}}
.proj-cover.img-cover small{{position:absolute;left:14px;bottom:12px;background:#000a;color:#fff;padding:5px 11px;border-radius:999px;backdrop-filter:blur(6px)}}
.cover-badge{{position:absolute;top:12px;right:12px;width:44px;height:44px;border-radius:14px;display:grid;place-items:center;font-size:17px!important;font-weight:900;color:var(--on-accent);background:linear-gradient(135deg,var(--a1),var(--a3));box-shadow:0 10px 24px #0007}}
.shots{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}}
@media(prefers-reduced-motion:reduce){{.bar-fill{{animation:none}}}}

@media(prefers-reduced-motion:reduce){{*{{transition:none!important}}.reveal{{opacity:1;transform:none}}}}
/* production polish: a11y, hero split, print */
.sr-only{{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}
.skip{{position:absolute;left:14px;top:-60px;z-index:60;background:var(--panel);color:var(--text);padding:10px 18px;border-radius:999px;border:1px solid var(--a1);font-weight:700;text-decoration:none;transition:top .2s}}
.skip:focus{{top:12px}}
:focus-visible{{outline:3px solid var(--a1);outline-offset:3px;border-radius:6px}}
html:not(.js) .reveal{{opacity:1;transform:none}}
.hero-grid{{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:36px;align-items:center}}
.hero h1{{font-family:var(--font-display);font-weight:500}}
.eyebrow{{letter-spacing:.28em}}
.kicker{{text-transform:uppercase;letter-spacing:.22em;font-size:12px;font-weight:700}}
.date-badge{{flex:none;font-size:12px;font-weight:700;color:var(--a1);border:1px solid var(--a1);border-radius:999px;padding:4px 11px;white-space:nowrap}}
.tech-chips{{margin:10px 0 4px}}.small-chip{{padding:4px 11px;font-size:12.5px}}
.proj-cover{{aspect-ratio:16/10;min-height:0}}
.proj-cover.img-cover img{{height:100%;aspect-ratio:16/10}}
.contact-card{{padding:14px 28px 10px}}
.chart-note{{font-size:13px;margin:-8px 0 6px}}
nav .links a.active{{color:var(--a1)}}
#topBtn{{opacity:0;pointer-events:none;transform:translateY(8px);transition:opacity .25s,transform .25s}}
#topBtn.show{{opacity:1;pointer-events:auto;transform:none}}
@media(max-width:760px){{.hero-grid{{grid-template-columns:1fr}}.photo-card{{order:-1}}.avatar{{width:112px;height:129px}}}}
@media(prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}.marquee-track{{animation:none}}.bar-fill{{animation:none}}}}
.skill-tools{{display:flex;gap:14px;align-items:center;margin-bottom:18px;flex-wrap:wrap}}
#skillSearch{{padding:11px 16px;border-radius:999px;border:1px solid var(--line);background:var(--panel);color:var(--text);font:inherit;min-width:min(300px,100%)}}
.img-kind{{position:absolute;top:12px;left:12px;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;background:#000a;color:#fff;padding:5px 11px;border-radius:999px;backdrop-filter:blur(6px)}}
.proj-cover{{position:relative}}
button.btn{{cursor:pointer;font:inherit}}
/* polish: no horizontal scrollbar from aurora/grid pseudo-elements,
   full theme names in nav selects, auto-renumbering section kickers */
h1,h2,h3,p,li,b,.chip,.sub,.tech{{overflow-wrap:anywhere}}.contact-head,.contact-head>*{{min-width:0}}.grid>*,.timeline>*,.stats>*{{min-width:0}}.chip{{max-width:100%}}.proj-cover{{max-width:100%}}
html,body{{overflow-x:hidden}}
@supports(overflow:clip){{html,body{{overflow-x:clip}}}}
main{{counter-reset:w2h-sec}}
main section{{counter-increment:w2h-sec}}
.k-num:before{{content:counter(w2h-sec,decimal-leading-zero)}}
nav{{flex-wrap:nowrap;row-gap:8px}}nav .logo{{flex:0 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}nav select{{min-width:0}}
nav select,nav button{{flex:0 1 auto;text-overflow:ellipsis}}
#themeSel{{min-width:min(198px,72vw);max-width:min(224px,80vw)}}
#layoutSel{{min-width:104px;max-width:150px}}
@media(max-width:820px){{nav select{{max-width:none}}#themeSel{{min-width:min(198px,80vw)}}}}
@media print{{nav,#topBtn,#progress,.marquee,.skill-tools{{display:none!important}}body{{background:#fff!important;color:#111!important}}.hero{{padding:24px 0}}main{{padding:0}}section{{padding:18px 0}}.card,.chart-card,.stat{{box-shadow:none;border-color:#ccc;break-inside:avoid}}.reveal{{opacity:1!important;transform:none!important}}a{{color:#111}}}}

/* icon-rich + Midnight Mocha – Ice Cream Edition */
.ic{{width:18px;height:18px;flex:none;vertical-align:-3px}}
.kicker{{display:inline-flex;align-items:center;gap:8px}}
.kic{{width:17px;height:17px;color:var(--a1)}}
.card-ic{{color:var(--a1);margin-right:4px}}
.stat-ic{{width:24px;height:24px;color:var(--a1);margin-bottom:8px}}
.chip{{display:inline-flex;align-items:center;gap:6px}}
.chip-ic{{width:14px;height:14px;color:var(--a1)}}
.btn-ic{{width:16px;height:16px}}
.dot{{display:grid;place-items:center;color:var(--on-accent)}}
.dot-ic{{width:11px;height:11px}}
.cr-ic{{width:15px;height:15px;color:var(--a1)}}
.skill-tiles{{display:grid;grid-template-columns:repeat(auto-fill,minmax(112px,1fr));gap:12px;margin-bottom:16px}}
.skill-tile{{display:grid;justify-items:center;gap:9px;padding:18px 10px;border:1px solid var(--line);border-radius:18px;background:var(--card);font-weight:650;font-size:13.5px;text-align:center;overflow-wrap:anywhere}}
.tile-ic{{width:30px;height:30px;color:var(--a1)}}
.tech-badge{{width:22px;height:22px;flex:none;display:inline-block;vertical-align:middle}}
.tile-badge{{width:44px;height:44px;transition:transform .2s}}
.skill-tile:hover .tile-badge{{transform:scale(1.08)}}
.chip-badge{{width:18px;height:18px}}
.cover-icons .tech-badge{{width:32px;height:32px;padding:3px;box-sizing:border-box;border-radius:9px;background:#0008}}
.cover-art{{position:absolute;inset:0;color:var(--text);opacity:1;pointer-events:none}}.cover-svg{{width:100%;height:100%;display:block}}.art-cover{{overflow:hidden;padding:0;min-height:190px}}.cover-initials{{position:absolute;left:16px;top:14px;font-size:30px!important;color:var(--text);text-shadow:0 2px 18px #0008;z-index:2}}.art-cover small{{position:absolute;left:16px;bottom:14px;z-index:2;background:#0009;color:#fff;padding:5px 11px;border-radius:999px}}.art-cover .img-kind{{z-index:2}}.brand-ic{{width:19px;height:19px;flex:none;vertical-align:-4px}}
.cover-art svg{{width:100%;height:100%;display:block}}
.cover-icons{{position:absolute;right:14px;bottom:12px;display:flex;gap:7px}}
.cover-ic{{width:20px;height:20px;padding:5px;box-sizing:content-box;border-radius:9px;background:#0007;color:#fff}}
.contact-head{{display:flex;align-items:center;gap:16px;padding:20px 2px 6px}}
.contact-head b{{display:block;font-size:19px}}
.contact-head span{{color:var(--muted);font-size:14px}}
.avatar-sm{{width:58px;height:58px;border-radius:50%;object-fit:cover;border:2.5px solid var(--a1);flex:none}}
.initials-sm{{display:grid;place-items:center;font-weight:900;color:var(--on-accent);background:linear-gradient(135deg,var(--a1),var(--a3))}}
/* Midnight Mocha: cream alternating with midnight black, chocolate buttons, muted blue */
body[data-theme="midnight-mocha"]{{font-family:var(--font-body)}}
body[data-theme="midnight-mocha"] h1,body[data-theme="midnight-mocha"] h2,body[data-theme="midnight-mocha"] h3,body[data-theme="midnight-mocha"] .logo{{font-family:var(--font-display);font-weight:500;letter-spacing:-.01em}}
body[data-theme="midnight-mocha"] .btn{{background:#6f4527;color:#fff8ee}}
body[data-theme="midnight-mocha"] .btn.ghost{{background:transparent;color:var(--text);border-color:var(--a2)}}
body[data-theme="midnight-mocha"] .photo-ring{{border-radius:999px 999px 26px 26px;padding:7px;background:linear-gradient(160deg,#f3e3cb,#c9a37e 55%,#7fa8c9)}}
body[data-theme="midnight-mocha"] .avatar{{width:212px;height:290px;border-radius:999px 999px 20px 20px}}
body[data-theme="midnight-mocha"] .avatar.initials{{font-family:var(--font-display);background:linear-gradient(160deg,#8a5a3b,#54331d);color:#fff8ee}}
body[data-theme="midnight-mocha"] main section{{border-radius:30px;padding:44px clamp(18px,4vw,42px) 40px;margin:26px 0}}
body[data-theme="midnight-mocha"] main section:nth-child(odd){{--on-accent:#ffffff;--bg:#F5EDE4;--panel:#fff8ee;--card:#fffaf1;--line:#49332926;--text:#493329;--muted:#6d5040;--a1:#7a563e;--a2:#98745C;--a3:#8a5a3b;background:#F5EDE4;color:#493329}}
body[data-theme="midnight-mocha"] main section:nth-child(even){{--on-accent:#111111;--bg:#121110;--panel:#1e1a17;--card:#ffffff0d;--line:#f7efe32b;--text:#f7efe3;--muted:#d8c9b8;--a1:#d9a878;--a2:#9dc0dd;--a3:#e8d5bd;background:#121110;color:#f7efe3}}
body[data-theme="midnight-mocha"] main section:nth-child(odd) .btn{{background:#6f4527;color:#fff8ee}}
body[data-theme="midnight-mocha"] main section:nth-child(odd) .btn.ghost{{background:transparent;color:#241a12;border-color:#3d647f}}
body[data-theme="midnight-mocha"] main section:nth-child(even) .btn{{background:#8a5a3b;color:#fff8ee}}
body[data-theme="midnight-mocha"] main section:nth-child(even) .btn.ghost{{background:transparent;color:#f7efe3;border-color:#9dc0dd}}
body[data-theme="midnight-mocha"] .chip{{border-color:var(--a2)}}
body[data-theme="midnight-mocha"] .skill-tile{{border-radius:20px}}
body[data-theme="midnight-mocha"] .proj-cover{{background:radial-gradient(260px 150px at 85% 10%,#7fa8c955,transparent),linear-gradient(135deg,#3a2a1e,#171310);color:#f7efe3}}
body[data-theme="midnight-mocha"] .proj-cover small{{color:#e8d5bd}}
body[data-theme="midnight-mocha"] footer{{background:#121110;color:#d8c9b8}}
body.light[data-theme="midnight-mocha"]{{--bg:#F5EDE4;--panel:#fff8ee;--card:#fffaf1;--line:#49332926;--text:#493329;--muted:#6d5040;--a1:#7a563e;--a2:#98745C;--a3:#8a5a3b}}
body.light[data-theme="midnight-mocha"] .btn{{background:#6f4527;color:#fff8ee}}
body.light[data-theme="midnight-mocha"] .btn.ghost{{background:transparent;color:#241a12;border-color:#3d647f}}
@media(max-width:760px){{body[data-theme="midnight-mocha"] .avatar{{width:168px;height:230px}}}}

/* Four signature themes — genuinely distinct type, buttons, cards, sections */
body[data-theme="charcoal-orange"] h1,body[data-theme="charcoal-orange"] h2{{font-family:var(--font-body);font-weight:800;text-transform:uppercase;letter-spacing:-.01em}}
body[data-theme="charcoal-orange"] .btn{{border-radius:10px;background:linear-gradient(135deg,#ff7a1a,#e85d04);color:#111111;box-shadow:0 10px 26px #ff7a1a55}}
body[data-theme="charcoal-orange"] .card,body[data-theme="charcoal-orange"] .skill-tile{{border-radius:12px;border:1.5px solid #ffffff2e}}
body[data-theme="charcoal-orange"] main section:nth-child(even){{background:#ffffff08;border-radius:22px;padding:36px clamp(16px,4vw,36px);margin:20px 0}}
body[data-theme="royal-blue-white"]{{font-family:var(--font-display)}}
body[data-theme="royal-blue-white"] h1,body[data-theme="royal-blue-white"] h2{{font-weight:500;letter-spacing:-.015em}}
body[data-theme="royal-blue-white"] .btn{{border-radius:6px;background:#123a7d;color:#fff}}
body[data-theme="royal-blue-white"] .card,body[data-theme="royal-blue-white"] .skill-tile,body[data-theme="royal-blue-white"] .chart-card{{border-radius:8px;box-shadow:0 4px 18px #0b2a5b22;border-top:3px solid #3985ff}}
body[data-theme="royal-blue-white"] .chip{{border-radius:6px}}
body.light[data-theme="royal-blue-white"]{{--bg:#ffffff;--panel:#f2f6fd;--text:#0d2149;--muted:#41557a;--a1:#123a7d;--a2:#1d5fc4;--a3:#123a7d}}
body[data-theme="deep-purple-lavender"] h1,body[data-theme="deep-purple-lavender"] h2{{font-family:var(--font-body);font-weight:300;letter-spacing:-.02em}}
body[data-theme="deep-purple-lavender"] .btn{{border-radius:999px;background:linear-gradient(120deg,#8b7cff,#c084fc);color:#111111;box-shadow:0 12px 30px #8b7cff66}}
body[data-theme="deep-purple-lavender"] .card,body[data-theme="deep-purple-lavender"] .skill-tile{{border-radius:30px;border-color:#e8dfff55;background:linear-gradient(160deg,#ffffff14,#ffffff05)}}
body[data-theme="deep-purple-lavender"] main section:nth-child(odd){{background:linear-gradient(160deg,#ffffff10,transparent);border-radius:34px;padding:36px clamp(16px,4vw,36px);margin:20px 0}}
body[data-theme="cream-gold"] h1,body[data-theme="cream-gold"] h2{{font-family:var(--font-display);font-weight:500}}
body[data-theme="cream-gold"] .btn{{border-radius:999px}}
body[data-theme="cream-gold"] .card,body[data-theme="cream-gold"] .skill-tile{{border-radius:28px}}
body[data-theme="cream-gold"] main section:nth-child(even){{background:transparent}}
body.light[data-theme="cream-gold"]{{--bg:#F8F1E3;--panel:#fffaf0;--text:#33261a;--muted:#6f5a44}}
body.light[data-theme="deep-purple-lavender"]{{--bg:#F8F5FF;--panel:#ffffff;--text:#44376B;--muted:#5d4f86;--a1:#6d5aa8;--a2:#44376B;--a3:#8a76b8}}
body.light[data-theme="charcoal-orange"]{{--bg:#faf7f4;--panel:#ffffff;--text:#221a14;--muted:#5d4c3e}}

/* Per-theme hero motifs + photo-frame shapes + CTA band (reference-inspired, original SVG) */
.hero{{overflow:hidden}}
.hero-motifs{{position:absolute;inset:0;pointer-events:none;z-index:0}}
.motif{{display:none;position:absolute;right:-70px;top:56px;width:min(560px,72vw);height:auto;opacity:.42}}
body.light .motif{{opacity:.30}}
.m-fill1{{fill:var(--a1);fill-opacity:.55}}.m-fill2{{fill:var(--a2);fill-opacity:.38}}.m-fill3{{fill:var(--a3);fill-opacity:.5}}
.m-stroke{{fill:none;stroke:var(--a3);stroke-opacity:.65;stroke-width:3}}
@media(max-width:760px){{.motif{{right:-150px;top:90px;width:440px;opacity:.30}}}}
/* photo frame shapes per theme family */
body[data-theme="royal-blue-white"] .photo-ring,body[data-theme="midnight-gold"] .photo-ring,
body[data-theme="terracotta"] .photo-ring,body[data-theme="ivory-champagne"] .photo-ring{{border-radius:999px 999px 26px 26px;padding:7px}}
body[data-theme="royal-blue-white"] .avatar,body[data-theme="midnight-gold"] .avatar,
body[data-theme="terracotta"] .avatar,body[data-theme="ivory-champagne"] .avatar{{width:200px;height:277px;border-radius:999px 999px 20px 20px}}
body[data-theme="cosmic-violet"] .photo-ring,body[data-theme="neon-purple"] .photo-ring,
body[data-theme="mustard"] .photo-ring,body[data-theme="deep-purple-lavender"] .photo-ring,
body[data-theme="dusty-rose"] .photo-ring{{border-radius:58% 42% 55% 45%/48% 56% 44% 52%;padding:7px}}
body[data-theme="cosmic-violet"] .avatar,body[data-theme="neon-purple"] .avatar,
body[data-theme="mustard"] .avatar,body[data-theme="deep-purple-lavender"] .avatar,
body[data-theme="dusty-rose"] .avatar{{width:205px;height:253px;border-radius:58% 42% 55% 45%/48% 56% 44% 52%}}
body[data-theme="cream-gold"] .photo-ring,body[data-theme="emerald-forest"] .photo-ring,
body[data-theme="graphite"] .photo-ring,body[data-theme="teal-navy"] .photo-ring{{border-radius:8px 999px 8px 999px;padding:7px}}
body[data-theme="cream-gold"] .avatar,body[data-theme="emerald-forest"] .avatar,
body[data-theme="graphite"] .avatar,body[data-theme="teal-navy"] .avatar{{width:200px;height:261px;border-radius:6px 999px 6px 999px}}
body[data-theme="charcoal-orange"] .photo-ring,body[data-theme="arctic"] .photo-ring,
body[data-theme="blue"] .photo-ring,body[data-theme="mustard"] .photo-ring,
body[data-theme="midnight-silver"] .photo-ring,body[data-theme="slate-cyan"] .photo-ring{{border-radius:26px;padding:7px}}
body[data-theme="charcoal-orange"] .avatar,body[data-theme="arctic"] .avatar,
body[data-theme="blue"] .avatar,body[data-theme="mustard"] .avatar,
body[data-theme="midnight-silver"] .avatar,body[data-theme="slate-cyan"] .avatar{{width:202px;height:261px;border-radius:20px}}
body[data-theme="digital-red"] .photo-ring{{border-radius:50% 50% 50% 50%/62% 62% 38% 38%;padding:7px}}
body[data-theme="digital-red"] .avatar{{width:202px;height:261px;border-radius:50% 50% 50% 50%/62% 62% 38% 38%}}
@media(max-width:760px){{.avatar{{max-width:62vw}}}}
.cta-band{{max-width:1120px;margin:30px auto 54px;padding:34px clamp(22px,5vw,48px);border-radius:28px;display:flex;gap:24px;align-items:center;justify-content:space-between;flex-wrap:wrap;background:linear-gradient(120deg,color-mix(in srgb,var(--a1) 34%,var(--panel)),color-mix(in srgb,var(--a3) 30%,var(--panel)));border:1px solid var(--line);box-shadow:0 22px 55px #0004}}
.cta-band h2{{margin:0 0 6px;font-size:clamp(24px,3.6vw,36px)}}
.cta-band p{{margin:0;color:var(--muted)}}
.cta-band-btn{{flex:none}}
@media print{{.hero-motifs,.cta-band{{display:none!important}}}}

/* Six premium named themes: frame shapes */
body[data-theme="midnight-cyan"] .photo-ring,body[data-theme="graphite"] .photo-ring{{border-radius:24px;padding:7px}}
body[data-theme="midnight-cyan"] .avatar,body[data-theme="graphite"] .avatar{{width:202px;height:261px;border-radius:18px}}
body[data-theme="blue"] .photo-ring{{border-radius:34px;padding:7px;background:linear-gradient(150deg,#7DADFF,#315DCE,#E9EEFF)}}
body[data-theme="blue"] .avatar{{width:202px;height:261px;border-radius:28px}}
body[data-theme="charcoal-orange"] .photo-ring{{border-radius:999px 999px 24px 24px;padding:7px;background:linear-gradient(160deg,#ffb36b,#f97316,#ea580c)}}
body[data-theme="charcoal-orange"] .avatar{{width:200px;height:272px;border-radius:999px 999px 18px 18px}}
body[data-theme="cosmic-violet"] .photo-ring{{border-radius:50%;padding:7px;background:conic-gradient(from 200deg,#9333ea,#ec4899,#f472b6,#60a5fa,#9333ea)}}
body[data-theme="cosmic-violet"] .avatar{{width:212px;height:238px;border-radius:50%}}
body[data-theme="ivory-champagne"] h1,body[data-theme="ivory-champagne"] h2{{font-family:var(--font-display);font-weight:500}}
body[data-theme="midnight-cyan"] h1,body[data-theme="graphite"] h1{{letter-spacing:-.03em}}

/* Reference-rich visuals (all themes; richest in Lavender x Purple):
   floating tech badges, about image card + feature rows, stats band */
.photo-card{{position:relative;padding:34px 40px;margin:-14px -8px}}
.floating-badges{{position:absolute;inset:0;pointer-events:none;z-index:2}}
.float-badge{{position:absolute;width:58px;height:58px;display:grid;place-items:center;border-radius:19px;background:var(--panel);border:1px solid var(--line);box-shadow:0 16px 36px #0005;animation:floaty 5.2s ease-in-out infinite alternate}}
.float-badge-icon{{width:38px;height:38px}}
.float-badge-1{{top:0;left:2px;transform:rotate(-8deg)}}
.float-badge-2{{top:12%;right:0;transform:rotate(8deg);animation-delay:.7s}}
.float-badge-3{{bottom:16%;left:-4px;transform:rotate(6deg);animation-delay:1.3s}}
.float-badge-4{{bottom:0;right:16px;transform:rotate(-7deg);animation-delay:1.9s}}
.float-badge-5{{top:-6px;right:26%;width:48px;height:48px;border-radius:16px;transform:rotate(5deg);animation-delay:2.5s}}
.float-badge-5 .float-badge-icon{{width:32px;height:32px}}
.float-spark{{position:absolute;width:18px;height:18px;background:var(--a3);opacity:.85;clip-path:polygon(50% 0,62% 38%,100% 50%,62% 62%,50% 100%,38% 62%,0 50%,38% 38%);animation:floaty 4.4s ease-in-out infinite alternate}}
.float-spark-1{{top:4%;right:8%}}
.float-spark-2{{bottom:8%;left:12%;width:13px;height:13px;animation-delay:1.1s}}
@keyframes floaty{{from{{translate:0 0}}to{{translate:0 -10px}}}}
.about-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(250px,100%),1fr));gap:26px;align-items:center}}
.about-media{{position:relative;margin:0;border-radius:26px;overflow:hidden;border:1px solid var(--line);box-shadow:0 22px 50px #0004;aspect-ratio:32/27;background:var(--panel)}}
.about-photo{{width:100%;height:100%;display:block;object-fit:contain}}.about-illo{{width:100%;height:100%;display:block;object-fit:cover}}
.ai-bg{{fill:color-mix(in srgb,var(--a1) 15%,var(--panel))}}
.ai-panel{{fill:color-mix(in srgb,var(--panel) 88%,#fff);stroke:var(--line);stroke-width:2}}
.ai-a1{{fill:var(--a1)}}.ai-a2{{fill:var(--a2)}}.ai-a3{{fill:var(--a3)}}
.ai-leaf{{fill:var(--a3);opacity:.85}}.ai-pot{{fill:var(--a1)}}
.ai-screen{{fill:#221a3f;stroke:var(--a3);stroke-width:2}}
.ai-base{{fill:#312e5f}}.ai-desk{{fill:color-mix(in srgb,var(--a1) 34%,var(--panel))}}
.ai-code{{fill:none;stroke:#fff;stroke-width:7;stroke-linecap:round;stroke-linejoin:round}}
.ai-mug{{fill:var(--panel);stroke:var(--line);stroke-width:2}}
.ai-mug-handle{{fill:none;stroke:var(--a1);stroke-width:5}}
.ai-code-sm{{stroke:var(--a1);stroke-width:3.4}}
.ai-spark{{fill:var(--a1)}}
.about-role{{margin:0 0 8px;font-weight:800;font-size:15px;letter-spacing:.14em;text-transform:uppercase;color:var(--a1)}}
.about-copy .lead{{margin:0}}
.about-features{{list-style:none;margin:0;padding:0;display:grid;gap:14px}}
.about-feature{{display:flex;gap:15px;align-items:center;padding:16px 18px;border:1px solid var(--line);border-radius:20px;background:var(--card)}}
.about-feature-ic{{flex:none;width:52px;height:52px;display:grid;place-items:center;border-radius:50%;color:var(--a1);background:color-mix(in srgb,var(--a1) 15%,var(--panel))}}
.about-feature:nth-child(2) .about-feature-ic{{color:var(--a3);background:color-mix(in srgb,var(--a3) 16%,var(--panel))}}
.about-feature:nth-child(3) .about-feature-ic{{color:var(--a2);background:color-mix(in srgb,var(--a2) 16%,var(--panel))}}
.about-feature-icon{{width:25px;height:25px}}
.about-feature-text{{display:grid;gap:1px;min-width:0}}
.about-feature-text b{{font-size:16.5px;line-height:1.3}}
.about-feature-text small{{color:var(--muted);font-size:13.5px;overflow-wrap:anywhere}}
.stats-band,.cta-band{{width:min(1120px,calc(100% - 40px))}}

/* visual polish: hero name max 2 lines, about smaller illo bigger text, thumbs */
.hero h1{{font-size:clamp(38px,5.2vw,64px);line-height:1.05;max-width:14ch;text-wrap:balance}}
.hero .sub,.hero .lead{{font-size:clamp(17px,2vw,20px)}}
.about-grid{{grid-template-columns:minmax(0,.82fr) minmax(0,1.18fr);gap:34px}}
.about-media{{max-width:460px;justify-self:center;width:100%}}
.about-copy p,.about-copy .lead{{font-size:18px;line-height:1.75}}
.about-feature-text b{{font-size:17.5px}}.about-feature-text small{{font-size:14.5px}}
.proj-cover{{margin:0 0 20px;border-radius:20px}}
.grid{{gap:24px}}.card{{border-radius:26px;padding:26px;box-shadow:0 16px 44px #0002}}
section{{padding:clamp(52px,7vw,88px) 0}}
@media(max-width:760px){{.about-grid{{grid-template-columns:1fr}}.about-media{{max-width:380px}}}}
.stats-band{{margin:22px auto 0;padding:28px clamp(22px,5vw,48px);display:grid;grid-template-columns:repeat(auto-fit,minmax(min(170px,100%),1fr));gap:20px;border:1px solid var(--line);border-radius:28px;background:linear-gradient(120deg,color-mix(in srgb,var(--a1) 13%,var(--panel)),color-mix(in srgb,var(--a3) 11%,var(--panel)));box-shadow:0 22px 55px #0003}}
.stats-band-item{{display:flex;gap:14px;align-items:center;min-width:0}}
.stats-band-item+.stats-band-item{{border-left:1px solid var(--line);padding-left:20px}}
.stats-band-ic{{flex:none;width:54px;height:54px;display:grid;place-items:center;border-radius:50%;color:var(--a1);background:color-mix(in srgb,var(--a1) 15%,var(--panel))}}
.stats-band-icon{{width:26px;height:26px}}
.stats-band-text{{display:grid;gap:0;min-width:0}}
.stats-band-text strong{{font-size:32px;line-height:1.1;color:var(--text)}}
.stats-band-text span{{color:var(--muted);font-size:13.5px;font-weight:650}}
@media(max-width:900px){{.stats-band-item+.stats-band-item{{border-left:0;padding-left:0}}}}
@media(max-width:560px){{.photo-card{{padding:26px 30px}}.float-badge{{width:44px;height:44px;border-radius:15px}}.float-badge-icon{{width:30px;height:30px}}.float-badge-5,.float-spark-2{{display:none}}.about-media{{aspect-ratio:64/45}}}}
@media(prefers-reduced-motion:reduce){{.float-badge,.float-spark{{animation:none}}}}
@media print{{.floating-badges{{display:none!important}}.stats-band{{box-shadow:none;border-color:#ccc}}}}
/* Lavender x Purple: the reference look — soft violet wash, white glass
   cards, violet shadows, dark CTA band (light variant especially) */
body[data-theme="deep-purple-lavender"] .float-badge{{background:#fff;border-color:#e3d7ff;box-shadow:0 18px 40px #7c5cff4d}}
body[data-theme="deep-purple-lavender"] .photo-ring{{background:linear-gradient(150deg,#8b7cff,#c084fc 55%,#60a5fa);box-shadow:0 24px 55px #7c5cff55}}
body[data-theme="deep-purple-lavender"] .skill-tile{{box-shadow:0 14px 34px #7c5cff2e}}
body.light[data-theme="deep-purple-lavender"]{{background-image:radial-gradient(880px 520px at 12% -4%,#d9ccff,transparent),radial-gradient(820px 500px at 96% 10%,#c7e0ff,transparent),linear-gradient(180deg,#f7f3ff,#efe9ff)}}
body.light[data-theme="deep-purple-lavender"] .hero:before{{background:radial-gradient(560px 320px at 82% 16%,#b9a5ff66,transparent),radial-gradient(480px 300px at 18% 8%,#a5c8ff4d,transparent)}}
body.light[data-theme="deep-purple-lavender"] .float-badge{{width:64px;height:64px;border-radius:21px}}
body.light[data-theme="deep-purple-lavender"] .float-badge-icon{{width:42px;height:42px}}
body.light[data-theme="deep-purple-lavender"] .float-badge-5{{width:52px;height:52px}}
body.light[data-theme="deep-purple-lavender"] .float-badge-5 .float-badge-icon{{width:35px;height:35px}}
body.light[data-theme="deep-purple-lavender"] .card,body.light[data-theme="deep-purple-lavender"] .chart-card{{background:#ffffffd9;border-color:#e3d7ff;box-shadow:0 18px 44px #8b7cff24}}
body.light[data-theme="deep-purple-lavender"] .skill-tiles{{gap:14px}}
body.light[data-theme="deep-purple-lavender"] .skill-tile{{background:#fff;border-color:#ddd0ff;border-radius:24px;padding:22px 10px;box-shadow:0 16px 38px #8b7cff2b}}
body.light[data-theme="deep-purple-lavender"] .tile-badge{{width:54px;height:54px}}
body.light[data-theme="deep-purple-lavender"] .about-media{{border-color:#ddd0ff;box-shadow:0 24px 55px #8b7cff38}}
body.light[data-theme="deep-purple-lavender"] .about-feature{{background:#ffffffd9;border-color:#e3d7ff;box-shadow:0 14px 34px #8b7cff1f}}
body.light[data-theme="deep-purple-lavender"] .stats-band{{background:#ffffffd9;border-color:#e3d7ff;box-shadow:0 22px 55px #8b7cff2b}}
body.light[data-theme="deep-purple-lavender"] main section:nth-child(odd){{background:linear-gradient(160deg,#ffffffa8,transparent)}}
body.light[data-theme="deep-purple-lavender"] .cta-band{{background:linear-gradient(120deg,#1d0f3d,#3b1d78);color:#fff;border-color:#3b1d78;box-shadow:0 26px 60px #3b1d7855}}
body.light[data-theme="deep-purple-lavender"] .cta-band p{{color:#e8dfff}}
@media(max-width:560px){{body.light[data-theme="deep-purple-lavender"] .float-badge{{width:44px;height:44px}}body.light[data-theme="deep-purple-lavender"] .float-badge-icon{{width:30px;height:30px}}}}
/* ===== Signature pair: Cream Gold + Midnight Gold (16 Dec retheme) =====
   Cream Gold light = warm cream/ivory, beige/taupe + gold-brown, serif, arch.
   Cream Gold dark  = warm dark brown, cream type, champagne accents.
   Midnight Gold dark = black + champagne gold, serif, arch photo, gold
   buttons. Midnight Gold light = ivory + deep gold, same serif/arch.
   Floating skill badges, skill icon tiles, project image covers, the
   real-count stats band and the CTA band are all restyled per theme. */
body[data-theme="cream-gold"],body[data-theme="midnight-gold"]{{font-family:var(--font-body)}}
body[data-theme="cream-gold"] h1,body[data-theme="cream-gold"] h2,body[data-theme="cream-gold"] h3,body[data-theme="cream-gold"] .logo,
body[data-theme="midnight-gold"] h1,body[data-theme="midnight-gold"] h2,body[data-theme="midnight-gold"] h3,body[data-theme="midnight-gold"] .logo{{font-family:var(--font-display);font-weight:500;letter-spacing:-.01em}}
body[data-theme="cream-gold"] .eyebrow,body[data-theme="midnight-gold"] .eyebrow{{display:inline-flex;align-items:center;gap:8px;border:1px solid var(--line);background:var(--card);border-radius:999px;padding:6px 16px}}
body[data-theme="cream-gold"] .photo-ring,body[data-theme="midnight-gold"] .photo-ring{{border-radius:999px 999px 30px 30px;padding:8px}}
body[data-theme="cream-gold"] .avatar,body[data-theme="midnight-gold"] .avatar{{width:216px;height:297px;border-radius:999px 999px 24px 24px}}
body[data-theme="cream-gold"] .card,body[data-theme="cream-gold"] .chart-card,body[data-theme="cream-gold"] .skill-tile,body[data-theme="cream-gold"] .about-feature,
body[data-theme="midnight-gold"] .card,body[data-theme="midnight-gold"] .chart-card,body[data-theme="midnight-gold"] .skill-tile,body[data-theme="midnight-gold"] .about-feature{{border-radius:28px}}
body[data-theme="cream-gold"] .about-media,body[data-theme="midnight-gold"] .about-media{{border-radius:999px 999px 28px 28px}}
body[data-theme="cream-gold"] .proj-cover,body[data-theme="midnight-gold"] .proj-cover{{border-radius:22px}}
body[data-theme="cream-gold"] .stats-band,body[data-theme="cream-gold"] .cta-band,
body[data-theme="midnight-gold"] .stats-band,body[data-theme="midnight-gold"] .cta-band{{border-radius:34px}}
body[data-theme="cream-gold"] .float-badge,body[data-theme="midnight-gold"] .float-badge{{width:64px;height:64px;border-radius:21px}}
body[data-theme="cream-gold"] .float-badge-icon,body[data-theme="midnight-gold"] .float-badge-icon{{width:42px;height:42px}}
body[data-theme="cream-gold"] .skill-tile,body[data-theme="midnight-gold"] .skill-tile{{padding:22px 10px}}
body[data-theme="cream-gold"] .tile-badge,body[data-theme="midnight-gold"] .tile-badge{{width:54px;height:54px}}
body[data-theme="cream-gold"] main section,body[data-theme="midnight-gold"] main section{{border-radius:34px;padding:44px clamp(18px,4vw,42px) 40px;margin:26px 0}}
/* Cream Gold — dark variant (warm dark brown) */
body[data-theme="cream-gold"]{{background-image:radial-gradient(880px 520px at 10% -4%,#3a2a18,transparent),radial-gradient(820px 500px at 96% 10%,#2e2114,transparent),linear-gradient(180deg,#20170f,#171008)}}
body[data-theme="cream-gold"] .btn{{background:linear-gradient(135deg,#e0bd85,#c6a15b);color:#1d150e;box-shadow:0 14px 34px #0006}}
body[data-theme="cream-gold"] .btn.ghost{{background:transparent;color:var(--text);border:1px solid #e0bd85}}
body[data-theme="cream-gold"] .photo-ring{{background:linear-gradient(160deg,#d9c9a3,#c6a15b 55%,#3a2a18);box-shadow:0 26px 60px #0008}}
body[data-theme="cream-gold"] .avatar.initials{{font-family:var(--font-display);background:linear-gradient(160deg,#96682e,#241a10);color:#faf3e3}}
body[data-theme="cream-gold"] .float-badge{{background:#2e2114;border-color:#e0bd8555;box-shadow:0 18px 42px #0007}}
body[data-theme="cream-gold"] .card,body[data-theme="cream-gold"] .chart-card,body[data-theme="cream-gold"] .skill-tile,body[data-theme="cream-gold"] .about-feature,body[data-theme="cream-gold"] .stats-band{{background:#2a2016cc;border-color:#e0bd8533;box-shadow:0 20px 48px #0005}}
body[data-theme="cream-gold"] main section:nth-child(odd){{background:linear-gradient(160deg,#ffffff0d,transparent)}}
body[data-theme="cream-gold"] .cta-band{{background:linear-gradient(120deg,#241a10,#3a2a18);color:#faf3e3;border-color:#e0bd8544;box-shadow:0 26px 60px #0007}}
body[data-theme="cream-gold"] .cta-band p{{color:#e8dcc0}}
body[data-theme="cream-gold"] .cta-band .btn{{background:linear-gradient(135deg,#f3e9d2,#d9c9a3);color:#241a10}}
body[data-theme="cream-gold"] footer{{background:#171008;color:#d8c9a8}}
/* Cream Gold — light variant (warm cream/ivory + gold-brown) */
body.light[data-theme="cream-gold"]{{--bg:#F8F1E3;--panel:#fffaf0;--card:#fffaf0;--line:#33261a26;--text:#33261a;--muted:#6f5a44;--a1:#8c5a24;--a2:#7a4f22;--a3:#96682e;background-image:radial-gradient(880px 520px at 10% -4%,#f6e8c8,transparent),radial-gradient(820px 500px at 96% 10%,#f0e4c8,transparent),linear-gradient(180deg,#faf5e9,#f3ead6)}}
body.light[data-theme="cream-gold"] .hero:before{{background:radial-gradient(560px 320px at 82% 16%,#e3cf9f66,transparent),radial-gradient(480px 300px at 18% 8%,#e7d9b84d,transparent)}}
body.light[data-theme="cream-gold"] .btn{{background:linear-gradient(135deg,#7a4f22,#96682e);color:#fff8ec;box-shadow:0 14px 34px #7a4f2240}}
body.light[data-theme="cream-gold"] .btn.ghost{{background:transparent;color:#33261a;border:1px solid #8c5a24}}
body.light[data-theme="cream-gold"] .photo-ring{{background:linear-gradient(160deg,#e9dfc6,#e0bd85 55%,#8c5a24);box-shadow:0 26px 60px #6e4f2240}}
body.light[data-theme="cream-gold"] .float-badge{{background:#fffaf0;border-color:#eadfc2;box-shadow:0 18px 42px #6e4f2233}}
body.light[data-theme="cream-gold"] .card,body.light[data-theme="cream-gold"] .chart-card,body.light[data-theme="cream-gold"] .about-feature,body.light[data-theme="cream-gold"] .stats-band{{background:#fffaf0e6;border-color:#e4ddc9;box-shadow:0 20px 48px #6e4f2224}}
body.light[data-theme="cream-gold"] .skill-tile{{background:#fffaf0;border-color:#eadfc2;box-shadow:0 16px 38px #6e4f2226}}
body.light[data-theme="cream-gold"] .about-media{{border-color:#eadfc2;box-shadow:0 24px 55px #6e4f2233}}
body.light[data-theme="cream-gold"] main section:nth-child(odd){{background:linear-gradient(160deg,#fffaf0b3,transparent)}}
body.light[data-theme="cream-gold"] .cta-band{{background:linear-gradient(120deg,#241a10,#3a2a18);color:#faf3e3;border-color:#241a10;box-shadow:0 26px 60px #241a1055}}
body.light[data-theme="cream-gold"] .cta-band p{{color:#e8dcc0}}
body.light[data-theme="cream-gold"] .cta-band .btn{{background:linear-gradient(135deg,#f3e9d2,#d9c9a3);color:#241a10}}
body.light[data-theme="cream-gold"] footer{{background:#241a10;color:#e8dcc0}}
/* Midnight Gold — dark variant (black + champagne gold) */
body[data-theme="midnight-gold"]{{background-image:radial-gradient(880px 520px at 10% -4%,#2a2113,transparent),radial-gradient(820px 500px at 96% 10%,#1f180d,transparent),linear-gradient(180deg,#0d0b09,#070605)}}
body[data-theme="midnight-gold"] .btn{{background:linear-gradient(135deg,#F5E6C8,#D4AF37);color:#1a1408;box-shadow:0 14px 36px #D4AF3745}}
body[data-theme="midnight-gold"] .btn.ghost{{background:transparent;color:#f7ecd7;border:1px solid #D4AF37}}
body[data-theme="midnight-gold"] .photo-ring{{background:linear-gradient(160deg,#F5E6C8,#D4AF37 55%,#6e5218);box-shadow:0 26px 64px #000a,0 0 0 1px #D4AF3733}}
body[data-theme="midnight-gold"] .avatar.initials{{font-family:var(--font-display);background:linear-gradient(160deg,#3a2d16,#171410);color:#F5E6C8}}
body[data-theme="midnight-gold"] .float-badge{{background:#1d1811;border-color:#D4AF3744;box-shadow:0 18px 44px #0009}}
body[data-theme="midnight-gold"] .card,body[data-theme="midnight-gold"] .chart-card,body[data-theme="midnight-gold"] .skill-tile,body[data-theme="midnight-gold"] .about-feature,body[data-theme="midnight-gold"] .stats-band{{background:#171410d9;border-color:#D4AF372e;box-shadow:0 20px 50px #0008}}
body[data-theme="midnight-gold"] main section:nth-child(odd){{background:linear-gradient(160deg,#D4AF370f,transparent)}}
body[data-theme="midnight-gold"] .cta-band{{background:linear-gradient(120deg,#171208,#2a2113);color:#f7ecd7;border-color:#D4AF3755;box-shadow:0 26px 64px #000a}}
body[data-theme="midnight-gold"] .cta-band p{{color:#e8dcc0}}
body[data-theme="midnight-gold"] footer{{background:#070605;color:#d8c9a8}}
/* Midnight Gold — light variant (ivory + deep gold) */
body.light[data-theme="midnight-gold"]{{--bg:#faf6ec;--panel:#fffdf7;--card:#fffdf7;--line:#6e521826;--text:#211a10;--muted:#5d4f38;--a1:#7a5a1e;--a2:#8a6a2a;--a3:#6e5218;background-image:radial-gradient(880px 520px at 10% -4%,#f0e2c0,transparent),radial-gradient(820px 500px at 96% 10%,#f6ecd4,transparent),linear-gradient(180deg,#fdfaf2,#f7efdb)}}
body.light[data-theme="midnight-gold"] .hero:before{{background:radial-gradient(560px 320px at 82% 16%,#D4AF3759,transparent),radial-gradient(480px 300px at 18% 8%,#d9c9a34d,transparent)}}
body.light[data-theme="midnight-gold"] .btn{{background:linear-gradient(135deg,#F5E6C8,#D4AF37);color:#1a1408;box-shadow:0 14px 34px #8a6a2a40}}
body.light[data-theme="midnight-gold"] .btn.ghost{{background:transparent;color:#211a10;border:1px solid #7a5a1e}}
body.light[data-theme="midnight-gold"] .photo-ring{{background:linear-gradient(160deg,#F5E6C8,#D4AF37 55%,#7a5a1e);box-shadow:0 26px 60px #6e521840}}
body.light[data-theme="midnight-gold"] .float-badge{{background:#fffdf7;border-color:#eadfc2;box-shadow:0 18px 42px #6e521833}}
body.light[data-theme="midnight-gold"] .card,body.light[data-theme="midnight-gold"] .chart-card,body.light[data-theme="midnight-gold"] .about-feature,body.light[data-theme="midnight-gold"] .stats-band{{background:#fffdf7e6;border-color:#eadfc2;box-shadow:0 20px 48px #6e521824}}
body.light[data-theme="midnight-gold"] .skill-tile{{background:#fffdf7;border-color:#eadfc2;box-shadow:0 16px 38px #6e521826}}
body.light[data-theme="midnight-gold"] .about-media{{border-color:#eadfc2;box-shadow:0 24px 55px #6e521833}}
body.light[data-theme="midnight-gold"] main section:nth-child(odd){{background:linear-gradient(160deg,#fffdf7b3,transparent)}}
body.light[data-theme="midnight-gold"] .cta-band{{background:linear-gradient(120deg,#171208,#2a2113);color:#f7ecd7;border-color:#171208;box-shadow:0 26px 60px #17120855}}
body.light[data-theme="midnight-gold"] .cta-band p{{color:#e8dcc0}}
body.light[data-theme="midnight-gold"] footer{{background:#171208;color:#e8dcc0}}

/* Light-palette themes: exact palette in Light */
body.light[data-theme="dusty-rose"]{{--bg:#FAF3F1;--panel:#fffaf8;--card:#fffaf8;--line:#75505A26;--text:#3d272e;--muted:#75505A;--a1:#9c5f6d;--a2:#75505A;--a3:#a86a72}}
body.light[data-theme="powder-blue"]{{--bg:#F1F7FA;--panel:#ffffff;--card:#ffffff;--line:#31566E26;--text:#1d3a4d;--muted:#31566E;--a1:#2f6d8f;--a2:#31566E;--a3:#3d7d9e}}
body.light[data-theme="olive"]{{--bg:#F6F0DF;--panel:#fffdf4;--card:#fffdf4;--line:#525a3a26;--text:#2c331f;--muted:#525a3a;--a1:#5c6636;--a2:#39402A;--a3:#6d7740}}
body.light[data-theme="terracotta"]{{--bg:#F7E9DD;--panel:#fff8f0;--card:#fff8f0;--line:#63392D26;--text:#4a2a20;--muted:#63392D;--a1:#9c4a33;--a2:#63392D;--a3:#a85a40}}
body.light[data-theme="coral"]{{--bg:#F8F4EF;--panel:#ffffff;--card:#ffffff;--line:#3d5a5e26;--text:#173f45;--muted:#3d5a5e;--a1:#087E8B;--a2:#c94f45;--a3:#b06a4a}}
body.light[data-theme="arctic"]{{--bg:#EAF5FA;--panel:#ffffff;--card:#ffffff;--line:#31566e26;--text:#173D59;--muted:#31566e;--a1:#1f6a8c;--a2:#173D59;--a3:#287FA5}}
@media(max-width:760px){{body[data-theme="cream-gold"] .avatar,body[data-theme="midnight-gold"] .avatar{{width:176px;height:243px}}body[data-theme="cream-gold"] .float-badge,body[data-theme="midnight-gold"] .float-badge{{width:48px;height:54px}}body[data-theme="cream-gold"] .float-badge-icon,body[data-theme="midnight-gold"] .float-badge-icon{{width:32px;height:36px}}}}

/* Classy portfolio layer (original, reference-inspired ideas only):
   floating pill nav, hello chip, circular photo, serif name, CTA footer.
   Colours come from theme vars so cream/dark-gold/lavender all adapt. */
nav{{inset:14px clamp(12px,4vw,40px) auto;border:1px solid var(--line);border-radius:999px;box-shadow:0 18px 44px #0000002b;padding:10px 18px}}
nav .links a{{padding:7px 13px;border-radius:999px}}
nav .links a:hover,nav .links a.active{{background:color-mix(in srgb,var(--a1) 16%,transparent);text-decoration:none}}
.hero{{padding-top:168px}}
.hello-chip{{display:inline-flex;align-items:center;gap:9px;padding:8px 16px;border:1px solid var(--line);border-radius:999px;background:var(--card);letter-spacing:.14em}}
.hello-dot{{width:8px;height:8px;border-radius:50%;background:var(--a1);box-shadow:0 0 0 4px color-mix(in srgb,var(--a1) 22%,transparent)}}
.hero h1{{font-family:var(--font-display);font-weight:500}}
.photo-ring{{border-radius:50%}}
.avatar{{border-radius:50%}}
.card,.chart-card{{border-radius:26px}}
.cta-band{{border-radius:32px}}
footer{{letter-spacing:.02em}}
@media(max-width:820px){{nav{{border-radius:26px}}nav .links{{top:calc(100% + 8px);border-radius:22px;border:1px solid var(--line)}}}}
@media(max-width:700px){{.hero{{padding-top:150px}}}}

/* GLOBAL: profile photo/initials strictly circular 1:1 in every theme/layout/mode */
.photo-ring{{border-radius:50%!important;overflow:hidden;flex-shrink:0;aspect-ratio:1/1}}
.avatar,.avatar.initials{{width:clamp(200px,26vw,280px)!important;height:clamp(200px,26vw,280px)!important;aspect-ratio:1/1!important;border-radius:50%!important;object-fit:cover!important;object-position:center!important;overflow:hidden;flex-shrink:0}}
.avatar-sm,.initials-sm{{width:58px!important;height:58px!important;aspect-ratio:1/1!important;border-radius:50%!important;object-fit:cover!important;object-position:center!important;overflow:hidden;flex-shrink:0}}
@media(max-width:760px){{.avatar,.avatar.initials{{width:clamp(168px,58vw,220px)!important;height:clamp(168px,58vw,220px)!important}}}}
h1,h2,h3,.logo{{font-family:var(--font-display);letter-spacing:-.015em}}
.hero h1{{font-weight:500}}
body{{font-feature-settings:'kern' 1,'liga' 1;text-rendering:optimizeLegibility}}
.typing-line{{font-family:var(--font-display);font-size:clamp(24px,3.4vw,38px);color:var(--a1);margin:4px 0 14px;min-height:1.3em}}.typing-caret{{display:inline-block;width:2px;height:.95em;background:var(--a1);margin-left:5px;vertical-align:-.12em;animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.tilt{{transition:box-shadow .35s ease;position:relative;will-change:transform}}.tilt:before{{content:'';position:absolute;inset:0;border-radius:inherit;background:radial-gradient(420px circle at var(--mx,50%) var(--my,50%),color-mix(in srgb,var(--a1) 18%,transparent),transparent 55%);opacity:0;transition:opacity .3s;pointer-events:none;z-index:1}}.tilt:hover:before{{opacity:1}}.tilt:hover{{box-shadow:0 30px 70px #0006}}
.proj-featured{{outline:1px solid color-mix(in srgb,var(--a1) 55%,transparent);box-shadow:0 28px 64px #0005}}.featured-badge{{display:inline-block;margin:0 0 12px;padding:6px 12px;border-radius:999px;background:linear-gradient(135deg,var(--a1),var(--a3));color:var(--bg);font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase}}
.timeline{{position:relative}}.timeline:before{{content:'';position:absolute;left:19px;top:8px;bottom:8px;width:2px;background:linear-gradient(var(--a1),var(--a3),transparent);opacity:.65}}.t-item .dot{{box-shadow:0 0 0 6px color-mix(in srgb,var(--a1) 16%,transparent),0 10px 24px #0005}}
#progress{{box-shadow:0 0 18px var(--a1)}}
@media(prefers-reduced-motion:reduce){{.typing-caret{{animation:none}}.tilt{{transition:none}}}}
/* Nav anchors never hide content: sticky-header offset + reveal safety */
section[id],header[id],main[id]{{scroll-margin-top:118px}}
.about-no-media{{grid-template-columns:minmax(0,1fr)}}
.about-no-media .about-copy{{max-width:72ch}}
.contact-icons{{display:flex;gap:14px;flex-wrap:wrap;align-items:center;padding:18px 2px 20px}}
.contact-icon{{width:54px;height:54px;display:grid;place-items:center;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--a1);cursor:pointer;text-decoration:none;font:inherit;transition:transform .2s,border-color .2s,background .2s}}
.contact-icon:hover{{transform:translateY(-3px);border-color:var(--a1);background:color-mix(in srgb,var(--a1) 14%,transparent);text-decoration:none}}
.contact-icon:focus-visible{{outline:3px solid var(--a1);outline-offset:3px}}
.contact-ic{{width:24px;height:24px}}
.contact-static{{cursor:default;color:var(--muted)}}
.contact-static:hover{{transform:none;border-color:var(--line);background:var(--card)}}
.copy-email.copied{{border-color:var(--a3);color:var(--a3)}}
.achievement-card{{border-color:color-mix(in srgb,var(--a3) 45%,var(--line))}}
.achievement-card .trophy-ic{{width:22px;height:22px;color:var(--a3)}}
.cover-v1{{filter:hue-rotate(16deg)}}.cover-v2{{filter:hue-rotate(-16deg)}}
.cover-v3{{filter:hue-rotate(32deg) saturate(1.2)}}
@media(max-width:560px){{.contact-icon{{width:48px;height:48px}}.contact-ic{{width:22px;height:22px}}section[id],header[id],main[id]{{scroll-margin-top:150px}}.hero{{padding-top:150px}}}}
@media(prefers-reduced-motion:reduce){{.contact-icon{{transition:none}}.contact-icon:hover{{transform:none}}}}

/* Mobile responsiveness + spacing (17 Dec): even phone rhythm for the
   generated portfolio. Spacing/sizing only — theme colours (incl.
   cream-gold) untouched; photo stays strictly circular. */
@media(max-width:760px){{
 nav{{inset:10px 12px auto;padding:8px 12px;gap:8px;border-radius:24px}}
 nav .logo{{font-size:15px}}
 #themeSel{{min-width:0;max-width:38vw}}
 #layoutSel{{min-width:0;max-width:27vw}}
 nav button#mode{{padding:6px 10px}}
 .hero{{padding:124px 18px 44px}}
 .hero-grid{{gap:24px}}
 .hero h1{{font-size:clamp(34px,10vw,44px);margin:12px 0 8px}}
 .typing-line{{font-size:clamp(21px,6vw,28px);margin-bottom:10px}}
 .intro,.lead{{font-size:16px}}
 .cta{{gap:10px;margin-top:18px}}
 .cta .btn{{padding:11px 20px}}
 .photo-card{{padding:18px 22px;margin:0;justify-content:center}}
 .avatar,.avatar.initials{{width:clamp(150px,48vw,190px)!important;height:clamp(150px,48vw,190px)!important}}
 main{{padding:6px 18px 54px}}
 section{{padding:36px 0}}
 body[data-theme="cream-gold"] main section,body[data-theme="midnight-gold"] main section{{padding:28px 16px 24px;margin:18px 0;border-radius:26px}}
 h2{{margin:6px 0 18px}}
 .grid,.charts{{gap:14px}}
 .card,.chart-card{{padding:20px;border-radius:22px}}
 .stats{{gap:10px;margin-top:20px}}
 .stat{{padding:16px}}
 .stat strong{{font-size:28px}}
 .stats-band,.cta-band{{width:calc(100% - 36px)}}
 .stats-band{{padding:20px 18px;gap:14px;margin-top:18px;border-radius:24px}}
 .cta-band{{padding:24px 20px;gap:16px;margin:22px auto 40px;border-radius:24px}}
 .about-grid{{gap:20px}}
 .about-feature{{padding:14px 16px;gap:12px}}
 .skill-tiles{{grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:10px}}
 .skill-tile{{padding:15px 8px}}
 .timeline{{margin-left:4px;padding-left:24px;gap:14px}}
 .timeline:before{{left:13px}}
 .t-item .dot{{left:-33px}}
 .bar-row{{grid-template-columns:minmax(84px,1fr) 1.6fr 26px;gap:9px}}
 .donut-wrap{{gap:14px;justify-content:center}}
 .contact-icons{{gap:11px;padding:14px 2px 16px}}
 footer{{padding:28px 18px}}
 #topBtn{{right:14px;bottom:14px;width:44px;height:44px}}
}}
@media(max-width:420px){{
 .hero{{padding:118px 16px 40px}}
 main{{padding-left:16px;padding-right:16px}}
 .stats-band,.cta-band{{width:calc(100% - 32px)}}
 .card,.chart-card{{padding:18px}}
 .eyebrow,.hello-chip{{letter-spacing:.1em}}
}}

/* Top reference-style hero (ideas only, original): bold name, accent
   underline, glowing backdrop blob behind strictly circular photo. */
.hero{{max-width:1180px}}
.hero h1{{font-size:clamp(46px,7vw,82px);font-weight:600;line-height:1.02;max-width:12ch}}
.hero h1:after{{content:"";display:block;width:min(220px,55%);height:6px;margin-top:14px;border-radius:999px;background:linear-gradient(90deg,var(--a1),var(--a3))}}
.hero .hello-chip{{text-transform:none;letter-spacing:.04em;font-size:15px}}
.photo-card:before{{content:"";position:absolute;inset:6% 2%;border-radius:46% 54% 52% 48%/58% 46% 54% 42%;background:linear-gradient(150deg,color-mix(in srgb,var(--a1) 72%,transparent),color-mix(in srgb,var(--a3) 55%,transparent));opacity:.85;z-index:-1;filter:saturate(1.15)}}
.photo-ring{{border-radius:50%!important;aspect-ratio:1/1;overflow:hidden;box-shadow:0 30px 70px #0007,0 0 0 6px color-mix(in srgb,var(--a1) 35%,transparent)}}
.avatar,.avatar.initials{{border-radius:50%!important;aspect-ratio:1/1!important;object-fit:cover!important}}
.hero .cta .btn{{padding:14px 26px;font-size:16px}}
@media(max-width:760px){{.hero h1{{font-size:clamp(38px,11vw,52px)}}.photo-card:before{{inset:10% 8%}}}}
</style></head>
<body{" class=\"light\"" if theme=="cream-gold" else ""} data-theme="{theme}" data-layout="{layout}"><a class="skip" href="#main">Skip to content</a><div id="progress"></div>
<nav><a class="logo" href="#top">{escape(first)}<b>.dev</b></a>
<button id="menuBtn" type="button" aria-label="Toggle navigation menu" aria-expanded="false">☰</button>
<div class="links" id="navLinks">{nav_html}</div>
<select id="themeSel" aria-label="Colour theme">{theme_opts}</select>
<select id="layoutSel" aria-label="Layout">{layout_opts}</select>
<button id="mode" type="button" aria-label="Switch to {'Dark' if theme=='cream-gold' else 'Light'}" title="Light / Dark">{'🌙 Dark' if theme=='cream-gold' else '☀ Light'}</button></nav>
<header class="hero" id="top">{hero_motifs}<div class="hero-grid"><div><div class="eyebrow hello-chip"><span class="hello-dot" aria-hidden="true"></span>{'Welcome' if name_missing else 'Hello, I&rsquo;m'}</div>
<h1>{escape(name)}</h1>{typing_html}
{f'<p class="intro">{intro}</p>' if intro else ''}<div class="cta">{contact[0] if contact and p.get('email') else ''}{'<a class="btn ghost" href="#contact">Contact</a>' if contact_inner else ''}</div></div>{photo_html}</div></header>
{marquee}<main id="main" tabindex="-1">{''.join(sections)}</main>
{stats_band}
<div class="cta-band"><div><h2>Let&rsquo;s build something great together.</h2><p>{escape(headline + " — " if headline else "")}{escape(name)}</p></div>{'<a class="btn cta-band-btn" href="#contact">Get in touch</a>' if contact_inner else ''}</div>
<button id="topBtn" type="button" aria-label="Back to top">↑</button><footer>Generated from a resume with Resume &rarr; Portfolio</footer>
<script>
var b=document.body;
document.getElementById('themeSel').onchange=function(){{b.dataset.theme=this.value}};
document.getElementById('layoutSel').onchange=function(){{b.dataset.layout=this.value}};
var menuBtn=document.getElementById('menuBtn');
menuBtn.onclick=function(){{var l=document.getElementById('navLinks');l.classList.toggle('open');menuBtn.setAttribute('aria-expanded',l.classList.contains('open'))}};
var mode=document.getElementById('mode');
function label(){{var light=b.classList.contains('light');mode.textContent=light?'🌙 Dark':'☀ Light';mode.setAttribute('aria-label',light?'Switch to Dark':'Switch to Light')}}label();
mode.onclick=function(){{b.classList.toggle('light');label()}};
var reveals=document.querySelectorAll('.reveal');
function showReveal(el){{el.classList.add('in')}}
if('IntersectionObserver' in window){{
 var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{showReveal(e.target);io.unobserve(e.target)}}}})}},{{threshold:0,rootMargin:'0px 0px 18% 0px'}});
 reveals.forEach(function(el){{io.observe(el)}});
}}else{{reveals.forEach(showReveal)}}
/* Fallback: content must never stay hidden if IO never fires (e.g. inside a
   preview iframe). Anything in/near the viewport is revealed after 1.2s. */
setTimeout(function(){{reveals.forEach(function(el){{var r=el.getBoundingClientRect();if(r.top<innerHeight*1.15)showReveal(el)}})}},1200);
document.querySelectorAll('a[href^="#"]').forEach(function(a){{a.addEventListener('click',function(ev){{var id=a.getAttribute('href').slice(1);var target=id?document.getElementById(id):null;if(!target)return;ev.preventDefault();target.classList.add('in');var navLinks=document.getElementById('navLinks');if(navLinks)navLinks.classList.remove('open');menuBtn.setAttribute('aria-expanded','false');target.scrollIntoView({{behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'}});try{{history.replaceState(null,'','#'+id)}}catch(e){{}}if(id==='main')target.focus({{preventScroll:true}});}})}});
if(location.hash){{var _t=document.getElementById(location.hash.slice(1));if(_t)_t.classList.add('in')}}
var reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
var counted=new WeakSet();function runCount(el){{if(counted.has(el))return;counted.add(el);var end=parseInt(el.dataset.count,10);if(!isFinite(end)||reduced){{el.textContent=end;return}}var start=null;function tick(ts){{if(!start)start=ts;var q=Math.min((ts-start)/900,1);el.textContent=Math.round(end*(1-Math.pow(1-q,3)));if(q<1)requestAnimationFrame(tick)}}requestAnimationFrame(tick)}}
if('IntersectionObserver' in window){{var cio=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{runCount(e.target);cio.unobserve(e.target)}}}})}},{{threshold:.4}});document.querySelectorAll('[data-count]').forEach(function(el){{cio.observe(el)}})}}else document.querySelectorAll('[data-count]').forEach(runCount);
var progress=document.getElementById('progress'),topBtn=document.getElementById('topBtn');
function onScroll(){{var h=document.documentElement,d=h.scrollHeight-h.clientHeight;progress.style.width=(d>0?h.scrollTop/d*100:0)+'%';topBtn.classList.toggle('show',h.scrollTop>600)}}
var sTick=false;addEventListener('scroll',function(){{if(sTick)return;sTick=true;requestAnimationFrame(function(){{sTick=false;onScroll()}})}},{{passive:true}});onScroll();
topBtn.onclick=function(){{scrollTo({{top:0,behavior:reduced?'auto':'smooth'}})}};
var navA={{}};document.querySelectorAll('nav .links a').forEach(function(a){{navA[a.getAttribute('href').slice(1)]=a}});
var spy=('IntersectionObserver' in window)?new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{Object.values(navA).forEach(function(a){{a.classList.remove('active')}});if(navA[e.target.id])navA[e.target.id].classList.add('active')}}}})}},{{rootMargin:'-40% 0px -55% 0px'}}):null;
if('IntersectionObserver' in window)document.querySelectorAll('main section[id]').forEach(function(el){{spy.observe(el)}});
var ce=document.getElementById('copyEmail');
if(ce)ce.onclick=function(){{var st=document.getElementById('copyEmailStatus');
 var done=function(){{ce.classList.add('copied');ce.setAttribute('title','Copied!');if(st)st.textContent='Email address copied';setTimeout(function(){{ce.classList.remove('copied');ce.setAttribute('title','Copy email');if(st)st.textContent=''}},1800)}};
 var fail=function(){{ce.setAttribute('title','Copy failed');if(st)st.textContent='Copy failed. Email address is '+ce.dataset.email;setTimeout(function(){{ce.setAttribute('title','Copy email')}},2200)}};
 var fallback=function(){{try{{var ta=document.createElement('textarea');ta.value=ce.dataset.email;ta.setAttribute('readonly','');ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();var ok=document.execCommand('copy');ta.remove();if(ok)done();else fail()}}catch(e){{fail()}}}};
 if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(ce.dataset.email).then(done).catch(fallback);
 else fallback();}};
var tr=document.getElementById('typingRole');
if(tr&&!reduced){{try{{var roles=JSON.parse(tr.dataset.roles||'[]');if(roles.length>1){{var ri=0,ci=roles[0].length,del=false;function typeTick(){{var word=roles[ri];if(!del){{ci++;tr.textContent=word.slice(0,ci);if(ci>=word.length){{del=true;return setTimeout(typeTick,1700)}}return setTimeout(typeTick,55)}}ci--;tr.textContent=word.slice(0,ci);if(ci<=0){{del=false;ri=(ri+1)%roles.length;return setTimeout(typeTick,350)}}setTimeout(typeTick,28)}}del=true;setTimeout(typeTick,1700)}}}}catch(e){{}}}}
if(!reduced&&matchMedia('(pointer:fine)').matches)document.querySelectorAll('.card.proj,.photo-card').forEach(function(card){{card.classList.add('tilt');var tick=false;card.addEventListener('pointermove',function(e){{if(tick)return;tick=true;var cx=e.clientX,cy=e.clientY;requestAnimationFrame(function(){{tick=false;var r=card.getBoundingClientRect(),x=(cx-r.left)/r.width,y=(cy-r.top)/r.height;card.style.setProperty('--mx',(x*100)+'%');card.style.setProperty('--my',(y*100)+'%');card.style.transform='perspective(900px) rotateX('+((.5-y)*5)+'deg) rotateY('+((x-.5)*6)+'deg) translateY(-3px)'}})}});card.addEventListener('pointerleave',function(){{card.style.transform=''}})}});
var ss=document.getElementById('skillSearch');
if(ss){{var chips=[].slice.call(document.querySelectorAll('#skillGrid .chip'));
 var cards=[].slice.call(document.querySelectorAll('#skillGrid .skill-card'));
 ss.oninput=function(){{var q=ss.value.trim().toLowerCase(),shown=0;
  chips.forEach(function(c){{var hit=!q||c.textContent.toLowerCase().indexOf(q)>-1;c.style.display=hit?'':'none';if(hit)shown++}});
  cards.forEach(function(card){{var any=[].some.call(card.querySelectorAll('.chip'),function(c){{return c.style.display!=='none'}});card.style.display=any?'':'none'}});
  document.getElementById('skillCount').textContent=q?shown+' matching skill'+(shown===1?'':'s'):'';}};}}
</script></body></html>"""
