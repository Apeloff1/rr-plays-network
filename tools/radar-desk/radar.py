#!/usr/bin/env python3
"""RR Plays radar desk: free trend signals -> score -> Trending now pages on the RR Plays Network (+ alarm + short links + blog queue).
One command for routine runs:  python3 /workspace/social/radar-pipeline/radar.py run
Flags: --dry (score only, write nothing public), --no-push (build pages locally only)."""
import os, sys, re, json, csv, time, hashlib, subprocess, urllib.request, urllib.parse, urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

ARTICLE_POINT, BREAKING_POINT = 55, 80
MAX_NEW = 8   # new pages per run, so every page gets full care
HOME = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("RR_REPO") or os.path.dirname(os.path.dirname(HOME))  # the checkout this copy lives in
STATE = os.path.join(HOME, "state"); OUTD = os.path.join(HOME, "out"); LOGD = os.path.join(HOME, "logs")
ARTS = os.path.join(STATE, "articles.json")
ALARM = os.path.join(HOME, "alarm.json")
LINKS = os.path.join(STATE, "shared-links-unused.csv")  # CI copy never writes outside the repo
MYLINKS = os.path.join(STATE, "trending-links.csv")
STYLE = "/workspace/social/style/STYLE.md"
XRADAR = "/workspace/social/x-radar/findings.md"
BASE = "https://apeloff1.github.io/rr-plays-network"
OSLO = ZoneInfo("Europe/Oslo")
NOW = datetime.now(timezone.utc)
UA = "Mozilla/5.0 (compatible; RRPlaysRadar/1.0; +https://apeloff1.github.io/rr-plays-network/)"
for d in (STATE, OUTD, LOGD): os.makedirs(d, exist_ok=True)

# ---------- topics (niche) ----------
T = lambda **k: k
TOPICS = {
 "mario-kart": T(name="Mario Kart", lane="mario", fr="mario", rx=r"mario kart", wiki="Mario_Kart", tag="MarioKartWorld", csv=r"kart",
                 then="In 1992 Super Mario Kart raced onto the Super NES with eight drivers and a feather jump", now="today Mario Kart World, a Nintendo Switch 2 launch game from 5 June 2025, turns the whole map into one big road trip"),
 "pokemon": T(name="Pokémon", lane="pokemon", fr="pokemon", rx=r"pok[eé]mon|pikachu", wiki="Pok%C3%A9mon", tag="Pokemon"),
 "donkey-kong": T(name="Donkey Kong", lane="donkey-kong", fr="donkey-kong", rx=r"donkey kong|\bbananza\b|\bdk\b", wiki="Donkey_Kong", tag="DonkeyKong"),
 "kirby": T(name="Kirby", lane="kirby", fr="kirby", rx=r"\bkirby", wiki="Kirby_(series)", tag="Kirby"),
 "metroid": T(name="Metroid", lane="metroid", fr="metroid", rx=r"metroid|\bsamus\b", wiki="Metroid", tag="Metroid"),
 "mega-man": T(name="Mega Man", lane="mega-man", fr="mega-man", rx=r"mega ?man|rockman", wiki="Mega_Man", tag="MegaMan"),
 "castlevania": T(name="Castlevania", lane="castlevania", fr="castlevania", rx=r"castlevania", wiki="Castlevania", tag="Castlevania"),
 "mario": T(name="Mario", lane="mario", fr="mario", rx=r"\bmario\b|\bluigi|\bpeach\b|\bbowser|\byoshi", wiki="Mario_(franchise)", tag="SuperMario"),
 "zelda": T(name="Zelda", lane="zelda", rx=r"zelda|hyrule|\blink's\b", wiki="The_Legend_of_Zelda", tag="Zelda",
            then="In 1986 The Legend of Zelda opened a hand-drawn map of Hyrule on the Famicom Disk System, and the NES release came in that famous gold cartridge", now="today Breath of the Wild and Tears of the Kingdom have Nintendo Switch 2 Editions, so the same sense of wonder runs on the newest hardware"),
 "animal-crossing": T(name="Animal Crossing", lane="more-nintendo", rx=r"animal crossing", wiki="Animal_Crossing", tag="AnimalCrossing",
            then="In 2001 Animal Crossing began as a cosy village life on the Nintendo 64 in Japan", now="today islanders still share mornings in Animal Crossing: New Horizons on Switch and Switch 2"),
 "splatoon": T(name="Splatoon", lane="more-nintendo", rx=r"splatoon", wiki="Splatoon", tag="Splatoon",
            then="In 2015 Splatoon splashed onto the Wii U with ink, squids and a lot of colour", now="today Splatoon 3 keeps the turf wars friendly on Switch and Switch 2"),
 "smash": T(name="Super Smash Bros.", lane="more-nintendo", rx=r"smash bros", wiki="Super_Smash_Bros.", tag="SmashBros",
            then="In 1999 Super Smash Bros. brought a small cast of Nintendo friends together on the Nintendo 64", now="today Super Smash Bros. Ultimate gathers everyone, as its tagline says, on Switch and Switch 2"),
 "fire-emblem": T(name="Fire Emblem", lane="more-nintendo", rx=r"fire emblem", wiki="Fire_Emblem", tag="FireEmblem",
            then="In 1990 Fire Emblem began as a strategy story on the Famicom", now="today Fire Emblem tactics live on Nintendo Switch and Switch 2"),
 "pikmin": T(name="Pikmin", lane="more-nintendo", rx=r"pikmin", wiki="Pikmin", tag="Pikmin",
            then="In 2001 Pikmin let a tiny captain lead tiny helpers on the GameCube", now="today Pikmin 4 brings that small-but-mighty teamwork to Switch and Switch 2"),
 "xenoblade": T(name="Xenoblade", lane="more-nintendo", rx=r"xenoblade", wiki="Xenoblade_Chronicles", tag="Xenoblade",
            then="In 2010 Xenoblade Chronicles opened a world on the backs of two giant titans on the Wii", now="today the series lives on Switch and Switch 2"),
 "disgaea": T(name="Disgaea", lane="more-nintendo", rx=r"disgaea|nippon ichi|\bnis america\b", wiki="Disgaea", tag="Disgaea",
            then="In 2003 Disgaea: Hour of Darkness brought Laharl and his Prinnies to life", now="today Disgaea keeps its big-number fun going on Nintendo Switch and Switch 2"),
 "nintendo-direct": T(name="Nintendo Direct", lane="nintendo-direct", rx=r"nintendo direct|\bdirect\b|partner showcase|indie world", wiki="Nintendo_Direct", tag="NintendoDirect",
            then="Back in 2011 the first Nintendo Direct was a small, friendly video message from Nintendo", now="today a Direct is a moment players around the world watch together, live"),
 "retro": T(name="Nintendo Classics", lane="retro", rx=r"switch online|nintendo classics|gamecube|game boy advance|\bsnes\b|\bn64\b|nintendo 64", wiki="Nintendo_Switch_Online", tag="NintendoSwitchOnline",
            then="In 2018 Nintendo Switch Online opened with a shelf of NES favourites", now="today the Nintendo Classics library reaches all the way to GameCube games on Nintendo Switch 2 with the Expansion Pack"),
 "eshop-deals": T(name="eShop deals", lane="eshop-deals", rx=r"\beshop\b.*\b(sale|deal|discount)|\b(sale|deal|discount)s?\b.*\b(switch|nintendo|eshop)\b|% off", wiki=None, tag="eShop",
            then="In 2011 the Nintendo eShop opened its doors on the 3DS", now="today eShop sales on Switch and Switch 2 let one small budget stretch into several adventures"),
 "switch-2": T(name="Switch 2", lane="switch-2", rx=r"switch 2|switch2|system update|firmware|gamechat|joy-con", wiki="Nintendo_Switch_2", tag="NintendoSwitch2",
            then="In 2017 the first Nintendo Switch clicked its Joy-Con into place", now="since 5 June 2025 Nintendo Switch 2 carries that same couch-to-anywhere idea further"),
}
ORDER = ["mario-kart", "pokemon", "donkey-kong", "kirby", "metroid", "mega-man", "castlevania", "zelda", "animal-crossing", "splatoon", "smash", "fire-emblem", "pikmin", "xenoblade", "disgaea", "mario", "nintendo-direct", "retro", "eshop-deals", "switch-2"]
ETYPES = [
 ("direct", r"nintendo direct|partner showcase|indie world|\bdirect\b"),
 ("demo", r"\bdemo\b|game trial|free trial"),
 ("dlc", r"\bdlc\b|expansion pass|add-on|season pass|\bwave \d|free content|new content"),
 ("update", r"\bupdate\b|\bversion \d|\bver\.? ?\d|\bpatch notes\b|system update|firmware"),
 ("trailer", r"\btrailer\b|\bteaser\b|first look|\bgameplay\b|overview"),
 ("release", r"out now|available now|available today|launch(es|ed)?\b|release date|\breleases?\b|arrives|coming to|pre-?order"),
 ("sale", r"\bsale\b|\bdeals?\b|discount|% off|price cut"),
 ("milestone", r"\bmillion\b|best-?selling|\brecord\b|\bcharts?\b|famitsu|circana|\bsold\b"),
 ("anniversary", r"anniversary|years ago|birthday"),
]
EPHRASE = {"direct": "Direct moment", "demo": "free demo", "dlc": "new content", "update": "update", "trailer": "new trailer", "release": "release news",
           "sale": "eShop sale", "milestone": "big milestone", "anniversary": "anniversary", "news": "news"}
EHOOK = {"direct": "how to watch and what to do next", "demo": "how to try it today", "dlc": "how to get it and where to start", "update": "what changed and how to grab it",
         "trailer": "what we saw and where to watch", "release": "where to get it and how to prepare", "sale": "how to make the most of it", "milestone": "what it means for players",
         "anniversary": "how to celebrate and play it today", "news": "what it means and how to jump in"}

BLOCK = re.compile(r"\b(rumou?rs?|leak(s|ed)?|reportedly|allegedly|insider|datamin\w*|lawsuit|sued|layoffs?|delay(s|ed)?|cancel\w*|controvers\w*|backlash|outrage|scalp\w*|stock price|crypto|nfts?|casino|gambl\w*|betting|politic\w*|election|tariffs?|price (hike|increase|rise)|reviews?|impressions|ranked|ranking|worst|hands-on|preview|vs\.?|versus|opinion|should|why|death|dead|died|dies|rip|kill\w*|guns?|horror|zombies?|mature|nsfw|piracy|pirat\w*|emulat\w*|hack\w*|banned|bugs?|glitch\w*|crash\w*|broken|fail\w*|disappoint\w*|problems?|issues?|complain\w*|angry|hate|darkest|blood\w*|demons?|war|warfare|gore|terror\w*|evil|sinister|slasher|shooter|assassin\w*|mrbeast|beast games|stocks?|share price|investors?|earnings|lowest price ever)\b|18\+", re.I)
EVERGREEN = re.compile(r"\b(upcoming|best|top \d+|every|list of|guide|walkthrough|how to|tips|explained|goty|game of the year|it's mine|my favou?rite|we played|ranking|tier list|all the|everything we know|biggest)\b", re.I)
MATURE = re.compile(r"aliens|warframe|resident evil|silent hill|call of duty|mortal kombat|\bdoom\b|bloodborne|elden ring|dark souls|cyberpunk|witcher|hitman|\bgta\b|grand theft|into the dead|dying light|stellar blade|metal gear|ninja gaiden|devil may cry|mortal|dead space|outlast|dead by daylight|five nights", re.I)
OFFICIAL = re.compile(r"^(nintendo( of america| uk| of europe| co\.?,? ltd\.?)?|nintendo\.com|my nintendo|the pok[eé]mon company|pokemon\.com|pok[eé]mon|nintendo life official)$", re.I)
OFFDOM = re.compile(r"(^|\.)(nintendo\.com|nintendo\.co\.jp|nintendo\.co\.uk|nintendo\.eu|pokemon\.com|youtube\.com/watch)", re.I)

def get(url, timeout=12, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=dict({"User-Agent": UA}, **(headers or {})))
    with urllib.request.urlopen(req, timeout=timeout) as r: return r.read()

def pdate(s):
    if not s: return None
    try:
        d = parsedate_to_datetime(s)
    except Exception:
        try: d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception: return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)

def clean(s): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or "")).strip()

# ---------- signals ----------
OUTLET_FEEDS = [("Nintendo Life", "https://www.nintendolife.com/feeds/latest"), ("My Nintendo News", "https://mynintendonews.com/feed/"),
                ("GoNintendo", "https://www.gonintendo.com/feeds/stories"), ("Nintendo Everything", "https://nintendoeverything.com/feed/"),
                ("NintendoSoup", "https://nintendosoup.com/feed/")]
YT = [("Nintendo of America", "UCGIY_O-8vW4rfX98KlMkvRg"), ("Nintendo", "UCkH3CcMfqww9RsZvPRPkAJA"), ("The Pokémon Company", "UCFctpiB_Hnlk3ejWfHqSm6Q")]
GN_Q = ["Nintendo Switch 2", "Nintendo Direct", "Pokémon", "Mario Kart World", "Super Mario", "Donkey Kong Bananza", "Kirby Nintendo", "Metroid", "Mega Man",
        "Castlevania", "Zelda Nintendo", "Animal Crossing", "Nintendo Switch Online", "eShop sale Nintendo", "Disgaea", "Splatoon OR Pikmin OR \"Fire Emblem\" OR Xenoblade OR \"Smash Bros\""]
TRENDS_GEO = ["US", "GB", "JP", "DE", "NO", "MX", "BR", "FR"]

def rss_items(raw, outlet=None):
    out = []
    try: root = ET.fromstring(raw)
    except Exception: return out
    ns = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/", "yt": "http://www.youtube.com/xml/schemas/2015"}
    for it in root.iter("item"):
        src = it.find("source")
        title = clean(it.findtext("title"))
        o = outlet or (src.text.strip() if src is not None and src.text else "")
        if not outlet and o and title.endswith(" - " + o): title = title[: -len(o) - 3]
        out.append(dict(title=title, link=(it.findtext("link") or "").strip(), outlet=o, dt=pdate(it.findtext("pubDate")),
                        src_url=(src.get("url") if src is not None else ""), desc=clean(it.findtext("description"))[:400]))
    for e in root.findall("a:entry", ns):
        title = clean(e.findtext("a:title", default="", namespaces=ns))
        link = e.find("a:link", ns); vid = e.findtext("yt:videoId", default="", namespaces=ns)
        st = e.find("m:group/m:community/m:statistics", ns)
        out.append(dict(title=title, link=link.get("href") if link is not None else "", outlet=outlet or "", dt=pdate(e.findtext("a:published", default="", namespaces=ns)),
                        video=vid, views=int(st.get("views")) if st is not None and st.get("views", "").isdigit() else 0, desc=""))
    return out

def job(kind, label, url):
    try:
        for i in range(3):
            try: raw = get(url); break
            except urllib.error.HTTPError as he:
                if he.code != 429 or i == 2: raise
                time.sleep(2 + 3 * i)
        if kind == "trends":
            root = ET.fromstring(raw); res = []
            for it in root.iter("item"):
                tr = it.find("{https://trends.google.com/trending/rss}approx_traffic")
                n = int(re.sub(r"\D", "", tr.text or "0") or 0) if tr is not None else 0
                news = " ".join(clean(x.text) for x in it.iter("{https://trends.google.com/trending/rss}news_item_title"))
                res.append(dict(q=clean(it.findtext("title")), traffic=n, news=news, geo=label))
            return kind, label, res
        if kind == "wiki":
            d = json.loads(raw); v = [x["views"] for x in d.get("items", [])]
            return kind, label, v
        return kind, label, rss_items(raw, None if kind == "gn" else label)
    except Exception as ex:
        return kind, label, {"error": str(ex)[:120]}

def collect():
    jobs = [("outlet", n, u) for n, u in OUTLET_FEEDS] + [("yt", n, f"https://www.youtube.com/feeds/videos.xml?channel_id={c}") for n, c in YT]
    jobs += [("gn", q, "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": q + " when:2d", "hl": "en-US", "gl": "US", "ceid": "US:en"})) for q in GN_Q]
    jobs += [("trends", g, f"https://trends.google.com/trending/rss?geo={g}") for g in TRENDS_GEO]
    end = (NOW - timedelta(days=1)).strftime("%Y%m%d"); start = (NOW - timedelta(days=9)).strftime("%Y%m%d")
    jobs += [("wiki", k, f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{t['wiki']}/daily/{start}/{end}") for k, t in TOPICS.items() if t.get("wiki")]
    with ThreadPoolExecutor(12) as ex: res = list(ex.map(lambda j: job(*j), jobs))
    sig = dict(items=[], trends=[], wiki={}, errors=[])
    for kind, label, data in res:
        if isinstance(data, dict) and "error" in data: sig["errors"].append(f"{kind}:{label}:{data['error']}"); continue
        if kind == "trends": sig["trends"] += data
        elif kind == "wiki": sig["wiki"][label] = data
        else:
            for it in data: it["kind"] = kind; it["official"] = kind == "yt" or bool(OFFICIAL.match(it.get("outlet", "") or "")) or bool(OFFDOM.search(it.get("src_url", "") or ""))
            sig["items"] += data
    return sig

def xradar_mentions():
    """Browser bots log X Radar finds to findings.md (X API has no credits). Count recent topic mentions."""
    c = {}
    if not os.path.exists(XRADAR): return c
    days = {(NOW.astimezone(OSLO) - timedelta(days=i)).strftime("%Y-%m-%d") for i in (0, 1)}
    for line in open(XRADAR, encoding="utf-8", errors="ignore"):
        if not any(d in line for d in days): continue
        for k in ORDER:
            if re.search(TOPICS[k]["rx"], line, re.I): c[k] = c.get(k, 0) + 1; break
    return c

def heatmap():
    for p in (os.path.join(REPO, "data", "heatmap", "x.json"), "/workspace/social/heatmap/x.json"):
        if os.path.exists(p):
            try: return json.load(open(p, encoding="utf-8"))
            except Exception: pass
    return None

def heat_hint(hm, when):
    if not hm: return dict(boost=0, note="no heatmap yet")
    lo = when.astimezone(OSLO); wd = lo.strftime("%a"); day = lo.strftime("%Y-%m-%d")
    w = hm.get("weekday", {}).get(wd, {}); idx = w.get("index", 100)
    hint = next((h for h in hm.get("autoblogger_hints", []) if h.get("date") == day), None)
    dps = (hint or {}).get("best_dayparts") or sorted(hm.get("daypart", {}), key=lambda k: -hm["daypart"][k].get("index", 0))[:2]
    windows = [f"{d} {hm.get('meta', {}).get('dayparts', {}).get(d, '')}".strip() for d in dps]
    boost = max(0, min(5, round((idx - 90) / 5)))
    return dict(boost=boost, weekday=wd, weekday_index=idx, best_windows_oslo=windows, formats=(hint or {}).get("suggested_format", ["media"]), day_topics=(hint or {}).get("topics", []))

# ---------- classify + score ----------
def topic_of(title):
    for k in ORDER:
        if re.search(TOPICS[k]["rx"], title, re.I):
            if k == "nintendo-direct" and not re.search(r"nintendo|direct|showcase|indie world", title, re.I): continue
            return k
    return None

def etype_of(title):
    for e, rx in ETYPES:
        if re.search(rx, title, re.I): return e
    return "news"

def norm(t): return re.sub(r"[^a-z0-9]+", "", t.lower())[:70]

def score(sig, hm, xr):
    cut = NOW - timedelta(hours=48)
    STOP = set("the a an and or of to in on for with is are be new now its it at by from this that you your nintendo switch game games gets get out more first today has have will all".split())
    def toks(t): return {w for w in re.findall(r"[a-z0-9]+", t.lower().replace("é", "e")) if len(w) > 2 and w not in STOP}
    per_topic = {}
    for it in sig["items"]:
        if not it.get("title") or not it.get("dt") or it["dt"] < cut or it["dt"] > NOW + timedelta(hours=2): continue
        if BLOCK.search(it["title"]) or MATURE.search(it["title"]) or EVERGREEN.search(it["title"]) or BLOCK.search(it.get("outlet", "")): continue
        k = topic_of(it["title"])
        if k: per_topic.setdefault(k, []).append(it)
    clusters = {}; topic_load = {k: len({norm(i["title"]) for i in v if i["dt"] > NOW - timedelta(hours=24)}) for k, v in per_topic.items()}
    for k, its in per_topic.items():
        stories = []
        for it in sorted(its, key=lambda i: (not i["official"], i["dt"])):
            tk = toks(it["title"]) - toks(TOPICS[k]["name"])
            best = None
            for st in stories:
                inter = len(tk & st["tok"]); j = inter / max(1, min(len(tk), len(st["tok"])))
                if inter >= 2 and j >= 0.34: best = st; break
            if best is None: stories.append(dict(tok=set(tk), items=[it], seen={norm(it["title"])}))
            elif norm(it["title"]) not in best["seen"]:
                best["items"].append(it); best["seen"].add(norm(it["title"]))
        for st in stories:
            lead = st["items"][0]
            e = "sale" if k == "eshop-deals" else etype_of(" ".join(i["title"] for i in st["items"][:3]))
            sigw = "-".join(sorted(toks(lead["title"]) - toks(TOPICS[k]["name"]), key=lambda w: (-len(w), w))[:2]) or "story"
            clusters[f"{k}|{e}|{sigw}"] = dict(topic=k, etype=e, items=st["items"], lead=lead)
    out = []
    for key, c in clusters.items():
        t = TOPICS[c["topic"]]; its = [c["lead"]] + sorted([i for i in c["items"] if i is not c["lead"]], key=lambda i: i["dt"], reverse=True)
        outlets = {(i.get("outlet") or "?").lower() for i in its}
        age = (NOW - max(i["dt"] for i in its)).total_seconds() / 3600
        parts = {}
        parts["coverage"] = min(35, 9 * len(outlets) - 4)
        parts["fresh"] = 20 if age < 3 else 16 if age < 6 else 12 if age < 12 else 8 if age < 24 else 4
        parts["official"] = 15 if any(i["official"] for i in its) else 0
        vph = max([i.get("views", 0) / max(1, (NOW - i["dt"]).total_seconds() / 3600) for i in its if i.get("video")] or [0])
        parts["video_velocity"] = 15 if vph > 20000 else 10 if vph > 5000 else 5 if vph > 1000 else 0
        tr = [x for x in sig["trends"] if re.search(t["rx"], x["q"] + " " + x["news"], re.I)]
        parts["search_trend"] = (15 if max(x["traffic"] for x in tr) >= 50000 else 10) if tr else 0
        wv = sig["wiki"].get(c["topic"]) or []
        if len(wv) >= 4:
            base = sum(wv[:-1]) / max(1, len(wv) - 1); ratio = wv[-1] / max(1, base)
            parts["wiki_spike"] = 10 if ratio >= 2 else 5 if ratio >= 1.4 else 0
        parts["x_radar"] = min(10, 5 * xr.get(c["topic"], 0))
        parts["topic_heat"] = min(4 if c["topic"] == "switch-2" else 10, 2 * max(0, topic_load.get(c["topic"], 0) - 1))
        parts["event"] = 5 if c["etype"] in ("direct", "release", "trailer", "dlc", "demo", "update") else 0
        hh = heat_hint(hm, NOW); parts["heatmap"] = min(8, hh["boost"] + (3 if c["topic"] in hh.get("day_topics", []) else 0))
        s = min(100, sum(parts.values()))
        out.append(dict(key=key, topic=c["topic"], etype=c["etype"], score=s, parts=parts, outlets=sorted(outlets), items=its[:12], vph=round(vph), trends=[x["q"] for x in tr][:5], heat=hh, age_h=round(age, 1)))
    out.sort(key=lambda x: -x["score"])
    return out

# ---------- writing (house style: positive, heartfelt juxtaposition, abundantly helpful) ----------
def csv_rows(fr):
    p = os.path.join(REPO, "data", f"{fr}.csv")
    if not os.path.exists(p): return []
    return list(csv.DictReader(open(p, encoding="utf-8")))

def yr(r):
    for k in ("release_year_jp", "release_year_na", "release_year_eu"):
        try: return int(str(r.get(k, ""))[:4])
        except Exception: pass
    return None

def history(tkey):
    t = TOPICS[tkey]; fr = t.get("fr")
    rows = [r for r in csv_rows(fr) if yr(r)] if fr else []
    if t.get("csv"): rows = [r for r in rows if re.search(t["csv"], r["title"], re.I)] or rows
    rel = [r for r in rows if (r.get("release_status") or "released").lower().startswith("released") and yr(r) <= NOW.year]
    first = min(rel, key=yr) if rel else None; last = max(rel, key=yr) if rel else None
    play = [r for r in rel if r.get("switch_availability") and not re.match(r"\s*(no\b|not\b|none|unknown)", r["switch_availability"], re.I)]
    return dict(rows=rows, first=first, last=last, count=len(rows), play=play)

def original_platform(r):
    """First-launch platform only. data/<franchise>.csv has no dedicated original-platform field, and
    platforms_original lists the launch platform first, followed by later ports (e.g. "Nintendo Entertainment System,
    PlayStation, Mobile phone (BREW), Android, iOS"), so only the first entry is named."""
    if not r: return "its first system"
    for k in ("platform_original", "original_platform", "launch_platform", "first_platform"):
        v = (r.get(k) or "").strip()
        if v: return v
    p = (r.get("platforms_original") or "").strip()
    if not p: return "its first system"
    p = p.replace("Java Platform, Micro Edition", "Java Platform Micro Edition")   # one platform name that contains a comma
    first = re.split(r"\s*[,;]\s*", p)[0].strip()
    first = re.sub(r"\s*\([^)]*\)\s*$", "", first).strip()
    return first or "its first system"

def story_game(hl, name):
    """The game a trending headline is about: the headline without its outlet suffix or trailing punctuation."""
    g = re.sub(r"\s+[|\u2013\u2014-]\s+[^|\u2013\u2014-]{2,40}$", "", clean(hl)).strip(" .:–-—")
    return g or name

def h8(s): return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)
def pick(lst, seed): return lst[h8(seed) % len(lst)]

TIPS = {
 "direct": [("Watch it live, or catch the replay", "Nintendo streams every Direct on its official YouTube channel and on nintendo.com, and the video stays up afterwards, so you can rewatch any announcement at your own pace."),
            ("Check the time in your zone", "Nintendo announces the start time ahead of each Direct. Convert it to your own time zone (here in Norway that is CET) and set a reminder so you are on the couch for the first second."),
            ("Peek at the eShop right after", "Demos, updates and surprise releases often appear in the Nintendo eShop as soon as a Direct ends, so it is worth a look once the credits roll."),
            ("Build a wishlist", "Add the games you liked to your Nintendo eShop wishlist. It keeps your favourites in one place for when they launch or go on sale.")],
 "update": [("How to update in a few seconds", "On the HOME Menu, highlight the game, press the + or − button, choose Software Update, then Via the Internet. Your save data stays on your system."),
            ("Read the official notes", "Nintendo's support site lists the notes for its games' updates, so you know exactly what is new before you jump back in."),
            ("Make room first", "If the download pauses, check System Settings > Data Management to see your free space and archive a game you are not playing right now."),
            ("Try the new bits first", "Jump straight to whatever the update added. A fresh mode or track is the best excuse to invite a friend back in.")],
 "release": [("Check the eShop page", "The game's Nintendo eShop page shows the release date, file size, languages and age rating, which is handy for families."),
             ("Pre-purchase and pre-load", "Many eShop games can be bought before launch and downloaded early, so they are ready the moment the clock strikes."),
             ("Free up space", "Look in System Settings > Data Management before launch day so the download never has to wait."),
             ("Start with the basics", "Play the opening hour slowly. Most Nintendo games teach their best tricks gently at the start.")],
 "trailer": [("Watch on the official channel", "The full-quality version lives on Nintendo's official YouTube channel. Full screen and a pause button reveal lovely little details."),
             ("Look for the date and platform", "The last seconds of a trailer usually show the release window and the systems it is coming to."),
             ("Wishlist it", "Add the game to your Nintendo eShop wishlist once its page goes up, so it waits for you on launch day."),
             ("Share the moment", "Trailers are more fun together. Send it to the friend you play co-op with.")],
 "sale": [("Check the end date", "Every Nintendo eShop sale page shows when the price ends, so you can plan without rushing."),
          ("Use your wishlist", "Games on your eShop wishlist are the easiest to spot when they drop in price."),
          ("Try before you buy", "Many games have free demos in the eShop, which is a lovely way to be sure."),
          ("Prices differ by region", "Sale prices and dates can be different in each country's eShop, so check the store for your own region.")],
 "dlc": [("Where to find it", "Open the game's Nintendo eShop page and look for its add-on content section."),
         ("Update the base game first", "New content usually needs the latest version of the game, so update before you start."),
         ("Ease back in", "If it has been a while, replay a familiar level first to warm up your hands."),
         ("Bring a friend", "New content is a perfect reason for a co-op evening.")],
 "demo": [("Download it free", "Find the demo on the game's Nintendo eShop page and download it at no cost."),
          ("Check what carries over", "Some demos let progress carry into the full game. The eShop page says if it does."),
          ("Play a little, then decide", "A short session is enough to feel the controls and see if it is your kind of adventure."),
          ("Wishlist it", "If you smiled while playing, add it to your wishlist so you remember on launch day.")],
 "milestone": [("Join the celebration", "Big milestones mean lots of new players. It is a lovely time to share a favourite tip with someone just starting."),
               ("Find the hidden gems", "Popular series often have smaller entries that are just as charming. Our series pages list every one."),
               ("Play together", "Many of these games shine in local co-op, so hand a friend the second controller."),
               ("Keep up with what is next", "Milestones are often followed by new updates and events. Follow the news desk for the next step.")],
 "anniversary": [("Play the original today", "Many classics are on Nintendo Switch and Switch 2 through Nintendo Switch Online and its Nintendo Classics library."),
                 ("Then play the newest one", "Playing the first and newest games side by side is the sweetest way to feel how far a series has come."),
                 ("Share your first memory", "Ask a friend which game was their first. Those stories are half the fun of an anniversary."),
                 ("Look for celebrations", "Anniversaries often bring events or sales, so keep an eye on the eShop and the news desk.")],
 "news": [("Read the original story", "Each headline on this page links straight to its source, so you get the details first-hand."),
          ("Follow the topic", "Subscribe to this lane's RSS feed and new stories land in your reader the moment they are explained here."),
          ("See where to play", "Our series pages show where each game can be played today on Nintendo Switch and Switch 2."),
          ("Talk about it live", "Ray reacts to Nintendo news live on X @RRendalsvik, and friendly questions are always welcome.")],
}
MEANING = {
 "direct": "A Direct is the moment the year ahead takes shape. For players it means fresh dates to mark, games to wishlist and, often, something to download tonight.",
 "update": "An update means the game you already own just grew a little. Same cartridge or download, more to enjoy.",
 "release": "A release means a new adventure is ready to start. A little preparation (space, a pre-load, a free evening) makes day one feel wonderful.",
 "trailer": "A trailer is a promise of what is coming. It is the best time to learn the basics, so you are ready when the game arrives.",
 "sale": "A sale means a smaller price for a big adventure, a gentle way to try something new.",
 "dlc": "New content means more of a world you already love, and a reason to bring friends back together.",
 "demo": "A demo means you can try before you decide, at no cost, from your own couch.",
 "milestone": "A milestone means many more players are joining in, so there are more friends to play and swap tips with.",
 "anniversary": "An anniversary is a chance to look back with a smile and play the classic and the newest side by side.",
 "news": "Fresh news means more to look forward to. The headlines below link to every original source.",
}

def oslo(dt): return dt.astimezone(OSLO)

def seo_headline(hl):
    """Story-specific page title (18 Dec 2026): the lead headline, cleaned, instead of a generic lane title shared by many pages."""
    import html as _html
    h = _html.unescape(hl or "").strip()
    h = re.sub(r"\s+[#＃][A-Za-z_]\w*", "", h)
    h = re.sub(r"\s+", " ", h).strip(" -–—|:")
    if len(h) < 25 or re.search(r"\b(fan ?art|sketch|drawing|uncensored)\b", h, re.I): return ""
    # Keep the whole headline. A title cut off with "…" reads as broken to readers.
    if len(h) > 140:
        h = h[:140].rsplit(" ", 1)[0].rstrip(" -–—|:,")
    return h

def write_article(c, existing=None):
    t = TOPICS[c["topic"]]; e = c["etype"]; lane = t["lane"]; name = t["name"]
    lead = c["items"][0]; hl = lead["title"]; outlet = lead.get("outlet") or "the source"
    lo = oslo(NOW); stamp = lo.strftime("%-d %b %Y")
    sigw = c["key"].split("|")[2] if c["key"].count("|") >= 2 else e
    slug = existing["slug"] if existing else f"{c['topic']}-{sigw}-{lo.strftime('%b%d').lower()}"
    hist = history(c["topic"])
    then_now = []
    if hist["first"] and hist["last"] and not t.get("then"):
        f, l = hist["first"], hist["last"]
        # first-launch platform only; "now" names the trending headline game, never the newest spin-off or a franchise-wide count
        then_now.append(f"In {yr(f)}, {f['title']} arrived on {original_platform(f)}. Today, {story_game(hl, name)} carries the same spark. A small start and a big family, and both are loved.")
    if t.get("then"):
        then_now.append(f"{t['then']}; {t['now']}.")
    then_now.append(pick([f"Then, news like this travelled by magazine and playground chat. Now {len(c['outlets'])} outlets are sharing it within hours, and you can catch up in a minute right here.",
                          f"Then, a single screenshot could keep a whole school talking for a week. Now the whole community is sharing this story together, across {len(c['outlets'])} outlets.",
                          f"Then, we waited for the next magazine. Now the news reaches every player at once, and {len(c['outlets'])} outlets are already sharing this one."], slug))
    if hist["play"]:
        g = pick(hist["play"], slug + "p")
        then_now.append(f"Want to feel the then and the now yourself? {g['title']} ({yr(g)}) is playable today: {g['switch_availability']}.")
    tips = [dict(h=a, p=b) for a, b in TIPS.get(e, TIPS["news"])]
    meaning = [MEANING.get(e, MEANING["news"]), f"For {name} fans it is a lovely reason to revisit a favourite, try something new, and share the moment with a friend."]
    quick = [f"What: {hl} ({outlet}).", f"Who is sharing it: {len(c['outlets'])} outlet{'s' if len(c['outlets']) != 1 else ''}" + (", including an official Nintendo source." if any(i['official'] for i in c['items']) else "."),
             f"First spotted: {oslo(min(i['dt'] for i in c['items'])).strftime('%-d %b, %H:%M')} Oslo time.", f"Best next step: {EHOOK.get(e, EHOOK['news'])}, below."]
    has_official = any(i.get("official") for i in c["items"])
    ver_note = "Confirmed on an official Nintendo source." if has_official else f"Reported by {outlet} ({len(c['outlets'])} outlet{'s' if len(c['outlets']) != 1 else ''}); awaiting direct confirmation on Nintendo's official page."
    limits = [
        ver_note,
        f"Verified {stamp} (Europe/Oslo). Check your regional Nintendo eShop or official Nintendo page for local edition, patch, and release-window details before acting.",
        "Details not stated in the linked primary source(s) below remain unconfirmed.",
    ]
    day = oslo(lead["dt"]).strftime("%-d %b %Y") if lead.get("dt") else stamp
    if has_official:
        leads = [
            f"{outlet} has shared “{hl}” ({day}). It comes from an official Nintendo source, and every source for this story is linked below.",
            f"Good news for {name} fans: “{hl}”, shared by {outlet} on {day}. Below you will find the sources, a little history, and friendly tips for enjoying it.",
        ]
    else:
        leads = [
            f"{outlet} reported “{hl}” on {day}. Nintendo has not posted about it on its official channels yet, so the linked sources below are the place to read the details.",
            f"{name} fans are talking about “{hl}”, reported by {outlet} on {day}. Every source is linked below, together with a little history and friendly tips.",
        ]
    headlines = [dict(title=i["title"], link=i["link"], outlet=i.get("outlet", ""), dt=i["dt"].isoformat()) for i in c["items"][:8] if i.get("link")]
    play_today = []
    if t.get("fr") and hist["play"]:
        seen = set()
        for r in sorted(hist["play"], key=yr):
            if r["slug"] in seen: continue
            seen.add(r["slug"]); play_today.append(dict(fr=t["fr"], slug=r["slug"], title=r["title"], year=yr(r), why=(lambda h: h if len(h) <= 120 else h[:117].rsplit(" ", 1)[0] + "…")(r.get("hook") or "")))
        play_today = [play_today[0]] + play_today[-3:] if len(play_today) > 4 else play_today
    faq = [(f"What is trending in {name} today?", f"{outlet} shares “{hl}”, and {len(c['outlets'])} outlet{'s are' if len(c['outlets']) != 1 else ' is'} covering it. Every source is linked on this page."),
           (f"Where can I play {name} games today?", (f"{hist['play'][-1]['title']} is a lovely pick: {hist['play'][-1]['switch_availability']}. " if hist["play"] else "") + "Our series pages list where every game can be played on Nintendo Switch and Switch 2."),
           (f"How do I follow {name} news?", f"Subscribe to the {name} trending RSS feed on this site, read Ray's weekly Switch 2 Sunday newsletter, and follow X @RRendalsvik for live reactions.")]
    vid = next((dict(id=i["video"], title=i["title"], channel=i.get("outlet")) for i in c["items"] if i.get("video")), None)
    h1 = f"{name} {EPHRASE.get(e, 'news')}: {EHOOK.get(e)}"
    title = seo_headline(hl) or f"{name} {EPHRASE.get(e, 'news')} today ({stamp}): {EHOOK.get(e)}"
    desc = f"{hl}: the sources, a little {name} history, and friendly tips for players."
    if len(desc) > 158:
        desc = f"{name} news: the sources, a little history, and friendly tips for players."
    created = existing["created"] if existing else NOW.isoformat()
    if existing: c = dict(c, key=existing["key"])
    keep = {k: existing[k] for k in ("facts", "facts_sources") if existing and existing.get(k)}   # verified facts added by hand stay on refresh
    return dict(slug=slug, lane=lane, topic=c["topic"], topic_name=name, etype=e, key=c["key"], title=title, h1=h1, desc=desc, lead=leads, quick=quick, limits=limits, headlines=headlines,
                then_now=then_now, tips=tips, meaning=meaning, play_today=play_today, faq=faq, video=vid, tags=[name, EPHRASE.get(e, "news"), "Nintendo", "Switch 2", "trending"],
                created=created, updated=NOW.isoformat(), score=c["score"], peak_score=max(c["score"], (existing or {}).get("peak_score", 0)),
                short_url=(existing or {}).get("short_url"), style_tag="positive-heartfelt-juxtaposition-helpful", **keep)

VISIBLE_BAD = re.compile(r"\bauto|automatic|fan wire|noindex|rr-plays\.apps\.grok\.bot|dagonay", re.I)
NEGATIVE_STORY = re.compile(r"stolen|theft|thie(f|ves)|charged|sentence[sd]?|arrest|lawsuit|sued|dies|died|death|killed|layoff|hack(ed|er)?s?\b|scam|fraud|dentist|payment for tooth", re.I)
NON_ENGLISH_NAME = re.compile(r"[぀-ヿ㐀-鿿가-힯Ѐ-ӿ]")
BROKEN = re.compile(r"\{(?:RT|[A-Z_]{2,})\}|\bundefined\b|\bNaN\b|\bNone\b|\blorem\b|&(?:amp|quot|#x27);|\s,|\(\s*\)")

def _sentences(t):
    return [x.strip().lower() for x in re.split(r"(?<=[.!?])\s+", t or "") if len(x.strip()) > 25]

def text_ok(a):
    ours = json.dumps({k: a[k] for k in ("title", "h1", "then_now", "tips", "meaning", "faq")}, ensure_ascii=False)
    m = VISIBLE_BAD.search(json.dumps(a, ensure_ascii=False)) or BLOCK.search(ours)
    if m:
        return m.group(0)
    heads = " ".join([a.get("title", "")] + [h.get("title", "") for h in a.get("headlines", [])[:3]])
    m = NEGATIVE_STORY.search(heads)
    if m:
        return "negative story: " + m.group(0)
    if NON_ENGLISH_NAME.search(a.get("title", "")):
        return "title is not an English game name"
    if (a.get("title") or "").rstrip().endswith("…"):
        return "title cut off"
    own = " ".join([a.get("title", ""), a.get("desc", "")] + list(a.get("lead") or []) + list(a.get("then_now") or []) + list(a.get("meaning") or []))
    m = BROKEN.search(own)
    if m:
        return "broken text: " + m.group(0)
    for field in ("lead", "then_now", "meaning", "quick", "limits"):
        seen = set()
        for para in a.get(field) or []:
            for sent in _sentences(para if isinstance(para, str) else " ".join(map(str, para))):
                if sent in seen:
                    return "duplicated sentence in " + field
                seen.add(sent)
    leads = a.get("lead") or []
    if leads and len(set(leads)) != len(leads):
        return "duplicated lead"
    return True

def _tk(t): return {w for w in re.findall(r"[a-z0-9]+", t.lower()) if len(w) > 2} - set("the and for with new now nintendo switch game games out gets get release date trailer update".split())
def same_story(c, arts):
    """Same trend under a different lead headline (keeps one page per story, no duplicates)."""
    lead = set().union(*[_tk(i["title"]) for i in c["items"][:3]]) - _tk(TOPICS[c["topic"]]["name"])
    for a in arts:
        if a["topic"] != c["topic"]: continue
        old = set().union(*[_tk(h["title"]) for h in a.get("headlines", [])[:3]] or [set()]) - _tk(TOPICS[c["topic"]]["name"])
        if len(lead & old) >= 2 and len(lead & old) / max(1, min(len(lead), len(old))) >= 0.3: return a
    return None

# ---------- TinyURL ----------
def tiny(slug, target, topic, topic_key=None):
    parts = [p for p in re.sub(r"[^a-z0-9-]", "", slug.lower()).split("-") if p]
    date = parts.pop() if parts and re.match(r"[a-z]{3}\d{2}$", parts[-1]) else ""
    cands = []
    for n in range(len(parts), 0, -1):
        cands += ["-".join(["rr"] + parts[:n] + [date]), "-".join(["rr"] + parts[:n])]
    tw = len(TOPICS.get(topic_key, {}).get("name", "x").split()) if topic_key else 1
    alias0 = next((c for c in cands if len(c) <= 30 and len(c.split("-")) - 1 > tw + (1 if date and c.endswith(date) else 0)), None) or next((c for c in cands if len(c) <= 30), "rr-" + slug[:27])
    rows = list(csv.DictReader(open(MYLINKS))) if os.path.exists(MYLINKS) else []
    for r in rows:
        if r["target"] == target: return r["short_url"]
    for suf in ["", "-rr", "-2", "-3"]:
        a = (alias0[: 30 - len(suf)] + suf).strip("-")
        try: body = get("https://tinyurl.com/api-create.php?" + urllib.parse.urlencode({"url": target, "alias": a}), timeout=20).decode().strip()
        except Exception as ex: body = ""
        if body.startswith("https://tinyurl.com/"):
            row = dict(alias=body.rsplit("/", 1)[1], short_url=body, target=target, topic=topic)
            new = not os.path.exists(MYLINKS)
            with open(MYLINKS, "a", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(row)); new and w.writeheader(); w.writerow(row)
            return body
    return None

def sync_links():
    """Make sure every trending short link is also in the shared links.csv (append only, never rewrite others' rows)."""
    if not os.path.exists(MYLINKS): return 0
    mine = list(csv.DictReader(open(MYLINKS)))
    have = set()
    if os.path.exists(LINKS):
        have = {r.get("alias") for r in csv.DictReader(open(LINKS))}
    add = [r for r in mine if r["alias"] not in have]
    if add:
        new = not os.path.exists(LINKS) or os.path.getsize(LINKS) == 0
        with open(LINKS, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["alias", "short_url", "target", "topic"]); new and w.writeheader()
            for r in add: w.writerow({k: r[k] for k in ["alias", "short_url", "target", "topic"]})
    return len(add)

# ---------- suggested posts for the alarm ----------
def posts_for(a, c):
    """Armory proof-first social drafts (Dec 20, 2026): concrete outcome first, source named, one CTA, distinct Threads."""
    t = TOPICS[a["topic"]]; s = a.get("short_url") or f"{BASE}/trending/{a['lane']}/{a['slug']}/"
    lead_item = c["items"][0]
    hl = lead_item["title"].rstrip(".")
    outlet = lead_item.get("outlet") or "source"
    has_off = any(i.get("official") for i in c["items"])
    ver_tag = "Official Nintendo update" if has_off else f"Via {outlet} (awaiting official Nintendo page)"
    tip = a["tips"][0]
    tip_short = tip["p"].split(". ")[0].rstrip(".")
    # X: standalone proof first, source named, one CTA, max 1 hashtag, <=280
    x = f"{hl} ({ver_tag}).\n\n{tip['h']}: {tip_short}.\n{s}\n#{t['tag']}"
    if len(x) > 280: x = f"{hl} ({outlet}).\n\n{tip['h']} + full verification notes:\n{s}\n#{t['tag']}"
    if len(x) > 280: x = f"{hl[:190]} ({outlet}).\n\nConfirmed details & caveats: {s}\n#{t['tag']}"
    # Bluesky: proof-first <=300
    bs = f"{hl} ({ver_tag}).\n\n{tip['h']}: {tip_short}.\n{s}"
    if len(bs) > 300: bs = f"{hl[:200]} ({outlet}).\n\nConfirmed details & caveats: {s}"
    # Threads: NEVER a copy-pasted X block — 1 angle/mechanic + 1 honest caveat + 1 question readers can disagree on
    caveat = "Still waiting on regional confirmation from Nintendo's own page." if not has_off else "Regional timing and edition details can still vary by eShop."
    th = f"{hl} ({outlet}).\n\nPractical angle: {tip['h']} — {tip_short}. {caveat}\n\nFor {t['name']} players: are you jumping in on day one, or waiting to see full hands-on impressions first?\n{s}"
    if len(th) > 500: th = th[:497] + "…"
    # Facebook: self-contained native context + one next step
    fb = f"{hl} ({ver_tag}).\n\n{tip['h']}: {tip['p']}\n\n{caveat}\nFull verified notes: {s}"
    dc = f"**{t['name']} — {hl}**\n*{ver_tag}*\n{tip['h']}: {tip_short}.\n{caveat}\nNotes: {s}"[:2000]
    return dict(x=x, bluesky=bs, threads=th, facebook=fb, discord=dc)

# ---------- repo ----------
def git(*args, check=True):
    r = subprocess.run(["git", "-C", REPO] + list(args), capture_output=True, text=True)
    if check and r.returncode: raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()[:300]}")
    return r

HOOK = '''
def trending_pass():
    """Trending now layer (tools/trending.py): radar-driven trending pages, home/franchise crosslinks, sitemap and RSS."""
    f = os.path.join(HERE, "tools", "trending.py")
    if os.path.exists(f):
        import subprocess; subprocess.run([sys.executable, f], check=False)
'''
def prepare_repo():
    # CI copy: work in place on the current checkout; never reset, clone, or swap tools/trending.py.
    return
    if not os.path.isdir(os.path.join(REPO, ".git")):
        subprocess.run(["git", "clone", "-q", "https://github.com/Apeloff1/rr-plays-network.git", REPO], check=True)
    git("fetch", "-q", "origin"); git("reset", "-q", "--hard", "origin/main")
    master = os.path.join(HOME, "trending_site.py"); dst = os.path.join(REPO, "tools", "trending.py")
    cur = open(dst).read() if os.path.exists(dst) else ""
    if (not cur or "rr-trending-owner: radar-desk" in cur) and cur != open(master).read():
        open(dst, "w").write(open(master).read())
    bp = os.path.join(REPO, "build.py"); b = open(bp).read()
    if "def trending_pass" not in b:
        b = b.replace('\nif __name__ == "__main__":', HOOK + '\nif __name__ == "__main__":', 1)
    if "trending_pass()" not in b.split('if __name__ == "__main__":', 1)[-1]:
        b = b.rstrip("\n") + "\n    trending_pass()\n"
    open(bp, "w").write(b)

def render_and_push(arts, push=True, msg="Trending now: refresh"):
    for attempt in range(4):
        prepare_repo()
        os.makedirs(os.path.join(REPO, "trending", "data"), exist_ok=True)
        json.dump(arts, open(os.path.join(REPO, "trending", "data", "articles.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        r = subprocess.run([sys.executable, os.path.join(REPO, "tools", "trending.py")], capture_output=True, text=True, cwd=REPO)
        if r.returncode: raise RuntimeError("render failed: " + r.stderr[-800:])
        bad = subprocess.run(["grep", "-rlE", "noindex|rr-plays\\.apps\\.grok\\.bot", os.path.join(REPO, "trending")], capture_output=True, text=True).stdout.strip()
        if bad: raise RuntimeError("guard: forbidden text in " + bad[:200])
        if not push: return "rendered (no push)"
        git("add", "-A")
        if not git("status", "--porcelain").stdout.strip(): return "no changes"
        git("-c", "user.name=Apeloff1", "-c", "user.email=Apeloff1@users.noreply.github.com", "commit", "-q", "-m", msg)
        pr = git("pull", "--rebase", "-q", "origin", "main", check=False)
        if pr.returncode:
            git("rebase", "--abort", check=False); time.sleep(3); continue   # someone pushed overlapping files: start again from their latest
        if git("push", "-q", "origin", "HEAD:main", check=False).returncode == 0:
            return "pushed " + git("rev-parse", "--short", "HEAD").stdout.strip()
        time.sleep(3)
    raise RuntimeError("push failed after 4 attempts")

def indexnow(urls):
    body = json.dumps({"host": "apeloff1.github.io", "key": "05152b059d92651fd0a48fa3a50ac7a6", "keyLocation": BASE + "/05152b059d92651fd0a48fa3a50ac7a6.txt", "urlList": urls}).encode()
    try: return get("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"}, timeout=20) is not None
    except Exception as ex: return str(getattr(ex, "code", ex))

# ---------- main ----------
def log(msg):
    line = f"{oslo(datetime.now(timezone.utc)).strftime('%Y-%m-%d %H:%M')} {msg}"
    print(line); open(os.path.join(LOGD, "runs.log"), "a").write(line + "\n")

def run(dry=False, push=True):
    t0 = time.time()
    style_ok = os.path.exists(STYLE) and "positive-heartfelt-juxtaposition-helpful" in open(STYLE).read()
    if not dry: prepare_repo()
    sig = collect(); hm = heatmap(); xr = xradar_mentions()
    ranked = score(sig, hm, xr)
    json.dump(dict(at=NOW.isoformat(), errors=sig["errors"], top=[{k: v for k, v in c.items() if k != "items"} | {"lead": c["items"][0]["title"]} for c in ranked[:25]]),
              open(os.path.join(OUTD, "signals-latest.json"), "w"), ensure_ascii=False, indent=1, default=str)
    arts = json.load(open(ARTS)) if os.path.exists(ARTS) else []
    by_key = {}
    for a in arts:
        if datetime.fromisoformat(a["created"]) > NOW - timedelta(hours=72): by_key[a["key"]] = a
    new, upd, alarms = [], [], []
    for c in ranked:
        if c["score"] < ARTICLE_POINT: break
        ex = by_key.get(c["key"]) or same_story(c, by_key.values())
        if ex and any(ex is x.get("_ex") for x in ranked if x is not c and x.get("article")): continue
        c["_ex"] = ex
        if not ex and len(new) >= MAX_NEW: continue
        a = write_article(c, ex)
        if ex and len({h["link"] for h in a["headlines"]} - {h["link"] for h in ex.get("headlines", [])}) < 2 and a["score"] - ex.get("score", 0) < 5:
            c["article"] = ex; continue   # nothing new: keep the page as it is (no churn commits)
        why = text_ok(a)
        if why is not True: log(f"skip {c['key']} (style/safety guard: {why})"); continue
        if ex: arts = [x for x in arts if x["slug"] != ex["slug"]]; upd.append(a)
        else: new.append(a)
        arts.insert(0, a)
        c["article"] = a
    if dry:
        for c in ranked[:12]: print(c["score"], c["key"], c["parts"], "|", c["items"][0]["title"][:90])
        return
    for a in new:
        a["short_url"] = tiny(a["slug"], f"{BASE}/trending/{a['lane']}/{a['slug']}/", f"Trending: {a['topic_name']} {a['etype']}", a["topic"])
    arts = arts[:300]
    json.dump(arts, open(ARTS, "w"), ensure_ascii=False, indent=1)
    status = render_and_push(arts, push, f"Trending now: {len(new)} new, {len(upd)} refreshed") if (new or upd or not os.path.exists(os.path.join(REPO, "trending", "index.html"))) else "no changes"
    synced = sync_links()
    # alarm: only above BREAKING_POINT, once per trend
    al = json.load(open(ALARM)) if os.path.exists(ALARM) else dict(alarms=[])
    fired = {x["key"] + x.get("slug", "") for x in al.get("alarms", [])}
    keep = [x for x in al.get("alarms", []) if datetime.fromisoformat(x["fired_at"]) > NOW - timedelta(hours=24)]
    for c in ranked:
        if c["score"] < BREAKING_POINT: break
        a = c.get("article")
        if not a or (c["key"] + a["slug"]) in fired: continue
        x = dict(key=c["key"], slug=a["slug"], fired_at=NOW.isoformat(), fired_at_oslo=oslo(NOW).strftime("%Y-%m-%d %H:%M"), respond_by_oslo=oslo(NOW + timedelta(minutes=60)).strftime("%H:%M"),
                 score=c["score"], parts=c["parts"], topic=a["topic_name"], etype=c["etype"], headline=c["items"][0]["title"], sources=[h["link"] for h in a["headlines"][:3]],
                 article_url=f"{BASE}/trending/{a['lane']}/{a['slug']}/", short_url=a.get("short_url"), heatmap=c["heat"], suggested_posts=posts_for(a, c), status="new",
                 rules="Verify on an official or trusted page first. X timeline posts follow the standing X rules (Nintendo news approved 17 Dec; cap 4/day). Venue rules win. No Reddit links.")
        keep.insert(0, x); alarms.append(x)
    json.dump(dict(updated=NOW.isoformat(), breaking_point=BREAKING_POINT, article_point=ARTICLE_POINT, ring=bool(alarms), alarms=keep,
                   manual_checks=["X Radar NEWS https://x.com/i/radar/2133544350881603796", "X Radar ALERTS https://x.com/i/radar/2133544380183040485", "X list Nintendo Radar - Official https://x.com/i/lists/2133545134062998009"]),
              open(ALARM, "w"), ensure_ascii=False, indent=1)
    # blog cross-posts come second: queue for the blog routines (Blogger, WordPress, Hashnode), canonical = network page
    with open(os.path.join(OUTD, "crosspost-queue.jsonl"), "a") as f:
        for a in new:
            f.write(json.dumps(dict(queued_at=NOW.isoformat(), slug=a["slug"], title=a["title"], canonical=f"{BASE}/trending/{a['lane']}/{a['slug']}/", short_url=a.get("short_url"),
                                    summary=a["lead"][0], then_now=a["then_now"][0], tip=a["tips"][0], targets=["blogger", "wordpress", "hashnode"], status="queued"), ensure_ascii=False) + "\n")
    if new and status.startswith("pushed"):
        indexnow([f"{BASE}/trending/"] + [f"{BASE}/trending/{a['lane']}/{a['slug']}/" for a in new])
    log(f"run {round(time.time() - t0)}s style={'ok' if style_ok else 'inline'} signals={len(sig['items'])} errors={len(sig['errors'])} top={ranked[0]['score'] if ranked else 0} new={len(new)} refreshed={len(upd)} alarms={len(alarms)} links_synced={synced} repo={status}")
    for a in new: log(f"  new {a['score']} {a['slug']} {a.get('short_url')}")
    for x in alarms: log(f"  ALARM {x['score']} {x['slug']}")
    if os.environ.get("QTPIE_SKIP_HOOK") != "1":
        _qtpie = "/workspace/social/tools/qtpie_live_tracker.py"
        if os.path.exists(_qtpie):
            try:
                subprocess.Popen(
                    [sys.executable, _qtpie, "--sync-tab19", "--emit-alerts"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    start_new_session=True,
                )
            except Exception as _qt_err:
                log(f"  qtpie hook skipped: {_qt_err}")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "run": run(dry="--dry" in sys.argv, push="--no-push" not in sys.argv)
    elif cmd == "render": print(render_and_push(json.load(open(ARTS)) if os.path.exists(ARTS) else [], "--no-push" not in sys.argv))
