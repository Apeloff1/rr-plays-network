#!/usr/bin/env python3
"""Build the RR Plays standalone network on GitHub Pages (apeloff1.github.io).
Static franchise sub-sites from data/*.csv, news pages and the newsletter page.
News refreshes via .github/workflows/refresh-news.yml (python build.py --news-only).
Media (cards + official art pools) comes from tools/make_media.py; UI lives in assets/."""
import csv, glob, html, json, os, re, shutil, sys, hashlib
from email.utils import parsedate_to_datetime, format_datetime
from datetime import datetime, timezone
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "data") if os.path.isdir(os.path.join(HERE, "data")) else os.path.join(HERE, "..", "franchises")
OUT = HERE if os.path.isdir(os.path.join(HERE, ".github")) else os.path.join(HERE, "site")
BASE = "https://apeloff1.github.io/rr-plays-network"
HUB = "https://rr-plays.apps.grok.bot"
X = "https://x.com/RRendalsvik"
E = html.escape

FR = {
 "pokemon":    dict(name="Pokémon",     site="Pokémon Pages",     accent="#e3350d", accent2="#ffcb05", feeds=["pokemon"]),
 "donkey-kong":dict(name="Donkey Kong", site="Donkey Kong Pages", accent="#8b4513", accent2="#ffd23f", feeds=["kong-series","bananza"]),
 "mario":      dict(name="Mario",       site="Mario Pages",       accent="#e52521", accent2="#049cd8", feeds=["mario-series","kart-series","jamboree","mario-kart-world"]),
 "kirby":      dict(name="Kirby",       site="Kirby Pages",       accent="#e86aa6", accent2="#5bc0eb", feeds=["kirby"]),
 "mega-man":   dict(name="Mega Man",    site="Mega Man Pages",    accent="#1f6fd1", accent2="#7fd3ff", feeds=[]),
 "castlevania":dict(name="Castlevania", site="Castlevania Pages", accent="#5c3d7a", accent2="#d4af37", feeds=[]),
 "metroid":    dict(name="Metroid",     site="Metroid Pages",     accent="#d35400", accent2="#2ecc71", feeds=["metroid"]),
}
NEWS = {
 "pokemon":"Pokémon", "kirby":"Kirby", "metroid":"Metroid", "zelda-series":"Zelda", "switch-2-hardware":"Switch 2",
 "nintendo-direct":"Nintendo Direct", "release-calendar":"Release calendar", "retro-nso":"Retro & Nintendo Classics",
 "eshop-deals":"eShop deals", "family-gaming":"Family gaming", "kid-friendly":"Kid-friendly games", "game-music":"Game music",
}

NEG = re.compile(r"\b(lawsuit|sued|sue|controvers\w*|critic\w*|disappoint\w*|flop\w*|fail\w*|worst|terrible|boring|scandal\w*|delay\w*|cancel\w*|layoff\w*|fired|recall\w*|ban(ned)?|hack\w*|leak\w*|death|died|dies|kill\w*|rip|outrage\w*|backlash|drama|problem\w*|issue[sd]? with|broken|bug(s|gy)?|crash\w*|downgrad\w*|nerf\w*|shut(s|ting)? down|closure|lost|loss|bad|awful|poor|hate|angry|upset|complain\w*|meme stock|stock (fall|drop)|plunge\w*|drop(s|ped)?|slump\w*|debate\w*|guilt\w*|concern\w*|warn\w*|scam\w*|fake|stolen|piracy|pirat\w*|emulat\w*|tariff\w*|price (hike|increase)|rare discount)\b", re.I)
BADSRC = re.compile(r"lawsuit|flop|delay|closure|critic|review|not-quite|worst|controvers", re.I)

def slugify(s):
    s = s.lower().replace("&","and")
    s = re.sub(r"[^a-z0-9]+","-",s).strip("-")
    return s or "x"

def gox(src): return f"{HUB}/go/x?src={src}"

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)

def rfc822(dt): return format_datetime(dt)

# ---------------- franchise sub-sites ----------------
AUTO_WORDS = [(r"(?i)\bautomatically\b", "on its own"), (r"(?i)\bauto-?run(ning|ner)?\b", "one-tap running"), (r"(?i)\bauto-battle", "quick-battle"), (r"(?i)\bauto-correct\w*", "fixing"), (r"(?i)\bauto-?save\w*", "quick save"), (r"(?i)\bauto-?\b", "self-")]
def soft(v):
    for a, b in AUTO_WORDS: v = re.sub(a, b, v)
    return v

def load(fr):
    rows = list(csv.DictReader(open(os.path.join(SRC, f"{fr}.csv"), encoding="utf-8")))
    seen=set(); out=[]
    for r in rows:
        if r["slug"] in seen: continue
        seen.add(r["slug"])
        for k in r:
            if isinstance(r[k], str): r[k] = soft(r[k])
        out.append(r)
    return out

def year(r):
    for k in ("release_year_jp","release_year_na","release_year_eu"):
        if r[k].strip(): return r[k].strip()
    return ""

def clean_sources(*vals):
    urls=[]
    for v in vals:
        for u in re.findall(r"https?://[^\s\"'<>]+", v or ""):
            u=u.rstrip(".,;)")
            if BADSRC.search(u): continue
            if u not in urls: urls.append(u)
    return urls

INTROS = [
 "{t} is a {g} game from {d}, first released in {y} on {p}. It belongs to the {s} part of the {f} series.",
 "Released in {y} for {p}, {t} is a {g} adventure developed by {d}. Fans place it in the {s} branch of {f}.",
 "{t} first arrived in {y} on {p}. Developed by {d} and published by {pub}, it is a {g} entry in the {s} line of {f}.",
 "A {g} game by {d}, {t} debuted in {y} on {p} and sits within {f}'s {s} games.",
]
FACT_HEADS = ["Did you know?","Fun facts","Little details fans love","Good to know"]

def fetch(url):
    req=urllib.request.Request(url, headers={"User-Agent":"RRPlaysNewsBot/1.0 (+https://apeloff1.github.io/rr-plays-network/)"})
    return urllib.request.urlopen(req, timeout=30).read()

def parse_feed(data):
    try: root=ET.fromstring(data)
    except ET.ParseError: return []
    out=[]
    for it in root.iter("item"):
        t=(it.findtext("title") or "").strip()
        g=(it.findtext("guid") or "").strip()
        l=(it.findtext("link") or "").strip()
        d=(it.findtext("description") or "").strip()
        p=(it.findtext("pubDate") or "").strip()
        src = g if g.startswith("http") else ""
        m=re.search(r"Source:\s*(https?://\S+)", d)
        if not src and m: src=m.group(1)
        frm=re.match(r"From ([^:]+):", d)
        try: dt=parsedate_to_datetime(p)
        except Exception: dt=datetime.now(timezone.utc)
        out.append(dict(title=t, link=l, source=src or l, outlet=(frm.group(1).strip() if frm else ""), dt=dt))
    return out

MATURE = re.compile(r"aliens|warframe|duskblood|fromsoftware|resident evil|silent hill|call of duty|mortal kombat|\bdoom\b|bloodborne|elden ring|dark souls|horror|\bgore\b|shooter|fireteam|commandos|guardians of the galaxy|marvel|\bgta\b|grand theft|nsfw|18\+|mature|rated m|cyberpunk|witcher|zombie|assassin|hitman|gal guardians|servants of the dark|vampire survivors|\bwar\b|\bgun\b|bundle deal|\bgambl", re.I)
OPINION = re.compile(r"\breview|impressions|ranked|rumou?r|reportedly|allegedly|all but confirmed|\bvs\.?\b|versus|opinion|should|\bwhy\b|worth it|hands-on|preview|\bport(s)? (teased|confirmed)", re.I)

# ---------------- shared settings ----------------
P = "/rr-plays-network"                      # site root path on GitHub Pages
FOLLOW = "https://x.com/intent/follow?screen_name=RRendalsvik"
NEWSLETTER_ENDPOINT = ""                     # set to a form endpoint to show an email field in the popup
NEWSLETTER_PAGE = HUB + "/newsletter?utm_source=ghpages-popup#subscribe"
TODAY = datetime.now(timezone.utc)
ASSET_V = TODAY.strftime("%Y%m%d%H")
ACCOUNTS = [
 ("X", "https://x.com/RRendalsvik"), ("TikTok", "https://www.tiktok.com/@fenris1332"),
 ("YouTube", "https://www.youtube.com/@battlebrothers9934"), ("YouTube Kids", "https://www.youtube.com/@RRPlaysKids"),
 ("Instagram", "https://www.instagram.com/rrendalsvik.plays"), ("Threads", "https://www.threads.com/@rrendalsvik.plays"),
 ("Facebook", "https://www.facebook.com/profile.php?id=61597705705423"), ("Pinterest", "https://www.pinterest.com/raymondrendalsvik"),
 ("Reddit", "https://www.reddit.com/user/RRendalsvik"), ("Twitch", "https://www.twitch.tv/rrendalsvik"), ("Kick", "https://kick.com/rrendalsvik"),
 ("Bluesky", "https://bsky.app/profile/rrendalsvik.bsky.social"), ("Mastodon", "https://mastodon.social/@rrendalsvik"),
 ("Discord", "https://discord.gg/n2mPDVCrST"),
]
BLOGS = [("RR Plays hub", HUB), ("Blogger", "https://battlebrothersstreams.blogspot.com/"), ("WordPress", "https://rrplaysguides.wordpress.com"),
 ("Tumblr", "https://www.tumblr.com/rrendalsvik"), ("Hashnode", "https://rrplays.hashnode.dev")]
SAMEAS = [u for _, u in ACCOUNTS] + [u for _, u in BLOGS]
FRPOOL = {"pokemon": ["pokemon", "switch2"], "mario": ["mario", "switch2"], "donkey-kong": ["donkey-kong", "switch2"], "kirby": ["kirby", "switch2"],
          "mega-man": ["retro", "switch2"], "castlevania": ["retro", "switch2"], "metroid": ["retro", "switch2"]}
NEWSPOOL = {"pokemon": "pokemon", "kirby": "kirby", "metroid": "retro", "zelda-series": "zelda", "switch-2-hardware": "switch2", "nintendo-direct": "switch2",
            "release-calendar": "switch2", "retro-nso": "retro", "eshop-deals": "switch2", "family-gaming": "family", "kid-friendly": "family", "game-music": "music"}
NEWS_ABOUT = {
 "pokemon": "new Pokémon games, Pokémon Legends: Z-A, Pokopia and events", "kirby": "Kirby games, Kirby Air Riders and Dream Land updates",
 "metroid": "Samus Aran, Metroid Prime 4 and classic Metroid", "zelda-series": "The Legend of Zelda games, Hyrule and Link's adventures",
 "switch-2-hardware": "Nintendo Switch 2 console features, Joy-Con 2 and GameChat", "nintendo-direct": "Nintendo Direct showcases and announcements",
 "release-calendar": "upcoming Nintendo Switch 2 and Switch release dates", "retro-nso": "Nintendo Switch Online classics and GameCube games",
 "eshop-deals": "Nintendo eShop sales and great-value picks", "family-gaming": "family-friendly Nintendo games to play together",
 "kid-friendly": "all-ages Nintendo games for kids", "game-music": "Nintendo game music, soundtracks and Nintendo Music",
}
SEEN_IMG = {}   # page url -> list of image dicts (for the image sitemap)
REGISTRY = []   # search index entries
PAGES = {}      # section -> list of (url, lastmod, images)

def _media():
    p = os.path.join(HERE, "media", "media.json")
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return {"pools": {}}
MEDIA = _media()

def h8(s): return int(hashlib.md5(s.encode("utf-8")).hexdigest()[:8], 16)

def card(rel, alt, cap=None):
    if not os.path.exists(os.path.join(HERE, rel)): return None
    return dict(src=f"{P}/{rel}", abs=f"{BASE}/{rel}", alt=alt, w=1200, h=630, cap=cap or alt)

def pool_pick(keys, seed, n, used=()):
    out = []; seen = set(used)
    for key in keys:
        lst = MEDIA.get("pools", {}).get(key, [])
        if not lst: continue
        start = h8(seed + key) % len(lst)
        for i in range(len(lst)):
            x = lst[(start + i * 7) % len(lst)] if len(lst) % 7 else lst[(start + i) % len(lst)]
            if x["f"] in seen: continue
            seen.add(x["f"])
            out.append(dict(src=f"{P}/{x['f']}", abs=f"{BASE}/{x['f']}", alt=x["alt"], w=x["w"], h=x["h"], cap=x["alt"].replace(" (official Nintendo artwork)", "") + " · © Nintendo"))
            if len(out) >= n: return out
            break
    # second pass if still short
    for key in keys:
        for x in MEDIA.get("pools", {}).get(key, []):
            if len(out) >= n: return out
            if x["f"] in seen: continue
            seen.add(x["f"])
            out.append(dict(src=f"{P}/{x['f']}", abs=f"{BASE}/{x['f']}", alt=x["alt"], w=x["w"], h=x["h"], cap=x["alt"].replace(" (official Nintendo artwork)", "") + " · © Nintendo"))
    return out

def gallery(imgs, label):
    imgs = [i for i in imgs if i]
    seen = set(); uniq = []
    for i in imgs:
        if i["src"] in seen: continue
        seen.add(i["src"]); uniq.append(i)
    if not uniq: return ""
    sl = []
    for n, i in enumerate(uniq):
        load = 'loading="eager" fetchpriority="high"' if n == 0 else 'loading="lazy"'
        sl.append(f'<figure class="g-slide"><img src="{E(i["src"])}" alt="{E(i["alt"])}" width="{i["w"]}" height="{i["h"]}" {load} decoding="async"><figcaption>{E(i["cap"])}</figcaption></figure>')
    nav = f'<div class="g-nav"><span class="g-count" aria-live="polite">1 / {len(uniq)}</span><button class="g-btn g-prev" type="button" aria-label="Previous image">‹</button><button class="g-btn g-next" type="button" aria-label="Next image">›</button></div>' if len(uniq) > 1 else ""
    return f'<section class="gallery" aria-label="{E(label)}"><div class="g-track" tabindex="0" role="group" aria-label="{E(label)}, use arrow keys">' + "".join(sl) + "</div>" + nav + "</section>"

def blurb(tag, variants, cls="blurb", extra=""):
    vs = []
    for v in variants:
        v = re.sub(r"\s+", " ", (v or "")).strip()
        if v and v not in vs: vs.append(v)
    if not vs: return ""
    alt = f" data-alt='{E(json.dumps(vs[1:4], ensure_ascii=False), quote=True)}'" if len(vs) > 1 else ""
    return f'<{tag} class="{cls}"{alt}{extra}>{E(vs[0])}</{tag}>'

def tile(href, title, kicker, variants, n="", fr=None, big=False, img=None):
    attrs = f' data-fr="{fr}"' if fr else ""
    style = f' style="--fa:{FR[fr]["accent"]}"' if fr in FR else ""
    cls = "tile sel" + (" big" if big else "") + (" has-img" if img else "")
    inner = (f'<span class="k">{E(kicker)}</span>' if kicker else "") + f"<b>{E(title)}</b>" + blurb("span", variants) + (f'<span class="n">{E(n)}</span>' if n else "")
    if img:
        inner = f'<img src="{E(img["src"])}" alt="" width="1200" height="630" loading="lazy" decoding="async"><span class="tb">{inner}</span>'
    return f'<a class="{cls}" href="{E(href)}"{attrs}{style}>{inner}</a>'

def follow_box(lines):
    v = lines
    return (f'<aside class="follow reveal" aria-label="Follow Ray on X"><p><strong>Follow Ray on X</strong>'
            + blurb("span", v, cls="blurb") + f'</p><a class="cta" href="{FOLLOW}" rel="noopener" target="_blank">Follow @RRendalsvik <span>on X</span> →</a></aside>')

def share_row(url, text):
    from urllib.parse import quote
    u = quote(url, safe=""); t = quote(text, safe="")
    return ('<div class="share" aria-label="Share this page"><span class="lbl">Share</span>'
            f'<a class="chip sel" href="https://x.com/intent/post?text={t}&amp;url={u}&amp;via=RRendalsvik" target="_blank" rel="noopener">X</a>'
            f'<a class="chip sel" href="https://bsky.app/intent/compose?text={t}%20{u}" target="_blank" rel="noopener">Bluesky</a>'
            f'<a class="chip sel" href="https://www.reddit.com/submit?url={u}&amp;title={t}" target="_blank" rel="noopener">Reddit</a>'
            f'<a class="chip sel" href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener">Facebook</a>'
            '<button class="chip sel" type="button" data-share="copy">Copy link</button><button class="chip sel" type="button" data-share="native">More…</button></div>')

def crumbs_html(crumbs):
    li = []
    for i, (name, url) in enumerate(crumbs):
        if i == len(crumbs) - 1: li.append(f'<li aria-current="page">{E(name)}</li>')
        else: li.append(f'<li><a href="{E(url)}">{E(name)}</a></li>')
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(li) + "</ol></nav>"

def ld_base(crumbs):
    person = {"@type": "Person", "@id": f"{BASE}/#ray", "name": "Ray", "alternateName": "RRendalsvik", "url": "https://x.com/RRendalsvik",
              "description": "Nintendo streamer and creator of the RR Plays fan network.", "sameAs": SAMEAS}
    org = {"@type": "Organization", "@id": f"{BASE}/#org", "name": "RR Plays", "url": HUB, "logo": f"{BASE}/media/cards/home.webp", "founder": {"@id": f"{BASE}/#ray"}, "sameAs": SAMEAS}
    site = {"@type": "WebSite", "@id": f"{BASE}/#website", "url": f"{BASE}/", "name": "RR Plays Network", "inLanguage": "en",
            "description": "All-ages Nintendo fan guides, game facts and friendly news by Ray.", "publisher": {"@id": f"{BASE}/#org"},
            "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": f"{BASE}/?q={{search_term_string}}"}, "query-input": "required name=search_term_string"}}
    bc = {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": (u if u.startswith("http") else BASE + u[len(P):])} for i, (n, u) in enumerate(crumbs)]}
    return [site, org, person, bc]

def ld_script(graph):
    s = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{s}</script>'

ICON_SUN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
ICON_SND = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14"/></svg>'
ICON_SRCH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'

BOOT = ("(function(){var h=document.documentElement;try{var t=localStorage.getItem('rr-theme');"
        "if(!t)t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';h.dataset.theme=t}catch(e){h.dataset.theme='light'}"
        "h.classList.add('js')})();")

def page(title, desc, canonical, body, crumbs, og_img=None, kind="website", graph=None, section="", feed=None, feed_title=None, article=False, subnav="", images=None, lastmod=None, index=True):
    og = og_img or card("media/cards/home.webp", "RR Plays Network by Ray")
    graph = ld_base(crumbs) + (graph or [])
    nav_items = [("Home", f"{P}/", "home"), ("Series", f"{P}/#series", "series"), ("News", f"{P}/news/", "news"), ("Newsletter", f"{P}/newsletter/", "newsletter")]
    nav = "".join(f'<a href="{u}"' + (' aria-current="page"' if section == k else "") + f">{n}</a>" for n, u, k in nav_items)
    feedlink = f'<link rel="alternate" type="application/rss+xml" title="{E(feed_title or title)}" href="{feed}">' if feed else ""
    robots = "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1" if index else "noindex,follow"
    accounts = "".join(f'<li><a href="{u}" rel="me noopener" target="_blank">{E(n)}</a></li>' for n, u in ACCOUNTS)
    blogs = "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{E(n)}</a></li>' for n, u in BLOGS)
    series = "".join(f'<li><a href="{P}/{fr}/">{E(m["site"])}</a></li>' for fr, m in FR.items())
    cfg = json.dumps({"nlEndpoint": NEWSLETTER_ENDPOINT, "nlPage": NEWSLETTER_PAGE, "nlFeed": f"{P}/newsletter/feed.xml"})
    if images is not None: SEEN_IMG[canonical] = images
    return f"""<!doctype html>
<html lang="en" data-root="{P}" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<script>{BOOT}</script>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="en" href="{canonical}"><link rel="alternate" hreflang="x-default" href="{canonical}">
<meta name="robots" content="{robots}">
<meta name="author" content="Ray">
<meta name="theme-color" content="#e0242b" media="(prefers-color-scheme: light)"><meta name="theme-color" content="#120a0c" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<meta property="og:site_name" content="RR Plays Network"><meta property="og:locale" content="en_US">
<meta property="og:type" content="{kind}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og['abs']}"><meta property="og:image:width" content="{og['w']}"><meta property="og:image:height" content="{og['h']}"><meta property="og:image:alt" content="{E(og['alt'])}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@RRendalsvik"><meta name="twitter:creator" content="@RRendalsvik">
<meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{og['abs']}"><meta name="twitter:image:alt" content="{E(og['alt'])}">
{f'<meta property="article:author" content="https://x.com/RRendalsvik"><meta property="article:modified_time" content="{lastmod or TODAY.isoformat()}">' if kind == "article" else ""}
<link rel="preload" href="{P}/assets/fonts/anton.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{P}/assets/site.css?v={ASSET_V}">
<link rel="icon" href="{P}/assets/icon.svg" type="image/svg+xml">
<link rel="me" href="https://x.com/RRendalsvik"><link rel="me" href="https://mastodon.social/@rrendalsvik">
{feedlink}
<script>window.RR={cfg}</script>
<script src="{P}/assets/site.js?v={ASSET_V}" defer></script>
{ld_script(graph)}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{'<div class="progress" aria-hidden="true"><span></span></div>' if article else ''}
<header class="top"><div class="wrap">
<a class="brand" href="{P}/" aria-label="RR Plays Network home"><span class="brand-mark" aria-hidden="true">RR</span><span class="bt">RR Plays</span></a>
<nav class="mainnav" aria-label="Main">{nav}</nav>
<div class="tools">
<button class="ibtn sbtn" type="button" data-search aria-label="Search the site">{ICON_SRCH}<span class="t">Search</span><span class="kbd" data-k>Ctrl K</span></button>
<button class="ibtn" type="button" data-theme-toggle aria-label="Switch day or night mode">{ICON_SUN}</button>
<button class="ibtn" type="button" data-sfx-toggle aria-pressed="false" aria-label="Turn select sound on">{ICON_SND}</button>
<a class="pill" href="{FOLLOW}" rel="noopener" target="_blank" aria-label="Follow Ray on X">𝕏 <span class="t">Follow Ray</span></a>
</div></div></header>
<main id="main" class="wrap">
{crumbs_html(crumbs) if len(crumbs) > 1 else ''}
{subnav}
{body}
</main>
<footer class="foot"><div class="wrap">
<div class="cols">
<div><h3>RR Plays Network</h3><p>Friendly, all-ages Nintendo guides, game facts and happy news, made by Ray. Unofficial fan site, not affiliated with Nintendo or its partners. Game names and artwork belong to their owners.</p><p><a href="{gox('gh-footer')}" rel="noopener">Ray on X</a> · <a href="{P}/opml.xml">All feeds (OPML)</a> · <a href="{P}/sitemap.xml">Sitemap</a></p></div>
<div><h3>Series sites</h3><ul>{series}</ul></div>
<div><h3>Find Ray everywhere</h3><ul>{accounts}</ul></div>
<div><h3>Blogs and hub</h3><ul>{blogs}</ul></div>
</div></div></footer>
<button class="totop" type="button" aria-label="Back to top">↑</button>
</body></html>"""


# ---------------- helpers for text ----------------
def clip(s, n=155):
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) <= n: return s
    return s[:n].rsplit(" ", 1)[0].rstrip(",;:·-") + "…"

def read_time(html_text):
    words = len(re.sub(r"<[^>]+>", " ", html_text).split())
    return max(1, round(words / 220))

def rel_url(abs_url): return P + abs_url[len(BASE):]

def reg(t, u, s, k="", p=0): REGISTRY.append(dict(t=t, u=rel_url(u) if u.startswith(BASE) else u, s=s, k=k, p=p))

def addpage(section, url, images, lastmod=None):
    PAGES.setdefault(section, []).append((url, (lastmod or TODAY).strftime("%Y-%m-%d"), images or []))

def follow_lines(topic):
    return [f"Live Nintendo streams, {topic} tips and happy news, straight from Ray.",
            f"Ray streams Nintendo Switch 2 games live. Say hi and talk {topic}!",
            f"Daily {topic} fun, polls and stream alerts on Ray's X.",
            f"Join the friendly RR Plays crew for {topic} chats and live play."]

def game_tile(x, fr, kicker=None):
    y = year(x); t = x["title"]; s = x["subseries"]
    v1 = " ".join(p for p in [y, x["platforms_original"], (x["genre"] or "").lower() or "game", ("by " + x["developer"]) if x["developer"] else ""] if p)
    return tile(f"{P}/{fr}/{x['slug']}/", t, kicker if kicker is not None else s, [v1, f"A {s} favourite" + (f" from {y}" if y else ""), f"Fun facts and release dates for {t}", f"Where to play {t} today"], fr=fr)

# ---------------- franchise sub-sites ----------------
def game_page(fr, meta, r, groups, idx):
    t = r["title"]; f = meta["name"]; y = year(r); s = r["subseries"]
    p = r["platforms_original"] or "its original platform"; g = (r["genre"] or "Nintendo").lower(); d = r["developer"] or "its developer"; pub = r["publisher"] or d
    yy = y or "its debut year"
    base = f"{BASE}/{fr}/"; canon = f"{base}{r['slug']}/"
    v1 = (f"{t} is a {y + ' ' if y else ''}{g} game for {p}, made by {d}" + (f" and published by {pub}" if pub != d else "") +
          f". Explore {f} facts, release dates and how to play {t} on Nintendo Switch and Switch 2 today.")
    alts = [INTROS[(idx + k) % len(INTROS)].format(t=t, g=g, d=d, pub=pub, y=yy, p=p, s=s, f=f) for k in (1, 2, 3)]
    alts[1] += " It is a lovely pick for players of every age."
    alts[2] += f" Ray's notes below cover the fun details."
    facts = []
    for k in ("fun_fact_1", "fun_fact_2", "fun_fact_3"):
        v = (r[k] or "").strip()
        if v and v not in facts and not NEG.search(v): facts.append(v)
    rows = [("Franchise", f), ("Series", s), ("Original platform", r["platforms_original"]), ("Japan", r["release_year_jp"]), ("North America", r["release_year_na"]),
            ("Europe", r["release_year_eu"]), ("Developer", r["developer"]), ("Publisher", r["publisher"]), ("Genre", r["genre"])]
    tbl = "".join(f"<tr><th scope='row'>{E(a)}</th><td>{E(b)}</td></tr>" for a, b in rows if (b or "").strip())
    sw = (r["switch_availability"] or "").strip()
    srcs = clean_sources(r["wikipedia_url"], r["fun_fact_1_sources"], r["fun_fact_2_sources"], r["fun_fact_3_sources"])
    c1 = card(f"media/cards/{fr}/{r['slug']}-1.webp", f"Title card for {t}: {f}, {s}" + (f", {y}" if y else "") + f", {r['platforms_original']}", f"{t} · RR Plays title card")
    c2 = card(f"media/cards/{fr}/{r['slug']}-2.webp", (f"Fun fact card about {t}: " + facts[0]) if facts else f"At-a-glance card for {t}", f"{'Did you know?' if facts else 'At a glance'} · {t}")
    ph = pool_pick(FRPOOL[fr], r["slug"], 1)
    imgs = [i for i in [c1, c2] + ph if i]
    sibs = [x for x in groups[s] if x["slug"] != r["slug"]]
    order = groups[s]; pos = [x["slug"] for x in order].index(r["slug"])
    prv = order[pos - 1] if pos > 0 else None; nxt = order[pos + 1] if pos + 1 < len(order) else None
    others = [x for ss, lst in groups.items() if ss != s for x in lst]
    rel = []
    if others:
        st = h8(r["slug"]) % len(others)
        for k in range(len(others)):
            x = others[(st + k * 11) % len(others)]
            if x not in rel: rel.append(x)
            if len(rel) >= 3: break
    faq = [(f"When was {t} released?", f"{t} first released in {yy} on {p}." + "".join(f" {lab}: {r[k]}." for lab, k in (("Japan", "release_year_jp"), ("North America", "release_year_na"), ("Europe", "release_year_eu")) if re.fullmatch(r"\d{4}", (r[k] or "").strip()))),
           (f"Who made {t}?", f"{t} was developed by {d}" + (f" and published by {pub}." if pub != d else ".")),
           (f"What kind of game is {t}?", f"{t} is a {g} game in the {s} line of the {f} series.")]
    if sw: faq.append((f"Can I play {t} on Nintendo Switch or Switch 2?", sw))
    parts = [f"<h1>{E(t)}</h1>",
             '<p class="byline"><span>By <a href="' + gox(f"gh-{fr}-byline") + '" rel="noopener">Ray</a></span><span>Updated <time datetime="' + TODAY.strftime("%Y-%m-%d") + '">' + TODAY.strftime("%d %b %Y") + "</time></span><span>{RT} min read</span></p>",
             blurb("p", [v1] + alts, cls="lead blurb"),
             gallery(imgs, f"{t} pictures"),
             f"<section class='reveal'><h2>{E(t)} at a glance</h2><table class='glance'>{tbl}</table></section>"]
    if facts:
        parts.append(f"<section class='reveal'><h2>{FACT_HEADS[idx % len(FACT_HEADS)]}</h2><ul class='facts'>" + "".join(f"<li>{E(x)}</li>" for x in facts) + "</ul></section>")
    parts.append(follow_box(follow_lines(f)))
    if sw:
        parts.append(f"<section class='reveal'><h2>Playing {E(t)} on Nintendo Switch</h2><p>{E(sw)}</p></section>")
    parts.append("<section class='reveal'><h2>Questions fans ask</h2>" + "".join(f"<details class='faq'><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in faq) + "</section>")
    parts.append(share_row(canon, f"{t}: facts, release dates and where to play"))
    if sibs:
        parts.append(f"<section class='reveal'><h2>More from {E(s)}</h2><div class='grid'>" + "".join(game_tile(x, fr) for x in sibs[:8]) + "</div></section>")
    if rel:
        parts.append(f"<section class='reveal'><h2>You might also like</h2><div class='grid'>" + "".join(game_tile(x, fr) for x in rel) + "</div></section>")
    pn = ""
    if prv: pn += f"<a class='sel prev' href='{P}/{fr}/{prv['slug']}/'><small>← Previous in {E(s)}</small>{E(prv['title'])}</a>"
    else: pn += "<span></span>"
    if nxt: pn += f"<a class='sel next' href='{P}/{fr}/{nxt['slug']}/'><small>Next in {E(s)} →</small>{E(nxt['title'])}</a>"
    parts.append(f"<nav class='pn' aria-label='Series navigation'>{pn}</nav>")
    hub_url = HUB + r["site_path"]
    parts.append(f"<section class='reveal'><h2>Keep exploring</h2><p>Read the full guide on the hub: <a href='{hub_url}?utm_source=ghpages-{fr}'>{E(t)} on RR Plays</a>. See every game in <a href='{P}/{fr}/{slugify(s)}/'>{E(s)}</a> or the whole <a href='{P}/{fr}/'>{E(meta['site'])}</a> guide" + (f", and catch the latest <a href='{P}/{fr}/news/'>{E(f)} news</a>." if meta["feeds"] else ".") + "</p></section>")
    if srcs:
        parts.append("<section class='sources'><h2>Sources</h2><ul>" + "".join(f"<li><a href='{E(u)}' rel='nofollow noopener'>{E(re.sub(r'^https?://(www\\.)?','',u).split('/')[0])}</a></li>" for u in srcs[:6]) + "</ul></section>")
    body = "\n".join(parts)
    body = body.replace("{RT}", str(read_time(body)))
    title = f"{t}" + (f" ({y})" if y else "") + f" · {f} Game Facts, Release Dates & Switch Guide | RR Plays"
    desc = clip(v1)
    crumbs = [("Home", f"{P}/"), (meta["site"], f"{P}/{fr}/"), (s, f"{P}/{fr}/{slugify(s)}/"), (t, f"{P}/{fr}/{r['slug']}/")]
    vg = {"@type": "VideoGame", "@id": canon + "#game", "name": t, "url": canon, "description": v1, "genre": r["genre"] or None,
          "gamePlatform": [x.strip() for x in re.split(r"[,/;]", r["platforms_original"]) if x.strip()] or None,
          "author": {"@type": "Organization", "name": d} if r["developer"] else None, "publisher": {"@type": "Organization", "name": pub} if r["publisher"] else None,
          "datePublished": y or None, "image": [i["abs"] for i in imgs] or None, "isPartOf": {"@type": "VideoGameSeries", "name": f}, "sameAs": r["wikipedia_url"] or None}
    vg = {k: v for k, v in vg.items() if v}
    art = {"@type": "Article", "headline": f"{t}: facts, release dates and where to play", "about": {"@id": canon + "#game"}, "author": {"@id": f"{BASE}/#ray"},
           "publisher": {"@id": f"{BASE}/#org"}, "dateModified": TODAY.isoformat(), "mainEntityOfPage": canon, "image": [i["abs"] for i in imgs], "inLanguage": "en"}
    fq = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    html_out = page(title, desc, canon, body, crumbs, og_img=c1, kind="article", graph=[vg, art, fq], section="series", feed=f"{P}/{fr}/feed.xml", feed_title=meta["site"], article=True, images=imgs)
    reg(t, canon, f"{f} · {s}" + (f" · {y}" if y else ""), r["platforms_original"])
    addpage(fr, canon, imgs)
    return html_out, v1, imgs

def build_franchise(fr, manifest):
    meta = FR[fr]; rows = load(fr); f = meta["name"]
    root = os.path.join(OUT, fr); base = f"{BASE}/{fr}/"
    groups = {}
    for r in rows: groups.setdefault(r["subseries"], []).append(r)
    for s in groups: groups[s].sort(key=lambda x: (year(x) or "9999", x["title"]))
    items = []
    for i, r in enumerate(rows):
        html_out, intro, imgs = game_page(fr, meta, r, groups, i)
        write(os.path.join(root, r["slug"], "index.html"), html_out)
        canon = f"{base}{r['slug']}/"
        items.append(dict(title=f"{r['title']}: {f} facts and where to play", link=canon, date=rfc822(TODAY), desc=intro, img=imgs[0]["abs"] if imgs else None))
        manifest.append(dict(site=base, page=canon, title=r["title"], src=f"gh-{fr}-{r['slug']}"[:90]))
    subnav = "<nav class='subnav' aria-label='" + E(meta["site"]) + " sections'>" + f"<a class='chip' href='{P}/{fr}/'>All {E(f)}</a>" + "".join(f"<a class='chip' href='{P}/{fr}/{slugify(s)}/'>{E(s)}</a>" for s in groups) + (f"<a class='chip' href='{P}/{fr}/news/'>{E(f)} news</a>" if meta["feeds"] else "") + f"<a class='chip' href='{P}/{fr}/feed.xml'>RSS</a></nav>"
    for s, gs in groups.items():
        sl = slugify(s); canon = f"{base}{sl}/"
        first, last = gs[0], gs[-1]
        span = f"{year(first)}–{year(last)}" if year(first) and year(last) and year(first) != year(last) else (year(first) or "")
        v = [f"All {len(gs)} {s} games from the {f} series in release order" + (f" ({span})" if span else "") + f", from {first['title']} to {last['title']}, with facts, release dates and Nintendo Switch tips.",
             f"Every {s} adventure in one friendly list, ready for your next play session.",
             f"Pick a {s} game below to see when it came out, who made it and how to play it today.",
             f"{s} is one of the best-loved corners of {f}. Here is the whole line-up, oldest first."]
        sc = card(f"media/cards/{fr}/series-{sl}.webp", f"{s}: {len(gs)} {f} games", f"{s} · RR Plays")
        imgs = [sc] + pool_pick(FRPOOL[fr], "series" + sl, 2)
        imgs = [i for i in imgs if i]
        body = (f"<h1>{E(s)} <span class='accent'>games</span></h1>" + blurb("p", v, cls="lead blurb") + gallery(imgs, f"{s} pictures") +
                f"<section class='reveal'><h2>All {len(gs)} games</h2><div class='grid'>" + "".join(game_tile(x, fr, kicker=year(x) or s) for x in gs) + "</div></section>" + follow_box(follow_lines(s)) +
                f"<section class='reveal'><h2>Other {E(f)} series</h2><div class='grid'>" + "".join(tile(f"{P}/{fr}/{slugify(o)}/", o, f, [f"{len(groups[o])} {o} games with facts and Switch tips", f"Explore the {o} line", f"Every {o} release in order", f"Your next {o} favourite is here"], n=f"{len(groups[o])} games", fr=fr) for o in groups if o != s) + "</div></section>")
        title = f"{s} Games: All {len(gs)} {f} Games in Order | RR Plays"
        crumbs = [("Home", f"{P}/"), (meta["site"], f"{P}/{fr}/"), (s, f"{P}/{fr}/{sl}/")]
        il = {"@type": "CollectionPage", "name": f"{s} games", "url": canon, "mainEntity": {"@type": "ItemList", "numberOfItems": len(gs), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{base}{x['slug']}/", "name": x["title"]} for i, x in enumerate(gs)]}}
        write(os.path.join(root, sl, "index.html"), page(title, clip(v[0]), canon, body, crumbs, og_img=sc, graph=[il], section="series", feed=f"{P}/{fr}/feed.xml", feed_title=meta["site"], subnav=subnav, images=imgs))
        reg(f"{s} games", canon, f"{f} series · {len(gs)} games", "", 1); addpage(fr, canon, imgs)
    # franchise home
    ic = card(f"media/cards/{fr}/index.webp", f"{meta['site']}: {len(rows)} {f} games", f"{meta['site']} · RR Plays")
    imgs = [i for i in [ic] + pool_pick(FRPOOL[fr], "index" + fr, 3) if i]
    v = [f"The friendly, all-ages {f} games guide: {len(rows)} {f} games across {len(groups)} series lines, with release dates, fun facts and how to play them on Nintendo Switch and Switch 2.",
         f"Everything {f} in one cheerful place, from the very first game to the newest adventure.",
         f"Choose a {f} series below and find your next favourite game in seconds.",
         f"Ray's {f} corner of the RR Plays Network: facts, history and play tips for every game."]
    starters = [gs[0] for gs in groups.values()][:8]
    body = (f"<h1>{E(meta['site'])}</h1>" + blurb("p", v, cls="lead blurb") + gallery(imgs, f"{f} pictures") +
            f"<section class='reveal' id='lines'><h2>{E(f)} series</h2><div class='grid'>" + "".join(tile(f"{P}/{fr}/{slugify(s)}/", s, f, [f"{len(gs)} {s} games with facts and release dates", f"Start with {gs[0]['title']}", f"From {gs[0]['title']} to {gs[-1]['title']}", f"Every {s} game, oldest first"], n=f"{len(gs)} games", fr=fr, big=True) for s, gs in groups.items()) + "</div></section>" +
            f"<section class='reveal'><h2>Where it all began</h2><div class='grid'>" + "".join(game_tile(x, fr) for x in starters) + "</div></section>")
    if meta["feeds"]:
        body += f"<section class='reveal'><h2>{E(f)} news</h2><div class='grid'>" + tile(f"{P}/{fr}/news/", f"{f} News", "Updated daily", [f"Fresh, friendly {f} headlines from trusted outlets, gathered by Ray", f"Today's happiest {f} stories", f"Catch up on {f} in a minute", f"{f} news with an RSS feed"], fr=fr, big=True) + "</div></section>"
    body += follow_box(follow_lines(f)) + f"<p>More guides, news and tools live on the hub: <a href='{HUB}/en/franchises/{fr}?utm_source=ghpages-{fr}'>{E(f)} on RR Plays</a>.</p>"
    title = f"{f} Games Guide: Every {f} Game, Series & Nintendo Switch Tips | RR Plays"
    crumbs = [("Home", f"{P}/"), (meta["site"], f"{P}/{fr}/")]
    cp = {"@type": "CollectionPage", "name": meta["site"], "url": base, "about": {"@type": "VideoGameSeries", "name": f}, "hasPart": [{"@type": "CollectionPage", "name": s, "url": f"{base}{slugify(s)}/"} for s in groups]}
    write(os.path.join(root, "index.html"), page(title, clip(v[0]), base, body, crumbs, og_img=ic, graph=[cp], section="series", feed=f"{P}/{fr}/feed.xml", feed_title=meta["site"], subnav=subnav, images=imgs))
    reg(meta["site"], base, f"{f} guide · {len(rows)} games", "", 2); addpage(fr, base, imgs)
    write(os.path.join(root, "feed.xml"), rss(meta["site"], base, f"{f} game guides from {meta['site']} by Ray. Follow @RRendalsvik on X for streams.", items, base + "feed.xml"))
    return groups

# ---------------- news outlets ----------------
AUTO = re.compile(r"\bauto|raymond rendalsvik", re.I)
def ok_item(it):
    return it["title"] and not NEG.search(it["title"]) and not MATURE.search(it["title"]) and not OPINION.search(it["title"]) and not AUTO.search(it["title"]) and "dagonay" not in (it["title"] + it["source"]).lower()

def news_intro(n, about):
    return [f"The latest {n} news for Nintendo fans: {about}. Fresh headlines from trusted outlets, gathered through the day by Ray on the RR Plays News Desk.",
            f"Happy {n} headlines in one tidy place, each linking straight to its original source.",
            f"Catch up on {about} with a quick, friendly scroll.",
            f"Your {n} front page: short, sweet and refreshed several times a day."]

def build_news(slug, title, feeds, src, accent="#e0242b", accent2="#2a6df4", path=None, archive=None, name=None, pool="switch2", fr=None):
    items = []; seen = set()
    for f in feeds:
        try: got = parse_feed(fetch(f"{HUB}/en/news/{f}/feed.xml"))
        except Exception as ex: print("feed fail", f, ex, file=sys.stderr); got = []
        for it in got:
            key = re.sub(r"\W+", "", it["title"].lower())
            if key in seen or not ok_item(it): continue
            seen.add(key); items.append(it)
    if archive is not None:
        for it in archive.get(slug, []):
            key = re.sub(r"\W+", "", it["title"].lower())
            if key not in seen and ok_item(it):
                seen.add(key); it = dict(it); it["dt"] = datetime.fromisoformat(it["dt"]); items.append(it)
        archive[slug] = [dict(title=i["title"], link=i["link"], source=i["source"], outlet=i["outlet"], dt=i["dt"].isoformat()) for i in items][:300]
    items.sort(key=lambda i: i["dt"], reverse=True)
    items = items[:120]
    rel = path or f"news/{slug}"
    base = f"{BASE}/{rel}/"
    n = name or title
    about = NEWS_ABOUT.get(slug, f"{n} games and updates")
    cardrel = f"media/cards/{fr}/news.webp" if fr else f"media/cards/news/{slug}.webp"
    nc = card(cardrel, f"{n} news from the RR Plays Newsstand", f"{n} News · RR Plays")
    imgs = [i for i in [nc] + pool_pick([pool, "switch2"], "news" + rel, 2) if i]
    byday = {}
    for it in items: byday.setdefault(it["dt"].strftime("%A, %d %B %Y"), []).append(it)
    body = [f"<h1>{E(n)} <span class='accent'>News</span></h1>", blurb("p", news_intro(n, about), cls="lead blurb"), gallery(imgs, f"{n} news pictures")]
    if not items: body.append(f"<p>Fresh headlines are on their way. Meanwhile, the latest stories are on the <a href='{HUB}/en/news'>RR Plays News Desk</a>.</p>")
    for day, lst in byday.items():
        body.append(f"<section class='news-day reveal'><h2>{E(day)}</h2><ul class='news-list'>")
        for it in lst:
            o = f"<span class='o'>{E(it['outlet'])} · opens the original story</span>" if it["outlet"] else "<span class='o'>Opens the original story</span>"
            body.append(f"<li><a class='news-item sel' href='{E(it['source'])}' rel='noopener nofollow' target='_blank'><b>{E(it['title'])}</b>{o}</a></li>")
        body.append("</ul></section>")
    body.append(follow_box(follow_lines(n)))
    body.append(f"<p>Read full stories and guides on <a href='{HUB}/en/news?utm_source=ghpages-news'>RR Plays</a>. Subscribe with any reader: <a href='{P}/{rel}/feed.xml'>{E(n)} RSS</a>. Browse <a href='{P}/news/'>all news topics</a> or get the weekly <a href='{P}/newsletter/'>Switch 2 Sunday newsletter</a>.</p>")
    if fr:
        crumbs = [("Home", f"{P}/"), (FR[fr]["site"], f"{P}/{fr}/"), (f"{n} News", f"{P}/{rel}/")]
    else:
        crumbs = [("Home", f"{P}/"), ("News", f"{P}/news/"), (f"{n} News", f"{P}/{rel}/")]
    subnav = "<nav class='subnav' aria-label='News topics'>" + f"<a class='chip' href='{P}/news/'>All topics</a>" + "".join(f"<a class='chip' href='{P}/news/{s}/'>{E(nm)}</a>" for s, nm in NEWS.items()) + "</nav>"
    il = {"@type": "CollectionPage", "name": f"{n} News", "url": base, "dateModified": (items[0]["dt"] if items else TODAY).isoformat(),
          "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": it["source"], "name": it["title"]} for i, it in enumerate(items[:20])]}}
    lm = items[0]["dt"] if items else TODAY
    d = os.path.join(OUT, rel)
    write(os.path.join(d, "index.html"), page(f"{n} News Today: Latest Nintendo {n} Headlines | RR Plays", clip(news_intro(n, about)[0]), base, "\n".join(body), crumbs, og_img=nc, graph=[il], section="news", feed=f"{P}/{rel}/feed.xml", feed_title=title, subnav=subnav, images=imgs, lastmod=lm.isoformat()))
    ritems = [dict(title=i["title"], link=i["source"], date=rfc822(i["dt"]), desc=(f"From {i['outlet']}. " if i["outlet"] else "") + f"More Nintendo news and streams: follow @RRendalsvik on X {X}") for i in items[:50]]
    write(os.path.join(d, "feed.xml"), rss(title, base, f"{n} news: friendly Nintendo headlines gathered by Ray.", ritems, base + "feed.xml"))
    write(os.path.join(d, "sitemap.xml"), sitemap([(base, lm.strftime("%Y-%m-%d"), imgs)]))
    reg(f"{n} News", base, "News", about, 1)
    return len(items), base, imgs, lm


def rss(title, link, desc, items, self_url):
    out = [f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/"><channel><title>{E(title)}</title><link>{link}</link><description>{E(desc)}</description><language>en</language><copyright>RR Plays Network by Ray</copyright><image><url>{BASE}/media/cards/home.webp</url><title>{E(title)}</title><link>{link}</link></image><atom:link rel="self" type="application/rss+xml" href="{self_url}"/><atom:link rel="hub" href="https://pubsubhubbub.appspot.com/"/>']
    for it in items:
        out.append(f"<item><title>{E(it['title'])}</title><link>{E(it['link'])}</link><guid isPermaLink=\"true\">{E(it['link'])}</guid><pubDate>{it['date']}</pubDate><dc:creator>Ray</dc:creator><description>{E(it['desc'])}</description></item>")
    out.append("</channel></rss>\n")
    return "".join(out)

def sitemap(entries):
    out = ['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n']
    for e in entries:
        if isinstance(e, str): e = (e, TODAY.strftime("%Y-%m-%d"), [])
        u, lm, imgs = e
        im = "".join(f"<image:image><image:loc>{E(i['abs'])}</image:loc></image:image>" for i in (imgs or []))
        out.append(f"<url><loc>{u}</loc><lastmod>{lm}</lastmod>{im}</url>\n")
    out.append("</urlset>\n")
    return "".join(out)

def build_newsletter(archive):
    try: got = parse_feed(fetch(f"{HUB}/feeds/newsletter.xml"))
    except Exception: got = []
    try: top = parse_feed(fetch(f"{HUB}/feeds/desk-top-stories.xml"))
    except Exception: top = []
    base = f"{BASE}/newsletter/"
    nc = card("media/cards/newsletter.webp", "Switch 2 Sunday, the weekly Nintendo newsletter by Ray", "Switch 2 Sunday · RR Plays")
    imgs = [i for i in [nc] + pool_pick(["family", "switch2"], "newsletter", 2) if i]
    v = ["Switch 2 Sunday is Ray's free weekly Nintendo newsletter: the happiest Nintendo Switch 2 news, new game releases and Nintendo Direct highlights, every Sunday.",
         "One cheerful email-sized round-up of the Nintendo week, ready with your Sunday breakfast.",
         "New games, sweet updates and Switch 2 tips, gathered in one place every week.",
         "Short, friendly and all-ages: the best of the Nintendo week in a few minutes."]
    body = ["<h1>Switch 2 <span class='accent'>Sunday</span></h1>", blurb("p", v, cls="lead blurb"), gallery(imgs, "Newsletter pictures")]
    issues = [i for i in got if ok_item(i)]
    if issues:
        body.append("<section class='reveal'><h2>Issues</h2><ul class='news-list'>" + "".join(f"<li><a class='news-item sel' href='{E(i['link'])}'><b>{E(i['title'])}</b><span class='o'>{E(i['dt'].strftime('%d %b %Y'))}</span></a></li>" for i in issues) + "</ul></section>")
    wk = [i for i in top if ok_item(i)]
    if wk:
        body.append("<section class='reveal'><h2>This week's top stories</h2><ul class='news-list'>" + "".join(f"<li><a class='news-item sel' href='{E(i['source'])}' rel='noopener nofollow' target='_blank'><b>{E(i['title'])}</b><span class='o'>Opens the original story</span></a></li>" for i in wk[:10]) + "</ul></section>")
    body.append(f"<section class='reveal' id='subscribe'><h2>Get it every Sunday</h2><div class='panel'><p>Read each issue on the hub or follow it with any feed reader. It is free, and you can stop anytime.</p><p><a class='btn sel' href='{NEWSLETTER_PAGE}'>Get Switch 2 Sunday</a> <a class='btn ghost sel' href='{P}/newsletter/feed.xml'>Newsletter RSS</a></p><p class='sources'>Vi sender bare det ukentlige Nintendo-nyhetsbrevet. We only send the weekly Nintendo newsletter, unsubscribe anytime.</p></div></section>")
    body.append("<section class='reveal'><h2>Newsletters by topic</h2><div class='grid'>" + "".join(tile(f"{P}/news/{s}/", f"{n} news", "Topic feed", [f"{NEWS_ABOUT[s][0].upper() + NEWS_ABOUT[s][1:]}", f"Follow {n} news by RSS", f"{n} headlines, updated daily", f"The friendliest {n} stories"]) for s, n in NEWS.items()) + "</div></section>")
    body.append(follow_box(follow_lines("Switch 2")))
    crumbs = [("Home", f"{P}/"), ("Newsletter", f"{P}/newsletter/")]
    d = os.path.join(OUT, "newsletter")
    write(os.path.join(d, "index.html"), page("Switch 2 Sunday: Free Weekly Nintendo Newsletter by Ray | RR Plays", clip(v[0]), base, "\n".join(body), crumbs, og_img=nc, graph=[{"@type": "CollectionPage", "name": "Switch 2 Sunday", "url": base, "author": {"@id": f"{BASE}/#ray"}}], section="newsletter", feed=f"{P}/newsletter/feed.xml", feed_title="Switch 2 Sunday", images=imgs))
    ri = [dict(title=i["title"], link=i["link"], date=rfc822(i["dt"]), desc="Switch 2 Sunday issue") for i in issues] or [dict(title=i["title"], link=i["source"], date=rfc822(i["dt"]), desc="Top story this week") for i in wk[:10]]
    write(os.path.join(d, "feed.xml"), rss("Switch 2 Sunday", base, "Ray's weekly Nintendo newsletter.", ri, base + "feed.xml"))
    write(os.path.join(d, "sitemap.xml"), sitemap([(base, TODAY.strftime("%Y-%m-%d"), imgs)]))
    reg("Switch 2 Sunday newsletter", base, "Weekly newsletter", "email subscribe", 2)

def build_root(fr_counts, news_counts, groups_by_fr):
    base = BASE + "/"
    hc = card("media/cards/home.webp", "RR Plays Network: Nintendo fan guides and news by Ray", "RR Plays Network · by Ray")
    imgs = [i for i in [hc] + pool_pick(["switch2"], "home", 3) if i]
    total = sum(fr_counts.values())
    v = [f"Nintendo game guides, fun facts and happy Nintendo Switch 2 news: {total} games across Pokémon, Mario, Donkey Kong, Kirby, Mega Man, Castlevania and Metroid, made by Ray for players of every age.",
         "Pick a series, find a game, and learn something lovely about it in under a minute.",
         "Friendly Nintendo pages, sweet news and a Sunday newsletter, all in one cosy place.",
         "Built for curious players: quick facts, clear release dates and where to play today."]
    chips = "<div class='subnav' role='group' aria-label='Favourite series'><span class='sources' style='align-self:center'>Your favourites first:</span>" + "".join(f"<button class='chip sel' type='button' data-fav='{fr}' aria-pressed='false'>{E(m['name'])}</button>" for fr, m in FR.items()) + "</div>"
    tiles = []
    for fr, m in FR.items():
        g = groups_by_fr.get(fr, {})
        ic = card(f"media/cards/{fr}/index.webp", "")
        tiles.append(tile(f"{P}/{fr}/", m["site"], m["name"], [f"{fr_counts[fr]} {m['name']} games with facts, release dates and Nintendo Switch tips", f"{len(g)} {m['name']} series lines to explore", f"Everything {m['name']}, all ages, all smiles", f"Pick a {m['name']} game and dive in"], n=f"{fr_counts[fr]} games", fr=fr, img=ic))
    news_tiles = "".join(tile(f"{P}/news/{s}/", f"{n} news", "News", [NEWS_ABOUT[s][0].upper() + NEWS_ABOUT[s][1:], f"{news_counts.get(s, 0)} friendly headlines right now", f"{n} news, refreshed through the day", f"Follow {n} by RSS"], n=f"{news_counts.get(s, 0)} headlines") for s, n in NEWS.items())
    body = ["<section class='hero'><h1>Nintendo guides, game facts <span class='accent'>&amp; happy news</span></h1>", blurb("p", v, cls="lead blurb"), "</section>", gallery(imgs, "RR Plays Network pictures"),
            "<section class='reveal' id='series'><h2>Series sites</h2>" + chips + "<div class='grid wide' data-favgrid style='margin-top:1rem'>" + "".join(tiles) + "</div></section>",
            follow_box(follow_lines("Nintendo")),
            "<section class='reveal'><h2>News by topic</h2><div class='grid'>" + tile(f"{P}/news/", "RR Plays Newsstand", "All topics", ["Every Nintendo news topic on one friendly front page", "All the happy headlines, sorted by topic", "Start your Nintendo news day here", "Switch 2, Zelda, Pokémon and more"], big=True) + news_tiles + "</div></section>",
            f"<section class='reveal'><h2>Switch 2 Sunday</h2><div class='panel'>" + blurb("p", ["Ray's free weekly Nintendo newsletter with the happiest Switch 2 news of the week.", "One cheerful round-up of the Nintendo week, every Sunday.", "New games, sweet updates and tips, gathered for you weekly.", "The best of the Nintendo week in a few friendly minutes."]) + f"<p><a class='btn sel' href='{P}/newsletter/'>Read Switch 2 Sunday</a></p></div></section>",
            f"<section class='reveal'><h2>About Ray</h2><div class='panel'><p>Hi, I'm Ray. I stream Nintendo Switch 2 games, from Mario Kart World to Donkey Kong Bananza, and I built the RR Plays Network as a happy, all-ages place to learn about the games we love. Come say hi on <a href='{gox('gh-root-about')}' rel='noopener'>X @RRendalsvik</a>, where the streams and polls happen.</p><p>The main hub with guides, a wiki and tools is <a href='{HUB}/en?utm_source=ghpages-root'>rr-plays.apps.grok.bot</a>.</p></div></section>"]
    write(os.path.join(OUT, "index.html"), page("RR Plays Network: Nintendo Game Guides, Facts & Switch 2 News by Ray", clip(v[0]), base, "\n".join(body), [("Home", f"{P}/")], og_img=hc, section="home", feed=f"{P}/news/feed.xml", images=imgs))
    reg("RR Plays Network home", base, "Home", "", 3)
    return imgs

def build_news_index(news_counts):
    base = f"{BASE}/news/"
    nc = card("media/cards/news/index.webp", "RR Plays Newsstand: Nintendo news by topic", "RR Plays Newsstand")
    imgs = [i for i in [nc] + pool_pick(["switch2", "family"], "newsindex", 2) if i]
    v = ["Nintendo news by topic: Switch 2, Pokémon, Zelda, Kirby, Metroid, Nintendo Direct, release dates, eShop deals and more, with every headline linking to its source.",
         "Pick a topic and catch up on the friendliest Nintendo stories in a minute.",
         "Twelve tidy news topics, each with its own RSS feed.",
         "Your Nintendo front page, refreshed several times a day."]
    body = ["<h1>RR Plays <span class='accent'>Newsstand</span></h1>", blurb("p", v, cls="lead blurb"), gallery(imgs, "Newsstand pictures"), "<section class='reveal'><h2>Topics</h2><div class='grid'>"]
    for s, n in NEWS.items():
        body.append(tile(f"{P}/news/{s}/", f"{n} news", f"{news_counts.get(s, 0)} headlines", [NEWS_ABOUT[s][0].upper() + NEWS_ABOUT[s][1:], f"Today's happiest {n} stories", f"{n} headlines with an RSS feed", f"Quick {n} catch-up"]))
    body.append("</div></section>")
    body.append("<section class='reveal'><h2>Series news</h2><div class='grid'>" + "".join(tile(f"{P}/{fr}/news/", f"{m['name']} News", m["site"], [f"{m['name']} headlines on the {m['site']} site", f"Friendly {m['name']} stories", f"{m['name']} news, updated daily", f"Follow {m['name']} by RSS"], fr=fr) for fr, m in FR.items() if m["feeds"]) + "</div></section>")
    body.append(follow_box(follow_lines("Nintendo news")))
    write(os.path.join(OUT, "news", "index.html"), page("Nintendo News Today: Switch 2, Pokémon, Zelda & More | RR Plays Newsstand", clip(v[0]), base, "\n".join(body), [("Home", f"{P}/"), ("News", f"{P}/news/")], og_img=nc, section="news", images=imgs))
    write(os.path.join(OUT, "news", "sitemap.xml"), sitemap([(base, TODAY.strftime("%Y-%m-%d"), imgs)] + [(f"{base}{s}/", TODAY.strftime("%Y-%m-%d"), SEEN_IMG.get(f"{base}{s}/", [])) for s in NEWS]))
    reg("RR Plays Newsstand", base, "All news topics", "", 2)

def build_404():
    body = (f"<section class='e404'><p class='big'>404</p><h1>This level is still loading</h1><p class='lead' style='margin:0 auto 1.4rem'>The page you wanted has moved or never existed. Try a search, or warp back to a series below.</p>"
            f"<p><button class='btn sel' type='button' data-search>Search the network</button> <a class='btn ghost sel' href='{P}/'>Go home</a></p></section>"
            "<section><h2>Popular series</h2><div class='grid'>" + "".join(tile(f"{P}/{fr}/", m["site"], m["name"], [f"Every {m['name']} game with facts and Switch tips"], fr=fr) for fr, m in FR.items()) + "</div></section>")
    write(os.path.join(OUT, "404.html"), page("Page not found | RR Plays Network", "This page is not here, but every Nintendo series guide is one click away.", f"{BASE}/404.html", body, [("Home", f"{P}/")], index=False))

def redirect_page(rel, target, label):
    t = f"{BASE}{target}"
    write(os.path.join(OUT, rel, "index.html"), f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved to {E(label)}</title><meta name="robots" content="noindex,follow"><link rel="canonical" href="{t}"><meta http-equiv="refresh" content="0; url={P}{target}"><script>location.replace("{P}{target}")</script></head><body><p>This page moved to <a href="{P}{target}">{E(label)}</a>.</p></body></html>""")


def write_all_news(archive):
    allitems = []
    for s in NEWS:
        for it in archive.get(s, [])[:15]:
            if ok_item(it): allitems.append(it)
    allitems.sort(key=lambda i: i["dt"], reverse=True)
    write(os.path.join(OUT, "news", "feed.xml"), rss("RR Plays Newsstand", f"{BASE}/news/", "Friendly Nintendo headlines from every topic, gathered by Ray.", [dict(title=i["title"], link=i["source"], date=rfc822(datetime.fromisoformat(i["dt"])), desc=(f"From {i['outlet']}. " if i["outlet"] else "") + f"Follow @RRendalsvik on X {X}") for i in allitems[:60]], f"{BASE}/news/feed.xml"))

def main():
    only_news = "--news-only" in sys.argv
    arch_path = os.path.join(HERE, "news-archive.json")
    archive = json.load(open(arch_path)) if os.path.exists(arch_path) else {}
    manifest = []
    os.makedirs(OUT, exist_ok=True)
    if not only_news:
        for dname in list(FR) + ["news", "newsletter", "fan-wire"]:
            p = os.path.join(OUT, dname)
            if os.path.isdir(p): shutil.rmtree(p)
    fr_counts = {fr: len(load(fr)) for fr in FR}
    groups_by_fr = {}
    for fr in FR:
        g = {}
        for r in load(fr): g.setdefault(r["subseries"], []).append(r)
        groups_by_fr[fr] = g
    if not only_news:
        for fr in FR: build_franchise(fr, manifest)
    news_counts = {}
    for s, n in NEWS.items():
        c, b, imgs, lm = build_news(s, f"{n} News · RR Plays Newsstand", [s], f"gh-news-{s}", archive=archive, name=n, pool=NEWSPOOL.get(s, "switch2")); news_counts[s] = c
    for fr, m in FR.items():
        if m["feeds"]:
            c, b, imgs, lm = build_news(fr, f"{m['name']} News · {m['site']}", m["feeds"], f"gh-{fr}-news", m["accent"], m["accent2"], path=f"{fr}/news", archive=archive, name=m["name"], pool=FRPOOL[fr][0], fr=fr)
            if not only_news: addpage(fr, b, imgs, lm)
    build_news_index(news_counts)
    build_newsletter(archive)
    write_all_news(archive)
    home_imgs = build_root(fr_counts, news_counts, groups_by_fr)
    json.dump(archive, open(arch_path, "w"), indent=0)
    if only_news:
        print("news refreshed", news_counts); return
    for fr in FR:
        write(os.path.join(OUT, fr, "sitemap.xml"), sitemap(PAGES.get(fr, [])))
    write(os.path.join(OUT, "sitemap-pages.xml"), sitemap([(BASE + "/", TODAY.strftime("%Y-%m-%d"), home_imgs)]))
    sms = [f"{BASE}/sitemap-pages.xml"] + [f"{BASE}/{fr}/sitemap.xml" for fr in FR] + [f"{BASE}/news/sitemap.xml", f"{BASE}/newsletter/sitemap.xml", f"{BASE}/image-sitemap.xml"]
    write(os.path.join(OUT, "sitemap.xml"), '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<sitemap><loc>{u}</loc><lastmod>{TODAY.strftime('%Y-%m-%d')}</lastmod></sitemap>\n" for u in sms) + "</sitemapindex>\n")
    write(os.path.join(OUT, "image-sitemap.xml"), sitemap([(u, TODAY.strftime("%Y-%m-%d"), im) for u, im in SEEN_IMG.items() if im]))
    write(os.path.join(OUT, "robots.txt"), f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\nSitemap: {BASE}/image-sitemap.xml\n")
    write(os.path.join(OUT, ".nojekyll"), "")
    ol = [(m["site"], f"{BASE}/{fr}/feed.xml") for fr, m in FR.items()] + [(f"{n} News", f"{BASE}/news/{s}/feed.xml") for s, n in NEWS.items()] + [(f"{m['name']} News", f"{BASE}/{fr}/news/feed.xml") for fr, m in FR.items() if m["feeds"]] + [("Switch 2 Sunday", f"{BASE}/newsletter/feed.xml")]
    write(os.path.join(OUT, "opml.xml"), '<?xml version="1.0" encoding="UTF-8"?>\n<opml version="2.0"><head><title>RR Plays Network feeds by Ray</title></head><body>' + "".join(f'<outline type="rss" text="{E(t)}" title="{E(t)}" xmlUrl="{u}"/>' for t, u in ol) + "</body></opml>\n")
    redirect_page("fan-wire", "/news/", "RR Plays Newsstand")
    redirect_page("news/fan-wire", "/news/", "RR Plays Newsstand")
    build_404()
    REGISTRY.sort(key=lambda x: -x["p"])
    write(os.path.join(OUT, "search.json"), json.dumps(REGISTRY, ensure_ascii=False, separators=(",", ":")))
    if manifest: json.dump(manifest, open(os.path.join(HERE, "tools", "manifest.json"), "w"), indent=0)
    print("built", fr_counts, news_counts, "pages", sum(len(v) for v in PAGES.values()))

if __name__ == "__main__": main()
