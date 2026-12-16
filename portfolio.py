"""Structured profile -> standalone static portfolio HTML."""
from html import escape

def _list(title, items, cls="card"):
    if not items:
        return ""
    lis = "".join(f"<li>{escape(i)}</li>" for i in items)
    return f'<section class="{cls}"><h2>{title}</h2><ul>{lis}</ul></section>'

def render_portfolio(p):
    skills = "".join(f'<span class="chip">{escape(s)}</span>' for s in p["skills"])
    skills_html = f'<section class="card"><h2>Technical Skills</h2><div class="chips">{skills}</div></section>' if skills else ""
    about = f'<section class="card"><h2>About Me</h2><p>{escape(p["about"])}</p></section>' if p["about"] else ""
    contact_bits = []
    if p["email"]:
        contact_bits.append(f'<a href="mailto:{escape(p["email"])}">{escape(p["email"])}</a>')
    if p["phone"]:
        contact_bits.append(f'<span>{escape(p["phone"])}</span>')
    for link in p["links"]:
        contact_bits.append(f'<a href="{escape(link)}" target="_blank" rel="noopener">{escape(link)}</a>')
    contact = f'<section class="card"><h2>Contact</h2><div class="contact">{"".join(contact_bits)}</div></section>' if contact_bits else ""
    initials = "".join(w[0] for w in p["name"].split()[:2]).upper() or "P"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(p['name'])} — Portfolio</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;font-family:Inter,system-ui,Arial,sans-serif;background:#0f1226;color:#eef0ff}}
.hero{{padding:72px 24px 48px;text-align:center;background:radial-gradient(900px 420px at 50% -80px,#6d5cff55,transparent),linear-gradient(160deg,#171b3d,#0f1226)}}
.avatar{{width:92px;height:92px;margin:auto;border-radius:50%;display:grid;place-items:center;font-size:34px;font-weight:800;background:linear-gradient(135deg,#7c6cff,#00c2a8)}}
h1{{font-size:clamp(34px,6vw,58px);margin:20px 0 6px}}.headline{{color:#b9bfff;font-size:clamp(16px,2.5vw,22px)}}
main{{max-width:980px;margin:auto;padding:28px 20px 64px;display:grid;gap:20px}}
.card{{background:#ffffff0d;border:1px solid #ffffff1f;border-radius:20px;padding:26px}}
h2{{margin:0 0 14px;font-size:24px}}p,li{{line-height:1.65;color:#d8dbf5}}ul{{margin:0;padding-left:20px}}
.chips{{display:flex;flex-wrap:wrap;gap:10px}}.chip{{padding:8px 14px;border-radius:999px;background:#7c6cff2b;border:1px solid #7c6cff66}}
.contact{{display:flex;flex-wrap:wrap;gap:14px}}a{{color:#8ee8d8;word-break:break-all}}
footer{{text-align:center;color:#8b90b8;padding:24px}}
@media(max-width:640px){{.card{{padding:20px}}.hero{{padding-top:48px}}}}
</style></head><body>
<header class="hero"><div class="avatar">{escape(initials)}</div>
<h1>{escape(p['name'])}</h1><div class="headline">{escape(p['headline'])}</div></header>
<main>{about}{skills_html}{_list('Experience', p['experience'])}{_list('Projects', p['projects'])}{_list('Education', p['education'])}{_list('Certifications & Achievements', p['certifications'])}{contact}</main>
<footer>Generated with Resume → Portfolio</footer></body></html>"""
