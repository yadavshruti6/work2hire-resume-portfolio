"""Structured profile -> premium standalone portfolio HTML.

Fully dynamic: every word comes from the uploaded resume. One entry =
one card. Missing sections are omitted, nothing is invented.
Theme system: existing Orange / Blue / Purple retained, plus premium
multi-colour combinations and the Rodic dark-navy theme. Layouts:
Modern, Minimal, Bento, Editorial. Switching is instant (CSS vars),
no re-processing. Light/dark mode included.
"""
import re
from html import escape

# name -> (bg, panel, text, muted, accent, accent2, accent3, light_bg, light_text)
THEMES = {
    "rodic":       ("#070b16", "#0e1526", "#eef2ff", "#a7b0cc", "#2dd4bf", "#38bdf8", "#a78bfa"),
    "orange":      ("#160d07", "#241209", "#fff4ec", "#cbb3a3", "#F97316", "#fb923c", "#FFB36B"),
    "blue":        ("#070d1f", "#0d1730", "#eaf1ff", "#a3b4d6", "#2563EB", "#3B82F6", "#60A5FA"),
    "purple":      ("#130722", "#1e0f38", "#f3eaff", "#bda9dd", "#9333EA", "#a855f7", "#EC4899"),
    "arctic-blue": ("#0a1128", "#101c3f", "#ffffff", "#b9c8e8", "#3B82F6", "#172554", "#93c5fd"),
    "royal-purple": ("#1E1038", "#2a1850", "#f5f0ff", "#c4b5e8", "#7C3AED", "#60A5FA", "#a78bfa"),
    "charcoal-ember": ("#202124", "#2b2c2f", "#fff7ed", "#c9c2b8", "#F97316", "#FFB36B", "#ea580c"),
    "midnight-mint": ("#0F172A", "#16233d", "#f8fafc", "#a8bdd6", "#14B8A6", "#2dd4bf", "#38bdf8"),
    "cosmic-violet": ("#181028", "#241640", "#fdf4ff", "#cdb8e8", "#9333EA", "#EC4899", "#f472b6"),
    "ocean-breeze": ("#082f49", "#0c3f63", "#f0f9ff", "#a5cbe8", "#1D4ED8", "#06B6D4", "#67e8f9"),
    "obsidian-gold": ("#171717", "#232323", "#fffbeb", "#d6c9a8", "#D97706", "#E7C58B", "#f59e0b"),
    "sunset-luxe": ("#2a1408", "#3d1e0c", "#FFF7ED", "#e3c3a5", "#EA580C", "#F97316", "#7C2D12"),
    "rose-amethyst": ("#2b0a1e", "#3d1030", "#FDF2F8", "#e5b8d2", "#BE185D", "#7C3AED", "#f472b6"),
    "emerald-forest": ("#052e22", "#0a4030", "#ECFDF5", "#a7d8c4", "#16A34A", "#A3E635", "#34d399"),
    "emerald-teal": ("#04211f", "#08302d", "#ecfdfa", "#9fd4cc", "#0D9488", "#14b8a6", "#5eead4"),
    "crimson":     ("#2b0710", "#3d0d1a", "#fff1f2", "#e3aebc", "#BE123C", "#e11d48", "#fb7185"),
    "indigo":      ("#0d0b2e", "#171445", "#eef2ff", "#b3b8e8", "#4F46E5", "#6366f1", "#818cf8"),
    "slate":       ("#0f172a", "#1a2438", "#f8fafc", "#aebdd2", "#64748B", "#94a3b8", "#cbd5e1"),
    # Premium multi-colour combinations (16 Dec upgrade) — exact palettes
    "royal-blue-white": ("#102A56", "#16356b", "#FFFFFF", "#b9cdf0", "#3985FF", "#7db1ff", "#FFFFFF"),
    "charcoal-orange":  ("#202124", "#2b2c2f", "#F5F5F5", "#c9c9c9", "#FF8A35", "#ffb36b", "#F5F5F5"),
    "ivory-champagne":  ("#292929", "#38332a", "#FAF7F0", "#d8cdb4", "#C6A15B", "#e7c58b", "#FAF7F0"),
    "emerald-cream":    ("#0b3a2e", "#145B48", "#F7F3E8", "#cfe3d4", "#D7A95B", "#34d399", "#F7F3E8"),
    "deep-purple-lavender": ("#35205D", "#422a70", "#FFFFFF", "#E8DFFF", "#a78bfa", "#E8DFFF", "#c4b5fd"),
    "midnight-cyan":    ("#101D35", "#16283f", "#F5F8FC", "#a8c4d8", "#35D5E8", "#38bdf8", "#F5F8FC"),
}
THEME_LABELS = {k: k.replace("-", " ").title() for k in THEMES}
THEME_LABELS["rodic"] = "Rodic Navy (default)"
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
URL_RE = re.compile(r"https?://[^\s)]+")


def _entry(e):
    if isinstance(e, dict):
        return e.get("title", ""), e.get("subtitle", ""), list(e.get("details", []))
    return str(e), "", []


def _safe_url(u):
    return u if isinstance(u, str) and u.startswith(("https://", "http://")) else ""


def _linkify(text):
    parts, last = [], 0
    for m in URL_RE.finditer(text):
        parts.append(escape(text[last:m.start()]))
        url = m.group(0).rstrip(".,")
        parts.append(f'<a href="{escape(url)}" target="_blank" rel="noopener">Open link &#8599;</a>')
        last = m.start() + len(url)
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
    btns = [f'<a class="btn ghost small" href="{escape(repo)}" target="_blank" rel="noopener">GitHub &#8599;</a>'] if repo else []
    if _safe_url(e.get("live", "")):
        btns.append(f'<a class="btn small" href="{escape(e["live"])}" target="_blank" rel="noopener">Live Demo &#8599;</a>')
    return out + f'<div class="cta">{"".join(btns)}</div>'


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


def render_portfolio(p, theme="rodic", layout="modern"):
    theme = theme if theme in THEMES else "rodic"
    layout = layout if layout in LAYOUTS else "modern"
    name = p.get("name") or "Your Name"
    headline = p.get("headline") or ""
    first = name.split()[0] if name.split() else name
    sections, nav = [], []

    def add(sid, label, kicker, title, inner):
        if inner:
            nav.append((sid, label))
            sections.append(
                f'<section id="{sid}" class="reveal"><div class="sec-head">'
                f'<span class="kicker"><span class="k-num" aria-hidden="true"></span> &middot; {escape(kicker)}</span>'
                f'<h2>{escape(title)}</h2></div>{inner}</section>')

    stats = []
    if p.get("skills"):
        stats.append((str(len(p["skills"])), "Technical skills"))
    if p.get("projects"):
        stats.append((str(len(p["projects"])), "Projects"))
    if p.get("experience"):
        stats.append((str(len(p["experience"])), "Experience entries"))
    if p.get("certifications"):
        stats.append((str(len(p["certifications"])), "Achievements"))
    about_inner = ""
    if p.get("about"):
        about_inner += f'<p class="lead">{escape(p["about"])}</p>'
    if stats:
        about_inner += '<div class="stats">' + "".join(
            f'<div class="stat"><strong data-count="{escape(v)}">{escape(v)}</strong><span>{escape(k)}</span></div>'
            for v, k in stats) + "</div>"
    add("about", "About", "About", "About me", about_inner)

    groups = p.get("skill_groups") or {}
    if not groups and p.get("skills"):
        groups = {"Technical Skills": p["skills"]}
    if groups:
        max_count = max((len(vals) for vals in groups.values() if vals), default=1)
        cards = "".join(
            f'<div class="card skill-card"><div class="card-top"><h3>{escape(cat)}</h3>'
            f'<span class="count-badge">{len(vals)}</span></div>'
            f'<div class="meter" aria-hidden="true"><span style="width:{round(len(vals) / max_count * 100)}%"></span></div>'
            '<div class="chips">'
            + "".join(f'<span class="chip">{escape(s)}</span>' for s in vals) + "</div></div>"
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
            items += (f'<article class="t-item"><span class="dot"></span><div class="card">'
                      f'<div class="card-top"><h3>{_linkify(t)}</h3>{badge}</div>'
                      + (f'<p class="sub">{escape(sub)}</p>' if sub else "")
                      + _details(det) + "</div></article>")
        add("experience", "Experience", "Experience", "Professional experience",
            f'<div class="timeline">{items}</div>')

    enriched = {re.sub(r"[^a-z0-9]", "", e.get("name", "").lower()): e
                for e in p.get("github_projects", [])}
    if p.get("projects") or enriched:
        cards, shown = [], set()
        for proj in p.get("projects", []):
            t, sub, det = _entry(proj)
            title = re.split(r"\s+[-–—|]\s+|\s*\(", t, maxsplit=1)[0][:80] or t[:80]
            tech = ""
            m = re.search(r"\(([^)]{3,120})\)", t)
            if m:
                tech = m.group(1)
            elif "—" in t:
                tech = t.split("—", 1)[1].strip()
            core = re.sub(r"[^a-z0-9]", "", title.lower())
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
                         f'<small>{escape(tech or "Featured project")}</small></div>')
            else:
                cover = (f'<div class="proj-cover"><span aria-hidden="true">{escape(initials)}</span>'
                         f'<span class="img-kind illo">Illustration</span>'
                         f'<small>{escape(tech or "Featured project")}</small></div>')
            tech_chips = ""
            if tech:
                parts = [x.strip() for x in re.split(r"[,/]", tech) if x.strip()][:8]
                tech_chips = '<div class="chips tech-chips">' + "".join(
                    f'<span class="chip small-chip">{escape(x)}</span>' for x in parts) + "</div>"
            cards.append(f'<article class="card proj">{cover}<h3>{escape(title)}</h3>'
                         + tech_chips
                         + extra + _details(det) + "</article>")
        for e in p.get("github_projects", []):
            if e["repo"] not in shown:
                initials = "".join(w[0] for w in re.findall(r"[A-Za-z0-9]+", e["name"])[:2]).upper() or "P"
                cards.append(f'<article class="card proj"><div class="proj-cover" aria-hidden="true"><span>{escape(initials)}</span><small>GitHub project</small></div><h3>{escape(e["name"])}</h3>{_shots(e)}</article>')
        add("projects", "Projects", "Projects", "Selected projects",
            f'<div class="grid">{"".join(cards)}</div>')

    for key, sid, label, title in [
            ("education", "education", "Education", "Education"),
            ("certifications", "certifications", "Achievements", "Achievements & certifications")]:
        if p.get(key):
            cards = ""
            for e in p[key]:
                t, sub, det = _entry(e)
                cards += (f'<div class="card"><h3>{_linkify(t)}</h3>'
                          + (f'<p class="sub">{escape(sub)}</p>' if sub else "")
                          + _details(det) + "</div>")
            add(sid, label, label, title, f'<div class="grid">{cards}</div>')

    # Contact: exactly one button per platform, repo/drive links excluded
    contact, seen_label = [], set()
    if p.get("email"):
        contact.append(f'<a class="btn" href="mailto:{escape(p["email"])}">Email me</a>')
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
        contact.append(f'<a class="btn ghost" href="{escape(u)}" target="_blank" rel="noopener">{label} &#8599;</a>')
    # Contact as clean card rows — only fields actually present in the resume.
    rows = []
    if p.get("email"):
        rows.append(
            '<div class="contact-row"><span class="cr-label">Email</span>'
            f'<a class="cr-value" href="mailto:{escape(p["email"])}">{escape(p["email"])}</a>'
            f'<button class="btn ghost small" type="button" id="copyEmail" data-email="{escape(p["email"])}">Copy email</button></div>')
    if p.get("phone"):
        tel = re.sub(r"[^+0-9]", "", p["phone"])
        rows.append(
            '<div class="contact-row"><span class="cr-label">Phone</span>'
            f'<a class="cr-value" href="tel:{escape(tel)}">{escape(p["phone"])}</a></div>')
    if p.get("location"):
        rows.append(
            '<div class="contact-row"><span class="cr-label">Location</span>'
            f'<span class="cr-value">{escape(p["location"])}</span></div>')
    for link in p.get("links", []):
        u = _safe_url(link)
        if not u or "drive.google" in u:
            continue
        if "linkedin.com" in u:
            label, action = "LinkedIn", "Connect"
        elif "github.com" in u:
            if len([x for x in u.split("/") if x]) > 3:
                continue
            label, action = "GitHub", "View code"
        elif "leetcode.com" in u:
            label, action = "LeetCode", "View profile"
        else:
            label, action = "Portfolio / Link", "Open"
        if any(f'cr-label">{label}<' in r for r in rows):
            continue
        rows.append(
            f'<div class="contact-row"><span class="cr-label">{label}</span>'
            f'<a class="cr-value" href="{escape(u)}" target="_blank" rel="noopener">{action} &#8599;</a></div>')
    contact_inner = ('<div class="card contact-card"><div class="contact-rows">'
                     + "".join(rows) + "</div></div>") if rows else ""
    add("contact", "Contact", "Contact", "Get in touch", contact_inner)

    photo = p.get("photo", "")
    initials_all = "".join(w[0] for w in re.findall(r"[A-Za-z]+", name)[:2]).upper() or "P"
    if isinstance(photo, str) and _DATA_URI.match(photo):
        photo_html = (f'<div class="photo-card"><div class="photo-ring">'
                      f'<img class="avatar" src="{photo}" alt="Portrait of {escape(name)}"></div></div>')
    else:
        photo_html = (f'<div class="photo-card"><div class="photo-ring">'
                      f'<div class="avatar initials" aria-hidden="true">{escape(initials_all)}</div></div></div>')
    nav_html = "".join(f'<a href="#{sid}">{escape(label)}</a>' for sid, label in nav)
    intro = escape(p["about"][:220]) if p.get("about") else ""
    theme_opts = "".join(
        f'<option value="{k}"{" selected" if k == theme else ""}>{escape(THEME_LABELS[k])}</option>'
        for k in THEMES)
    layout_opts = "".join(
        f'<option value="{k}"{" selected" if k == layout else ""}>{k.title()}</option>' for k in LAYOUTS)
    marquee_items = "".join(f'<span>{escape(s)}</span>' for s in p.get("skills", [])[:24])
    marquee = (f'<div class="marquee" aria-hidden="true"><div class="marquee-track">{marquee_items}{marquee_items}</div></div>'
               if marquee_items else "")
    theme_css = "\n".join(
        f'body[data-theme="{k}"]{{--bg:{v[0]};--panel:{v[1]};--text:{v[2]};--muted:{v[3]};--a1:{v[4]};--a2:{v[5]};--a3:{v[6]}}}'
        for k, v in THEMES.items())
    theme_css += "\n" + "\n".join(
        f'body.light[data-theme="{k}"]{{--a1:{a[0]};--a2:{a[1]};--a3:{a[2]}}}'
        for k, a in LIGHT_ACCENTS.items())

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(name)} — {escape(headline or 'Portfolio')}</title>
<meta name="description" content="{escape((headline + ' portfolio of ' + name).strip())}">
<meta property="og:type" content="profile">
<meta property="og:title" content="{escape(name)} — {escape(headline or 'Portfolio')}">
<meta property="og:description" content="{escape((headline + ' portfolio of ' + name).strip())}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23070b16'/%3E%3Ctext x='32' y='42' font-family='Georgia,serif' font-size='28' fill='%232dd4bf' text-anchor='middle'%3E{escape(initials_all)}%3C/text%3E%3C/svg%3E">
<script>document.documentElement.className+=' js';</script>
<style>
{theme_css}
body{{--card:#ffffff0a;--line:#ffffff22;background:var(--bg);color:var(--text)}}
body.light{{--bg:#f6f8fc;--panel:#fff;--card:#0f172a08;--line:#0f172a22;--text:#0f172a;--muted:#475569}}
*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}
body{{margin:0;font-family:Inter,system-ui,-apple-system,'Segoe UI',Arial,sans-serif;line-height:1.65;transition:background .3s,color .3s}}
a{{color:var(--a1)}}
nav{{position:fixed;inset:0 0 auto 0;z-index:10;display:flex;align-items:center;gap:16px;padding:12px clamp(14px,4vw,44px);background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}}
.logo{{font-weight:800;color:var(--text);text-decoration:none}}
.logo b{{background:linear-gradient(90deg,var(--a1),var(--a2),var(--a3));-webkit-background-clip:text;background-clip:text;color:transparent}}
nav .links{{margin-left:auto;display:flex;gap:16px;flex-wrap:wrap}}
nav .links a{{color:var(--muted);text-decoration:none;font-size:14px;font-weight:600}}
nav .links a:hover{{color:var(--a1)}}
nav select,nav button{{background:var(--panel);border:1px solid var(--line);color:var(--text);border-radius:999px;padding:6px 10px;cursor:pointer;font-weight:600;font-size:13px;max-width:150px}}
.hero{{padding:150px clamp(20px,6vw,72px) 70px;max-width:1120px;margin:auto;position:relative}}
.hero:before{{content:"";position:absolute;inset:-120px -20% auto;height:520px;background:radial-gradient(560px 300px at 25% 20%,color-mix(in srgb,var(--a1) 22%,transparent),transparent),radial-gradient(560px 320px at 80% 10%,color-mix(in srgb,var(--a3) 22%,transparent),transparent);pointer-events:none}}
.eyebrow{{color:var(--a1);font-weight:700;letter-spacing:.18em;text-transform:uppercase;font-size:13px}}
h1{{font-size:clamp(42px,8vw,84px);line-height:1.02;margin:14px 0 10px;letter-spacing:-.02em}}
h1 .grad{{background:linear-gradient(90deg,var(--a1),var(--a2),var(--a3));-webkit-background-clip:text;background-clip:text;color:transparent}}
.intro{{max-width:680px;color:var(--muted);font-size:17px}}
.cta{{display:flex;gap:12px;flex-wrap:wrap;margin-top:24px}}
.btn{{display:inline-block;padding:12px 24px;border-radius:999px;background:linear-gradient(135deg,var(--a1),var(--a2));color:#fff;font-weight:800;text-decoration:none}}
.btn.ghost{{background:transparent;color:var(--text);border:1px solid var(--line)}}
.btn.small{{padding:8px 18px;font-size:14px}}
main{{max-width:1120px;margin:auto;padding:10px clamp(20px,6vw,72px) 90px}}
section{{padding:52px 0 8px}}
.kicker{{color:var(--a1);font-family:ui-monospace,Menlo,monospace;font-size:13px;letter-spacing:.08em}}
h2{{font-size:clamp(27px,4.5vw,40px);margin:8px 0 24px}}
.lead{{font-size:18px;color:var(--muted);max-width:820px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-top:26px}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px}}
.stat strong{{display:block;font-size:34px;color:var(--a1)}}
.stat span{{color:var(--muted);font-size:14px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:24px;transition:transform .25s,border-color .25s}}
.card:hover{{transform:translateY(-4px);border-color:var(--a1)}}
.card h3{{margin:0 0 8px;font-size:19px;overflow-wrap:anywhere}}
.card p,.card li{{color:var(--muted)}}
.card ul{{margin:8px 0 0;padding-left:18px}}
.sub{{font-weight:700;color:var(--a2)!important;margin:0}}
.tech{{font-family:ui-monospace,Menlo,monospace;font-size:12.5px;letter-spacing:.04em;text-transform:uppercase;color:var(--a3)!important}}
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
body[data-layout="editorial"] body,body[data-layout="editorial"]{{font-family:Georgia,'Times New Roman',serif}}
body[data-layout="editorial"] h1,body[data-layout="editorial"] h2{{font-family:Georgia,serif;letter-spacing:-.01em}}
body[data-layout="editorial"] .card{{border-radius:2px;border-left:4px solid var(--a1)}}
#menuBtn{{display:none}}
@media(max-width:820px){{#menuBtn{{display:block}}nav .links{{display:none;position:absolute;top:100%;left:0;right:0;flex-direction:column;padding:14px 20px;background:var(--panel);border-bottom:1px solid var(--line)}}nav .links.open{{display:flex}}nav{{flex-wrap:wrap;gap:8px}}nav select{{max-width:104px}}nav button{{padding:6px 8px}}}}
@media(max-width:700px){{.hero{{padding-top:118px}}section{{padding-top:40px}}body[data-layout="bento"] .card:nth-child(3n+1){{grid-column:span 1}}}}

body{{background-image:radial-gradient(900px 520px at 8% -5%,color-mix(in srgb,var(--a1) 16%,transparent),transparent),radial-gradient(820px 500px at 96% 12%,color-mix(in srgb,var(--a3) 16%,transparent),transparent)}}
#progress{{position:fixed;inset:0 auto auto 0;height:3px;width:0;background:linear-gradient(90deg,var(--a1),var(--a2),var(--a3));z-index:30}}
.hero:after{{content:"";position:absolute;inset:80px -10% auto;height:420px;background-image:linear-gradient(color-mix(in srgb,var(--text) 5%,transparent) 1px,transparent 1px),linear-gradient(90deg,color-mix(in srgb,var(--text) 5%,transparent) 1px,transparent 1px);background-size:46px 46px;mask-image:linear-gradient(to bottom,black,transparent);pointer-events:none}}
.hero>*{{position:relative;z-index:1}}
.marquee{{overflow:hidden;border-block:1px solid var(--line);padding:13px 0;mask-image:linear-gradient(90deg,transparent,black 8%,black 92%,transparent)}}
.marquee-track{{display:flex;gap:12px;width:max-content;animation:marquee 34s linear infinite}}.marquee span{{padding:7px 15px;border:1px solid var(--line);border-radius:999px;color:var(--muted);background:var(--card);font-weight:650;white-space:nowrap}}
@keyframes marquee{{to{{transform:translateX(-50%)}}}}
.card{{position:relative;overflow:hidden;box-shadow:0 18px 50px #0003}}.card:before{{content:"";position:absolute;inset:0 0 auto;height:3px;background:linear-gradient(90deg,var(--a1),var(--a2),var(--a3));opacity:.85}}
.card-top{{display:flex;justify-content:space-between;gap:12px;align-items:start}}.count-badge{{min-width:34px;height:34px;display:grid;place-items:center;border-radius:50%;background:linear-gradient(135deg,var(--a1),var(--a3));color:#fff;font-weight:800}}
.meter{{height:7px;border-radius:99px;background:color-mix(in srgb,var(--text) 12%,transparent);overflow:hidden;margin:4px 0 16px}}.meter span{{display:block;height:100%;border-radius:inherit;background:linear-gradient(90deg,var(--a1),var(--a2),var(--a3))}}
.proj-cover{{min-height:128px;border-radius:16px;margin:-6px -6px 18px;padding:20px;display:flex;flex-direction:column;justify-content:space-between;background:radial-gradient(260px 150px at 85% 10%,color-mix(in srgb,var(--a3) 55%,transparent),transparent),linear-gradient(135deg,color-mix(in srgb,var(--a1) 42%,var(--panel)),color-mix(in srgb,var(--a2) 30%,var(--panel)));border:1px solid var(--line)}}
.proj-cover span{{font-size:44px;line-height:1;font-weight:900;letter-spacing:-.04em}}.proj-cover small{{font-family:ui-monospace,Menlo,monospace;text-transform:uppercase;letter-spacing:.08em;color:var(--muted)}}
.stat{{position:relative;overflow:hidden}}.stat:after{{content:"";position:absolute;width:90px;height:90px;border-radius:50%;right:-38px;top:-38px;background:color-mix(in srgb,var(--a3) 28%,transparent)}}
#topBtn{{position:fixed;right:18px;bottom:18px;z-index:20;width:46px;height:46px;border-radius:50%;border:1px solid var(--line);background:linear-gradient(135deg,var(--a1),var(--a3));color:#fff;font-size:20px;cursor:pointer;box-shadow:0 14px 35px #0006}}
@media(prefers-reduced-motion:reduce){{.marquee-track{{animation:none}}}}

.charts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:16px;margin-bottom:16px}}
.chart-card{{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:24px;box-shadow:0 18px 50px #0003}}
.chart-card h3{{margin:0 0 16px;font-size:17px}}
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
.avatar{{width:148px;height:148px;border-radius:50%;object-fit:cover;display:block;border:4px solid var(--bg);margin:0}}
.avatar.initials{{display:grid;place-items:center;font-size:52px;font-weight:900;color:#fff;background:linear-gradient(135deg,var(--a1),var(--a3))}}
.photo-meta{{display:grid;gap:2px}}.photo-meta b{{font-size:20px}}.photo-meta span{{color:var(--muted)}}
.proj-cover.img-cover{{padding:0;overflow:hidden;position:relative;min-height:190px}}
.proj-cover.img-cover img{{width:100%;height:190px;object-fit:cover;display:block}}
.proj-cover.img-cover small{{position:absolute;left:14px;bottom:12px;background:#000a;color:#fff;padding:5px 11px;border-radius:999px;backdrop-filter:blur(6px)}}
.cover-badge{{position:absolute;top:12px;right:12px;width:44px;height:44px;border-radius:14px;display:grid;place-items:center;font-size:17px!important;font-weight:900;color:#fff;background:linear-gradient(135deg,var(--a1),var(--a3));box-shadow:0 10px 24px #0007}}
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
.hero h1{{font-family:Georgia,'Times New Roman',serif;font-weight:600}}
.eyebrow{{letter-spacing:.28em}}
.kicker{{text-transform:uppercase;letter-spacing:.22em;font-size:12px;font-weight:700}}
.date-badge{{flex:none;font-size:12px;font-weight:700;color:var(--a1);border:1px solid var(--a1);border-radius:999px;padding:4px 11px;white-space:nowrap}}
.tech-chips{{margin:10px 0 4px}}.small-chip{{padding:4px 11px;font-size:12.5px}}
.proj-cover{{aspect-ratio:16/10;min-height:0}}
.proj-cover.img-cover img{{height:100%;aspect-ratio:16/10}}
.contact-card{{padding:14px 28px}}.contact-card .cta{{margin-top:0}}.contact-rows{{display:grid}}.contact-row{{display:flex;gap:16px;align-items:center;flex-wrap:wrap;padding:17px 2px;border-top:1px solid var(--line)}}.contact-row:first-child{{border-top:0}}.cr-label{{flex:0 0 118px;font-size:12px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}}.cr-value{{font-weight:700;color:var(--text);text-decoration:none;overflow-wrap:anywhere}}a.cr-value:hover{{color:var(--a1)}}.contact-row .btn{{margin-left:auto}}@media(max-width:560px){{.cr-label{{flex-basis:100%}}.contact-row .btn{{margin-left:0}}}}
.chart-note{{font-size:13px;margin:-8px 0 6px}}
nav .links a.active{{color:var(--a1)}}
#topBtn{{opacity:0;pointer-events:none;transform:translateY(8px);transition:opacity .25s,transform .25s}}
#topBtn.show{{opacity:1;pointer-events:auto;transform:none}}
@media(max-width:760px){{.hero-grid{{grid-template-columns:1fr}}.photo-card{{order:-1}}.avatar{{width:112px;height:112px}}}}
@media(prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}.marquee-track{{animation:none}}.bar-fill{{animation:none}}}}
.skill-tools{{display:flex;gap:14px;align-items:center;margin-bottom:18px;flex-wrap:wrap}}
#skillSearch{{padding:11px 16px;border-radius:999px;border:1px solid var(--line);background:var(--panel);color:var(--text);font:inherit;min-width:min(300px,100%)}}
.img-kind{{position:absolute;top:12px;left:12px;font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;background:#000a;color:#fff;padding:5px 11px;border-radius:999px;backdrop-filter:blur(6px)}}
.proj-cover{{position:relative}}
button.btn{{cursor:pointer;font:inherit}}
/* polish: no horizontal scrollbar from aurora/grid pseudo-elements,
   full theme names in nav selects, auto-renumbering section kickers */
html,body{{overflow-x:hidden}}
@supports(overflow:clip){{html,body{{overflow-x:clip}}}}
main{{counter-reset:w2h-sec}}
main section{{counter-increment:w2h-sec}}
.k-num:before{{content:counter(w2h-sec,decimal-leading-zero)}}
nav{{flex-wrap:wrap;row-gap:8px}}
nav select,nav button{{flex:0 1 auto;text-overflow:ellipsis}}
#themeSel{{min-width:min(198px,72vw);max-width:min(224px,80vw)}}
#layoutSel{{min-width:104px;max-width:150px}}
@media(max-width:820px){{nav select{{max-width:none}}#themeSel{{min-width:min(198px,80vw)}}}}
@media print{{nav,#topBtn,#progress,.marquee,.skill-tools{{display:none!important}}body{{background:#fff!important;color:#111!important}}.hero{{padding:24px 0}}main{{padding:0}}section{{padding:18px 0}}.card,.chart-card,.stat{{box-shadow:none;border-color:#ccc;break-inside:avoid}}.reveal{{opacity:1!important;transform:none!important}}a{{color:#111}}}}
</style></head>
<body data-theme="{theme}" data-layout="{layout}"><a class="skip" href="#main">Skip to content</a><div id="progress"></div>
<nav><a class="logo" href="#top">{escape(first)}<b>.dev</b></a>
<button id="menuBtn" type="button" aria-label="Toggle navigation menu" aria-expanded="false">☰</button>
<div class="links" id="navLinks">{nav_html}</div>
<select id="themeSel" aria-label="Colour theme">{theme_opts}</select>
<select id="layoutSel" aria-label="Layout">{layout_opts}</select>
<button id="mode" type="button" aria-label="Toggle light or dark mode">Light</button></nav>
<header class="hero" id="top"><div class="hero-grid"><div><div class="eyebrow">Hello, I&rsquo;m</div>
<h1>{escape(name)}{f'<br><span class="grad">{escape(headline)}</span>' if headline else ''}</h1>
{f'<p class="intro">{intro}</p>' if intro else ''}<div class="cta">{contact[0] if contact and p.get('email') else ''}{'<a class="btn ghost" href="#contact">Contact</a>' if contact_inner else ''}</div></div>{photo_html}</div></header>
{marquee}<main id="main">{''.join(sections)}</main>
<button id="topBtn" type="button" aria-label="Back to top">↑</button><footer>Generated from a resume with Resume &rarr; Portfolio</footer>
<script>
var b=document.body;
document.getElementById('themeSel').onchange=function(){{b.dataset.theme=this.value}};
document.getElementById('layoutSel').onchange=function(){{b.dataset.layout=this.value}};
var menuBtn=document.getElementById('menuBtn');
menuBtn.onclick=function(){{var l=document.getElementById('navLinks');l.classList.toggle('open');menuBtn.setAttribute('aria-expanded',l.classList.contains('open'))}};
var mode=document.getElementById('mode');
function label(){{mode.textContent=b.classList.contains('light')?'Dark':'Light'}}label();
mode.onclick=function(){{b.classList.toggle('light');label()}};
var reveals=document.querySelectorAll('.reveal');
function showReveal(el){{el.classList.add('in')}}
if('IntersectionObserver' in window){{
 var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{showReveal(e.target);io.unobserve(e.target)}}}})}},{{threshold:0,rootMargin:'0px 0px -6% 0px'}});
 reveals.forEach(function(el){{io.observe(el)}});
}}else{{reveals.forEach(showReveal)}}
/* Fallback: content must never stay hidden if IO never fires (e.g. inside a
   preview iframe). Anything in/near the viewport is revealed after 1.2s. */
setTimeout(function(){{reveals.forEach(function(el){{var r=el.getBoundingClientRect();if(r.top<innerHeight*1.15)showReveal(el)}})}},1200);
var reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('[data-count]').forEach(function(el){{var end=parseInt(el.dataset.count,10);if(!isFinite(end)||reduced)return;var start=null;function tick(ts){{if(!start)start=ts;var p=Math.min((ts-start)/900,1);el.textContent=Math.round(end*p);if(p<1)requestAnimationFrame(tick)}}requestAnimationFrame(tick)}});
var progress=document.getElementById('progress'),topBtn=document.getElementById('topBtn');
function onScroll(){{var h=document.documentElement,d=h.scrollHeight-h.clientHeight;progress.style.width=(d>0?h.scrollTop/d*100:0)+'%';topBtn.classList.toggle('show',h.scrollTop>600)}}
addEventListener('scroll',onScroll,{{passive:true}});onScroll();
topBtn.onclick=function(){{scrollTo({{top:0,behavior:reduced?'auto':'smooth'}})}};
var navA={{}};document.querySelectorAll('nav .links a').forEach(function(a){{navA[a.getAttribute('href').slice(1)]=a}});
var spy=('IntersectionObserver' in window)?new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{Object.values(navA).forEach(function(a){{a.classList.remove('active')}});if(navA[e.target.id])navA[e.target.id].classList.add('active')}}}})}},{{rootMargin:'-40% 0px -55% 0px'}}):null;
if('IntersectionObserver' in window)document.querySelectorAll('main section[id]').forEach(function(el){{spy.observe(el)}});
var ce=document.getElementById('copyEmail');
if(ce)ce.onclick=function(){{var done=function(){{ce.textContent='Copied!';setTimeout(function(){{ce.textContent='Copy email'}},1800)}};
 if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(ce.dataset.email).then(done).catch(function(){{ce.textContent=ce.dataset.email}});
 else ce.textContent=ce.dataset.email;}};
var ss=document.getElementById('skillSearch');
if(ss){{var chips=[].slice.call(document.querySelectorAll('#skillGrid .chip'));
 var cards=[].slice.call(document.querySelectorAll('#skillGrid .skill-card'));
 ss.oninput=function(){{var q=ss.value.trim().toLowerCase(),shown=0;
  chips.forEach(function(c){{var hit=!q||c.textContent.toLowerCase().indexOf(q)>-1;c.style.display=hit?'':'none';if(hit)shown++}});
  cards.forEach(function(card){{var any=[].some.call(card.querySelectorAll('.chip'),function(c){{return c.style.display!=='none'}});card.style.display=any?'':'none'}});
  document.getElementById('skillCount').textContent=q?shown+' matching skill'+(shown===1?'':'s'):'';}};}}
</script></body></html>"""
