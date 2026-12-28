#!/usr/bin/env python3
"""Refresh the RR Plays news, blog, top stories and news vault from the news channels.

Run by .github/workflows/refresh-news.yml (schedule + after every push to main).
Steps:
  1. Snapshot the checkout.
  2. python build.py --news-only  (pulls the topic feeds / Google News channels into news-archive.json
     and rewrites the topic newsstands).
  3. Put back every file the build touched that is not a news output, so language pages, menus,
     sitemaps and the redesign layout are never rewritten by the news refresh.
  4. On the refreshed news pages, keep the current language menu (<p class="langs">) from the snapshot.
  5. Never let a topic page go back to older stories than the snapshot had.
  6. Rebuild news/feed.xml from the newest archive items (it used the unsorted head of each topic).
  7. Run the radar desk in place to write new Trending now blog pages from the news channels.
  8. Refresh the "Latest from the news channels" sections on /news/, /top-stories/ and /news-wire/,
     and the homepage rotating news desk.
  9. Restore language menus anywhere they lost links, and check protected files.
"""
import html, json, os, re, shutil, subprocess, sys, glob
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime, format_datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
P = "/rr-plays-network"
BASE = "https://apeloff1.github.io/rr-plays-network"
KEEP_HOME_TRENDING = "/rr-plays-network/trending/mario/mario-kart-tournament-world-dec25/"
MARK_A, MARK_B = "<!--rr-latest-news-->", "<!--/rr-latest-news-->"

NEWS_OUTPUT = re.compile(
    r"^(news-archive\.json|api/news\.json|news/feed\.xml|news/sitemap\.xml"
    r"|news/(?!official/|fan-wire/)[^/]+/(index\.html|feed\.xml|sitemap\.xml)"
    r"|(mario|donkey-kong|metroid|kirby|pokemon|mega-man|castlevania)/news/(index\.html|feed\.xml|sitemap\.xml))$"
)
LANG_P = re.compile(r'<p class="langs">.*?</p>', re.S)
MONTHS = {m: i for i, m in enumerate(["January","February","March","April","May","June","July","August","September","October","November","December"], 1)}


def git(*args, check=True):
    import time
    for attempt in range(30):
        r = subprocess.run(["git", *args], capture_output=True, text=True)
        if r.returncode and "index.lock" in r.stderr and attempt < 29:
            time.sleep(2)
            continue
        break
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr[-500:]}")
    return r.stdout


def read(p):
    return open(p, encoding="utf-8").read()


def write(p, s):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)


def langs_count(s):
    return s.count("data-lang-pick>")


def newest_day(s):
    days = []
    for d, m, y in re.findall(r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday), (\d\d) ([A-Z][a-z]+) (\d{4})", s):
        if m in MONTHS:
            days.append(f"{y}-{MONTHS[m]:02d}-{d}")
    return max(days) if days else ""


def snapshot():
    files = git("ls-files", "-z").split("\0")
    snap = {}
    for f in files:
        if f and os.path.isfile(f):
            try:
                snap[f] = read(f)
            except UnicodeDecodeError:
                pass
    return snap


def restore_non_news(snap):
    changed = [l[3:] for l in git("status", "--porcelain", "-z").split("\0") if l]
    restored = []
    for f in changed:
        f = f.strip()
        if not f or NEWS_OUTPUT.match(f):
            continue
        if f in snap:
            if not os.path.exists(f) or read(f) != snap[f]:
                git("checkout", "HEAD", "--", f); restored.append(f)
        elif git("ls-files", "--", f).strip():
            git("checkout", "HEAD", "--", f); restored.append(f)
        elif os.path.exists(f) and not f.startswith(("tools/", "data/next-direct.json", ".github/")):
            os.remove(f); restored.append(f)
    return restored


def keep_language_menus(snap):
    fixed = []
    for f, before in snap.items():
        if not f.endswith(".html") or not os.path.exists(f):
            continue
        now = read(f)
        if langs_count(now) >= langs_count(before):
            continue
        bm = LANG_P.search(before)
        nm = LANG_P.search(now)
        if bm and nm:
            now2 = now[:nm.start()] + bm.group(0) + now[nm.end():]
            if langs_count(now2) >= langs_count(before):
                write(f, now2); fixed.append(f); continue
        # cannot safely merge: keep the previous page rather than lose menu links
        write(f, before); fixed.append(f + " (reverted)")
    return fixed


def guard_no_rollback(snap):
    kept = []
    for f, before in snap.items():
        if not NEWS_OUTPUT.match(f) or not f.endswith("index.html") or not os.path.exists(f):
            continue
        if newest_day(before) and newest_day(read(f)) < newest_day(before):
            write(f, before); kept.append(f)
    return kept


def rebuild_all_news_feed():
    arch = json.load(open("news-archive.json", encoding="utf-8"))
    items, seen = [], set()
    for topic, lst in arch.items():
        for it in lst:
            key = re.sub(r"\W+", "", it["title"].lower())
            if key in seen:
                continue
            seen.add(key)
            items.append(dict(it, topic=topic))
    items.sort(key=lambda i: i["dt"], reverse=True)
    items = items[:60]
    out = ['<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/"><channel>'
           f'<title>RR Plays Newsstand</title><link>{BASE}/news/</link><description>Friendly Nintendo headlines from every topic, classics and new releases alike, gathered by Ray.</description><language>en</language>'
           f'<atom:link href="{BASE}/news/feed.xml" rel="self" type="application/rss+xml"/>']
    for it in items:
        dt = datetime.fromisoformat(it["dt"])
        desc = (f"From {it['outlet']}. " if it.get("outlet") else "") + "More Nintendo news and streams: follow @RRendalsvik on X https://x.com/RRendalsvik"
        out.append(f"<item><title>{html.escape(it['title'])}</title><link>{html.escape(it['source'])}</link><guid isPermaLink=\"true\">{html.escape(it['source'])}</guid>"
                   f"<pubDate>{format_datetime(dt)}</pubDate><dc:creator>Ray</dc:creator><description>{html.escape(desc)}</description></item>")
    out.append("</channel></rss>\n")
    write("news/feed.xml", "".join(out))
    return items



def preserve_existing_blogs(before_pages, before_articles):
    """Keep already published Trending now articles as they were. New article pages stay."""
    restored = []
    for f, text in before_pages.items():
        if os.path.exists(f) and read(f) != text:
            write(f, text)
            restored.append(f)
    path = "trending/data/articles.json"
    if before_articles is not None and os.path.exists(path):
        current = json.load(open(path, encoding="utf-8"))
        old_by = {a["slug"]: a for a in before_articles}
        merged = []
        seen = set()
        for a in current:
            slug = a.get("slug")
            if slug in old_by:
                merged.append(old_by[slug])
            else:
                merged.append(a)
            seen.add(slug)
        for a in before_articles:
            if a["slug"] not in seen:
                merged.append(a)
        json.dump(merged, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        state = "tools/radar-desk/state/articles.json"
        if os.path.exists(state):
            json.dump(merged, open(state, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return restored


def run_radar():
    env = dict(os.environ, RR_REPO=ROOT, QTPIE_SKIP_HOOK="1")
    r = subprocess.run([sys.executable, "tools/radar-desk/radar.py", "run", "--no-push"], env=env, capture_output=True, text=True, timeout=900)
    print(r.stdout[-1500:])
    if r.returncode:
        print("radar failed:", r.stderr[-1500:], file=sys.stderr)
    return r.returncode == 0


def E(s):
    return html.escape(str(s or ""), quote=True)


TOPIC_LABEL = {
    "pokemon": "Pokémon news", "kirby": "Kirby news", "metroid": "Metroid news", "zelda-series": "Zelda news",
    "switch-2-hardware": "Switch 2 news", "nintendo-direct": "Nintendo Direct news", "release-calendar": "Release calendar news",
    "retro-nso": "Retro & Nintendo Classics news", "eshop-deals": "eShop deals news", "family-gaming": "Family gaming news",
    "kid-friendly": "Kid-friendly news", "game-music": "Game music news", "mario": "Mario news", "donkey-kong": "Donkey Kong news",
}
TOPIC_HREF = {"mario": "/mario/news/", "donkey-kong": "/donkey-kong/news/"}


def topic_link(topic):
    return P + TOPIC_HREF.get(topic, f"/news/{topic}/")


NEGATIVE = re.compile(r"stolen|theft|thie(f|ves)|charged|sentence|arrest|lawsuit|sued|dies|died|death|killed|fire|layoff|hack(ed|er)?s?\b|scam|fraud|dentist|payment for tooth", re.I)


def archive_items():
    arch = json.load(open("news-archive.json", encoding="utf-8"))
    items, seen = [], set()
    for topic, lst in arch.items():
        for it in lst:
            key = re.sub(r"\W+", "", it["title"].lower())
            if key in seen:
                continue
            seen.add(key)
            items.append(dict(it, topic=topic))
    items.sort(key=lambda i: i["dt"], reverse=True)
    return items


def is_official(it):
    o = (it.get("outlet") or "").lower()
    src = (it.get("source") or "").lower()
    return o.startswith("nintendo") and o in ("nintendo", "nintendo of america", "nintendo uk", "nintendo europe", "nintendo au", "nintendo australia") \
        or o.startswith("pokemon.com") or o.startswith("pokémon") and "official" in o or "nintendo.com" in src or "pokemon.com" in src


def card(meta, title, links):
    return (f'<article class="rr-official-card"><div class="rr-official-meta">{meta}</div><h3>{E(title)}</h3>'
            f'<div class="rr-official-links">{links}</div></article>')


def latest_section(kind, items):
    if kind == "top":
        rows = [i for i in items if is_official(i)][:12]
        kicker, head = "Latest official Nintendo news", "Newest official Nintendo stories"
        intro = "The newest official Nintendo announcements gathered from the Nintendo news channels, newest first. Each card keeps its source credit and links to the original story."
    else:
        rows = items[:18]
        kicker, head = "Latest from the news channels", "Newest Nintendo news"
        intro = "The newest Nintendo and Switch 2 headlines gathered from the news channels, newest first. Each card keeps its date and source credit and links to the original story."
    cards = []
    for it in rows:
        day = it["dt"][:10]
        outlet = it.get("outlet") or "News source"
        links = f'<a href="{topic_link(it["topic"])}">{E(TOPIC_LABEL.get(it["topic"], "Nintendo news"))}</a> · <a href="{E(it["source"])}" target="_blank" rel="noopener nofollow">Original source</a>'
        cards.append(card(f"{E(day)} · Source: {E(outlet)}", it["title"], links))
    if not cards:
        return ""
    sid = {"top": "top-stories-latest", "news": "news-latest", "wire": "wire-latest"}[kind]
    return (f'{MARK_A}<section class="rr-official-desk" id="{sid}" aria-labelledby="{sid}-heading"><div class="rr-official-kicker">{kicker}</div>'
            f'<h2 id="{sid}-heading">{head}</h2><p>{intro}</p><div class="rr-official-grid">{"".join(cards)}</div></section>{MARK_B}')


def put_latest(path, kind, items):
    if not os.path.exists(path):
        return
    s = read(path)
    block = latest_section(kind, items)
    if MARK_A in s and MARK_B in s:
        a = s.find(MARK_A); b = s.find(MARK_B) + len(MARK_B)
        s2 = s[:a] + block + s[b:]
    else:
        m = re.search(r"<main\b[^>]*>", s)
        if not m:
            return
        # after the first hero section inside main, so the page heading stays first
        end = s.find("</section>", m.end())
        pos = end + len("</section>") if end != -1 else m.end()
        s2 = s[:pos] + "\n" + block + "\n" + s[pos:]
    s2 = s2.replace("Official Nintendo stories already stored on this redesign copy, pulled from the news vault and the blog.",
                    "Official Nintendo stories from the news vault and the blog.")
    if s2 != s:
        write(path, s2)


def refresh_home_carousel(items):
    path = "index.html"
    s = read(path)
    a = s.find("<section class='ea-section ea-news-carousel reveal' id='news-carousel'")
    if a == -1:
        a = s.find('id=\'news-carousel\'')
        a = s.rfind("<section", 0, a) if a != -1 else -1
    if a == -1:
        return
    b = s.find("</section>", a)
    if b == -1:
        return
    b += len("</section>")
    old = s[a:b]
    slides = []
    try:
        arts = json.load(open("trending/data/articles.json", encoding="utf-8"))
    except Exception:
        arts = []
    arts = sorted(arts, key=lambda x: x.get("updated") or x.get("created") or "", reverse=True)
    seen = set()
    for art in [x for x in arts if not NEGATIVE.search(x.get("title") or "")][:6]:
        url = f"{P}/trending/{art['lane']}/{art['slug']}/"
        slides.append(dict(title=art.get("title") or art["slug"], url=url, topic=art.get("topic_name") or "Nintendo",
                           day=(art.get("updated") or art.get("created") or "")[:10], source="RR Plays Desk", internal=True))
        seen.add(re.sub(r"\W+", "", (art.get("title") or "").lower())[:50])
    for it in items:
        if NEGATIVE.search(it["title"]):
            continue
        if len(slides) >= 10:
            break
        key = re.sub(r"\W+", "", it["title"].lower())[:50]
        if key in seen:
            continue
        seen.add(key)
        slides.append(dict(title=it["title"], url=it["source"], topic="Nintendo Newsdesk", day=it["dt"][:10],
                           source=it.get("outlet") or "Nintendo Newsdesk", internal=False))
    n = len(slides)
    parts = []
    for i, sl in enumerate(slides):
        active = " is-active" if i == 0 else ""
        hidden = "" if i == 0 else " hidden"
        cta = "Read Briefing &rarr;" if sl["internal"] else "Open Source &rarr;"
        ext = "" if sl["internal"] else ' target="_blank" rel="noopener nofollow"'
        parts.append(
            f"<article class='ea-nc-slide{active}' data-nc-slide='{i}' role='group' aria-roledescription='slide' aria-label='Slide {i+1} of {n}'{hidden}>"
            f"<div class='ea-nc-meta'><span class='ea-badge amber'>{E(sl['topic'])}</span><span class='ea-badge'>{E(sl['source'])}</span><time class='ea-meta'>{E(sl['day'])}</time></div>"
            f"<h3><a href='{E(sl['url'])}'{ext}>{E(sl['title'])}</a></h3>"
            f"<div class='ea-nc-foot'><a class='btn ghost' href='{E(sl['url'])}'{ext}>{cta}</a><a class='ea-meta' href='{P}/news/'>All News &rarr;</a></div></article>"
        )
    dots = "".join(f"<button class='ea-nc-dot{' is-active' if i == 0 else ''}' type='button' data-nc-dot='{i}' aria-label='Show news slide {i+1}' aria-pressed='{'true' if i == 0 else 'false'}'></button>" for i in range(n))
    head_end = old.find("<div class='ea-nc-viewport'")
    if head_end == -1:
        return
    head = old[:head_end]
    head = re.sub(r"(<span class='ea-nc-count' data-nc-count>)[^<]*(</span>)", rf"\g<1>1 / {n}\g<2>", head)
    new = head + "<div class='ea-nc-viewport' data-nc-viewport aria-live='off'>" + "".join(parts) + "</div><div class='ea-nc-dots' data-nc-dots>" + dots + "</div></section>"
    # keep the original dots wrapper if the old markup differs
    if "data-nc-dot=" not in old:
        new = head + "<div class='ea-nc-viewport' data-nc-viewport aria-live='off'>" + "".join(parts) + "</div></section>"
    if new != old:
        write(path, s[:a] + new + s[b:])


def tile_for(art):
    lane = art.get("lane") or "news"
    names = {"switch-2": "Switch 2", "nintendo-direct": "Nintendo Direct", "pokemon": "Pokémon", "mario": "Mario",
             "donkey-kong": "Donkey Kong", "kirby": "Kirby", "metroid": "Metroid", "zelda": "Zelda", "retro": "Retro",
             "eshop-deals": "eShop deals", "more-nintendo": "More Nintendo", "castlevania": "Castlevania", "mega-man": "Mega Man"}
    href = f"{P}/trending/{lane}/{art['slug']}/"
    return (f'<a class="tile sel" href="{href}"><span class="k">Trending · {E(names.get(lane, "Nintendo"))}</span>'
            f'<b>{E(art.get("title") or art["slug"])}</b><span class="blurb">{E(art.get("desc") or "")}</span></a>')


def keep_home_trending_link():
    s = read("index.html")
    if KEEP_HOME_TRENDING in s:
        return True
    a = s.find("<!--rr-trending-->")
    b = s.find("<!--/rr-trending-->")
    if a == -1 or b == -1:
        return False
    tile = (f'<a class="tile sel" href="{KEEP_HOME_TRENDING}"><span class="k">Trending · Mario Kart</span>'
            "<b>Race to the end of the year in the Mario Kart World Open</b></a>")
    grid_end = s.rfind("</div>", a, b)
    if grid_end == -1:
        return False
    write("index.html", s[:grid_end] + tile + s[grid_end:])
    return KEEP_HOME_TRENDING in read("index.html")


def refresh_home_trending_strip():
    """Homepage Trending now: newest blog stories first, skipping off-tone crime/negative items,
    and always keeping the Mario Kart World Open link."""
    s = read("index.html")
    a = s.find("<!--rr-trending-->")
    b = s.find("<!--/rr-trending-->")
    if a == -1 or b == -1:
        return keep_home_trending_link()
    block = s[a:b]
    try:
        arts = json.load(open("trending/data/articles.json", encoding="utf-8"))
    except Exception:
        return keep_home_trending_link()
    arts = sorted(arts, key=lambda x: x.get("updated") or x.get("created") or "", reverse=True)
    mk = next((x for x in arts if x["slug"] == "mario-kart-tournament-world-dec25"), None)
    picks = [x for x in arts if not NEGATIVE.search(x.get("title") or "") and x["slug"] != "mario-kart-tournament-world-dec25"][:5]
    if mk:
        picks.append(mk)
    if not picks:
        return keep_home_trending_link()
    gs = block.find("<div class='grid'>")
    if gs == -1:
        gs = block.find('<div class="grid">')
    ge = block.find("</div>", gs)
    if gs == -1 or ge == -1:
        return keep_home_trending_link()
    open_tag_end = block.find(">", gs) + 1
    new_block = block[:open_tag_end] + "".join(tile_for(x) for x in picks) + block[ge:]
    write("index.html", s[:a] + new_block + s[b:])
    return keep_home_trending_link()


TILE_A = re.compile(r'<a class="tile sel" href="([^"]+)".*?</a>', re.S)


def tidy_trending_strips():
    """Keep crime/negative stories out of the Trending now strips and stop blank lines piling up before them."""
    try:
        arts = json.load(open("trending/data/articles.json", encoding="utf-8"))
    except Exception:
        arts = []
    bad_hrefs = {f"{P}/trending/{a['lane']}/{a['slug']}/" for a in arts if NEGATIVE.search(a.get("title") or "")}
    good = [a for a in sorted(arts, key=lambda x: x.get("updated") or x.get("created") or "", reverse=True)
            if not NEGATIVE.search(a.get("title") or "")]
    changed = 0
    for f in git("ls-files", "-z", "*.html").split("\0"):
        if not f or not os.path.exists(f):
            continue
        s = read(f)
        if "<!--rr-trending-->" not in s and "\n\n\n<!--" not in s:
            continue
        o = s
        s = re.sub(r"\n{3,}(<!--)", r"\n\n\1", s)
        a = s.find("<!--rr-trending-->")
        b = s.find("<!--/rr-trending-->")
        if a != -1 and b != -1 and bad_hrefs:
            block = s[a:b]
            present = set(re.findall(r'href="([^"]+)"', block))
            def repl(m):
                if m.group(1) not in bad_hrefs:
                    return m.group(0)
                for g in good:
                    href = f"{P}/trending/{g['lane']}/{g['slug']}/"
                    if href not in present:
                        present.add(href)
                        present.discard(m.group(1))
                        return tile_for(g)
                return ""
            block2 = TILE_A.sub(repl, block)
            s = s[:a] + block2 + s[b:]
        if s != o:
            write(f, s); changed += 1
    return changed


def check_protected(snap):
    problems = []
    for f in ["sitemap-new-languages.xml"]:
        if f in snap and (not os.path.exists(f) or read(f) != snap[f]):
            problems.append(f + " changed")
    if KEEP_HOME_TRENDING not in read("index.html"):
        problems.append("homepage trending link missing")
    for f, before in snap.items():
        if f.endswith(".html") and os.path.exists(f) and langs_count(read(f)) < langs_count(before):
            problems.append(f + " lost language links")
    for lang in ["ig", "zu", "xh", "st", "tn"]:
        if not os.path.isdir(lang):
            problems.append(f"missing language folder {lang}")
    return problems


def visible_auto():
    bad = []
    for f in ["index.html", "news/index.html", "top-stories/index.html", "news-wire/index.html", "blog/index.html"]:
        s = read(f)
        v = re.sub(r"<script.*?<\/script>|<style.*?</style>|<!--.*?-->", "", s, flags=re.S)
        v = re.sub(r"<[^>]+>", " ", v)
        if re.search(r"\bauto", v, re.I):
            bad.append(f)
    return bad



# ---------- Next Direct discovery ----------
def discover_directs():
    r = subprocess.run([sys.executable, "tools/discover_next_direct.py"], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip()[-400:])
    return r.returncode == 0


# ---------- Blog quality ----------
PAGE_NEGATIVE = re.compile(r"stolen|theft|thie(f|ves)|charged|sentences?|suspended sentence|arrest|lawsuit|sued|dies|died|death|killed|layoff|hack(ed|er)?s?\b|scam|fraud|dentist|payment for tooth", re.I)
PAGE_BROKEN = re.compile(r"\{(?:RT|[A-Z_]{2,})\}|\bundefined\b|\bNaN\b|\blorem ipsum\b", re.I)


def visible_text(s):
    v = re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->|<svg.*?</svg>", " ", s, flags=re.S)
    v = html.unescape(re.sub(r"<[^>]+>", "\n", v))
    return [l.strip() for l in v.split("\n") if l.strip()]


def read_minutes(s):
    words = len(re.sub(r"<[^>]+>", " ", s).split())
    return str(max(1, round(words / 220)))


def polish_english_blogs():
    """English Trending now blog pages: fill the broken '{RT} min read' placeholder and restore
    headlines that were cut off with an ellipsis, using the full headline stored for that story.
    Stored titles are repaired too, so the blog hubs and feeds show the full headline next time."""
    try:
        arts_list = json.load(open("trending/data/articles.json", encoding="utf-8"))
        arts = {a["slug"]: a for a in arts_list}
    except Exception:
        arts_list, arts = [], {}
    rt_fixed = title_fixed = 0
    repairs = {}
    for slug, a in arts.items():
        if (a.get("title") or "").endswith("…"):
            pre = a["title"][:-1]
            full = next((h["title"] for h in a.get("headlines", []) if h.get("title", "").startswith(pre) and len(h["title"]) > len(pre)), "")
            if full:
                repairs[a["title"]] = full
    for f in glob.glob("trending/**/*.html", recursive=True) + glob.glob("trending/**/*.xml", recursive=True):
        s = read(f)
        o = s
        if "{RT}" in s and f.count("/") == 3:
            s = s.replace("{RT}", read_minutes(s))
            rt_fixed += 1
        for cut, full in repairs.items():
            for c, w in ((cut, full), (html.escape(cut, quote=True), html.escape(full, quote=True)),
                         (html.escape(cut, quote=False), html.escape(full, quote=False)),
                         (json.dumps(cut, ensure_ascii=False)[1:-1], json.dumps(full, ensure_ascii=False)[1:-1])):
                if c in s:
                    s = s.replace(c, w)
        if s != o:
            write(f, s)
            if f.count("/") == 3:
                title_fixed += 1
    if repairs and arts_list:
        for a in arts_list:
            if a.get("title") in repairs:
                a["title"] = repairs[a["title"]]
        json.dump(arts_list, open("trending/data/articles.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        state = "tools/radar-desk/state/articles.json"
        if os.path.exists(state):
            st = json.load(open(state, encoding="utf-8"))
            for a in st:
                if a.get("title") in repairs:
                    a["title"] = repairs[a["title"]]
            json.dump(st, open(state, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return rt_fixed, title_fixed


def check_new_blogs(before_pages):
    """Unpublish new blog pages whose visible text is broken, duplicated, negative, or says 'auto'."""
    removed = []
    try:
        arts = json.load(open("trending/data/articles.json", encoding="utf-8"))
    except Exception:
        return removed
    bad_slugs = set()
    for f in glob.glob("trending/*/*/index.html"):
        if f in before_pages:
            continue
        s = read(f)
        lines = visible_text(s)
        text = "\n".join(lines)
        title = html.unescape(re.search(r"<title>(.*?)</title>", s, re.S).group(1)) if "<title>" in s else ""
        why = None
        if PAGE_BROKEN.search(text):
            why = "broken placeholder"
        elif re.search(r"\bauto", text, re.I):
            why = "visible auto wording"
        elif PAGE_NEGATIVE.search(title):
            why = "negative story"
        elif re.search(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\u0400-\u04ff]", title):
            why = "title not in English"
        elif re.sub(r"\s*\|\s*RR Plays\s*$", "", title).endswith("…"):
            why = "title cut off"
        else:
            counts = {}
            for l in lines:
                if len(l) > 60:
                    counts[l] = counts.get(l, 0) + 1
            if any(c >= 3 for c in counts.values()):
                why = "duplicated paragraph"
        if why:
            slug = f.split("/")[2]
            bad_slugs.add(slug)
            shutil.rmtree(os.path.dirname(f))
            removed.append(f"{f}: {why}")
    if bad_slugs:
        arts = [a for a in arts if a.get("slug") not in bad_slugs]
        json.dump(arts, open("trending/data/articles.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        state = "tools/radar-desk/state/articles.json"
        if os.path.exists(state):
            json.dump(arts, open(state, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return removed


def drop_from_trending_sitemap(paths):
    p = "trending/sitemap.xml"
    if not os.path.exists(p):
        return
    s = read(p)
    for f in paths:
        url = BASE + "/" + os.path.dirname(f) + "/"
        s = re.sub(r"<url>\s*<loc>" + re.escape(url) + r"</loc>.*?</url>\s*", "", s, flags=re.S)
    write(p, s)


def main():
    snap = snapshot()
    before_news = newest_day(snap.get("news/pokemon/index.html", ""))
    r = subprocess.run([sys.executable, "build.py", "--news-only"], capture_output=True, text=True)
    print(r.stdout[-800:])
    if r.returncode:
        print(r.stderr[-1500:], file=sys.stderr)
        raise SystemExit("news build failed")
    restored = restore_non_news(snap)
    print("restored non-news files:", len(restored))
    print("language menus restored:", keep_language_menus(snap))
    print("rollback guard kept:", guard_no_rollback(snap))
    rebuild_all_news_feed()
    before_pages = {}
    for f in glob.glob("trending/*/*/index.html"):
        before_pages[f] = read(f)
    before_articles = json.load(open("trending/data/articles.json", encoding="utf-8")) if os.path.exists("trending/data/articles.json") else None
    radar_ok = run_radar()
    print("existing blog pages kept:", len(preserve_existing_blogs(before_pages, before_articles)))
    restored2 = restore_non_news_after_radar(snap)
    print("restored after radar:", len(restored2), "radar ok:", radar_ok)
    print("language menus restored:", keep_language_menus(snap))
    items = archive_items()
    put_latest("news/index.html", "news", items)
    put_latest("top-stories/index.html", "top", items)
    put_latest("news-wire/index.html", "wire", items)
    refresh_home_carousel(items)
    print("homepage mario kart link kept:", refresh_home_trending_strip())
    print("trending strips tidied:", tidy_trending_strips())
    print("language menus restored:", keep_language_menus(snap))
    print("next direct discovery ok:", discover_directs())
    print("blog pages polished (read time, full titles):", polish_english_blogs())
    held = check_new_blogs(before_pages)
    print("new blog pages held back:", held)
    if held:
        drop_from_trending_sitemap([h.split(":")[0] for h in held])
    u = subprocess.run([sys.executable, "tools/unify_template.py"], capture_output=True, text=True)
    print("template and banner:", u.stdout.strip(), u.stderr.strip()[-500:])
    if u.returncode:
        raise SystemExit("template unify failed")
    print("language menus restored:", keep_language_menus(snap))
    # Keep older English blog wording friendly, and keep reading times filled on translated blog pages.
    repair = subprocess.run([sys.executable, "tools/repair_blog_quality.py"], capture_output=True, text=True)
    print(repair.stdout.strip(), repair.stderr.strip()[-500:])
    if repair.returncode:
        raise SystemExit("blog quality repair failed")
    problems = check_protected(snap)
    auto = visible_auto()
    print("pokemon newest before:", before_news, "after:", newest_day(read("news/pokemon/index.html")))
    print("newest archive item:", items[0]["dt"] if items else "")
    if problems or auto:
        raise SystemExit(f"guard failed: {problems} visible-auto: {auto}")
    print("news refresh complete")


RADAR_KEEP = re.compile(r"^(trending/|api/trending\.json|data/trending\.json|tools/radar-desk/)")


def restore_non_news_after_radar(snap):
    restored = []
    for l in git("status", "--porcelain", "-z", "-uall").split("\0"):
        if not l:
            continue
        f = l[3:].strip()
        if NEWS_OUTPUT.match(f) or RADAR_KEEP.match(f) or f in ("index.html", "news/index.html"):
            # homepage and news index may get a refreshed trending strip; language menus are checked later
            if f in ("index.html", "news/index.html") and f in snap and os.path.exists(f):
                # keep redesign layout: only accept the strip if the page did not shrink a lot
                if len(read(f)) < len(snap[f]) * 0.9:
                    write(f, snap[f]); restored.append(f)
            continue
        if f in snap:
            if not os.path.exists(f) or read(f) != snap[f]:
                git("checkout", "HEAD", "--", f); restored.append(f)
        elif git("ls-files", "--", f).strip():
            git("checkout", "HEAD", "--", f); restored.append(f)
        elif os.path.exists(f) and not f.startswith(("tools/", "data/next-direct.json", ".github/")):
            if os.path.isdir(f):
                shutil.rmtree(f)
            else:
                os.remove(f)
            restored.append(f)
    return restored


if __name__ == "__main__":
    main()
