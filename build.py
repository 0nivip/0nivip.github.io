"""Builds the site into _site/ from data/*.json, static/ and the app pictures.

python build.py              uses the newest release of every app from the GitHub API
python build.py --offline    uses only the version written in data/apps.json

Only the standard library: nothing to install, nothing to update.
"""

import html
import json
import os
import shutil
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "_site"
LANGUAGES = ("en", "ru")  # the first one lives at the root, the others under /<code>/
SITE = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
APPS = json.loads((ROOT / "data" / "apps.json").read_text(encoding="utf-8"))
BASE = SITE["url"].rstrip("/")


def e(text: object) -> str:
    return html.escape(str(text), quote=True)


def prefix(lang: str) -> str:
    return "/" if lang == LANGUAGES[0] else f"/{lang}/"


def latest_release(app: dict) -> None:
    """Replace version, checksum and date by those of the newest release, if reachable."""
    request = urllib.request.Request(
        f"https://api.github.com/repos/{app['repo']}/releases/latest",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "site-build"},
    )
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            release = json.load(response)
    except OSError as error:
        print(f"{app['id']}: no release information ({error}); using data/apps.json")
        return
    asset = next((a for a in release.get("assets", []) if a["name"] == app["asset"]), None)
    if asset is None:
        print(f"{app['id']}: the latest release has no {app['asset']}; using data/apps.json")
        return
    app["version"] = release["tag_name"].removeprefix("v")
    app["released"] = release["published_at"][:10]
    app["size_mb"] = round(asset["size"] / 1024 / 1024)
    if (digest := asset.get("digest") or "").startswith("sha256:"):
        app["sha256"] = digest.removeprefix("sha256:")
    print(f"{app['id']}: version {app['version']} from GitHub")


def accent_style(app: dict) -> str:
    """CSS variables with the colours of an app (see style.css)."""
    color = app["accent"]
    return (
        f"--app: {color['color']}; --app-dark: {color.get('dark', color['color'])}; "
        f"--app-text-dark: {color.get('text_dark', color['color'])}; "
        f"--app-text-light: {color.get('text_light', color['color'])}"
    )


def chips(app: dict, lang: str) -> str:
    platforms = "".join(f'<li class="platform">{e(p)}</li>' for p in app["platforms"])
    words = SITE["tags"]
    tags = "".join(f"<li>{e(words.get(t, {}).get(lang, t))}</li>" for t in app["tags"])
    return f'<ul class="chips">{platforms}{tags}</ul>'


def page(lang: str, path: str, title: str, description: str, body: str, image: str,
         extra_head: str = "", app: dict | None = None) -> str:
    t = SITE["text"][lang]
    alternates = "".join(
        f'<link rel="alternate" hreflang="{code}" href="{BASE}{prefix(code)}{path}">'
        for code in LANGUAGES
    ) + f'<link rel="alternate" hreflang="x-default" href="{BASE}/{path}">'
    switch = " · ".join(
        f'<a href="{prefix(code)}{path}" lang="{code}" hreflang="{code}"'
        + (' aria-current="true"' if code == lang else "")
        + f">{e(SITE['text'][code]['lang_name'])}</a>"
        for code in LANGUAGES
    )
    url = f"{BASE}{prefix(lang)}{path}"
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{url}">
{alternates}
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/{image}">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:locale" content="{'ru_RU' if lang == 'ru' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(description)}">
<meta name="twitter:image" content="{BASE}/{image}">
<meta name="color-scheme" content="dark light">
<meta name="theme-color" content="{app['accent']['color'] if app else '#0c0d10'}">
<link rel="icon" href="/{app['icon'] if app else 'favicon-32.png'}" sizes="any">
<link rel="apple-touch-icon" href="/{app['icon'] if app else 'apple-touch-icon.png'}">
<link rel="stylesheet" href="/style.css">
<script src="/theme.js"></script>
{extra_head}
</head>
<body{f' class="app" style="{accent_style(app)}"' if app else ""}>
<header class="top">
  <a class="brand" href="{prefix(lang)}">0nivip</a>
  <nav>{switch}
    <button class="theme" type="button" aria-label="{e(t['theme'])}" title="{e(t['theme'])}"></button>
  </nav>
</header>
<main>
{body}
</main>
<footer>
  <p>{e(t['privacy'])}{privacy_link(lang, app)}</p>
  <p><a href="{SITE['github']}">GitHub</a> · {" · ".join(f'<a href="{u}">{e(n)}</a>' for n, u in SITE['support'])}</p>
</footer>
</body>
</html>
"""


def store_badge(app: dict, lang: str) -> str:
    """The official badge of the Microsoft Store, unchanged and served from this site (no
    request to another server). The white one on dark pages, the black one on light pages."""
    store = app.get("store")
    if not store:
        return ""
    code = "en-us" if lang == "en" else lang
    alt = e(SITE["text"][lang]["store_alt"])
    link = f"https://apps.microsoft.com/detail/{store['id']}?referrer=appbadge&mode=direct"
    return (
        f'<a class="store-badge" href="{e(link)}">'
        f'<img class="on-dark" src="/badges/microsoft-store-{code}-light.svg" width="200" height="55" alt="{alt}">'
        f'<img class="on-light" src="/badges/microsoft-store-{code}-dark.svg" width="200" height="55" alt="{alt}">'
        f'</a><p class="small">{e(store["note"][lang])}</p>'
    )


def privacy_link(lang: str, app: dict | None) -> str:
    if not app or "privacy" not in app["text"][lang]:
        return ""
    words = SITE["text"][lang]["privacy_policy"]
    return f' <a href="{prefix(lang)}{app["id"]}/privacy/">{e(app["name"])}: {e(words)}</a>'


def privacy_page(lang: str, app: dict) -> str:
    """The privacy policy of an app: the Microsoft Store and others need its own address."""
    t, policy = SITE["text"][lang], app["text"][lang]["privacy"]
    name = app["name"]
    # The paragraphs are written by us in data/apps.json and may contain links.
    sections = "".join(
        f"<h2>{e(heading)}</h2>" + "".join(f"<p>{paragraph}</p>" for paragraph in paragraphs)
        for heading, paragraphs in policy["sections"]
    )
    body = f"""<section class="intro policy">
  <p class="small"><a href="{prefix(lang)}{app['id']}/">{e(t['back'].format(name=name))}</a></p>
  <h1>{e(t['privacy_title'].format(name=name))}</h1>
  <p class="small">{e(t['updated'].format(date=policy['updated']))}</p>
  <p>{e(policy['intro'])}</p>
  {sections}
</section>"""
    title = t["privacy_title"].format(name=name)
    return page(lang, f"{app['id']}/privacy/", title, policy["intro"], body, app["og_image"],
                app=app)


def home(lang: str) -> str:
    t = SITE["text"][lang]
    cards = "".join(
        f"""<a class="card" href="{prefix(lang)}{app['id']}/" style="{accent_style(app)}">
  <img src="/{app['icon']}" width="72" height="72" alt="">
  <span class="card-body"><strong>{e(app['name'])}</strong>{chips(app, lang)}
  <span class="card-text">{e(app['text'][lang]['tagline'])}</span>
  <span class="more">{e(t['open'])} →</span></span>
</a>"""
        for app in APPS
    )
    body = f"""<section class="intro">
  <h1>{e(t['hero'])}</h1>
  <p>{e(t['about'])}</p>
</section>
<section>
  <h2>{e(t['apps'])}</h2>
  <div class="cards">{cards}</div>
</section>"""
    data = {"@context": "https://schema.org", "@type": "WebSite", "name": t["title"],
            "description": t["description"], "url": f"{BASE}{prefix(lang)}", "inLanguage": lang,
            "author": {"@type": "Person", "name": SITE["author"], "url": SITE["github"]}}
    script = f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'
    return page(lang, "", t["title"], t["description"], body, SITE["og_image"], script)


def app_page(lang: str, app: dict) -> str:
    t, a = SITE["text"][lang], app["text"][lang]
    name, repo = app["name"], f"https://github.com/{app['repo']}"
    download = f"{repo}/releases/latest/download/{app['asset']}"
    fmt = {"platform": " / ".join(app["platforms"]), "name": name, "version": app["version"], "size": app["size_mb"], "os": a["os"],
           "asset": app["asset"], "license": app["license"]}
    if video := app.get("video"):
        # Muted, so browsers allow autoplay; the poster shows before it starts and when
        # the visitor prefers less motion (theme.js stops it then).
        visual = f"""<video class="hero-video" autoplay loop muted playsinline preload="auto"
    width="{video['width']}" height="{video['height']}" poster="/{video['poster']}"
    aria-label="{e(a['video_alt'])}">
    <source src="/{video['webm']}" type="video/webm">
    <source src="/{video['mp4']}" type="video/mp4">
  </video>"""
    else:
        visual = f'<img class="hero-picture" src="/{app["hero"]}" alt="{e(a["hero_alt"])}" width="460" height="460">'
    features = "".join(f"<li><strong>{e(h)}</strong><span>{e(d)}</span></li>" for h, d in a["features"])
    formats = "".join(
        f"<tr><th scope=\"row\">{e(k)}</th><td>{e(f)}</td><td>{e(g)}</td></tr>"
        for k, f, g in a["formats"]
    )
    shots = "".join(
        f'<img src="/{s["src"]}" alt="{e(s["alt"][lang])}" loading="lazy" width="1180" height="720">'
        for s in app["screenshots"]
    )
    # The answers are written by us in data/apps.json and may contain <code>.
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{ans}</p></details>" for q, ans in a["faq"])
    support = "".join(f'<a class="button" href="{u}">{e(n)}</a>' for n, u in SITE["support"])
    body = f"""<section class="app-hero">
  <div class="hero-head">
    <img src="/{app['icon']}" width="64" height="64" alt="">
    <h1>{e(name)}</h1>
    <p class="tagline">{e(a['tagline'])}</p>
    <p>{e(a['summary'])}</p>
    {chips(app, lang)}
  </div>
  <div class="hero-visual">{visual}</div>
  <div class="hero-actions">
    <a class="download" href="{download}">{e(t['download'].format(**fmt))}</a>
    {store_badge(app, lang)}
    <p class="small">{e(t['version'].format(**fmt))}</p>
    <p class="small"><a href="{repo}">{e(t['github'])}</a> · <a href="{repo}/releases">{e(t['all_releases'])}</a></p>
  </div>
</section>
<section><h2>{e(t['features'].format(**fmt))}</h2><ul class="features">{features}</ul></section>
<section><h2>{e(t['formats'])}</h2>
  <div class="table"><table><thead><tr><th scope="col">{e(t['kind'])}</th><th scope="col">{e(t['what'])}</th><th scope="col">{e(t['engine'])}</th></tr></thead><tbody>{formats}</tbody></table></div>
</section>
<section><h2>{e(t['screens'])}</h2><div class="shots">{shots}</div></section>
<section><h2>{e(t['faq'])}</h2>{faq}
  <p class="hash"><span>{e(t['check'].format(**fmt))}</span><code>{e(app['sha256'])}</code></p>
</section>
<section class="support"><h2>{e(t['support'])}</h2>
  <p>{e(t['support_text'].format(**fmt))}</p>
  <p><a class="button star" href="{repo}">★ {e(t['star'])}</a>{support}</p>
  <p class="small">{e(t['ideas'])} {e(t['license'].format(**fmt))}</p>
</section>"""
    data = {
        "@context": "https://schema.org", "@type": "SoftwareApplication", "name": name,
        "description": a["summary"], "url": f"{BASE}{prefix(lang)}{app['id']}/",
        "applicationCategory": app["category"], "operatingSystem": ", ".join(app["platforms"]),
        "softwareVersion": app["version"], "datePublished": app["released"],
        "downloadUrl": download, "installUrl": download, "fileSize": f"{app['size_mb']} MB",
        "image": f"{BASE}/{app['icon']}",
        **({"video": {"@type": "VideoObject", "name": f"{name} demo", "description": a["video_alt"],
                      "thumbnailUrl": f"{BASE}/{app['video']['poster']}",
                      "contentUrl": f"{BASE}/{app['video']['mp4']}",
                      "uploadDate": app["released"]}} if app.get("video") else {}),
        "screenshot": [f"{BASE}/{s['src']}" for s in app["screenshots"]],
        "license": f"{repo}/blob/main/LICENSE.md", "inLanguage": lang,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "author": {"@type": "Person", "name": SITE["author"], "url": SITE["github"]},
    }
    script = f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'
    title = f"{name} — {a['tagline']}"
    return page(lang, f"{app['id']}/", title, a["summary"], body, app["og_image"], script, app)


def not_found() -> str:
    t = SITE["text"]["en"]
    body = f'<section class="intro"><h1>{e(t["not_found"])}</h1><p>{e(t["not_found_text"])} <a href="/">{e(t["home"])}</a></p></section>'
    text = page("en", "404.html", t["not_found"], t["not_found_text"], body, SITE["og_image"],
                '<meta name="robots" content="noindex">')
    # GitHub Pages has one 404 page: its language links lead to the start pages.
    return text.replace(f'{prefix("ru")}404.html"', f'{prefix("ru")}"').replace('/404.html"', '/"')


def write(path: str, text: str) -> None:
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")


def main() -> None:
    if "--offline" not in sys.argv:
        for app in APPS:
            latest_release(app)
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    urls = []
    for lang in LANGUAGES:
        write(f"{prefix(lang)[1:]}index.html", home(lang))
        urls.append(f"{BASE}{prefix(lang)}")
        for app in APPS:
            write(f"{prefix(lang)[1:]}{app['id']}/index.html", app_page(lang, app))
            urls.append(f"{BASE}{prefix(lang)}{app['id']}/")
            if "privacy" in app["text"][lang]:
                write(f"{prefix(lang)[1:]}{app['id']}/privacy/index.html", privacy_page(lang, app))
                urls.append(f"{BASE}{prefix(lang)}{app['id']}/privacy/")
    write("404.html", not_found())
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    write(".nojekyll", "")
    print(f"{len(urls)} pages in {OUT}")


if __name__ == "__main__":
    main()
