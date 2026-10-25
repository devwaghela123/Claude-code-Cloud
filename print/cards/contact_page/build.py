"""The page behind each visiting card's QR: one tap to save the contact, call, WhatsApp, email or open the website.
python contact_page/build.py  ->  contact_page/site/  (a static site: one folder per person, ready for Vercel)
People, numbers, emails and the address come from card.py, so the cards and the pages never disagree."""
import html
import os
import re
import json
import shutil
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import card as C  # noqa: E402

SITE = os.path.join(HERE, "site")
BASE = C.CARD_URL.split("{slug}")[0].rstrip("/")             # e.g. https://card.jivoscs.com
COMPANY = "Jivo Smart Climtech Solutions Pvt. Ltd."
MAPS = "https://www.google.com/maps/search/?api=1&query=" + "Integrated+Arcade+Karma+Siddhi+RB+Mehta+Marg+Ghatkopar+East+Mumbai+400077"
E = html.escape


def digits(phone):
    return re.sub(r"\D", "", phone)


def real(phone):
    return phone != C.TBD


def logo_svg():
    """the card's logo: AVITOR + red/blue bar + SMART HYDRONIC SYSTEM, no delta mark, black type"""
    _, parts = C.LOGOS["lockup"]
    parts = [p for p in parts if not p[0].startswith("mark")]
    xs = [v for _, _, ops in parts for o in ops for v in o[1::2]]
    ys = [v for _, _, ops in parts for o in ops for v in o[2::2]]
    x0, y0, w, h = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
    f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    paths = []
    for _, fill, ops in parts:
        d = []
        for o in ops:
            if o[0] == "Z":
                d.append("Z")
            else:
                d.append(o[0] + " ".join(f(v - (x0 if k % 2 == 0 else y0)) for k, v in enumerate(o[1:])))
        col = "#111111" if fill == "#FFFFFF" else fill
        paths.append(f'<path fill="{col}" d="{"".join(d)}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(w)} {f(h)}">{"".join(paths)}</svg>', h / w


def vcard(name, title, phone):
    """vCard 3.0 (what iPhone and Android both import cleanly), CRLF lines, commas and semicolons escaped"""
    esc = lambda s: s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;")
    first, last = name.split(" ", 1)
    street = ", ".join(l.rstrip(",") for l in C.ADDRESS[:3]).replace(", Ghatkopar (E)", "")
    lines = ["BEGIN:VCARD", "VERSION:3.0", f"N:{esc(last)};{esc(first)};;;", f"FN:{esc(name)}", f"ORG:{esc(COMPANY)}",
             f"TITLE:{esc(title.replace(' - ', ', '))}"]
    if real(phone):
        lines.append(f"TEL;TYPE=CELL,VOICE,pref:+{digits(phone)}")
    lines += [f"TEL;TYPE=WORK,VOICE:+{digits(n)}" for n in C.OFFICE if n != phone]
    lines += [f"EMAIL;TYPE=INTERNET,WORK:{C.email(name)}", f"URL:https://{C.DOMAIN}",
              f"ADR;TYPE=WORK:;;{esc(street)};Ghatkopar (E)\\, Mumbai;Maharashtra;400077;India",
              "NOTE:AVITOR Smart Hydronic System", "END:VCARD"]
    return "\r\n".join(lines) + "\r\n"


# line icons, 24 px grid, stroke = currentColor
I = {
    "save": '<path d="M15 19v-1.5a3.5 3.5 0 0 0-3.5-3.5h-4A3.5 3.5 0 0 0 4 17.5V19"/><circle cx="9.5" cy="7.5" r="3.5"/><path d="M19 8v6M16 11h6"/>',
    "call": '<path d="M6.6 3.5h-2A1.6 1.6 0 0 0 3 5.2C3.4 13.4 10.6 20.6 18.8 21a1.6 1.6 0 0 0 1.7-1.6v-2a1.5 1.5 0 0 0-1.2-1.5l-3-.7a1.5 1.5 0 0 0-1.5.5l-1 1.2a12 12 0 0 1-5.7-5.7l1.2-1a1.5 1.5 0 0 0 .5-1.5l-.7-3a1.5 1.5 0 0 0-1.5-1.2Z"/>',
    "wa": '<path d="M4 20l1.2-3.9A8.3 8.3 0 1 1 8 18.9Z"/><path d="M9.2 8.3c.2-.4.6-.4.9-.3l.8 1.6c.1.2 0 .5-.1.7l-.5.6c.6 1.2 1.5 2.1 2.7 2.7l.6-.5c.2-.2.5-.2.7-.1l1.6.8c.2.3.1.7-.3.9-.8.6-1.8.8-2.7.4a7.6 7.6 0 0 1-4.1-4.1c-.4-.9-.2-1.9.4-2.7Z"/>',
    "mail": '<rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="m3.5 7 8.5 6.2L20.5 7"/>',
    "web": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.4 2.5 3.6 5.5 3.6 9s-1.2 6.5-3.6 9c-2.4-2.5-3.6-5.5-3.6-9S9.6 5.5 12 3Z"/>',
    "pin": '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.4"/>',
    "office": '<path d="M4 21V6l8-3 8 3v15M9 21v-4h6v4M8 9h.01M12 9h.01M16 9h.01M8 13h.01M12 13h.01M16 13h.01"/>',
    "go": '<path d="m9 6 6 6-6 6"/>',
}


def icon(k):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{I[k]}</svg>'


def row(href, ic, label, value, ext=False):
    tgt = ' target="_blank" rel="noopener"' if ext else ""
    return (f'<a class="row" href="{E(href)}"{tgt}><span class="ic">{icon(ic)}</span>'
            f'<span class="tx"><span class="lb">{E(label)}</span><span class="vl">{E(value)}</span></span>'
            f'<span class="go">{icon("go")}</span></a>')


CSS = """
:root{--ink:#111;--sub:#6b6b6b;--line:#e7e7e7;--soft:#f5f5f4;--bg:#fff;--red:#F71426;--blue:#1C4FA1;color-scheme:light}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%}
body{background:var(--bg);color:var(--ink);font:16px/1.4 -apple-system,BlinkMacSystemFont,"SF Pro Text","Inter","Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  -webkit-font-smoothing:antialiased;min-height:100vh;min-height:100dvh;display:flex;justify-content:center}
main{width:100%;max-width:440px;padding:28px 20px calc(28px + env(safe-area-inset-bottom))}
.logo{display:block;width:150px;height:auto;margin-bottom:30px}
h1{font-size:30px;line-height:1.12;font-weight:700;letter-spacing:-.015em}
.role{margin-top:8px;color:var(--sub);font-size:16px}
.co{margin-top:2px;color:var(--sub);font-size:14px}
.cta{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:28px 0 12px}
.btn{display:flex;align-items:center;justify-content:center;gap:9px;height:56px;border-radius:14px;font-weight:600;font-size:17px;
  text-decoration:none;color:var(--ink);background:var(--soft);border:1px solid var(--line);-webkit-tap-highlight-color:transparent;
  transition:transform .12s ease,opacity .12s ease}
.btn:active{transform:scale(.97);opacity:.85}
.btn svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.btn.primary{grid-column:1/-1;background:var(--ink);color:#fff;border-color:var(--ink);height:60px;font-size:18px}
.btn.solo{grid-column:1/-1}
.list{margin-top:18px;border-top:1px solid var(--line)}
.row{display:flex;align-items:center;gap:14px;padding:14px 2px;border-bottom:1px solid var(--line);text-decoration:none;color:inherit;
  -webkit-tap-highlight-color:transparent}
.row:active{background:var(--soft)}
.ic{flex:none;width:38px;height:38px;border-radius:50%;border:1px solid var(--line);display:grid;place-items:center}
.ic svg{width:19px;height:19px;fill:none;stroke:var(--ink);stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.tx{flex:1;min-width:0;display:flex;flex-direction:column}
.lb{font-size:12px;color:var(--sub);letter-spacing:.02em}
.vl{font-size:15.5px;overflow-wrap:anywhere}
.go svg{width:18px;height:18px;fill:none;stroke:#b5b5b5;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
footer{margin-top:26px;color:#9a9a9a;font-size:12px;line-height:1.5}
footer b{font-weight:600;color:#7a7a7a;letter-spacing:.04em}
"""


LOGO, LOGO_K = logo_svg()
LOGO_H = round(150 * LOGO_K)


def page(name, title, phone, vcf):
    first = name.split()[0]
    role = title.replace(" - ", ", ")
    wa_text = f"Hi {first}, I got your number from your AVITOR card."
    buttons = [f'<a class="btn primary" href="{E(vcf)}">{icon("save")}Save contact</a>']
    if real(phone):
        buttons += [f'<a class="btn" href="tel:+{digits(phone)}">{icon("call")}Call</a>',
                    f'<a class="btn" href="https://wa.me/{digits(phone)}?text={quote(wa_text)}" '
                    f'target="_blank" rel="noopener">{icon("wa")}WhatsApp</a>']
    else:
        buttons.append(f'<a class="btn solo" href="mailto:{C.email(name)}">{icon("mail")}Email</a>')
    office = [n for n in C.OFFICE if n != phone]
    rows = ([row(f"tel:+{digits(phone)}", "call", "Mobile", phone)] if real(phone) else []) + [
        row(f"mailto:{C.email(name)}", "mail", "Email", C.email(name)),
        *[row(f"tel:+{digits(n)}", "office", "Office", n) for n in office],
        row(f"https://{C.DOMAIN}", "web", "Website", f"www.{C.DOMAIN}", ext=True),
        row(MAPS, "pin", "Office address", "Integrated Arcade, Ghatkopar (E), Mumbai", ext=True),
    ]
    desc = f"{role} at AVITOR. Save the contact or call in one tap."
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(name)} · AVITOR</title>
<meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(name)} · AVITOR">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(C.CARD_URL.format(slug=C.slug(name)))}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/card.css">
</head>
<body>
<main>
<img class="logo" src="/assets/avitor.svg" alt="AVITOR Smart Hydronic System" width="150" height="{LOGO_H}">
<h1>{E(name)}</h1>
<p class="role">{E(role)}</p>
<p class="co">{E(COMPANY)}</p>
<div class="cta">{"".join(buttons)}</div>
<div class="list">{"".join(rows)}</div>
<footer><b>AVITOR</b> Smart Hydronic System<br>{E(" ".join(C.ADDRESS))}</footer>
</main>
</body>
</html>
"""


def vercel(vcfs):
    """root -> the website; every .vcf served as a contact card (exact paths, so the rule always matches)"""
    hdr = [{"key": "Content-Type", "value": "text/vcard; charset=utf-8"}, {"key": "Content-Disposition", "value": "attachment"}]
    return json.dumps({"trailingSlash": False,
                       "redirects": [{"source": "/", "destination": f"https://{C.DOMAIN}", "permanent": False}],
                       "headers": [{"source": v, "headers": hdr} for v in vcfs] +
                                  [{"source": "/(.*)", "headers": [{"key": "X-Robots-Tag", "value": "noindex"}]}]}, indent=1) + "\n"

ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#111"/>'
        '<rect x="12" y="44" width="20" height="5" fill="#F71426"/><rect x="32" y="44" width="20" height="5" fill="#1C4FA1"/>'
        '<text x="32" y="38" text-anchor="middle" font-family="Arial Black,Arial,sans-serif" font-weight="900" font-size="26" '
        'fill="#fff">AV</text></svg>')

NOT_FOUND = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AVITOR</title><meta http-equiv="refresh" content="0;url=https://jivoscs.com"></head>
<body><a href="https://jivoscs.com">jivoscs.com</a></body></html>
"""


def build():
    shutil.rmtree(SITE, ignore_errors=True)
    os.makedirs(os.path.join(SITE, "assets"))
    w = lambda rel, s: open(os.path.join(SITE, rel), "w", encoding="utf-8", newline="").write(s)
    w("assets/avitor.svg", LOGO); w("assets/card.css", CSS.strip() + "\n"); w("assets/icon.svg", ICON)
    w("404.html", NOT_FOUND); w("robots.txt", "User-agent: *\nDisallow: /\n")
    vcfs = []
    for name, title, phone in C.PEOPLE:
        s = C.slug(name)
        vcf = f"{name.replace(' ', '-')}.vcf"
        os.makedirs(os.path.join(SITE, s))
        w(f"{s}/{vcf}", vcard(name, title, phone))
        w(f"{s}/index.html", page(name, title, phone, f"/{s}/{vcf}"))
        vcfs.append(f"/{s}/{vcf}")
        print(f"{BASE}/{s}")
    w("vercel.json", vercel(vcfs))


if __name__ == "__main__":
    build()
