"""Structured profile -> premium standalone portfolio HTML.

Design language inspired by the reference portfolio (dark glass nav,
numbered sections, gradient hero, timeline, project cards) but fully
dynamic: every word comes from the uploaded resume. No photo, no
hardcoded personal data, missing sections are omitted.
"""
import re
from html import escape

SKILL_GROUPS = [
    ("Programming Languages", {"Python", "JavaScript", "TypeScript", "Java", "C++", "C", "SQL"}),
    ("Frontend", {"React", "Next.js", "HTML", "CSS", "Tailwind", "Redux", "Angular", "Vue"}),
    ("Backend", {"Node.js", "Flask", "Django", "Express", "REST API", "GraphQL"}),
    ("Databases", {"MySQL", "PostgreSQL", "MongoDB", "Redis", "Firebase", "Supabase"}),
    ("AI / ML", {"TensorFlow", "PyTorch", "scikit-learn", "Pandas", "NumPy", "OpenCV"}),
    ("Cloud & Tools", {"Git", "GitHub", "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Linux"}),
]
URL_RE = re.compile(r"https?://[^\s)]+")


def _safe_url(u):
    return u if u.startswith(("https://", "http://")) else ""


def _linkify(text):
    """Escape text, turning bare URLs into safe clickable links."""
    parts, last = [], 0
    for m in URL_RE.finditer(text):
        parts.append(escape(text[last:m.start()]))
        url = m.group(0).rstrip(".,")
        parts.append(f'<a href="{escape(url)}" target="_blank" rel="noopener">Open link &#8599;</a>')
        last = m.start() + len(url)
    parts.append(escape(text[last:]))
    return "".join(parts)


def _section(num, sid, kicker, title, inner):
    return (f'<section id="{sid}" class="reveal"><div class="sec-head">'
            f'<span class="kicker">{num:02d} &middot; {escape(kicker)}</span>'
            f'<h2>{escape(title)}</h2></div>{inner}</section>')


def render_portfolio(p):
    name = p.get("name") or "Your Name"
    headline = p.get("headline") or ""
    first = name.split()[0] if name.split() else name
    sections, nav = [], []

    def add(sid, label, kicker, title, inner):
        if inner:
            nav.append((sid, label))
            sections.append(_section(len(sections) + 1, sid, kicker, title, inner))

    # About + derived stats (only from resume data)
    stats = []
    if p.get("skills"):
        stats.append((str(len(p["skills"])), "Technical skills"))
    if p.get("projects"):
        stats.append((str(len(p["projects"])), "Project highlights"))
    if p.get("experience"):
        stats.append((str(len(p["experience"])), "Experience highlights"))
    if p.get("certifications"):
        stats.append((str(len(p["certifications"])), "Certifications & achievements"))
    about_inner = ""
    if p.get("about"):
        about_inner += f'<p class="lead">{escape(p["about"])}</p>'
    if stats:
        about_inner += '<div class="stats">' + "".join(
            f'<div class="stat"><strong>{escape(v)}</strong><span>{escape(k)}</span></div>'
            for v, k in stats) + "</div>"
    add("about", "About", "About Me", "Engineer first, problem-solver always", about_inner)

    # Categorised skills
    if p.get("skills"):
        used, cards = set(), []
        for group, members in SKILL_GROUPS:
            got = [s for s in p["skills"] if s in members]
            used.update(got)
            if got:
                chips = "".join(f'<span class="chip">{escape(s)}</span>' for s in got)
                cards.append(f'<div class="card"><h3>{escape(group)}</h3><div class="chips">{chips}</div></div>')
        rest = [s for s in p["skills"] if s not in used]
        if rest:
            chips = "".join(f'<span class="chip">{escape(s)}</span>' for s in rest)
            cards.append(f'<div class="card"><h3>More Skills</h3><div class="chips">{chips}</div></div>')
        add("skills", "Skills", "Technical Skills", "A stack I have actually shipped with",
            f'<div class="grid">{"".join(cards)}</div>')

    # Experience timeline
    if p.get("experience"):
        items = "".join(
            f'<article class="t-item"><span class="dot"></span><div class="card"><p>{_linkify(e)}</p></div></article>'
            for e in p["experience"])
        add("experience", "Experience", "Experience", "Professional experience",
            f'<div class="timeline">{items}</div>')

    # Project cards
    if p.get("projects"):
        cards = []
        for proj in p["projects"]:
            title = re.split(r"\s+[-–—|:]\s+", proj, maxsplit=1)[0][:80]
            cards.append(f'<article class="card proj"><span class="tag">Project</span>'
                         f'<h3>{escape(title)}</h3><p>{_linkify(proj)}</p></article>')
        add("projects", "Projects", "Featured Projects", "Built end-to-end, deployed for real",
            f'<div class="grid">{"".join(cards)}</div>')

    # Education
    if p.get("education"):
        cards = "".join(f'<div class="card"><p>{_linkify(e)}</p></div>' for e in p["education"])
        add("education", "Education", "Education", "Education", f'<div class="grid">{cards}</div>')

    # Certifications & achievements
    if p.get("certifications"):
        cards = "".join(f'<div class="card"><p>{_linkify(c)}</p></div>' for c in p["certifications"])
        add("certifications", "Achievements", "Achievements & Certifications",
            "Proof, not promises", f'<div class="grid">{cards}</div>')

    # Contact
    contact = []
    if p.get("email"):
        contact.append(f'<a class="btn" href="mailto:{escape(p["email"])}">Email me</a>')
    for link in p.get("links", []):
        u = _safe_url(link)
        if u:
            label = ("GitHub" if "github.com" in u else
                     "LinkedIn" if "linkedin.com" in u else "Portfolio / Link")
            contact.append(f'<a class="btn ghost" href="{escape(u)}" target="_blank" rel="noopener">{label} &#8599;</a>')
    contact_inner = ""
    if contact:
        contact_inner += f'<div class="cta">{"".join(contact)}</div>'
    bits = [b for b in [p.get("email", ""), p.get("phone", "")] if b]
    if bits:
        contact_inner += '<p class="muted">' + " &middot; ".join(escape(b) for b in bits) + "</p>"
    add("contact", "Contact", "Contact", "Let's build something", contact_inner)

    nav_html = "".join(f'<a href="#{sid}">{escape(label)}</a>' for sid, label in nav)
    hero_cta = "".join(contact[:3])
    intro = escape(p["about"][:220]) if p.get("about") else escape(headline)

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(name)} — {escape(headline or 'Portfolio')}</title>
<meta name="description" content="{escape((headline + ' portfolio of ' + name).strip())}">
<style>
:root{{--bg:#070b16;--panel:#0e1526;--card:#ffffff0a;--line:#ffffff1c;--text:#eef2ff;--muted:#a7b0cc;--teal:#2dd4bf;--blue:#38bdf8;--violet:#a78bfa}}
body.light{{--bg:#f6f8fc;--panel:#fff;--card:#0f172a08;--line:#0f172a1f;--text:#0f172a;--muted:#475569}}
*{{box-sizing:border-box}}html{{scroll-behavior:smooth}}
body{{margin:0;font-family:Inter,system-ui,-apple-system,'Segoe UI',Arial,sans-serif;background:var(--bg);color:var(--text);line-height:1.65}}
a{{color:var(--teal)}}
nav{{position:fixed;inset:0 0 auto 0;z-index:10;display:flex;align-items:center;gap:22px;padding:14px clamp(16px,4vw,44px);background:#070b16b8;backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}}
body.light nav{{background:#ffffffc9}}
.logo{{font-weight:800;letter-spacing:.02em;color:var(--text);text-decoration:none}}
.logo b{{background:linear-gradient(90deg,var(--teal),var(--blue),var(--violet));-webkit-background-clip:text;background-clip:text;color:transparent}}
nav .links{{margin-left:auto;display:flex;gap:18px;flex-wrap:wrap}}
nav .links a{{color:var(--muted);text-decoration:none;font-size:14px;font-weight:600}}
nav .links a:hover,nav .links a.active{{color:var(--teal)}}
#theme{{background:none;border:1px solid var(--line);color:var(--text);border-radius:999px;padding:6px 14px;cursor:pointer;font-weight:600}}
.hero{{padding:150px clamp(20px,6vw,72px) 80px;max-width:1120px;margin:auto;position:relative}}
.hero:before{{content:"";position:absolute;inset:-120px -20% auto;height:520px;background:radial-gradient(560px 300px at 25% 20%,#2dd4bf33,transparent),radial-gradient(560px 320px at 80% 10%,#a78bfa33,transparent);pointer-events:none}}
.eyebrow{{color:var(--teal);font-weight:700;letter-spacing:.18em;text-transform:uppercase;font-size:13px}}
h1{{font-size:clamp(42px,8vw,84px);line-height:1.02;margin:14px 0 10px;letter-spacing:-.02em}}
h1 .grad{{background:linear-gradient(90deg,var(--teal),var(--blue),var(--violet));-webkit-background-clip:text;background-clip:text;color:transparent}}
.headline{{font-size:clamp(18px,3vw,27px);color:var(--muted);font-weight:600}}
.intro{{max-width:680px;color:var(--muted);font-size:17px}}
.cta{{display:flex;gap:12px;flex-wrap:wrap;margin-top:26px}}
.btn{{display:inline-block;padding:12px 24px;border-radius:999px;background:linear-gradient(135deg,var(--teal),var(--blue));color:#04121a;font-weight:800;text-decoration:none}}
.btn.ghost{{background:transparent;color:var(--text);border:1px solid var(--line)}}
main{{max-width:1120px;margin:auto;padding:10px clamp(20px,6vw,72px) 90px}}
section{{padding:52px 0 8px}}
.kicker{{color:var(--teal);font-family:ui-monospace,Menlo,monospace;font-size:13px;letter-spacing:.08em}}
h2{{font-size:clamp(27px,4.5vw,40px);margin:8px 0 24px;letter-spacing:-.01em}}
.lead{{font-size:18px;color:var(--muted);max-width:820px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-top:26px}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px}}
.stat strong{{display:block;font-size:34px;background:linear-gradient(90deg,var(--teal),var(--violet));-webkit-background-clip:text;background-clip:text;color:transparent}}
.stat span{{color:var(--muted);font-size:14px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:24px;transition:transform .25s,border-color .25s}}
.card:hover{{transform:translateY(-4px);border-color:#2dd4bf66}}
.card h3{{margin:0 0 10px;font-size:19px}}.card p{{color:var(--muted);margin:0;overflow-wrap:anywhere}}
.chips{{display:flex;flex-wrap:wrap;gap:9px}}
.chip{{padding:7px 14px;border-radius:999px;background:#2dd4bf1a;border:1px solid #2dd4bf55;font-size:14px;font-weight:600}}
.tag{{color:var(--violet);font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase}}
.timeline{{position:relative;margin-left:10px;padding-left:30px;border-left:2px solid var(--line);display:grid;gap:16px}}
.t-item{{position:relative}}.dot{{position:absolute;left:-39px;top:26px;width:16px;height:16px;border-radius:50%;background:linear-gradient(135deg,var(--teal),var(--violet));box-shadow:0 0 0 5px #2dd4bf22}}
.muted{{color:var(--muted);overflow-wrap:anywhere}}
footer{{text-align:center;color:var(--muted);padding:34px 20px;border-top:1px solid var(--line)}}
.reveal{{opacity:0;transform:translateY(18px);transition:opacity .6s,transform .6s}}
.reveal.in{{opacity:1;transform:none}}
@media(max-width:700px){{nav .links{{display:none}}.hero{{padding-top:118px}}section{{padding-top:40px}}}}
@media(prefers-reduced-motion:reduce){{*{{transition:none!important;scroll-behavior:auto}}.reveal{{opacity:1;transform:none}}}}
</style></head><body>
<nav><a class="logo" href="#top">{escape(first)}<b>.dev</b></a>
<div class="links">{nav_html}</div><button id="theme" type="button" aria-label="Toggle theme">Theme</button></nav>
<header class="hero" id="top"><div class="eyebrow">Hello, I'm</div>
<h1>{escape(name)}<br><span class="grad">{escape(headline)}</span></h1>
<p class="intro">{intro}</p><div class="cta">{hero_cta}</div></header>
<main>{''.join(sections)}</main>
<footer>Generated from a resume with Resume &rarr; Portfolio</footer>
<script>
document.getElementById('theme').onclick=function(){{document.body.classList.toggle('light');try{{localStorage.setItem('pf-theme',document.body.className)}}catch(e){{}}}};
try{{if(localStorage.getItem('pf-theme')==='light')document.body.classList.add('light')}}catch(e){{}}
var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting)e.target.classList.add('in')}})}},{{threshold:.08}});
document.querySelectorAll('.reveal').forEach(function(el){{io.observe(el)}});
</script></body></html>"""
