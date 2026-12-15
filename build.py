#!/usr/bin/env python3
"""Build the RR Plays standalone network on GitHub Pages (apeloff1.github.io).
Static franchise sub-sites from traffic-push/franchises/*.csv, plus RSS-driven auto news
outlets and newsletter pages refreshed by .github/workflows/refresh-news.yml."""
import csv, glob, html, json, os, re, shutil, sys, hashlib
from email.utils import parsedate_to_datetime, format_datetime
from datetime import datetime, timezone
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "data") if os.path.isdir(os.path.join(HERE, "data")) else os.path.join(HERE, "..", "franchises")
OUT = os.path.join(HERE, "site")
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

CSS = """
:root{--a:%s;--b:%s}
*{box-sizing:border-box}body{margin:0;font:17px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#1d1d24;background:#fffaf6}
header.top{background:var(--a);color:#fff;padding:.8rem 1rem}header.top a{color:#fff;text-decoration:none;font-weight:700}
nav.sub{background:#fff;border-bottom:3px solid var(--b);padding:.4rem 1rem;font-size:.95rem}nav.sub a{margin-right:.9rem;color:var(--a)}
main{max-width:860px;margin:0 auto;padding:1rem}
h1{line-height:1.2;color:var(--a)}h2{color:#333;border-left:5px solid var(--b);padding-left:.5rem;margin-top:1.8rem}
.card{background:#fff;border:1px solid #eee;border-radius:14px;padding:.8rem 1rem;margin:.6rem 0;box-shadow:0 1px 3px rgba(0,0,0,.05)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:.7rem}
.tile{display:block;background:#fff;border:2px solid var(--b);border-radius:16px;padding:.9rem;text-decoration:none;color:#1d1d24;transition:transform .15s,box-shadow .15s}
.tile:hover,.tile:focus{transform:translateY(-3px);box-shadow:0 0 0 4px var(--a)}
table{border-collapse:collapse;width:100%%;background:#fff}td,th{border:1px solid #eee;padding:.35rem .6rem;text-align:left}
.cta{display:inline-block;background:#e0242b;color:#fff!important;font-weight:700;padding:.7rem 1.2rem;border-radius:999px;text-decoration:none;border:3px solid #2a6df4;box-shadow:0 3px 0 #9b1117}
.ctabox{margin:2rem 0 1rem;text-align:center}
footer{max-width:860px;margin:2rem auto;padding:1rem;font-size:.9rem;color:#555;border-top:1px solid #eee}
.meta{color:#666;font-size:.92rem}ul.news li{margin:.45rem 0}
img{max-width:100%%}
"""

def page(site_title, accent, accent2, title, desc, canonical, body, nav="", feed=None, root_rel=""):
    feedlink = f'<link rel="alternate" type="application/rss+xml" title="{E(site_title)}" href="{feed}">' if feed else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{canonical}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canonical}"><meta property="og:type" content="website">
{feedlink}<style>{CSS % (accent, accent2)}</style></head>
<body><header class="top"><a href="{root_rel}./">{E(site_title)}</a></header>
{nav}<main>
{body}
</main>
<footer>Part of the <a href="{HUB}/en?utm_source=ghpages">RR Plays</a> fan network by Raymond Rendalsvik. Unofficial fan site, not affiliated with Nintendo or its partners. <a href="{root_rel}../">All RR Plays standalone sites</a></footer>
</body></html>"""

def cta(src, label="Follow @RRendalsvik on X"):
    return f'<div class="ctabox"><a class="cta" href="{gox(src)}" rel="noopener">{E(label)} →</a></div>'

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)

def rfc822(dt): return format_datetime(dt)

# ---------------- franchise sub-sites ----------------
def load(fr):
    rows = list(csv.DictReader(open(os.path.join(SRC, f"{fr}.csv"), encoding="utf-8")))
    seen=set(); out=[]
    for r in rows:
        if r["slug"] in seen: continue
        seen.add(r["slug"]); out.append(r)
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

def game_body(fr, meta, r, sibs, idx):
    t=r["title"]; f=meta["name"]
    y=year(r) or "its debut year"; p=r["platforms_original"] or "its original platform"
    g=(r["genre"] or "Nintendo").lower(); d=r["developer"] or "its developer"; pub=r["publisher"] or d
    s=r["subseries"]
    intro = INTROS[idx % len(INTROS)].format(t=t,g=g,d=d,pub=pub,y=y,p=p,s=s,f=f)
    facts=[]
    for k in ("fun_fact_1","fun_fact_2","fun_fact_3"):
        v=(r[k] or "").strip()
        if v and v not in facts and not NEG.search(v): facts.append(v)
    rows=[("Franchise",f),("Series",s),("Original platform",r["platforms_original"]),("Japan",r["release_year_jp"]),("North America",r["release_year_na"]),("Europe",r["release_year_eu"]),("Developer",r["developer"]),("Publisher",r["publisher"]),("Genre",r["genre"])]
    tbl="".join(f"<tr><th>{E(a)}</th><td>{E(b)}</td></tr>" for a,b in rows if (b or "").strip())
    sw=(r["switch_availability"] or "").strip()
    srcs=clean_sources(r["wikipedia_url"], r["fun_fact_1_sources"], r["fun_fact_2_sources"], r["fun_fact_3_sources"])
    hub_url = HUB + r["site_path"]
    parts=[f"<h1>{E(t)}</h1>", f"<p>{E(intro)}</p>", f"<h2>At a glance</h2><table>{tbl}</table>"]
    if facts:
        parts.append(f"<h2>{FACT_HEADS[idx % len(FACT_HEADS)]}</h2><ul>" + "".join(f"<li>{E(x)}</li>" for x in facts) + "</ul>")
    parts.append(cta(f"gh-{fr}-{r['slug']}"[:90], f"Follow @RRendalsvik on X for {f} streams and tips"))
    if sw:
        parts.append(f"<h2>Playing it on Nintendo Switch</h2><p>{E(sw)}</p>")
    if sibs:
        parts.append(f"<h2>More from {E(s)}</h2><div class='grid'>" + "".join(f"<a class='tile' href='../{x['slug']}/'><b>{E(x['title'])}</b><br><span class='meta'>{E(x['platforms_original'])}{' · '+E(year(x)) if year(x) else ''}</span></a>" for x in sibs[:8]) + "</div>")
    parts.append(f"<h2>Keep exploring</h2><p>The full game page, with guides and related pages, is on the hub: <a href='{hub_url}?utm_source=ghpages-{fr}'>{E(t)} on RR Plays</a>. Browse every {E(f)} game in the <a href='../'>{E(meta['site'])} index</a>.</p>")
    if srcs:
        parts.append("<h2>Sources</h2><ul>" + "".join(f"<li><a href='{E(u)}' rel='nofollow noopener'>{E(re.sub(r'^https?://(www\\.)?','',u).split('/')[0])}</a></li>" for u in srcs[:6]) + "</ul>")
    return "\n".join(parts), intro

def rss(title, link, desc, items, self_url):
    out=[f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>{E(title)}</title><link>{link}</link><description>{E(desc)}</description><language>en</language><atom:link rel="self" type="application/rss+xml" href="{self_url}"/><atom:link rel="hub" href="https://pubsubhubbub.appspot.com/"/>']
    for it in items:
        out.append(f"<item><title>{E(it['title'])}</title><link>{it['link']}</link><guid isPermaLink=\"true\">{it['link']}</guid><pubDate>{it['date']}</pubDate><description>{E(it['desc'])}</description></item>")
    out.append("</channel></rss>\n")
    return "".join(out)

def sitemap(urls):
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n"

def build_franchise(fr, manifest):
    meta=FR[fr]; rows=load(fr)
    root=os.path.join(OUT, fr); base=f"{BASE}/{fr}/"
    groups={}
    for r in rows: groups.setdefault(r["subseries"], []).append(r)
    nav_items=[(slugify(s), s) for s in groups]
    nav="<nav class='sub'><a href='../'>Home</a>" + "".join(f"<a href='../{sl}/'>{E(s)}</a>" for sl,s in nav_items[:10]) + (f"<a href='../news/'>News</a>" if meta["feeds"] else "") + "<a href='../feed.xml'>RSS</a></nav>"
    urls=[base]; items=[]
    now=datetime(2026,12,16,0,0,tzinfo=timezone.utc)
    for i,r in enumerate(rows):
        sibs=[x for x in groups[r["subseries"]] if x["slug"]!=r["slug"]]
        body,intro=game_body(fr, meta, r, sibs, i)
        canon=f"{base}{r['slug']}/"
        write(os.path.join(root, r["slug"], "index.html"), page(meta["site"], meta["accent"], meta["accent2"], f"{r['title']} · {meta['site']}", intro[:155], canon, body, nav, feed="../feed.xml", root_rel="../"))
        urls.append(canon)
        items.append(dict(title=r["title"], link=canon, date=rfc822(now), desc=intro))
        manifest.append(dict(site=base, page=canon, title=r["title"], src=f"gh-{fr}-{r['slug']}"[:90]))
    for sl,s in nav_items:
        gs=groups[s]
        body=f"<h1>{E(s)}</h1><p>{len(gs)} {E(meta['name'])} games in the {E(s)} line, each with its release facts, sourced details and where to play it today.</p><div class='grid'>" + "".join(f"<a class='tile' href='../{x['slug']}/'><b>{E(x['title'])}</b><br><span class='meta'>{E(x['platforms_original'])}{' · '+E(year(x)) if year(x) else ''}</span></a>" for x in gs) + "</div>" + cta(f"gh-{fr}-series-{sl}"[:90])
        canon=f"{base}{sl}/"
        write(os.path.join(root, sl, "index.html"), page(meta["site"], meta["accent"], meta["accent2"], f"{s} · {meta['site']}", f"{s}: {len(gs)} games from the {meta['name']} series.", canon, body, nav, feed="../feed.xml", root_rel="../"))
        urls.append(canon)
    body=f"<h1>{E(meta['site'])}</h1><p>A friendly, all-ages guide to the {E(meta['name'])} series: {len(rows)} games across {len(groups)} series lines, with release facts, sourced details and how to play them on Nintendo Switch today.</p><div class='grid'>" + "".join(f"<a class='tile' href='./{sl}/'><b>{E(s)}</b><br><span class='meta'>{len(groups[s])} games</span></a>" for sl,s in nav_items) + "</div>"
    if meta["feeds"]:
        body+=f"<h2>{E(meta['name'])} news</h2><p>Headlines refresh automatically from the RR Plays news desk: <a href='./news/'>{E(meta['name'])} news</a>.</p>"
    body+=f"<p>More guides, news and tools live on the hub: <a href='{HUB}/en/franchises/{fr}?utm_source=ghpages-{fr}'>{E(meta['name'])} on RR Plays</a>.</p>" + cta(f"gh-{fr}")
    homenav="<nav class='sub'>" + "".join(f"<a href='./{sl}/'>{E(s)}</a>" for sl,s in nav_items[:10]) + (f"<a href='./news/'>News</a>" if meta["feeds"] else "") + "<a href='./feed.xml'>RSS</a></nav>"
    write(os.path.join(root,"index.html"), page(meta["site"], meta["accent"], meta["accent2"], f"{meta['site']} · {meta['name']} games guide", f"All-ages guide to {len(rows)} {meta['name']} games.", base, body, homenav, feed="./feed.xml"))
    write(os.path.join(root,"feed.xml"), rss(meta["site"], base, f"{meta['name']} game pages from {meta['site']}. Follow @RRendalsvik on X: {gox('gh-'+fr+'-rss')}", items, base+"feed.xml"))
    write(os.path.join(root,"sitemap.xml"), sitemap(urls))
    return urls

# ---------------- auto news outlets ----------------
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
def ok_item(it):
    return it["title"] and not NEG.search(it["title"]) and not MATURE.search(it["title"]) and not OPINION.search(it["title"]) and "dagonay" not in (it["title"]+it["source"]).lower()

def build_news(slug, title, feeds, src, accent="#e0242b", accent2="#2a6df4", path=None, archive=None):
    items=[]; seen=set()
    for f in feeds:
        try: got=parse_feed(fetch(f"{HUB}/en/news/{f}/feed.xml"))
        except Exception as ex: print("feed fail", f, ex, file=sys.stderr); got=[]
        for it in got:
            key=re.sub(r"\W+","",it["title"].lower())
            if key in seen or not ok_item(it): continue
            seen.add(key); items.append(it)
    if archive is not None:
        for it in archive.get(slug, []):
            key=re.sub(r"\W+","",it["title"].lower())
            if key not in seen and ok_item(it):
                seen.add(key); it=dict(it); it["dt"]=datetime.fromisoformat(it["dt"]); items.append(it)
        archive[slug]=[dict(title=i["title"],link=i["link"],source=i["source"],outlet=i["outlet"],dt=i["dt"].isoformat()) for i in items][:300]
    items.sort(key=lambda i:i["dt"], reverse=True)
    items=items[:120]
    rel = path or f"news/{slug}"
    base=f"{BASE}/{rel}/"
    byday={}
    for it in items: byday.setdefault(it["dt"].strftime("%A, %d %B %Y"), []).append(it)
    body=[f"<h1>{E(title)}</h1><p class='meta'>Automatic headlines from the <a href='{HUB}/en/news?utm_source=ghpages-news'>RR Plays News Desk</a>, refreshed several times a day. Every headline links to its original source.</p>"]
    if not items: body.append("<p>Fresh headlines are on their way. Meanwhile, the latest stories are on the <a href='%s/en/news'>RR Plays News Desk</a>.</p>" % HUB)
    for day,lst in byday.items():
        body.append(f"<h2>{E(day)}</h2><ul class='news'>")
        for it in lst:
            o=f" <span class='meta'>· {E(it['outlet'])}</span>" if it["outlet"] else ""
            body.append(f"<li><a href='{E(it['source'])}' rel='noopener nofollow'>{E(it['title'])}</a>{o}</li>")
        body.append("</ul>")
    body.append(f"<p>Read the full stories and guides on <a href='{HUB}/en/news?utm_source=ghpages-news'>RR Plays</a>. Subscribe: <a href='./feed.xml'>RSS</a>.</p>")
    body.append(cta(src))
    nav="<nav class='sub'><a href='../../news/'>All news outlets</a><a href='./feed.xml'>RSS</a><a href='%s/en/news'>RR Plays News Desk</a></nav>" % HUB
    d=os.path.join(OUT, rel)
    write(os.path.join(d,"index.html"), page(title, accent, accent2, title, f"Automatic, positive Nintendo headlines: {title}.", base, "\n".join(body), nav, feed="./feed.xml", root_rel="../"))
    ritems=[dict(title=i["title"], link=i["source"], date=rfc822(i["dt"]), desc=(f"From {i['outlet']}. " if i["outlet"] else "") + f"More Nintendo news and streams: follow @RRendalsvik on X {X}") for i in items[:50]]
    write(os.path.join(d,"feed.xml"), rss(title, base, f"{title}: automatic Nintendo headlines.", ritems, base+"feed.xml"))
    write(os.path.join(d,"sitemap.xml"), sitemap([base]))
    return len(items), base

def build_newsletter(archive):
    try: got=parse_feed(fetch(f"{HUB}/feeds/newsletter.xml"))
    except Exception: got=[]
    try: top=parse_feed(fetch(f"{HUB}/feeds/desk-top-stories.xml"))
    except Exception: top=[]
    base=f"{BASE}/newsletter/"
    body=["<h1>Switch 2 Sunday</h1><p>The happiest few minutes of Nintendo news, every Sunday, from Raymond Rendalsvik's RR Plays network. Each issue gathers the week's friendliest Nintendo stories in one place.</p>"]
    issues=[i for i in got if ok_item(i)]
    if issues:
        body.append("<h2>Issues</h2><ul class='news'>" + "".join(f"<li><a href='{E(i['link'])}'>{E(i['title'])}</a> <span class='meta'>{E(i['dt'].strftime('%d %b %Y'))}</span></li>" for i in issues) + "</ul>")
    wk=[i for i in top if ok_item(i)]
    if wk:
        body.append("<h2>This week's top stories</h2><ul class='news'>" + "".join(f"<li><a href='{E(i['source'])}' rel='noopener nofollow'>{E(i['title'])}</a></li>" for i in wk[:10]) + "</ul>")
    body.append(f"<h2>Get it by email</h2><p>Subscribe to the weekly Nintendo newsletter feed with any reader: <a href='{HUB}/feeds/newsletter.xml'>newsletter RSS</a>. Past and upcoming issues are listed on <a href='{HUB}/newsletter?utm_source=ghpages-newsletter'>RR Plays</a>.</p>")
    body.append("<h2>Sub-newsletters by topic</h2><div class='grid'>" + "".join(f"<a class='tile' href='../news/{s}/'><b>{E(n)} news</b><br><span class='meta'>RSS available</span></a>" for s,n in NEWS.items()) + "</div>")
    body.append(cta("gh-newsletter"))
    nav="<nav class='sub'><a href='../news/'>News outlets</a><a href='./feed.xml'>RSS</a></nav>"
    d=os.path.join(OUT,"newsletter")
    write(os.path.join(d,"index.html"), page("Switch 2 Sunday", "#e0242b", "#2a6df4", "Switch 2 Sunday · weekly Nintendo newsletter", "The weekly automatic Nintendo newsletter from RR Plays.", base, "\n".join(body), nav, feed="./feed.xml", root_rel="../"))
    ri=[dict(title=i["title"], link=i["link"], date=rfc822(i["dt"]), desc="Switch 2 Sunday issue") for i in issues] or [dict(title=i["title"], link=i["source"], date=rfc822(i["dt"]), desc="Top story this week") for i in wk[:10]]
    write(os.path.join(d,"feed.xml"), rss("Switch 2 Sunday", base, "Weekly Nintendo newsletter.", ri, base+"feed.xml"))
    write(os.path.join(d,"sitemap.xml"), sitemap([base]))

def build_root(fr_counts, news_counts):
    base=BASE+"/"
    body=["<h1>RR Plays standalone sites</h1><p>Friendly, all-ages fan sites for Nintendo's best-loved series, run by Raymond Rendalsvik. Pick a series, read the game pages, and catch the latest happy Nintendo headlines.</p><h2>Series sites</h2><div class='grid'>"]
    for fr,m in FR.items():
        body.append(f"<a class='tile' href='./{fr}/'><b>{E(m['site'])}</b><br><span class='meta'>{fr_counts[fr]} games</span></a>")
    body.append("</div><h2>Automatic news outlets</h2><div class='grid'><a class='tile' href='./news/'><b>RR Plays Newsstand</b><br><span class='meta'>all outlets</span></a>")
    for s,n in NEWS.items():
        body.append(f"<a class='tile' href='./news/{s}/'><b>{E(n)} news</b><br><span class='meta'>{news_counts.get(s,0)} headlines</span></a>")
    body.append("</div><h2>Newsletter</h2><p><a href='./newsletter/'>Switch 2 Sunday</a>, the weekly Nintendo newsletter, plus topic feeds.</p>")
    body.append(f"<h2>The hub</h2><p>Guides, wiki, news desks and tools: <a href='{HUB}/en?utm_source=ghpages-root'>rr-plays.apps.grok.bot</a>.</p>")
    body.append(cta("gh-root"))
    write(os.path.join(OUT,"index.html"), page("RR Plays standalone sites", "#e0242b", "#2a6df4", "RR Plays standalone sites · Nintendo fan guides and news", "All-ages Nintendo fan sites and automatic news outlets by Raymond Rendalsvik.", base, "\n".join(body), "", feed="./news/feed.xml"))

def build_news_index(news_counts):
    base=f"{BASE}/news/"
    body=["<h1>RR Plays Newsstand</h1><p>Automatic Nintendo news outlets, one per topic. Headlines refresh several times a day from the RR Plays News Desk, and every headline links to its source.</p><div class='grid'>"]
    for s,n in NEWS.items():
        body.append(f"<a class='tile' href='./{s}/'><b>{E(n)} news</b><br><span class='meta'>{news_counts.get(s,0)} headlines · <a href='./{s}/feed.xml'>RSS</a></span></a>")
    body.append("</div>" + cta("gh-news"))
    write(os.path.join(OUT,"news","index.html"), page("RR Plays Newsstand", "#e0242b", "#2a6df4", "RR Plays Newsstand · automatic Nintendo news outlets", "Automatic Nintendo news outlets by topic.", base, "\n".join(body), "<nav class='sub'><a href='../'>All sites</a><a href='../newsletter/'>Newsletter</a></nav>", feed=None, root_rel="../"))
    write(os.path.join(OUT,"news","sitemap.xml"), sitemap([base]+[f"{base}{s}/" for s in NEWS]))

def main():
    only_news = "--news-only" in sys.argv
    arch_path=os.path.join(HERE,"news-archive.json")
    archive=json.load(open(arch_path)) if os.path.exists(arch_path) else {}
    manifest=[]
    if not only_news:
        if os.path.exists(OUT): shutil.rmtree(OUT)
        os.makedirs(OUT)
    elif not os.path.exists(OUT):
        os.makedirs(OUT)
    fr_counts={}
    if not only_news:
        for fr in FR:
            build_franchise(fr, manifest); fr_counts[fr]=len(load(fr))
    else:
        for fr in FR: fr_counts[fr]=len(load(fr))
    news_counts={}; allurls=[]
    for s,n in NEWS.items():
        c,b=build_news(s, f"{n} News · RR Plays Newsstand", [s], f"gh-news-{s}", archive=archive); news_counts[s]=c; allurls.append(b)
    # franchise news pages (sub auto-news per series site)
    for fr,m in FR.items():
        if m["feeds"]:
            build_news(fr, f"{m['name']} News · {m['site']}", m["feeds"], f"gh-{fr}-news", m["accent"], m["accent2"], path=f"{fr}/news", archive=archive)
    build_news_index(news_counts)
    build_newsletter(archive)
    build_root(fr_counts, news_counts)
    json.dump(archive, open(arch_path,"w"), indent=0)
    # root sitemap index + robots
    sms=[f"{BASE}/{fr}/sitemap.xml" for fr in FR]+[f"{BASE}/news/sitemap.xml", f"{BASE}/newsletter/sitemap.xml"]
    write(os.path.join(OUT,"sitemap.xml"), '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<sitemap><loc>{u}</loc></sitemap>\n" for u in sms) + "</sitemapindex>\n")
    write(os.path.join(OUT,"robots.txt"), f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    write(os.path.join(OUT,".nojekyll"), "")
    ol=[(m["site"], f"{BASE}/{fr}/feed.xml") for fr,m in FR.items()]+[(f"{n} News", f"{BASE}/news/{s}/feed.xml") for s,n in NEWS.items()]+[("Switch 2 Sunday", f"{BASE}/newsletter/feed.xml")]
    write(os.path.join(OUT,"opml.xml"), '<?xml version="1.0" encoding="UTF-8"?>\n<opml version="2.0"><head><title>RR Plays Network feeds</title></head><body>' + "".join(f'<outline type="rss" text="{E(t)}" title="{E(t)}" xmlUrl="{u}"/>' for t,u in ol) + "</body></opml>\n")
    if manifest: json.dump(manifest, open(os.path.join(HERE,"manifest.json"),"w"), indent=0)
    print("built", {k:v for k,v in fr_counts.items()}, news_counts)

if __name__=="__main__": main()
