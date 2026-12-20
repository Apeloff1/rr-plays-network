#!/usr/bin/env python3
# House style (17 Dec 2026): trending page and feed text follows /workspace/social/style/STYLE.md, style_tag positive-heartfelt-juxtaposition-helpful (positive, heartfelt juxtaposition, abundantly helpful).
# rr-trending-owner: radar-desk (master copy: /workspace/social/radar-pipeline/trending_site.py)
"""Trending now layer for the RR Plays Network (runs after build.py and tools/systems_site.py, also in the 6-hourly refresh).
Reads repo-local data only: trending/data/articles.json (written by the radar desk on the build box).
Writes: /trending/ hub, /trending/<lane>/ blogs, one page per article, RSS feeds, trending sitemap,
a Trending now strip on the home page, franchise hubs and news pages, sitemap index + OPML + search + llms entries,
and data/trending.json for the open data API. Stdlib only, idempotent, safe to run any number of times."""
import os, sys, json, re, html
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import build as B
E, P, BASE, OUT = B.E, B.P, B.BASE, B.OUT
NOW = datetime.now(timezone.utc)
STORE = os.path.join(HERE, "trending", "data", "articles.json")
MARK_A, MARK_B = "<!--rr-trending-->", "<!--/rr-trending-->"

LANES = {
 "switch-2": dict(name="Switch 2", news="switch-2-hardware", accent="#e0242b"),
 "nintendo-direct": dict(name="Nintendo Direct", news="nintendo-direct", accent="#e0242b"),
 "pokemon": dict(name="Pokémon", fr="pokemon"), "mario": dict(name="Mario", fr="mario"),
 "donkey-kong": dict(name="Donkey Kong", fr="donkey-kong"), "kirby": dict(name="Kirby", fr="kirby"),
 "metroid": dict(name="Metroid", fr="metroid"), "mega-man": dict(name="Mega Man", fr="mega-man"),
 "castlevania": dict(name="Castlevania", fr="castlevania"), "zelda": dict(name="Zelda", news="zelda-series"),
 "eshop-deals": dict(name="eShop deals", news="eshop-deals"), "retro": dict(name="Retro & Nintendo Classics", news="retro-nso"),
 "more-nintendo": dict(name="More Nintendo", news="release-calendar"),
}
LANE_INTRO = {
 "switch-2": "The little console news that makes a big difference on the couch: Switch 2 updates, features and tips, explained kindly.",
 "nintendo-direct": "From a single press slide years ago to a world tuning in at once: every Direct that has people talking, with how to watch and what it means.",
 "zelda": "From one gold cartridge in 1986 to Hyrule on Switch 2: the Zelda stories people are sharing right now.",
 "eshop-deals": "Small prices, big adventures: the eShop sales players are chatting about, with tips to grab them.",
 "retro": "Yesterday's cartridges, today's Nintendo Classics: the retro stories warming hearts right now.",
 "more-nintendo": "Every other Nintendo story the community is smiling about today.",
}

def lane_meta(l):
    m = dict(LANES.get(l, LANES["more-nintendo"]))
    fr = m.get("fr")
    if fr:
        m["accent"] = B.FR[fr]["accent"]
        m.setdefault("news", B.news_dup(fr) or fr)
    return m

def load():
    if not os.path.exists(STORE): return []
    arts = json.load(open(STORE, encoding="utf-8"))
    arts = [a for a in arts if a.get("slug") and a.get("lane")]
    arts.sort(key=lambda a: a.get("created", ""), reverse=True)
    return arts

def aurl(a): return f"{BASE}/trending/{a['lane']}/{a['slug']}/"
def apath(a): return f"{P}/trending/{a['lane']}/{a['slug']}/"
def dt(a, k="created"):
    try: return datetime.fromisoformat(a.get(k) or a.get("created"))
    except Exception: return NOW

def imgs_for(a):
    m = lane_meta(a["lane"]); fr = m.get("fr")
    c = B.card(f"media/cards/{fr}/index.webp", f"{m['name']} trending now on the RR Plays Network", f"{m['name']} · Trending now") if fr else None
    c = c or B.card("media/cards/news/index.webp", "Trending Nintendo news on the RR Plays Network", "Trending now · RR Plays")
    pools = B.FRPOOL.get(fr, ["switch2"]) if fr else [B.NEWSPOOL.get(m.get("news", ""), "switch2"), "switch2"]
    return [i for i in [c] + B.pool_pick(pools, "trend" + a["slug"], 3) if i]

def yt_block(a):
    y = a.get("video")
    if not y or not y.get("id"): return ""
    vid = E(y["id"]); t = E(y.get("title", "Official video"))
    return (f"<section class='reveal'><h2>Watch it</h2><div class='panel'><a class='sel' href='https://www.youtube.com/watch?v={vid}' rel='noopener' target='_blank' style='display:block;border-radius:1.2rem;overflow:hidden'>"
            f"<img src='https://i.ytimg.com/vi/{vid}/hqdefault.jpg' alt='{t} (official video thumbnail)' width='480' height='360' loading='lazy' decoding='async' style='width:100%;height:auto'></a>"
            f"<p class='sources'>{t} · {E(y.get('channel', 'Official channel'))} on YouTube · opens the official video</p></div></section>")

def paras(lst): return "".join(f"<p>{E(x)}</p>" for x in lst if x)

def article_page(a, arts):
    m = lane_meta(a["lane"]); fr = m.get("fr")
    url = aurl(a); imgs = imgs_for(a)
    body = [f"<p class='kicker'><a class='chip sel' href='{P}/trending/'>Trending now</a> <a class='chip sel' href='{P}/trending/{a['lane']}/'>{E(m['name'])}</a></p>",
            f"<h1>{E(a['h1'])}</h1>", B.byline("en", "gh-trending", rt=False),
            B.blurb("p", a.get("lead", []), cls="lead blurb"), B.gallery(imgs, f"{a['topic_name']} pictures")]
    if a.get("quick"):
        body.append("<section class='reveal'><h2>The quick version</h2><div class='panel'><ul>" + "".join(f"<li>{E(x)}</li>" for x in a["quick"]) + "</ul></div></section>")
    if a.get("limits"):
        body.append("<section class='reveal'><h2>Verification &amp; limits</h2><div class='panel'><ul>" + "".join(f"<li>{E(x)}</li>" for x in a["limits"]) + "</ul></div></section>")
    if a.get("headlines"):
        body.append("<section class='reveal'><h2>What everyone is sharing</h2><ul class='news-list'>" + "".join(
            f"<li><a class='news-item sel' href='{E(h['link'])}' rel='noopener nofollow' target='_blank'><b>{E(h['title'])}</b><span class='o'>{E(h.get('outlet') or 'Source')} · opens the original story</span></a></li>" for h in a["headlines"][:8]) + "</ul></section>")
    body.append(yt_block(a))
    if a.get("facts"):   # verified facts added by hand (kept by radar.py across refreshes)
        body.append("<section class='reveal'><h2>What we know so far</h2><div class='panel'><ul>" + "".join(f"<li>{E(x)}</li>" for x in a["facts"]) + "</ul>"
                    + ("<p class='sources'>Sources: " + " · ".join(f"<a href='{E(u)}' rel='noopener' target='_blank'>{E(n)}</a>" for n, u in a.get("facts_sources", [])) + "</p>" if a.get("facts_sources") else "")
                    + "</div></section>")
    if a.get("then_now"):
        body.append("<section class='reveal'><h2>Then and now</h2><div class='panel'>" + paras(a["then_now"]) + "</div></section>")
    if a.get("tips"):
        body.append("<section class='reveal'><h2>How to make the most of it</h2><div class='grid'>" + "".join(
            f"<div class='panel'><h3>{E(t['h'])}</h3><p>{E(t['p'])}</p></div>" for t in a["tips"]) + "</div></section>")
    if a.get("meaning"):
        body.append("<section class='reveal'><h2>What it means for players</h2><div class='panel'>" + paras(a["meaning"]) + "</div></section>")
    if a.get("play_today"):
        body.append("<section class='reveal'><h2>Play a little history today</h2><div class='grid'>" + "".join(
            B.tile(f"{P}/{g['fr']}/{g['slug']}/", g["title"], str(g.get("year") or ""), [g.get("why") or "Start here", "A lovely place to begin", "Where the story grew from", "Easy to enjoy today"], fr=g["fr"]) for g in a["play_today"][:4]) + "</div></section>")
    if a.get("faq"):
        body.append("<section class='reveal'><h2>Questions players are asking</h2>" + "".join(f"<details class='panel'><summary><b>{E(q)}</b></summary><p>{E(ans)}</p></details>" for q, ans in a["faq"]) + "</section>")
    rel = [x for x in arts if x["slug"] != a["slug"] and x["lane"] == a["lane"]][:3] + [x for x in arts if x["slug"] != a["slug"] and x["lane"] != a["lane"]][:3]
    links = []
    if fr: links.append((f"{B.FR[fr]['site']}: every {B.FR[fr]['name']} game", f"{P}/{fr}/"))
    if m.get("news"): links.append((f"{m['name']} news desk", f"{P}/news/{m['news']}/"))
    links += [("All trending Nintendo stories", f"{P}/trending/"), ("Release calendar", f"{P}/releases/"), ("Switch 2 Sunday newsletter", f"{P}/newsletter/")]
    body.append("<section class='reveal'><h2>Keep exploring</h2><div class='subnav'>" + "".join(f"<a class='chip sel' href='{E(u)}'>{E(t)}</a>" for t, u in links) + "</div>"
                + ("<div class='grid' style='margin-top:1rem'>" + "".join(B.tile(apath(x), x["title"], lane_meta(x["lane"])["name"], [x.get("desc", "")], fr=lane_meta(x["lane"]).get("fr")) for x in rel) + "</div>" if rel else "") + "</section>")
    body.append(B.follow_box(B.follow_lines(a["topic_name"])))
    if a.get("short_url"): body.append(f"<p class='sources'>Share this page with a friend: <a href='{E(a['short_url'])}' rel='noopener'>{E(a['short_url'].replace('https://', ''))}</a></p>")
    body.append(B.share_row(url, a["title"]))
    crumbs = [("Home", f"{P}/"), ("Trending now", f"{P}/trending/"), (m["name"], f"{P}/trending/{a['lane']}/"), (a["topic_name"], apath(a))]
    og = imgs[0] if imgs else None
    graph = [{"@type": "NewsArticle", "headline": a["title"][:110], "description": a.get("desc", ""), "url": url, "mainEntityOfPage": url,
              "datePublished": a.get("created"), "dateModified": a.get("updated") or a.get("created"), "inLanguage": "en",
              "author": {"@type": "Person", "name": "Ray", "url": B.FOLLOW_PROFILE}, "publisher": {"@id": f"{BASE}/#website"},
              "image": [i["abs"] for i in imgs], "keywords": ", ".join(a.get("tags", []))}]
    if a.get("faq"): graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a["faq"]]})
    doc = B.page(a["title"] + " | RR Plays", B.clip(a.get("desc", "")), url, "\n".join(x for x in body if x), crumbs, og_img=og, kind="article", graph=graph,
                 section="news", feed=f"{P}/trending/feed.xml", feed_title="Trending now · RR Plays Network", article=True, images=imgs, lastmod=a.get("updated") or a.get("created"))
    B.write(os.path.join(OUT, "trending", a["lane"], a["slug"], "index.html"), doc)
    return url, imgs

def hub(arts, lane=None):
    m = lane_meta(lane) if lane else dict(name="Trending now")
    lst = [a for a in arts if not lane or a["lane"] == lane]
    rel = f"trending/{lane}" if lane else "trending"
    base = f"{BASE}/{rel}/"
    name = m["name"]
    if lane:
        intro = [LANE_INTRO.get(lane) or f"From the first {name} adventure to today's big moments: the {name} stories people are talking about right now, each with tips and what it means for players.",
                 f"Then and now, small and big: Ray's friendliest look at what is trending in {name}.", f"Every {name} trend, explained with practical tips and where to find it.", f"Catch up on {name} in a minute, then dive into the full guides."]
    else:
        intro = ["What the Nintendo community is smiling about right now, from tiny patch notes to big Direct moments, each explained with practical tips and what it means for you.",
                 "Trending Nintendo stories, explained kindly: then and now, where to find it and how to enjoy it.", "Ray's Trending now desk: the biggest Nintendo talk of the day, made genuinely useful.", "Fresh, friendly and helpful: the Nintendo stories everyone is sharing today."]
    lanes_used = []
    for a in arts:
        if a["lane"] not in lanes_used: lanes_used.append(a["lane"])
    subnav = "<nav class='subnav' aria-label='Trending lanes'>" + f"<a class='chip' href='{P}/trending/'>All trending</a>" + "".join(f"<a class='chip' href='{P}/trending/{l}/'>{E(lane_meta(l)['name'])}</a>" for l in LANES if l in lanes_used) + "</nav>"
    body = [f"<h1>{E(name if lane else 'Trending')} <span class='accent'>{'trending now' if lane else 'now'}</span></h1>", B.blurb("p", intro, cls="lead blurb")]
    imgs = imgs_for(lst[0]) if lst else [i for i in [B.card("media/cards/news/index.webp", "Trending Nintendo news", "Trending now")] if i]
    body.append(B.gallery(imgs[:3], f"{name} pictures"))
    if not lst:
        body.append(f"<p>The next trending story lands here the moment it starts. Meanwhile, browse <a href='{P}/news/'>the newsstand</a> or follow <a href='{B.FOLLOW_PROFILE}' rel='noopener'>Ray on X</a> for live updates.</p>")
    else:
        body.append("<section class='reveal'><div class='grid wide'>" + "".join(B.tile(apath(a), a["title"], (lane_meta(a["lane"])["name"] + " · " + dt(a).strftime("%d %b")), [a.get("desc", "")] + a.get("lead", [])[1:3], fr=lane_meta(a["lane"]).get("fr"), big=(i == 0)) for i, a in enumerate(lst[:60])) + "</div></section>")
    if lane and m.get("fr"):
        body.append(f"<p>Want the whole story? Visit <a href='{P}/{m['fr']}/'>{E(B.FR[m['fr']]['site'])}</a> for every game, or the <a href='{P}/news/{m['news']}/'>{E(name)} news desk</a>.</p>")
    elif lane and m.get("news"):
        body.append(f"<p>More from the <a href='{P}/news/{m['news']}/'>{E(name)} news desk</a> and the <a href='{P}/news/'>whole newsstand</a>.</p>")
    body.append(B.follow_box(B.follow_lines(name if lane else "Nintendo")))
    body.append(f"<p>Subscribe with any reader: <a href='{P}/{rel}/feed.xml'>{E(name)} trending RSS</a>.</p>")
    crumbs = [("Home", f"{P}/"), ("Trending now", f"{P}/trending/")] + ([(name, f"{P}/{rel}/")] if lane else [])
    il = {"@type": "CollectionPage", "name": f"{name} trending now" if lane else "Trending now", "url": base, "dateModified": (dt(lst[0], "updated") if lst else NOW).isoformat(),
          "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": aurl(a), "name": a["title"]} for i, a in enumerate(lst[:20])]}}
    title = f"{name} Trending Now: Today's Biggest {name} Stories, Explained | RR Plays" if lane else "Trending Nintendo News Now: Today's Biggest Stories, Explained by Ray | RR Plays"
    B.write(os.path.join(OUT, rel, "index.html"), B.page(title, B.clip(intro[0]), base, "\n".join(body), crumbs, og_img=imgs[0] if imgs else None, graph=[il], section="news",
            feed=f"{P}/{rel}/feed.xml", feed_title=f"{name} trending · RR Plays", subnav=subnav, images=imgs, lastmod=(dt(lst[0], "updated") if lst else NOW).isoformat()))
    items = [dict(title=a["title"], link=aurl(a), date=B.rfc822(dt(a)), desc=a.get("desc", "") + " Live Nintendo streams: follow @RRendalsvik on X https://x.com/RRendalsvik") for a in lst[:50]]
    B.write(os.path.join(OUT, rel, "feed.xml"), B.rss(f"{name} trending · RR Plays Network" if lane else "Trending now · RR Plays Network", base, intro[0], items, base + "feed.xml"))
    return base, imgs

def strip(arts, lane=None, title="Trending now"):
    lst = [a for a in arts if lane is None or a["lane"] == lane][:3]
    if len(lst) < 3: lst += [a for a in arts if a not in lst][:3 - len(lst)]
    if not lst: return ""
    tiles = "".join(B.tile(apath(a), a["title"], "Trending · " + lane_meta(a["lane"])["name"], [a.get("desc", "")], fr=lane_meta(a["lane"]).get("fr")) for a in lst)
    more = f"{P}/trending/{lane}/" if lane and any(a["lane"] == lane for a in arts) else f"{P}/trending/"
    return (f"{MARK_A}<section class='reveal' id='trending-now'><h2>{E(title)}</h2><div class='grid'>{tiles}</div>"
            f"<p><a class='btn sel' href='{more}'>See everything trending</a></p></section>{MARK_B}")

def inject(rel, block, before=None):
    f = os.path.join(OUT, rel)
    if not os.path.exists(f): return False
    s = open(f, encoding="utf-8").read(); o = s
    s = re.sub(re.escape(MARK_A) + r".*?" + re.escape(MARK_B), "", s, flags=re.S)
    if block:
        i = -1
        for b in (before or []):
            i = s.find(b)
            if i >= 0: break
        if i < 0: i = s.find("</main>")
        if i < 0: return False
        s = s[:i] + block + "\n" + s[i:]
    if s != o: open(f, "w", encoding="utf-8").write(s)
    return s != o

def ensure_line(rel, needle, add, before=None):
    f = os.path.join(OUT, rel)
    if not os.path.exists(f): return
    s = open(f, encoding="utf-8").read()
    if needle in s: return
    if before and before in s: s = s.replace(before, add + before, 1)
    else: s = s.rstrip("\n") + "\n" + add
    open(f, "w", encoding="utf-8").write(s)

def main():
    arts = load()
    entries = []
    for a in arts:
        u, im = article_page(a, arts); entries.append((u, dt(a, "updated").strftime("%Y-%m-%d"), im))
    b, im = hub(arts); entries.insert(0, (b, NOW.strftime("%Y-%m-%d"), im))
    for l in LANES:
        if any(a["lane"] == l for a in arts):
            b, im = hub(arts, l); entries.insert(1, (b, NOW.strftime("%Y-%m-%d"), im))
    B.write(os.path.join(OUT, "trending", "sitemap.xml"), B.sitemap(entries))
    # crosslinks: home, franchise hubs, franchise/news desks, newsstand
    inject("index.html", strip(arts), ["<section class='reveal' id='series'>"])
    inject(os.path.join("news", "index.html"), strip(arts), ['<aside class="follow'])
    for l in LANES:
        m = lane_meta(l)
        if m.get("fr"): inject(os.path.join(m["fr"], "index.html"), strip(arts, l, f"{m['name']} trending now"), ['<aside class="follow'])
        if m.get("news") and any(a["lane"] == l for a in arts):
            inject(os.path.join("news", m["news"], "index.html"), strip(arts, l, f"{m['name']} trending now"), ["<section class='news-day", '<aside class="follow'])
    ensure_line("sitemap.xml", f"{BASE}/trending/sitemap.xml", f"<sitemap><loc>{BASE}/trending/sitemap.xml</loc><lastmod>{NOW.strftime('%Y-%m-%d')}</lastmod></sitemap>\n", "</sitemapindex>")
    ensure_line("opml.xml", f"{BASE}/trending/feed.xml", f'<outline type="rss" text="Trending now" title="Trending now" xmlUrl="{BASE}/trending/feed.xml"/>', "</body>")
    ensure_line("llms.txt", f"{BASE}/trending/", f"- [Trending now]({BASE}/trending/): today's biggest Nintendo stories, explained with tips, then-and-now context and where to find them.\n")
    sp = os.path.join(OUT, "search.json")
    if os.path.exists(sp):
        try:
            reg = [r for r in json.load(open(sp, encoding="utf-8")) if not str(r.get("u", "")).startswith(f"{P}/trending/")]
            reg += [dict(t="Trending now", u=f"{P}/trending/", s="Trending", k="trending nintendo news today", p=2)]
            reg += [dict(t=a["title"], u=apath(a), s="Trending", k=" ".join(a.get("tags", [])), p=1) for a in arts[:200]]
            open(sp, "w", encoding="utf-8").write(json.dumps(reg, ensure_ascii=False, separators=(",", ":")))
        except Exception as ex: print("search.json skipped", ex, file=sys.stderr)
    dj = [dict(title=a["title"], url=aurl(a), lane=a["lane"], topic=a["topic_name"], score=a.get("peak_score"), short_url=a.get("short_url"), published=a.get("created"), updated=a.get("updated")) for a in arts[:100]]
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    json.dump(dj, open(os.path.join(HERE, "data", "trending.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    apij = os.path.join(OUT, "api", "trending.json")
    if os.path.isdir(os.path.dirname(apij)): json.dump(dj, open(apij, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    B.goatcounter_pass()
    print("trending: articles", len(arts), "lanes", len({a['lane'] for a in arts}))

if __name__ == "__main__": main()
