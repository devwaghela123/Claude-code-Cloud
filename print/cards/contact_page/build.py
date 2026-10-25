"""The page behind each visiting card's QR: one tap to save the contact, call, WhatsApp, email or open the website,
and the rest of the team one tap away.
python contact_page/build.py  ->  contact_page/site/  (a static site, ready for Vercel)
  /            the whole team: every contact, "Save all", the website
  /<first>     one person's page (the card's QR)
People, numbers, emails and the address come from card.py, so the cards and the pages never disagree."""
import html
import json
import os
import re
import shutil
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import card as C  # noqa: E402

SITE = os.path.join(HERE, "site")
BASE = C.CARD_URL.split("{slug}")[0].rstrip("/")             # e.g. https://card.jivoscs.com
COMPANY = "Jivo Smart Climtech Solutions Pvt. Ltd."
WEB = f"https://{C.DOMAIN}"
MAPS = "https://www.google.com/maps/search/?api=1&query=" + "Integrated+Arcade+Karma+Siddhi+RB+Mehta+Marg+Ghatkopar+East+Mumbai+400077"
TEAM_VCF = "/AVITOR-team.vcf"
E = html.escape


def digits(phone):
    return re.sub(r"\D", "", phone)


def real(phone):
    return phone != C.TBD


def initials(name):
    return "".join(w[0] for w in name.split()[:2]).upper()


def role(title):
    return title.replace(" - ", ", ")


def vcf_path(name):
    return f"/{C.slug(name)}/{name.replace(' ', '-')}.vcf"


def logo_svg(ink):
    """the card's logo: AVITOR + red/blue bar + SMART HYDRONIC SYSTEM, no delta mark; ink = colour of the type"""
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
        paths.append(f'<path fill="{ink if fill == "#FFFFFF" else fill}" d="{"".join(d)}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(w)} {f(h)}">{"".join(paths)}</svg>', h / w


def vcard(name, title, phone):
    """vCard 3.0 (what iPhone and Android both import cleanly), CRLF lines, commas and semicolons escaped"""
    esc = lambda s: s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;")
    first, last = name.split(" ", 1)
    street = ", ".join(l.rstrip(",") for l in C.ADDRESS[:3]).replace(", Ghatkopar (E)", "")
    lines = ["BEGIN:VCARD", "VERSION:3.0", f"N:{esc(last)};{esc(first)};;;", f"FN:{esc(name)}", f"ORG:{esc(COMPANY)}",
             f"TITLE:{esc(role(title))}"]
    if real(phone):
        lines.append(f"TEL;TYPE=CELL,VOICE,pref:+{digits(phone)}")
    lines += [f"TEL;TYPE=WORK,VOICE:+{digits(n)}" for n in C.OFFICE if n != phone]
    lines += [f"EMAIL;TYPE=INTERNET,WORK:{C.email(name)}", f"URL:{WEB}",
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
    "team": '<circle cx="9" cy="8" r="3.2"/><path d="M3 19v-1a4.5 4.5 0 0 1 4.5-4.5h3A4.5 4.5 0 0 1 15 18v1"/><circle cx="17" cy="9" r="2.5"/><path d="M17.5 13.6A3.8 3.8 0 0 1 21 17.4V19"/>',
    "go": '<path d="m9 6 6 6-6 6"/>',
    "out": '<path d="M14 4h6v6M20 4l-9 9M18 14v4.5a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 4 18.5v-11A1.5 1.5 0 0 1 5.5 6H10"/>',
}


def icon(k):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{I[k]}</svg>'


def ext(href):
    return ' target="_blank" rel="noopener"' if href.startswith("http") else ""


def row(href, ic, label, value):
    return (f'<a class="row" href="{E(href)}"{ext(href)}><span class="ic">{icon(ic)}</span>'
            f'<span class="tx"><span class="lb">{E(label)}</span><span class="vl">{E(value)}</span></span>'
            f'<span class="go">{icon("go")}</span></a>')


def person_row(name, title, phone, here=False):
    """a team member in the directory: tap the row for their page; the round button calls them"""
    call = (f'<a class="mini" href="tel:+{digits(phone)}" aria-label="Call {E(name)}">{icon("call")}</a>' if real(phone)
            else f'<a class="mini" href="mailto:{C.email(name)}" aria-label="Email {E(name)}">{icon("mail")}</a>')
    tag = '<span class="you">This card</span>' if here else ""
    return (f'<div class="person"><a class="who" href="/{C.slug(name)}"><span class="av">{initials(name)}</span>'
            f'<span class="tx"><span class="nm">{E(name)}{tag}</span><span class="rl">{E(role(title))}</span></span></a>{call}</div>')


CSS = """
:root{--ink:#111;--sub:#6b6b6b;--line:#e8e8e8;--soft:#f4f4f3;--bg:#fff;--hero:#0b0c0e;--red:#F71426;--blue:#1C4FA1;color-scheme:light}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%;background:var(--hero)}
body{background:var(--bg);color:var(--ink);font:16px/1.4 -apple-system,BlinkMacSystemFont,"SF Pro Text","Inter","Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  -webkit-font-smoothing:antialiased;min-height:100vh;min-height:100dvh}
a{color:inherit}
.hero{background:var(--hero);color:#fff;padding:calc(30px + env(safe-area-inset-top)) 20px 112px;text-align:center;position:relative}
.hero::after{content:"";position:absolute;left:0;right:0;bottom:0;height:4px;background:linear-gradient(90deg,var(--red) 0 50%,var(--blue) 50% 100%)}
.logo{display:block;width:min(230px,62vw);height:auto;margin:0 auto}
.kicker{margin-top:14px;font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:rgba(255,255,255,.55)}
main{max-width:460px;margin:0 auto;padding:0 18px calc(30px + env(safe-area-inset-bottom))}
.me{position:relative;margin-top:-40px;background:#fff;border:1px solid var(--line);border-radius:20px;padding:22px 20px 20px;
  box-shadow:0 10px 30px rgba(0,0,0,.08);text-align:center}
.av{flex:none;display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:var(--ink);color:#fff;font-weight:600;font-size:15px;letter-spacing:.02em}
.me .av{width:72px;height:72px;font-size:24px;margin:-58px auto 12px;border:4px solid #fff}
h1{font-size:27px;line-height:1.15;font-weight:700;letter-spacing:-.015em}
.role{margin-top:6px;color:var(--sub);font-size:15.5px}
.co{margin-top:2px;color:#8a8a8a;font-size:13px}
.cta{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:20px}
.btn{display:flex;align-items:center;justify-content:center;gap:9px;height:54px;border-radius:14px;font-weight:600;font-size:16.5px;
  text-decoration:none;color:var(--ink);background:var(--soft);border:1px solid var(--line);-webkit-tap-highlight-color:transparent;
  transition:transform .12s ease,opacity .12s ease}
.btn:active{transform:scale(.97);opacity:.85}
.btn svg{width:21px;height:21px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.btn.primary{grid-column:1/-1;background:var(--ink);color:#fff;border-color:var(--ink);height:58px;font-size:17.5px}
.btn.wide{grid-column:1/-1}
h2{display:flex;align-items:baseline;justify-content:space-between;margin:30px 2px 6px;font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:var(--sub);font-weight:600}
h2 a{font-size:14px;letter-spacing:0;text-transform:none;color:var(--blue);text-decoration:none;font-weight:600}
.list{border-top:1px solid var(--line)}
.row{display:flex;align-items:center;gap:14px;padding:13px 2px;border-bottom:1px solid var(--line);text-decoration:none;-webkit-tap-highlight-color:transparent}
.row:active,.person:active{background:var(--soft)}
.ic{flex:none;width:38px;height:38px;border-radius:50%;border:1px solid var(--line);display:grid;place-items:center}
.ic svg,.mini svg{width:19px;height:19px;fill:none;stroke:var(--ink);stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.tx{flex:1;min-width:0;display:flex;flex-direction:column}
.lb{font-size:12px;color:var(--sub);letter-spacing:.02em}
.vl{font-size:15.5px;overflow-wrap:anywhere}
.go svg{width:18px;height:18px;fill:none;stroke:#b5b5b5;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.team{margin-top:30px;border:1px solid var(--line);border-radius:18px;padding:16px;background:var(--soft)}
.team p{font-size:15px;font-weight:600}
.team small{display:block;margin-top:2px;color:var(--sub);font-size:13.5px}
.stack{display:flex;margin:14px 0 14px 8px}
.stack .av{width:36px;height:36px;font-size:12.5px;border:2.5px solid var(--soft);margin-left:-8px}
.stack .more{background:#fff;color:var(--ink);border:1px solid var(--line)}
.team .btn{background:#fff;width:100%}
.person{display:flex;align-items:center;gap:10px;border-bottom:1px solid var(--line);-webkit-tap-highlight-color:transparent}
.who{flex:1;min-width:0;display:flex;align-items:center;gap:13px;padding:12px 2px;text-decoration:none}
.nm{font-size:16px;font-weight:600}
.rl{font-size:13.5px;color:var(--sub)}
.you{margin-left:8px;font-size:11px;font-weight:600;color:var(--blue);vertical-align:2px}
.mini{flex:none;display:grid;place-items:center;width:42px;height:42px;border-radius:50%;border:1px solid var(--line);background:#fff}
.title{margin-top:22px;text-align:center}
.title h1{font-size:25px}
footer{margin-top:28px;color:#9a9a9a;font-size:12px;line-height:1.55;text-align:center}
footer b{font-weight:600;color:#6f6f6f;letter-spacing:.04em}
"""

LOGO, LOGO_K = logo_svg("#FFFFFF")


def head(title, desc, url):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="{NOINDEX}">
<meta name="googlebot" content="{NOINDEX}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(url)}">
<meta name="theme-color" content="#0b0c0e">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/card.css">
</head>
<body>
<header class="hero"><a href="{WEB}" target="_blank" rel="noopener" aria-label="AVITOR website">
<img class="logo" src="/assets/avitor.svg" alt="AVITOR Smart Hydronic System" width="230" height="{round(230 * LOGO_K)}"></a>
<p class="kicker">{E(COMPANY)}</p></header>
"""


FOOT = (f'<footer><b>AVITOR</b> Smart Hydronic System<br>{E(" ".join(C.ADDRESS))}<br>'
        f'<a href="{WEB}" target="_blank" rel="noopener">www.{C.DOMAIN}</a></footer>\n</main>\n</body>\n</html>\n')


def page(name, title, phone):
    first = name.split()[0]
    wa_text = f"Hi {first}, I got your number from your AVITOR card."
    buttons = [f'<a class="btn primary" href="{E(vcf_path(name))}">{icon("save")}Save contact</a>']
    if real(phone):
        buttons += [f'<a class="btn" href="tel:+{digits(phone)}">{icon("call")}Call</a>',
                    f'<a class="btn" href="https://wa.me/{digits(phone)}?text={quote(wa_text)}" target="_blank" rel="noopener">{icon("wa")}WhatsApp</a>']
    buttons += [f'<a class="btn" href="mailto:{C.email(name)}">{icon("mail")}Email</a>',
                f'<a class="btn" href="{WEB}" target="_blank" rel="noopener">{icon("web")}Website</a>']
    rows = ([row(f"tel:+{digits(phone)}", "call", "Mobile", phone)] if real(phone) else []) + [
        row(f"mailto:{C.email(name)}", "mail", "Email", C.email(name)),
        *[row(f"tel:+{digits(n)}", "office", "Office", n) for n in C.OFFICE if n != phone],
        row(WEB, "web", "Website", f"www.{C.DOMAIN}"),
        row(MAPS, "pin", "Office address", "Integrated Arcade, Ghatkopar (E), Mumbai"),
    ]
    others = [p for p in C.PEOPLE if p[0] != name]
    stack = "".join(f'<span class="av">{initials(n)}</span>' for n, _, _ in others[:5])
    stack += f'<span class="av more">+{len(others) - 5}</span>' if len(others) > 5 else ""
    team = (f'<section class="team"><p>{len(others)} more contacts at AVITOR</p>'
            f'<small>Sales, service, product and the leadership team, all on one page.</small>'
            f'<div class="stack">{stack}</div>'
            f'<a class="btn" href="/">{icon("team")}View all contacts</a></section>')
    return (head(f"{name} · AVITOR", f"{role(title)} at AVITOR. Save the contact or call in one tap.", C.CARD_URL.format(slug=C.slug(name)))
            + f"""<main>
<section class="me"><span class="av">{initials(name)}</span><h1>{E(name)}</h1><p class="role">{E(role(title))}</p><p class="co">AVITOR · {E(COMPANY)}</p>
<div class="cta">{"".join(buttons)}</div></section>
{team}
<h2>Contact details</h2>
<div class="list">{"".join(rows)}</div>
<h2>Team AVITOR <a href="/">View all {len(C.PEOPLE)}</a></h2>
<div class="list">{"".join(person_row(*p) for p in others[:3])}</div>
{FOOT}""")


def team_page():
    people = "".join(person_row(*p) for p in C.PEOPLE)
    office = "".join(row(f"tel:+{digits(n)}", "office", "Office", n) for n in C.OFFICE)
    return (head("Team AVITOR · Contacts", "Every AVITOR contact in one place. Save or call in one tap.", BASE + "/")
            + f"""<main>
<section class="me"><span class="av">{icon("team").replace('<svg', '<svg width="34" height="34" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"')}</span>
<h1>Team AVITOR</h1><p class="role">{len(C.PEOPLE)} contacts. Tap a name for their card, or the round button to call.</p>
<div class="cta"><a class="btn primary" href="{TEAM_VCF}">{icon("save")}Save all {len(C.PEOPLE)} contacts</a>
<a class="btn wide" href="{WEB}" target="_blank" rel="noopener">{icon("web")}Visit www.{C.DOMAIN}</a></div></section>
<h2>All contacts</h2>
<div class="list">{people}</div>
<h2>Office</h2>
<div class="list">{office}{row(MAPS, "pin", "Office address", "Integrated Arcade, Ghatkopar (E), Mumbai")}</div>
{FOOT}""")


def vercel(vcfs):
    """Vercel routes (checked before the files, top to bottom):
    every response says noindex; .vcf files open as contact cards; known crawlers (all of Google's, Bing, AI bots...)
    get a blank page with no names or numbers, whatever they ask for; /dev and /dev/ both open dev/index.html"""
    slugs = "|".join(C.slug(n) for n, _, _ in C.PEOPLE)
    return json.dumps({"routes": [
        {"src": "/(.*)", "headers": {"X-Robots-Tag": NOINDEX}, "continue": True},
        *[{"src": v.replace(".", "\\."), "headers": {"Content-Type": "text/vcard; charset=utf-8", "Content-Disposition": "attachment"},
           "continue": True} for v in vcfs],
        {"src": "/(?!robots\\.txt$).*", "has": [{"type": "header", "key": "user-agent", "value": f".*({'|'.join(BOTS)}).*"}],
         "dest": "/blank.html"},
        {"src": f"/({slugs})/?", "dest": "/$1/index.html"},
        {"handle": "filesystem"},
        {"src": "/.*", "status": 404, "dest": "/404.html"},
    ]}, indent=1) + "\n"


# what keeps the pages out of Google (and Google Alerts) and every other search engine / AI crawler
NOINDEX = "noindex, nofollow, noarchive, nosnippet, noimageindex, notranslate"
GOOGLE = ["Googlebot", "Google-InspectionTool", "GoogleOther", "Google-Extended", "AdsBot-Google", "Mediapartners-Google",
          "Storebot-Google", "APIs-Google", "FeedFetcher-Google", "Google-Read-Aloud", "DuplexWeb-Google",
          "Google-Site-Verification", "Google-CloudVertexBot", "GoogleProducer"]
OTHERS = ["bingbot", "BingPreview", "msnbot", "DuckDuckBot", "YandexBot", "Baiduspider", "Slurp", "Applebot", "PetalBot",
          "GPTBot", "ChatGPT-User", "OAI-SearchBot", "CCBot", "ClaudeBot", "anthropic-ai", "PerplexityBot", "Bytespider",
          "Amazonbot", "meta-externalagent", "AhrefsBot", "SemrushBot", "MJ12bot", "DotBot", "archive.org_bot", "ia_archiver"]
BOTS = [b.replace(".", "\\.") for b in GOOGLE + OTHERS]          # plain names: no escapes Vercel could reject
ROBOTS = ("# card.jivoscs.com only: staff contact pages, not for search engines, Google Alerts or AI crawlers.\n"
          + "".join(f"User-agent: {b}\n" for b in GOOGLE + OTHERS) + "User-agent: *\nDisallow: /\n")
BLANK = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="{NOINDEX}">
<title>AVITOR</title></head><body></body></html>
"""


ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#0b0c0e"/>'
        '<rect x="12" y="44" width="20" height="5" fill="#F71426"/><rect x="32" y="44" width="20" height="5" fill="#1C4FA1"/>'
        '<text x="32" y="38" text-anchor="middle" font-family="Arial Black,Arial,sans-serif" font-weight="900" font-size="26" '
        'fill="#fff">AV</text></svg>')

NOT_FOUND = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AVITOR</title><meta http-equiv="refresh" content="0;url=/"></head>
<body><a href="/">Team AVITOR</a></body></html>
"""


def build():
    shutil.rmtree(SITE, ignore_errors=True)
    os.makedirs(os.path.join(SITE, "assets"))
    w = lambda rel, s: open(os.path.join(SITE, rel.lstrip("/")), "w", encoding="utf-8", newline="").write(s)
    w("assets/avitor.svg", LOGO); w("assets/card.css", CSS.strip() + "\n"); w("assets/icon.svg", ICON)
    w("404.html", NOT_FOUND); w("robots.txt", ROBOTS); w("blank.html", BLANK)
    w("index.html", team_page())
    w(TEAM_VCF, "".join(vcard(*p) for p in C.PEOPLE))
    vcfs = [TEAM_VCF]
    for name, title, phone in C.PEOPLE:
        os.makedirs(os.path.join(SITE, C.slug(name)))
        w(vcf_path(name), vcard(name, title, phone))
        w(f"{C.slug(name)}/index.html", page(name, title, phone))
        vcfs.append(vcf_path(name))
        print(f"{BASE}/{C.slug(name)}")
    w("vercel.json", vercel(vcfs))


if __name__ == "__main__":
    build()
