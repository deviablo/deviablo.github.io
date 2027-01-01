#!/usr/bin/env python3
"""Builds the website from projects.json.

  python3 build.py         docs/     what goes online: only projects with "public": true
  python3 build.py --all   preview/  every project, for looking at it locally
"""
import json, shutil, sys
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://deviablo.github.io"
HUB = "https://github.com/deviablo"
ALL = "--all" in sys.argv[1:]
OUT = ROOT / ("preview" if ALL else "docs")
projects = [p for p in json.loads((ROOT / "projects.json").read_text("utf-8")) if ALL or p["public"]]

def pick(x, released):
    """Resolves {"soon": …, "released": …} to the text for before or after the first release."""
    if isinstance(x, dict):
        return x["released" if released else "soon"] if x.keys() == {"soon", "released"} else {k: pick(v, released) for k, v in x.items()}
    return [pick(v, released) for v in x] if isinstance(x, list) else x

for p in projects:
    if "file" in p:
        p |= pick(json.loads((ROOT / p["file"]).read_text("utf-8")), p["released"])
WEB = any(p.get("web") for p in projects)

T = {
 "en": dict(title="Deviablo: free open source apps that are yours", h1="Apps that are yours.",
   desc="Free, open source and without an account. For Linux, Android and your own server: ",
   lead="Free, open source and without an account. For Linux, Android and your own server.", see="See the apps", gh="All on GitHub",
   more="Learn more", deb="Download .deb", rpm="Download .rpm", hub="View on GitHub",
   systems=".deb for Ubuntu, Linux Mint, Pop!_OS and Debian, .rpm for Fedora and openSUSE.",
   systems_nomint=".deb for Ubuntu, Pop!_OS and Debian, .rpm for Fedora and openSUSE.",
   does="What it does", look="A closer look", menu="In the app menu it is called <strong>{}</strong>.", faq="Frequently asked questions", kinds="The nine toys", inst="Installing", need="Requires GTK 4.14 and libadwaita 1.5, for example Ubuntu 24.04, Debian 13, Fedora 40 or later.",
   step="Open the downloaded file with a double click and choose “Install”. If that does not work, run the command for your system:",
   lic="Open source under the MIT license.", other="Deutsch", missing="Page not found", home="To the start page",
   debs="Ubuntu, Linux Mint, Pop!_OS, Debian", bug="Report a problem",
   lic_web="Open source. The license is stated with each app.", lic_agpl="Free software under the GNU AGPL, version 3 or later.", toc="On this page", zip="Download ZIP", zip_how="Unzip, upload, open <strong>install.php</strong>"),
 "de": dict(title="Deviablo: Kostenlose Open-Source-Apps, die dir gehören", h1="Apps, die dir gehören.",
   desc="Kostenlos, Open Source und ohne Konto. Für Linux, Android und deinen eigenen Server: ",
   lead="Kostenlos, Open Source und ohne Konto. Für Linux, Android und deinen eigenen Server.", see="Apps ansehen", gh="Alles auf GitHub",
   more="Mehr erfahren", deb=".deb herunterladen", rpm=".rpm herunterladen", hub="Auf GitHub ansehen",
   systems=".deb für Ubuntu, Linux Mint, Pop!_OS und Debian, .rpm für Fedora und openSUSE.",
   systems_nomint=".deb für Ubuntu, Pop!_OS und Debian, .rpm für Fedora und openSUSE.",
   does="Was die App kann", look="Genauer hingeschaut", menu="Im App-Menü heißt die App <strong>{}</strong>.", faq="Häufige Fragen", kinds="Die neun Gegenstände", inst="Installieren", need="Benötigt GTK 4.14 und libadwaita 1.5, zum Beispiel ab Ubuntu 24.04, Debian 13 oder Fedora 40.",
   step="Öffne die heruntergeladene Datei mit einem Doppelklick und wähle „Installieren“. Klappt das nicht, führe den Befehl für dein System aus:",
   lic="Open Source unter der MIT-Lizenz.", other="English", missing="Seite nicht gefunden", home="Zur Startseite",
   debs="Ubuntu, Linux Mint, Pop!_OS, Debian", bug="Problem melden",
   lic_web="Open Source. Die Lizenz steht bei jeder App.", lic_agpl="Freie Software unter der GNU AGPL, Version 3 oder neuer.", toc="Auf dieser Seite", zip="ZIP herunterladen", zip_how="Entpacken, hochladen, <strong>install.php</strong> öffnen"),
}

def url(lang, path=""):
    return ("/de/" if lang == "de" else "/") + path

def files(p):
    base = f'{HUB}/{p["id"]}/releases/download/v{p["version"]}/'
    return f'{p["package"]}_{p["version"]}_amd64.deb', f'{p["package"]}-{p["version"]}-1.x86_64.rpm', base

def zip_url(p):
    return f'{HUB}/{p["id"]}/releases/download/v{p["version"]}/{p["package"]}-{p["version"]}.zip'

def buttons(p, lang, more=False):
    t, hub = T[lang], f'{HUB}/{p["id"]}'
    link = (url(lang, p["id"] + "/"), t["more"]) if more else (hub, t["hub"])
    if p.get("web") and p["released"]:
        return (f'<div class="btns get"><a class="btn" href="{zip_url(p)}">{t["zip"]}</a><span>{t["zip_how"]}</span></div>'
                f'<a class="more" href="{link[0]}">{link[1]}</a>')
    if p.get("web"):
        soon = f'<p class="soon">{e(p[lang]["soon"])}</p>'
        return soon + f'<div class="btns"><a class="btn" href="{link[0]}">{link[1]}</a></div>' + (f'<a class="more" href="{hub}">{t["hub"]}</a>' if more else "")
    if not p["released"]:
        first = f'<div class="btns"><a class="btn" href="{hub}">{t["hub"]}</a></div>'
        return first + (f'<a class="more" href="{link[0]}">{link[1]}</a>' if more else "")
    deb, rpm, base = files(p)
    return (f'<div class="btns pair"><a class="btn" href="{base + deb}">{t["deb"]}</a><a class="btn" href="{base + rpm}">{t["rpm"]}</a></div>'
            f'<a class="more" href="{link[0]}">{link[1]}</a>')

def localized(name, lang):
    """foo.de.png is used on the German pages if it exists. It needs the same size as foo.png."""
    stem, dot, kind = name.rpartition(".")
    other = f"{stem}.{lang}.{kind}"
    return other if (ROOT / "assets" / other).exists() else name

def image(p, lang, i, lazy=True):
    name, w, h = p["images"][i]
    name = localized(name, lang)
    return (f'<img class="shot{" tall" if h > w else ""}" src="/assets/{name}" width="{w}" height="{h}" '
            f'alt="{e(p[lang]["alt"][i])}"{" loading=lazy" if lazy else ""}>')

def page(lang, path, title, desc, img, body, data=None, lic=None):
    t, other = T[lang], "de" if lang == "en" else "en"
    # An escaped "<" keeps a text from closing the script element. chr(92): no backslash in f-strings before Python 3.12.
    ld = f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>' if data else ""
    html = f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{url(lang, path)}">
<link rel="alternate" hreflang="en" href="{SITE}{url("en", path)}">
<link rel="alternate" hreflang="de" href="{SITE}{url("de", path)}">
<link rel="alternate" hreflang="x-default" href="{SITE}{url("en", path)}">
<meta name="theme-color" content="#010409">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{url(lang, path)}">
<meta property="og:image" content="{SITE}/assets/{localized(img, lang)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/logo.png" type="image/png">
<link rel="stylesheet" href="/style.css">
{ld}
</head>
<body>
<header class="hero">
<nav class="top"><a class="brand" href="{url(lang)}"><img src="/assets/logo.png" alt="Deviablo" width="84" height="84"></a><div><a href="{HUB}">GitHub</a><a href="{url(other, path)}" lang="{other}" hreflang="{other}">{t["other"]}</a></div></nav>
{body}
<footer class="foot"><div class="in"><span>{lic or t["lic"]}</span></div></footer>
</body>
</html>
'''
    f = OUT / url(lang, path).lstrip("/") / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(html, "utf-8")

def home(lang):
    t = T[lang]
    art = (ROOT / "hero.svg").read_text("utf-8")
    body = f'''<div class="split"><div><h1>{t["h1"]}</h1><p class="lead">{t["lead"]}</p>
<div class="btns"><a class="btn" href="#apps">{t["see"]}</a><a class="btn two" href="{HUB}">{t["gh"]}</a></div></div>{art}</div>
</header>
<main id="apps">'''
    for i, p in enumerate(projects):
        d = p[lang]
        body += f'''
<section class="band{" alt" if i % 2 else ""}"><div class="in split{" flip" if i % 2 else ""}"><div><img class="icon" src="/assets/{p["id"]}.svg" alt="" width="72" height="72">
<h2>{e(d["name"])}</h2><p class="lead">{e(d["lead"])}</p>
<ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in d["short"])}</ul>{buttons(p, lang, True)}</div>
<a href="{url(lang, p["id"] + "/")}">{image(p, lang, 0)}</a></div></section>'''
    names = ", ".join(p[lang]["name"] for p in projects)
    page(lang, "", t["title"], t["desc"] + names + ".", projects[0]["images"][0][0], body + "</main>",
         {"@context": "https://schema.org", "@type": "WebSite", "name": "Deviablo", "url": SITE + url(lang), "inLanguage": lang}, t["lic_web"] if WEB else None)

def ticks(items):
    return f'<ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in items)}</ul>'

def why(pair):
    return f'<div class="why"><strong>{e(pair[0])}</strong><p>{e(pair[1])}</p></div>'

def block(p, lang, b):
    """One part of a section on a page of its own. The key says what it looks like."""
    [(kind, x)] = b.items()
    pic = lambda name: image(p, lang, next(i for i, v in enumerate(p["images"]) if v[0] == name))
    if kind == "rows":
        return '<div class="rows">' + "".join(
            f'<div class="split{" flip" if i % 2 else ""}"><div>{f"""<span class="nr">{r["nr"]}</span>""" if "nr" in r else ""}<h3 class="big">{e(r["h"])}</h3><p class="lead">{e(r["p"])}</p>'
            f'{ticks(r["ticks"]) if "ticks" in r else ""}{why(r["why"]) if "why" in r else ""}</div>{pic(r["img"])}</div>' for i, r in enumerate(x)) + "</div>"
    if kind == "grid":
        return f'<div class="grid{" four" if len(x) in (4, 8) else ""}">' + "".join(f"<div><h3>{e(a)}</h3><p>{e(c)}</p></div>" for a, c in x) + "</div>"
    if kind == "whys":
        return '<div class="whys">' + "".join(why(w) for w in x) + "</div>"
    if kind == "duo":
        return '<div class="duo">' + "".join(f'<div class="card"><h3 class="big">{e(c["h"])}</h3><p>{e(c["p"])}</p>{ticks(c["ticks"])}</div>' for c in x) + "</div>"
    if kind == "phones":
        return '<div class="phones">' + "".join(pic(n) for n in x) + "</div>"
    if kind == "steps":
        return '<ol class="steps">' + "".join(f"<li><strong>{e(a)}</strong><p>{e(c)}</p></li>" for a, c in x) + "</ol>"
    if kind == "h":
        return f'<h3 class="big sub">{e(x)}</h3>'
    if kind == "note":
        return f'<p class="note">{e(x)}</p>'
    raise ValueError(kind)

def own_page(p, lang):
    """A page with sections of its own, for what does not fit the pattern of the Linux programs."""
    t, d = T[lang], p[lang]
    parts = [(s["id"], f'<h2>{e(s["title"])}</h2><p class="lead">{e(s["lead"])}</p>' + "".join(block(p, lang, b) for b in s["blocks"])) for s in d["sections"]]
    parts.append(("faq", f'<h2>{t["faq"]}</h2><div class="faq">' + "".join(f"<details><summary>{e(a)}</summary><p>{e(b)}</p></details>" for a, b in d["faq"])
                 + f'</div><div class="btns"><a class="btn" href="{HUB}/{p["id"]}">{t["hub"]}</a><a class="btn two" href="{HUB}/{p["id"]}/issues">{t["bug"]}</a></div>'))
    toc = "".join(f'<a href="#{s["id"]}">{e(s["nav"])}</a>' for s in d["sections"]) + f'<a href="#faq">{t["faq"]}</a>'
    sections = "".join(f'<section id="{i}" class="band{" alt" if n % 2 else ""}"><div class="in">{x}</div></section>\n' for n, (i, x) in enumerate(parts))
    body = f'''<div class="split"><div><img class="icon" src="/assets/{p["id"]}.svg" alt="" width="72" height="72"><h1>{e(d["name"])}</h1>
<p class="lead">{e(d["lead"])}</p>{buttons(p, lang)}<p class="small">{f"""Version {p["version"]}. """ if p["released"] else ""}{e(d["small"])}</p></div>{image(p, lang, 0, False)}</div>
</header>
<nav class="toc" aria-label="{t["toc"]}"><div class="in">{toc}</div></nav>
<main>
{sections}</main>'''
    ready = {"softwareVersion": p["version"], "downloadUrl": zip_url(p)} if p["released"] else {}
    page(lang, p["id"] + "/", d["title"], d["lead"], p["images"][0][0], body,
         {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": d["name"], "description": d["lead"],
          "url": SITE + url(lang, p["id"] + "/"), "operatingSystem": d["os"], "applicationCategory": p["category"],
          "image": f'{SITE}/assets/{localized(p["images"][0][0], lang)}', "license": p["license"],
          "author": {"@type": "Person", "name": "Deviablo", "url": HUB}, "sameAs": f'{HUB}/{p["id"]}',
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}} | ready, t["lic_agpl"])

def detail(p, lang):
    t, d = T[lang], p[lang]
    mint = p["id"] != "menuropeball"  # Its own README does not list Linux Mint either.
    install = ""
    if p["released"]:
        deb, rpm, _ = files(p)
        debs = t["debs"] if mint else "Ubuntu, Pop!_OS, Debian"
        rows = [(debs, f"sudo apt install ~/Downloads/{deb}"), ("Fedora", f"sudo dnf install ~/Downloads/{rpm}"),
                ("openSUSE", f"sudo zypper install --allow-unsigned-rpm ~/Downloads/{rpm}")]
        install = f'<p>{t["step"]}</p><br>' + "".join(f"<h3>{a}</h3><pre><code>{b}</code></pre>" for a, b in rows)
        if "menu" in p:
            install += f'<p>{t["menu"].format(e(p["menu"]))}</p>'
    parts = [f'<h2>{t["does"]}</h2><div class="grid{" four" if len(d["features"]) in (7, 8) else ""}">' + "".join(f"<div><h3>{e(a)}</h3><p>{e(b)}</p></div>" for a, b in d["features"]) + "</div>"]
    rows = "".join(f'<div class="split{" flip" if i % 2 else ""}"><div><h3 class="big">{e(a)}</h3><p class="lead">{e(b)}</p></div>{image(p, lang, i + 1)}</div>'
                   for i, (a, b) in enumerate(d["gallery"]))
    parts.append(f'<h2>{t["look"]}</h2><div class="rows">{rows}</div>')
    if "list" in d:
        parts.append(f'<h2>{t["kinds"]}</h2><dl class="grid">' + "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in d["list"]) + "</dl>")
    parts.append(f'<h2>{t["inst"]}</h2><p class="lead">{t["need"]}</p><p class="note">{e(d["note"])}</p><div class="install">{install}</div>')
    parts.append(f'<h2>{t["faq"]}</h2><div class="faq">' + "".join(f"<details><summary>{e(a)}</summary><p>{e(b)}</p></details>" for a, b in d["faq"])
                 + f'</div><div class="btns"><a class="btn" href="{HUB}/{p["id"]}/issues">{t["bug"]}</a></div>')
    sections = "".join(f'<section class="band{" alt" if i % 2 else ""}"><div class="in">{x}</div></section>\n' for i, x in enumerate(parts))
    body = f'''<div class="split"><div><img class="icon" src="/assets/{p["id"]}.svg" alt="" width="72" height="72"><h1>{e(d["name"])}</h1>
<p class="lead">{e(d["lead"])}</p>{buttons(p, lang)}{f'<p class="small">Version {p["version"]}. {t["systems" if mint else "systems_nomint"]}</p>' if p["released"] else ""}</div>{image(p, lang, 0, False)}</div>
</header>
<main>
{sections}</main>'''
    data = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": d["name"], "description": d["lead"],
            "url": SITE + url(lang, p["id"] + "/"), "operatingSystem": "Linux", "applicationCategory": p["category"],
            "image": f'{SITE}/assets/{p["images"][0][0]}', "license": "https://opensource.org/license/mit",
            "author": {"@type": "Person", "name": "Deviablo", "url": HUB}, "sameAs": f'{HUB}/{p["id"]}',
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}}
    if p["released"]:
        data |= {"softwareVersion": p["version"], "downloadUrl": f'{HUB}/{p["id"]}/releases'}
    page(lang, p["id"] + "/", d["title"], d["lead"], p["images"][0][0], body, data)

shutil.rmtree(OUT, ignore_errors=True)
(OUT / "assets").mkdir(parents=True)
for p in projects:
    for name in {p["id"] + ".svg"} | {localized(i[0], lang) for i in p["images"] for lang in ("en", "de")}:
        shutil.copy(ROOT / "assets" / name, OUT / "assets")
shutil.copy(ROOT / "style.css", OUT)
shutil.copy(ROOT / "assets/logo.png", OUT / "assets")
paths = [""] + [p["id"] + "/" for p in projects]
for lang in T:
    home(lang)
    for p in projects:
        (own_page if p.get("web") else detail)(p, lang)
(OUT / ".nojekyll").touch()
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>{SITE}{url(l, x)}</loc></url>\n" for l in T for x in paths) + "</urlset>\n")
t = T["en"]
(OUT / "404.html").write_text(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
    f'<title>{t["missing"]}</title><link rel="stylesheet" href="/style.css"><main class="band"><h1>{t["missing"]}</h1>'
    f'<div class="btns"><a class="btn" href="/">{t["home"]}</a></div></main></html>', "utf-8")
print(f"{OUT.name}/: {', '.join(p['id'] for p in projects)}")
