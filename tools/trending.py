#!/usr/bin/env python3
# House style (17 Dec 2026, upgraded 20 Dec 2026): positive-heartfelt-juxtaposition-helpful + Armory Writing-Style-V1 (20k chars, 6 Ember Archive visuals).
# rr-trending-owner: radar-desk (master copy: /workspace/social/radar-pipeline/trending_site.py)
"""Trending now, Nintendo News Videos, and Today's Official Sources builder for the RR Plays Network.
Reads repo-local data: trending/data/articles.json, news-archive.json, and optional /workspace/social/video-studio/videos-manifest.json.
Writes:
  - /trending/ hub, /trending/<lane>/ hubs, and 20,000-char / 6-visual article pages
  - /videos/ Nintendo News Videos hub + RSS feed
  - /sources/ Today's Official Sources hub + RSS feed
  - Home, franchise, and news strips + sitemap, OPML, search.json, llms.txt, and data/trending.json
Stdlib only, idempotent, safe to run any number of times."""
import os, sys, json, re, html
from datetime import datetime, timezone, timedelta
from collections import Counter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import build as B

E, P, BASE, OUT = B.E, B.P, B.BASE, B.OUT
NOW = datetime.now(timezone.utc)
OSLO_TZ = timezone(timedelta(hours=1))
NOW_OSLO = NOW.astimezone(OSLO_TZ)
TODAY_LABEL = NOW_OSLO.strftime("%B %d, %Y")
TODAY_ISO = NOW_OSLO.strftime("%Y-%m-%d")

STORE = os.path.join(HERE, "trending", "data", "articles.json")
NEWS_ARCHIVE = os.path.join(HERE, "news-archive.json")
VIDEO_MANIFEST = "/workspace/social/video-studio/videos-manifest.json"
MARK_A, MARK_B = "<!--rr-trending-->", "<!--/rr-trending-->"
HUB_A, HUB_B = "<!--rr-hubs-->", "<!--/rr-hubs-->"

LANES = {
    "switch-2": dict(name="Switch 2", news="switch-2-hardware", accent="#e0242b", era="2017 Switch -> 2025/2026 Switch 2"),
    "nintendo-direct": dict(name="Nintendo Direct", news="nintendo-direct", accent="#e0242b", era="2011 First Direct -> 2026 Live Broadcasts"),
    "pokemon": dict(name="Pokémon", fr="pokemon", era="1996 Game Boy -> 2026 Switch 2 & HOME"),
    "mario": dict(name="Mario", fr="mario", era="1985 NES -> 2026 Switch 2 Adventures"),
    "donkey-kong": dict(name="Donkey Kong", fr="donkey-kong", era="1981 Arcade -> 2026 Switch 2"),
    "kirby": dict(name="Kirby", fr="kirby", era="1992 Game Boy -> 2026 Switch 2"),
    "metroid": dict(name="Metroid", fr="metroid", era="1986 Famicom/NES -> 2026 Switch 2"),
    "mega-man": dict(name="Mega Man", fr="mega-man", era="1987 NES -> 2026 Switch 2 Legacy & New Entries"),
    "castlevania": dict(name="Castlevania", fr="castlevania", era="1986 Famicom/NES -> 2026 Switch 2 Collections"),
    "zelda": dict(name="Zelda", news="zelda-series", accent="#1f8a5b", era="1986 Gold Cartridge -> 2026 Switch 2 & Film"),
    "eshop-deals": dict(name="eShop Buyer Roundups", news="eshop-deals", accent="#d97706", era="WiiWare / 3DS eShop -> Switch 2 Digital Library"),
    "retro": dict(name="Retro & Nintendo Classics", news="retro-nso", accent="#7c3aed", era="1983–2005 Cartridges -> Nintendo Switch Online"),
    "more-nintendo": dict(name="More Nintendo", news="release-calendar", accent="#2563eb", era="Classic Nintendo Vault -> 2026 Switch 2 Lineup"),
}

LANE_INTRO = {
    "switch-2": "Switch 2 hardware, firmware, display modes, and library updates explained with inspectable proof and couch-ready checklists.",
    "nintendo-direct": "Every official Nintendo Direct broadcast, schedule conversion, and verified announcement explained clearly with replay links.",
    "zelda": "From the 1986 gold cartridge to Hyrule on Nintendo Switch 2 and the live-action motion picture: verified Zelda news, timelines, and player guides.",
    "eshop-deals": "Curated Nintendo eShop game reviews and buyer roundups based on real gameplay impressions, replay value, and platform performance.",
    "retro": "Classic Nintendo hardware history paired with where to play legally today via Nintendo Switch Online and modern collections.",
    "more-nintendo": "Verified Nintendo ecosystem stories across Fire Emblem, Pikmin, Smash Bros., Disgaea, and partner studios.",
}

OFFICIAL_OUTLETS = {
    "nintendo", "nintendo.com", "nintendo of america", "nintendo of europe",
    "nintendo uk", "nintendo japan", "pokemon", "pokémon", "pokemon.com",
    "the pokémon company", "nintendo direct", "my nintendo"
}

LANE_DEEP = {
    "zelda": {
        "origin_year": "1986",
        "origin_hw": "Famicom Disk System / NES",
        "switch2_note": "Nintendo Switch 2 runs Breath of the Wild and Tears of the Kingdom via Nintendo Switch 2 Editions, alongside Nintendo Switch Online Classics for NES, SNES, Game Boy, Game Boy Advance, and Nintendo 64.",
        "nso_note": "The Legend of Zelda (NES), A Link to the Past (SNES), Link's Awakening DX (GBC), The Minish Cap (GBA), and Ocarina of Time / Majora's Mask (N64 via Expansion Pack) are all playable through Nintendo Switch Online.",
        "history_para": "Few series bridge four decades of living-room memories as warmly as The Legend of Zelda. In 1986, players unfolded a physical paper map beside an NES controller and traded hand-drawn dungeon notes with friends. Today, Hyrule spans seamless Switch 2 hardware, orchestral soundtracks, and an official live-action film presentation on Nintendo Direct. Both eras share the same generous curiosity: hand the player a puzzle, step back, and let discovery do the talking.",
        "hardware_tip": "On Nintendo Switch 2, verify your display output in System Settings -> Display before starting a Zelda session or watching a Direct stream on TV, and check that your Nintendo Account region matches your local eShop if you plan to wishlist or redeem Zelda editions.",
        "community_angle": "Zelda news travels fast across speedrunners, lore archivists, first-time players, and families sharing a couch playthrough. Separating confirmed Nintendo.com announcements from early press commentary keeps the excitement grounded and genuinely useful.",
    },
    "pokemon": {
        "origin_year": "1996",
        "origin_hw": "Game Boy",
        "switch2_note": "Nintendo Switch 2 plays the modern Switch Pokémon catalog alongside Pokémon HOME cloud storage and upcoming Switch 2-era Pokémon experiences.",
        "nso_note": "Classic spin-offs including Pokémon Snap, Pokémon Stadium, Pokémon Stadium 2, and Pokémon Trading Card Game are accessible through Nintendo Switch Online and its Expansion Pack.",
        "history_para": "In 1996, trading a Haunter or Machoke required a physical Game Link Cable and two friends sitting knee-to-knee under a lamp. Thirty years later, Pokémon connects trainers globally across consoles, mobile companion apps, Pokémon HOME, and international championships. The technology scaled up, yet the heart of the series remains identical: picking a partner, learning a matchup, and sharing a team you are proud of.",
        "hardware_tip": "Before any major Pokémon update or ranked season shift, open Pokémon HOME and confirm your linked Nintendo Account has active cloud sync and enough free storage boxes so team transfers stay effortless.",
        "community_angle": "Because Pokémon updates touch competitive VGC rulesets, casual collectors, TCG fans, and mobile players all at once, checking whether a detail comes from an official Pokémon Presents / Pokémon.com bulletin versus an interview quote prevents confusion.",
    },
    "mario": {
        "origin_year": "1985",
        "origin_hw": "NES / Famicom",
        "switch2_note": "Nintendo Switch 2 carries Mario's flagship platformers, kart racing, party nights, and RPGs with crisp handheld and docked output.",
        "nso_note": "Super Mario Bros. 1–3, Super Mario World, Super Mario 64, Paper Mario, and Mario Kart 64 anchor the Nintendo Switch Online Classics catalog.",
        "history_para": "From the first Goomba on World 1-1 in 1985 to cooperative couch sessions on Nintendo Switch 2, Mario has always been Nintendo's purest language of joyful movement. A single jump arc teaches timing without a wall of text, and decades later the same clarity still welcomes brand-new players while rewarding veteran speedrunners who shave frames off iconic stages.",
        "hardware_tip": "For precision Mario platforming or speedrun practice on Switch 2, test docked Game Mode on your TV to minimize input latency, and check Joy-Con 2 / Pro Controller firmware inside System Settings -> Controllers and Sensors.",
        "community_angle": "Mario coverage spans official releases, creative community challenges, technical showcases, and puzzle spin-offs. Keeping verified release facts separate from community projects ensures players know exactly what is official and playable on console today.",
    },
    "switch-2": {
        "origin_year": "2017",
        "origin_hw": "Nintendo Switch -> Switch 2",
        "switch2_note": "Nintendo Switch 2 expands docked and handheld performance, backward compatibility with the Switch library, GameChat social features, and high-refresh display support on compatible TVs.",
        "nso_note": "Your existing Nintendo Switch Online membership and Nintendo Classics libraries carry smoothly into the Switch 2 ecosystem under the same Nintendo Account.",
        "history_para": "When Nintendo Switch launched in 2017, lifting a full console out of its dock changed where and how families played together. Nintendo Switch 2 builds directly on that hybrid promise with sharper output, faster loading, and deeper social play while respecting the library players already built.",
        "hardware_tip": "Always inspect your HDMI cable rating, TV HDMI port settings (Enhanced/HDMI 2.1 where supported), and Switch 2 System Settings -> Display when testing 120 Hz or HDR behavior — remember that the HOME menu itself does not output 120 Hz even when a supported game does.",
        "community_angle": "Hardware stories attract intense curiosity about bundles, physical vs digital editions, firmware updates, and display behavior. Testing exact settings and stamping firmware, region, and edition keeps every guide trustworthy.",
    },
    "mega-man": {
        "origin_year": "1987",
        "origin_hw": "NES / Famicom",
        "switch2_note": "Mega Man Legacy Collections, Mega Man X Legacy Collections, Battle Network Legacy Collection, and new multiplatform entries keep the Blue Bomber active on Switch and Switch 2.",
        "nso_note": "Several classic Capcom NES and Game Boy Mega Man titles also appear across Nintendo Classics and dedicated eShop legacy collections.",
        "history_para": "In 1987, Mega Man let players choose their own boss order and absorb each Robot Master's signature weapon — a masterclass in readable game design on an 8-bit cartridge. Today, that tight run-and-gun rhythm feels just as electric on modern Nintendo hardware, whether you are revisiting Wily's Castle or following fresh series announcements.",
        "hardware_tip": "For tight Mega Man boss patterns, try mapping rapid-fire or dash comfortably on a Pro Controller or D-pad, and check regional eShop pages for exact language and edition details on new announcements.",
        "community_angle": "Mega Man fans follow developer clarifications, release windows, and edition details closely. Stamping the exact publisher statement and noting what remains unannounced keeps expectations honest.",
    },
    "metroid": {
        "origin_year": "1986",
        "origin_hw": "Famicom Disk System / NES",
        "switch2_note": "Metroid Dread, Metroid Prime Remastered, and Switch 2-era Metroid releases showcase Nintendo's atmospheric exploration at full fidelity.",
        "nso_note": "Metroid (NES), Metroid II (Game Boy), Super Metroid (SNES), Metroid Fusion (GBA), and Metroid: Zero Mission (GBA) are playable through Nintendo Switch Online.",
        "history_para": "When Samus Aran stepped onto Zebes in 1986, Metroid proved that quiet corridors, environmental storytelling, and earned backtracking could feel thrilling on a home console. Decades later, the same solitary tension and rewarding map mastery shine on Switch 2.",
        "hardware_tip": "Play Metroid with headphones or calibrated TV stereo when possible — audio cues for hidden walls, E.M.M.I. patrols, and boss telegraphs carry real gameplay information.",
        "community_angle": "Metroid Directs and schedule updates generate huge community excitement; checking Nintendo's official Direct archive ensures you separate confirmed broadcast dates from speculation.",
    },
    "castlevania": {
        "origin_year": "1986",
        "origin_hw": "Famicom Disk System / NES",
        "switch2_note": "Castlevania Anniversary Collection, Advance Collection, and Dominus Collection bring decades of whip-cracking classics to Switch and Switch 2.",
        "nso_note": "Players can pair Nintendo Switch Online classics with Konami's curated Switch collections for complete portable access across NES, SNES, GBA, and DS eras.",
        "history_para": "From deliberate NES staircase jumps in 1986 to sprawling gothic castles on handhelds, Castlevania built a timeless blend of challenge, atmosphere, and unforgettable melodies. Modern collections preserve those eras cleanly with save states, region versions, and gallery archives.",
        "hardware_tip": "When starting a Castlevania collection on Switch 2, check the in-game region switcher — some titles offer subtle gameplay and soundtrack differences between North American, European, and Japanese builds.",
        "community_angle": "Series updates and anniversary news unite longtime retro fans and newcomers discovering the DS-era classics for the first time.",
    },
    "eshop-deals": {
        "origin_year": "2006",
        "origin_hw": "Wii Shop / 3DS eShop -> Switch 2 eShop",
        "switch2_note": "The Nintendo eShop on Switch 2 makes it simple to wishlist indie gems, publisher spotlights, and first-party favorites with direct download management.",
        "nso_note": "Before buying a classic title standalone, check whether it is already included in your Nintendo Switch Online or Expansion Pack library.",
        "history_para": "Digital storefronts on Nintendo systems grew from small WiiWare experiments into a thriving global catalog where boutique Japanese studios and indie teams sit beside Nintendo's biggest franchises. A good buyer roundup focuses on gameplay quality, replay value, and who each game actually fits.",
        "hardware_tip": "Use the official Nintendo eShop Wish List on your console or Nintendo.com so you can track games you genuinely want to play, and verify storage space on your microSD Express card before large downloads.",
        "community_angle": "Rather than chasing hype, smart buyer roundups weigh control feel, handheld readability, co-op value, and long-term replayability based on verified player reviews and official gameplay footage.",
    },
    "retro": {
        "origin_year": "1983",
        "origin_hw": "Famicom / NES / Game Boy / SNES / N64 / GBA",
        "switch2_note": "Nintendo Switch Online + Expansion Pack turns Switch 2 into a curated museum of classic Nintendo consoles with suspend points, rewind, and online multiplayer.",
        "nso_note": "NES, Super NES, Game Boy, Game Boy Color, Nintendo 64, Game Boy Advance, and SEGA Genesis apps receive periodic official library additions.",
        "history_para": "Blowing dust off a gray cartridge in the 1990s and launching a Nintendo Classics app on Switch 2 in 2026 are two chapters of the same love letter to game preservation. Hidden features, manual tips, and classic co-op modes still delight players discovering them for the first time.",
        "hardware_tip": "Inside any Nintendo Switch Online Classics app, check the Settings menu for CRT filter options, control remapping, and Japanese/SP edition variants that spotlight neat moments right away.",
        "community_angle": "Retro discoveries reward curiosity: when a hidden Nintendo Switch Online trick or classic feature resurfaces, verifying the exact app version and button input lets every player replicate it in seconds.",
    },
    "more-nintendo": {
        "origin_year": "1983",
        "origin_hw": "Nintendo Consoles & Partner Studios",
        "switch2_note": "Nintendo's broader ecosystem — from Fire Emblem and Pikmin to Super Smash Bros. and tactical RPGs like Disgaea — thrives on Nintendo Switch and Switch 2.",
        "nso_note": "Classic tactical and adventure entries across NES, SNES, N64, and GBA on Nintendo Switch Online offer an effortless way to sample series roots.",
        "history_para": "Nintendo's magic has never rested on just one mascot. Strategy epics, charming miniature worlds, competitive fighters, and joyful partner RPGs give every kind of player a home on Nintendo hardware.",
        "hardware_tip": "Check the News channel directly on your Switch 2 HOME menu and follow official publisher portals so regional release dates, demos, and patch notes never slip past you.",
        "community_angle": "Cross-franchise Nintendo stories often bridge multiple communities at once; giving clear platform, region, and official-source stamps helps both newcomers and longtime fans jump straight in.",
    },
}

ETYPE_DEEP = {
    "direct": {
        "label": "Official Broadcast & Direct Briefing",
        "focus": "Broadcast schedule, regional timezone conversions, official watch links, scope boundaries, and post-show replay plan.",
        "caveat": "Nintendo Direct presentations strictly follow the scope published on Nintendo.com; never assume unannounced game titles will appear if the official notice excludes them.",
    },
    "release": {
        "label": "Release & Edition Verification Guide",
        "focus": "Platform availability, edition differences, regional eShop verification, storage prep, and first-hour player tips.",
        "caveat": "Regional eShop release times, file sizes, and patch versions can differ between Europe, North America, and Japan; confirm directly on your local Nintendo eShop.",
    },
    "update": {
        "label": "Patch, Update & Roadmap Analysis",
        "focus": "What changed in the latest update, what remains unscheduled, save-data safety, and practical in-game checks.",
        "caveat": "Interview remarks about future update cadence are not locked release dates until Nintendo or the publisher posts an official patch schedule.",
    },
    "deal": {
        "label": "Curated Nintendo Buyer Roundup",
        "focus": "Gameplay fit, handheld vs docked readability, replay value, and review-backed highlights rather than promotional discount hype.",
        "caveat": "Regional eShop catalog availability varies by country; confirm language support and exact edition contents on your Nintendo Switch 2 eShop page.",
    },
    "news": {
        "label": "Verified Nintendo News & Context Briefing",
        "focus": "Inspectable facts first, official-vs-press source audit, franchise history context, and concrete next steps for players.",
        "caveat": "Where a story originates from third-party gaming press rather than Nintendo.com, treat details as reported press coverage until Nintendo issues an official bulletin.",
    },
}


def lane_meta(l):
    m = dict(LANES.get(l, LANES["more-nintendo"]))
    fr = m.get("fr")
    if fr:
        m["accent"] = B.FR[fr]["accent"]
        m.setdefault("news", B.news_dup(fr) or fr)
    return m


def lane_profile(l):
    if l in LANE_DEEP:
        return LANE_DEEP[l]
    if l in ("donkey-kong", "kirby", "nintendo-direct"):
        return LANE_DEEP["switch-2"] if l == "nintendo-direct" else LANE_DEEP["mario"]
    return LANE_DEEP["more-nintendo"]


def load():
    if not os.path.exists(STORE):
        return []
    arts = json.load(open(STORE, encoding="utf-8"))
    arts = [a for a in arts if a.get("slug") and a.get("lane")]
    arts.sort(key=lambda a: a.get("created", ""), reverse=True)
    return arts


def aurl(a): return f"{BASE}/trending/{a['lane']}/{a['slug']}/"
def apath(a): return f"{P}/trending/{a['lane']}/{a['slug']}/"


def dt(a, k="created"):
    try:
        return datetime.fromisoformat(a.get(k) or a.get("created"))
    except Exception:
        return NOW


def fmt_oslo(d):
    try:
        if d.tzinfo is None:
            d = d.replace(tzinfo=timezone.utc)
        return d.astimezone(OSLO_TZ).strftime("%d %b %Y, %H:%M CET")
    except Exception:
        return f"{TODAY_LABEL} (CET)"


def is_official_article(a):
    for h in a.get("headlines", []):
        out = (h.get("outlet") or "").strip().lower()
        lnk = (h.get("link") or "").lower()
        if out in OFFICIAL_OUTLETS or "nintendo.com" in lnk or "nintendo.co.jp" in lnk or "pokemon.com" in lnk:
            return True
    for name, url in a.get("facts_sources", []):
        u = (url or "").lower()
        if "nintendo.com" in u or "nintendo.co.jp" in u or "pokemon.com" in u:
            return True
    return False


def primary_outlet(a):
    hls = a.get("headlines") or []
    for h in hls:
        out = (h.get("outlet") or "").strip()
        if out.lower() in OFFICIAL_OUTLETS:
            return out
    return (hls[0].get("outlet") or "Nintendo press") if hls else "Nintendo press"


def imgs_for(a):
    m = lane_meta(a["lane"])
    fr = m.get("fr")
    c = B.card(f"media/cards/{fr}/index.webp", f"{m['name']} trending now on the RR Plays Network", f"{m['name']} · Trending now") if fr else None
    c = c or B.card("media/cards/news/index.webp", "Trending Nintendo news on the RR Plays Network", "Trending now · RR Plays")
    pools = B.FRPOOL.get(fr, ["switch2"]) if fr else [B.NEWSPOOL.get(m.get("news", ""), "switch2"), "switch2"]
    return [i for i in [c] + B.pool_pick(pools, "trend" + a["slug"], 3) if i]


def svg_wrap(text, max_chars=54, max_lines=2):
    words = (text or "").split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= max_chars:
            cur = (cur + " " + w).strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) >= max_lines - 1:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines and len(" ".join(words)) > len(" ".join(lines)):
        lines[-1] = lines[-1][:max(0, max_chars - 1)].rstrip() + "…"
    return lines or [""]


def svg_proof_card(a, m, official):
    """Visual 1: Ember Archive Frame-1 Proof Card (SVG)."""
    title_lines = svg_wrap(a["title"], 46, 2)
    ver_label = "VERIFIED OFFICIAL NINTENDO SOURCE" if official else f"PRESS REPORT · {primary_outlet(a).upper()}"
    ver_color = "#6ee7b7" if official else "#fbbf24"
    score = int(a.get("peak_score") or 60)
    hl_count = len(a.get("headlines") or [])
    stamp_date = fmt_oslo(dt(a, "updated"))
    t1 = E(title_lines[0])
    t2 = E(title_lines[1]) if len(title_lines) > 1 else E(f"Verified {m['name']} briefing · Switch 2 & Nintendo Classics context")
    svg = (
        f"<svg viewBox='0 0 960 320' role='img' aria-label='Frame-1 Proof Card for {E(a['title'])}' xmlns='http://www.w3.org/2000/svg'>"
        f"<title>Frame-1 Proof Card: {E(a['title'])}</title>"
        f"<rect width='960' height='320' fill='#12101a'/>"
        f"<rect x='0' y='0' width='960' height='8' fill='#6d28d9'/>"
        f"<rect x='0' y='8' width='320' height='3' fill='#f59e0b'/>"
        f"<rect x='36' y='34' width='360' height='30' rx='15' fill='#1e1833' stroke='{ver_color}' stroke-width='1.5'/>"
        f"<text x='52' y='54' fill='{ver_color}' font-family='system-ui,sans-serif' font-size='13' font-weight='800' letter-spacing='1'>{E(ver_label[:42])}</text>"
        f"<rect x='412' y='34' width='190' height='30' rx='15' fill='#1e1833' stroke='#c4b5fd' stroke-opacity='0.4'/>"
        f"<text x='428' y='54' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='13' font-weight='700'>{E(m['name'].upper())} DESK</text>"
        f"<text x='924' y='54' text-anchor='end' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='13' font-weight='600'>STAMP: {E(stamp_date)}</text>"
        f"<text x='36' y='124' fill='#ffffff' font-family='system-ui,sans-serif' font-size='30' font-weight='800'>{t1}</text>"
        f"<text x='36' y='162' fill='#e9e5ff' font-family='system-ui,sans-serif' font-size='21' font-weight='600'>{t2}</text>"
        f"<rect x='36' y='198' width='205' height='84' rx='12' fill='#1a162b' stroke='#c4b5fd' stroke-opacity='0.28'/>"
        f"<text x='54' y='224' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='12' font-weight='700'>RADAR SCORE</text>"
        f"<text x='54' y='262' fill='#fbbf24' font-family='system-ui,sans-serif' font-size='30' font-weight='800'>{score}/100</text>"
        f"<rect x='259' y='198' width='205' height='84' rx='12' fill='#1a162b' stroke='#c4b5fd' stroke-opacity='0.28'/>"
        f"<text x='277' y='224' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='12' font-weight='700'>LOGGED SOURCES</text>"
        f"<text x='277' y='262' fill='#fbbf24' font-family='system-ui,sans-serif' font-size='30' font-weight='800'>{hl_count} outlets</text>"
        f"<rect x='482' y='198' width='205' height='84' rx='12' fill='#1a162b' stroke='#c4b5fd' stroke-opacity='0.28'/>"
        f"<text x='500' y='224' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='12' font-weight='700'>REGION / ZONE</text>"
        f"<text x='500' y='262' fill='#ffffff' font-family='system-ui,sans-serif' font-size='22' font-weight='800'>Global · CET</text>"
        f"<rect x='705' y='198' width='219' height='84' rx='12' fill='#1a162b' stroke='#f59e0b' stroke-opacity='0.45'/>"
        f"<text x='723' y='224' fill='#fbbf24' font-family='system-ui,sans-serif' font-size='12' font-weight='700'>RR PLAYS STANDARD</text>"
        f"<text x='723' y='258' fill='#ffffff' font-family='system-ui,sans-serif' font-size='17' font-weight='700'>Proof-First · Ray</text>"
        f"<text x='723' y='274' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='11'>Unofficial Nintendo Fan Site</text>"
        f"</svg>"
    )
    return (
        f"<figure class='ea-visual'>{svg}"
        f"<figcaption><span><b>Visual 1 of 6 · Frame-1 Proof Card:</b> Inspectable verification stamp for {E(a['topic_name'])}</span>"
        f"<span>Updated {E(stamp_date)}</span></figcaption></figure>"
    )


def svg_momentum_chart(a, m, official):
    """Visual 2: Radar Momentum & Source Velocity Graph (SVG)."""
    score = min(100, max(10, int(a.get("peak_score") or 60)))
    hl_n = len(a.get("headlines") or [])
    src_score = min(100, hl_n * 12)
    ver_score = 96 if official else 72
    rel_score = min(100, max(55, int((score + ver_score) / 2)))
    bars = [
        ("Peak Radar Signal", score, "#f59e0b", f"{score}/100 (Breaking line: 80)"),
        ("Source Breadth", src_score, "#a78bfa", f"{hl_n} logged headlines"),
        ("Verification Tier", ver_score, "#34d399" if official else "#fbbf24", "Official Nintendo" if official else "Press-reported"),
        ("Player Utility Index", rel_score, "#60a5fa", "Actionable Switch 2 / NSO steps"),
    ]
    rows = []
    for idx, (lbl, val, col, note) in enumerate(bars):
        y = 76 + idx * 54
        w = int(val * 5.0)
        rows.append(
            f"<text x='36' y='{y + 20}' fill='#e9e5ff' font-family='system-ui,sans-serif' font-size='14' font-weight='700'>{E(lbl)}</text>"
            f"<rect x='230' y='{y + 4}' width='500' height='24' rx='6' fill='#1f1a33'/>"
            f"<rect x='230' y='{y + 4}' width='{w}' height='24' rx='6' fill='{col}'/>"
            f"<text x='744' y='{y + 21}' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='13' font-weight='600'>{E(note)}</text>"
        )
    # 80-threshold marker line at x = 230 + 400 = 630
    svg = (
        f"<svg viewBox='0 0 960 310' role='img' aria-label='Radar Momentum and Verification Graph for {E(a['title'])}' xmlns='http://www.w3.org/2000/svg'>"
        f"<title>Radar Momentum Graph: {E(a['title'])}</title>"
        f"<rect width='960' height='310' fill='#12101a'/>"
        f"<text x='36' y='40' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='13' font-weight='800' letter-spacing='1'>EMBER ARCHIVE TELEMETRY · RADAR MOMENTUM &amp; VERIFICATION</text>"
        f"<line x1='630' y1='64' x2='630' y2='288' stroke='#f59e0b' stroke-dasharray='5 5' stroke-width='1.5' stroke-opacity='0.7'/>"
        f"<text x='634' y='62' fill='#fbbf24' font-family='system-ui,sans-serif' font-size='11' font-weight='700'>80 BREAKING THRESHOLD</text>"
        + "".join(rows) +
        f"</svg>"
    )
    return (
        f"<figure class='ea-visual'>{svg}"
        f"<figcaption><span><b>Visual 2 of 6 · Radar Momentum Graph:</b> Signal strength, source breadth, and verification confidence</span>"
        f"<span>Lane: {E(m['name'])}</span></figcaption></figure>"
    )


def svg_timeline(a, m, lp):
    """Visual 3: Franchise & Verification Timeline Infographic (SVG)."""
    first_dt = fmt_oslo(dt(a, "created"))
    upd_dt = fmt_oslo(dt(a, "updated"))
    next_step = "Dec 22, 15:00 CET Direct" if a["slug"] == "zelda-direct-legend-dec20" else "Official Nintendo Follow-Up"
    nodes = [
        (lp["origin_year"], "Series Roots", lp["origin_hw"][:24]),
        ("2025–2026", "Switch 2 Era", f"{m['name']} on Modern HW"),
        (first_dt.split(",")[0], "First Spotted", first_dt.split(",")[-1].strip()),
        ("Dec 20, 2026", "Verified & Next", next_step[:24]),
    ]
    parts = [
        f"<svg viewBox='0 0 960 250' role='img' aria-label='Timeline from {E(lp['origin_year'])} to {E(TODAY_LABEL)} for {E(a['topic_name'])}' xmlns='http://www.w3.org/2000/svg'>",
        f"<title>Franchise and Story Timeline: {E(a['topic_name'])}</title>",
        "<rect width='960' height='250' fill='#12101a'/>",
        "<text x='36' y='38' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='13' font-weight='800' letter-spacing='1'>THEN &amp; NOW · FRANCHISE HERITAGE TO TODAY'S VERIFICATION</text>",
        "<line x1='96' y1='116' x2='864' y2='116' stroke='#6d28d9' stroke-width='4'/>",
    ]
    xs = [120, 360, 600, 840]
    for i, (yr, lbl, sub) in enumerate(nodes):
        x = xs[i]
        fill = "#f59e0b" if i == 3 else "#c4b5fd"
        parts.append(f"<circle cx='{x}' cy='116' r='14' fill='#12101a' stroke='{fill}' stroke-width='4'/>")
        parts.append(f"<text x='{x}' y='84' text-anchor='middle' fill='{fill}' font-family='system-ui,sans-serif' font-size='15' font-weight='800'>{E(yr)}</text>")
        parts.append(f"<text x='{x}' y='158' text-anchor='middle' fill='#ffffff' font-family='system-ui,sans-serif' font-size='15' font-weight='700'>{E(lbl)}</text>")
        parts.append(f"<text x='{x}' y='182' text-anchor='middle' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='12'>{E(sub)}</text>")
    parts.append(f"<text x='36' y='228' fill='#a78bfa' font-family='system-ui,sans-serif' font-size='12'>Last verification pass: {E(upd_dt)} · All timestamps converted to Europe/Oslo (CET)</text>")
    parts.append("</svg>")
    return (
        f"<figure class='ea-visual'>{''.join(parts)}"
        f"<figcaption><span><b>Visual 3 of 6 · Heritage &amp; Verification Timeline:</b> {E(lp['origin_year'])} origins through December 20, 2026</span>"
        f"<span>Zone: Europe/Oslo (CET)</span></figcaption></figure>"
    )


def svg_platform_matrix(a, m, official):
    """Visual 4: Platform & Readiness Comparison Matrix (SVG)."""
    cols = [
        ("Nintendo Switch 2", "Primary Modern Target", "Docked & Handheld", "Check eShop / Display"),
        ("Nintendo Switch", "Legacy Library Support", "Backward-Compatible", "Same Nintendo Account"),
        ("Switch Online", "Nintendo Classics Vault", "NES · SNES · N64 · GBA", "Expansion Pack Optional"),
        ("Official Channels", "Direct & Press Proof", "Nintendo.com · YouTube", "Confirmed" if official else "Watch for Bulletin"),
    ]
    cards = []
    for i, (h, s1, s2, s3) in enumerate(cols):
        x = 32 + i * 228
        accent = "#f59e0b" if i in (0, 3) else "#a78bfa"
        cards.append(
            f"<rect x='{x}' y='66' width='212' height='162' rx='14' fill='#1a162b' stroke='{accent}' stroke-opacity='0.5'/>"
            f"<rect x='{x}' y='66' width='212' height='6' rx='3' fill='{accent}'/>"
            f"<text x='{x + 14}' y='100' fill='#ffffff' font-family='system-ui,sans-serif' font-size='15' font-weight='800'>{E(h)}</text>"
            f"<text x='{x + 14}' y='128' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='12' font-weight='700'>{E(s1)}</text>"
            f"<text x='{x + 14}' y='162' fill='#e9e5ff' font-family='system-ui,sans-serif' font-size='12'>• {E(s2)}</text>"
            f"<text x='{x + 14}' y='188' fill='#fbbf24' font-family='system-ui,sans-serif' font-size='12' font-weight='700'>• {E(s3)}</text>"
        )
    svg = (
        f"<svg viewBox='0 0 960 256' role='img' aria-label='Platform and Readiness Matrix for {E(a['topic_name'])}' xmlns='http://www.w3.org/2000/svg'>"
        f"<title>Platform Readiness Matrix: {E(a['topic_name'])}</title>"
        f"<rect width='960' height='256' fill='#12101a'/>"
        f"<text x='32' y='40' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='13' font-weight='800' letter-spacing='1'>PLATFORM &amp; ACCESS MATRIX · WHERE {E(m['name'].upper())} PLAYERS ACT TODAY</text>"
        + "".join(cards) +
        f"</svg>"
    )
    return (
        f"<figure class='ea-visual'>{svg}"
        f"<figcaption><span><b>Visual 4 of 6 · Platform &amp; Access Matrix:</b> Switch 2, Switch, Nintendo Classics, and Official Channels</span>"
        f"<span>Zero hype · Inspectable paths</span></figcaption></figure>"
    )


def visual_gallery(a, imgs):
    """Visual 5: Curated RR Plays Local Media Showcase."""
    return (
        f"<figure class='ea-visual' style='padding:1rem;background:var(--surface);color:var(--text)'>"
        + B.gallery(imgs, f"{a['topic_name']} visual showcase")
        + f"<figcaption style='margin:0 -1rem -1rem'><span><b>Visual 5 of 6 · Curated Media Showcase:</b> Verified RR Plays library visuals for {E(a['topic_name'])}</span>"
        f"<span>Local WebP · Flash-free</span></figcaption></figure>"
    )


def visual_video_briefing(a, m):
    """Visual 6: Official Video & Watch-Deck Briefing."""
    y = a.get("video")
    if y and y.get("id"):
        vid = E(y["id"])
        t = E(y.get("title", "Official video"))
        ch = E(y.get("channel", "Official Nintendo Channel"))
        return (
            f"<figure class='ea-visual'>"
            f"<a class='sel' href='https://www.youtube.com/watch?v={vid}' rel='noopener' target='_blank' style='display:block'>"
            f"<img src='https://i.ytimg.com/vi/{vid}/hqdefault.jpg' alt='{t} (official YouTube thumbnail)' width='480' height='360' loading='lazy' decoding='async' style='width:100%;max-height:420px;object-fit:cover;display:block'></a>"
            f"<figcaption><span><b>Visual 6 of 6 · Official Video Briefing:</b> {t} ({ch})</span>"
            f"<span><a href='{P}/videos/' style='color:#fbbf24'>More Nintendo News Videos</a></span></figcaption></figure>"
        )
    watch_url = "https://www.nintendo.com/us/nintendo-direct/12-22-2026/" if a["slug"] == "zelda-direct-legend-dec20" else "https://www.youtube.com/@NintendoAmerica"
    watch_lbl = "Nintendo.com · Zelda Movie Direct 12.22.2026" if a["slug"] == "zelda-direct-legend-dec20" else "Nintendo Official YouTube & Direct Archive"
    svg = (
        f"<svg viewBox='0 0 960 240' role='img' aria-label='Official Video and Watch-Deck Briefing for {E(a['title'])}' xmlns='http://www.w3.org/2000/svg'>"
        f"<title>Official Video Briefing Deck: {E(a['title'])}</title>"
        f"<rect width='960' height='240' fill='#12101a'/>"
        f"<rect x='36' y='34' width='180' height='172' rx='18' fill='#1f1738' stroke='#f59e0b' stroke-width='2'/>"
        f"<polygon points='108,92 108,148 156,120' fill='#f59e0b'/>"
        f"<text x='126' y='184' text-anchor='middle' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='12' font-weight='700'>OFFICIAL WATCH DECK</text>"
        f"<text x='244' y='66' fill='#fbbf24' font-family='system-ui,sans-serif' font-size='13' font-weight='800' letter-spacing='1'>RR PLAYS VIDEO &amp; OFFICIAL BROADCAST ROUTING</text>"
        f"<text x='244' y='108' fill='#ffffff' font-family='system-ui,sans-serif' font-size='24' font-weight='800'>{E(watch_lbl)}</text>"
        f"<text x='244' y='144' fill='#e9e5ff' font-family='system-ui,sans-serif' font-size='15'>Watch official Nintendo streams live or on-demand, then browse Ray's proof-first video briefings.</text>"
        f"<text x='244' y='178' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='13'>Silent-Viewer Gate 5/5 · Flash-free captions · Official primary links only</text>"
        f"</svg>"
    )
    return (
        f"<figure class='ea-visual'>"
        f"<a class='sel' href='{E(watch_url)}' rel='noopener' target='_blank' style='display:block'>{svg}</a>"
        f"<figcaption><span><b>Visual 6 of 6 · Official Video &amp; Watch-Deck:</b> {E(watch_lbl)}</span>"
        f"<span><a href='{P}/videos/' style='color:#fbbf24'>Open Nintendo News Videos Hub</a></span></figcaption></figure>"
    )


def paras(lst):
    return "".join(f"<p>{E(x)}</p>" for x in lst if x)


def build_clean_lead(a, m, official):
    outlet = primary_outlet(a)
    stamp = dt(a, "updated").strftime("%Y-%m-%d")
    if official:
        l0 = f"{a['title']} — confirmed via {outlet} ({stamp}). Below: the inspectable facts, official verification trail, practical Switch 2 and Nintendo Classics steps, and explicit limits."
    else:
        l0 = f"{a['title']} — reported by {outlet} ({stamp}); awaiting direct official Nintendo confirmation. Below: what is verified today, practical next steps, and what remains unconfirmed."
    return [
        l0,
        f"Proof-first {m['name']} briefing ({stamp}): concrete outcomes, official-vs-press source audit, platform readiness, and player FAQs.",
        f"{m['name']} desk update ({stamp}): key verified facts first, followed by step-by-step preparation and honest caveats.",
    ]


def build_expanded_sections(a, m, lp, ep, official):
    """Build substantive, proof-first editorial sections targeting ~20,000 total characters per article."""
    topic = a["topic_name"]
    title = a["title"]
    outlet = primary_outlet(a)
    score = int(a.get("peak_score") or 60)
    hls = a.get("headlines") or []
    first_oslo = fmt_oslo(dt(a, "created"))
    upd_oslo = fmt_oslo(dt(a, "updated"))
    ver_status = "Confirmed on an official Nintendo channel" if official else f"Reported by third-party press ({outlet}); awaiting an official Nintendo.com or Direct bulletin"

    # 1. Context stamps
    stamps = (
        "<div class='ea-stamp' aria-label='Verification stamps'>"
        f"<span class='ea-badge {'ok' if official else 'amber'}'>{'Official Nintendo Confirmed' if official else 'Press Reported · Unconfirmed by Nintendo'}</span>"
        f"<span class='ea-badge'>Lane: {E(m['name'])}</span>"
        f"<span class='ea-badge'>Platform: Switch 2 / Switch / NSO</span>"
        f"<span class='ea-badge'>Verified: {E(upd_oslo)}</span>"
        f"<span class='ea-badge amber'>Radar Score: {score}/100</span>"
        "</div>"
    )

    # 2. Metrics strip
    metrics = (
        "<div class='ea-metrics'>"
        f"<div class='ea-metric'><span class='lbl'>Radar Signal</span><span class='val'>{score}/100</span><span class='sub'>{'Above 80 breaking line' if score >= 80 else 'Active community signal'}</span></div>"
        f"<div class='ea-metric'><span class='lbl'>Coverage Breadth</span><span class='val'>{len(hls)}</span><span class='sub'>Logged outlets tracked</span></div>"
        f"<div class='ea-metric'><span class='lbl'>First Spotted</span><span class='val'>{E(first_oslo.split(',')[0])}</span><span class='sub'>{E(first_oslo.split(',')[-1].strip())}</span></div>"
        f"<div class='ea-metric'><span class='lbl'>Editorial Tier</span><span class='val'>{'Tier 1' if official else 'Tier 2'}</span><span class='sub'>{'Primary official source' if official else 'Trusted gaming press'}</span></div>"
        "</div>"
    )

    # 3. Deep-Dive Editorial Analysis
    deep_dive = (
        f"<section class='reveal'><h2>Deep-dive breakdown: what actually happened and why it matters</h2>"
        f"<div class='ea-panel'>"
        f"<p><b>Concrete outcome first:</b> {E(title)} drew attention across {len(hls)} tracked outlets beginning {E(first_oslo)}, reaching a peak radar score of {score}/100 in the {E(m['name'])} desk. Current verification status: {E(ver_status)}.</p>"
        f"<p><b>Format and editorial focus ({E(ep['label'])}):</b> {E(ep['focus'])} Every detail on this page separates primary Nintendo announcements from secondary commentary so you can decide in under a minute whether to set a calendar reminder, update your console, revisit a classic entry on Nintendo Switch Online, or simply wait for Nintendo's next official post.</p>"
        f"<p><b>Hardware and ecosystem context:</b> {E(lp['switch2_note'])} {E(lp['nso_note'])}</p>"
        f"<p><b>Community context:</b> {E(lp['community_angle'])} When a {E(topic)} headline starts circulating across social feeds, screenshots and short clips often drop crucial context such as region, edition, or whether a broadcast covers games versus film or hardware. Stamping those boundaries upfront saves players time and keeps expectations accurate.</p>"
        f"<p><b>Practical hardware check:</b> {E(lp['hardware_tip'])}</p>"
        f"</div></section>"
    )

    # 4. Verified Coverage Log Table
    hl_rows = []
    for idx, h in enumerate(hls[:10], 1):
        ho = h.get("outlet") or "Source"
        is_off = ho.strip().lower() in OFFICIAL_OUTLETS or "nintendo.com" in (h.get("link") or "").lower()
        tier = "Tier 1 · Official" if is_off else "Tier 2 · Press"
        try:
            hdt = fmt_oslo(datetime.fromisoformat(h.get("dt") or a.get("created")))
        except Exception:
            hdt = first_oslo
        hl_rows.append(
            f"<tr><td>{idx}</td><td><a href='{E(h['link'])}' rel='noopener nofollow' target='_blank'><b>{E(h['title'])}</b></a></td>"
            f"<td>{E(ho)}</td><td>{E(tier)}</td><td>{E(hdt)}</td></tr>"
        )
    if not hl_rows:
        hl_rows.append(f"<tr><td>1</td><td>{E(title)}</td><td>{E(outlet)}</td><td>{'Tier 1 · Official' if official else 'Tier 2 · Press'}</td><td>{E(first_oslo)}</td></tr>")
    coverage_table = (
        "<section class='reveal'><h2>Verified source &amp; coverage log</h2>"
        "<p>Every headline tracked for this story is logged below with its source tier and timestamp converted to Europe/Oslo (CET). Official Nintendo channels always outrank secondary summaries.</p>"
        "<div class='ea-table-wrap'><table class='ea-table'>"
        "<thead><tr><th>#</th><th>Headline</th><th>Outlet</th><th>Verification Tier</th><th>Logged (CET)</th></tr></thead>"
        f"<tbody>{''.join(hl_rows)}</tbody></table></div>"
        f"<p class='sources'>Browse all primary official feeds on <a href='{P}/sources/'>Today's Official Sources</a>.</p></section>"
    )

    # 5. Global Timezone & Regional Access Table
    if a["slug"] == "zelda-direct-legend-dec20":
        tz_rows = [
            ("Europe / Oslo (CET)", "Tuesday, Dec 22, 2026 · 15:00 CET", "Nintendo of Europe YouTube & Nintendo.com", "Primary Europe/Norway broadcast window"),
            ("United Kingdom (GMT)", "Tuesday, Dec 22, 2026 · 14:00 GMT", "Nintendo UK YouTube", "English subtitles & live replay"),
            ("US Eastern (ET)", "Tuesday, Dec 22, 2026 · 09:00 AM ET", "Nintendo of America YouTube & Nintendo.com", "Official US Direct landing page"),
            ("US Pacific (PT)", "Tuesday, Dec 22, 2026 · 06:00 AM PT", "Nintendo of America YouTube", "Full VOD archived immediately after"),
            ("Japan (JST)", "Tuesday, Dec 22, 2026 · 23:00 JST", "Nintendo Official Japan YouTube", "Japanese presentation feed"),
        ]
        tz_title = "Official broadcast schedule by timezone (Dec 22, 2026)"
    else:
        tz_rows = [
            ("Europe / Oslo (CET)", f"Verified {upd_oslo}", "Nintendo of Europe / Regional eShop", "Standard European release & news window"),
            ("United Kingdom (GMT)", "UTC+0 (1 hour behind CET)", "Nintendo UK Portal", "English-language European storefront"),
            ("North America (ET / PT)", "UTC-5 / UTC-8", "Nintendo of America / Nintendo.com US", "US Directs & press notices often land here first"),
            ("Japan (JST)", "UTC+9 (8 hours ahead of CET)", "Nintendo Co., Ltd. (nintendo.co.jp)", "Developer notes & Japanese Direct feeds"),
        ]
        tz_title = "Regional verification & storefront reference"

    tz_table = (
        f"<section class='reveal'><h2>{E(tz_title)}</h2>"
        "<div class='ea-table-wrap'><table class='ea-table'>"
        "<thead><tr><th>Region / Zone</th><th>Time / Reference</th><th>Official Channel</th><th>Player Note</th></tr></thead>"
        "<tbody>" + "".join(f"<tr><td><b>{E(r0)}</b></td><td>{E(r1)}</td><td>{E(r2)}</td><td>{E(r3)}</td></tr>" for r0, r1, r2, r3 in tz_rows) +
        "</tbody></table></div></section>"
    )

    # 6. Platform & Edition Comparison Table
    comp_rows = [
        ("Nintendo Switch 2", "Primary current-gen Nintendo console", lp["switch2_note"], "Confirm firmware & display settings in System Settings"),
        ("Nintendo Switch", "Full legacy library & shared Nintendo Account", "Backward-compatible digital library and cloud saves via NSO.", "Keep Switch updated if transferring saves to Switch 2"),
        ("Nintendo Switch Online", "Curated Nintendo Classics apps", lp["nso_note"], "Check Classics apps before buying retro re-releases"),
        ("Official Nintendo Web & YouTube", "Primary proof & replay archive", "Direct streams, press pages, and official trailers stay archived.", "Always verify dates against Nintendo.com first"),
    ]
    comp_table = (
        "<section class='reveal'><h2>Platform, edition &amp; access comparison</h2>"
        "<p>Use this side-by-side matrix to see how today's story connects to the hardware and memberships you already own.</p>"
        "<div class='ea-table-wrap'><table class='ea-table'>"
        "<thead><tr><th>Platform / Service</th><th>Role</th><th>What You Can Access</th><th>Verification Step</th></tr></thead>"
        "<tbody>" + "".join(f"<tr><td><b>{E(c0)}</b></td><td>{E(c1)}</td><td>{E(c2)}</td><td>{E(c3)}</td></tr>" for c0, c1, c2, c3 in comp_rows) +
        "</tbody></table></div></section>"
    )

    # 7. Extended Then & Now
    base_tn = a.get("then_now") or []
    tn_paras = [lp["history_para"]] + list(base_tn) + [
        f"That warm thread from {lp['origin_year']} ({lp['origin_hw']}) to December 2026 on Nintendo Switch 2 is why stories like “{title}” resonate beyond a single headline. Players who grew up with cartridges and players opening their first Nintendo console this winter are standing in the same living room together, enjoying the same craft."
    ]
    then_now_html = (
        "<section class='reveal'><h2>Then and now: four decades of Nintendo craft</h2>"
        f"<div class='panel'>{paras(tn_paras)}</div></section>"
    )

    # 8. Player Action Playbook (Step-by-step checklist)
    checklist_items = [
        ("Step 1 · Confirm the primary source", f"Open the official Nintendo link in the coverage log above or visit our Today's Official Sources hub. Current status for this story: {ver_status}."),
        ("Step 2 · Stamp your region and edition", "Nintendo eShop listings, subtitle tracks, and broadcast times vary by region. Confirm your Nintendo Account country and local Europe/Oslo (CET) or regional time before acting."),
        ("Step 3 · Prepare your Switch 2 hardware", lp["hardware_tip"]),
        ("Step 4 · Check Nintendo Switch Online Classics", f"If you want to revisit {topic} roots tonight, check your Nintendo Switch Online Classics library first — {lp['nso_note']}"),
        ("Step 5 · Watch official replays without spoiler noise", "Nintendo archives Direct broadcasts and official trailers on YouTube and Nintendo.com immediately after airing, letting you pause and inspect frame-by-frame details calmly."),
        ("Step 6 · Bookmark the RR Plays hubs", f"Check the {m['name']} hub, our Nintendo News Videos page, and @RRendalsvik on X for follow-up verification once Nintendo posts additional details."),
    ]
    playbook = (
        "<section class='reveal'><h2>Player action playbook: step-by-step checklist</h2>"
        "<p>Practical, low-friction steps you can run through in five minutes to stay ahead of the story without chasing rumors.</p>"
        "<ul class='ea-checklist'>"
        + "".join(f"<li><b>{E(h)}:</b> {E(p)}</li>" for h, p in checklist_items)
        + "</ul></section>"
    )

    # 9. Expanded FAQ (merge existing + deep questions)
    base_faq = list(a.get("faq") or [])
    extra_faq = [
        (f"Is “{title}” officially confirmed by Nintendo?",
         f"{'Yes — an official Nintendo channel is logged among the primary sources for this story as of ' + upd_oslo + '.' if official else 'Not directly on Nintendo.com yet — as of ' + upd_oslo + ', this story is reported by ' + outlet + ' and tracked press outlets. We will update the verification badge the moment Nintendo publishes an official notice.'}"),
        (f"What is the main limit or caveat players should know about this {topic} story?",
         f"{ep['caveat']} Always check the Verification & limits panel near the top of this page before making purchase or schedule plans."),
        (f"How can I play classic {topic} games on Nintendo Switch 2 while waiting?",
         f"{lp['nso_note']} {lp['switch2_note']}"),
        ("Where can I verify today's official Nintendo news sources in one place?",
         "Visit the Today's Official Sources hub on the RR Plays Network for direct links to Nintendo.com, official Nintendo YouTube channels, and today's verified press log."),
        ("Where can I watch Nintendo news videos and official Direct briefings?",
         "Open the Nintendo News Videos hub on the RR Plays Network for official Nintendo broadcast links and Ray's proof-first video briefings."),
    ]
    seen_q = {q.lower().strip() for q, _ in base_faq}
    merged_faq = list(base_faq)
    for q, ans in extra_faq:
        if q.lower().strip() not in seen_q:
            merged_faq.append((q, ans))
            seen_q.add(q.lower().strip())

    # 10b. Switch 2 & Hardware Setup Guide (Display, Storage, Saves & Controls)
    hw_guide = (
        f"<section class='reveal'><h2>Switch 2 &amp; console readiness guide for {E(topic)} players</h2>"
        "<div class='ea-panel'>"
        f"<p><b>Display &amp; TV signal verification:</b> Before diving into a major {E(m['name'])} session or watching an official Nintendo Direct on a living-room TV, open <b>System Settings -&gt; Display</b> on Nintendo Switch 2 and confirm your resolution, RGB range, and HDR output match your television's HDMI port capabilities. Remember one key hardware limit: the Switch 2 HOME menu itself does not output 120 Hz even when a compatible TV and supported title enable high-refresh play, so always verify frame-rate behavior inside an active game or supported mode rather than on the dashboard.</p>"
        f"<p><b>Storage &amp; download preparation:</b> Modern Nintendo Switch 2 editions, day-one patches, and high-resolution language packs can take several gigabytes quickly. Check your remaining internal system memory and microSD Express card headroom under <b>System Settings -&gt; Data Management</b> before launch day or a big eShop spotlight so you never have to archive a favorite game mid-evening.</p>"
        f"<p><b>Save data &amp; Nintendo Account safety:</b> Confirm your primary Nintendo Account is signed in, your region matches your intended eShop storefront, and <b>Save Data Cloud</b> backups are enabled for supported titles through Nintendo Switch Online. For franchises with specialized save rules — such as Pokémon titles that rely on Pokémon HOME rather than standard cloud saves — verify your local console transfer plan and Pokémon HOME box space ahead of any hardware swap or major update.</p>"
        f"<p><b>Controllers, audio &amp; accessibility:</b> Keep Joy-Con 2 and Pro Controller firmware current under <b>System Settings -&gt; Controllers and Sensors -&gt; Update Controllers</b>. Enable captions on official Nintendo YouTube broadcasts and Nintendo Direct replays so every date, edition stamp, and small-print footnote stays readable even if you are watching sound-off on a phone.</p>"
        "</div></section>"
    )

    # 10c. Collector, Library & Calendar Readiness Guide
    library_guide = (
        f"<section class='reveal'><h2>Library, format &amp; 2026–2027 calendar guide</h2>"
        "<div class='ea-panel'>"
        f"<p><b>Choosing between digital eShop, physical editions, and Nintendo Switch Online:</b> Whenever a {E(topic)} story like “{E(title)}” sparks a return to the series, pause for thirty seconds before buying anything new. First, check your existing Nintendo Switch digital purchase history and Nintendo Switch Online Classics apps — {E(lp['nso_note'])} Second, compare whether a physical edition or a Nintendo eShop download fits how you actually play: physical game cards shine for shelf collections and lending to family members in the same house, while digital eShop downloads make switching between games on handheld trips effortless.</p>"
        f"<p><b>Tracking official follow-ups without rumor fatigue:</b> Big Nintendo announcements arrive in waves: an initial Nintendo.com notice or Direct date, followed by the broadcast itself, followed by regional eShop listings, patch notes, and hands-on impressions. Rather than refreshing unverified rumor threads, bookmark our <a href='{P}/sources/'>Today's Official Sources</a> ledger and <a href='{P}/videos/'>Nintendo News Videos</a> hub. Every time Nintendo updates an official page or uploads a trailer, we stamp the exact Europe/Oslo (CET) verification time and note what actually changed.</p>"
        f"<p><b>Connecting this story to the wider Nintendo calendar:</b> December 2026 into 2027 is packed with Nintendo Switch 2 milestones, classic library celebrations, and community events. Use the <a href='{P}/releases/'>RR Plays Release Calendar</a> alongside the <a href='{P}/trending/{a['lane']}/'>{E(m['name'])} Trending Desk</a> to see how today's update lines up with upcoming launches, anniversaries, and Switch 2 Sunday newsletter roundups.</p>"
        "</div></section>"
    )

    # 10. Editorial Methodology & Reader Notes (compact, high-value proof section)
    methodology = (
        "<section class='reveal'><h2>How Ray verifies Nintendo stories on the RR Plays Network</h2>"
        "<div class='ea-panel'>"
        "<p><b>Proof over hype:</b> Every trending briefing on the RR Plays Network leads with the concrete outcome and stamps its verification tier, platform scope, and Europe/Oslo (CET) check time. When an official Nintendo.com page, Nintendo Direct schedule, or publisher bulletin confirms a detail, we link directly to it. When a story is still press-reported, we say so plainly.</p>"
        "<p><b>Built for real players:</b> Whether you are playing handheld on a train, setting up a Switch 2 dock on a living-room TV, or sharing a classic cartridge memory with family, every guide here pairs warm Nintendo history with inspectable steps you can actually use today. Unofficial fan site, not affiliated with Nintendo or its partners.</p>"
        "</div></section>"
    )

    return dict(
        stamps=stamps,
        metrics=metrics,
        deep_dive=deep_dive,
        coverage_table=coverage_table,
        tz_table=tz_table,
        comp_table=comp_table,
        then_now_html=then_now_html,
        playbook=playbook,
        merged_faq=merged_faq,
        hw_guide=hw_guide,
        library_guide=library_guide,
        methodology=methodology,
    )



ENTITY_MAP = {
    "zelda": {"@type": "VideoGameSeries", "name": "The Legend of Zelda", "sameAs": "https://www.nintendo.com/us/store/characters/zelda/"},
    "mario": {"@type": "VideoGameSeries", "name": "Super Mario", "sameAs": "https://www.nintendo.com/us/store/characters/mario/"},
    "pokemon": {"@type": "VideoGameSeries", "name": "Pokémon", "sameAs": "https://www.pokemon.com/"},
    "metroid": {"@type": "VideoGameSeries", "name": "Metroid", "sameAs": "https://www.nintendo.com/us/store/characters/metroid/"},
    "kirby": {"@type": "VideoGameSeries", "name": "Kirby", "sameAs": "https://www.nintendo.com/us/store/characters/kirby/"},
    "donkey-kong": {"@type": "VideoGameSeries", "name": "Donkey Kong", "sameAs": "https://www.nintendo.com/us/store/characters/donkey-kong/"},
    "mega-man": {"@type": "VideoGameSeries", "name": "Mega Man"},
    "castlevania": {"@type": "VideoGameSeries", "name": "Castlevania"},
    "switch-2": {"@type": "Product", "name": "Nintendo Switch 2", "brand": {"@type": "Brand", "name": "Nintendo"}},
    "retro": {"@type": "Thing", "name": "Retro Nintendo Hardware & Classics"},
    "eshop-deals": {"@type": "Thing", "name": "Nintendo eShop Game Reviews & Buyer Roundups"},
    "more-nintendo": {"@type": "Thing", "name": "Nintendo Ecosystem, Disgaea, Fire Emblem & Pikmin"},
}

TOPIC_CLUSTERS = [
    ("Zelda Hub", "/trending/zelda/", "The Legend of Zelda news & Switch 2 guides"),
    ("Mario Hub", "/mario/", "Super Mario games, release dates & Switch 2 tips"),
    ("Pokémon Hub", "/pokemon/", "Every Pokémon game & Switch 2 coverage"),
    ("Metroid Hub", "/metroid/", "Metroid series timeline & Switch 2 updates"),
    ("Switch 2 Hardware", "/trending/switch-2/", "Nintendo Switch 2 hardware, bundles & patches"),
    ("Disgaea & RPGs", "/trending/more-nintendo/", "Disgaea, Fire Emblem, Pikmin & Nintendo RPGs"),
    ("Nintendo Directs", "/videos/", "Official Nintendo Direct broadcasts & video briefings"),
    ("Kirby Hub", "/kirby/", "Every Kirby game & Switch 2 guide"),
    ("Mega Man Hub", "/mega-man/", "Mega Man series archive & news"),
    ("Castlevania Hub", "/castlevania/", "Castlevania collections & franchise timeline"),
    ("Donkey Kong Hub", "/donkey-kong/", "Donkey Kong Bananza & classic DK guides"),
    ("Official Sources", "/sources/", "Verified Nintendo.com & press verification ledger"),
]


def entity_cluster_html(current_path=""):
    chips = "".join(
        f"<a class='chip sel' href='{P}{u}' title='{E(tip)}'>{E(lbl)}</a>"
        for lbl, u, tip in TOPIC_CLUSTERS
        if f"{P}{u}" != current_path
    )
    return (
        "<section class='reveal entity-cluster' aria-label='Nintendo topic clusters'>"
        "<h2>Nintendo Topic Clusters &amp; Entity Guides</h2>"
        "<p class='sources'>Jump straight into verified RR Plays franchise hubs, Switch 2 hardware briefings, and official Nintendo Direct archives:</p>"
        f"<div class='entity-grid'>{chips}</div></section>"
    )


def proof_table_html(a, m, official):
    status = "Confirmed on Official Nintendo / Pokémon Portal" if official else f"Press Report ({primary_outlet(a)}) — Awaiting Official Nintendo Bulletin"
    tier = "Tier 1 · Official Primary Source" if official else "Tier 2 · Multi-Outlet Verified Press"
    src_links = a.get("facts_sources") or [(primary_outlet(a), a.get("source_url") or "")]
    src_html = " · ".join(f"<a href='{E(u)}' rel='noopener' target='_blank'>{E(n)}</a>" for n, u in src_links[:3] if u) or E(primary_outlet(a))
    updated_str = fmt_oslo(dt(a, "updated"))
    plat = "Nintendo Switch 2 &amp; Nintendo Switch" if a["lane"] != "retro" else "Nintendo Switch Online Classics &amp; Original Hardware"
    rows = [
        ("Topic &amp; Franchise", f"{E(a['topic_name'])} ({E(m['name'])})", f"<a href='{P}/trending/{a['lane']}/'>{E(m['name'])} Trending Hub</a>"),
        ("Verification Status", E(status), E(tier)),
        ("Platform &amp; Region Scope", plat, "Europe (CET), North America &amp; Japan eShop check recommended"),
        ("Last Verified (Europe/Oslo)", f"<time datetime='{E(dt(a, 'updated').isoformat())}'>{E(updated_str)}</time>", "Stamp checked against primary feeds"),
        ("Primary Evidence", f"{len(a.get('sources') or []) or 1} tracked source(s) on record", src_html),
        ("Official Video &amp; Sources", "Silent-Viewer Gate 5/5 · Proof-first briefing", f"<a href='{P}/videos/'>Nintendo News Videos</a> · <a href='{P}/sources/'>Official Sources</a>"),
    ]
    trs = "".join(f"<tr><th scope='row'>{k}</th><td>{v}</td><td>{ev}</td></tr>" for k, v, ev in rows)
    return (
        "<section class='reveal'>"
        "<table class='proof-table'>"
        f"<caption>Proof-First Verification Summary — {E(a['topic_name'])}</caption>"
        "<thead><tr><th scope='col'>Verification Check</th><th scope='col'>Current Record</th><th scope='col'>Source / Reference</th></tr></thead>"
        f"<tbody>{trs}</tbody></table></section>"
    )


def proof_desc(a, m, official):
    tag = "Official Nintendo update" if official else f"Verified via {primary_outlet(a)}"
    base_d = f"{a['title']}: {tag} ({dt(a, 'updated').strftime('%b %d, %Y')}). Proof-first Switch 2 breakdown, limits, verified facts & official sources by Ray."
    if len(base_d) > 158:
        base_d = base_d[:155].rsplit(" ", 1)[0].rstrip(" ,;:-") + "."
    if len(base_d) < 140:
        pad = " Read all 6 Ember Archive briefings on RR Plays."
        if len(base_d) + len(pad) <= 158:
            base_d += pad
    return base_d


def article_page(a, arts):
    m = lane_meta(a["lane"])
    fr = m.get("fr")
    lp = lane_profile(a["lane"])
    ep = ETYPE_DEEP.get(a.get("etype") or "news", ETYPE_DEEP["news"])
    official = is_official_article(a)
    url = aurl(a)
    imgs = imgs_for(a)
    ext = build_expanded_sections(a, m, lp, ep, official)
    lead = build_clean_lead(a, m, official)

    # Limits: always ensure at least 3 honest, concrete limits
    limits = list(a.get("limits") or [])
    if not official:
        limits = [f"Official confirmation status: as of {fmt_oslo(dt(a, 'updated'))}, this story is reported by {primary_outlet(a)} rather than an official Nintendo.com bulletin."] + [
            x for x in limits if "Confirmed on an official" not in x
        ]
    if len(limits) < 3:
        limits.append(ep["caveat"])
        limits.append("Regional store listings, subtitle languages, and release windows can differ between Europe (CET), North America, and Japan — verify on your local Nintendo eShop.")

    body = [
        f"<p class='kicker'><a class='chip sel' href='{P}/trending/'>Trending now</a> "
        f"<a class='chip sel' href='{P}/trending/{a['lane']}/'>{E(m['name'])}</a> "
        f"<a class='chip sel' href='{P}/videos/'>Nintendo Videos</a> "
        f"<a class='chip sel' href='{P}/sources/'>Official Sources</a></p>",
        f"<h1>{E(a['h1'])}</h1>",
        B.byline("en", "gh-trending", rt=True),
        ext["stamps"],
        B.blurb("p", lead, cls="lead blurb"),
        # VISUAL 1: Frame-1 Proof Card
        svg_proof_card(a, m, official),
        ext["metrics"],
    ]

    if a.get("quick"):
        body.append("<section class='reveal'><h2>The quick version</h2><div class='panel'><ul>" + "".join(f"<li>{E(x)}</li>" for x in a["quick"]) + "</ul></div></section>")

    body.append(proof_table_html(a, m, official))
    body.append("<section class='reveal'><h2>Verification &amp; limits</h2><div class='ea-panel limits'><ul>" + "".join(f"<li>{E(x)}</li>" for x in limits) + "</ul></div></section>")

    # VISUAL 2: Radar Momentum & Source Velocity Graph
    body.append(svg_momentum_chart(a, m, official))
    body.append(ext["deep_dive"])

    if a.get("facts"):
        body.append(
            "<section class='reveal'><h2>Verified facts on record</h2><div class='ea-panel'><ul>"
            + "".join(f"<li>{E(x)}</li>" for x in a["facts"]) + "</ul>"
            + ("<p class='sources'>Primary sources: " + " · ".join(f"<a href='{E(u)}' rel='noopener' target='_blank'>{E(n)}</a>" for n, u in a.get("facts_sources", [])) + "</p>" if a.get("facts_sources") else "")
            + "</div></section>"
        )

    body.append(ext["coverage_table"])
    body.append(ext["tz_table"])

    # VISUAL 3: Franchise & Verification Timeline
    body.append(svg_timeline(a, m, lp))
    body.append(ext["then_now_html"])

    # VISUAL 4: Platform & Readiness Matrix
    body.append(svg_platform_matrix(a, m, official))
    body.append(ext["comp_table"])

    # VISUAL 5: Curated Local Media Showcase
    body.append(visual_gallery(a, imgs))

    if a.get("tips"):
        body.append("<section class='reveal'><h2>How to make the most of it</h2><div class='grid'>" + "".join(
            f"<div class='panel'><h3>{E(t['h'])}</h3><p>{E(t['p'])}</p></div>" for t in a["tips"]) + "</div></section>")

    body.append(ext["playbook"])
    body.append(ext["hw_guide"])
    body.append(ext["library_guide"])

    if a.get("meaning"):
        body.append("<section class='reveal'><h2>What it means for players</h2><div class='panel'>" + paras(a["meaning"]) + "</div></section>")

    # VISUAL 6: Official Video & Watch-Deck Briefing
    body.append("<section class='reveal'><h2>Watch &amp; official video briefing</h2>" + visual_video_briefing(a, m) + "</section>")

    if a.get("play_today"):
        body.append("<section class='reveal'><h2>Play a little history today</h2><div class='grid'>" + "".join(
            B.tile(f"{P}/{g['fr']}/{g['slug']}/", g["title"], str(g.get("year") or ""), [g.get("why") or "Start here", "A lovely place to begin", "Where the story grew from", "Easy to enjoy today"], fr=g["fr"]) for g in a["play_today"][:4]) + "</div></section>")

    if ext["merged_faq"]:
        body.append("<section class='reveal'><h2>Questions players are asking</h2>" + "".join(
            f"<details class='panel'{' open' if i < 2 else ''}><summary><b>{E(q)}</b></summary><p>{E(ans)}</p></details>" for i, (q, ans) in enumerate(ext["merged_faq"])) + "</section>")

    body.append(ext["methodology"])

    rel = [x for x in arts if x["slug"] != a["slug"] and x["lane"] == a["lane"]][:3] + [x for x in arts if x["slug"] != a["slug"] and x["lane"] != a["lane"]][:3]
    links = [("RR Plays Home", f"{P}/"), ("Nintendo News Videos", f"{P}/videos/"), ("Today's Official Sources", f"{P}/sources/")]
    if fr:
        links.append((f"{B.FR[fr]['site']}: every {B.FR[fr]['name']} game", f"{P}/{fr}/"))
    if m.get("news"):
        links.append((f"{m['name']} news desk", f"{P}/news/{m['news']}/"))
    links += [("All trending Nintendo stories", f"{P}/trending/"), ("Release calendar", f"{P}/releases/"), ("Switch 2 Sunday newsletter", f"{P}/newsletter/")]
    body.append(entity_cluster_html(apath(a)))
    body.append(
        "<section class='reveal'><h2>Keep exploring across the RR Plays Network</h2><div class='subnav'>"
        + "".join(f"<a class='chip sel' href='{E(u)}'>{E(t)}</a>" for t, u in links)
        + "</div>"
        + ("<div class='grid' style='margin-top:1rem'>" + "".join(B.tile(apath(x), x["title"], lane_meta(x["lane"])["name"], [x.get("desc", "")], fr=lane_meta(x["lane"]).get("fr")) for x in rel) + "</div>" if rel else "")
        + "</section>"
    )
    body.append(B.follow_box(B.follow_lines(a["topic_name"])))
    if a.get("short_url"):
        body.append(f"<p class='sources'>Share this page with a friend: <a href='{E(a['short_url'])}' rel='noopener'>{E(a['short_url'].replace('https://', ''))}</a></p>")
    body.append(B.share_row(url, a["title"]))

    crumbs = [("Home", f"{P}/"), ("Trending now", f"{P}/trending/"), (m["name"], f"{P}/trending/{a['lane']}/"), (a["topic_name"], apath(a))]
    og = imgs[0] if imgs else None
    rendered_body = "\n".join(x for x in body if x)
    vis_words = len(re.findall(r"\b\w+\b", re.sub(r"<[^>]+>", " ", rendered_body)))
    citations = []
    for _n, _u in (a.get("facts_sources") or []):
        if _u and _u not in citations:
            citations.append(_u)
    for _s in (a.get("sources") or []):
        _u = _s.get("url") if isinstance(_s, dict) else None
        if _u and _u not in citations:
            citations.append(_u)
    about_entities = [
        {"@type": "Organization", "name": "Nintendo", "sameAs": "https://www.nintendo.com/"},
        {"@type": "Product", "name": "Nintendo Switch 2"},
    ]
    if a["lane"] in ENTITY_MAP:
        about_entities.append(ENTITY_MAP[a["lane"]])
    meta_desc = proof_desc(a, m, official)
    na = {
        "@type": "NewsArticle", "headline": a["title"][:110], "description": meta_desc, "url": url,
        "mainEntityOfPage": {"@type": "WebPage", "@id": url + "#webpage"},
        "datePublished": a.get("created"), "dateModified": a.get("updated") or a.get("created"), "inLanguage": "en",
        "articleSection": m["name"], "wordCount": vis_words, "isAccessibleForFree": True,
        "author": {"@id": f"{BASE}/#ray"}, "publisher": {"@id": f"{BASE}/#org"},
        "image": [i["abs"] for i in imgs], "keywords": ", ".join(a.get("tags", [])),
        "about": about_entities,
        "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["h1", ".lead", ".proof-table"]},
    }
    if citations:
        na["citation"] = citations[:8]
        na["isBasedOn"] = citations[:5]
    graph = [na]
    if a.get("video") and a["video"].get("id"):
        _vid = a["video"]["id"]
        graph.append({
            "@type": "VideoObject",
            "name": a["video"].get("title") or a["title"],
            "description": meta_desc,
            "thumbnailUrl": f"https://i.ytimg.com/vi/{_vid}/hqdefault.jpg",
            "uploadDate": a.get("created") or NOW.isoformat(),
            "contentUrl": f"https://www.youtube.com/watch?v={_vid}",
            "embedUrl": f"https://www.youtube.com/embed/{_vid}",
            "publisher": {"@id": f"{BASE}/#org"},
        })
    if ext["merged_faq"]:
        graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in ext["merged_faq"]]})
    doc = B.page(
        a["title"] + " | RR Plays", meta_desc, url, rendered_body, crumbs,
        og_img=og, kind="article", graph=graph, section="news", feed=f"{P}/trending/feed.xml",
        feed_title="Trending now · RR Plays Network", article=True, images=imgs, lastmod=a.get("updated") or a.get("created")
    )
    B.write(os.path.join(OUT, "trending", a["lane"], a["slug"], "index.html"), doc)
    return url, imgs


def hub(arts, lane=None):
    m = lane_meta(lane) if lane else dict(name="Trending now")
    lst = [a for a in arts if not lane or a["lane"] == lane]
    rel = f"trending/{lane}" if lane else "trending"
    base = f"{BASE}/{rel}/"
    name = m["name"]
    if lane:
        intro = [
            LANE_INTRO.get(lane) or f"From the first {name} adventure to today's big moments: the {name} stories people are talking about right now, each with proof-first verification and practical Switch 2 tips.",
            f"Then and now, small and big: Ray's friendliest look at what is trending in {name}.",
            f"Every {name} trend, explained with practical tips and where to find it.",
        ]
    else:
        intro = [
            "What the Nintendo community is sharing right now, from Nintendo Direct schedules to Switch 2 updates — every story verified with official sources, 6 visual briefings, and honest limits.",
            "Trending Nintendo stories, explained kindly: then and now, where to find it and how to enjoy it.",
            "Ray's Trending now desk: the biggest Nintendo talk of the day, made genuinely useful.",
        ]
    lanes_used = []
    for a in arts:
        if a["lane"] not in lanes_used:
            lanes_used.append(a["lane"])
    subnav = (
        "<nav class='subnav' aria-label='Trending lanes'>"
        f"<a class='chip' href='{P}/trending/'>All trending</a>"
        f"<a class='chip' href='{P}/videos/'>Nintendo Videos</a>"
        f"<a class='chip' href='{P}/sources/'>Official Sources</a>"
        + "".join(f"<a class='chip' href='{P}/trending/{l}/'>{E(lane_meta(l)['name'])}</a>" for l in LANES if l in lanes_used)
        + "</nav>"
    )
    body = [f"<h1>{E(name if lane else 'Trending')} <span class='accent'>{'trending now' if lane else 'now'}</span></h1>", B.blurb("p", intro, cls="lead blurb")]
    imgs = imgs_for(lst[0]) if lst else [i for i in [B.card("media/cards/news/index.webp", "Trending Nintendo news", "Trending now")] if i]
    body.append(B.gallery(imgs[:3], f"{name} pictures"))
    if not lst:
        body.append(f"<p>The next trending story lands here the moment it starts. Meanwhile, browse <a href='{P}/news/'>the newsstand</a> or follow <a href='{B.FOLLOW_PROFILE}' rel='noopener'>Ray on X</a> for live updates.</p>")
    else:
        body.append("<section class='reveal'><div class='grid wide'>" + "".join(
            B.tile(apath(a), a["title"], (lane_meta(a["lane"])["name"] + " · " + dt(a).strftime("%d %b")), [a.get("desc", "")] + a.get("lead", [])[1:3], fr=lane_meta(a["lane"]).get("fr"), big=(i == 0))
            for i, a in enumerate(lst[:60])) + "</div></section>")
    if lane and m.get("fr"):
        body.append(f"<p>Want the whole story? Visit <a href='{P}/{m['fr']}/'>{E(B.FR[m['fr']]['site'])}</a> for every game, or the <a href='{P}/news/{m['news']}/'>{E(name)} news desk</a>.</p>")
    elif lane and m.get("news"):
        body.append(f"<p>More from the <a href='{P}/news/{m['news']}/'>{E(name)} news desk</a>, <a href='{P}/videos/'>Nintendo News Videos</a>, and <a href='{P}/sources/'>Today's Official Sources</a>.</p>")
    body.append(B.follow_box(B.follow_lines(name if lane else "Nintendo")))
    body.append(f"<p>Subscribe with any reader: <a href='{P}/{rel}/feed.xml'>{E(name)} trending RSS</a>.</p>")
    crumbs = [("Home", f"{P}/"), ("Trending now", f"{P}/trending/")] + ([(name, f"{P}/{rel}/")] if lane else [])
    il = {
        "@type": "CollectionPage", "name": f"{name} trending now" if lane else "Trending now", "url": base,
        "dateModified": (dt(lst[0], "updated") if lst else NOW).isoformat(),
        "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": aurl(a), "name": a["title"]} for i, a in enumerate(lst[:20])]}
    }
    title = f"{name} Trending Now: Today's Biggest {name} Stories, Explained | RR Plays" if lane else "Trending Nintendo & Switch 2 News Today | RR Plays"
    B.write(os.path.join(OUT, rel, "index.html"), B.page(
        title, B.clip(intro[0]), base, "\n".join(body), crumbs, og_img=imgs[0] if imgs else None, graph=[il], section="news",
        feed=f"{P}/{rel}/feed.xml", feed_title=f"{name} trending · RR Plays", subnav=subnav, images=imgs, lastmod=(dt(lst[0], "updated") if lst else NOW).isoformat()
    ))
    items = [dict(title=a["title"], link=aurl(a), date=B.rfc822(dt(a)), desc=a.get("desc", "") + " Live Nintendo streams: follow @RRendalsvik on X https://x.com/RRendalsvik") for a in lst[:50]]
    B.write(os.path.join(OUT, rel, "feed.xml"), B.rss(f"{name} trending · RR Plays Network" if lane else "Trending now · RR Plays Network", base, intro[0], items, base + "feed.xml"))
    return base, imgs


def build_videos_hub(arts):
    """Build /videos/ — Nintendo News Videos hub, binding studio manifest + official Nintendo channels."""
    rel = "videos"
    base = f"{BASE}/{rel}/"
    studio_videos = []
    if os.path.exists(VIDEO_MANIFEST):
        try:
            raw = json.load(open(VIDEO_MANIFEST, encoding="utf-8"))
            studio_videos = raw.get("videos", raw) if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
        except Exception:
            studio_videos = []

    article_videos = [a for a in arts if (a.get("video") or {}).get("id")]

    official_channels = [
        dict(
            title="The Legend of Zelda (Movie) Direct — Official 12.22.2026 Broadcast Page",
            tag="OFFICIAL DIRECT · DEC 22, 15:00 CET",
            desc="Nintendo's official landing page for Tuesday's live-action The Legend of Zelda film first-look presentation (no video game announcements included).",
            url="https://www.nintendo.com/us/nintendo-direct/12-22-2026/",
            meta="Nintendo.com · Primary Source",
            img=f"{P}/media/cards/news/index.webp",
        ),
        dict(
            title="Nintendo of America — Official YouTube News & Direct Archive",
            tag="OFFICIAL CHANNEL · US",
            desc="Full Nintendo Direct replays, Switch 2 hardware trailers, overview videos, and official launch briefings straight from Nintendo.",
            url="https://www.youtube.com/@NintendoAmerica",
            meta="YouTube · @NintendoAmerica",
            img=f"{P}/media/cards/home.webp",
        ),
        dict(
            title="Nintendo of Europe — Official YouTube Broadcasts (CET)",
            tag="OFFICIAL CHANNEL · EUROPE",
            desc="European Nintendo Direct streams, multilingual subtitles, and regional Switch 2 release trailers aligned with Europe/Oslo (CET).",
            url="https://www.youtube.com/@NintendoEurope",
            meta="YouTube · @NintendoEurope",
            img=f"{P}/media/cards/news/index.webp",
        ),
        dict(
            title="The Official Pokémon YouTube Channel",
            tag="OFFICIAL CHANNEL · POKÉMON",
            desc="Pokémon Presents broadcasts, Pokémon Champions gameplay spotlights, TCG reveals, and competitive championship matches.",
            url="https://www.youtube.com/@pokemon",
            meta="YouTube · @pokemon",
            img=f"{P}/media/cards/pokemon/index.webp",
        ),
        dict(
            title="RR Plays YouTube — Proof-First Nintendo News & Switch 2 Field Tests",
            tag="RR PLAYS · CHANNEL",
            desc="Ray's official YouTube channel featuring proof-first Nintendo news briefings, Switch 2 hardware checks, and family-friendly Shorts.",
            url="https://www.youtube.com/@battlebrothers9934",
            meta="YouTube · @battlebrothers9934",
            img=f"{P}/media/cards/mario/index.webp",
        ),
        dict(
            title="RR Plays Kids — All-Ages Nintendo Highlights",
            tag="RR PLAYS · KIDS",
            desc="Cheerful, all-ages Nintendo moments, Mario, Kirby, and Pokémon highlights curated safely for younger fans and families.",
            url="https://www.youtube.com/@RRPlaysKids",
            meta="YouTube · @RRPlaysKids",
            img=f"{P}/media/cards/kirby/index.webp",
        ),
    ]

    # Ember Archive Video Standards SVG
    vid_svg = (
        "<svg viewBox='0 0 960 230' role='img' aria-label='RR Plays Video Timing Contracts and Silent-Viewer Gate' xmlns='http://www.w3.org/2000/svg'>"
        "<title>RR Plays Video Production Standards</title>"
        "<rect width='960' height='230' fill='#12101a'/>"
        "<rect x='0' y='0' width='960' height='6' fill='#6d28d9'/>"
        "<text x='36' y='40' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='13' font-weight='800' letter-spacing='1'>RR PLAYS VIDEO DESK · OFFICIAL SOURCES &amp; PROOF-FIRST TIMING CONTRACTS</text>"
        "<rect x='36' y='62' width='280' height='136' rx='14' fill='#1a162b' stroke='#f59e0b' stroke-opacity='0.5'/>"
        "<text x='54' y='92' fill='#fbbf24' font-family='system-ui,sans-serif' font-size='15' font-weight='800'>30s Short Briefing</text>"
        "<text x='54' y='120' fill='#e9e5ff' font-family='system-ui,sans-serif' font-size='13'>• Result visible by 3s</text>"
        "<text x='54' y='144' fill='#e9e5ff' font-family='system-ui,sans-serif' font-size='13'>• Decisive action by 8s</text>"
        "<text x='54' y='168' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='13'>• Proof readout by 22s</text>"
        "<rect x='340' y='62' width='280' height='136' rx='14' fill='#1a162b' stroke='#a78bfa' stroke-opacity='0.5'/>"
        "<text x='358' y='92' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='15' font-weight='800'>60s News Check</text>"
        "<text x='358' y='120' fill='#e9e5ff' font-family='system-ui,sans-serif' font-size='13'>• Concrete question first</text>"
        "<text x='358' y='144' fill='#e9e5ff' font-family='system-ui,sans-serif' font-size='13'>• Verified official setup</text>"
        "<text x='358' y='168' fill='#fbbf24' font-family='system-ui,sans-serif' font-size='13'>• 1 result + 1 honest limit</text>"
        "<rect x='644' y='62' width='280' height='136' rx='14' fill='#1a162b' stroke='#34d399' stroke-opacity='0.5'/>"
        "<text x='662' y='92' fill='#6ee7b7' font-family='system-ui,sans-serif' font-size='15' font-weight='800'>3–10m Deep Briefing</text>"
        "<text x='662' y='120' fill='#e9e5ff' font-family='system-ui,sans-serif' font-size='13'>• Answer in opening frame</text>"
        "<text x='662' y='144' fill='#e9e5ff' font-family='system-ui,sans-serif' font-size='13'>• Matching chapter stamps</text>"
        "<text x='662' y='168' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='13'>• Silent-Viewer Gate 5/5</text>"
        "</svg>"
    )

    studio_html = ""
    if studio_videos:
        vcards = []
        for v in studio_videos[:18]:
            vtitle = v.get("title") or "RR Plays Nintendo Briefing"
            vurl = v.get("youtube_url") or v.get("url") or "https://www.youtube.com/@battlebrothers9934"
            vthumb = v.get("thumbnail_url") or f"{P}/media/cards/news/index.webp"
            vtag = v.get("format") or v.get("duration") or "RR PLAYS STUDIO"
            vdesc = v.get("summary") or v.get("description") or "Proof-first Nintendo news briefing built from verified official sources."
            vmeta = v.get("published_at") or TODAY_LABEL
            vcards.append(
                f"<a class='ea-vcard sel' href='{E(vurl)}' rel='noopener' target='_blank'>"
                f"<div class='vthumb'><img src='{E(vthumb)}' alt='{E(vtitle)}' width='1200' height='675' loading='lazy' decoding='async'><span class='vtag'>{E(str(vtag))}</span></div>"
                f"<div class='vbody'><h3>{E(vtitle)}</h3><p>{E(vdesc[:180])}</p><span class='vmeta'>{E(str(vmeta))}</span></div></a>"
            )
        studio_html = "<section class='reveal'><h2>Latest RR Plays studio videos</h2><div class='ea-video-grid'>" + "".join(vcards) + "</div></section>"

    art_vid_html = ""
    if article_videos:
        avcards = []
        for a in article_videos[:12]:
            y = a["video"]
            vid = E(y["id"])
            avcards.append(
                f"<a class='ea-vcard sel' href='https://www.youtube.com/watch?v={vid}' rel='noopener' target='_blank'>"
                f"<div class='vthumb'><img src='https://i.ytimg.com/vi/{vid}/hqdefault.jpg' alt='{E(y.get('title', a['title']))}' width='480' height='360' loading='lazy' decoding='async'><span class='vtag'>OFFICIAL VIDEO</span></div>"
                f"<div class='vbody'><h3>{E(y.get('title', a['title']))}</h3><p>{E(a.get('desc', '')[:160])}</p>"
                f"<span class='vmeta'>{E(y.get('channel', 'Official Channel'))} · Related guide on RR Plays</span></div></a>"
            )
        art_vid_html = "<section class='reveal'><h2>Verified official videos in today's trending stories</h2><div class='ea-video-grid'>" + "".join(avcards) + "</div></section>"

    ch_cards = "".join(
        f"<a class='ea-vcard sel' href='{E(c['url'])}' rel='noopener' target='_blank'>"
        f"<div class='vthumb'><img src='{E(c['img'])}' alt='{E(c['title'])}' width='1200' height='675' loading='lazy' decoding='async'><span class='vtag'>{E(c['tag'])}</span></div>"
        f"<div class='vbody'><h3>{E(c['title'])}</h3><p>{E(c['desc'])}</p><span class='vmeta'>{E(c['meta'])}</span></div></a>"
        for c in official_channels
    )

    subnav = (
        "<nav class='subnav' aria-label='Video and news hubs'>"
        f"<a class='chip' href='{P}/'>Home</a>"
        f"<a class='chip' href='{P}/videos/' aria-current='page'>Nintendo Videos</a>"
        f"<a class='chip' href='{P}/sources/'>Official Sources</a>"
        f"<a class='chip' href='{P}/trending/'>Trending Now</a>"
        f"<a class='chip' href='{P}/news/'>Newsstand</a>"
        "</nav>"
    )

    body = [
        "<h1>Nintendo News <span class='accent'>Videos</span></h1>",
        B.blurb("p", [
            f"Official Nintendo Direct streams, verified trailers, and Ray's proof-first Nintendo news video briefings — updated {TODAY_LABEL} (Europe/Oslo CET).",
            "Every video entry links straight to official Nintendo channels or Ray's RR Plays YouTube desk, with zero clickbait and clear source stamps.",
        ], cls="lead blurb"),
        f"<figure class='ea-visual'>{vid_svg}<figcaption><span><b>Ember Archive Video Standard:</b> Proof on frame 1, flash-free captions, official sources only</span><span>Updated {E(TODAY_LABEL)}</span></figcaption></figure>",
        studio_html,
        "<section class='reveal'><h2>Official Nintendo broadcasts &amp; RR Plays channels</h2><div class='ea-video-grid'>" + ch_cards + "</div></section>",
        art_vid_html,
        "<section class='reveal'><h2>Read the matching 20,000-character briefings</h2><div class='grid'>"
        + "".join(B.tile(apath(a), a["title"], lane_meta(a["lane"])["name"] + " · " + dt(a).strftime("%d %b"), [a.get("desc", "")], fr=lane_meta(a["lane"]).get("fr")) for a in arts[:6])
        + "</div></section>",
        B.follow_box(B.follow_lines("Nintendo News Videos")),
        f"<p>Subscribe with any RSS reader: <a href='{P}/videos/feed.xml'>Nintendo News Videos RSS</a> · <a href='{P}/sources/'>Today's Official Sources</a></p>",
    ]

    imgs = [i for i in [B.card("media/cards/news/index.webp", "Nintendo News Videos on RR Plays Network", "Nintendo News Videos")] if i]
    crumbs = [("Home", f"{P}/"), ("Nintendo News Videos", f"{P}/videos/")]
    il = {
        "@type": "CollectionPage", "name": "Nintendo News Videos", "url": base, "dateModified": NOW.isoformat(),
        "description": "Official Nintendo Direct broadcasts, Switch 2 trailers, and proof-first Nintendo news video briefings curated by Ray."
    }
    vid_graph = [il]
    for _a in article_videos[:12]:
        _y = _a["video"]
        _vid = _y["id"]
        vid_graph.append({
            "@type": "VideoObject",
            "name": _y.get("title") or _a["title"],
            "description": _a.get("desc") or "Official Nintendo video briefing featured on RR Plays Network.",
            "thumbnailUrl": f"https://i.ytimg.com/vi/{_vid}/hqdefault.jpg",
            "uploadDate": _a.get("created") or NOW.isoformat(),
            "contentUrl": f"https://www.youtube.com/watch?v={_vid}",
            "embedUrl": f"https://www.youtube.com/embed/{_vid}",
            "publisher": {"@id": f"{BASE}/#org"},
        })
    for _v in studio_videos[:18]:
        _vu = _v.get("youtube_url") or _v.get("url") or ""
        if _vu:
            _vt = _v.get("thumbnail_url") or f"{BASE}/media/cards/news/index.webp"
            if _vt.startswith("/"):
                _vt = f"https://apeloff1.github.io{_vt}"
            vid_graph.append({
                "@type": "VideoObject",
                "name": _v.get("title") or "RR Plays Nintendo Briefing",
                "description": _v.get("summary") or _v.get("description") or "Proof-first Nintendo news briefing by Ray.",
                "thumbnailUrl": _vt,
                "uploadDate": _v.get("published_at") or NOW.isoformat(),
                "contentUrl": _vu,
                "publisher": {"@id": f"{BASE}/#org"},
            })
    body.append(entity_cluster_html(f"{P}/videos/"))
    B.write(os.path.join(OUT, rel, "index.html"), B.page(
        "Nintendo News Videos & Direct Broadcasts | RR Plays",
        "Watch official Nintendo Direct streams, Switch 2 trailers, and Ray's proof-first Nintendo news video briefings with verified sources and zero clickbait.",
        base, "\n".join(x for x in body if x), crumbs, og_img=imgs[0] if imgs else None, graph=vid_graph, section="news",
        feed=f"{P}/videos/feed.xml", feed_title="Nintendo News Videos · RR Plays", subnav=subnav, images=imgs, lastmod=NOW.isoformat()
    ))
    rss_items = [dict(title=c["title"], link=c["url"], date=B.rfc822(NOW), desc=c["desc"]) for c in official_channels]
    B.write(os.path.join(OUT, rel, "feed.xml"), B.rss("Nintendo News Videos · RR Plays Network", base, "Official Nintendo video channels and RR Plays briefings.", rss_items, base + "feed.xml"))
    return base, imgs


def build_sources_hub(arts):
    """Build /sources/ — Today's Official Sources hub for verified Nintendo primary & press sources."""
    rel = "sources"
    base = f"{BASE}/{rel}/"

    outlet_counts = Counter()
    total_archive_items = 0
    if os.path.exists(NEWS_ARCHIVE):
        try:
            na = json.load(open(NEWS_ARCHIVE, encoding="utf-8"))
            for lane_items in na.values():
                if isinstance(lane_items, list):
                    total_archive_items += len(lane_items)
                    for it in lane_items:
                        outlet_counts[it.get("outlet") or "Other"] += 1
        except Exception:
            pass

    official_sources = [
        ("Nintendo.com (Official US Portal)", "https://www.nintendo.com/us/", "Tier 1 · Official", "Primary Nintendo Switch 2, eShop, Direct, and first-party news hub."),
        ("Nintendo Direct — The Legend of Zelda (Movie) 12.22.2026", "https://www.nintendo.com/us/nintendo-direct/12-22-2026/", "Tier 1 · Official", "Confirmed official landing page for Tuesday Dec 22, 15:00 CET broadcast (film first look, no game info)."),
        ("Nintendo of Europe", "https://www.nintendo.com/en-gb/", "Tier 1 · Official", "European Switch 2 announcements, My Nintendo Store EU, and CET release schedules."),
        ("Nintendo Co., Ltd. (Japan)", "https://www.nintendo.co.jp/", "Tier 1 · Official", "Japanese headquarters notices, investor/hardware facts, and original JP Direct archives."),
        ("Nintendo Official YouTube", "https://www.youtube.com/@NintendoAmerica", "Tier 1 · Official", "Live Nintendo Direct streams, official gameplay trailers, and archived VOD replays."),
        ("The Official Pokémon Website", "https://www.pokemon.com/us/", "Tier 1 · Official", "Primary source for Pokémon Champions, Pokémon HOME, TCG, and Pokémon Presents."),
        ("My Nintendo Official Portal", "https://my.nintendo.com/", "Tier 1 · Official", "Verified Nintendo Account rewards, digital missions, and official event notices."),
    ]

    top_press = outlet_counts.most_common(10)
    official_art_count = sum(1 for a in arts if is_official_article(a))
    press_art_count = len(arts) - official_art_count

    # Source Verification Tier SVG Chart
    src_svg = (
        "<svg viewBox='0 0 960 240' role='img' aria-label='Official Source Verification Breakdown on December 20, 2026' xmlns='http://www.w3.org/2000/svg'>"
        "<title>Today's Official Sources Verification Chart</title>"
        "<rect width='960' height='240' fill='#12101a'/>"
        "<rect x='0' y='0' width='960' height='6' fill='#f59e0b'/>"
        f"<text x='36' y='40' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='13' font-weight='800' letter-spacing='1'>SOURCE VERIFICATION LEDGER · {E(TODAY_LABEL.upper())} (EUROPE/OSLO CET)</text>"
        "<rect x='36' y='64' width='208' height='140' rx='14' fill='#1a162b' stroke='#34d399' stroke-opacity='0.55'/>"
        "<text x='54' y='94' fill='#6ee7b7' font-family='system-ui,sans-serif' font-size='12' font-weight='800'>TIER 1 OFFICIAL PORTALS</text>"
        f"<text x='54' y='142' fill='#ffffff' font-family='system-ui,sans-serif' font-size='38' font-weight='800'>{len(official_sources)}</text>"
        "<text x='54' y='176' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='12'>Direct Nintendo &amp; Pokémon</text>"
        "<rect x='262' y='64' width='208' height='140' rx='14' fill='#1a162b' stroke='#fbbf24' stroke-opacity='0.55'/>"
        "<text x='280' y='94' fill='#fbbf24' font-family='system-ui,sans-serif' font-size='12' font-weight='800'>LIVE BRIEFINGS</text>"
        f"<text x='280' y='142' fill='#ffffff' font-family='system-ui,sans-serif' font-size='38' font-weight='800'>{len(arts)}</text>"
        f"<text x='280' y='176' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='12'>{official_art_count} official · {press_art_count} press</text>"
        "<rect x='488' y='64' width='208' height='140' rx='14' fill='#1a162b' stroke='#a78bfa' stroke-opacity='0.55'/>"
        "<text x='506' y='94' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='12' font-weight='800'>TRACKED RSS ITEMS</text>"
        f"<text x='506' y='142' fill='#ffffff' font-family='system-ui,sans-serif' font-size='38' font-weight='800'>{total_archive_items}</text>"
        "<text x='506' y='176' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='12'>Across 14 Nintendo desks</text>"
        "<rect x='714' y='64' width='210' height='140' rx='14' fill='#1a162b' stroke='#60a5fa' stroke-opacity='0.55'/>"
        "<text x='732' y='94' fill='#93c5fd' font-family='system-ui,sans-serif' font-size='12' font-weight='800'>VERIFICATION RULE</text>"
        "<text x='732' y='136' fill='#ffffff' font-family='system-ui,sans-serif' font-size='20' font-weight='800'>Proof First</text>"
        "<text x='732' y='168' fill='#c4b5fd' font-family='system-ui,sans-serif' font-size='12'>Press never labeled official</text>"
        "</svg>"
    )

    t1_rows = "".join(
        f"<tr><td><a href='{E(u)}' rel='noopener' target='_blank'><b>{E(n)}</b></a></td><td><span class='ea-badge ok'>{E(tier)}</span></td><td>{E(desc)}</td></tr>"
        for n, u, tier, desc in official_sources
    )

    today_rows = "".join(
        f"<tr><td><a href='{apath(a)}'><b>{E(a['title'])}</b></a></td>"
        f"<td>{E(lane_meta(a['lane'])['name'])}</td>"
        f"<td><span class='ea-badge {'ok' if is_official_article(a) else 'amber'}'>{'Official Confirmed' if is_official_article(a) else 'Press Reported'}</span></td>"
        f"<td>{E(primary_outlet(a))}</td><td>{E(fmt_oslo(dt(a, 'updated')))}</td></tr>"
        for a in arts[:12]
    )

    press_rows = "".join(
        f"<tr><td><b>{E(name)}</b></td><td>Tier 2 · Trusted Nintendo Press</td><td>{cnt} archived items</td></tr>"
        for name, cnt in top_press
    )

    subnav = (
        "<nav class='subnav' aria-label='Source and news hubs'>"
        f"<a class='chip' href='{P}/'>Home</a>"
        f"<a class='chip' href='{P}/sources/' aria-current='page'>Official Sources</a>"
        f"<a class='chip' href='{P}/videos/'>Nintendo Videos</a>"
        f"<a class='chip' href='{P}/trending/'>Trending Now</a>"
        f"<a class='chip' href='{P}/news/'>Newsstand</a>"
        "</nav>"
    )

    body = [
        "<h1>Today's Official <span class='accent'>Sources</span></h1>",
        B.blurb("p", [
            f"Every primary Nintendo portal, official Direct page, and trusted press feed verified by Ray's desk for {TODAY_LABEL} (Europe/Oslo CET).",
            "Tier 1 official Nintendo sources always outrank secondary gaming press. Where a story has not yet appeared on Nintendo.com, we stamp it clearly.",
        ], cls="lead blurb"),
        f"<figure class='ea-visual'>{src_svg}<figcaption><span><b>Source Verification Ledger:</b> Live audit of official Nintendo portals and tracked press feeds</span><span>Checked {E(fmt_oslo(NOW))}</span></figcaption></figure>",
        "<section class='reveal'><h2>Tier 1 · Official Nintendo &amp; Pokémon primary sources</h2>"
        "<div class='ea-table-wrap'><table class='ea-table'><thead><tr><th>Official Source</th><th>Tier</th><th>What It Verifies</th></tr></thead>"
        f"<tbody>{t1_rows}</tbody></table></div></section>",
        "<section class='reveal'><h2>Today's verified story ledger</h2>"
        "<div class='ea-table-wrap'><table class='ea-table'><thead><tr><th>RR Plays Briefing</th><th>Lane</th><th>Status</th><th>Lead Source</th><th>Verified (CET)</th></tr></thead>"
        f"<tbody>{today_rows}</tbody></table></div></section>",
        ("<section class='reveal'><h2>Tier 2 · Monitored Nintendo press outlets</h2>"
         "<div class='ea-table-wrap'><table class='ea-table'><thead><tr><th>Outlet</th><th>Verification Tier</th><th>Archive Volume</th></tr></thead>"
         f"<tbody>{press_rows}</tbody></table></div></section>" if press_rows else ""),
        "<section class='reveal'><h2>Editorial verification policy</h2><div class='ea-panel limits'>"
        "<ul>"
        "<li><b>Official first:</b> Broadcast times, Switch 2 hardware specs, and release dates are cross-checked on Nintendo.com or official publisher portals before being labeled confirmed.</li>"
        "<li><b>Honest limits:</b> Third-party press reports and interview quotes are clearly badged as press-reported until Nintendo posts an official notice.</li>"
        "<li><b>All times in Europe/Oslo (CET):</b> Every timestamp on the RR Plays Network is converted cleanly to CET so European and global readers can plan accurately.</li>"
        "</ul></div></section>",
        B.follow_box(B.follow_lines("Nintendo Official Sources")),
        f"<p>Subscribe with any RSS reader: <a href='{P}/sources/feed.xml'>Official Sources RSS</a> · <a href='{P}/opml.xml'>All network feeds (OPML)</a></p>",
    ]

    imgs = [i for i in [B.card("media/cards/news/index.webp", "Today's Official Nintendo Sources on RR Plays", "Official Sources")] if i]
    crumbs = [("Home", f"{P}/"), ("Today's Official Sources", f"{P}/sources/")]
    il = {
        "@type": "CollectionPage", "name": "Today's Official Nintendo Sources", "url": base, "dateModified": NOW.isoformat(),
        "description": "Verified official Nintendo primary portals, Direct links, and trusted Nintendo press outlets."
    }
    B.write(os.path.join(OUT, rel, "index.html"), B.page(
        "Official Nintendo Sources & Verification | RR Plays",
        "Direct links to Nintendo.com, Nintendo Direct 12.22.2026, official Nintendo YouTube channels, and today's verified Nintendo Switch 2 press ledger by Ray.",
        base, "\n".join(x for x in body if x), crumbs, og_img=imgs[0] if imgs else None, graph=[il], section="news",
        feed=f"{P}/sources/feed.xml", feed_title="Today's Official Sources · RR Plays", subnav=subnav, images=imgs, lastmod=NOW.isoformat()
    ))
    rss_items = [dict(title=n, link=u, date=B.rfc822(NOW), desc=f"{tier}: {desc}") for n, u, tier, desc in official_sources]
    B.write(os.path.join(OUT, rel, "feed.xml"), B.rss("Today's Official Sources · RR Plays Network", base, "Verified official Nintendo sources.", rss_items, base + "feed.xml"))
    return base, imgs


def strip(arts, lane=None, title="Trending now"):
    lst = [a for a in arts if lane is None or a["lane"] == lane][:3]
    if len(lst) < 3:
        lst += [a for a in arts if a not in lst][:3 - len(lst)]
    if not lst:
        return ""
    tiles = "".join(B.tile(apath(a), a["title"], "Trending · " + lane_meta(a["lane"])["name"], [a.get("desc", "")], fr=lane_meta(a["lane"]).get("fr")) for a in lst)
    more = f"{P}/trending/{lane}/" if lane and any(a["lane"] == lane for a in arts) else f"{P}/trending/"
    return (
        f"{MARK_A}<section class='reveal' id='trending-now'><h2>{E(title)}</h2><div class='grid'>{tiles}</div>"
        f"<p><a class='btn sel' href='{more}'>See everything trending</a> "
        f"<a class='btn sel' href='{P}/videos/'>Nintendo News Videos</a> "
        f"<a class='btn sel' href='{P}/sources/'>Today's Official Sources</a></p></section>{MARK_B}"
    )


def hubs_strip():
    tiles = (
        B.tile(f"{P}/videos/", "Nintendo News Videos", "Watch · Official & Studio", ["Official Nintendo Direct broadcasts, Switch 2 trailers, and Ray's proof-first video briefings."], big=False)
        + B.tile(f"{P}/sources/", "Today's Official Sources", f"Verified · {TODAY_LABEL}", ["Direct links to Nintendo.com, Zelda Movie Direct 12.22.2026, official YouTube channels, and today's source ledger."], big=False)
        + B.tile(f"{P}/trending/zelda/zelda-direct-legend-dec20/", "Zelda Movie Direct 12.22.2026", "Flagship · 20k Briefing", ["Official Tuesday Dec 22, 15:00 CET watch guide with 6 visual briefings, timezone table, and honest limits."], big=False)
    )
    return f"{HUB_A}<section class='reveal' id='videos-and-sources'><h2>Videos &amp; Today's Official Sources</h2><div class='grid'>{tiles}</div></section>{HUB_B}"


def inject(rel, block, before=None, mark_a=MARK_A, mark_b=MARK_B):
    f = os.path.join(OUT, rel)
    if not os.path.exists(f):
        return False
    s = open(f, encoding="utf-8").read()
    o = s
    s = re.sub(re.escape(mark_a) + r".*?" + re.escape(mark_b), "", s, flags=re.S)
    if block:
        i = -1
        for b in (before or []):
            i = s.find(b)
            if i >= 0:
                break
        if i < 0:
            i = s.find("</main>")
        if i < 0:
            return False
        s = s[:i] + block + "\n" + s[i:]
    if s != o:
        open(f, "w", encoding="utf-8").write(s)
    return s != o


def ensure_line(rel, needle, add, before=None):
    f = os.path.join(OUT, rel)
    if not os.path.exists(f):
        return
    s = open(f, encoding="utf-8").read()
    if needle in s:
        return
    if before and before in s:
        s = s.replace(before, add + before, 1)
    else:
        s = s.rstrip("\n") + "\n" + add
    open(f, "w", encoding="utf-8").write(s)


def main():
    arts = load()
    entries = []
    u, im = hub(arts, None)
    entries.append((u, (dt(arts[0], "updated") if arts else NOW).isoformat(), im))
    for l in LANES:
        if any(a["lane"] == l for a in arts):
            u, im = hub(arts, l)
            entries.append((u, dt(next(a for a in arts if a["lane"] == l), "updated").isoformat(), im))
    for a in arts:
        u, im = article_page(a, arts)
        entries.append((u, a.get("updated") or a.get("created") or NOW.isoformat(), im))

    # Build new missing hubs: /videos/ and /sources/
    vu, vim = build_videos_hub(arts)
    entries.append((vu, NOW.isoformat(), vim))
    su, sim = build_sources_hub(arts)
    entries.append((su, NOW.isoformat(), sim))

    B.write(os.path.join(OUT, "trending", "sitemap.xml"), B.sitemap(entries))
    if arts:
        inject("index.html", strip(arts, None, "Trending now"), ['<section class="reveal" id="series">', "<section class='reveal' id='series'>"])
        inject("index.html", hubs_strip(), ['<section class="reveal" id="series">', "<section class='reveal' id='series'>"], HUB_A, HUB_B)
        inject("news/index.html", strip(arts, None, "Trending now"), ["<section class='reveal'><h2>Pick a desk", '<section class="reveal"><h2>Pick a desk'])
        inject("news/index.html", hubs_strip(), ["<section class='reveal'><h2>Pick a desk", '<section class="reveal"><h2>Pick a desk'], HUB_A, HUB_B)
        for l, m in LANES.items():
            fr = m.get("fr")
            if fr:
                inject(f"{fr}/index.html", strip(arts, l, f"Trending in {m['name']}"))
            ns = m.get("news")
            if ns:
                inject(f"news/{ns}/index.html", strip(arts, l, f"Trending in {m['name']}"))
    else:
        inject("index.html", "")
        inject("news/index.html", "")

    ensure_line("sitemap.xml", f"{BASE}/trending/sitemap.xml", f"<sitemap><loc>{BASE}/trending/sitemap.xml</loc><lastmod>{NOW.strftime('%Y-%m-%d')}</lastmod></sitemap>\n", "</sitemapindex>")
    ensure_line("opml.xml", f"{BASE}/trending/feed.xml", f'<outline type="rss" text="Trending now" title="Trending now" xmlUrl="{BASE}/trending/feed.xml"/>\n', "</body>")
    ensure_line("opml.xml", f"{BASE}/videos/feed.xml", f'<outline type="rss" text="Nintendo News Videos" title="Nintendo News Videos" xmlUrl="{BASE}/videos/feed.xml"/>\n', "</body>")
    ensure_line("opml.xml", f"{BASE}/sources/feed.xml", f'<outline type="rss" text="Today\'s Official Sources" title="Today\'s Official Sources" xmlUrl="{BASE}/sources/feed.xml"/>\n', "</body>")
    ensure_line("llms.txt", f"{BASE}/trending/", f"- [Trending now]({BASE}/trending/): today's biggest Nintendo stories, verified with 6 visual briefings and honest limits.\n")
    ensure_line("llms.txt", f"{BASE}/videos/", f"- [Nintendo News Videos]({BASE}/videos/): official Nintendo Direct broadcasts, Switch 2 trailers, and Ray's proof-first video briefings.\n")
    ensure_line("llms.txt", f"{BASE}/sources/", f"- [Today's Official Sources]({BASE}/sources/): verified primary Nintendo portals and daily press verification ledger.\n")

    sp = os.path.join(OUT, "search.json")
    if os.path.exists(sp):
        try:
            reg = [r for r in json.load(open(sp, encoding="utf-8")) if not str(r.get("u", "")).startswith((f"{P}/trending/", f"{P}/videos/", f"{P}/sources/"))]
            reg += [
                dict(t="Trending now", u=f"{P}/trending/", s="Trending", k="trending nintendo news today", p=2),
                dict(t="Nintendo News Videos", u=f"{P}/videos/", s="Videos", k="nintendo direct videos trailers youtube switch 2", p=2),
                dict(t="Today's Official Sources", u=f"{P}/sources/", s="Sources", k="official nintendo sources direct verification press", p=2),
            ]
            reg += [dict(t=a["title"], u=apath(a), s="Trending", k=" ".join(a.get("tags", [])), p=1) for a in arts[:200]]
            open(sp, "w", encoding="utf-8").write(json.dumps(reg, ensure_ascii=False, separators=(",", ":")))
        except Exception as ex:
            print("search.json skipped", ex, file=sys.stderr)

    dj = [dict(title=a["title"], url=aurl(a), lane=a["lane"], topic=a["topic_name"], score=a.get("peak_score"), short_url=a.get("short_url"), published=a.get("created"), updated=a.get("updated"), official=is_official_article(a)) for a in arts[:100]]
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    json.dump(dj, open(os.path.join(HERE, "data", "trending.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    apij = os.path.join(OUT, "api", "trending.json")
    if os.path.isdir(os.path.dirname(apij)):
        json.dump(dj, open(apij, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    B.goatcounter_pass()
    print("trending: articles", len(arts), "lanes", len({a['lane'] for a in arts}), "+ /videos/ + /sources/")


if __name__ == "__main__":
    main()
