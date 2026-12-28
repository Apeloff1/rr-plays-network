#!/usr/bin/env python3
"""Add newly announced official Nintendo Directs to data/next-direct.json.

Reads only official Nintendo news the site has already gathered (news-archive.json and the
English official Nintendo news desk). A Direct is added only when an official item states both
the Direct title and its start time (clock time plus time zone). Nothing is guessed: if the
date, the clock time or the time zone is missing, the item is ignored. Existing entries,
including past Directs, are kept, so the banner keeps moving on to the next unfinished Direct.
If no official upcoming Direct is found, the schedule stays exactly as it was.
Run by tools/refresh_public_news.py.
"""
import html, json, os, re, sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SCHED = "data/next-direct.json"

OFFICIAL_OUTLETS = {
    "nintendo", "nintendo of america", "nintendo uk", "nintendo europe", "nintendo of europe",
    "nintendo official site", "nintendo au", "nintendo australia", "nintendo co., ltd.",
    "the pokémon company", "the pokemon company", "pokemon.com",
}
OFFICIAL_HOSTS = ("nintendo.com", "nintendo.co.jp", "nintendo.co.uk", "nintendo.eu", "pokemon.com")

MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"], 1)}
MON_RX = r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"

FIXED_TZ = {
    "PST": -8, "PDT": -7, "MST": -7, "MDT": -6, "CST": -6, "CDT": -5, "EST": -5, "EDT": -4,
    "GMT": 0, "UTC": 0, "BST": 1, "CET": 1, "CEST": 2, "JST": 9, "AEST": 10, "AEDT": 11, "NZDT": 13, "NZST": 12,
}
ZONED_TZ = {"PT": "America/Los_Angeles", "ET": "America/New_York", "CT": "America/Chicago", "MT": "America/Denver"}
TZ_RX = "|".join(sorted(list(FIXED_TZ) + list(ZONED_TZ), key=len, reverse=True))

DATE_RX = re.compile(
    r"(?:\b" + MON_RX + r"\.?\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s+(\d{4}))?\b"
    r"|\b(\d{1,2})(?:st|nd|rd|th)?\s+" + MON_RX + r"\.?(?:,?\s+(\d{4}))?\b)", re.I)
TIME_RX = re.compile(
    r"\b(?:at\s+)?(\d{1,2})(?:[:.](\d{2}))?\s*(a\.?\s?m\.?|p\.?\s?m\.?)?\s*(" + TZ_RX + r")\b", re.I)
TITLE_RX = re.compile(
    r"(?:tune in (?:to|for)|watch|join us for|the)?\s*(?:the\s+)?((?:[A-Z0-9\u00c0-\u024f][^\n.!?]{0,80}?)\s+Direct)\b")


def mon(s):
    s = s.lower()[:3]
    for name, i in MONTHS.items():
        if name.startswith(s):
            return i
    return None


def is_official(outlet, source):
    o = (outlet or "").strip().lower()
    if o in OFFICIAL_OUTLETS:
        return True
    src = (source or "").lower()
    m = re.match(r"https?://([^/]+)", src)
    host = m.group(1) if m else ""
    return any(host == h or host.endswith("." + h) for h in OFFICIAL_HOSTS)


def gathered_official_items():
    items = []
    try:
        arch = json.load(open("news-archive.json", encoding="utf-8"))
        for topic, lst in arch.items():
            for it in lst:
                if is_official(it.get("outlet"), it.get("source")):
                    items.append(dict(title=html.unescape(it.get("title") or ""), dt=it.get("dt") or "",
                                      outlet=it.get("outlet") or "Nintendo", source=it.get("source") or "", where="news-archive"))
    except Exception as ex:
        print("direct discovery: archive unreadable:", ex)
    p = "news/official/index.html"
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        for card in re.findall(r'<article class="rr-official-card">(.*?)</article>', s, re.S):
            meta = re.search(r'rr-official-meta">(.*?)</div>', card, re.S)
            h = re.search(r"<h3>(.*?)</h3>", card, re.S)
            if not meta or not h:
                continue
            mt = html.unescape(re.sub(r"<[^>]+>", "", meta.group(1)))
            om = re.search(r"Source:\s*(.+)$", mt)
            outlet = om.group(1).strip() if om else ""
            hrefs = re.findall(r'href="([^"]+)"', card)
            src = next((u for u in hrefs if is_official("", u)), "")
            if not (is_official(outlet, "") or src):
                continue
            day = mt[:10] if re.match(r"\d{4}-\d\d-\d\d", mt) else ""
            items.append(dict(title=html.unescape(re.sub(r"<[^>]+>", "", h.group(1))).strip(), dt=day,
                              outlet=outlet or "Nintendo", source=src, where="official desk"))
    return items


def tzinfo_for(label, naive):
    label = label.upper()
    if label in FIXED_TZ:
        return timezone(timedelta(hours=FIXED_TZ[label]))
    return ZoneInfo(ZONED_TZ[label])


def parse_direct(text, announced):
    """Return (title, start datetime) only if title, date, clock time and time zone are all stated."""
    if not re.search(r"\bDirect\b", text):
        return None
    tm = TITLE_RX.search(text)
    if not tm:
        return None
    title = re.sub(r"\s+", " ", tm.group(1)).strip(" :,-–—")
    title = re.sub(r"^(?:tune in (?:to|for)|watch|join us for)\s+(?:the\s+)?", "", title, flags=re.I)
    title = re.sub(r"^the\s+", "", title, flags=re.I)
    title = re.sub(r"^next\s+(?=Nintendo Direct$)", "", title, flags=re.I)
    if len(title) < len("Direct") + 2 or re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", title):
        return None
    rest = text[tm.end():]
    dm = DATE_RX.search(rest)
    if not dm:
        return None
    if dm.group(1):
        month, day, year = mon(dm.group(1)), int(dm.group(2)), dm.group(3)
    else:
        month, day, year = mon(dm.group(4)), int(dm.group(3)), dm.group(5)
    if not month or not 1 <= day <= 31:
        return None
    tmatch = TIME_RX.search(rest[dm.end():])
    if not tmatch:
        return None
    hour, minute, ampm, tz = int(tmatch.group(1)), int(tmatch.group(2) or 0), tmatch.group(3), tmatch.group(4)
    if ampm:
        pm = ampm.lower().startswith("p")
        if not 1 <= hour <= 12:
            return None
        hour = hour % 12 + (12 if pm else 0)
    elif hour > 23 or tmatch.group(2) is None:
        return None
    if minute > 59:
        return None
    if announced is None:
        return None
    try:
        if year:
            naive = datetime(int(year), month, day, hour, minute)
        else:
            naive = datetime(announced.year, month, day, hour, minute)
            if naive.date() < (announced - timedelta(days=1)).date():
                # A date shortly before the announcement is a past Direct being looked back on.
                # Only a date far earlier in the year (for example Jan. 7 announced in December) is next year.
                if (announced.date() - naive.date()).days <= 180:
                    return None
                naive = naive.replace(year=announced.year + 1)
    except ValueError:
        return None
    tzi = tzinfo_for(tz, naive)
    start = naive.replace(tzinfo=tzi) if not isinstance(tzi, ZoneInfo) else naive.replace(tzinfo=tzi)
    if start < announced - timedelta(days=1) or start > announced + timedelta(days=400):
        return None
    return title, start


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", "", (t or "").lower().replace("nintendo direct", "direct"))


def announced_dt(s):
    if not s:
        return None
    try:
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def discover(write=True):
    data = json.load(open(SCHED, encoding="utf-8"))
    existing = data.get("directs", [])
    known = {norm_title(d["title"]) for d in existing}
    added = []
    for it in gathered_official_items():
        got = parse_direct(it["title"], announced_dt(it["dt"]))
        if not got:
            continue
        title, start = got
        key = norm_title(title)
        if key in known:
            continue
        entry = {
            "title": title,
            "start": start.isoformat(),
            "duration_hours": 1,
            "source": f"{it['outlet']} official news: {it['title']}",
        }
        if it["source"]:
            entry["source_url"] = it["source"]
        existing.append(entry)
        known.add(key)
        added.append(entry)
    if added and write:
        existing.sort(key=lambda d: datetime.fromisoformat(d["start"]))
        data["directs"] = existing
        json.dump(data, open(SCHED, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        open(SCHED, "a", encoding="utf-8").write("\n")
    return added


if __name__ == "__main__":
    found = discover(write="--dry" not in sys.argv)
    print("direct discovery:", json.dumps(found, ensure_ascii=False) if found else "no new official Direct with an explicit title and start time")
