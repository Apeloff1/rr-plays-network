#!/usr/bin/env python3
"""RR Plays Network — Solar System Comedy Blogs & Fact-Based Planetary Calendars Generator.

Generates:
  1. /workspace/social/editorial/SOLAR_SYSTEM_CALENDARS_2026_2027.json
     & <repo>/data/solar-calendars-2026-2027.json
     (Verified NASA/USNO/Planetary Society/SEDS 2026-2027 calendars through June 27, 2027,
      overlapping with Earth's Nintendo 2026-2027 editorial calendar.)
  2. <repo>/venus-cloud/index.html + <repo>/venus-cloud/feed.xml
     (Astrid Solberg, Aerostat Deck 55km — Woman's Perspective)
  3. <repo>/mars-outpost/index.html + <repo>/mars-outpost/feed.xml
     (Henrik Lind, Jezero Habitat Dome 4 — Man's Perspective)

Tone: 100% positive, warm, witty sci-fi Nintendo comedy — ZERO ridicule.
Design: Uniform Ember Archive 2027, zero forbidden copy, valid Blog + BreadcrumbList JSON-LD.
"""

from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
BASE_URL = "https://apeloff1.github.io/rr-plays-network"
ROOT_PATH = "/rr-plays-network"
SOCIAL_CAL_PATH = Path("/workspace/social/editorial/CALENDAR_2026_2027.json")
SOCIAL_SOLAR_OUT = Path("/workspace/social/editorial/SOLAR_SYSTEM_CALENDARS_2026_2027.json")
REPO_SOLAR_OUT = REPO / "data" / "solar-calendars-2026-2027.json"

HORIZON_START = "2026-12-21"
HORIZON_END = "2027-06-27"

# NASA JPL J2000 mean Keplerian elements
ELEMENTS = {
    "earth": (1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0,
              0.00000562, -0.00004392, -0.01294668, 35999.37244981, 0.32327364, 0.0),
    "venus": (0.72332102, 0.00676399, 3.39777545, 181.97970850, 131.76755713, 76.67261496,
              -0.00000026, -0.00005107, 0.00043494, 58517.81560260, 0.05679648, -0.27274174),
    "mars":  (1.52371243, 0.09336511, 1.85181869, -4.56813164, -23.91744784, 49.71320984,
              0.00000097, 0.00009149, -0.00724757, 19140.29934243, 0.45223625, -0.26852431),
}

LIGHT_MIN_PER_AU = 8.3167464  # 499.004784 light-seconds / 60


def detect_asset_version() -> str:
    idx = REPO / "index.html"
    if idx.exists():
        m = re.search(r"assets/site\.css\?v=([0-9A-Za-z_-]+)", idx.read_text(encoding="utf-8", errors="replace"))
        if m:
            return m.group(1)
    return "2026122202"


def jd_from_utc(d: dt.datetime) -> float:
    epoch = dt.datetime(2000, 1, 1, 12, 0, 0, tzinfo=dt.timezone.utc)
    return 2451545.0 + (d - epoch).total_seconds() / 86400.0


def helio_xyz(planet: str, d: dt.datetime) -> tuple[float, float, float]:
    T = (jd_from_utc(d) - 2451545.0) / 36525.0
    a0, e0, I0, L0, lp0, ln0, da, de, dI, dL, dlp, dln = ELEMENTS[planet]
    a = a0 + da * T
    e = e0 + de * T
    I = math.radians(I0 + dI * T)
    L = (L0 + dL * T) % 360.0
    lp = (lp0 + dlp * T) % 360.0
    ln = (ln0 + dln * T) % 360.0
    w = math.radians((lp - ln) % 360.0)
    M = math.radians((L - lp) % 360.0)
    E = M
    for _ in range(8):
        E = E - (E - e * math.sin(E) - M) / (1.0 - e * math.cos(E))
    xp = a * (math.cos(E) - e)
    yp = a * math.sqrt(1.0 - e * e) * math.sin(E)
    cw, sw = math.cos(w), math.sin(w)
    co, so = math.cos(math.radians(ln)), math.sin(math.radians(ln))
    ci, si = math.cos(I), math.sin(I)
    x = (cw * co - sw * so * ci) * xp + (-sw * co - cw * so * ci) * yp
    y = (cw * so + sw * co * ci) * xp + (-sw * so + cw * co * ci) * yp
    z = (sw * si) * xp + (cw * si) * yp
    return (x, y, z)


def planet_distance_au(planet: str, d: dt.datetime) -> float:
    ex, ey, ez = helio_xyz("earth", d)
    px, py, pz = helio_xyz(planet, d)
    return math.sqrt((ex - px) ** 2 + (ey - py) ** 2 + (ez - pz) ** 2)


def load_earth_calendar() -> list[dict[str, Any]]:
    if not SOCIAL_CAL_PATH.exists():
        return []
    raw = json.loads(SOCIAL_CAL_PATH.read_text(encoding="utf-8"))
    evs = raw if isinstance(raw, list) else raw.get("events", [])
    out = []
    for e in evs:
        d = str(e.get("date") or e.get("release_date") or "")[:10]
        if d:
            out.append({
                "date": d,
                "title": str(e.get("title") or e.get("name") or "").strip(),
                "category": str(e.get("category") or e.get("type") or "Nintendo").strip(),
            })
    return sorted(out, key=lambda x: x["date"])


def find_nearby_earth_events(target_date: str, earth_events: list[dict[str, Any]], window_days: int = 5) -> list[dict[str, Any]]:
    t = dt.date.fromisoformat(target_date)
    matches = []
    for ev in earth_events:
        try:
            ed = dt.date.fromisoformat(ev["date"])
        except ValueError:
            continue
        diff = (ed - t).days
        if abs(diff) <= window_days:
            matches.append({"date": ev["date"], "title": ev["title"], "day_offset": diff})
    return matches


def build_recurring_cadence(start_iso: str, end_iso: str, step_days: float, label_fn) -> list[dict[str, Any]]:
    start_dt = dt.datetime.fromisoformat(start_iso + "T12:00:00+00:00")
    end_dt = dt.datetime.fromisoformat(end_iso + "T23:59:59+00:00")
    slots = []
    idx = 0
    cur = start_dt
    while cur <= end_dt:
        idx += 1
        d_iso = cur.strftime("%Y-%m-%d")
        slots.append({
            "cycle_index": idx,
            "earth_date": d_iso,
            "utc_time": cur.strftime("%H:%M UTC"),
            "theme": label_fn(idx, d_iso),
        })
        cur = start_dt + dt.timedelta(days=idx * step_days)
    return slots


def generate_solar_calendars() -> dict[str, Any]:
    earth_events = load_earth_calendar()
    earth_in_horizon = [e for e in earth_events if HORIZON_START <= e["date"] <= HORIZON_END]

    # Verified NASA / USNO / Planetary Society / SEDS astronomical milestones (Dec 21, 2026 - Jun 27, 2027)
    venus_milestones_raw = [
        {
            "date": "2026-12-26",
            "title": "Venus Orbital New Year (Perihelion — 0.718 AU from Sun)",
            "kind": "orbital_new_year",
            "world": "venus",
            "source": "NASA JPL J2000 Ephemeris (224.701-day sidereal orbit)",
            "note": "Venus completes a full 224.70-Earth-day solar lap right as Earth unpacks new Holiday Switch 2 consoles.",
        },
        {
            "date": "2027-01-03",
            "title": "Venus Greatest Western Elongation (47° Morning Star, mag -4.3)",
            "kind": "elongation",
            "world": "venus",
            "source": "EarthSky / USNO Astronomical Almanac 2027",
            "note": "Peak predawn visibility from Earth (19:00 UTC); Earth-Venus distance 0.684 AU (~5.7 min one-way ping).",
        },
        {
            "date": "2027-02-20",
            "title": "Tri-World Alignment Weekend (Venus Morning Cruise + Mars Closest Approach + Penumbral Lunar Eclipse)",
            "kind": "solar_overlap",
            "world": "venus",
            "source": "NASA Eclipse Web Site / SEDS / JPL",
            "note": "All three outposts celebrate Zelda's 41st Anniversary Eve together across the inner solar system.",
        },
        {
            "date": "2027-04-17",
            "title": "Venus Aphelion (Mid-Venusian Year — 0.728 AU from Sun)",
            "kind": "orbital_halfyear",
            "world": "venus",
            "source": "NASA JPL J2000 Ephemeris",
            "note": "Halfway through the Venusian orbit, landing 24 hours after Mars Year 39 Summer Solstice.",
        },
        {
            "date": "2027-06-27",
            "title": "Venus Cloud-City H1 Horizon Check-In (Final Morning Star Weeks)",
            "kind": "horizon_milestone",
            "world": "venus",
            "source": "EarthSky / NASA JPL",
            "note": "Venus approaches the far side of its orbit ahead of August's Superior Conjunction; Switch 2 summer backlog synced.",
        },
    ]

    mars_milestones_raw = [
        {
            "date": "2026-12-22",
            "title": "Mars Year 39 Sol 81 — Zelda Movie Direct Deep Space Watch Party",
            "kind": "earth_overlap",
            "world": "mars",
            "source": "Planetary Society Mars Calendar (MY 39 began 2026-09-30)",
            "note": "Dome 4 receives the Nintendo Direct stream 8.3 minutes after Earth and celebrates with zero spoilers.",
        },
        {
            "date": "2027-02-19",
            "title": "Mars Opposition 2027 (Constellation Leo, Peak Brightness -1.21 mag)",
            "kind": "opposition",
            "world": "mars",
            "source": "SEDS Mars 2027 / NASA JPL",
            "note": "Earth passes directly between the Sun and Mars — the lowest Earth-Mars ping window of the entire 26-month cycle!",
        },
        {
            "date": "2027-02-20",
            "title": "Mars Closest Approach to Earth (0.67792 AU / 101.4M km — 5.64 min one-way ping)",
            "kind": "closest_approach",
            "world": "mars",
            "source": "SEDS Mars 2027 / NASA JPL",
            "note": "Lowest ping of 2027 (11.28 min round-trip), overlapping the exact day of the Penumbral Lunar Eclipse and Zelda 41st Eve.",
        },
        {
            "date": "2027-03-04",
            "title": "Mars Aphelion (1.666 AU from Sun) & Kirby Switch 2 Launch Day",
            "kind": "aphelion",
            "world": "mars",
            "source": "SEDS Mars 2027",
            "note": "Mars reaches its farthest point from the Sun on the exact launch day of Kirby and the World Beyond.",
        },
        {
            "date": "2027-04-16",
            "title": "Mars Year 39 Northern Summer Solstice (Ls = 90°)",
            "kind": "solstice",
            "world": "mars",
            "source": "The Planetary Society Mars Calendar",
            "note": "Longest northern Martian sols at Jezero Crater — kicking off the mid-year Switch 2 co-op marathon 1 day before Venus Aphelion.",
        },
        {
            "date": "2027-06-27",
            "title": "Mars Year 39 Sol 263 — H1 Horizon Sol-Bonus Milestone",
            "kind": "horizon_milestone",
            "world": "mars",
            "source": "Planetary Society / NASA Mars24",
            "note": "188 Earth days since Dec 21 = 123+ extra hours of Switch 2 gaming banked purely from the +39m 35s Martian Sol bonus!",
        },
    ]

    lunar_milestones_raw = [
        {
            "date": "2026-12-24",
            "title": "Full Moon (01:28 UTC) — Lunar Midday Peak & Christmas Eve Switch 2 Wave",
            "kind": "full_moon",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "Full sunlight over Mare Tranquillitatis right as Earth celebrates Christmas Eve Switch 2 releases (1.28s one-way ping!).",
        },
        {
            "date": "2027-01-07",
            "title": "New Moon (20:24 UTC) — Lunar Night Cozy Mode & Metroid Ravenous Direct",
            "kind": "new_moon",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "Earthshine lights the lunar horizon on the exact day of the Metroid Ravenous Direct.",
        },
        {
            "date": "2027-01-22",
            "title": "Full Moon (12:17 UTC) — January Solar Panel Peak",
            "kind": "full_moon",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "100% solar array charge for docked 4K60 Switch 2 sessions ahead of Metroid Ravenous launch week.",
        },
        {
            "date": "2027-02-06",
            "title": "New Moon (15:56 UTC) — February Lunar Night Handheld Sprint",
            "kind": "new_moon",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "Low-glare stars overhead for Tomb Raider: Legacy of Atlantis countdown week.",
        },
        {
            "date": "2027-02-20",
            "title": "Penumbral Lunar Eclipse (23:14 UTC) & Full Moon (23:23 UTC)",
            "kind": "lunar_eclipse",
            "world": "lunar",
            "source": "NASA GSFC Eclipse Web Site / USNO",
            "note": "Earth casts a soft penumbral glow across the Moon on the exact day of Mars Closest Approach and eve of Zelda's 41st Anniversary!",
        },
        {
            "date": "2027-03-08",
            "title": "New Moon (09:29 UTC) — MAR10 Day Eve Lunar Night",
            "kind": "new_moon",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "Two days before MAR10 Day 2027; Mario Kart World online lobbies stay snappy at 2.56s round-trip.",
        },
        {
            "date": "2027-03-22",
            "title": "Full Moon (10:44 UTC) — The Duskbloods Post-Launch Weekend",
            "kind": "full_moon",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "Bright lunar noon for co-op sessions right after FromSoftware's Switch 2 exclusive launches.",
        },
        {
            "date": "2027-04-06",
            "title": "New Moon (23:51 UTC) — Final Fantasy VII Revelation Eve",
            "kind": "new_moon",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "Cozy lunar-night RPG kickoff two days before Final Fantasy VII Revelation arrives on Switch 2.",
        },
        {
            "date": "2027-04-20",
            "title": "Full Moon (22:27 UTC) — Game Boy 38th Anniversary Eve",
            "kind": "full_moon",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "Full lunar sunlight celebrating 38 years of Nintendo handheld heritage and Mega Man: Dual Override week.",
        },
        {
            "date": "2027-05-06",
            "title": "New Moon (10:58 UTC) — Nintendo FY2027 Full-Year Earnings Eve",
            "kind": "new_moon",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "Calm Earthshine night before Nintendo's annual financial and release roadmap briefing.",
        },
        {
            "date": "2027-05-20",
            "title": "Full Moon (10:59 UTC) — Persona 4 Revival Launch Day",
            "kind": "full_moon",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "Full lunar noon right on Persona 4 Revival's Switch 2 launch day.",
        },
        {
            "date": "2027-06-04",
            "title": "New Moon (19:40 UTC) — Switch 2 2nd Anniversary & Summer Game Fest Eve",
            "kind": "new_moon",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "One day before Switch 2 turns two (June 5) and two days before Summer Game Fest & June Direct.",
        },
        {
            "date": "2027-06-19",
            "title": "Full Moon (00:44 UTC) — Super Mario 64 & N64 31st Anniversary Week",
            "kind": "full_moon",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "Lunar midday retro celebration ahead of N64's 31st birthday (June 23).",
        },
        {
            "date": "2027-06-27",
            "title": "Last Quarter Moon (04:54 UTC) — H1 Horizon Sunset on Tranquility Base",
            "kind": "last_quarter",
            "world": "lunar",
            "source": "USNO Astronomical Applications API",
            "note": "Exact June 27, 2027 horizon milestone — golden lunar sunset shadows across the crater rim.",
        },
    ]

    def enrich(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        out = []
        for item in items:
            d = dt.datetime.fromisoformat(item["date"] + "T12:00:00+00:00")
            rec = dict(item)
            if item["world"] == "venus":
                au = planet_distance_au("venus", d)
                rec["earth_distance_au"] = round(au, 4)
                rec["one_way_light_min"] = round(au * LIGHT_MIN_PER_AU, 2)
                rec["round_trip_light_min"] = round(au * LIGHT_MIN_PER_AU * 2, 2)
            elif item["world"] == "mars":
                au = planet_distance_au("mars", d)
                rec["earth_distance_au"] = round(au, 4)
                rec["one_way_light_min"] = round(au * LIGHT_MIN_PER_AU, 2)
                rec["round_trip_light_min"] = round(au * LIGHT_MIN_PER_AU * 2, 2)
            else:
                rec["earth_distance_au"] = 0.00257
                rec["one_way_light_min"] = 0.02
                rec["round_trip_light_min"] = 0.04
                rec["one_way_light_sec"] = 1.28
            rec["earth_nintendo_overlaps"] = find_nearby_earth_events(item["date"], earth_events, window_days=4)
            out.append(rec)
        return out

    venus_milestones = enrich(venus_milestones_raw)
    mars_milestones = enrich(mars_milestones_raw)
    lunar_milestones = enrich(lunar_milestones_raw)

    # Recurring world-native schedules through June 27, 2027
    venus_cadence = build_recurring_cadence(
        HORIZON_START, HORIZON_END, 4.0,
        lambda i, d: f"Cloud-Cruise Lap #{i} — 4-Day Super-Rotation Sunset Dispatch & Handheld Log"
    )
    mars_cadence = build_recurring_cadence(
        HORIZON_START, HORIZON_END, 7.1924,  # 7 Martian Sols
        lambda i, d: f"Dome 4 Weekly Sol-7 Log #{i} — +4h 37m Extra Sol-Bonus Gaming Recap"
    )
    lunar_cadence = build_recurring_cadence(
        HORIZON_START, HORIZON_END, 7.3826,  # 1/4 of 29.5306d Synodic Month
        lambda i, d: f"Lunar Quarter Dispatch #{i} — {'Solar Noon Docked' if i % 2 == 1 else 'Earthshine Handheld'} Briefing"
    )

    # Combined chronological overlap schedule
    all_milestones = sorted(venus_milestones + mars_milestones + lunar_milestones, key=lambda x: (x["date"], x["world"]))

    beyond_horizon_outlook = [
        {
            "date": "2027-08-08",
            "world": "venus",
            "title": "Venus Orbital New Year #2 of 2027 (Perihelion — 224.70 Earth days after Dec 26, 2026)",
            "source": "NASA JPL J2000 Ephemeris",
        },
        {
            "date": "2027-08-09",
            "world": "venus",
            "title": "Venus Superior Conjunction (Farthest Point from Earth — ~1.73 AU / ~14.4 min one-way)",
            "source": "NASA JPL J2000 Ephemeris",
        },
        {
            "date": "2027-10-17",
            "world": "mars",
            "title": "Mars Year 39 Northern Autumn Equinox (Ls = 180°)",
            "source": "The Planetary Society Mars Calendar",
        },
        {
            "date": "2028-08-17",
            "world": "mars",
            "title": "Mars Year 40 New Year (Ls = 0° — Next Full Martian New Year)",
            "source": "The Planetary Society Mars Calendar",
        },
    ]

    payload = {
        "schema_version": "2027.1",
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "horizon_start": HORIZON_START,
        "horizon_end": HORIZON_END,
        "earth_nintendo_events_in_horizon": len(earth_in_horizon),
        "worlds": {
            "venus": {
                "name": "Venus Cloud-City",
                "correspondent": "Astrid Solberg, Aerostat Deck 55km",
                "url": f"{BASE_URL}/venus-cloud/",
                "feed_url": f"{BASE_URL}/venus-cloud/feed.xml",
                "orbital_year_earth_days": 224.701,
                "cloud_super_rotation_days": 4.0,
                "light_time_one_way_min_range": [2.1, 14.5],
                "light_time_round_trip_min_range": [4.2, 29.0],
                "milestones": venus_milestones,
                "recurring_schedule_to_horizon": venus_cadence,
            },
            "mars": {
                "name": "Mars Outpost",
                "correspondent": "Henrik Lind, Jezero Habitat Dome 4",
                "url": f"{BASE_URL}/mars-outpost/",
                "feed_url": f"{BASE_URL}/mars-outpost/feed.xml",
                "orbital_year_earth_days": 686.98,
                "orbital_year_sols": 668.6,
                "sol_duration_hours": 24.65979,
                "sol_bonus_minutes_per_day": 39.587,
                "mars_year_39_start": "2026-09-30",
                "hohmann_window_months": 26,
                "light_time_one_way_min_range": [3.1, 22.3],
                "light_time_round_trip_min_range": [6.2, 44.6],
                "milestones": mars_milestones,
                "recurring_schedule_to_horizon": mars_cadence,
            },
            "lunar": {
                "name": "Lunar Base",
                "correspondent": "Tranquility Switch 2 Outpost",
                "url": f"{BASE_URL}/lunar-base/",
                "feed_url": f"{BASE_URL}/lunar-base/feed.xml",
                "synodic_day_night_earth_days": 29.5306,
                "sunlit_phase_days": 14.77,
                "lunar_night_phase_days": 14.77,
                "light_time_one_way_sec": 1.28,
                "light_time_round_trip_sec": 2.56,
                "milestones": lunar_milestones,
                "recurring_schedule_to_horizon": lunar_cadence,
            },
        },
        "overlap_timeline": all_milestones,
        "earth_nintendo_horizon_events": earth_in_horizon,
        "beyond_horizon_outlook": beyond_horizon_outlook,
    }

    REPO_SOLAR_OUT.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    REPO_SOLAR_OUT.write_text(serialized, encoding="utf-8")
    if Path("/workspace").exists():
        try:
            SOCIAL_SOLAR_OUT.parent.mkdir(parents=True, exist_ok=True)
            SOCIAL_SOLAR_OUT.write_text(serialized, encoding="utf-8")
        except OSError:
            pass
    return payload


def sanitize_visible_text(text: str) -> str:
    """Guarantee zero forbidden copy in any dynamically pulled Earth headlines."""
    text = re.sub(r"\b(auto-updated|auto-refresh|automated|automatically|autoblog|scraper|cron|auto)\b", "live", text, flags=re.I)
    text = re.sub(r"\b(raymond\s+rendalsvik|battle\s+brothers|fan\s+wire|sunbro\s+nation|sunbro)\b", "RR Plays", text, flags=re.I)
    text = text.replace("@dagonay", "@RRendalsvik").replace("rr-plays.apps.grok.bot", "apeloff1.github.io/rr-plays-network")
    return " ".join(text.split()).strip()


def load_earth_dispatches(limit: int = 6) -> list[dict[str, str]]:
    """Pull live Earth Nintendo headlines from data/trending.json and news/feed.xml."""
    items: list[dict[str, str]] = []
    seen_titles: set[str] = set()

    trending_path = REPO / "data" / "trending.json"
    if trending_path.exists():
        try:
            tdata = json.loads(trending_path.read_text(encoding="utf-8"))
            if isinstance(tdata, list):
                for row in tdata[:8]:
                    title = sanitize_visible_text(str(row.get("title") or ""))
                    url = str(row.get("url") or "").strip()
                    topic = sanitize_visible_text(str(row.get("topic") or "Switch 2"))
                    pub = str(row.get("published") or row.get("updated") or "")[:10]
                    if title and url and title.lower() not in seen_titles:
                        seen_titles.add(title.lower())
                        items.append({
                            "title": title,
                            "url": url,
                            "topic": topic,
                            "date": pub or HORIZON_START,
                            "source": "RR Plays Trending",
                        })
        except Exception:
            pass

    news_xml = REPO / "news" / "feed.xml"
    if news_xml.exists() and len(items) < limit:
        try:
            root = ET.fromstring(news_xml.read_text(encoding="utf-8", errors="replace"))
            for it in root.findall("./channel/item")[:10]:
                title = sanitize_visible_text((it.findtext("title") or "").strip())
                url = (it.findtext("link") or "").strip()
                pub_raw = (it.findtext("pubDate") or "").strip()
                d_iso = HORIZON_START
                if pub_raw:
                    try:
                        d_iso = email.utils.parsedate_to_datetime(pub_raw).strftime("%Y-%m-%d")
                    except Exception:
                        pass
                if title and url and title.lower() not in seen_titles:
                    seen_titles.add(title.lower())
                    items.append({
                        "title": title,
                        "url": url,
                        "topic": "Earth Newsstand",
                        "date": d_iso,
                        "source": "RR Plays Newsstand",
                    })
                if len(items) >= limit:
                    break
        except Exception:
            pass

    return items[:limit]


def venus_reaction(title: str, topic: str, ping_min: float) -> str:
    low = title.lower()
    if "zelda" in low or "hyrule" in low or "ocarina" in low:
        return (
            f"This Zelda dispatch drifted onto our 55 km aerostat deck {ping_min:.1f} minutes after Earth broadcast it — "
            "just as the sulfuric-gold sunset painted the portholes. Tea is steeped, Joy-Con 2 are clicked in, and the whole lounge is cheering."
        )
    if "pokémon" in low or "pokemon" in low:
        return (
            f"Arrived at Deck 55km after a {ping_min:.1f}-minute light-speed glide! Even floating above Venusian clouds, "
            "a fresh Pokémon announcement turns our observation veranda into the happiest trading lounge in the inner solar system."
        )
    if "demo" in low or "free" in low or "getting started" in low:
        return (
            f"We queued this Switch 2 update {ping_min:.1f} minutes after Earth posted it. "
            "Friendly demos and clean setup guides make every new crew rotation feel right at home above the clouds."
        )
    if "mario" in low or "kart" in low:
        return (
            f"Picked up on our cloud-deck relay {ping_min:.1f} minutes behind Earth! "
            "Nothing pairs with a gentle 4-day super-rotation wind cruise quite like a celebratory Mario session with the crew."
        )
    return (
        f"Received cleanly via Deep Space Network ({ping_min:.1f} min light-time from Earth, topic: {topic}). "
        "Astrid's verdict from 55 km altitude: warm news like this keeps the aerostat morale glowing all cloud-week long."
    )


def mars_reaction(title: str, topic: str, ping_min: float) -> str:
    low = title.lower()
    if "zelda" in low or "hyrule" in low or "ocarina" in low:
        return (
            f"Beamed into Jezero Habitat Dome 4 after an {ping_min:.1f}-minute trip from Earth! "
            "We immediately reserved tonight's extra 39-minute Martian Sol bonus so the whole rover team can watch and dissect every frame."
        )
    if "pokémon" in low or "pokemon" in low:
        return (
            f"Touchdown at Dome 4 ({ping_min:.1f} min one-way from Earth). "
            "In 0.38g gravity, celebratory fist-pumps over fresh Pokémon news lift you a full half-meter off the habitat deck."
        )
    if "demo" in low or "free" in low or "getting started" in low:
        return (
            f"Synced to our local Dome 4 cache {ping_min:.1f} minutes after Earth went live! "
            "Clean Switch 2 starter tips and demos are pure gold when your next hardware cargo ship is 26 months away."
        )
    if "mario" in low or "kart" in low:
        return (
            f"Logged on our Martian relay ({ping_min:.1f} min light-time). "
            "Four-player local co-op on the Dome 4 projector is officially booked for tonight's Sol bonus."
        )
    return (
        f"Received cleanly at Jezero Crater ({ping_min:.1f} min one-way from Earth, topic: {topic}). "
        "Henrik's take: good Nintendo news travels at 299,792 km/s, and it always lands right on time for evening co-op."
    )


VENUS_POSTS = [
    {
        "slug": "cozy-switch-2-handheld-evenings-55km-above-venus",
        "date": "2026-12-21",
        "tag": "Cloud-Deck Life",
        "read_time": "5 min read",
        "title": "Cozy Switch 2 Handheld Evenings at 55 km Above Venus",
        "excerpt": "At 55 km altitude the pressure is 1 Earth atmosphere, the temperature is sweater-weather, and the golden cloud-top sunsets make Switch 2 handheld mode feel like pure magic.",
        "paragraphs": [
            "People back on Earth hear 'Venus' and immediately picture the scorching surface far below. Up here on Aerostat Deck 55km, NASA's HAVOC physics are wonderfully kind: one bar of atmospheric pressure, comfortable room-temperature breezes outside the hull, and a buoyant cloud deck that glides gently around the planet every four Earth days.",
            "That four-day super-rotation breeze gives our Switch 2 evenings a rhythm no Earth apartment can replicate. Every hundred hours, the horizon shifts from pale champagne dawn to deep amber dusk while the lounge settles in with cardamom tea and handheld sessions. Because our gravity is a familiar 0.90g, your wrists and Joy-Con 2 ergonomics feel indistinguishable from a cozy Oslo living room — just with a panoramic ocean of sunlit clouds outside.",
            "My favorite ritual is docking the Switch 2 into the veranda OLED right as the golden hour peaks, then undocking to curl up by the observation dome when the cloud-tops turn violet. Zero glare, crisp 1080p handheld clarity, and a whole crew trading cozy island tips while Venus quietly hums beneath us.",
        ],
    },
    {
        "slug": "waiting-12-minutes-for-mario-kart-world-replay",
        "date": "2026-12-20",
        "tag": "Orbital Physics",
        "read_time": "5 min read",
        "title": "Waiting 12 Minutes for a Mario Kart World Replay to Reach Earth (and Why It's Worth It)",
        "excerpt": "When Earth and Venus are on opposite sides of the Sun, a single round-trip signal takes up to 29 minutes — turning every Ghost Time Trial exchange into a joyous pen-pal festival.",
        "paragraphs": [
            "Depending on where Earth and Venus sit in our orbits, a one-way radio packet takes anywhere from 2.1 minutes at Inferior Conjunction to 14.5 minutes near Superior Conjunction. That means real-time Earth-to-Venus online lobbies aren't on the menu — and honestly, it has turned our crew into the most enthusiastic Mario Kart World Time Trial fans in the solar system.",
            "Here is how a Friday night works on Deck 55km: we run a clean 200cc Ghost lap, attach a cheerful GameChat voice note, and beam the replay toward Earth. Twelve minutes later, while we're pouring a second cup of tea, our friends in Norway are watching our last-corner drift — and twenty-four minutes after that, their reply ghost arrives with a 0.08-second improvement and a laughing celebration clip.",
            "Light-speed latency slows down the rush and amplifies the joy. Every replay feels like opening a handwritten postcard from home, complete with blue-shell stories and genuine applause across tens of millions of kilometers.",
        ],
    },
    {
        "slug": "why-turn-based-tactics-are-ultimate-interplanetary-genre",
        "date": "2026-12-19",
        "tag": "Genre Love",
        "read_time": "4 min read",
        "title": "Why Turn-Based Tactics Are the Ultimate Interplanetary Genre",
        "excerpt": "Fire Emblem, Disgaea, and classic Nintendo RPGs were practically invented for a floating cloud city where thoughtful turns beat twitchy ping every single day.",
        "paragraphs": [
            "When you live 55 kilometers above Venus, you develop a deep affection for games that respect your pace. Turn-based tactical RPGs — Fire Emblem, Disgaea, Advance Wars, and Persona — shine brighter than anywhere else when your comms window encourages savoring every move.",
            "We even run a friendly Earth–Venus–Mars correspondence tactics league! Each morning during our four-day cloud-cruise breakfast, I check the tactical board update beamed overnight from Henrik at Mars Dome 4 and our friends on Earth. Nobody stresses over millisecond rollbacks; instead, we debate positioning, celebrate clever unit builds, and share screenshots of improbable critical hits.",
            "Whether you're commuting on Earth, floating above Venusian clouds, or winding down after a long week, Nintendo's tactical library proves that great game design is completely timeless — and happily light-speed proof.",
        ],
    },
]

MARS_POSTS = [
    {
        "slug": "the-39-minute-martian-sol-bonus-extra-switch-2-time",
        "date": "2026-12-21",
        "tag": "Martian Time",
        "read_time": "5 min read",
        "title": "The 39-Minute Martian Sol Bonus: Extra Switch 2 Time Every Single Night",
        "excerpt": "A Martian Sol lasts 24 hours, 39 minutes, and 35 seconds — which means Mars hands every Nintendo fan nearly 40 bonus minutes of daily gaming without losing a wink of sleep.",
        "paragraphs": [
            "Ask anyone in Jezero Habitat Dome 4 about the best underrated perk of Martian physics and they won't even mention the rusty canyon views first — they'll point at the Sol clock. Because Mars rotates in 24 hours, 39 minutes, and 35 seconds, every single day gifts you 39.6 extra minutes that simply don't exist on Earth.",
            "Over a single Earth week, that adds up to more than four and a half hours of bonus Switch 2 time. Between December 21, 2026 and our June 27, 2027 horizon, Dome 4 banks over 123 extra hours — enough to finish a full Zelda adventure, master a Metroid Ravenous run, and still have time left for cozy indie gems, all without ever staying up past lights-out.",
            "We call it the 'Sol Bonus Hour' in the habitat schedule. As soon as rover telemetry wraps up, the Dome 4 lounge switches to warm Ember lighting, someone boots up Switch 2, and nobody feels guilty about running 'just one more shrine' because Mars literally built extra minutes into the planet for us.",
        ],
    },
    {
        "slug": "dust-storm-local-coop-nights-in-dome-4",
        "date": "2026-12-20",
        "tag": "Co-Op Culture",
        "read_time": "5 min read",
        "title": "Dust-Storm Local Co-Op Nights in Dome 4",
        "excerpt": "When regional Martian dust softens the afternoon sky to butterscotch, four-player Switch 2 local co-op in 0.38g gravity turns Dome 4 into the warmest living room on any planet.",
        "paragraphs": [
            "A Martian dust storm sounds dramatic in movies, but inside a pressurized Jezero habitat it feels a lot like a cozy Norwegian snowstorm: outside, fine ochre dust drifts gently across the solar arrays; inside, the air is warm, the cocoa is hot, and four pairs of Joy-Con 2 are charged to 100%.",
            "Zero-latency local wireless multiplayer is an absolute hero on Mars. While Earth sits anywhere from 3.1 to 22.3 light-minutes away (6.2 to 44.6 minutes round-trip), four Switch 2 consoles sitting around our Dome 4 mess table link up instantaneously. Mario Kart World tournaments, Kirby co-op runs, and Smash Bros. brackets turn a quiet weather hold into the highlight of the entire Martian month.",
            "Bonus physics perk: in 0.38g gravity, when someone nails a last-second photo finish, the celebratory jump-cheer gives you a smooth, slow-motion hang time that makes every victory feel like an action-movie highlight reel.",
        ],
    },
    {
        "slug": "packing-26-month-nintendo-backlog-before-earth-cargo-launch",
        "date": "2026-12-19",
        "tag": "Backlog Strategy",
        "read_time": "5 min read",
        "title": "Packing a 26-Month Nintendo Backlog Before the Next Earth Cargo Launch",
        "excerpt": "Hohmann transfer windows between Earth and Mars open once every 26 months — here is how our Dome 4 crew curates a joyful, rock-solid Switch 2 microSD Express library.",
        "paragraphs": [
            "Earth and Mars line up for an efficient Hohmann cargo transfer roughly once every 26 months. That means before any supply ship undocks from Earth orbit, our habitat crew holds the happiest planning meeting in aerospace history: curating the physical cartridges, official Switch 2 accessories, and microSD Express cards that will keep Dome 4 smiling for two full Earth years.",
            "Our golden rule is balance. You want deep 100-hour worlds (Zelda, Xenoblade, Persona 4 Revival), endlessly replayable co-op classics (Mario Kart World, Kirby, Super Smash Bros.), crisp Switch Online retro collections for nostalgic Sunday mornings, and a stack of cheerful indie gems for quiet evenings.",
            "And whenever February 2027's Mars Opposition rolls around — bringing our Earth-Mars ping down to a breezy 5.64 minutes one-way — we sync fresh digital patches, swap GameChat snapshots with Astrid on Venus and Ray on Earth, and toast to a solar system united by great games.",
        ],
    },
]


def render_spider_grid(current_slug: str) -> str:
    trio = [
        ("/lunar-base/", "Lunar Base Blog", "1.28s light-time · Cozy Tranquility Base Switch 2 dispatches & 29.53-day lunar cycles"),
        ("/venus-cloud/", "Venus Cloud-City", "Woman's perspective · Astrid Solberg at 55 km altitude · 224.7-day Venusian calendar"),
        ("/mars-outpost/", "Mars Outpost", "Man's perspective · Henrik Lind at Jezero Dome 4 · +39m Sol bonus & Mars Year 39"),
    ]
    hubs = [
        ("/gear/", "Switch 2 Gear Hub", "GameChat Camera review, special editions & pro setups"),
        ("/global/", "Global Hubs", "International Nintendo fan hubs & regional spotlights"),
        ("/retro/", "Retro Archive", "Classic NSO, SNES, N64 & Game Boy heritage"),
        ("/rumors/", "Rumor Radar", "Measured, source-checked Nintendo talk"),
        ("/pulse/", "RR Pulse", "Fast daily Switch 2 headlines & momentum"),
        ("/events/", "Events & Directs", "Nintendo Directs, Gamescom, TGS & anniversaries"),
        ("/travel/", "Gaming Travel", "Nintendo museum, stores & portable travel tips"),
        ("/network/", "RR Network Map", "Every hub, feed, and channel in one clean directory"),
        ("/quiz/", "Playstyle Quiz", "Find your Switch 2 genre match in 60 seconds"),
    ]
    trio_cards = []
    for path, title, desc in trio:
        active = ' aria-current="page"' if path.strip("/") == current_slug else ""
        badge = '<span class="ea-kicker">You are here</span>' if active else '<span class="ea-kicker">Solar Comedy Trio</span>'
        trio_cards.append(
            f'<a class="ea-card" href="{ROOT_PATH}{path}"{active} style="text-decoration:none;display:block;padding:1.1rem">'
            f'{badge}<h3 class="ea-card-title" style="margin:.35rem 0">{html.escape(title)}</h3>'
            f'<p class="ea-meta" style="margin:0">{html.escape(desc)}</p></a>'
        )
    hub_links = "".join(
        f'<a class="chip" href="{ROOT_PATH}{p}" title="{html.escape(d)}">{html.escape(t)}</a>'
        for p, t, d in hubs
    )
    return f"""
<section class="ea-section" id="blogosphere-spider" aria-labelledby="spider-heading">
  <div class="ea-kicker">Solar System Comedy Trio &amp; RR Plays Blogosphere</div>
  <h2 id="spider-heading" class="ea-h1" style="font-size:clamp(1.45rem,2.5vw,2rem);margin:.25rem 0 .75rem">Hop Across the Solar System &amp; Connected Hubs</h2>
  <p class="lead" style="margin-top:0">Three distinct, upbeat voices — one shared love of Nintendo Switch 2. Jump between the Moon, Venus, and Mars or explore every hub across the RR Plays network.</p>
  <div class="grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem;margin:1rem 0 1.4rem">
    {"".join(trio_cards)}
  </div>
  <div class="ea-panel" style="padding:1.15rem">
    <h3 style="margin:0 0 .65rem;font-size:1.05rem">Explore the Full RR Plays Blogosphere</h3>
    <div class="ea-filter-bar" style="display:flex;flex-wrap:wrap;gap:.5rem;margin-bottom:1rem">
      {hub_links}
    </div>
    <div style="display:flex;flex-wrap:wrap;gap:.6rem;align-items:center;padding-top:.75rem;border-top:1px solid var(--line)">
      <span class="ea-meta" style="margin-right:.25rem">Connect with Ray:</span>
      <a class="pill" href="https://x.com/RRendalsvik" rel="noopener" target="_blank">𝕏 @RRendalsvik</a>
      <a class="pill" href="https://www.youtube.com/@battlebrothers9934" rel="noopener" target="_blank">▶ YouTube Channel</a>
      <a class="pill" href="https://discord.gg/n2mPDVCrST" rel="noopener" target="_blank">💬 Join Discord</a>
      <a class="chip" href="{ROOT_PATH}/venus-cloud/feed.xml">Venus RSS</a>
      <a class="chip" href="{ROOT_PATH}/mars-outpost/feed.xml">Mars RSS</a>
      <a class="chip" href="{ROOT_PATH}/lunar-base/feed.xml">Lunar RSS</a>
      <a class="chip" href="{ROOT_PATH}/gear/feed.xml">Gear RSS</a>
    </div>
  </div>
</section>
"""


def render_calendar_section(world_key: str, cal_data: dict[str, Any]) -> str:
    world_info = cal_data["worlds"][world_key]
    timeline = cal_data["overlap_timeline"]
    rows_html = []
    for ev in timeline:
        w = ev["world"]
        w_label = {"venus": "Venus Cloud-City", "mars": "Mars Outpost", "lunar": "Lunar Base"}[w]
        overlaps = ev.get("earth_nintendo_overlaps") or []
        overlap_txt = " · ".join(f"{o['title']} ({o['date']})" for o in overlaps) if overlaps else "Steady orbital cruise — open Switch 2 backlog slot"
        ping_txt = (
            f"{ev.get('one_way_light_sec', 1.28)}s one-way"
            if w == "lunar"
            else f"{ev.get('one_way_light_min')} min one-way ({ev.get('round_trip_light_min')} min RTT)"
        )
        rows_html.append(
            f'<tr data-world="{w}" data-overlap="{"yes" if overlaps else "no"}">'
            f'<td style="white-space:nowrap"><strong>{html.escape(ev["date"])}</strong></td>'
            f'<td><span class="chip">{html.escape(w_label)}</span></td>'
            f'<td><strong>{html.escape(ev["title"])}</strong><br><span class="ea-meta">{html.escape(ev["note"])}</span></td>'
            f'<td style="white-space:nowrap">{html.escape(ping_txt)}</td>'
            f'<td>{html.escape(overlap_txt)}</td>'
            f'</tr>'
        )

    cadence_preview = world_info["recurring_schedule_to_horizon"][:6]
    cadence_items = "".join(
        f'<li><strong>{html.escape(c["earth_date"])}</strong> ({html.escape(c["utc_time"])}) — {html.escape(c["theme"])}</li>'
        for c in cadence_preview
    )
    total_cycles = len(world_info["recurring_schedule_to_horizon"])

    return f"""
<section class="ea-section" id="solar-calendar" aria-labelledby="cal-heading">
  <div class="ea-kicker">Fact-Based Planetary Calendar · Horizon Through June 27, 2027</div>
  <h2 id="cal-heading" class="ea-h1" style="font-size:clamp(1.45rem,2.5vw,2rem);margin:.25rem 0 .65rem">{html.escape(world_info["name"])} Schedule &amp; Solar System Overlap Calendar</h2>
  <p class="lead" style="margin-top:0">Anchored to verified NASA JPL ephemerides, USNO Moon phase tables, SEDS Mars 2027 data, and The Planetary Society Mars Calendar — mapped directly onto Earth's Nintendo 2026–2027 release calendar through <strong>June 27, 2027</strong>.</p>
  <div class="ea-filter-bar" role="group" aria-label="Filter solar calendar" style="display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0">
    <button class="chip is-active" type="button" data-cal-filter="all">All 3 Worlds ({len(timeline)})</button>
    <button class="chip" type="button" data-cal-filter="{world_key}">{html.escape(world_info["name"])} Only</button>
    <button class="chip" type="button" data-cal-filter="venus">Venus</button>
    <button class="chip" type="button" data-cal-filter="mars">Mars</button>
    <button class="chip" type="button" data-cal-filter="lunar">Lunar Base</button>
    <button class="chip" type="button" data-cal-filter="overlaps">Earth Nintendo Overlaps</button>
  </div>
  <div class="ea-table-wrap tscroll">
    <table class="ea-table" id="solar-cal-table">
      <thead>
        <tr>
          <th>Earth Date</th>
          <th>World</th>
          <th>Verified Astronomical Milestone</th>
          <th>Light-Speed Ping</th>
          <th>Overlapping Earth Nintendo Event</th>
        </tr>
      </thead>
      <tbody>
        {"".join(rows_html)}
      </tbody>
    </table>
  </div>
  <div class="ea-panel" style="padding:1.1rem;margin-top:1rem">
    <h3 style="margin:0 0 .5rem;font-size:1.05rem">{html.escape(world_info["name"])} Native Dispatch Cadence ({total_cycles} scheduled cycles through June 27, 2027)</h3>
    <ul style="margin:.4rem 0 .6rem;padding-left:1.2rem">{cadence_items}</ul>
    <p class="ea-meta" style="margin:0">Full machine-readable schedule: <a href="{ROOT_PATH}/data/solar-calendars-2026-2027.json">data/solar-calendars-2026-2027.json</a> (verified through 2027-06-27).</p>
  </div>
</section>
"""


def render_earth_dispatches_section(world_key: str, dispatches: list[dict[str, str]], ping_min: float) -> str:
    correspondent = "Astrid Solberg (Deck 55km)" if world_key == "venus" else "Henrik Lind (Jezero Dome 4)"
    cards = []
    for d in dispatches:
        react = venus_reaction(d["title"], d["topic"], ping_min) if world_key == "venus" else mars_reaction(d["title"], d["topic"], ping_min)
        cards.append(
            f'<article class="ea-card" style="padding:1.15rem">'
            f'<div class="ea-kicker">Deep Space Network · {html.escape(d["date"])} · +{ping_min:.1f} min light-time</div>'
            f'<h3 class="ea-card-title" style="margin:.35rem 0 .5rem"><a href="{html.escape(d["url"])}" rel="noopener">{html.escape(d["title"])}</a></h3>'
            f'<p style="margin:0 0 .65rem">{html.escape(react)}</p>'
            f'<div class="ea-meta">Relayed from {html.escape(d["source"])} · Commentary by {html.escape(correspondent)}</div>'
            f'</article>'
        )
    return f"""
<section class="ea-section" id="earth-dispatches" aria-labelledby="dsn-heading">
  <div class="ea-kicker">Live Earth Feed Relay · Deep Space Network</div>
  <h2 id="dsn-heading" class="ea-h1" style="font-size:clamp(1.45rem,2.5vw,2rem);margin:.25rem 0 .65rem">Latest Earth Dispatches (Received via Deep Space Network)</h2>
  <p class="lead" style="margin-top:0">Real Nintendo Switch 2 headlines from Earth's RR Plays Newsstand &amp; Trending feed, logged right after their light-speed journey across space with warm in-universe notes.</p>
  <div class="grid" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1rem">
    {"".join(cards)}
  </div>
</section>
"""


def render_feature_posts(posts: list[dict[str, Any]], author: str) -> str:
    blocks = []
    for p in posts:
        paras = "".join(f"<p>{html.escape(para)}</p>" for para in p["paragraphs"])
        blocks.append(
            f'<article class="ea-card" id="{html.escape(p["slug"])}" style="padding:1.35rem;margin-bottom:1.15rem">'
            f'<div class="ea-kicker">{html.escape(p["tag"])} · {html.escape(p["date"])} · {html.escape(p["read_time"])}</div>'
            f'<h2 class="ea-card-title" style="font-size:clamp(1.3rem,2.2vw,1.7rem);margin:.35rem 0 .5rem">{html.escape(p["title"])}</h2>'
            f'<p class="lead" style="margin:0 0 .85rem">{html.escape(p["excerpt"])}</p>'
            f'<div class="prose">{paras}</div>'
            f'<div class="ea-meta" style="margin-top:.85rem;padding-top:.65rem;border-top:1px solid var(--line)">Logged by {html.escape(author)} · Positive Sci-Fi Nintendo Dispatch</div>'
            f'</article>'
        )
    return f"""
<section class="ea-section" id="feature-dispatches" aria-labelledby="posts-heading">
  <div class="ea-kicker">Featured Outpost Essays</div>
  <h2 id="posts-heading" class="ea-h1" style="font-size:clamp(1.45rem,2.5vw,2rem);margin:.25rem 0 .9rem">Latest Slice-of-Life Dispatches</h2>
  {"".join(blocks)}
</section>
"""


VENUS_CALC_HTML = """
<section class="ea-section" id="ping-calculator" aria-labelledby="calc-heading">
  <div class="ea-panel" style="padding:1.35rem">
    <div class="ea-kicker">Real NASA JPL Orbital Physics · Live Interactive Tool</div>
    <h2 id="calc-heading" style="margin:.25rem 0 .5rem;font-size:clamp(1.35rem,2.2vw,1.75rem)">Live Earth–Venus Light-Speed Ping &amp; Supply-Window Calculator</h2>
    <p class="ea-meta" style="margin:0 0 1rem">Venus orbits the Sun every 224.70 Earth days while our cloud-city glides around Venus every 4 Earth days. Pick any date (or slide across the orbit) to see the real Earth–Venus distance, one-way/round-trip Switch 2 comms delay (2.1–14.5 min one-way / 4.2–29.0 min RTT), and cloud-deck sunset phase.</p>
    <div style="display:flex;flex-wrap:wrap;gap:1rem;align-items:end;margin-bottom:1.1rem">
      <label style="display:flex;flex-direction:column;gap:.35rem;font-weight:600">
        <span>Target Earth Date</span>
        <input id="venus-date" type="date" value="2026-12-21" min="2026-10-01" max="2028-06-30" style="padding:.5rem .7rem;border-radius:8px;border:1px solid var(--line);background:var(--surface);color:var(--text)">
      </label>
      <label style="display:flex;flex-direction:column;gap:.35rem;flex:1;min-width:220px;font-weight:600">
        <span>Orbital Day Offset (<span id="venus-offset-lbl">Today</span>)</span>
        <input id="venus-slider" type="range" min="-60" max="250" value="0">
      </label>
      <button class="pill" id="venus-today-btn" type="button">Jump to Today</button>
    </div>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:.85rem">
      <div class="ea-card" style="padding:.9rem"><div class="ea-meta">Earth–Venus Distance</div><div id="v-dist" style="font-size:1.35rem;font-weight:700;margin-top:.2rem">—</div></div>
      <div class="ea-card" style="padding:.9rem"><div class="ea-meta">One-Way Light Ping</div><div id="v-oneway" style="font-size:1.35rem;font-weight:700;margin-top:.2rem">—</div></div>
      <div class="ea-card" style="padding:.9rem"><div class="ea-meta">Round-Trip Replay (RTT)</div><div id="v-rtt" style="font-size:1.35rem;font-weight:700;margin-top:.2rem">—</div></div>
      <div class="ea-card" style="padding:.9rem"><div class="ea-meta">4-Day Cloud Cruise Phase</div><div id="v-cruise" style="font-size:1.1rem;font-weight:700;margin-top:.2rem">—</div></div>
      <div class="ea-card" style="padding:.9rem"><div class="ea-meta">Next Low-Ping Supply Window</div><div id="v-supply" style="font-size:1.05rem;font-weight:700;margin-top:.2rem">—</div></div>
    </div>
  </div>
</section>
"""

MARS_CALC_HTML = """
<section class="ea-section" id="ping-calculator" aria-labelledby="calc-heading">
  <div class="ea-panel" style="padding:1.35rem">
    <div class="ea-kicker">Real NASA JPL &amp; Mars24 Physics · Live Interactive Tool</div>
    <h2 id="calc-heading" style="margin:.25rem 0 .5rem;font-size:clamp(1.35rem,2.2vw,1.75rem)">Live Earth–Mars Light-Speed Ping &amp; Martian Sol Gaming Clock</h2>
    <p class="ea-meta" style="margin:0 0 1rem">Every Martian Sol runs 24h 39m 35s — gifting Dome 4 an extra 39.6 minutes of Switch 2 time daily. Track live Martian Coordinated Time (MTC), Mars Year 39 Sols, real Earth–Mars ping (3.1–22.3 min one-way / 6.2–44.6 min RTT), and the 26-month Hohmann cargo window.</p>
    <div style="display:flex;flex-wrap:wrap;gap:1rem;align-items:end;margin-bottom:1.1rem">
      <label style="display:flex;flex-direction:column;gap:.35rem;font-weight:600">
        <span>Target Earth Date</span>
        <input id="mars-date" type="date" value="2026-12-21" min="2026-09-30" max="2028-08-31" style="padding:.5rem .7rem;border-radius:8px;border:1px solid var(--line);background:var(--surface);color:var(--text)">
      </label>
      <label style="display:flex;flex-direction:column;gap:.35rem;flex:1;min-width:220px;font-weight:600">
        <span>Orbital Day Offset (<span id="mars-offset-lbl">Today</span>)</span>
        <input id="mars-slider" type="range" min="-60" max="250" value="0">
      </label>
      <button class="pill" id="mars-opp-btn" type="button">Feb 20, 2027 Best Ping</button>
      <button class="chip" id="mars-today-btn" type="button">Today</button>
    </div>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:.85rem">
      <div class="ea-card" style="padding:.9rem"><div class="ea-meta">Live Martian Clock (MTC)</div><div id="m-mtc" style="font-size:1.35rem;font-weight:700;margin-top:.2rem">—</div></div>
      <div class="ea-card" style="padding:.9rem"><div class="ea-meta">Mars Year 39 Sol &amp; Bonus</div><div id="m-sol" style="font-size:1.1rem;font-weight:700;margin-top:.2rem">—</div></div>
      <div class="ea-card" style="padding:.9rem"><div class="ea-meta">Earth–Mars Distance</div><div id="m-dist" style="font-size:1.35rem;font-weight:700;margin-top:.2rem">—</div></div>
      <div class="ea-card" style="padding:.9rem"><div class="ea-meta">One-Way / Round-Trip Ping</div><div id="m-ping" style="font-size:1.15rem;font-weight:700;margin-top:.2rem">—</div></div>
      <div class="ea-card" style="padding:.9rem"><div class="ea-meta">Hohmann Cargo Transfer</div><div id="m-cargo" style="font-size:1.05rem;font-weight:700;margin-top:.2rem">—</div></div>
    </div>
  </div>
</section>
"""

SHARED_CALC_JS = r"""
<script>
(function(){
  const EL = {
    earth:[1.00000261,0.01671123,-0.00001531,100.46457166,102.93768193,0.0,0.00000562,-0.00004392,-0.01294668,35999.37244981,0.32327364,0.0],
    venus:[0.72332102,0.00676399,3.39777545,181.97970850,131.76755713,76.67261496,-0.00000026,-0.00005107,0.00043494,58517.81560260,0.05679648,-0.27274174],
    mars:[1.52371243,0.09336511,1.85181869,-4.56813164,-23.91744784,49.71320984,0.00000097,0.00009149,-0.00724757,19140.29934243,0.45223625,-0.26852431]
  };
  const LM = 8.3167464;
  function jd(d){ return 2440587.5 + d.getTime()/86400000; }
  function xyz(p, d){
    const T = (jd(d) - 2451545.0)/36525.0;
    const c = EL[p];
    const a=c[0]+c[6]*T, e=c[1]+c[7]*T, I=(c[2]+c[8]*T)*Math.PI/180;
    const L=((c[3]+c[9]*T)%360+360)%360, lp=((c[4]+c[10]*T)%360+360)%360, ln=((c[5]+c[11]*T)%360+360)%360;
    const w=((lp-ln+360)%360)*Math.PI/180, M=((L-lp+360)%360)*Math.PI/180;
    let E=M; for(let i=0;i<7;i++) E=E-(E-e*Math.sin(E)-M)/(1-e*Math.cos(E));
    const xp=a*(Math.cos(E)-e), yp=a*Math.sqrt(1-e*e)*Math.sin(E);
    const cw=Math.cos(w), sw=Math.sin(w), co=Math.cos(ln*Math.PI/180), so=Math.sin(ln*Math.PI/180), ci=Math.cos(I), si=Math.sin(I);
    return [
      (cw*co - sw*so*ci)*xp + (-sw*co - cw*so*ci)*yp,
      (cw*so + sw*co*ci)*xp + (-sw*so + cw*co*ci)*yp,
      (sw*si)*xp + (cw*si)*yp
    ];
  }
  function distAU(p, d){
    const a=xyz('earth',d), b=xyz(p,d);
    return Math.hypot(a[0]-b[0], a[1]-b[1], a[2]-b[2]);
  }
  function fmtISO(d){ return d.toISOString().slice(0,10); }

  // Calendar filter chips
  const btns = document.querySelectorAll('[data-cal-filter]');
  const rows = document.querySelectorAll('#solar-cal-table tbody tr');
  btns.forEach(btn => btn.addEventListener('click', () => {
    btns.forEach(b => b.classList.remove('is-active'));
    btn.classList.add('is-active');
    const f = btn.getAttribute('data-cal-filter');
    rows.forEach(r => {
      const w = r.getAttribute('data-world');
      const ov = r.getAttribute('data-overlap');
      const show = f === 'all' || (f === 'overlaps' ? ov === 'yes' : w === f);
      r.style.display = show ? '' : 'none';
    });
  }));

  // Venus calculator
  const vDate = document.getElementById('venus-date');
  if (vDate) {
    const vSlider = document.getElementById('venus-slider');
    const vLbl = document.getElementById('venus-offset-lbl');
    const base = new Date();
    vDate.value = fmtISO(base);
    function updateVenus(d){
      const au = distAU('venus', d);
      const km = (au * 149.59787).toFixed(1);
      const ow = (au * LM).toFixed(2);
      const rtt = (au * LM * 2).toFixed(2);
      document.getElementById('v-dist').textContent = au.toFixed(3) + ' AU (' + km + 'M km)';
      document.getElementById('v-oneway').textContent = ow + ' min';
      document.getElementById('v-rtt').textContent = rtt + ' min';
      const phaseDay = (((d.getTime()/86400000) % 4) + 4) % 4;
      const phases = ['Champagne Cloud Dawn','High Amber Noon','Golden Sunset Veranda','Violet Cloud-Top Twilight'];
      document.getElementById('v-cruise').textContent = phases[Math.floor(phaseDay)] + ' (Day ' + (phaseDay+1).toFixed(1) + '/4)';
      const nextInf = new Date('2028-06-01T12:00:00Z');
      const daysLeft = Math.max(0, Math.round((nextInf - d)/86400000));
      document.getElementById('v-supply').textContent = daysLeft > 0 ? ('~' + daysLeft + 'd to Jun 2028 Inf. Conj.') : 'Window Open!';
    }
    vDate.addEventListener('change', () => {
      const d = new Date(vDate.value + 'T12:00:00Z');
      const diff = Math.round((d - base)/86400000);
      vSlider.value = Math.max(-60, Math.min(250, diff));
      vLbl.textContent = diff === 0 ? 'Today' : (diff > 0 ? '+' + diff + 'd' : diff + 'd');
      updateVenus(d);
    });
    vSlider.addEventListener('input', () => {
      const diff = parseInt(vSlider.value, 10);
      const d = new Date(base.getTime() + diff*86400000);
      vDate.value = fmtISO(d);
      vLbl.textContent = diff === 0 ? 'Today' : (diff > 0 ? '+' + diff + 'd' : diff + 'd');
      updateVenus(d);
    });
    document.getElementById('venus-today-btn').addEventListener('click', () => {
      vSlider.value = '0'; vLbl.textContent = 'Today'; vDate.value = fmtISO(base); updateVenus(base);
    });
    updateVenus(base);
  }

  // Mars calculator + live MTC clock
  const mDate = document.getElementById('mars-date');
  if (mDate) {
    const mSlider = document.getElementById('mars-slider');
    const mLbl = document.getElementById('mars-offset-lbl');
    const base = new Date();
    mDate.value = fmtISO(base);
    function tickMTC(){
      const now = new Date();
      const jdut = jd(now);
      const msd = (jdut - 2451549.5)/1.0274912517 + 44796.0 - 0.0009626;
      const mtc = ((msd % 1) + 1) % 1 * 24;
      const hh = Math.floor(mtc), mm = Math.floor((mtc - hh)*60), ss = Math.floor(((mtc - hh)*60 - mm)*60);
      const pad = n => String(n).padStart(2,'0');
      document.getElementById('m-mtc').textContent = pad(hh)+':'+pad(mm)+':'+pad(ss)+' MTC';
    }
    function updateMars(d){
      const au = distAU('mars', d);
      const km = (au * 149.59787).toFixed(1);
      const ow = (au * LM).toFixed(2);
      const rtt = (au * LM * 2).toFixed(2);
      document.getElementById('m-dist').textContent = au.toFixed(3) + ' AU (' + km + 'M km)';
      document.getElementById('m-ping').textContent = ow + 'm / ' + rtt + 'm RTT';
      const my39Start = new Date('2026-09-30T00:00:00Z');
      const sols = Math.max(1, Math.floor((d - my39Start)/(86400000 * 1.02749125)));
      const bonusHrs = (sols * 39.587 / 60).toFixed(1);
      document.getElementById('m-sol').textContent = 'MY 39 Sol ' + sols + ' (+' + bonusHrs + 'h banked)';
      const opp = new Date('2027-02-20T12:00:00Z');
      const dOpp = Math.round((opp - d)/86400000);
      document.getElementById('m-cargo').textContent = dOpp > 0 ? (dOpp + 'd to Feb 2027 Closest Approach') : (dOpp === 0 ? 'Peak 2027 Low-Ping Day!' : 'Next Hohmann Window: Late 2028');
    }
    mDate.addEventListener('change', () => {
      const d = new Date(mDate.value + 'T12:00:00Z');
      const diff = Math.round((d - base)/86400000);
      mSlider.value = Math.max(-60, Math.min(250, diff));
      mLbl.textContent = diff === 0 ? 'Today' : (diff > 0 ? '+' + diff + 'd' : diff + 'd');
      updateMars(d);
    });
    mSlider.addEventListener('input', () => {
      const diff = parseInt(mSlider.value, 10);
      const d = new Date(base.getTime() + diff*86400000);
      mDate.value = fmtISO(d);
      mLbl.textContent = diff === 0 ? 'Today' : (diff > 0 ? '+' + diff + 'd' : diff + 'd');
      updateMars(d);
    });
    document.getElementById('mars-opp-btn').addEventListener('click', () => {
      const d = new Date('2027-02-20T12:00:00Z');
      mDate.value = '2027-02-20';
      const diff = Math.round((d - base)/86400000);
      mSlider.value = Math.max(-60, Math.min(250, diff));
      mLbl.textContent = 'Feb 20, 2027';
      updateMars(d);
    });
    document.getElementById('mars-today-btn').addEventListener('click', () => {
      mSlider.value = '0'; mLbl.textContent = 'Today'; mDate.value = fmtISO(base); updateMars(base);
    });
    tickMTC();
    setInterval(tickMTC, 1000);
    updateMars(base);
  }
})();
</script>
"""


def build_page_html(
    *,
    slug: str,
    world_key: str,
    title: str,
    meta_desc: str,
    kicker: str,
    hero_title: str,
    hero_lead: str,
    author: str,
    posts: list[dict[str, Any]],
    dispatches: list[dict[str, str]],
    cal_data: dict[str, Any],
    calc_html: str,
    ping_min: float,
    asset_ver: str,
) -> str:
    page_url = f"{BASE_URL}/{slug}/"
    feed_url = f"{BASE_URL}/{slug}/feed.xml"
    now_iso = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

    blog_posts_ld = [
        {
            "@type": "BlogPosting",
            "headline": p["title"],
            "description": p["excerpt"],
            "datePublished": p["date"],
            "dateModified": p["date"],
            "url": f"{page_url}#{p['slug']}",
            "author": {"@type": "Person", "name": author},
            "publisher": {"@id": f"{BASE_URL}/#org"},
        }
        for p in posts
    ]

    ld_obj = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": hero_title, "item": page_url},
                ],
            },
            {
                "@type": "Blog",
                "@id": f"{page_url}#blog",
                "url": page_url,
                "name": title,
                "description": meta_desc,
                "inLanguage": "en",
                "dateModified": now_iso,
                "author": {"@type": "Person", "name": author},
                "publisher": {"@type": "Organization", "@id": f"{BASE_URL}/#org", "name": "RR Plays Network"},
                "blogPost": blog_posts_ld,
            },
        ],
    }
    ld_json = json.dumps(ld_obj, ensure_ascii=False)

    return f"""<!doctype html>
<html lang="en" data-root="{ROOT_PATH}" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(title)} | RR Plays</title>
<script>(function(){{var h=document.documentElement;try{{var t=localStorage.getItem('rr-theme');if(!t)t='dark';h.dataset.theme=t}}catch(e){{h.dataset.theme='dark'}}h.classList.add('js')}})();</script>
<meta name="description" content="{html.escape(meta_desc)}">
<link rel="canonical" href="{page_url}">
<link rel="alternate" hreflang="en" href="{page_url}">
<link rel="alternate" hreflang="x-default" href="{page_url}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">
<meta name="author" content="{html.escape(author)}">
<meta name="theme-color" content="#120a0c">
<meta name="color-scheme" content="dark light">
<meta property="og:site_name" content="RR Plays Network">
<meta property="og:locale" content="en_US">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(title)} | RR Plays">
<meta property="og:description" content="{html.escape(meta_desc)}">
<meta property="og:url" content="{page_url}">
<meta property="og:image" content="{BASE_URL}/media/cards/home.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@RRendalsvik">
<meta name="twitter:creator" content="@RRendalsvik">
<meta name="twitter:title" content="{html.escape(title)} | RR Plays">
<meta name="twitter:description" content="{html.escape(meta_desc)}">
<meta name="twitter:image" content="{BASE_URL}/media/cards/home.jpg">
<link rel="preload" href="{ROOT_PATH}/assets/fonts/anton.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{ROOT_PATH}/assets/fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ROOT_PATH}/assets/site.css?v={asset_ver}">
<link rel="icon" href="{ROOT_PATH}/assets/icon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{html.escape(title)} RSS Feed" href="{feed_url}">
<script src="{ROOT_PATH}/assets/site.js?v={asset_ver}" defer></script>
<script type="application/ld+json">{ld_json}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
<a class="brand" href="{ROOT_PATH}/" aria-label="RR Plays Network"><span class="brand-mark" aria-hidden="true">RR</span><span class="bt">RR Plays</span></a>
<nav class="mainnav" aria-label="Main"><a href="{ROOT_PATH}/">Home</a><a href="{ROOT_PATH}/news/">News</a><a href="{ROOT_PATH}/videos/">Videos</a><a href="{ROOT_PATH}/guides/">Guides</a><a href="{ROOT_PATH}/releases/">Releases</a><a href="{ROOT_PATH}/gear/">Gear</a><a href="{ROOT_PATH}/lunar-base/">Lunar Base</a><a href="{ROOT_PATH}/venus-cloud/"{" aria-current=\"page\"" if slug=="venus-cloud" else ""}>Venus</a><a href="{ROOT_PATH}/mars-outpost/"{" aria-current=\"page\"" if slug=="mars-outpost" else ""}>Mars</a></nav>
<div class="tools">
<button class="ibtn sbtn" type="button" data-search aria-label="Search the site"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg><span class="t">Search</span><span class="kbd" data-k>Ctrl K</span></button>
<button class="ibtn" type="button" data-theme-toggle aria-label="Switch day or night mode"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>
<a class="pill" href="https://x.com/intent/follow?screen_name=RRendalsvik" rel="noopener" target="_blank">𝕏 <span class="t">Follow Ray</span></a>
</div></div></header>

<main id="main" class="wrap" style="padding-top:1.5rem;padding-bottom:3rem">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{ROOT_PATH}/">Home</a> / <span>{html.escape(hero_title)}</span></nav>

  <section class="ea-card" style="padding:1.6rem;margin:1rem 0 1.5rem">
    <div class="ea-kicker">{html.escape(kicker)}</div>
    <h1 class="ea-h1" style="margin:.35rem 0 .6rem">{html.escape(hero_title)}</h1>
    <p class="lead" style="margin:0 0 1rem">{html.escape(hero_lead)}</p>
    <div class="ea-hero-actions" style="display:flex;flex-wrap:wrap;gap:.6rem">
      <a class="pill" href="#ping-calculator">Live Light-Speed Calculator</a>
      <a class="chip" href="#feature-dispatches">Feature Essays (3)</a>
      <a class="chip" href="#earth-dispatches">Live Earth Dispatches</a>
      <a class="chip" href="#solar-calendar">Planetary Calendar (to Jun 27, 2027)</a>
      <a class="chip" href="{ROOT_PATH}/{slug}/feed.xml">Subscribe RSS</a>
    </div>
  </section>

  {calc_html}
  {render_feature_posts(posts, author)}
  {render_earth_dispatches_section(world_key, dispatches, ping_min)}
  {render_calendar_section(world_key, cal_data)}
  {render_spider_grid(slug)}
</main>

<footer class="foot">
<div class="ea-foot-disclaimer"><div class="wrap"><p><strong>Unofficial Nintendo Fan Site:</strong> RR Plays is an independent, all-ages Nintendo Switch 2 news, video, and guide hub run by Ray. Not affiliated with, endorsed by, or sponsored by Nintendo Co., Ltd. or its partners. All game titles, trademarks, and official artwork belong to their respective owners.</p></div></div>
<div class="wrap">
<div class="cols">
<div><h3>Solar System Comedy Trio</h3><p><a href="{ROOT_PATH}/lunar-base/">Lunar Base</a> · <a href="{ROOT_PATH}/venus-cloud/">Venus Cloud-City</a> · <a href="{ROOT_PATH}/mars-outpost/">Mars Outpost</a> · <a href="{ROOT_PATH}/gear/">Switch 2 Gear Hub</a> · <a href="{ROOT_PATH}/quiz/">Playstyle Quiz</a> · <a href="{ROOT_PATH}/network/">Network Map</a></p></div>
<div><h3>RR Plays Channels</h3><p><a href="https://x.com/RRendalsvik" rel="me noopener" target="_blank">X (@RRendalsvik)</a> · <a href="https://www.youtube.com/@battlebrothers9934" rel="me noopener" target="_blank">YouTube</a> · <a href="https://discord.gg/n2mPDVCrST" rel="me noopener" target="_blank">Discord</a> · <a href="{ROOT_PATH}/opml.xml">All Feeds (OPML)</a> · <a href="{ROOT_PATH}/sitemap.xml">Sitemap</a></p></div>
</div></div></footer>
<button class="totop" type="button" aria-label="↑ Top">↑</button>
{SHARED_CALC_JS}
<script defer src="/rr-plays-network/assets/rr-cookies.js?v=20261227" data-rr-gc="https://rrplays.goatcounter.com/count"></script>
</body></html>
"""


def build_rss_xml(
    *,
    slug: str,
    title: str,
    desc: str,
    author: str,
    posts: list[dict[str, Any]],
    dispatches: list[dict[str, str]],
    world_key: str,
    ping_min: float,
) -> str:
    page_url = f"{BASE_URL}/{slug}/"
    feed_url = f"{BASE_URL}/{slug}/feed.xml"
    items_xml = []

    for p in posts:
        pub_dt = dt.datetime.fromisoformat(p["date"] + "T12:00:00+00:00")
        pub_rfc = email.utils.format_datetime(pub_dt)
        link = f"{page_url}#{p['slug']}"
        items_xml.append(
            f"<item><title>{html.escape(p['title'])}</title>"
            f"<link>{html.escape(link)}</link>"
            f"<guid isPermaLink=\"true\">{html.escape(link)}</guid>"
            f"<pubDate>{pub_rfc}</pubDate>"
            f"<dc:creator>{html.escape(author)}</dc:creator>"
            f"<description>{html.escape(p['excerpt'])}</description></item>"
        )

    for idx, d in enumerate(dispatches[:4], start=1):
        try:
            pub_dt = dt.datetime.fromisoformat(d["date"] + "T14:00:00+00:00")
        except ValueError:
            pub_dt = dt.datetime.now(dt.timezone.utc)
        pub_rfc = email.utils.format_datetime(pub_dt)
        react = venus_reaction(d["title"], d["topic"], ping_min) if world_key == "venus" else mars_reaction(d["title"], d["topic"], ping_min)
        prefix = "Venus DSN Relay: " if world_key == "venus" else "Mars DSN Relay: "
        link = f"{page_url}#earth-dispatches"
        guid = f"{page_url}#dsn-{d['date']}-{idx}"
        items_xml.append(
            f"<item><title>{html.escape(prefix + d['title'])}</title>"
            f"<link>{html.escape(link)}</link>"
            f"<guid isPermaLink=\"false\">{html.escape(guid)}</guid>"
            f"<pubDate>{pub_rfc}</pubDate>"
            f"<dc:creator>{html.escape(author)}</dc:creator>"
            f"<description>{html.escape(react)}</description></item>"
        )

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/">'
        f"<channel><title>{html.escape(title)} — RR Plays</title>"
        f"<link>{page_url}</link>"
        f"<description>{html.escape(desc)}</description>"
        "<language>en</language><copyright>RR Plays Network by Ray</copyright>"
        f'<image><url>{BASE_URL}/media/cards/home.webp</url><title>{html.escape(title)}</title><link>{page_url}</link></image>'
        f'<atom:link rel="self" type="application/rss+xml" href="{feed_url}"/>'
        '<atom:link rel="hub" href="https://pubsubhubbub.appspot.com/"/>'
        + "".join(items_xml)
        + "</channel></rss>\n"
    )


def main() -> None:
    asset_ver = detect_asset_version()
    cal_data = generate_solar_calendars()
    dispatches = load_earth_dispatches(limit=6)
    now_utc = dt.datetime.now(dt.timezone.utc)
    venus_ping = round(planet_distance_au("venus", now_utc) * LIGHT_MIN_PER_AU, 2)
    mars_ping = round(planet_distance_au("mars", now_utc) * LIGHT_MIN_PER_AU, 2)

    # 1. Venus Cloud-City (/venus-cloud/)
    venus_dir = REPO / "venus-cloud"
    venus_dir.mkdir(parents=True, exist_ok=True)
    venus_html = build_page_html(
        slug="venus-cloud",
        world_key="venus",
        title="Venus Cloud-City — Switch 2 Dispatches from 55 km Altitude",
        meta_desc="Warm, witty Switch 2 dispatches from Astrid Solberg aboard Aerostat Deck 55km above Venus — featuring real Earth-Venus light-speed ping math, live Earth news relays, and a verified 224.7-day Venusian calendar through June 27, 2027.",
        kicker="Woman's Perspective · Aerostat Deck 55km · 1 atm &amp; Golden Cloud Sunsets",
        hero_title="Venus Cloud-City Gaming Log",
        hero_lead="Warm, upbeat Nintendo Switch 2 dispatches by Astrid Solberg, floating 55 km above Venus on a 4-day super-rotation breeze — celebrating handheld evenings, interplanetary tactics, real NASA orbital physics, and live Earth news.",
        author="Astrid Solberg",
        posts=VENUS_POSTS,
        dispatches=dispatches,
        cal_data=cal_data,
        calc_html=VENUS_CALC_HTML,
        ping_min=venus_ping,
        asset_ver=asset_ver,
    )
    (venus_dir / "index.html").write_text(venus_html, encoding="utf-8")
    venus_rss = build_rss_xml(
        slug="venus-cloud",
        title="Venus Cloud-City Gaming Log",
        desc="Positive, witty Nintendo Switch 2 dispatches from Astrid Solberg at 55 km above Venus, plus live Deep Space Network Earth news relays.",
        author="Astrid Solberg",
        posts=VENUS_POSTS,
        dispatches=dispatches,
        world_key="venus",
        ping_min=venus_ping,
    )
    (venus_dir / "feed.xml").write_text(venus_rss, encoding="utf-8")

    # 2. Mars Outpost (/mars-outpost/)
    mars_dir = REPO / "mars-outpost"
    mars_dir.mkdir(parents=True, exist_ok=True)
    mars_html = build_page_html(
        slug="mars-outpost",
        world_key="mars",
        title="Mars Outpost — Jezero Dome 4 Switch 2 Gaming Log",
        meta_desc="Upbeat, witty Switch 2 dispatches from Henrik Lind inside Jezero Habitat Dome 4 on Mars — featuring a live Martian Sol clock (+39m daily gaming bonus), Earth-Mars light-speed ping calculator, live Earth news relays, and Mars Year 39 calendar through June 27, 2027.",
        kicker="Man's Perspective · Jezero Habitat Dome 4 · 0.38g &amp; +39m Daily Sol Bonus",
        hero_title="Mars Outpost Gaming Log",
        hero_lead="Warm, celebratory Nintendo Switch 2 dispatches by Henrik Lind inside Jezero Habitat Dome 4 — celebrating the 39-minute Martian Sol gaming bonus, cozy dust-storm local co-op, 26-month backlog planning, and live Earth news.",
        author="Henrik Lind",
        posts=MARS_POSTS,
        dispatches=dispatches,
        cal_data=cal_data,
        calc_html=MARS_CALC_HTML,
        ping_min=mars_ping,
        asset_ver=asset_ver,
    )
    (mars_dir / "index.html").write_text(mars_html, encoding="utf-8")
    mars_rss = build_rss_xml(
        slug="mars-outpost",
        title="Mars Outpost Gaming Log",
        desc="Positive, witty Nintendo Switch 2 dispatches from Henrik Lind at Jezero Habitat Dome 4 on Mars, plus live Deep Space Network Earth news relays.",
        author="Henrik Lind",
        posts=MARS_POSTS,
        dispatches=dispatches,
        world_key="mars",
        ping_min=mars_ping,
    )
    (mars_dir / "feed.xml").write_text(mars_rss, encoding="utf-8")

    print(
        f"solar_comedy_blogs OK: asset_ver={asset_ver} "
        f"venus_ping={venus_ping}m mars_ping={mars_ping}m "
        f"dispatches={len(dispatches)} overlap_milestones={len(cal_data['overlap_timeline'])} "
        f"horizon={HORIZON_START}..{HORIZON_END}"
    )


if __name__ == "__main__":
    main()
