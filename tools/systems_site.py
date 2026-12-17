#!/usr/bin/env python3
"""RR Plays systems layer for the network site (runs after build.py, also in the 6-hourly refresh).
Adds: JSON data API (/api/), deals page, release calendar, milestone anniversaries, answer pages,
follow landing page, firehose feeds (RSS + JSON Feed), .ics calendars, systems sitemap, llms.txt and search entries.
Reads only repo-local data (data/*.csv, data/calendar.csv, data/trending.json, news-archive.json) so it runs in CI.
House style (17 Dec 2026): positive, heartfelt juxtaposition that is abundantly helpful (style_tag positive-heartfelt-juxtaposition-helpful).
Page leads use warm contrasts and give players practical help; facts stay as sourced; no visible "auto" wording."""
import os, sys, json, csv, re, glob, datetime as dt
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import build as B
E, P, BASE = B.E, B.P, B.BASE
TODAY = dt.date.today()
NOW = dt.datetime.now(dt.timezone.utc)
OUT = B.OUT
PAGES = []  # (url, lastmod)
SRCH = []

def w(rel, text):
    path = os.path.join(OUT, rel); os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(text)

def wj(rel, obj): w(rel, json.dumps(obj, ensure_ascii=False, indent=1))

def games():
    out = []
    for fr in B.FR:
        for r in B.load(fr):
            out.append(dict(franchise=fr, franchise_name=B.FR[fr]["name"], series=r.get("subseries", ""), slug=r["slug"], title=r["title"],
                platforms=r.get("platforms_original", ""), year=B.year(r) if hasattr(B, "year") else r.get("release_year_jp"),
                developer=r.get("developer", ""), publisher=r.get("publisher", ""), genre=r.get("genre", ""),
                switch=r.get("switch_availability", ""), hook=r.get("hook", ""),
                facts=[x for x in (r.get("fun_fact_1"), r.get("fun_fact_2"), r.get("fun_fact_3")) if x],
                wikipedia=r.get("wikipedia_url", ""), url=f"{BASE}/{fr}/{r['slug']}/"))
    return out

def yr(g):
    try: return int(str(g["year"])[:4])
    except Exception: return None

def calendar():
    p = os.path.join(HERE, "data", "calendar.csv")
    if not os.path.exists(p): return []
    rows = list(csv.DictReader(open(p, encoding="utf-8")))
    return [r for r in rows if not B.NEG.search(r.get("name", "") + " " + r.get("verified_fact", ""))]

NEG2 = re.compile(r"postpon|horror|zombie|blood|gore|murder|nsfw|mature|red flags|nuts|reanimal|call of duty|cod:|modern warfare|mortal kombat|grand theft|gta\b|doom\b|resident evil|lawsuit|delist|outage|maintenance|rumou?r|leak", re.I)
DEAL = re.compile(r"sale|% off|discount|price|deal|cheap|save|savings|bundle|free(?!dom)|offer|bargain", re.I)
def news_items(keys=None, n=60, deal=False):
    a = json.load(open(os.path.join(HERE, "news-archive.json"))) if os.path.exists(os.path.join(HERE, "news-archive.json")) else {}
    seen, out = set(), []
    for k, lst in a.items():
        if keys and k not in keys: continue
        for it in lst:
            t = it.get("title", "")
            if not t or t in seen or B.NEG.search(t) or NEG2.search(t) or B.BADSRC.search(it.get("source", "")): continue
            if deal and not DEAL.search(t): continue
            seen.add(t); out.append(dict(it, topic=k))
    out.sort(key=lambda x: x.get("dt", ""), reverse=True)
    return out[:n]

def img(seed, pool="switch2", n=2):
    try: return B.pool_pick([pool, "switch2"], seed, n)
    except Exception: return []

def follow(line):
    return f"<aside class='follow reveal'><p><strong>Follow Ray on X</strong></p><p>{E(line)}</p><p><a class='btn sel' href='{B.FOLLOW}' rel='noopener' target='_blank'>𝕏 Follow @RRendalsvik</a></p></aside>"

def emit(rel, title, desc, body, crumbs, graph=None, imgs=None, kind="website"):
    canon = f"{BASE}/{rel}"
    key = rel.split("/")[0]
    og = B.card(f"media/cards/hubs/{key}.webp", title.split(" | ")[0]) or (imgs[0] if imgs else None)
    w(rel + "index.html", B.page(title, B.clip(desc), canon, body, crumbs, og_img=og, graph=graph or [], section="news", images=imgs, lastmod=NOW.isoformat()))
    PAGES.append((canon, TODAY.isoformat())); SRCH.append(dict(t=title.split(" | ")[0], u=f"{P}/{rel}", s=B.clip(desc, 70), k="", p=2))

# ---------- deals ----------
def build_deals():
    items = news_items(None, 40, deal=True)
    imgs = img("deals")
    li = "".join(f"<li><a href='{E(i['source'])}' rel='noopener' target='_blank'>{E(B.fix_title(i['title']) if hasattr(B,'fix_title') else i['title'])}</a> <span class='sources'>{E(i.get('outlet',''))} · {E(i.get('dt','')[:10])}</span></li>" for i in items)
    tips = [("Wishlist first, buy second", "Add games to your My Nintendo Store wishlist and the eShop tells you when a price drops, so the waiting does the work for you."),
            ("Gold Points are small coins with big value", "Digital and physical purchases of first-party games earn My Nintendo Gold Points you can spend on your next game."),
            ("Demos are free test drives", "Many Switch and Switch 2 games have free demos, and save data often carries over to the full game."),
            ("Nintendo Switch Online grows your library quietly", "Classic NES, SNES, Game Boy, N64 and GameCube games join the membership over time at no extra cost."),
            ("Check regional sale weeks", "Big seasonal sales tend to arrive around holidays and Nintendo Direct weeks, so a short wait can mean a sweeter price.")]
    tp = "".join(f"<div class='panel'><h3>{E(a)}</h3><p>{E(b)}</p></div>" for a, b in tips)
    body = (f"<section class='hero reveal'><h1>Nintendo eShop Deals Today</h1><p class='lead'>Small prices, big adventures. Here are the freshest Switch and Switch 2 sales Ray has spotted, gathered from trusted Nintendo news outlets and refreshed through the day.</p></section>"
            + B.gallery(imgs, "eShop deals") +
            f"<section class='reveal'><h2>Latest sales and price drops</h2><ul class='newslist'>{li or '<li>New deals land here every few hours. Check back soon.</li>'}</ul></section>"
            f"<section class='reveal'><h2>Five friendly ways to save on Nintendo games</h2><div class='grid'>{tp}</div></section>"
            + follow("Ray posts the best Nintendo deals on X the moment they go live, so you never miss a sale on a game you love.") +
            f"<p>More: <a href='{P}/releases/'>upcoming release calendar</a> · <a href='{P}/news/eshop-deals/'>eShop deals news</a> · <a href='{P}/answers/'>Nintendo answers</a></p>")
    il = {"@type": "ItemList", "name": "Nintendo eShop deals", "itemListElement": [{"@type": "ListItem", "position": n + 1, "url": i["source"], "name": i["title"]} for n, i in enumerate(items[:20])]}
    emit("deals/", "Nintendo eShop Deals Today: Switch & Switch 2 Sales | RR Plays", "Fresh Nintendo eShop sales and price drops for Switch and Switch 2, plus five friendly ways to save, gathered by Ray from trusted outlets.", body, [("Home", f"{P}/"), ("eShop deals", f"{P}/deals/")], [il], imgs)
    return items

# ---------- releases ----------
def build_releases(cal):
    up = [r for r in cal if r.get("date", "") >= TODAY.isoformat()]
    past = [r for r in cal if r.get("date", "") < TODAY.isoformat()][-10:]
    imgs = img("releases")
    def row(r):
        d = dt.date.fromisoformat(r["date"]); days = (d - TODAY).days
        when = "today" if days == 0 else (f"in {days} days" if days > 0 else d.strftime("%d %b %Y"))
        link = r.get("site_link") or ""
        more = f" <a href='{E(B.unhub(link) if hasattr(B,'unhub') else link)}'>Read more</a>" if link and "grok.bot" not in link else ""
        return f"<li><b>{E(d.strftime('%a %d %b %Y'))}</b> <span class='k'>{E(r.get('kind',''))} · {E(when)}</span> · <strong>{E(r['name'])}</strong>: {E(r.get('verified_fact',''))} <a class='sources' href='{E(r.get('source',''))}' rel='noopener' target='_blank'>source</a>{more}</li>"
    body = (f"<section class='hero reveal'><h1>Nintendo Release Calendar {TODAY.year}–{TODAY.year+1}</h1><p class='lead'>Every great adventure starts with a date on the calendar. Here are the upcoming Nintendo releases, Directs and Nintendo Classics drops, each one checked against an official or trusted source.</p></section>"
            + B.gallery(imgs, "Release calendar") +
            f"<section class='reveal'><h2>Coming up ({len(up)})</h2><ul class='newslist'>{''.join(row(r) for r in up) or '<li>New dates arrive here as soon as Nintendo shares them.</li>'}</ul>"
            f"<p><a class='btn ghost sel' href='{P}/api/releases.ics'>Add to your calendar (.ics)</a> <a class='btn ghost sel' href='{P}/api/releases.json'>JSON</a></p></section>"
            + (f"<section class='reveal'><h2>Recently arrived</h2><ul class='newslist'>{''.join(row(r) for r in past)}</ul></section>" if past else "")
            + follow("Release days are better together. Ray celebrates every launch live on X, with first looks and friendly tips.") +
            f"<p>More: <a href='{P}/deals/'>eShop deals</a> · <a href='{P}/anniversaries/'>Nintendo anniversaries</a> · <a href='{P}/news/release-calendar/'>release news</a></p>")
    ev = [{"@type": "Event", "name": r["name"], "startDate": r["date"], "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode", "eventStatus": "https://schema.org/EventScheduled",
           "location": {"@type": "VirtualLocation", "url": r.get("source", "")}, "description": r.get("verified_fact", ""), "organizer": {"@type": "Organization", "name": "Nintendo", "url": "https://www.nintendo.com/"}} for r in up[:30]]
    emit("releases/", f"Nintendo Release Calendar {TODAY.year}–{TODAY.year+1}: Switch 2 Dates | RR Plays", "Upcoming Nintendo Switch 2 and Switch releases, Directs and Nintendo Classics drops, each date checked against an official source, with a free calendar file.", body, [("Home", f"{P}/"), ("Release calendar", f"{P}/releases/")], ev, imgs)
    # ics
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//RR Plays//Nintendo calendar//EN", "X-WR-CALNAME:Nintendo dates by RR Plays", "CALSCALE:GREGORIAN"]
    for r in up:
        d = r["date"].replace("-", ""); uid = re.sub(r"[^a-z0-9]+", "-", (r.get("event_id") or r["name"]).lower())
        desc = (r.get("verified_fact", "") + " Source: " + r.get("source", "") + " Follow Ray on X: https://x.com/RRendalsvik").replace(",", "\\,").replace(";", "\\;")
        L += ["BEGIN:VEVENT", f"UID:{uid}-{d}@rrplays", f"DTSTAMP:{NOW.strftime('%Y%m%dT%H%M%SZ')}", f"DTSTART;VALUE=DATE:{d}", f"SUMMARY:{r['name'].replace(',', '\\,')}", f"DESCRIPTION:{desc}", f"URL:{BASE}/releases/", "END:VEVENT"]
    L.append("END:VCALENDAR")
    w("api/releases.ics", "\r\n".join(L) + "\r\n")
    return up

# ---------- anniversaries ----------
MIL = (5, 10, 15, 20, 25, 30, 35, 40, 45, 50)
def build_anniv(gs):
    years = [TODAY.year, TODAY.year + 1]
    out = {}
    for y in years:
        lst = [dict(g, age=y - yr(g)) for g in gs if yr(g) and (y - yr(g)) in MIL]
        lst.sort(key=lambda g: (-g["age"], g["title"]))
        out[y] = lst
    imgs = img("anniversaries", "retro")
    secs = []
    for y in years:
        by = {}
        for g in out[y]: by.setdefault(g["age"], []).append(g)
        inner = "".join(f"<h3>{a} years of joy ({len(v)})</h3><ul>" + "".join(f"<li><a href='{P}/{g['franchise']}/{g['slug']}/'>{E(g['title'])}</a> <span class='sources'>{E(g['franchise_name'])} · {yr(g)}</span></li>" for g in v) + "</ul>" for a, v in sorted(by.items(), reverse=True))
        secs.append(f"<section class='reveal'><h2>Nintendo birthdays in {y}</h2>{inner}</section>")
    body = (f"<section class='hero reveal'><h1>Nintendo Anniversaries {years[0]} and {years[1]}</h1><p class='lead'>Old cartridges, brand-new smiles. These are the Nintendo-era games celebrating milestone birthdays, from five-year-olds to golden fifty-year legends, each linked to a full fact page.</p></section>"
            + B.gallery(imgs, "Anniversaries") + "".join(secs)
            + follow("Ray throws a little birthday party on X for every milestone, with memories, fun facts and retro streams.") +
            f"<p>More: <a href='{P}/releases/'>release calendar</a> · <a href='{P}/answers/'>Nintendo answers</a></p>")
    emit("anniversaries/", f"Nintendo Anniversaries {years[0]}–{years[1]}: Milestone Game Birthdays | RR Plays", "Nintendo-era games turning 5, 10, 20, 30, 40 and more this year and next, from Mario and Pokémon to Metroid, Kirby, Mega Man and Castlevania.", body, [("Home", f"{P}/"), ("Anniversaries", f"{P}/anniversaries/")], [], imgs)
    return {str(y): [dict(title=g["title"], franchise=g["franchise"], year=yr(g), age=g["age"], url=g["url"]) for g in out[y]] for y in years}

# ---------- answers (FAQ / AI citation) ----------
def qa_for(g):
    t = g["title"]; qa = []
    if yr(g): qa.append((f"When did {t} come out?", f"{t} first released in {yr(g)}" + (f" on {g['platforms']}." if g['platforms'] else ".")))
    if g["developer"]: qa.append((f"Who made {t}?", f"{t} was developed by {g['developer']}" + (f" and published by {g['publisher']}." if g['publisher'] else ".")))
    sw = g["switch"]
    if sw: qa.append((f"Can I play {t} on Nintendo Switch or Switch 2?", sw if len(sw) > 25 else f"Switch availability: {sw}."))
    if g["genre"]: qa.append((f"What kind of game is {t}?", f"{t} is a {g['genre'].lower()} game in the {g['franchise_name']} series ({g['series']})."))
    if g["facts"]: qa.append((f"What is a fun fact about {t}?", g["facts"][0]))
    return qa

def build_answers(gs):
    idx = []
    for fr, m in B.FR.items():
        sub = [g for g in gs if g["franchise"] == fr]
        if not sub: continue
        allqa, blocks = [], []
        for g in sub:
            qa = qa_for(g)
            if not qa: continue
            allqa += qa
            blocks.append(f"<section class='reveal' id='{E(g['slug'])}'><h2><a href='{P}/{fr}/{g['slug']}/'>{E(g['title'])}</a></h2>" + "".join(f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in qa) + "</section>")
        imgs = img("answers-" + fr, B.FRPOOL.get(fr, ["switch2"])[0])
        n = m["name"]
        body = (f"<section class='hero reveal'><h1>{E(n)} Questions, Answered</h1><p class='lead'>Big questions, quick answers. {len(allqa)} clear, sourced answers about {len(sub)} {E(n)} games: release years, makers, where to play them on Switch and Switch 2, and a fun fact for each.</p></section>"
                + B.gallery(imgs, f"{n} answers") + "".join(blocks)
                + follow(f"Got a {n} question we missed? Ray answers fans on X every day, with tips, trivia and live streams."))
        emit(f"answers/{fr}/", f"{n} Questions Answered: Release Dates, Makers, Switch 2 | RR Plays", f"Quick, sourced answers about every {n} game: when it came out, who made it, how to play it on Switch or Switch 2, plus a fun fact.", body,
             [("Home", f"{P}/"), ("Answers", f"{P}/answers/"), (n, f"{P}/answers/{fr}/")], [B.faq_ld(allqa[:60])], imgs)
        idx.append((fr, n, len(allqa), len(sub)))
    imgs = img("answers")
    tiles = "".join(B.tile(f"{P}/answers/{fr}/", f"{n} answers", f"{q} answers", [f"Release dates, makers and Switch 2 tips for {c} {n} games"], fr=fr) for fr, n, q, c in idx)
    body = (f"<section class='hero reveal'><h1>Nintendo Questions, Answered</h1><p class='lead'>Curious minds, clear answers. Every answer here comes from the same sourced fact sheets that power Ray's game pages, written to be quick to read and easy to trust.</p></section>"
            + B.gallery(imgs, "Answers") + f"<section class='reveal'><div class='grid'>{tiles}</div></section>" + follow("Ray shares a new Nintendo answer on X every day. Follow along and learn something sweet."))
    emit("answers/", "Nintendo Questions Answered: Mario, Pokémon, Kirby and More | RR Plays", "Clear, sourced answers about Mario, Pokémon, Donkey Kong, Kirby, Metroid, Mega Man and Castlevania games, including Switch 2 availability.", body, [("Home", f"{P}/"), ("Answers", f"{P}/answers/")], [], imgs)
    return sum(x[2] for x in idx)


# ---------- Starter Pack (activation): /start/ page + /api/starter.json picks ----------
STARTER_INTRO = {
    "pokemon": "A pocket monster journey that began on a tiny Game Boy screen and now fills a whole Switch 2 world.",
    "mario": "From one red cap on an 8-bit screen to a festival of karts, parties and open worlds, Mario still says yes to joy.",
    "donkey-kong": "The barrel-throwing rival of 1981 became one of Nintendo's warmest heroes, and his jungle keeps growing.",
    "kirby": "A little pink puff with a huge appetite for kindness, as cozy on a Game Boy as on Switch 2.",
    "metroid": "Lonely corridors, brave discoveries: Samus turns quiet exploration into pure wonder, then and now.",
    "mega-man": "Blue Bomber, big heart: tight 8-bit platforming that still feels brand new in today's collections.",
    "castlevania": "Gothic halls and gentle-hearted heroes: a classic castle that welcomes every new adventurer.",
}

def starter_picks(gs):
    out = {}
    for fr in B.FR:
        mine = [g for g in gs if g["franchise"] == fr]
        def how(g): return (g.get("switch") or "").split(".")[0][:90]
        native = sorted([g for g in mine if (g.get("switch") or "").startswith("Native")], key=lambda g: -(yr(g) or 0))
        classic = sorted([g for g in mine if g.get("switch") and not g["switch"].startswith(("Native", "No Switch"))], key=lambda g: (yr(g) or 9999))
        anyg = sorted(mine, key=lambda g: -(yr(g) or 0))
        rel = lambda g: g["url"].replace(BASE, P)
        pack = lambda lst: [dict(t=g["title"], u=rel(g), y=yr(g), how=how(g)) for g in lst[:4]]
        out[fr] = dict(name=B.FR[fr]["name"], hub=f"{P}/{fr}/", switch=pack(native or anyg), classic=pack(classic or anyg))
    return out

def build_start(gs):
    picks = starter_picks(gs)
    wj("api/starter.json", dict(updated=NOW.isoformat(), about="Starter Pack picks by series: games you can play on Nintendo Switch / Switch 2 today, newest first, plus classics in Nintendo Classics or collections.", follow="https://x.com/RRendalsvik", series=picks))
    imgs = img("start")
    cards = []
    for fr, p in picks.items():
        li = "".join(f"<li><a href='{E(g['u'])}'>{E(g['t'])}</a>" + (f" <span class='k'>{g['y']}</span>" if g.get("y") else "") + (f"<br><small>{E(g['how'])}</small>" if g.get("how") else "") + "</li>" for g in (p["switch"][:2] + [x for x in p["classic"][:2] if x not in p["switch"][:2]]))
        cards.append(f"<div class='panel'><h3><a href='{P}/{fr}/'>{E(p['name'])}</a></h3><p>{E(STARTER_INTRO.get(fr, ''))}</p><ul>{li}</ul></div>")
    hook = (f"<section class='reveal' id='starter' data-starter><div class='panel'><h2>Build your Starter Pack in three taps</h2>"
            f"<p>Tell the page where you play, which series makes you smile and what would make your day. You get a tailored path through Ray's guides, release dates and deals, saved right here in your browser for next time.</p>"
            f"<p><a class='btn sel' href='#series-picks'>Browse the picks by series</a></p></div></section>")
    body = (f"<section class='hero reveal'><h1>Your Nintendo <span class='accent'>Starter Pack</span></h1><p class='lead'>Forty years of Nintendo can feel like a mountain, but the first step is a tiny, happy one. Pick a console, a favourite series and a mood, and Ray's network turns into your own little Nintendo corner: the right guide, the next release date and today's best deal, ready when you are.</p></section>"
            + B.gallery(imgs, "Nintendo Starter Pack") + hook
            + f"<section class='reveal' id='series-picks'><h2>Where to start, series by series</h2><p>Each list mixes a game you can play on Nintendo Switch or Switch 2 today with a classic that lives on in Nintendo Classics or a collection, so yesterday's legends and today's adventures sit side by side.</p><div class='grid'>{''.join(cards)}</div></section>"
            + f"<section class='reveal'><h2>What your Starter Pack remembers</h2><div class='grid'>"
            + "".join(f"<div class='panel'><h3>{E(a)}</h3><p>{E(b)}</p></div>" for a, b in [
                ("Your saved games and dates", "Tap Save on any game or Remind me on any release. Your list waits for you, and the dates export straight to your calendar."),
                ("What is new since your last visit", "Come back any time and see the fresh trending pages, the releases coming up and your saved dates that are close."),
                ("Your reading trail", "Pick up exactly where you left off, whether you were on the RR Plays Network or Ray's home page."),
                ("Nothing leaves your browser", "Everything is kept on your own device. No account, no sign-up, and you can start over with one tap.")])
            + "</div></section>"
            + follow("Ray shares the news, deals and cozy streams that match your Starter Pack every day on X @RRendalsvik.")
            + f"<section class='reveal'><h2>Keep exploring</h2><p>See the <a href='{P}/releases/'>release calendar</a>, today's <a href='{P}/deals/'>eShop deals</a>, <a href='{P}/answers/'>quick answers</a> and the <a href='{P}/trending/'>trending now</a> desk, or get <a href='{P}/newsletter/'>Switch 2 Sunday</a> by email.</p></section>")
    emit("start/", "Nintendo Starter Pack: Where to Begin with Mario, Pokémon, Kirby and More | RR Plays", "Where to start with Pokémon, Mario, Donkey Kong, Kirby, Metroid, Mega Man and Castlevania: games to play on Switch and Switch 2 today, classics, release dates and deals, tailored in three taps.", body, [("Home", f"{P}/"), ("Starter Pack", f"{P}/start/")], [], imgs)
    return picks

# ---------- follow landing ----------
def build_follow(up, deals):
    imgs = img("follow")
    nxt = "".join(f"<li><b>{E(r['date'])}</b> {E(r['name'])}</li>" for r in up[:5])
    perks = [("Nintendo news the moment it lands", "Directs, release dates and Switch 2 updates, shared kindly and quickly."),
             ("Deals worth smiling about", "eShop sales and price drops, so your wallet stays as happy as you do."),
             ("Live streams with a cozy crowd", "Relaxed Nintendo play sessions where every newcomer is welcome."),
             ("Trivia, tips and memories", "Little facts that make big favourites feel brand new again.")]
    pk = "".join(f"<div class='panel'><h3>{E(a)}</h3><p>{E(b)}</p></div>" for a, b in perks)
    body = (f"<section class='hero reveal'><h1>Follow Ray on X</h1><p class='lead'>One follow, a whole world of Nintendo joy. @RRendalsvik is where Ray shares news, deals, streams and friendly fan chat every single day.</p>"
            f"<p><a class='btn sel' href='{B.FOLLOW}' rel='noopener' target='_blank' data-j-surface='follow-hero'>𝕏 Follow @RRendalsvik</a></p>"
            f"<p class='k'>Free, all-ages and all Nintendo. A few friendly posts a day, never anything unkind, and you can unfollow anytime.</p></section>"
            + B.gallery(imgs, "Follow Ray") + f"<section class='reveal'><h2>What you get</h2><div class='grid'>{pk}</div></section>"
            + f"<section class='reveal'><h2>How it fits together</h2><ol><li><b>Follow on X:</b> the news, deals and stream alerts arrive in your feed the moment they land.</li><li><b>Join the <a href='https://discord.gg/n2mPDVCrST' rel='noopener' data-j-surface='follow-steps'>Discord hub</a>:</b> chat about the games with a cozy, welcoming crowd.</li><li><b>Read <a href='{P}/newsletter/' data-j-surface='follow-steps'>Switch 2 Sunday</a>:</b> the whole Nintendo week in a few happy minutes.</li><li><b>Build your <a href='{P}/start/' data-j-surface='follow-steps'>Starter Pack</a>:</b> guides, dates and deals tailored to you.</li></ol><p><a class='btn sel' href='{B.FOLLOW}' rel='noopener' target='_blank' data-j-surface='follow-steps'>𝕏 Follow @RRendalsvik</a></p></section>"
            + (f"<section class='reveal'><h2>Coming up soon</h2><ul>{nxt}</ul><p><a href='{P}/releases/'>Full release calendar</a></p></section>" if nxt else "")
            + f"<section class='reveal'><h2>Prefer email?</h2><p>Get the free Switch 2 Sunday newsletter every week.</p>{B.nl_form('Get Switch 2 Sunday')}</section>")
    emit("follow/", "Follow Ray on X: Daily Nintendo News, Deals and Streams | RR Plays", "Follow @RRendalsvik on X for friendly Nintendo news, eShop deals, release dates, trivia and cozy live streams by Ray.", body, [("Home", f"{P}/"), ("Follow Ray", f"{P}/follow/")], [], imgs)

# ---------- feeds ----------
def feeds(items):
    it = items[:50]
    rss = "".join(f"<item><title>{E(i['title'])}</title><link>{E(i['source'])}</link><guid isPermaLink='false'>{E(i['source'])}</guid><category>{E(i['topic'])}</category><pubDate>{B.rfc822(dt.datetime.fromisoformat(i['dt']))}</pubDate><description>{E(i.get('outlet',''))} · via RR Plays Newsstand</description></item>" for i in it if i.get("dt"))
    w("feeds/all.xml", f"<?xml version='1.0' encoding='UTF-8'?>\n<rss version='2.0' xmlns:atom='http://www.w3.org/2005/Atom'><channel><title>RR Plays: every Nintendo headline</title><link>{BASE}/news/</link><atom:link href='{BASE}/feeds/all.xml' rel='self' type='application/rss+xml'/><atom:link rel='hub' href='https://pubsubhubbub.appspot.com/'/><description>All Nintendo topics in one friendly feed, gathered by Ray. Follow @RRendalsvik on X.</description><language>en</language>{rss}</channel></rss>\n")
    jf = {"version": "https://jsonfeed.org/version/1.1", "title": "RR Plays: every Nintendo headline", "home_page_url": f"{BASE}/news/", "feed_url": f"{BASE}/feeds/all.json",
          "authors": [{"name": "Ray", "url": "https://x.com/RRendalsvik"}], "items": [{"id": i["source"], "url": i["source"], "title": i["title"], "date_published": i.get("dt"), "tags": [i["topic"]]} for i in it]}
    wj("feeds/all.json", jf)

def sitemap_and_meta():
    sm = "<?xml version='1.0' encoding='UTF-8'?>\n<urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'>" + "".join(f"<url><loc>{u}</loc><lastmod>{l}</lastmod></url>" for u, l in PAGES) + "</urlset>\n"
    w("sitemap-systems.xml", sm)
    idx = os.path.join(OUT, "sitemap.xml")
    if os.path.exists(idx):
        s = open(idx, encoding="utf-8").read()
        if "sitemap-systems.xml" not in s:
            s = s.replace("</sitemapindex>", f"<sitemap><loc>{BASE}/sitemap-systems.xml</loc><lastmod>{TODAY.isoformat()}</lastmod></sitemap>\n</sitemapindex>")
            open(idx, "w", encoding="utf-8").write(s)
    ll = os.path.join(OUT, "llms.txt")
    if os.path.exists(ll):
        s = open(ll, encoding="utf-8").read()
        s = re.sub(r"\n## Helpful hubs\n.*?(?=\n## |\Z)", "", s, flags=re.S)
        s = s.rstrip() + "\n\n## Helpful hubs\n" + "".join(f"- [{t}]({u})\n" for t, u in [("Nintendo questions answered", f"{BASE}/answers/"), ("Nintendo release calendar", f"{BASE}/releases/"), ("Nintendo eShop deals", f"{BASE}/deals/"), ("Nintendo anniversaries", f"{BASE}/anniversaries/"), ("Follow Ray on X", f"{BASE}/follow/"), ("Open data API (JSON)", f"{BASE}/api/index.json"), ("Every headline feed", f"{BASE}/feeds/all.xml")])
        open(ll, "w", encoding="utf-8").write(s)
    sp = os.path.join(OUT, "search.json")
    if os.path.exists(sp):
        reg = json.load(open(sp, encoding="utf-8")); have = {x["u"] for x in reg}
        reg = [x for x in reg if x["u"] not in {s["u"] for s in SRCH}] + SRCH
        json.dump(reg, open(sp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    op = os.path.join(OUT, "opml.xml")
    if os.path.exists(op):
        s = open(op, encoding="utf-8").read()
        if "feeds/all.xml" not in s:
            s = s.replace("<body>", f'<body><outline type="rss" text="Every Nintendo headline" title="Every Nintendo headline" xmlUrl="{BASE}/feeds/all.xml"/>', 1)
            open(op, "w", encoding="utf-8").write(s)

def api(gs, up, deals, anniv, items, nqa):
    frs = [dict(slug=fr, name=m["name"], site=m["site"], url=f"{BASE}/{fr}/", games=sum(1 for g in gs if g["franchise"] == fr), answers=f"{BASE}/answers/{fr}/") for fr, m in B.FR.items()]
    wj("api/games.json", gs); wj("api/franchises.json", frs); wj("api/releases.json", up)
    wj("api/deals.json", deals); wj("api/anniversaries.json", anniv); wj("api/news.json", items[:100])
    nodes, edges = [], []
    for g in gs:
        gid = f"game:{g['franchise']}/{g['slug']}"; nodes.append(dict(id=gid, label=g["title"], url=g["url"]))
        edges.append((gid, f"franchise:{g['franchise']}", "in_series"))
        if g["developer"]: edges.append((gid, "dev:" + g["developer"], "made_by"))
        if yr(g): edges.append((gid, f"year:{yr(g)}", "released"))
    wj("api/graph.json", dict(nodes=nodes, edges=[dict(s=a, t=b, r=c) for a, b, c in edges]))
    tp = os.path.join(HERE, "data", "trending.json")
    trending = json.load(open(tp)) if os.path.exists(tp) else []
    if not os.path.exists(os.path.join(OUT, "api", "trending.json")): wj("api/trending.json", trending)  # owned by the trend-radar pipeline
    st = dict(updated=NOW.isoformat(), games=len(gs), franchises=len(frs), upcoming=len(up), deals=len(deals), answers=nqa, headlines=len(items), trending=len(trending), follow="https://x.com/RRendalsvik")
    wj("api/status.json", st)
    wj("api/index.json", dict(name="RR Plays open Nintendo data", about="Free, friendly JSON about Nintendo-era games, releases and news by Ray. Please credit RR Plays and link https://x.com/RRendalsvik.",
        endpoints={k: f"{BASE}/api/{k}" for k in ["games.json", "franchises.json", "releases.json", "releases.ics", "deals.json", "anniversaries.json", "news.json", "graph.json", "trending.json", "status.json"]}, updated=NOW.isoformat()))
    return st

HUBS = [("answers/", "Nintendo questions, answered", "Quick, sourced answers for 400+ games"), ("releases/", "Release calendar", "Every upcoming Nintendo date, checked"),
        ("deals/", "eShop deals today", "Small prices, big adventures"), ("anniversaries/", "Nintendo birthdays", "Milestone anniversaries this year and next"),
        ("follow/", "Follow Ray on X", "Daily news, deals and cozy streams")]
def inject_hubs():
    """Internal links: a 'Helpful hubs' row on the home page and the newsstand, replaced in place on every run."""
    sec = "<!--hubs--><section class='reveal' aria-label='Helpful hubs'><h2>Helpful hubs</h2><div class='grid'>" + "".join(B.tile(f"{P}/{u}", t, "Hub", [d]) for u, t, d in HUBS) + "</div></section><!--/hubs-->"
    n = 0
    for rel in ("index.html", "news/index.html", "newsletter/index.html"):
        f = os.path.join(OUT, rel)
        if not os.path.exists(f): continue
        s = open(f, encoding="utf-8").read()
        s = re.sub(r"<!--hubs-->.*?<!--/hubs-->", "", s, flags=re.S)
        if "</main>" in s: s = s.replace("</main>", sec + "\n</main>", 1); n += 1
        open(f, "w", encoding="utf-8").write(s)
    return n

def main():
    gs = games(); cal = calendar(); items = news_items(None, 200)
    deals = build_deals(); up = build_releases(cal); anniv = build_anniv(gs); nqa = build_answers(gs); build_follow(up, deals); build_start(gs)
    feeds(items); st = api(gs, up, deals, anniv, items, nqa); sitemap_and_meta(); inject_hubs()
    B.goatcounter_pass()
    print("systems_site", json.dumps(st), "pages", len(PAGES))

if __name__ == "__main__": main()
