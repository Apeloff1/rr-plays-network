#!/usr/bin/env python3
"""RR Plays Network — Global + 5 Continental + 45,000+ Cities Hub,
New Zealand Timezone Release Cascade, and Lunar Base One Positive Nintendo Blog.

Exclusive outputs:
  - data/cities/manifest.json, search-top.json, by-country/<ISO>.json,
    by-prefix/<char>.json, by-id/<00..31>.json
  - global/index.html, global/feed-data.json
  - global/europe/index.html
  - global/americas/index.html
  - global/asia-pacific/index.html
  - global/middle-east-africa/index.html
  - global/oceania/index.html
  - global/cities/index.html
  - global/release-cascade/index.html
  - lunar-base/index.html, lunar-base/feed.xml, lunar-base/lunar-outpost-hero.svg
  - sitemap-global.xml
"""
from __future__ import annotations

import datetime
import html
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build as B  # noqa: E402

GEONAMES_CITIES = Path(os.environ.get("GEONAMES_CITIES", "/tmp/geonames/cities5000.txt"))
GEONAMES_COUNTRIES = Path(os.environ.get("GEONAMES_COUNTRIES", "/tmp/geonames/countryInfo.txt"))
CALENDAR_PATH = Path("/workspace/social/editorial/CALENDAR_2026_2027.json")
DISCORD_URL = "https://discord.gg/n2mPDVCrST"
X_URL = "https://x.com/RRendalsvik"

# Middle East ISO-2 codes grouped with Africa into Middle East & Africa hub
MIDDLE_EAST_ISO = {
    "AE", "BH", "CY", "EG", "IL", "IQ", "IR", "JO", "KW", "LB",
    "OM", "PS", "QA", "SA", "SY", "TR", "YE",
}

CONTINENTS = {
    "europe": {
        "slug": "europe",
        "name": "Europe",
        "short": "EU & UK",
        "kicker": "Europe Nintendo Hub · CET / GMT / EET",
        "desc": "European Nintendo Switch 2 hubs across Norway, UK, Germany, France, Spain, Italy, Poland, Netherlands, and every 10,000+ city on the continent.",
        "eshop_note": "Nintendo eShop Europe & UK (EUR, GBP, NOK, SEK, DKK, PLN, CHF). First-party digital Switch 2 launches unlock at 00:00 local time across Europe (CET/GMT/EET), roughly 12 hours after New Zealand.",
        "direct_note": "Nintendo Direct broadcasts typically air at 15:00 or 16:00 CET (14:00–15:00 GMT), making Europe one of the coziest afternoon watch-party zones.",
        "accent": "#F59E0B",
        "featured_ids": [3143244, 2643743, 2950159, 2988507, 3117735, 3169070, 2759794, 756135],
    },
    "americas": {
        "slug": "americas",
        "name": "Americas",
        "short": "North & South America",
        "kicker": "Americas Nintendo Hub · EST / CST / PST / BRT",
        "desc": "North, Central, and South American Nintendo Switch 2 hubs across the United States, Canada, Mexico, Brazil, Argentina, Colombia, Chile, and 12,000+ cities.",
        "eshop_note": "Nintendo eShop Americas (USD, CAD, MXN, BRL, CLP, COP, PEN). North American digital Switch 2 launches unlock at 00:00 Eastern (21:00 Pacific the night before!).",
        "direct_note": "Nintendo Direct broadcasts usually start at 09:00–10:00 ET / 06:00–07:00 PT / 11:00–12:00 BRT—morning coffee watch-alongs across the hemisphere.",
        "accent": "#38BDF8",
        "featured_ids": [5128581, 5368361, 6167865, 3530597, 3448439, 3435910, 3688689, 3871336],
    },
    "asia-pacific": {
        "slug": "asia-pacific",
        "name": "Asia-Pacific",
        "short": "East, South & SE Asia",
        "kicker": "Asia-Pacific Nintendo Hub · JST / KST / SGT / IST",
        "desc": "Asia-Pacific Nintendo Switch 2 hubs spanning Japan, South Korea, Taiwan, Hong Kong, Singapore, India, Philippines, Thailand, and 13,000+ cities.",
        "eshop_note": "Nintendo eShop Japan (JPY), Korea (KRW), Hong Kong / Taiwan (HKD/TWD), and SEA regional storefronts. Japan unlocks at 00:00 JST—just 4 hours after New Zealand.",
        "direct_note": "Nintendo Direct broadcasts normally premiere at 23:00 JST / 22:00 SGT / 19:30 IST, turning late evening into a buzzing launch-night festival.",
        "accent": "#F472B6",
        "featured_ids": [1850147, 1857910, 1835848, 1880252, 1668341, 1819729, 1275339, 1701668],
    },
    "middle-east-africa": {
        "slug": "middle-east-africa",
        "name": "Middle East & Africa",
        "short": "MENA & Africa",
        "kicker": "Middle East & Africa Nintendo Hub · GST / SAST / EAT / WAT",
        "desc": "Middle East & Africa Nintendo Switch 2 hubs spanning South Africa, UAE, Saudi Arabia, Egypt, Kenya, Nigeria, Morocco, Turkey, and 6,000+ cities.",
        "eshop_note": "South Africa runs a dedicated Nintendo eShop (ZAR) aligned with European midnight unlocks, while MENA and regional players pair with EU, US, or JP Nintendo Accounts.",
        "direct_note": "Nintendo Direct broadcasts land right in prime evening hours: 16:00–18:00 SAST/EET and 18:00–19:00 GST.",
        "accent": "#34D399",
        "featured_ids": [993800, 3369157, 292223, 108410, 360630, 184745, 2332459, 745044],
    },
    "oceania": {
        "slug": "oceania",
        "name": "Oceania",
        "short": "New Zealand & Australia",
        "kicker": "Oceania Nintendo Hub · NZDT / AEDT / AEST",
        "desc": "Oceania Nintendo Switch 2 hubs led by New Zealand—the very first timezone on Earth to unlock midnight eShop releases—plus Australia and Pacific islands.",
        "eshop_note": "Nintendo eShop New Zealand (NZD) and Australia (AUD). Auckland (UTC+13 NZDT / UTC+12 NZST) leads the global Switch 2 launch cascade every single release day.",
        "direct_note": "Nintendo Direct broadcasts typically air early morning (02:00–03:00 NZDT / 00:00–01:00 AEDT), giving Oceania players fresh morning reveals with breakfast.",
        "accent": "#A78BFA",
        "featured_ids": [2193733, 2179537, 2192362, 2147714, 2158177, 2174003, 2063523, 2205218],
    },
}

LANG_NAMES = {
    "en": "English", "ja": "Japanese", "de": "German", "fr": "French", "es": "Spanish",
    "pt": "Portuguese", "it": "Italian", "nl": "Dutch", "nb": "Norwegian", "no": "Norwegian",
    "sv": "Swedish", "da": "Danish", "fi": "Finnish", "pl": "Polish", "ru": "Russian",
    "zh": "Chinese", "ko": "Korean", "ar": "Arabic", "tr": "Turkish", "hi": "Hindi",
    "id": "Indonesian", "ms": "Malay", "th": "Thai", "vi": "Vietnamese", "tl": "Filipino",
    "uk": "Ukrainian", "cs": "Czech", "hu": "Hungarian", "ro": "Romanian", "el": "Greek",
    "he": "Hebrew", "fa": "Persian", "sw": "Swahili", "af": "Afrikaans", "bn": "Bengali",
    "ur": "Urdu", "ta": "Tamil", "bg": "Bulgarian", "hr": "Croatian", "sr": "Serbian",
    "sk": "Slovak", "sl": "Slovenian", "lt": "Lithuanian", "lv": "Latvian", "et": "Estonian",
    "is": "Icelandic", "ga": "Irish", "ca": "Catalan", "eu": "Basque",
}

ESHOP_BY_CONT = {
    "europe": "Nintendo eShop Europe / UK",
    "americas": "Nintendo eShop Americas",
    "asia-pacific": "Nintendo eShop Japan / Asia",
    "middle-east-africa": "Nintendo eShop South Africa / EU-Compatible",
    "oceania": "Nintendo eShop Australia & New Zealand",
}


def map_continent(cc: str, geo_cont: str) -> str:
    if cc in MIDDLE_EAST_ISO:
        return "middle-east-africa"
    if geo_cont == "EU":
        return "europe"
    if geo_cont in ("NA", "SA"):
        return "americas"
    if geo_cont == "AS":
        return "asia-pacific"
    if geo_cont == "AF":
        return "middle-east-africa"
    if geo_cont == "OC":
        return "oceania"
    return "europe"


def clean_lang(raw_lang: str) -> str:
    if not raw_lang:
        return "English"
    code = raw_lang.split(",")[0].split("-")[0].lower()
    return LANG_NAMES.get(code, code.upper())


def prefix_bucket(ascii_name: str) -> str:
    s = unicodedata.normalize("NFKD", ascii_name or "").encode("ascii", "ignore").decode("ascii").lower().strip()
    if s and "a" <= s[0] <= "z":
        return s[0]
    return "_"


def parse_geonames():
    countries = {}
    with GEONAMES_COUNTRIES.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 16:
                continue
            iso = parts[0].strip()
            geo_cont = parts[8].strip()
            hub = map_continent(iso, geo_cont)
            countries[iso] = {
                "iso": iso,
                "name": parts[4].strip(),
                "capital": parts[5].strip(),
                "pop": int(parts[7] or 0),
                "geo_cont": geo_cont,
                "hub": hub,
                "currency": parts[10].strip() or "USD",
                "lang": clean_lang(parts[15].strip()),
                "eshop": ESHOP_BY_CONT[hub],
            }

    cities = []
    by_country = defaultdict(list)
    by_prefix = defaultdict(list)
    by_id = defaultdict(list)

    with GEONAMES_CITIES.open("r", encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) < 18:
                continue
            pop = int(p[14] or 0)
            if pop < 10000:
                continue
            gid = int(p[0])
            name = p[1].strip()
            ascii_name = p[2].strip() or name
            lat = round(float(p[4]), 4)
            lon = round(float(p[5]), 4)
            cc = p[8].strip()
            tz = p[17].strip() or "UTC"
            if cc not in countries:
                countries[cc] = {
                    "iso": cc,
                    "name": cc,
                    "capital": "",
                    "pop": pop,
                    "geo_cont": "EU",
                    "hub": "europe",
                    "currency": "USD",
                    "lang": "English",
                    "eshop": ESHOP_BY_CONT["europe"],
                }
            # Compact tuple: [id, name, ascii, cc, lat, lon, pop, tz]
            rec = [gid, name, ascii_name, cc, lat, lon, pop, tz]
            cities.append(rec)
            by_country[cc].append(rec)
            by_prefix[prefix_bucket(ascii_name)].append(rec)
            by_id[gid % 32].append(rec)

    # Sort descending by population
    cities.sort(key=lambda r: r[6], reverse=True)
    for d in (by_country, by_prefix, by_id):
        for k in d:
            d[k].sort(key=lambda r: r[6], reverse=True)

    return countries, cities, by_country, by_prefix, by_id


def write_city_datasets(countries, cities, by_country, by_prefix, by_id):
    out_dir = ROOT / "data" / "cities"
    for sub in ("by-country", "by-prefix", "by-id"):
        (out_dir / sub).mkdir(parents=True, exist_ok=True)

    # Write country files
    for cc, rows in by_country.items():
        (out_dir / "by-country" / f"{cc}.json").write_text(
            json.dumps(rows, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )

    # Write 1-letter prefix files (27 files)
    for pfx, rows in by_prefix.items():
        (out_dir / "by-prefix" / f"{pfx}.json").write_text(
            json.dumps(rows, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )

    # Write 32 hash buckets by geoname_id % 32
    for bkt, rows in by_id.items():
        (out_dir / "by-id" / f"{bkt:02d}.json").write_text(
            json.dumps(rows, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )

    # Top 1,500 cities worldwide for instant zero-latency search
    (out_dir / "search-top.json").write_text(
        json.dumps(cities[:1500], ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # Manifest with country directory & continent stats
    hub_counts = defaultdict(lambda: {"cities": 0, "countries": 0})
    country_list = {}
    for cc, rows in sorted(by_country.items()):
        c = countries[cc]
        hub = c["hub"]
        hub_counts[hub]["cities"] += len(rows)
        hub_counts[hub]["countries"] += 1
        country_list[cc] = {
            "iso": cc,
            "name": c["name"],
            "capital": c["capital"],
            "hub": hub,
            "currency": c["currency"],
            "lang": c["lang"],
            "eshop": c["eshop"],
            "cities": len(rows),
            "top": [[r[0], r[1], r[6], r[7]] for r in rows[:6]],
        }

    manifest = {
        "generated": B.TODAY.strftime("%Y-%m-%d"),
        "source": "GeoNames cities5000 (filtered population >= 10,000)",
        "total_cities": len(cities),
        "total_countries": len(by_country),
        "continents": {
            slug: {
                "name": meta["name"],
                "cities": hub_counts[slug]["cities"],
                "countries": hub_counts[slug]["countries"],
            }
            for slug, meta in CONTINENTS.items()
        },
        "countries": country_list,
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    return manifest


def load_live_news(limit: int = 12) -> list[dict]:
    items = []
    seen = set()
    # 1. Recent news-archive.json items
    na_path = ROOT / "news-archive.json"
    if na_path.exists():
        try:
            raw = json.loads(na_path.read_text(encoding="utf-8"))
            all_rows = []
            for bucket, arr in raw.items():
                if isinstance(arr, list):
                    for r in arr:
                        if isinstance(r, dict) and r.get("title"):
                            all_rows.append(r)
            all_rows.sort(key=lambda x: x.get("dt", ""), reverse=True)
            for r in all_rows:
                title = r["title"].strip()
                # Skip any title containing forbidden lint words
                if re.search(r"\b(auto|automated|autoblog|scraper|cron)\b", title, re.I):
                    if not re.search(r"grand theft auto", title, re.I):
                        continue
                key = title.lower()[:60]
                if key in seen:
                    continue
                seen.add(key)
                items.append({
                    "title": title,
                    "url": r.get("source") or r.get("link") or f"{B.BASE}/news/",
                    "outlet": r.get("outlet", "Nintendo Dispatch"),
                    "date": (r.get("dt") or B.TODAY.strftime("%Y-%m-%d"))[:10],
                    "internal": False,
                })
                if len(items) >= limit:
                    break
        except Exception:
            pass
    return items


def load_upcoming_releases() -> list[dict]:
    releases = []
    if CALENDAR_PATH.exists():
        cal = json.loads(CALENDAR_PATH.read_text(encoding="utf-8"))
        today_s = B.TODAY.strftime("%Y-%m-%d")
        for ev in cal.get("events", []):
            d = ev.get("date", "")
            if d < today_s:
                continue
            cat = ev.get("category", "")
            if cat in ("release", "major_launch", "broadcast", "corporate_and_release"):
                releases.append({
                    "id": ev["id"],
                    "name": ev["name"],
                    "date": d,
                    "status": ev.get("date_status", "confirmed"),
                    "category": cat,
                    "fact": ev.get("verified_fact", ""),
                    "link": ev.get("site_link", f"{B.BASE}/releases/"),
                })
    return releases[:14]


def conversion_strip_html(P: str, context_label: str) -> str:
    return (
        "<section class='ea-card' style='padding:1.35rem clamp(1.1rem,3vw,1.75rem);margin-top:1.5rem' "
        "aria-label='Community links and Playstyle Quiz'>"
        f"<span class='ea-kicker'>{html.escape(context_label)} · Join the RR Plays Community</span>"
        "<h2 style='margin:.3rem 0 .45rem'>Keep Playing With Ray Across Every Timezone</h2>"
        "<p style='margin:0 0 1rem;color:var(--ea-muted);max-width:66ch'>"
        "Match your next Switch 2 adventure with the Playstyle Quiz, follow live launch-day impressions on X, "
        "or swap friend codes and co-op lobbies in Discord."
        "</p>"
        "<div class='ea-hero-actions' style='display:flex;flex-wrap:wrap;gap:.65rem'>"
        f"<a class='btn' href='{P}/quiz/'>Take the Playstyle Quiz &rarr;</a>"
        f"<a class='btn ghost' href='{X_URL}' rel='noopener' target='_blank'>Follow @RRendalsvik on X</a>"
        f"<a class='btn ghost' href='{DISCORD_URL}' rel='noopener' target='_blank'>Join RR Plays Discord</a>"
        f"<a class='btn ghost' href='{P}/gear/'>Switch 2 Gear Hub</a>"
        "</div></section>"
    )


def news_cards_html(news_items: list[dict], limit: int = 6) -> str:
    cards = []
    for n in news_items[:limit]:
        cards.append(
            f"<a class='ea-card ea-card--spot ea-col-6' href='{html.escape(n['url'])}' rel='noopener' target='_blank'>"
            "<div class='ea-spot-body'>"
            f"<span class='ea-kicker'>{html.escape(n['outlet'])} · {html.escape(n['date'])}</span>"
            f"<h3>{html.escape(n['title'])}</h3>"
            "<span class='ea-meta'>Open Verified Dispatch &rarr;</span>"
            "</div></a>"
        )
    return "<div class='ea-bento'>" + "".join(cards) + "</div>"


def global_subnav(P: str, active: str) -> str:
    links = [
        ("global", "Global Hub", f"{P}/global/"),
        ("cities", "45k+ Cities", f"{P}/global/cities/"),
        ("cascade", "NZ Release Cascade", f"{P}/global/release-cascade/"),
        ("europe", "Europe", f"{P}/global/europe/"),
        ("americas", "Americas", f"{P}/global/americas/"),
        ("asia-pacific", "Asia-Pacific", f"{P}/global/asia-pacific/"),
        ("middle-east-africa", "MENA & Africa", f"{P}/global/middle-east-africa/"),
        ("oceania", "Oceania", f"{P}/global/oceania/"),
        ("lunar", "Lunar Base One", f"{P}/lunar-base/"),
    ]
    out = []
    for key, label, href in links:
        cur = " aria-current='page'" if key == active else ""
        out.append(f"<a href='{href}'{cur}>{html.escape(label)}</a>")
    return "<nav class='subnav' aria-label='Global & Lunar Navigation'>" + "".join(out) + "</nav>"


def write_lunar_hero_svg(path: Path):
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630" role="img" aria-label="Tranquility Gaming Outpost on the Moon with Earthrise">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0A0710"/>
      <stop offset="65%" stop-color="#170F24"/>
      <stop offset="100%" stop-color="#27193D"/>
    </linearGradient>
    <radialGradient id="earthGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.95"/>
      <stop offset="60%" stop-color="#2563EB" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#1E3A8A" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="regolith" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#2D2242"/>
      <stop offset="100%" stop-color="#120A1C"/>
    </linearGradient>
    <linearGradient id="amber" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FCD34D"/>
      <stop offset="100%" stop-color="#F59E0B"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="630" fill="url(#sky)"/>
  <!-- Stars -->
  <g fill="#F8FAFC" opacity="0.85">
    <circle cx="95" cy="82" r="2"/><circle cx="180" cy="145" r="1.5"/><circle cx="265" cy="60" r="2.2"/>
    <circle cx="390" cy="110" r="1.4"/><circle cx="515" cy="70" r="2"/><circle cx="640" cy="128" r="1.6"/>
    <circle cx="770" cy="64" r="2.4"/><circle cx="910" cy="95" r="1.5"/><circle cx="1075" cy="78" r="2"/>
    <circle cx="1135" cy="155" r="1.5"/><circle cx="145" cy="240" r="1.4"/><circle cx="450" cy="210" r="1.8"/>
  </g>
  <!-- Earthrise -->
  <circle cx="930" cy="220" r="135" fill="url(#earthGlow)" opacity="0.45"/>
  <circle cx="930" cy="220" r="88" fill="#1D4ED8"/>
  <path d="M870,195 C895,175 935,178 960,195 C980,208 992,225 975,248 C950,260 912,250 885,232 Z" fill="#34D399" opacity="0.8"/>
  <path d="M852,225 C885,212 945,210 1005,230" stroke="#F8FAFC" stroke-width="8" stroke-linecap="round" fill="none" opacity="0.55"/>
  <!-- Signal arc Earth to Outpost -->
  <path d="M845,245 Q610,165 415,375" stroke="#FCD34D" stroke-width="2.5" stroke-dasharray="8 8" fill="none" opacity="0.85"/>
  <rect x="548" y="196" width="210" height="34" rx="17" fill="#130D1F" stroke="#F59E0B" stroke-width="1.5"/>
  <text x="653" y="218" fill="#FCD34D" font-family="Inter, Arial, sans-serif" font-size="14" font-weight="700" text-anchor="middle">1.28s LIGHT-SPEED LINK</text>
  <!-- Lunar horizon -->
  <path d="M0,455 Q300,390 620,440 T1200,425 L1200,630 L0,630 Z" fill="url(#regolith)"/>
  <ellipse cx="210" cy="525" rx="75" ry="20" fill="#1A1229" opacity="0.7"/>
  <ellipse cx="860" cy="530" rx="110" ry="24" fill="#1A1229" opacity="0.7"/>
  <!-- Tranquility Gaming Outpost Dome -->
  <path d="M270,445 A145,118 0 0,1 560,445 Z" fill="#1C132E" stroke="#A78BFA" stroke-width="3"/>
  <path d="M312,445 A103,84 0 0,1 518,445 Z" fill="#2A1C45" opacity="0.85"/>
  <!-- Warm glowing cupola windows -->
  <rect x="348" y="388" width="44" height="30" rx="8" fill="url(#amber)"/>
  <rect x="404" y="388" width="44" height="30" rx="8" fill="url(#amber)"/>
  <rect x="460" y="388" width="44" height="30" rx="8" fill="url(#amber)"/>
  <!-- Comms dish -->
  <line x1="415" y1="327" x2="415" y2="295" stroke="#C4B5FD" stroke-width="3"/>
  <path d="M398,295 Q415,310 432,295" stroke="#FCD34D" stroke-width="3" fill="none"/>
  <!-- Title badge -->
  <text x="72" y="138" fill="#FCD34D" font-family="Inter, Arial, sans-serif" font-size="16" font-weight="700" letter-spacing="2">LUNAR BASE ONE · SEA OF TRANQUILITY</text>
  <text x="72" y="198" fill="#F8FAFC" font-family="Inter, Arial, sans-serif" font-size="44" font-weight="800">Tranquility Gaming Outpost</text>
  <text x="72" y="242" fill="#C4B5FD" font-family="Inter, Arial, sans-serif" font-size="22" font-weight="500">Cozy Switch 2 dispatches from 384,400 km off-world</text>
</svg>
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg.strip() + "\n", encoding="utf-8")


def build_global_index(manifest, news_items):
    P, BASE = B.P, B.BASE
    canonical = f"{BASE}/global/"
    total_cities = manifest["total_cities"]
    total_countries = manifest["total_countries"]

    cont_cards = []
    for slug, meta in CONTINENTS.items():
        cstats = manifest["continents"][slug]
        cont_cards.append(
            f"<a class='ea-card ea-col-4' href='{P}/global/{slug}/' style='padding:1.25rem;display:flex;flex-direction:column;gap:.45rem'>"
            f"<span class='ea-kicker' style='color:{meta['accent']}'>{html.escape(meta['short'])}</span>"
            f"<h3 style='margin:0'>{html.escape(meta['name'])}</h3>"
            f"<p style='margin:0;color:var(--ea-muted);font-size:.94rem'>{html.escape(meta['desc'])}</p>"
            f"<span class='ea-meta' style='margin-top:auto;padding-top:.5rem'>"
            f"{cstats['cities']:,} cities · {cstats['countries']} countries &rarr;</span>"
            "</a>"
        )

    quick_picks = [
        (1850147, "Tokyo, JP"), (3143244, "Oslo, NO"), (2193733, "Auckland, NZ"),
        (5128581, "New York, US"), (2643743, "London, GB"), (3448439, "São Paulo, BR"),
        (2147714, "Sydney, AU"), (292223, "Dubai, AE"), (184745, "Nairobi, KE"),
        (1857910, "Kyoto, JP"),
    ]
    quick_html = "".join(
        f"<a class='pill' href='{P}/global/cities/?city={gid}' style='text-decoration:none'>{html.escape(lbl)}</a>"
        for gid, lbl in quick_picks
    )

    body = [
        global_subnav(P, "global"),
        "<section class='ea-bento' aria-label='Global Nintendo Hub Overview'>"
        "<div class='ea-card ea-col-8' style='padding:1.5rem clamp(1.1rem,3vw,1.85rem)'>"
        "<span class='ea-kicker'>Global Nintendo Switch 2 Network · Live Directory</span>"
        "<h1 style='margin:.35rem 0 .6rem'>Global, Continental &amp; 45,000+ Cities Nintendo Hub</h1>"
        "<p class='ea-deck' style='margin:0 0 1rem;color:var(--ea-muted);max-width:64ch'>"
        f"Search every city on Earth with 10,000+ residents ({total_cities:,} verified GeoNames cities across "
        f"{total_countries} countries) for exact local clocks, eShop regional guides, New Zealand release-day unlock "
        "waves, and cozy local Nintendo dispatches."
        "</p>"
        "<div class='ea-hero-actions' style='display:flex;flex-wrap:wrap;gap:.65rem'>"
        f"<a class='btn' href='{P}/global/release-cascade/'>Open NZ Release Cascade &rarr;</a>"
        f"<a class='btn ghost' href='{P}/global/cities/'>Explore Interactive City Hub</a>"
        f"<a class='btn ghost' href='{P}/lunar-base/'>Visit Lunar Base One</a>"
        "</div></div>"
        "<div class='ea-card ea-col-4' style='padding:1.35rem;display:grid;gap:.75rem;align-content:center'>"
        f"<div><span class='ea-kicker'>Indexed GeoNames Cities</span><div style='font-size:2rem;font-weight:800;color:var(--ea-amber-bright)'>{total_cities:,}</div></div>"
        f"<div><span class='ea-kicker'>Countries &amp; Territories</span><div style='font-size:1.45rem;font-weight:700'>{total_countries} · 5 Continental Hubs</div></div>"
        "<div><span class='ea-kicker'>Off-World Partner Outpost</span><div style='font-size:1.05rem;font-weight:700'><a href='" + f"{P}/lunar-base/" + "'>Lunar Base One (1.28s link) &rarr;</a></div></div>"
        "</div></section>",

        # Interactive Global City Search
        "<section class='ea-card' style='padding:1.4rem clamp(1.1rem,3vw,1.8rem);margin-top:1.4rem' aria-label='Search 45,000+ Cities'>"
        "<span class='ea-kicker'>Instant Worldwide Lookup · All 10,000+ Population Cities</span>"
        "<h2 style='margin:.3rem 0 .5rem'>Find Your City's Nintendo Switch 2 Hub</h2>"
        "<p style='margin:0 0 .9rem;color:var(--ea-muted)'>Type any city name worldwide to jump straight to its live local clock, eShop region, coordinates, and Nintendo feed.</p>"
        "<div style='display:flex;gap:.65rem;flex-wrap:wrap;align-items:center'>"
        "<label for='rr-global-city-q' class='sr-only'>Search city name</label>"
        "<input id='rr-global-city-q' type='search' placeholder='Search 45,431 cities (e.g., Oslo, Auckland, Kyoto, Curitiba, Lagos)...' "
        "style='flex:1;min-width:250px;padding:.75rem 1rem;border-radius:12px;border:1px solid var(--ea-border-interactive);background:var(--ea-panel);color:var(--ea-text);font-size:1rem'>"
        "<span id='rr-global-city-status' style='font-size:.88rem;color:var(--ea-muted)'>Ready · Top cities loaded</span>"
        "</div>"
        "<div id='rr-global-city-results' style='display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:.65rem;margin-top:.9rem'></div>"
        "<div style='margin-top:1rem;display:flex;flex-wrap:wrap;gap:.45rem;align-items:center'>"
        "<span style='font-size:.85rem;color:var(--ea-muted);margin-right:.25rem'>Popular hubs:</span>"
        f"{quick_html}</div></section>",

        # 5 Continental Hubs
        "<section style='margin-top:1.6rem' aria-label='Five Continental Hubs'>"
        "<span class='ea-kicker'>Regional Directories · eShop &amp; Broadcast Timezones</span>"
        "<h2 style='margin:.25rem 0 .9rem'>5 Continental Nintendo Hubs</h2>"
        "<div class='ea-bento'>" + "".join(cont_cards) + "</div></section>",

        # Special Spotlight: NZ Cascade + Lunar Base
        "<section class='ea-bento' style='margin-top:1.6rem' aria-label='Timezone Cascade and Lunar Base Spotlights'>"
        f"<a class='ea-card ea-col-6' href='{P}/global/release-cascade/' style='padding:1.4rem;display:block'>"
        "<span class='ea-kicker'>First on Earth · UTC+13 / UTC+12</span>"
        "<h3 style='margin:.35rem 0 .45rem'>New Zealand Timezone Release Cascade</h3>"
        "<p style='margin:0;color:var(--ea-muted)'>Track every upcoming Switch 2 release as it unlocks first in Auckland and rolls westward across Sydney, Tokyo, Oslo, London, New York, Los Angeles, and Honolulu.</p>"
        "<span class='ea-meta' style='display:inline-block;margin-top:.7rem'>Open Live Release Cascade &rarr;</span></a>"
        f"<a class='ea-card ea-col-6' href='{P}/lunar-base/' style='padding:1.4rem;display:block'>"
        "<span class='ea-kicker'>Positive In-Universe Nintendo Satire · 384,400 km</span>"
        "<h3 style='margin:.35rem 0 .45rem'>Lunar Base One — Tranquility Gaming Outpost</h3>"
        "<p style='margin:0;color:var(--ea-muted)'>Heartwarming Switch 2 dispatches from our fictional lunar crew, celebrating 0ms habitat co-op, 72-hour Artemis cartridge pods, and an interactive Earth–Moon light-speed calculator.</p>"
        "<span class='ea-meta' style='display:inline-block;margin-top:.7rem'>Read Lunar Base Dispatches &rarr;</span></a>"
        "</section>",

        # Live Global News
        "<section style='margin-top:1.6rem' aria-label='Latest Global Nintendo Dispatches'>"
        "<span class='ea-kicker'>Verified Headlines · Worldwide Coverage</span>"
        "<h2 style='margin:.25rem 0 .9rem'>Latest Global Nintendo News</h2>"
        f"{news_cards_html(news_items, 6)}</section>",

        conversion_strip_html(P, "Global Nintendo Network"),

        # Client-side search across all 45k+ cities via prefix buckets
        f"""<script>
(function(){{
  var ROOT = {json.dumps(P)};
  var inp = document.getElementById('rr-global-city-q');
  var res = document.getElementById('rr-global-city-results');
  var st = document.getElementById('rr-global-city-status');
  var cache = {{}};
  var topCities = [];
  var manifest = null;

  function esc(s){{ return String(s||'').replace(/[&<>"']/g, function(c){{return ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}})[c];}}); }}
  function norm(s){{ return (s||'').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().trim(); }}

  function render(rows){{
    if(!rows.length){{
      res.innerHTML = '<div style="color:var(--ea-muted);font-size:.92rem">No matching city found. Try another spelling.</div>';
      return;
    }}
    res.innerHTML = rows.slice(0, 12).map(function(r){{
      var cname = (manifest && manifest.countries && manifest.countries[r[3]]) ? manifest.countries[r[3]].name : r[3];
      return '<a class="ea-card" href="'+ROOT+'/global/cities/?city='+r[0]+'" style="padding:.8rem .95rem;display:block;text-decoration:none">'
        +'<div style="font-weight:700;color:var(--ea-text)">'+esc(r[1])+' <span style="color:var(--ea-amber-bright);font-size:.82rem">'+esc(r[3])+'</span></div>'
        +'<div style="font-size:.83rem;color:var(--ea-muted)">'+esc(cname)+' · Pop '+Number(r[6]).toLocaleString()+'</div>'
        +'<div style="font-size:.78rem;color:var(--ea-lavender);margin-top:.2rem">'+esc(r[7])+' &rarr;</div>'
        +'</a>';
    }}).join('');
  }}

  Promise.all([
    fetch(ROOT + '/data/cities/manifest.json').then(function(r){{return r.json();}}),
    fetch(ROOT + '/data/cities/search-top.json').then(function(r){{return r.json();}})
  ]).then(function(arr){{
    manifest = arr[0];
    topCities = arr[1];
    render(topCities.slice(0, 8));
  }}).catch(function(){{}});

  async function doSearch(q){{
    var nq = norm(q);
    if(!nq){{
      st.textContent = 'Ready · Top cities shown';
      render(topCities.slice(0, 8));
      return;
    }}
    var pfx = (nq[0] >= 'a' && nq[0] <= 'z') ? nq[0] : '_';
    if(!cache[pfx]){{
      st.textContent = 'Loading "' + pfx.toUpperCase() + '" directory...';
      try {{
        var r = await fetch(ROOT + '/data/cities/by-prefix/' + pfx + '.json');
        cache[pfx] = await r.json();
      }} catch(e) {{
        cache[pfx] = topCities;
      }}
    }}
    var pool = cache[pfx];
    var hits = [];
    for(var i=0;i<pool.length;i++){{
      var row = pool[i];
      if(norm(row[2]).indexOf(nq) !== -1 || norm(row[1]).indexOf(nq) !== -1){{
        hits.push(row);
        if(hits.length >= 24) break;
      }}
    }}
    st.textContent = hits.length + (hits.length >= 24 ? '+ matches' : ' matches');
    render(hits);
  }}

  var t = null;
  inp.addEventListener('input', function(){{
    clearTimeout(t);
    var v = inp.value;
    t = setTimeout(function(){{ doSearch(v); }}, 120);
  }});
}})();
</script>""",
    ]

    graph = [
        {
            "@type": "CollectionPage",
            "name": "Global, Continental & 45,000+ Cities Nintendo Hub",
            "url": canonical,
            "description": f"Worldwide Nintendo Switch 2 directory spanning {total_cities:,} GeoNames cities across {total_countries} countries and 5 continental hubs.",
        }
    ]
    out_html = B.page(
        "Global Nintendo Switch 2 Hub — 5 Continents & 45,000+ Cities | RR Plays",
        f"Explore {total_cities:,} GeoNames cities across {total_countries} countries, 5 continental Nintendo Switch 2 hubs, the New Zealand release cascade, and Lunar Base One.",
        canonical,
        "\n".join(body),
        [("Home", f"{P}/"), ("Global Hub", canonical)],
        graph=graph,
        section="global",
    )
    out = ROOT / "global" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_html, encoding="utf-8")


def build_continental_hubs(manifest, news_items):
    P, BASE = B.P, B.BASE
    for slug, meta in CONTINENTS.items():
        canonical = f"{BASE}/global/{slug}/"
        cstats = manifest["continents"][slug]
        hub_countries = [
            c for c in manifest["countries"].values() if c["hub"] == slug
        ]
        hub_countries.sort(key=lambda c: c["cities"], reverse=True)

        country_cards = []
        for c in hub_countries:
            top_links = " · ".join(
                f"<a href='{P}/global/cities/?city={t[0]}'>{html.escape(t[1])}</a>"
                for t in c["top"][:4]
            )
            country_cards.append(
                f"<div class='ea-card rr-country-card' data-country='{html.escape(c['name'].lower())} {html.escape(c['iso'].lower())}' "
                "style='padding:1rem 1.1rem;display:flex;flex-direction:column;gap:.35rem'>"
                f"<div style='display:flex;justify-content:space-between;align-items:baseline;gap:.5rem'>"
                f"<h3 style='margin:0;font-size:1.08rem'>{html.escape(c['name'])}</h3>"
                f"<span class='ea-kicker' style='margin:0'>{html.escape(c['iso'])} · {c['cities']:,} cities</span></div>"
                f"<div style='font-size:.84rem;color:var(--ea-muted)'>Capital: {html.escape(c['capital'] or '—')} · Language: {html.escape(c['lang'])} · Currency: {html.escape(c['currency'])}</div>"
                f"<div style='font-size:.84rem;margin-top:.2rem'>{top_links}</div>"
                "</div>"
            )

        body = [
            global_subnav(P, slug),
            "<section class='ea-bento' aria-label='Continental Hub Overview'>"
            "<div class='ea-card ea-col-8' style='padding:1.5rem clamp(1.1rem,3vw,1.85rem)'>"
            f"<span class='ea-kicker' style='color:{meta['accent']}'>{html.escape(meta['kicker'])}</span>"
            f"<h1 style='margin:.35rem 0 .6rem'>{html.escape(meta['name'])} Nintendo Switch 2 Hub</h1>"
            f"<p class='ea-deck' style='margin:0 0 1rem;color:var(--ea-muted);max-width:64ch'>{html.escape(meta['desc'])}</p>"
            "<div class='ea-hero-actions' style='display:flex;flex-wrap:wrap;gap:.65rem'>"
            f"<a class='btn' href='{P}/global/cities/'>Open Interactive City Hub &rarr;</a>"
            f"<a class='btn ghost' href='{P}/global/release-cascade/'>NZ Release Cascade</a>"
            f"<a class='btn ghost' href='{P}/global/'>All 5 Continents</a>"
            "</div></div>"
            "<div class='ea-card ea-col-4' style='padding:1.35rem;display:grid;gap:.75rem;align-content:center'>"
            f"<div><span class='ea-kicker'>Indexed Cities (10k+ Pop)</span><div style='font-size:1.95rem;font-weight:800;color:{meta['accent']}'>{cstats['cities']:,}</div></div>"
            f"<div><span class='ea-kicker'>Countries &amp; Territories</span><div style='font-size:1.4rem;font-weight:700'>{cstats['countries']}</div></div>"
            "</div></section>",

            # Regional eShop & Broadcast guide
            "<section class='ea-bento' style='margin-top:1.4rem' aria-label='Regional eShop and Broadcast Timing'>"
            "<div class='ea-card ea-col-6' style='padding:1.25rem'>"
            "<span class='ea-kicker'>eShop &amp; Midnight Unlock Guide</span>"
            "<h2 style='margin:.3rem 0 .45rem;font-size:1.2rem'>Regional Storefront &amp; Unlock Timing</h2>"
            f"<p style='margin:0;color:var(--ea-muted)'>{html.escape(meta['eshop_note'])}</p></div>"
            "<div class='ea-card ea-col-6' style='padding:1.25rem'>"
            "<span class='ea-kicker'>Nintendo Direct Schedule</span>"
            "<h2 style='margin:.3rem 0 .45rem;font-size:1.2rem'>Local Watch-Party Window</h2>"
            f"<p style='margin:0;color:var(--ea-muted)'>{html.escape(meta['direct_note'])}</p></div>"
            "</section>",

            # Filterable Country Directory
            "<section style='margin-top:1.6rem' aria-label='Country Directory'>"
            "<div style='display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:.75rem;margin-bottom:.9rem'>"
            f"<div><span class='ea-kicker'>{html.escape(meta['name'])} Directory</span><h2 style='margin:.2rem 0 0'>{cstats['countries']} Countries &amp; Top City Hubs</h2></div>"
            "<input id='rr-country-filter' type='search' placeholder='Filter countries...' "
            "style='min-width:220px;padding:.55rem .85rem;border-radius:10px;border:1px solid var(--ea-border-interactive);background:var(--ea-panel);color:var(--ea-text)'>"
            "</div>"
            "<div id='rr-country-grid' style='display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:.85rem'>"
            + "".join(country_cards)
            + "</div></section>",

            # Live Nintendo News
            "<section style='margin-top:1.6rem' aria-label='Nintendo News and Blog Stream'>"
            "<span class='ea-kicker'>Live Regional Feed · Verified Dispatches</span>"
            "<h2 style='margin:.25rem 0 .9rem'>Latest Nintendo News &amp; Guides</h2>"
            f"{news_cards_html(news_items, 6)}</section>",

            conversion_strip_html(P, f"{meta['name']} Nintendo Hub"),

            """<script>
(function(){
  var f = document.getElementById('rr-country-filter');
  if(!f) return;
  f.addEventListener('input', function(){
    var q = (f.value||'').toLowerCase().trim();
    document.querySelectorAll('.rr-country-card').forEach(function(el){
      el.style.display = (!q || el.dataset.country.indexOf(q) !== -1) ? '' : 'none';
    });
  });
})();
</script>""",
        ]

        out_html = B.page(
            f"{meta['name']} Nintendo Switch 2 Hub ({cstats['cities']:,} Cities) | RR Plays",
            meta["desc"],
            canonical,
            "\n".join(body),
            [("Home", f"{P}/"), ("Global Hub", f"{P}/global/"), (meta["name"], canonical)],
            graph=[{"@type": "CollectionPage", "name": f"{meta['name']} Nintendo Hub", "url": canonical}],
            section="global",
        )
        out = ROOT / "global" / slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(out_html, encoding="utf-8")


def build_cities_hub(manifest, news_items, releases):
    P, BASE = B.P, B.BASE
    canonical = f"{BASE}/global/cities/"
    total_cities = manifest["total_cities"]

    # Write feed-data.json so interactive city pages display live news + releases
    feed_data = {
        "updated": B.TODAY.strftime("%Y-%m-%d"),
        "news": news_items[:10],
        "next_release": releases[0] if releases else None,
        "blog_highlights": [
            {
                "title": "Switch 2 GameChat Camera Hands-On Review & FPS Lock Breakdown",
                "url": f"{P}/accessories/switch-2-gamechat-camera-review/",
                "kicker": "Hardware Review",
            },
            {
                "title": "Official Switch 2 Gear, Special Editions & Pro Equipment Hub",
                "url": f"{P}/gear/",
                "kicker": "Gear Hub",
            },
            {
                "title": "New Zealand Timezone Release Cascade — Live Switch 2 Unlock Tracker",
                "url": f"{P}/global/release-cascade/",
                "kicker": "Launch Tracker",
            },
            {
                "title": "Lunar Base One — Cozy Switch 2 Dispatches From Tranquility Outpost",
                "url": f"{P}/lunar-base/",
                "kicker": "Lunar Satire Blog",
            },
        ],
    }
    (ROOT / "global" / "feed-data.json").write_text(
        json.dumps(feed_data, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    body = [
        global_subnav(P, "cities"),
        "<section class='ea-card' style='padding:1.45rem clamp(1.1rem,3vw,1.85rem)' aria-label='Interactive City Hub Search'>"
        "<span class='ea-kicker'>Interactive GeoNames City Hub · Single Canonical App</span>"
        "<h1 style='margin:.3rem 0 .5rem'>Interactive Nintendo City Hub (45,000+ Cities)</h1>"
        "<p style='margin:0 0 1rem;color:var(--ea-muted);max-width:68ch'>"
        f"Look up any of {total_cities:,} real cities worldwide (population 10,000+) for live local time, "
        "exact coordinates, eShop region, local language, an in-universe fictional local host persona, "
        "and paired Nintendo news and guides."
        "</p>"
        "<div style='display:flex;gap:.65rem;flex-wrap:wrap;align-items:center'>"
        "<label for='rr-city-search' class='sr-only'>Search city</label>"
        "<input id='rr-city-search' type='search' placeholder='Search any city on Earth (e.g. Oslo, Auckland, Kyoto, Bergen, Austin)...' "
        "style='flex:1;min-width:250px;padding:.75rem 1rem;border-radius:12px;border:1px solid var(--ea-border-interactive);background:var(--ea-panel);color:var(--ea-text);font-size:1rem'>"
        "<span id='rr-city-status' style='font-size:.86rem;color:var(--ea-muted)'>Default city loaded</span>"
        "</div>"
        "<div id='rr-city-suggest' style='display:flex;flex-wrap:wrap;gap:.45rem;margin-top:.75rem'></div>"
        "</section>",

        # Dynamic City Card
        "<section id='rr-city-stage' class='ea-bento' style='margin-top:1.35rem' aria-live='polite'>"
        "<div class='ea-card ea-col-8' style='padding:1.45rem'>"
        "<span id='rr-c-kicker' class='ea-kicker'>Loading City Profile...</span>"
        "<h2 id='rr-c-title' style='margin:.3rem 0 .45rem;font-size:1.85rem'>Oslo, Norway</h2>"
        "<p id='rr-c-meta' style='margin:0 0 1rem;color:var(--ea-muted)'>GeoNames #3143244 · Europe</p>"
        "<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:.75rem'>"
        "<div class='ea-card' style='padding:.85rem;background:var(--ea-panel)'><span class='ea-kicker'>Live Local Clock</span><div id='rr-c-clock' style='font-size:1.35rem;font-weight:800;color:var(--ea-amber-bright)'>--:--:--</div><div id='rr-c-tz' style='font-size:.8rem;color:var(--ea-muted)'>Europe/Oslo</div></div>"
        "<div class='ea-card' style='padding:.85rem;background:var(--ea-panel)'><span class='ea-kicker'>Coordinates</span><div id='rr-c-coords' style='font-size:1.1rem;font-weight:700'>59.9127, 10.7461</div><div id='rr-c-pop' style='font-size:.8rem;color:var(--ea-muted)'>Population</div></div>"
        "<div class='ea-card' style='padding:.85rem;background:var(--ea-panel)'><span class='ea-kicker'>eShop &amp; Language</span><div id='rr-c-eshop' style='font-size:.98rem;font-weight:700'>Nintendo eShop Europe</div><div id='rr-c-lang' style='font-size:.8rem;color:var(--ea-muted)'>Norwegian</div></div>"
        "</div>"
        "<div id='rr-c-release-bar' class='ea-card' style='margin-top:1rem;padding:.9rem 1rem;background:var(--ea-surface-raised);border-color:var(--ea-border-active)'>"
        "<span class='ea-kicker'>Next Switch 2 Launch Watch</span>"
        "<div id='rr-c-release-text' style='font-size:.95rem;margin-top:.25rem'>Loading next release timing...</div>"
        "</div>"
        "</div>"

        # Fictional Local Host Persona Card (clearly labeled!)
        "<div class='ea-card ea-col-4' style='padding:1.35rem;display:flex;flex-direction:column;gap:.55rem'>"
        "<span class='ea-kicker' style='color:var(--ea-lavender)'>Fictional Local Host · In-Universe Persona</span>"
        "<h3 id='rr-h-name' style='margin:0;font-size:1.25rem'>Host Loading...</h3>"
        "<div id='rr-h-role' style='font-size:.86rem;color:var(--ea-amber-bright);font-weight:600'></div>"
        "<p id='rr-h-bio' style='margin:.2rem 0;color:var(--ea-muted);font-size:.92rem'></p>"
        "<p id='rr-h-tip' style='margin:0;font-size:.88rem;padding:.7rem;border-radius:10px;background:var(--ea-panel);border:1px solid var(--ea-border)'></p>"
        "<span style='font-size:.76rem;color:var(--ea-muted);margin-top:auto'>Note: Local host personas are clearly labeled fictional community guides created for fun across our 45,000+ city index.</span>"
        "</div></section>",

        # Paired Blog & News Streams
        "<section style='margin-top:1.5rem' aria-label='Paired Nintendo Blog and News Streams'>"
        "<div class='ea-bento'>"
        "<div class='ea-card ea-col-6' style='padding:1.3rem'>"
        "<span class='ea-kicker'>RR Plays Featured Guides</span>"
        "<h2 style='margin:.25rem 0 .75rem;font-size:1.25rem'>Switch 2 Blog &amp; Hardware Stream</h2>"
        "<div id='rr-c-blog' style='display:grid;gap:.65rem'></div></div>"
        "<div class='ea-card ea-col-6' style='padding:1.3rem'>"
        "<span class='ea-kicker'>Verified Global Headlines</span>"
        "<h2 style='margin:.25rem 0 .75rem;font-size:1.25rem'>Live Nintendo News Stream</h2>"
        "<div id='rr-c-news' style='display:grid;gap:.65rem'></div></div>"
        "</div></section>",

        conversion_strip_html(P, "Interactive City Hub"),

        f"""<script>
(function(){{
  var ROOT = {json.dumps(P)};
  var FIRST = ['Sora','Mina','Kaito','Astrid','Liam','Nadia','Mateo','Hana','Toby','Freja','Kenji','Elena','Noah','Yuki','Omar','Clara','Devon','Priya','Lucas','Aoi'];
  var LAST = ['Kestrel','Voss','Tanaka','Solberg','Mercer','Alvarez','Lind','Okafor','Bennett','Sato','Moreau','Kowalski','Reyes','Bauer','Haddad','Silva','Cho','Nyman','Patel','Quinn'];
  var GENRES = ['Mario Kart World time-trialist','Zelda lore & dungeon cartographer','Tactical RPG & Disgaea strategist','Cozy indie & couch co-op host','Metroidvania speed-route runner','Switch 2 handheld & GameChat tinkerer'];
  var SPOTS = ['a warm corner café with strong espresso','a sunlit neighborhood game lounge','a cozy living-room CRT-and-OLED desk','a bustling commuter train handheld session','a late-night rooftop co-op meetup'];
  var TIPS = [
    'Pre-load major Switch 2 eShop titles 48 hours early so midnight unlocks start on the dot.',
    'Pair a microSD Express card before big launch weeks to keep load screens snappy in handheld mode.',
    'Use local wireless when friends visit in person for zero-latency Mario Kart World and party nights.',
    'Check the New Zealand Release Cascade to see first impressions rolling in before your local midnight.',
    'Keep a USB-C power bank handy for long weekend Zelda or RPG marathons on the go.'
  ];

  var manifest = null, feedData = null, topCities = [], pfxCache = {{}}, idCache = {{}}, activeCity = null, clockTimer = null;
  function esc(s){{ return String(s||'').replace(/[&<>"']/g, function(c){{return ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}})[c];}}); }}
  function norm(s){{ return (s||'').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().trim(); }}
  function hashInt(n){{ var x = (n ^ 0x9e3779b9) >>> 0; x = Math.imul(x ^ (x >>> 16), 0x85ebca6b) >>> 0; return (x ^ (x >>> 13)) >>> 0; }}

  function updateClock(){{
    if(!activeCity) return;
    var tz = activeCity[7] || 'UTC';
    try {{
      var now = new Date();
      document.getElementById('rr-c-clock').textContent = new Intl.DateTimeFormat('en-GB', {{
        timeZone: tz, hour:'2-digit', minute:'2-digit', second:'2-digit', hour12:false
      }}).format(now);
    }} catch(e) {{
      document.getElementById('rr-c-clock').textContent = new Date().toISOString().slice(11,19) + ' UTC';
    }}
  }}

  function showCity(row){{
    activeCity = row;
    var cc = row[3];
    var cinfo = (manifest && manifest.countries && manifest.countries[cc]) || {{name:cc, hub:'europe', eshop:'Nintendo eShop', lang:'English', currency:'USD'}};
    document.getElementById('rr-c-kicker').textContent = 'GeoNames #' + row[0] + ' · ' + cinfo.hub.replace(/-/g,' ').toUpperCase();
    document.getElementById('rr-c-title').textContent = row[1] + ', ' + cinfo.name;
    document.getElementById('rr-c-meta').textContent = 'Verified city hub · Currency: ' + cinfo.currency + ' · Timezone: ' + row[7];
    document.getElementById('rr-c-tz').textContent = row[7];
    document.getElementById('rr-c-coords').textContent = Number(row[4]).toFixed(4) + ', ' + Number(row[5]).toFixed(4);
    document.getElementById('rr-c-pop').textContent = 'Population: ' + Number(row[6]).toLocaleString();
    document.getElementById('rr-c-eshop').textContent = cinfo.eshop;
    document.getElementById('rr-c-lang').textContent = 'Primary language: ' + cinfo.lang;

    var h = hashInt(row[0]);
    var hName = FIRST[h % FIRST.length] + ' ' + LAST[(h >>> 5) % LAST.length];
    var hGenre = GENRES[(h >>> 10) % GENRES.length];
    var hSpot = SPOTS[(h >>> 15) % SPOTS.length];
    var hTip = TIPS[(h >>> 20) % TIPS.length];
    document.getElementById('rr-h-name').textContent = hName + ' (Fictional Host)';
    document.getElementById('rr-h-role').textContent = row[1] + ' · ' + hGenre;
    document.getElementById('rr-h-bio').textContent = 'Broadcasting our in-universe ' + row[1] + ' dispatch from ' + hSpot + ', tracking ' + cinfo.eshop + ' unlock hours and cozy Switch 2 sessions.';
    document.getElementById('rr-h-tip').textContent = 'Local Tip: ' + hTip;

    if(feedData && feedData.next_release){{
      var nr = feedData.next_release;
      document.getElementById('rr-c-release-text').innerHTML = '<strong>' + esc(nr.name) + '</strong> (' + esc(nr.date) + ') — <a href="' + ROOT + '/global/release-cascade/">Track New Zealand &rarr; ' + esc(row[1]) + ' unlock wave</a>';
    }}

    if(history && history.replaceState){{
      history.replaceState(null, '', ROOT + '/global/cities/?city=' + row[0]);
    }}
    updateClock();
    clearInterval(clockTimer);
    clockTimer = setInterval(updateClock, 1000);
  }}

  async function loadById(gid){{
    var bkt = String(gid % 32).padStart(2, '0');
    if(!idCache[bkt]){{
      var r = await fetch(ROOT + '/data/cities/by-id/' + bkt + '.json');
      idCache[bkt] = await r.json();
    }}
    var found = idCache[bkt].find(function(x){{ return x[0] === gid; }});
    return found || topCities[0];
  }}

  function renderStreams(){{
    if(!feedData) return;
    document.getElementById('rr-c-blog').innerHTML = (feedData.blog_highlights || []).map(function(b){{
      return '<a class="ea-card" href="'+esc(b.url)+'" style="padding:.8rem .95rem;display:block;text-decoration:none">'
        +'<span class="ea-kicker">'+esc(b.kicker)+'</span><div style="font-weight:700;margin-top:.2rem">'+esc(b.title)+'</div></a>';
    }}).join('');
    document.getElementById('rr-c-news').innerHTML = (feedData.news || []).slice(0,5).map(function(n){{
      return '<a class="ea-card" href="'+esc(n.url)+'" rel="noopener" target="_blank" style="padding:.8rem .95rem;display:block;text-decoration:none">'
        +'<span class="ea-kicker">'+esc(n.outlet)+' · '+esc(n.date)+'</span><div style="font-weight:700;margin-top:.2rem">'+esc(n.title)+'</div></a>';
    }}).join('');
  }}

  var inp = document.getElementById('rr-city-search');
  var sug = document.getElementById('rr-city-suggest');
  var st = document.getElementById('rr-city-status');

  function renderSuggest(rows){{
    sug.innerHTML = rows.slice(0, 10).map(function(r){{
      return '<button type="button" class="pill" data-gid="'+r[0]+'" style="cursor:pointer">'+esc(r[1])+', '+esc(r[3])+'</button>';
    }}).join('');
    sug.querySelectorAll('button[data-gid]').forEach(function(btn){{
      btn.addEventListener('click', function(){{
        var id = Number(btn.getAttribute('data-gid'));
        var m = rows.find(function(x){{return x[0]===id;}});
        if(m) showCity(m);
      }});
    }});
  }}

  var t = null;
  inp.addEventListener('input', function(){{
    clearTimeout(t);
    var v = inp.value;
    t = setTimeout(async function(){{
      var nq = norm(v);
      if(!nq){{ renderSuggest(topCities.slice(0, 8)); st.textContent = 'Top cities shown'; return; }}
      var pfx = (nq[0] >= 'a' && nq[0] <= 'z') ? nq[0] : '_';
      if(!pfxCache[pfx]){{
        st.textContent = 'Loading directory...';
        var r = await fetch(ROOT + '/data/cities/by-prefix/' + pfx + '.json');
        pfxCache[pfx] = await r.json();
      }}
      var hits = [];
      var pool = pfxCache[pfx];
      for(var i=0;i<pool.length;i++){{
        if(norm(pool[i][2]).indexOf(nq) !== -1 || norm(pool[i][1]).indexOf(nq) !== -1){{
          hits.push(pool[i]);
          if(hits.length >= 16) break;
        }}
      }}
      st.textContent = hits.length + ' matches';
      renderSuggest(hits);
    }}, 120);
  }});

  Promise.all([
    fetch(ROOT + '/data/cities/manifest.json').then(function(r){{return r.json();}}),
    fetch(ROOT + '/data/cities/search-top.json').then(function(r){{return r.json();}}),
    fetch(ROOT + '/global/feed-data.json').then(function(r){{return r.json();}})
  ]).then(async function(arr){{
    manifest = arr[0]; topCities = arr[1]; feedData = arr[2];
    renderStreams();
    renderSuggest(topCities.slice(0, 8));
    var params = new URLSearchParams(location.search);
    var qid = Number(params.get('city') || 3143244);
    var city = await loadById(qid);
    if(city) showCity(city);
    st.textContent = manifest.total_cities.toLocaleString() + ' cities ready';
  }});
}})();
</script>""",
    ]

    out_html = B.page(
        "Interactive Nintendo City Hub — 45,000+ Cities Worldwide | RR Plays",
        f"Live local clocks, eShop regions, coordinates, fictional local host personas, and Nintendo Switch 2 streams across {total_cities:,} GeoNames cities.",
        canonical,
        "\n".join(body),
        [("Home", f"{P}/"), ("Global Hub", f"{P}/global/"), ("Cities", canonical)],
        graph=[{"@type": "WebApplication", "name": "RR Plays Interactive Nintendo City Hub", "url": canonical}],
        section="global",
    )
    out = ROOT / "global" / "cities" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_html, encoding="utf-8")


def build_release_cascade(releases):
    P, BASE = B.P, B.BASE
    canonical = f"{BASE}/global/release-cascade/"

    zones = [
        {"code": "NZ-NZDT", "city": "Auckland, New Zealand", "tz": "Pacific/Auckland", "utc_offset": 13, "badge": "FIRST ON EARTH", "note": "Midnight eShop wave begins here (UTC+13 NZDT / UTC+12 NZST)."},
        {"code": "AU-AEDT", "city": "Sydney, Australia", "tz": "Australia/Sydney", "utc_offset": 11, "badge": "+2h AFTER NZ", "note": "East Coast Australia joins two hours after Auckland."},
        {"code": "JP-JST", "city": "Tokyo & Kyoto, Japan", "tz": "Asia/Tokyo", "utc_offset": 9, "badge": "+4h AFTER NZ", "note": "Nintendo's home storefront unlocks at 00:00 JST."},
        {"code": "EU-CET", "city": "Oslo, Berlin & Paris", "tz": "Europe/Oslo", "utc_offset": 1, "badge": "+12h AFTER NZ", "note": "Central Europe unlocks at midnight CET (UTC+1 / UTC+2 CEST)."},
        {"code": "UK-GMT", "city": "London & Dublin", "tz": "Europe/London", "utc_offset": 0, "badge": "+13h AFTER NZ", "note": "UK & Ireland eShop midnight unlock."},
        {"code": "US-EST", "city": "New York & Toronto", "tz": "America/New_York", "utc_offset": -5, "badge": "+18h AFTER NZ", "note": "North American digital midnight unlock (simultaneous across US/CA)."},
        {"code": "US-PST", "city": "Los Angeles & Seattle", "tz": "America/Los_Angeles", "utc_offset": -8, "badge": "21:00 NIGHT BEFORE", "note": "US Pacific players unlock at 21:00 PT alongside Eastern midnight!"},
        {"code": "HI-HST", "city": "Honolulu, Hawaii", "tz": "Pacific/Honolulu", "utc_offset": -10, "badge": "19:00 NIGHT BEFORE", "note": "Hawaii unlocks at 19:00 HST on the North American eShop."},
    ]

    rel_options = "".join(
        f"<option value='{i}'>{html.escape(r['date'])} — {html.escape(r['name'])}</option>"
        for i, r in enumerate(releases)
    )

    body = [
        global_subnav(P, "cascade"),
        "<section class='ea-card' style='padding:1.5rem clamp(1.1rem,3vw,1.85rem)' aria-label='New Zealand Timezone Release Cascade'>"
        "<span class='ea-kicker'>Switch 2 Launch Wave Tracker · Starting in Auckland (UTC+13 / UTC+12)</span>"
        "<h1 style='margin:.35rem 0 .55rem'>New Zealand Timezone Release Cascade</h1>"
        "<p class='ea-deck' style='margin:0 0 1rem;color:var(--ea-muted);max-width:68ch'>"
        "Every major Nintendo Switch 2 digital release rolls westward around the globe—starting first in "
        "<strong>New Zealand</strong> and sweeping through Australia, Japan, Europe, the UK, and the Americas. "
        "Pick any upcoming Switch 2 release below to track live countdown timers across every major timezone."
        "</p>"
        "<div style='display:flex;flex-wrap:wrap;gap:.75rem;align-items:center'>"
        "<label for='rr-rel-pick' style='font-weight:700;font-size:.92rem'>Select Upcoming Release:</label>"
        f"<select id='rr-rel-pick' style='flex:1;min-width:260px;padding:.65rem .9rem;border-radius:10px;border:1px solid var(--ea-border-interactive);background:var(--ea-panel);color:var(--ea-text);font-size:.95rem'>{rel_options}</select>"
        "</div>"
        "<p id='rr-rel-fact' style='margin:.85rem 0 0;color:var(--ea-lavender);font-size:.92rem'></p>"
        "</section>",

        # Live Cascade Grid
        "<section style='margin-top:1.4rem' aria-label='Live Timezone Countdowns'>"
        "<div id='rr-cascade-grid' style='display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:.9rem'></div>"
        "</section>",

        # Lunar Base Bonus Wave
        "<section class='ea-card' style='margin-top:1.35rem;padding:1.25rem;border-color:var(--ea-lavender-strong)' aria-label='Lunar Base One Bonus Arrival'>"
        "<span class='ea-kicker' style='color:var(--ea-lavender)'>Off-World Bonus Wave · Artemis Lunar Transfer</span>"
        "<h2 style='margin:.25rem 0 .4rem;font-size:1.2rem'>Lunar Base One Arrival Window (+24h Staging + 72h Artemis Transit)</h2>"
        "<p id='rr-lunar-wave' style='margin:0;color:var(--ea-muted)'>Calculating Earth-to-Moon cargo pod arrival...</p>"
        f"<p style='margin:.6rem 0 0'><a href='{P}/lunar-base/'>Read the warm Lunar Base One dispatches &rarr;</a></p>"
        "</section>",

        # Practical eShop Regional Unlock Tips
        "<section class='ea-bento' style='margin-top:1.45rem' aria-label='Switch 2 eShop Regional Unlock Guide'>"
        "<div class='ea-card ea-col-4' style='padding:1.2rem'><span class='ea-kicker'>Tip 01 · Pre-Load</span>"
        "<h3 style='margin:.3rem 0 .4rem'>Pre-Load 7 Days Ahead</h3>"
        "<p style='margin:0;color:var(--ea-muted);font-size:.92rem'>Nintendo Switch 2 pre-orders charge and pre-load roughly one week before launch so the midnight check takes seconds.</p></div>"
        "<div class='ea-card ea-col-4' style='padding:1.2rem'><span class='ea-kicker'>Tip 02 · Storefront Region</span>"
        "<h3 style='margin:.3rem 0 .4rem'>Unlock Follows Storefront</h3>"
        "<p style='margin:0;color:var(--ea-muted);font-size:.92rem'>Your unlock clock matches the Nintendo Account region where you bought the game—not your console's display clock.</p></div>"
        "<div class='ea-card ea-col-4' style='padding:1.2rem'><span class='ea-kicker'>Tip 03 · US Pacific Perk</span>"
        "<h3 style='margin:.3rem 0 .4rem'>21:00 PT / 19:00 HST</h3>"
        "<p style='margin:0;color:var(--ea-muted);font-size:.92rem'>North American first-party digital launches unlock together at 00:00 Eastern—giving West Coast and Hawaii players an early evening start.</p></div>"
        "</section>",

        conversion_strip_html(P, "New Zealand Release Cascade"),

        f"""<script>
(function(){{
  var RELEASES = {json.dumps(releases, ensure_ascii=False)};
  var ZONES = {json.dumps(zones, ensure_ascii=False)};
  var pick = document.getElementById('rr-rel-pick');
  var grid = document.getElementById('rr-cascade-grid');
  var fact = document.getElementById('rr-rel-fact');
  var lunarEl = document.getElementById('rr-lunar-wave');

  function esc(s){{ return String(s||'').replace(/[&<>"']/g, function(c){{return ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}})[c];}}); }}

  function fmtDur(ms){{
    if(ms <= 0) return 'UNLOCKED NOW';
    var s = Math.floor(ms/1000);
    var d = Math.floor(s/86400); s %= 86400;
    var h = Math.floor(s/3600); s %= 3600;
    var m = Math.floor(s/60); s %= 60;
    return (d > 0 ? d + 'd ' : '') + String(h).padStart(2,'0') + 'h ' + String(m).padStart(2,'0') + 'm ' + String(s).padStart(2,'0') + 's';
  }}

  function unlockUtcMs(dateStr, zone){{
    // Compute midnight on dateStr in target zone using fixed representative offset
    // US-PST & HI-HST share US-EST midnight (UTC+5h)
    var effOffset = (zone.code === 'US-PST' || zone.code === 'HI-HST') ? -5 : zone.utc_offset;
    var parts = dateStr.split('-').map(Number);
    return Date.UTC(parts[0], parts[1]-1, parts[2], 0, 0, 0) - effOffset * 3600 * 1000;
  }}

  function render(){{
    var rel = RELEASES[Number(pick.value || 0)] || RELEASES[0];
    if(!rel) return;
    fact.textContent = rel.fact || ('Release date: ' + rel.date);
    var now = Date.now();
    grid.innerHTML = ZONES.map(function(z){{
      var target = unlockUtcMs(rel.date, z);
      var diff = target - now;
      var localClock = '';
      try {{
        localClock = new Intl.DateTimeFormat('en-GB', {{
          timeZone: z.tz, hour:'2-digit', minute:'2-digit', second:'2-digit', hour12:false
        }}).format(new Date(now));
      }} catch(e){{ localClock = '--:--'; }}
      var col = diff <= 0 ? '#34D399' : 'var(--ea-amber-bright)';
      return '<div class="ea-card" style="padding:1.1rem;display:flex;flex-direction:column;gap:.35rem">'
        +'<div style="display:flex;justify-content:space-between;align-items:center;gap:.4rem">'
        +'<span class="ea-kicker" style="margin:0">'+esc(z.code)+'</span>'
        +'<span style="font-size:.75rem;padding:.18rem .55rem;border-radius:999px;background:var(--ea-surface-raised);color:var(--ea-lavender)">'+esc(z.badge)+'</span></div>'
        +'<h3 style="margin:.1rem 0 0;font-size:1.1rem">'+esc(z.city)+'</h3>'
        +'<div style="font-size:1.45rem;font-weight:800;font-family:var(--ea-mono,monospace);color:'+col+'">'+fmtDur(diff)+'</div>'
        +'<div style="font-size:.82rem;color:var(--ea-muted)">Local clock: '+esc(localClock)+' ('+esc(z.tz)+')</div>'
        +'<p style="margin:.2rem 0 0;font-size:.84rem;color:var(--ea-muted)">'+esc(z.note)+'</p>'
        +'</div>';
    }}).join('');

    var nzMs = unlockUtcMs(rel.date, ZONES[0]);
    var lunarMs = nzMs + 96 * 3600 * 1000; // 24h orbital staging + 72h Artemis transit
    lunarEl.innerHTML = '<strong>' + esc(rel.name) + '</strong> reaches Tranquility Gaming Outpost in <strong>'
      + fmtDur(lunarMs - now) + '</strong> (24h orbital staging + 72h NASA Artemis lunar transfer after New Zealand midnight).';
  }}

  pick.addEventListener('change', render);
  render();
  setInterval(render, 1000);
}})();
</script>""",
    ]

    out_html = B.page(
        "New Zealand Timezone Release Cascade — Live Switch 2 Unlock Tracker | RR Plays",
        "Track upcoming Nintendo Switch 2 releases starting with New Zealand (UTC+13 / UTC+12) and rolling westward across Australia, Japan, Europe, the UK, and the Americas.",
        canonical,
        "\n".join(body),
        [("Home", f"{P}/"), ("Global Hub", f"{P}/global/"), ("NZ Release Cascade", canonical)],
        graph=[{"@type": "WebPage", "name": "New Zealand Timezone Release Cascade", "url": canonical}],
        section="global",
    )
    out = ROOT / "global" / "release-cascade" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_html, encoding="utf-8")


def build_lunar_base():
    P, BASE = B.P, B.BASE
    canonical = f"{BASE}/lunar-base/"
    hero_svg_path = ROOT / "lunar-base" / "lunar-outpost-hero.svg"
    write_lunar_hero_svg(hero_svg_path)
    hero_url = f"{BASE}/lunar-base/lunar-outpost-hero.svg"

    # 100% positive, warm, celebratory, zero-ridicule in-universe Nintendo satire posts
    posts = [
        {
            "slug": "mario-kart-world-2560ms-local-wireless",
            "title": "Mario Kart World at 2,560ms Round-Trip: How Local Wireless Turned Tranquility Base Into the Coziest Co-Op League Off-World",
            "date": "2026-12-21",
            "pub_dt": datetime.datetime(2026, 12, 21, 14, 0, tzinfo=datetime.timezone.utc),
            "kicker": "Outpost Log #01 · Multiplayer & Physics",
            "summary": "Light takes 1.28 seconds to cross from Earth to the Moon—and inside our habitat dome, eight Switch 2 consoles linked over local wireless run at a joyful 0ms while Earth friends cheer along live.",
            "paragraphs": [
                "At 384,400 kilometers from Earth, physics sets one polite house rule for online racing: even a photon traveling at 299,792 km/s needs 1.28 seconds to reach Earth and 1.28 seconds to bounce back. That 2,560-millisecond round trip makes cross-planetary drifting a delightfully philosophical experience.",
                "Instead of treating distance as a barrier, the crew at Tranquility Gaming Outpost discovered the purest magic Nintendo has always built into its handhelds: local wireless multiplayer. Eight Switch 2 systems gathered around the habitat's main table lock together at a crisp 0ms, turning Friday evenings under the lunar dome into the loudest, warmest Mario Kart World Grand Prix in the solar system.",
                "Even better, our Earth-side watch party still joins every single race. We beam our habitat feed down to mission friends with a gentle 1.28-second one-way light delay, and their celebratory messages arrive just as we cross the finish line. Distance changes the clock, never the camaraderie."
            ],
        },
        {
            "slug": "72-hour-artemis-supply-pod-anticipation",
            "title": "The 72-Hour Artemis Supply Pod: Why Waiting Three Days for a Switch 2 Cartridge Brought Back Childhood Launch-Day Magic",
            "date": "2026-12-19",
            "pub_dt": datetime.datetime(2026, 12, 19, 16, 30, tzinfo=datetime.timezone.utc),
            "kicker": "Outpost Log #02 · Artemis Transit & Nostalgia",
            "summary": "After New Zealand's midnight unlock and a 24-hour orbital staging window, every physical Switch 2 cartridge rides a real three-day NASA Artemis lunar transfer—and our crew treasures every hour of the countdown.",
            "paragraphs": [
                "Back on Earth, a midnight eShop unlock means you can jump into a brand-new Switch 2 adventure the moment the clock strikes twelve. Out here on the Sea of Tranquility, our physical game cases follow a grander itinerary: 24 hours of orbital staging followed by a real ~72-hour Artemis translunar coast straight to our landing pad.",
                "You might expect the crew to grow impatient during those 96 hours—yet the exact opposite happens. Tracking the cargo pod across cislunar space feels just like riding home from the game store as a kid, reading the box art by streetlight and imagining every boss fight ahead.",
                "By the time the airlock opens and the crisp Switch 2 cartridges float gently across the mess hall in 1/6th gravity, everyone has brewed cocoa, cleared their evening shift, and gathered for a shared first-boot celebration. Good things truly shine when you look forward to them together."
            ],
        },
        {
            "slug": "gamechat-under-earthrise-lunar-cupola",
            "title": "GameChat Under Earthrise: Hosting 384,400-Kilometer Family Game Nights From the Lunar Cupola",
            "date": "2026-12-17",
            "pub_dt": datetime.datetime(2026, 12, 17, 18, 0, tzinfo=datetime.timezone.utc),
            "kicker": "Outpost Log #03 · Cozy Community & GameChat",
            "summary": "How our crew sets up the Switch 2 GameChat Camera beside the cupola viewport so family on Earth can see both the whole lunar team and a glowing blue Earthrise in one wide 110-degree frame.",
            "paragraphs": [
                "One of the most heartwarming rituals at Lunar Base One happens every Sunday evening, when we dock a Switch 2 beside the cupola window and launch a GameChat session with family back home. Thanks to the camera's wide 110-degree field of view, the entire four-person crew fits comfortably around the table without anyone squeezing out of frame.",
                "With a 1.28-second one-way light-speed pause between sentences, everyone naturally slows down, listens closely, and laughs a little longer at every victory screen. Turn-based RPG nights, cozy island tours, and Zelda puzzle-solving feel tailor-made for deep-space video calls.",
                "Whenever Earth hangs bright and blue right over our shoulders in the viewport, it is impossible not to smile. Whether you are playing on a couch in Oslo, a commuter train in Tokyo, or a sunlit dome on the Moon, a great Nintendo game shrinks 384,400 kilometers down to the size of one shared living room."
            ],
        },
    ]

    post_cards = []
    for p in posts:
        paras = "".join(f"<p style='margin:.65rem 0;color:var(--ea-text);line-height:1.7'>{html.escape(par)}</p>" for par in p["paragraphs"])
        post_cards.append(
            f"<article id='{html.escape(p['slug'])}' class='ea-card' style='padding:1.5rem clamp(1.1rem,3vw,1.9rem)'>"
            f"<span class='ea-kicker'>{html.escape(p['kicker'])} · {html.escape(p['date'])}</span>"
            f"<h2 style='margin:.3rem 0 .5rem'>{html.escape(p['title'])}</h2>"
            f"<p style='margin:0 0 .9rem;color:var(--ea-lavender);font-size:1.02rem;font-weight:500'>{html.escape(p['summary'])}</p>"
            f"{paras}"
            "</article>"
        )

    body = [
        global_subnav(P, "lunar"),
        # Hero
        "<section class='ea-bento' aria-label='Lunar Base One Hero'>"
        "<div class='ea-card ea-col-7' style='padding:1.5rem clamp(1.1rem,3vw,1.85rem)'>"
        "<span class='ea-kicker'>Positive In-Universe Nintendo Satire · Sea of Tranquility</span>"
        "<h1 style='margin:.35rem 0 .6rem'>Lunar Base One — Tranquility Gaming Outpost</h1>"
        "<p class='ea-deck' style='margin:0 0 1rem;color:var(--ea-muted);max-width:60ch'>"
        "Warm, optimistic Nintendo Switch 2 dispatches from our fictional lunar crew—celebrating low-gravity couch co-op, "
        "real NASA Artemis 72-hour cartridge supply pods, and the joyful physics of 1.28-second Earth–Moon light speed."
        "</p>"
        "<div class='ea-hero-actions' style='display:flex;flex-wrap:wrap;gap:.65rem'>"
        f"<a class='btn' href='{P}/lunar-base/feed.xml'>Subscribe via Lunar RSS &rarr;</a>"
        f"<a class='btn ghost' href='{P}/global/release-cascade/'>NZ Release Cascade</a>"
        f"<a class='btn ghost' href='{P}/global/'>Back to Earth Hubs</a>"
        "</div></div>"
        "<div class='ea-card ea-col-5' style='padding:.75rem;display:flex;align-items:center;justify-content:center'>"
        f"<img src='{P}/lunar-base/lunar-outpost-hero.svg' width='1200' height='630' alt='Tranquility Gaming Outpost dome on the Moon with glowing Earthrise and 1.28s light-speed link' style='width:100%;height:auto;border-radius:12px;display:block'>"
        "</div></section>",

        # Interactive Earth-Moon Light-Speed Latency & Artemis Transit Calculator
        "<section class='ea-card' style='padding:1.45rem clamp(1.1rem,3vw,1.85rem);margin-top:1.45rem' aria-label='Earth-Moon Light-Speed Latency Calculator'>"
        "<span class='ea-kicker'>Real Cislunar Physics · Speed of Light c = 299,792.458 km/s</span>"
        "<h2 style='margin:.3rem 0 .5rem'>Interactive Earth–Moon Comms &amp; Artemis Transit Calculator</h2>"
        "<p style='margin:0 0 1rem;color:var(--ea-muted)'>Slide the Moon along its real orbit between Perigee (363,300 km) and Apogee (405,500 km) and pick a Switch 2 activity to see live light-speed timing.</p>"
        "<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem;align-items:end'>"
        "<div>"
        "<label for='rr-moon-dist' style='display:block;font-weight:700;font-size:.9rem;margin-bottom:.35rem'>Earth–Moon Distance: <span id='rr-moon-dist-val' style='color:var(--ea-amber-bright)'>384,400 km</span> (Mean Orbit)</label>"
        "<input id='rr-moon-dist' type='range' min='363300' max='405500' step='100' value='384400' style='width:100%'>"
        "<div style='display:flex;justify-content:space-between;font-size:.78rem;color:var(--ea-muted)'><span>Perigee 363,300 km</span><span>Mean 384,400 km</span><span>Apogee 405,500 km</span></div>"
        "</div>"
        "<div>"
        "<label for='rr-moon-mode' style='display:block;font-weight:700;font-size:.9rem;margin-bottom:.35rem'>Switch 2 Outpost Activity</label>"
        "<select id='rr-moon-mode' style='width:100%;padding:.6rem .85rem;border-radius:10px;border:1px solid var(--ea-border-interactive);background:var(--ea-panel);color:var(--ea-text)'>"
        "<option value='local'>8-Player Local Wireless Inside Dome (Mario Kart World)</option>"
        "<option value='stream'>Earth Watch-Along / GameChat Audio-Video (One-Way)</option>"
        "<option value='rpg'>Earth–Moon Turn-Based RPG Move (Round-Trip Ping)</option>"
        "<option value='artemis'>Physical Switch 2 Cartridge via Artemis Pod (24h Staging + 72h Transit)</option>"
        "</select></div></div>"
        "<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:.75rem;margin-top:1rem'>"
        "<div class='ea-card' style='padding:.85rem;background:var(--ea-panel)'><span class='ea-kicker'>One-Way Light Speed</span><div id='rr-m-one' style='font-size:1.45rem;font-weight:800;color:var(--ea-amber-bright)'>1.282 s</div></div>"
        "<div class='ea-card' style='padding:.85rem;background:var(--ea-panel)'><span class='ea-kicker'>Round-Trip Ping</span><div id='rr-m-rtt' style='font-size:1.45rem;font-weight:800;color:var(--ea-lavender)'>2.564 s</div></div>"
        "<div class='ea-card' style='padding:.85rem;background:var(--ea-panel)'><span class='ea-kicker'>Selected Mode Timing</span><div id='rr-m-mode' style='font-size:1.45rem;font-weight:800;color:#34D399'>0 ms</div></div>"
        "</div>"
        "<p id='rr-m-note' style='margin:.85rem 0 0;color:var(--ea-muted);font-size:.93rem'></p>"
        "</section>",

        # 3 Positive In-Universe Posts
        "<section style='margin-top:1.5rem;display:grid;gap:1.15rem' aria-label='Lunar Base One Dispatches'>"
        + "".join(post_cards)
        + "</section>",

        conversion_strip_html(P, "Lunar Base One"),

        """<script>
(function(){
  var C = 299792.458;
  var slider = document.getElementById('rr-moon-dist');
  var mode = document.getElementById('rr-moon-mode');
  var dVal = document.getElementById('rr-moon-dist-val');
  var oneEl = document.getElementById('rr-m-one');
  var rttEl = document.getElementById('rr-m-rtt');
  var modeEl = document.getElementById('rr-m-mode');
  var noteEl = document.getElementById('rr-m-note');

  function update(){
    var km = Number(slider.value);
    var one = km / C;
    var rtt = one * 2;
    var lbl = km < 372000 ? 'Near Perigee' : (km > 396000 ? 'Near Apogee' : 'Mean Orbit');
    dVal.textContent = km.toLocaleString() + ' km (' + lbl + ')';
    oneEl.textContent = one.toFixed(3) + ' s (' + Math.round(one*1000) + ' ms)';
    rttEl.textContent = rtt.toFixed(3) + ' s (' + Math.round(rtt*1000) + ' ms)';
    var m = mode.value;
    if(m === 'local'){
      modeEl.textContent = '0 ms Local';
      noteEl.textContent = 'Inside the Tranquility Gaming Outpost dome, Switch 2 local wireless links up to 8 consoles with zero light-speed delay—pure couch co-op joy!';
    } else if(m === 'stream'){
      modeEl.textContent = one.toFixed(3) + ' s One-Way';
      noteEl.textContent = 'Earth family and friends watch your cupola Switch 2 stream just ' + one.toFixed(2) + ' seconds after it happens—close enough to cheer every boss victory together.';
    } else if(m === 'rpg'){
      modeEl.textContent = Math.round(rtt*1000) + ' ms RTT';
      noteEl.textContent = 'A relaxed ' + rtt.toFixed(2) + '-second round trip is plenty snappy for turn-based RPG strategies, cozy island visits, and cheerful GameChat catch-ups.';
    } else {
      modeEl.textContent = '96 Hours Total';
      noteEl.textContent = '24 hours of orbital launch staging plus ~72 hours on a real NASA Artemis lunar transfer orbit—bringing back the unforgettable thrill of launch-week anticipation!';
    }
  }
  slider.addEventListener('input', update);
  mode.addEventListener('change', update);
  update();
})();
</script>""",
    ]

    graph = [
        {
            "@type": "Blog",
            "name": "Lunar Base One — Tranquility Gaming Outpost",
            "url": canonical,
            "description": "Warm, optimistic in-universe Nintendo Switch 2 satire blog from Lunar Base One.",
            "blogPost": [
                {
                    "@type": "BlogPosting",
                    "headline": p["title"],
                    "datePublished": p["date"],
                    "url": f"{canonical}#{p['slug']}",
                    "description": p["summary"],
                }
                for p in posts
            ],
        }
    ]

    out_html = B.page(
        "Lunar Base One — Positive Nintendo Switch 2 Satire Blog | RR Plays",
        "Heartwarming, positive Nintendo Switch 2 dispatches from Tranquility Gaming Outpost on the Moon, with an interactive Earth–Moon light-speed and Artemis transit calculator.",
        canonical,
        "\n".join(body),
        [("Home", f"{P}/"), ("Global Hub", f"{P}/global/"), ("Lunar Base One", canonical)],
        og_img={"abs": hero_url, "w": 1200, "h": 630, "alt": "Lunar Base One — Tranquility Gaming Outpost"},
        graph=graph,
        section="lunar-base",
        feed=f"{BASE}/lunar-base/feed.xml",
        feed_title="Lunar Base One — Positive Nintendo Dispatches RSS",
    )
    out_dir = ROOT / "lunar-base"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(out_html, encoding="utf-8")

    # Build valid RSS 2.0 feed
    rss_items = []
    for p in posts:
        full_body = "\n\n".join(p["paragraphs"])
        rss_items.append(
            "  <item>\n"
            f"    <title>{html.escape(p['title'])}</title>\n"
            f"    <link>{canonical}#{html.escape(p['slug'])}</link>\n"
            f"    <guid isPermaLink='true'>{canonical}#{html.escape(p['slug'])}</guid>\n"
            f"    <pubDate>{format_datetime(p['pub_dt'])}</pubDate>\n"
            f"    <description>{html.escape(p['summary'] + ' ' + full_body)}</description>\n"
            "  </item>"
        )
    rss = (
        "<?xml version='1.0' encoding='UTF-8'?>\n"
        "<rss version='2.0' xmlns:atom='http://www.w3.org/2005/Atom'>\n"
        "<channel>\n"
        "  <title>Lunar Base One — Tranquility Gaming Outpost | RR Plays</title>\n"
        f"  <link>{canonical}</link>\n"
        f"  <atom:link href='{BASE}/lunar-base/feed.xml' rel='self' type='application/rss+xml'/>\n"
        "  <description>Warm, positive in-universe Nintendo Switch 2 dispatches from Tranquility Gaming Outpost on the Moon.</description>\n"
        "  <language>en-us</language>\n"
        f"  <lastBuildDate>{format_datetime(B.TODAY)}</lastBuildDate>\n"
        + "\n".join(rss_items)
        + "\n</channel>\n</rss>\n"
    )
    (out_dir / "feed.xml").write_text(rss, encoding="utf-8")


def write_sitemap():
    BASE = B.BASE
    today = B.TODAY.strftime("%Y-%m-%d")
    urls = [
        f"{BASE}/global/",
        f"{BASE}/global/europe/",
        f"{BASE}/global/americas/",
        f"{BASE}/global/asia-pacific/",
        f"{BASE}/global/middle-east-africa/",
        f"{BASE}/global/oceania/",
        f"{BASE}/global/cities/",
        f"{BASE}/global/release-cascade/",
        f"{BASE}/lunar-base/",
    ]
    rows = "\n".join(
        f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>0.8</priority></url>"
        for u in urls
    )
    xml = (
        "<?xml version='1.0' encoding='UTF-8'?>\n"
        "<urlset xmlns='http://www.sitemaps.org/schemas/sitemap/0.9'>\n"
        f"{rows}\n"
        "</urlset>\n"
    )
    (ROOT / "sitemap-global.xml").write_text(xml, encoding="utf-8")


def main():
    if not GEONAMES_CITIES.exists() or not GEONAMES_COUNTRIES.exists():
        raise SystemExit(f"Missing GeoNames files at {GEONAMES_CITIES} / {GEONAMES_COUNTRIES}")
    countries, cities, by_country, by_prefix, by_id = parse_geonames()
    manifest = write_city_datasets(countries, cities, by_country, by_prefix, by_id)
    news_items = load_live_news(limit=12)
    releases = load_upcoming_releases()

    build_global_index(manifest, news_items)
    build_continental_hubs(manifest, news_items)
    build_cities_hub(manifest, news_items, releases)
    build_release_cascade(releases)
    build_lunar_base()
    write_sitemap()

    print(
        f"Built Global Expansion: {manifest['total_cities']:,} cities across "
        f"{manifest['total_countries']} countries, 5 continental hubs, "
        f"NZ Release Cascade ({len(releases)} releases), and Lunar Base One (3 posts + RSS)."
    )


if __name__ == "__main__":
    main()
