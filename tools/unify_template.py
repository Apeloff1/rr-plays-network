#!/usr/bin/env python3
"""Use only the new website template (the published redesign homepage) on every public page.

- One stylesheet: /assets/site.css?v=2026122202. Rules from the older add-on stylesheets
  (rr-ornate.css, rr-official-news.css, rr-daily-reports.css, rr-release-countdown.css) are folded
  into site.css, so pages keep their look while loading only the new template stylesheet.
- site.js uses the new template version and no longer loads rr-ornate.css on its own.
- Every public page with the site header gets the new template banner (Next Direct bar).
- Daily report pages built with their own inline template get the new template header, banner and footer.
- The banner shows the next upcoming official Nintendo Direct from data/next-direct.json,
  in every language, and moves on by itself once a Direct has passed.
Idempotent. Run by tools/refresh_public_news.py.
"""
import glob, html, json, os, re
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
P = "/rr-plays-network"
NEW_CSS = f"{P}/assets/site.css?v=2026122202"
OLD_CSS = ["rr-ornate.css", "rr-official-news.css", "rr-daily-reports.css", "rr-release-countdown.css"]
FOLD_START = "/* rr-template-fold:start */"
FOLD_END = "/* rr-template-fold:end */"
OSLO = timezone(timedelta(hours=1))
NL = "\n"

LINK_RE = re.compile(r'[ \t]*<link[^>]*rel="stylesheet"[^>]*>\n?')
BAR_RE = re.compile(r'<div class="ea-event-bar".*?</div></div>', re.S)


def read(p):
    return open(p, encoding="utf-8").read()


def write(p, s):
    open(p, "w", encoding="utf-8").write(s)


def fold_css():
    site = read("assets/site.css")
    if FOLD_START in site:
        a = site.find(FOLD_START)
        b = site.find(FOLD_END) + len(FOLD_END)
        site = site[:a].rstrip(NL) + NL + site[b:].lstrip(NL)
    parts = []
    for name in OLD_CSS:
        p = os.path.join("assets", name)
        if os.path.exists(p):
            parts.append(f"/* from {name} */" + NL + read(p).strip() + NL)
    if parts:
        site = site.rstrip(NL) + NL + NL + FOLD_START + NL + "".join(parts) + FOLD_END + NL
    write("assets/site.css", site)
    js = read("assets/site.js")
    js2 = re.sub(r'\n  if \(!d\.querySelector\(\'link\[href\*="rr-ornate\.css"\]\'\)\) \{\n.*?\n  \}\n', NL, js, flags=re.S)
    if js2 != js:
        write("assets/site.js", js2)
    return bool(parts), js2 != js


def pages():
    for f in glob.glob("**/*.html", recursive=True):
        if not f.startswith(("templates/", ".git/")):
            yield f


def unify_links(s):
    def repl(m):
        tag = m.group(0)
        if any(name in tag for name in OLD_CSS):
            return ""
        if "assets/site.css" in tag:
            return re.sub(r'href="[^"]*assets/site\.css[^"]*"', f'href="{NEW_CSS}"', tag)
        return tag
    s = LINK_RE.sub(repl, s)
    s = re.sub(r'(assets/site\.js)\?v=\d+', r'\1?v=2026122202', s)
    s = s.replace('src="/rr-plays-network/assets/site.js"', 'src="/rr-plays-network/assets/site.js?v=2026122202"')
    return s


def collect_lang_bars():
    bars = {}
    for f in pages():
        lang = f.split("/")[0] if "/" in f else "en"
        if lang in bars or lang == "en":
            continue
        m = BAR_RE.search(read(f))
        if m:
            bars[lang] = m.group(0).strip()
    m = BAR_RE.search(read("index.html"))
    bars["en"] = m.group(0).strip() if m else None
    return bars


def pick_direct(now):
    data = json.load(open("data/next-direct.json", encoding="utf-8"))
    upcoming = []
    for d in data["directs"]:
        start = datetime.fromisoformat(d["start"])
        if start + timedelta(hours=d.get("duration_hours", 1)) > now:
            upcoming.append((start, d))
    upcoming.sort(key=lambda x: x[0])
    return upcoming[0][1] if upcoming else None


def banner_text(bar, direct):
    """Put the next Direct title and Oslo time in the banner, keeping its localized label and link."""
    if direct is None:
        text = "Next Nintendo Direct: date to be announced by Nintendo"
        stamp = ""
    else:
        start = datetime.fromisoformat(direct["start"]).astimezone(OSLO)
        text = f"{direct['title']} \u00b7 {start.strftime('%b')} {start.day}, {start.strftime('%H:%M')} CET"
        stamp = direct["start"]
    bar2 = re.sub(r'(<span class="ea-event-pill">[^<]*</span>)\s*<span>.*?</span>',
                  lambda m: m.group(1) + "<span>" + html.escape(text, quote=False) + "</span>", bar, count=1, flags=re.S)
    if stamp:
        bar2 = re.sub(r'data-ea-countdown="[^"]*"', f'data-ea-countdown="{stamp}"', bar2)
    return bar2


CACHE = {}


def site_header():
    if "h" not in CACHE:
        home = read("index.html")
        b = home.find(">", home.find("<body")) + 1
        e = home.find("</header>", b) + len("</header>")
        CACHE["h"] = home[b:e].replace(' aria-current="page"', "")
        f = home.find("<footer")
        CACHE["f"] = home[f:home.find("</footer>", f) + len("</footer>")] if f != -1 else ""
    return CACHE["h"], CACHE["f"]


def convert_standalone_reports():
    """Daily report pages built with their own inline template -> new website template."""
    changed = 0
    for f in glob.glob("daily-reports/**/index.html", recursive=True):
        s = read(f)
        if '<header class="top"' in s or "<style>" not in s:
            continue
        s = s.replace("</head>", f'<link rel="stylesheet" href="{NEW_CSS}">' + NL + "</head>", 1)
        s = re.sub(r"<style>.*?</style>\s*", "", s, count=1, flags=re.S)
        hdr, foot = site_header()
        s = re.sub(r"<body[^>]*>", lambda m: "<body>" + NL + hdr + NL + '<main id="main">', s, count=1)
        s = s.replace("</body>", "</main>" + NL + (foot + NL if foot else "") + "</body>", 1)
        if "assets/site.js" not in s:
            s = s.replace("</body>", f'<script src="{P}/assets/site.js?v=2026122202" defer></script>' + NL + "</body>", 1)
        write(f, s)
        changed += 1
    return changed


def main():
    folded, js_changed = fold_css()
    reports = convert_standalone_reports()
    direct = pick_direct(datetime.now(timezone.utc))
    lang_bars = collect_lang_bars()
    changed = added = 0
    for f in pages():
        try:
            s = read(f)
        except UnicodeDecodeError:
            continue
        if 'http-equiv="refresh"' in s or '<header class="top"' not in s:
            continue
        o = s
        s = unify_links(s)
        if 'class="ea-event-bar"' not in s:
            lang = f.split("/")[0] if "/" in f else "en"
            bar = lang_bars.get(lang) or lang_bars.get("en")
            if bar:
                m = re.search(r'<header class="top"', s)
                s = s[:m.start()] + banner_text(bar, direct) + NL + s[m.start():]
                added += 1
        m = BAR_RE.search(s)
        if m:
            s = s[:m.start()] + banner_text(m.group(0), direct) + s[m.end():]
        if s != o:
            write(f, s)
            changed += 1
    print(json.dumps(dict(folded=folded, js_changed=js_changed, reports_converted=reports, pages_changed=changed,
                          banners_added=added, direct=(direct or {}).get("title"), start=(direct or {}).get("start")), ensure_ascii=False))


if __name__ == "__main__":
    main()
