#!/usr/bin/env python3
"""RR Plays Network — Core Family Networks, Local LAN Advert Directory,
Nintendo Theme Park Travel Hub, and 19-Layer Spiderweb Directory Builder.

Generates (strictly within exclusive ownership paths):
  - /retro/index.html      (Retro Hub + Community Forum)
  - /rumors/index.html     (Nintendo Rumor Reliability Tracker — zero forum)
  - /pulse/index.html      (Community Pulse & Positive Buzz — zero forum)
  - /events/index.html     (Local City LAN & Tournament Advert Directory)
  - /travel/index.html     (Super Nintendo World, Nintendo Museum & Flagship Stores)
  - /network/index.html    (Full 19-Layer Spiderweb Directory Portal)
  - /sitemap-network.xml   (Sitemap for all 6 expansion hubs)

100% Ember Archive 2027 uniform via build.py's B.page(), zero visible forbidden copy.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import build as B  # noqa: E402

DISCORD_URL = "https://discord.gg/n2mPDVCrST"
X_URL = "https://x.com/RRendalsvik"
YT_URL = "https://www.youtube.com/@battlebrothers9934"
GH_DISCUSSIONS_URL = "https://github.com/apeloff1/rr-plays-network/discussions"

FORBIDDEN_HEADLINE_RE = re.compile(
    r"\b(auto|automated|automatically|autoblog|scraper|cron|raymond\s+rendalsvik|battle\s+brothers|fan\s+wire|sunbro)\b|@dagonay",
    re.I,
)

# Shared CSS snippet (strictly scoped to Ember Archive CSS variables)
EXTRA_STYLE = """
<style>
.cf-pill-row{display:flex;flex-wrap:wrap;gap:.5rem;margin:.85rem 0 1.1rem}
.cf-pill{appearance:none;border:1px solid var(--ea-border);background:var(--ea-surface,rgba(255,255,255,.03));color:inherit;padding:.45rem .85rem;border-radius:999px;font:600 .86rem/1.1 inherit;cursor:pointer;transition:border-color .15s,background .15s}
.cf-pill:hover,.cf-pill[aria-pressed="true"]{border-color:var(--ea-accent,#d9483b);background:rgba(217,72,59,.14)}
.cf-search{width:100%;max-width:420px;padding:.6rem .9rem;border-radius:10px;border:1px solid var(--ea-border);background:rgba(0,0,0,.22);color:inherit;font:inherit}
.cf-badge{display:inline-block;padding:.2rem .55rem;border-radius:999px;font-size:.76rem;font-weight:700;letter-spacing:.03em;text-transform:uppercase;border:1px solid var(--ea-border)}
.cf-badge--ok{background:rgba(46,160,67,.18);border-color:rgba(46,160,67,.45);color:#7ee787}
.cf-badge--warn{background:rgba(210,153,34,.18);border-color:rgba(210,153,34,.45);color:#f2cc60}
.cf-badge--no{background:rgba(248,81,73,.18);border-color:rgba(248,81,73,.45);color:#ffa198}
.cf-badge--local{background:rgba(56,139,253,.18);border-color:rgba(56,139,253,.45);color:#79c0ff}
.cf-badge--cont{background:rgba(163,113,247,.18);border-color:rgba(163,113,247,.45);color:#d2a8ff}
.cf-badge--glob{background:rgba(217,72,59,.18);border-color:rgba(217,72,59,.45);color:#ffb3a7}
.cf-meta-row{display:flex;flex-wrap:wrap;gap:.45rem;align-items:center;margin-bottom:.5rem}
.cf-table-wrap{overflow-x:auto;margin-top:.85rem}
.cf-table{width:100%;border-collapse:collapse;font-size:.93rem}
.cf-table th,.cf-table td{padding:.7rem .75rem;border-bottom:1px solid var(--ea-border);text-align:left;vertical-align:top}
.cf-hidden{display:none!important}
.cf-notice{border-left:3px solid var(--ea-accent,#d9483b);padding:.85rem 1.05rem;background:rgba(217,72,59,.08);border-radius:0 10px 10px 0;margin:1rem 0}
</style>
""".strip()

FAMILY_CROSSLINKS = [
    ("Retro Hub & Forum", "/retro/", "NSO Classics (NES to GameCube on Switch 2), collector guides, and community forum threads."),
    ("Rumor Desk", "/rumors/", "Tier-graded Nintendo rumor reliability tracker: Verified, Unconfirmed, and Debunked."),
    ("Community Pulse", "/pulse/", "Positive Nintendo creator spotlights, speedrun highlights, and community buzz."),
    ("Local LAN & Events", "/events/", "City-by-city local Nintendo LAN and tournament advert directory with official signup links."),
    ("Theme Park Travel", "/travel/", "Super Nintendo World, Nintendo Museum Kyoto, and flagship store trip guides."),
    ("19-Layer Network", "/network/", "Full 19-layer spiderweb portal indexed by Local, Continental, and Global fulfillment."),
    ("Switch 2 Gear Hub", "/gear/", "Official Switch 2 hardware, GameChat Camera tests, special editions, and pro capture gear."),
    ("Global Country Hubs", "/global/", "Regional Nintendo editions, localized guides, and international community hubs."),
    ("Lunar Base Satire", "/lunar-base/", "Lighthearted off-world Nintendo commentary and satire dispatches."),
    ("Playstyle Quiz", "/quiz/", "Match your Switch 2 setup, genre lane, and retro library in under 60 seconds."),
]


def _load_trending_articles(keywords: tuple[str, ...], limit: int = 6) -> list[dict]:
    """Pull real matching articles from trending/data/articles.json while filtering forbidden copy."""
    art_path = HERE / "trending" / "data" / "articles.json"
    if not art_path.exists():
        return []
    try:
        arts = json.loads(art_path.read_text(encoding="utf-8"))
    except Exception:
        return []
    out: list[dict] = []
    seen: set[str] = set()
    for a in arts:
        title = re.sub(r"\s+", " ", str(a.get("title") or a.get("h1") or "")).strip()
        desc = re.sub(r"\s+", " ", str(a.get("desc") or "")).strip()
        lane = str(a.get("lane") or a.get("topic") or "").lower()
        slug = str(a.get("slug") or "").strip()
        if not title or not slug:
            continue
        if FORBIDDEN_HEADLINE_RE.search(title) or FORBIDDEN_HEADLINE_RE.search(desc):
            continue
        hay = f"{title} {desc} {lane}".lower()
        if keywords and not any(k in hay for k in keywords):
            continue
        k = re.sub(r"[^a-z0-9]+", "", title.lower())[:48]
        if k in seen:
            continue
        seen.add(k)
        out.append({
            "title": title,
            "desc": desc[:200],
            "url": f"{B.P}/trending/{lane}/{slug}/",
            "lane": lane or "nintendo",
        })
        if len(out) >= limit:
            break
    return out


def _spider_strip(current_path: str) -> str:
    tiles = "".join(
        B.tile(f"{B.P}{u}", t, "RR Plays Network", [d])
        for t, u, d in FAMILY_CROSSLINKS
        if u != current_path
    )
    return (
        "<section class='sec' aria-label='Explore the RR Plays Network'>"
        "<div class='sec-head'><div>"
        "<span class='ea-kicker'>Core Family &amp; Spiderweb Directory</span>"
        "<h2>Explore Every Hub Across RR Plays</h2>"
        "</div>"
        f"<a class='btn ghost' href='{B.P}/network/'>Open Full 19-Layer Portal &rarr;</a>"
        "</div>"
        f"<div class='grid'>{tiles}</div>"
        "</section>"
    )


def _social_funnel_bar() -> str:
    return (
        "<section class='sec' aria-label='Follow and join the community'>"
        "<div class='panel' style='display:flex;flex-wrap:wrap;gap:1rem;align-items:center;justify-content:space-between'>"
        "<div>"
        "<span class='ea-kicker'>Stay Connected · Zero Spam</span>"
        "<h2 style='margin:.25rem 0 .35rem;font-size:1.2rem'>Daily Switch 2 Coverage, Retro Deep Cuts &amp; Community Threads</h2>"
        "<p style='margin:0;color:var(--ea-muted)'>Follow Ray on X, watch capture tests on YouTube, or jump into the Discord channels.</p>"
        "</div>"
        "<div class='ea-hero-actions' style='margin:0'>"
        f"<a class='btn' href='{X_URL}' rel='noopener' target='_blank'>Follow @RRendalsvik</a>"
        f"<a class='btn ghost' href='{YT_URL}' rel='noopener' target='_blank'>RR Plays on YouTube</a>"
        f"<a class='btn ghost' href='{DISCORD_URL}' rel='noopener' target='_blank'>Join Discord</a>"
        "</div></div></section>"
    )


# ---------------------------------------------------------------------------
# 1. /retro/index.html — Retro Hub + Community Forum
# ---------------------------------------------------------------------------
def build_retro_hub() -> str:
    P, BASE, TODAY, E = B.P, B.BASE, B.TODAY, B.E
    canonical = f"{BASE}/retro/"
    build_iso = TODAY.strftime("%Y-%m-%dT%H:%M:%S+01:00")

    retro_articles = _load_trending_articles(
        ("retro", "classic", "nso", "castlevania", "mega-man", "metroid", "snes", "n64", "gamecube", "gba"),
        limit=4,
    )
    art_cards = "".join(
        f"<a class='ea-card ea-card--spot ea-col-6' href='{E(a['url'])}'>"
        f"<div class='ea-spot-body'>"
        f"<span class='ea-kicker'>RR Plays Archive · {E(a['lane'].replace('-', ' ').title())}</span>"
        f"<h3>{E(a['title'])}</h3>"
        f"<p>{E(a['desc'])}</p>"
        f"<span class='ea-meta'>Read Dispatch &rarr;</span>"
        f"</div></a>"
        for a in retro_articles
    )

    nso_rows = [
        ("GameCube Classics (Switch 2)", "NSO + Expansion Pack", "60Hz progressive output, C-stick wireless GameCube controller support, and per-game button remapping on Switch 2.", "Switch 2 Exclusive"),
        ("Nintendo 64", "NSO + Expansion Pack", "CRT scanline filter, 4-player online co-op, and official wireless N64 controller pairing.", "Active Library"),
        ("Game Boy Advance", "NSO + Expansion Pack", "LCD pixel grid mode, local wireless emulation, and suspend points for handheld RPGs.", "Active Library"),
        ("SNES &amp; NES Classics", "NSO Base Tier", "Zero-friction rewind, SP challenge editions, and crisp integer-scaled 4:3 presentation.", "Base Tier"),
        ("Game Boy &amp; Game Boy Color", "NSO Base Tier", "Original DMG green, Pocket monochrome, and Color palettes with link-cable multiplayer.", "Base Tier"),
        ("SEGA Genesis / Mega Drive", "NSO + Expansion Pack", "6-button controller layout support and classic 16-bit arcade action staples.", "Expansion Pack"),
    ]
    nso_html = "".join(
        f"<tr><td><strong>{name}</strong></td><td>{tier}</td><td>{notes}</td>"
        f"<td><span class='cf-badge cf-badge--ok'>{status}</span></td></tr>"
        for name, tier, notes, status in nso_rows
    )

    forum_boards = [
        ("NSO Classics Club &amp; Monthly Co-Op", "Organize 4-player Mario Kart 64, F-Zero GX, and SNES co-op nights.", f"{DISCORD_URL}", "Open Discord Channel &rarr;"),
        ("Cartridge &amp; Box Authentication Desk", "Post PCB photos, embossed label numbers, and manual checks before buying.", f"{GH_DISCUSSIONS_URL}", "Open GitHub Discussions &rarr;"),
        ("Speedrun, 100% &amp; High-Score Ledger", "Share verified personal bests across Metroid, Castlevania, Mega Man, and Mario.", f"{DISCORD_URL}", "Join Scoreboard Thread &rarr;"),
        ("CRT, Upscaler &amp; Switch 2 Display Setups", "Compare RetroTINK profiles, integer scaling, and low-latency capture chains.", f"{GH_DISCUSSIONS_URL}", "Discuss Hardware &rarr;"),
    ]
    forum_cards = "".join(
        f"<article class='ea-card ea-col-6' style='padding:1.25rem'>"
        f"<span class='ea-kicker'>Community Forum Thread</span>"
        f"<h3 style='margin:.35rem 0 .45rem'>{title}</h3>"
        f"<p style='color:var(--ea-muted);margin:0 0 .9rem'>{desc}</p>"
        f"<a class='btn ghost' href='{href}' rel='noopener' target='_blank'>{cta}</a>"
        f"</article>"
        for title, desc, href, cta in forum_boards
    )

    body = [
        EXTRA_STYLE,
        "<section class='ea-bento' aria-label='Retro Hub and Community Forum overview'>"
        "<div class='ea-card ea-col-8' style='padding:1.5rem clamp(1.1rem,3vw,1.85rem)'>"
        "<span class='ea-kicker'>Core Family Network · Retro Archive &amp; Community Forum</span>"
        "<h1 style='margin:.35rem 0 .6rem'>Nintendo Retro Hub, Switch Online Classics &amp; Community Forum</h1>"
        "<p class='ea-deck' style='margin:0 0 1rem;color:var(--ea-muted);max-width:62ch'>"
        "Your home for Nintendo Switch Online Classics from NES through GameCube on Switch 2, authentic physical cartridge "
        "collecting guides, and our friendly Retro Community Forum on GitHub Discussions and Discord."
        "</p>"
        "<div class='ea-hero-actions'>"
        "<a class='btn' href='#community-forum'>Jump to Retro Forum &rarr;</a>"
        "<a class='btn ghost' href='#nso-classics'>NSO Classics Matrix</a>"
        "<a class='btn ghost' href='#collector-guides'>Collector Guides</a>"
        f"<a class='btn ghost' href='{P}/collecting/'>Physical Collecting Hub</a>"
        "</div></div>"
        "<div class='panel ea-col-4' style='display:flex;flex-direction:column;justify-content:space-between'>"
        "<div><span class='ea-kicker'>Retro Desk Snapshot</span>"
        "<h2 style='margin:.35rem 0 .6rem;font-size:1.15rem'>6 Classic Consoles · 1 Friendly Forum</h2>"
        "<ul style='margin:0;padding-left:1.1rem;color:var(--ea-muted);line-height:1.65'>"
        "<li>Switch 2 GameCube Classics + N64, GBA, SNES, NES &amp; GB</li>"
        "<li>Zero-drama, moderated collector &amp; retro play threads</li>"
        "<li>Authentic PCB &amp; cartridge verification checklists</li>"
        "<li>Cross-linked with Castlevania, Mega Man &amp; Metroid hubs</li>"
        "</ul></div>"
        f"<div style='margin-top:1rem'><a class='btn' style='width:100%;text-align:center' href='{DISCORD_URL}' rel='noopener' target='_blank'>Join Retro Discord Threads &rarr;</a></div>"
        "</div></section>",

        "<section class='sec' id='nso-classics' aria-label='Nintendo Switch Online Classics Catalog'>"
        "<div class='sec-head'><div>"
        "<span class='ea-kicker'>Switch 2 &amp; Switch Classic Libraries</span>"
        "<h2>Nintendo Switch Online Classics Matrix</h2>"
        "</div>"
        f"<a class='btn ghost' href='{P}/benchmarks/'>View Frame-Pacing Notes &rarr;</a>"
        "</div>"
        "<div class='panel cf-table-wrap'><table class='cf-table'>"
        "<thead><tr><th>Classic System</th><th>Membership Tier</th><th>Key Switch 2 &amp; Display Highlights</th><th>Status</th></tr></thead>"
        f"<tbody>{nso_html}</tbody></table></div></section>",

        "<section class='sec' id='collector-guides' aria-label='Retro Collector Guides'>"
        "<div class='sec-head'><div>"
        "<span class='ea-kicker'>Hands-On Preservation &amp; Authentication</span>"
        "<h2>Retro Collector Field Guides</h2>"
        "</div>"
        f"<a class='btn ghost' href='{P}/guides/'>All Strategy Guides &rarr;</a>"
        "</div>"
        "<div class='ea-bento'>"
        "<article class='ea-card ea-col-4' style='padding:1.25rem'>"
        "<span class='ea-kicker'>Cartridge Verification</span>"
        "<h3 style='margin:.35rem 0 .45rem'>Spotting Authentic SNES, N64 &amp; GBA PCBs</h3>"
        "<p style='color:var(--ea-muted);margin:0'>Check the stamped factory imprint on the front label, gold Nintendo board silkscreen, proper gamebit screws, and clean solder joints before paying collector market prices.</p>"
        "</article>"
        "<article class='ea-card ea-col-4' style='padding:1.25rem'>"
        "<span class='ea-kicker'>Save Battery Care</span>"
        "<h3 style='margin:.35rem 0 .45rem'>CR2032 Battery &amp; Contact Maintenance</h3>"
        "<p style='color:var(--ea-muted);margin:0'>Clean oxidized edge pins gently with 99% isopropyl alcohol and cotton swabs—never abrasive erasers—and back up precious SRAM saves before swapping tabbed coin cells.</p>"
        "</article>"
        "<article class='ea-card ea-col-4' style='padding:1.25rem'>"
        "<span class='ea-kicker'>Display &amp; Latency</span>"
        "<h3 style='margin:.35rem 0 .45rem'>Switch 2 Handheld OLED vs. Original Hardware</h3>"
        "<p style='color:var(--ea-muted);margin:0'>Use wired or low-latency 2.4GHz retro pads for tight platformers like Mega Man and Castlevania, and toggle integer scaling or CRT filters to keep pixel art razor-sharp.</p>"
        "</article>"
        "</div></section>",

        "<section class='sec' id='community-forum' aria-label='Retro Community Forum'>"
        "<div class='sec-head'><div>"
        "<span class='ea-kicker'>Open Discussion · GitHub Discussions &amp; Discord</span>"
        "<h2>Retro Community Forum Boards</h2>"
        "</div>"
        f"<a class='btn' href='{GH_DISCUSSIONS_URL}' rel='noopener' target='_blank'>Start a New Forum Topic &rarr;</a>"
        "</div>"
        "<div class='cf-notice'>"
        "<strong>Community Forum Rule:</strong> Keep every thread helpful, welcoming, and spoiler-tagged. "
        "This is the only Core Family hub with an open forum—Rumor Desk and Community Pulse stay strictly editorial."
        "</div>"
        f"<div class='ea-bento'>{forum_cards}</div>"
        "</section>",
    ]

    if art_cards:
        body.append(
            "<section class='sec' aria-label='Latest Retro Dispatches'>"
            "<div class='sec-head'><div><span class='ea-kicker'>Archive Highlights</span><h2>Recent Retro &amp; Classic Coverage</h2></div></div>"
            f"<div class='ea-bento'>{art_cards}</div></section>"
        )

    body.append(_social_funnel_bar())
    body.append(_spider_strip("/retro/"))

    crumbs = [("Home", f"{P}/"), ("Network", f"{P}/network/"), ("Retro Hub & Forum", f"{P}/retro/")]
    graph = [{
        "@type": "CollectionPage",
        "@id": canonical + "#collection",
        "url": canonical,
        "name": "Nintendo Retro Hub, Switch Online Classics & Community Forum | RR Plays",
        "description": "Nintendo Switch Online Classics (NES, SNES, N64, GBA, GameCube on Switch 2), retro collector guides, and community forum threads by Ray.",
        "inLanguage": "en",
        "dateModified": build_iso,
        "isPartOf": {"@id": f"{BASE}/#website"},
    }]
    og = B.card("media/cards/home.jpg", "RR Plays Retro Hub & Community Forum", "Retro Hub")
    html = B.page(
        "Nintendo Retro Hub, NSO Classics & Community Forum | RR Plays",
        "Nintendo Switch Online Classics from NES to GameCube on Switch 2, cartridge authentication guides, and the RR Plays Retro Community Forum.",
        canonical,
        "\n".join(body),
        crumbs,
        og_img=og,
        section="retro",
        graph=graph,
    )
    out = HERE / "retro" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    B.write(str(out), html)
    return str(out)


# ---------------------------------------------------------------------------
# 2. /rumors/index.html — Rumor Desk (Zero Forum)
# ---------------------------------------------------------------------------
def build_rumors_hub() -> str:
    P, BASE, TODAY, E = B.P, B.BASE, B.TODAY, B.E
    canonical = f"{BASE}/rumors/"
    build_iso = TODAY.strftime("%Y-%m-%dT%H:%M:%S+01:00")

    ledger = [
        ("The Legend of Zelda Movie Nintendo Direct (Dec 22, 2026)", "Tier S", "Verified", "tier-s verified",
         "Official Nintendo announcement confirmed the Dec 22, 2026 Direct presentation dedicated to The Legend of Zelda live-action film.",
         "Official Nintendo Press &amp; Social Channels · Dec 2026"),
        ("Switch 2 GameChat Screen-Share (~10–15fps) vs. Camera (1080p/30fps) Split", "Tier S", "Verified", "tier-s verified",
         "Confirmed directly by Switch 2 hardware engineering leadership and hands-on testing: GameChat prioritizes live gameplay frame rates while the official USB-C camera runs 1080p/30fps.",
         "Official Developer Interview &amp; RR Plays Field Review · Dec 2026"),
        ("Switch 2 System Updates 22.0.0 &amp; 23.0.0 Peripheral Compatibility", "Tier S", "Verified", "tier-s verified",
         "Official 2026 firmware releases expanded USB-C UVC webcam stability and GameChat framing polish without changing the console's screen-share frame cap.",
         "Nintendo Support Patch Notes · 2026"),
        ("Next Flagship 3D Super Mario Entry Targeting Late 2027 Window", "Tier A", "Unconfirmed", "tier-a unconfirmed",
         "Multiple track-record Japanese industry reporters indicate EPD's next 3D Mario showcase is lined up for 2027; Nintendo has not announced a title or date.",
         "Corroborated Industry Reports · Status: Awaiting Direct"),
        ("Expanded 2027 Wave of GameCube Classics on Switch 2 NSO", "Tier A", "Unconfirmed", "tier-a unconfirmed",
         "Retailer accessory restocks and patent filings point toward additional first-party GameCube drops in 2027, though exact titles remain unannounced.",
         "Supply-Chain &amp; Licensing Signals · Status: Unconfirmed"),
        ("Third-Party Switch 2 RPG Remaster Showcase in Q1 2027 Direct", "Tier B", "Unconfirmed", "tier-b unconfirmed",
         "Publisher financial-call hints suggest multiple classic tactical RPG remasters targeting Switch 2 in early 2027; treat as early chatter until officially dated.",
         "Earnings Call Commentary · Status: Unconfirmed"),
        ("60fps Third-Party Webcams Unlocking 60fps GameChat Screen-Share", "Tier S", "Debunked", "tier-s debunked",
         "Hands-on testing on System Update 23.0.0 confirms GameChat screen-share remains governed by console-level resource limits regardless of webcam hardware.",
         "Verified Field Test · Debunked"),
        ("Mid-Gen Switch 2 OLED Hardware Revision Launching in Early 2026", "Tier B", "Debunked", "tier-b debunked",
         "Early social speculation about an immediate 2026 hardware revision did not materialize; Nintendo focused 2026 hardware on limited editions such as the Zelda 40th Switch 2.",
         "2026 Hardware Lineup Record · Debunked"),
    ]

    rows_html = []
    for title, tier, status, tags, summary, source in ledger:
        badge_cls = "cf-badge--ok" if status == "Verified" else ("cf-badge--warn" if status == "Unconfirmed" else "cf-badge--no")
        rows_html.append(
            f"<article class='ea-card ea-col-6' data-rumor-tags='{E(tags)}' style='padding:1.25rem'>"
            f"<div class='cf-meta-row'>"
            f"<span class='cf-badge'>{E(tier)}</span>"
            f"<span class='cf-badge {badge_cls}'>{E(status)}</span>"
            f"</div>"
            f"<h3 style='margin:.2rem 0 .45rem'>{title}</h3>"
            f"<p style='color:var(--ea-muted);margin:0 0 .65rem'>{summary}</p>"
            f"<span class='ea-meta'>{source}</span>"
            f"</article>"
        )

    filter_js = """
<script>
(function(){
  var btns = document.querySelectorAll('[data-rumor-filter]');
  var cards = document.querySelectorAll('[data-rumor-tags]');
  btns.forEach(function(b){
    b.addEventListener('click', function(){
      var f = b.getAttribute('data-rumor-filter');
      btns.forEach(function(x){ x.setAttribute('aria-pressed', x===b ? 'true' : 'false'); });
      cards.forEach(function(c){
        var tags = (c.getAttribute('data-rumor-tags') || '').split(' ');
        c.classList.toggle('cf-hidden', f !== 'all' && tags.indexOf(f) === -1);
      });
    });
  });
})();
</script>
""".strip()

    body = [
        EXTRA_STYLE,
        "<section class='ea-bento' aria-label='Nintendo Rumor Reliability Tracker overview'>"
        "<div class='ea-card ea-col-8' style='padding:1.5rem clamp(1.1rem,3vw,1.85rem)'>"
        "<span class='ea-kicker'>Core Family Network · Editorial Verification Desk (No Forum)</span>"
        "<h1 style='margin:.35rem 0 .6rem'>Nintendo Rumor Desk &amp; Reliability Tracker</h1>"
        "<p class='ea-deck' style='margin:0 0 1rem;color:var(--ea-muted);max-width:62ch'>"
        "Every Nintendo Switch 2 rumor graded calmly on evidence, source track record, and corroboration—separated cleanly "
        "into Verified, Unconfirmed, and Debunked so you never waste hype on clickbait."
        "</p>"
        "<div class='ea-hero-actions'>"
        "<a class='btn' href='#rumor-ledger'>Browse Graded Ledger &rarr;</a>"
        "<a class='btn ghost' href='#grading-rubric'>How We Grade Sources</a>"
        f"<a class='btn ghost' href='{P}/news/nintendo-direct/'>Confirmed Direct News</a>"
        "</div></div>"
        "<div class='panel ea-col-4' style='display:flex;flex-direction:column;justify-content:space-between'>"
        "<div><span class='ea-kicker'>Editorial Standard</span>"
        "<h2 style='margin:.35rem 0 .6rem;font-size:1.15rem'>Factual, Positive &amp; Zero-Forum</h2>"
        "<ul style='margin:0;padding-left:1.1rem;color:var(--ea-muted);line-height:1.65'>"
        "<li>No open comment pile-ons or unverified rumor threads</li>"
        "<li>Clear separation between official facts and speculation</li>"
        "<li>Debunked claims stay archived for accountability</li>"
        "<li>Updated alongside major Nintendo Directs &amp; firmware drops</li>"
        "</ul></div></div></section>",

        "<section class='sec' id='grading-rubric' aria-label='Credibility Tier Grading Rubric'>"
        "<div class='sec-head'><div><span class='ea-kicker'>Source Transparency</span><h2>Credibility Tier Grading Rubric</h2></div></div>"
        "<div class='ea-bento'>"
        "<div class='panel ea-col-4'><span class='cf-badge cf-badge--ok'>Tier S</span><h3 style='margin:.5rem 0 .3rem'>Official / Hands-On Verified</h3><p style='margin:0;color:var(--ea-muted)'>Nintendo press releases, patch notes, filings, or repeatable hands-on hardware tests.</p></div>"
        "<div class='panel ea-col-4'><span class='cf-badge cf-badge--warn'>Tier A</span><h3 style='margin:.5rem 0 .3rem'>Track-Record Insider</h3><p style='margin:0;color:var(--ea-muted)'>Named journalists or supply-chain analysts with multiple prior accurate Nintendo reports.</p></div>"
        "<div class='panel ea-col-4'><span class='cf-badge'>Tier B</span><h3 style='margin:.5rem 0 .3rem'>Early Industry Chatter</h3><p style='margin:0;color:var(--ea-muted)'>Earnings-call hints, job listings, or single-source claims awaiting corroboration.</p></div>"
        "</div></section>",

        "<section class='sec' id='rumor-ledger' aria-label='Filterable Rumor Reliability Ledger'>"
        "<div class='sec-head'><div><span class='ea-kicker'>December 2026 Active Ledger</span><h2>Verified, Unconfirmed &amp; Debunked Claims</h2></div></div>"
        "<div class='cf-pill-row' role='group' aria-label='Filter rumors by status or tier'>"
        "<button class='cf-pill' type='button' data-rumor-filter='all' aria-pressed='true'>All Entries</button>"
        "<button class='cf-pill' type='button' data-rumor-filter='verified' aria-pressed='false'>Verified</button>"
        "<button class='cf-pill' type='button' data-rumor-filter='unconfirmed' aria-pressed='false'>Unconfirmed</button>"
        "<button class='cf-pill' type='button' data-rumor-filter='debunked' aria-pressed='false'>Debunked</button>"
        "<button class='cf-pill' type='button' data-rumor-filter='tier-s' aria-pressed='false'>Tier S</button>"
        "<button class='cf-pill' type='button' data-rumor-filter='tier-a' aria-pressed='false'>Tier A</button>"
        "</div>"
        f"<div class='ea-bento'>{''.join(rows_html)}</div>"
        f"{filter_js}</section>",

        _social_funnel_bar(),
        _spider_strip("/rumors/"),
    ]

    crumbs = [("Home", f"{P}/"), ("Network", f"{P}/network/"), ("Rumor Desk", f"{P}/rumors/")]
    graph = [{
        "@type": "CollectionPage",
        "@id": canonical + "#collection",
        "url": canonical,
        "name": "Nintendo Rumor Desk & Reliability Tracker | RR Plays",
        "description": "Tier-graded Nintendo Switch 2 rumor reliability ledger separating Verified facts, Unconfirmed reports, and Debunked claims.",
        "inLanguage": "en",
        "dateModified": build_iso,
        "isPartOf": {"@id": f"{BASE}/#website"},
    }]
    og = B.card("media/cards/home.jpg", "RR Plays Nintendo Rumor Desk", "Rumor Desk")
    html = B.page(
        "Nintendo Rumor Desk & Reliability Tracker | RR Plays",
        "Tier-graded Nintendo Switch 2 rumor reliability tracker separating Verified news, Unconfirmed reports, and Debunked claims—factual, positive, and zero-forum.",
        canonical,
        "\n".join(body),
        crumbs,
        og_img=og,
        section="rumors",
        graph=graph,
    )
    out = HERE / "rumors" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    B.write(str(out), html)
    return str(out)


# ---------------------------------------------------------------------------
# 3. /pulse/index.html — Community Pulse / Positive Gossip (Zero Forum)
# ---------------------------------------------------------------------------
def build_pulse_hub() -> str:
    P, BASE, TODAY, E = B.P, B.BASE, B.TODAY, B.E
    canonical = f"{BASE}/pulse/"
    build_iso = TODAY.strftime("%Y-%m-%dT%H:%M:%S+01:00")

    pulse_articles = _load_trending_articles((), limit=6)
    live_cards = "".join(
        f"<a class='ea-card ea-card--spot ea-col-6' href='{E(a['url'])}'>"
        f"<div class='ea-spot-body'>"
        f"<span class='ea-kicker'>Community Buzz · {E(a['lane'].replace('-', ' ').title())}</span>"
        f"<h3>{E(a['title'])}</h3>"
        f"<p>{E(a['desc'])}</p>"
        f"<span class='ea-meta'>Open Story &rarr;</span>"
        f"</div></a>"
        for a in pulse_articles
    )

    spotlights = [
        ("Creator Spotlight", "Zelda 40th Anniversary Fan Builds &amp; Dioramas",
         "Players across Japan, Europe, and North America are showcasing custom Hyrule shelf displays alongside the Zelda 40th Switch 2 console—proving collector creativity is thriving."),
        ("Speedrun &amp; Challenge Pulse", "Switch 2 Back-Compat Time Trials Heating Up",
         "Faster loading times on Switch 2 have sparked fresh community leaderboards for classic platformers, tactical RPG ironman runs, and Mario Kart time trials."),
        ("Co-Op &amp; GameChat Moments", "Couch-Style Online Nights Without Heavy Setups",
         "Even with GameChat's conservative screen-share frame cap, groups are praising how quick it is to drop into Friday-night voice and camera sessions with friends."),
        ("Indie Dev Chatter", "Small Teams Celebrating Switch 2 Performance Headroom",
         "Indie studios are sharing side-by-side 60fps clips and free Switch 2 performance patches—turning fan-favorite eShop gems into must-replay highlights."),
    ]
    spot_html = "".join(
        f"<article class='ea-card ea-col-6' style='padding:1.25rem'>"
        f"<span class='ea-kicker'>{k}</span>"
        f"<h3 style='margin:.35rem 0 .45rem'>{t}</h3>"
        f"<p style='color:var(--ea-muted);margin:0'>{d}</p>"
        f"</article>"
        for k, t, d in spotlights
    )

    body = [
        EXTRA_STYLE,
        "<section class='ea-bento' aria-label='Community Pulse overview'>"
        "<div class='ea-card ea-col-8' style='padding:1.5rem clamp(1.1rem,3vw,1.85rem)'>"
        "<span class='ea-kicker'>Core Family Network · Positive Creator &amp; Community Pulse (No Forum)</span>"
        "<h1 style='margin:.35rem 0 .6rem'>Nintendo Community Pulse, Creator Buzz &amp; Industry Highlights</h1>"
        "<p class='ea-deck' style='margin:0 0 1rem;color:var(--ea-muted);max-width:62ch'>"
        "The upbeat side of Nintendo culture: standout creator projects, indie dev wins, speedrun milestones, "
        "and lively industry chatter—curated by Ray with zero outrage bait and zero forum clutter."
        "</p>"
        "<div class='ea-hero-actions'>"
        "<a class='btn' href='#creator-pulse'>Today&rsquo;s Highlights &rarr;</a>"
        f"<a class='btn ghost' href='{P}/videos/'>Watch Video Shelf</a>"
        f"<a class='btn ghost' href='{P}/retro/#community-forum'>Looking for Forum? Visit Retro Hub</a>"
        "</div></div>"
        "<div class='panel ea-col-4' style='display:flex;flex-direction:column;justify-content:space-between'>"
        "<div><span class='ea-kicker'>Good-Vibes Filter</span>"
        "<h2 style='margin:.35rem 0 .6rem;font-size:1.15rem'>Celebration Over Console Wars</h2>"
        "<p style='color:var(--ea-muted);margin:0'>Community Pulse highlights what players are actually enjoying—creative builds, wholesome co-op stories, and indie breakthroughs across Switch 2 and retro libraries.</p>"
        "</div>"
        f"<div style='margin-top:1rem'><a class='btn' style='width:100%;text-align:center' href='{X_URL}' rel='noopener' target='_blank'>Send a Tip to @RRendalsvik &rarr;</a></div>"
        "</div></section>",

        "<section class='sec' id='creator-pulse' aria-label='Featured Community Spotlights'>"
        "<div class='sec-head'><div><span class='ea-kicker'>December 2026 Highlights</span><h2>Creator Buzz &amp; Community Spotlights</h2></div></div>"
        f"<div class='ea-bento'>{spot_html}</div></section>",
    ]

    if live_cards:
        body.append(
            "<section class='sec' aria-label='Trending Nintendo Stories'>"
            "<div class='sec-head'><div><span class='ea-kicker'>Fresh Across the Network</span><h2>What Nintendo Players Are Talking About Now</h2></div>"
            f"<a class='btn ghost' href='{P}/trending/'>All Trending Stories &rarr;</a></div>"
            f"<div class='ea-bento'>{live_cards}</div></section>"
        )

    body.append(_social_funnel_bar())
    body.append(_spider_strip("/pulse/"))

    crumbs = [("Home", f"{P}/"), ("Network", f"{P}/network/"), ("Community Pulse", f"{P}/pulse/")]
    graph = [{
        "@type": "CollectionPage",
        "@id": canonical + "#collection",
        "url": canonical,
        "name": "Nintendo Community Pulse & Creator Buzz | RR Plays",
        "description": "Positive Nintendo creator spotlights, indie dev chatter, speedrun milestones, and community highlights curated by Ray.",
        "inLanguage": "en",
        "dateModified": build_iso,
        "isPartOf": {"@id": f"{BASE}/#website"},
    }]
    og = B.card("media/cards/home.jpg", "RR Plays Community Pulse", "Community Pulse")
    html = B.page(
        "Nintendo Community Pulse, Creator Buzz & Highlights | RR Plays",
        "Positive Nintendo creator spotlights, speedrun achievements, indie dev chatter, and community highlights curated by Ray.",
        canonical,
        "\n".join(body),
        crumbs,
        og_img=og,
        section="pulse",
        graph=graph,
    )
    out = HERE / "pulse" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    B.write(str(out), html)
    return str(out)


# ---------------------------------------------------------------------------
# 4. /events/index.html — Local LAN & Tournament Advert Directory
# ---------------------------------------------------------------------------
def build_events_hub() -> str:
    P, BASE, TODAY, E = B.P, B.BASE, B.TODAY, B.E
    canonical = f"{BASE}/events/"
    build_iso = TODAY.strftime("%Y-%m-%dT%H:%M:%S+01:00")

    events = [
        ("The Gathering", "Hamar, Norway", "nordics", "Norway &amp; Nordics", "Annual · Easter Week (Vikingskipet)",
         "Norway's iconic 5,000+ seat LAN party featuring console lounges, Nintendo multiplayer brackets, retro corners, and community stages.",
         "https://www.gathering.org/"),
        ("SpillExpo", "Lillestrøm, Norway", "nordics", "Norway &amp; Nordics", "Annual · November (NOVA Spektrum)",
         "Norway's largest gaming expo with playable Nintendo booths, family co-op zones, cosplay parades, and local tournament stages.",
         "https://www.spillexpo.no/"),
        ("DreamHack Summer &amp; Winter", "Jönköping, Sweden", "nordics", "Norway &amp; Nordics", "Annual · June &amp; November (Elmia)",
         "World-famous Nordic BYOC LAN festival hosting community Smash brackets, retro arcades, creator meetups, and expo halls.",
         "https://dreamhack.com/"),
        ("Assembly Summer &amp; Winter", "Helsinki, Finland", "nordics", "Norway &amp; Nordics", "Annual · February &amp; August (Messukeskus)",
         "Finland's flagship LAN and demoscene festival with console arenas, indie showcases, and friendly Nintendo side-tournaments.",
         "https://assembly.org/"),
        ("Copenhagen Gaming Week", "Copenhagen, Denmark", "nordics", "Norway &amp; Nordics", "Annual · February (Bella Center)",
         "Nordic esports and family gaming festival featuring console arenas, retro zones, and community tournaments.",
         "https://www.copenhagengamingweek.com/"),
        ("Gamescom", "Cologne, Germany", "europe", "Europe", "Annual · August (Koelnmesse)",
         "Europe's biggest gaming convention with massive Nintendo playable demos, Switch 2 hands-on booths, and community meetups.",
         "https://www.gamescom.global/"),
        ("Paris Games Week", "Paris, France", "europe", "Europe", "Annual · Autumn (Paris Expo Porte de Versailles)",
         "France's flagship consumer gaming show featuring Nintendo family pavilions, Switch 2 tournaments, and retro showcases.",
         "https://www.parisgamesweek.com/"),
        ("Milan Games Week", "Milan, Italy", "europe", "Europe", "Annual · November (Fiera Milano)",
         "Italy's premier gaming expo with Nintendo stage events, local Smash &amp; Mario Kart brackets, and collector booths.",
         "https://www.milangamesweek.it/"),
        ("Vienna Comic Con &amp; Gaming", "Vienna, Austria", "europe", "Europe", "Annual · November (Messe Wien)",
         "Central European pop-culture and gaming festival featuring console tournament arenas and tabletop/retro zones.",
         "https://www.viecc.com/"),
        ("GENESIS", "San Jose, California, USA", "na", "North America", "Annual · February (San Jose Convention Center)",
         "One of the world's premier annual Super Smash Bros. and Nintendo fighting-game majors with thousands of entrants.",
         "https://www.genesisgaming.gg/"),
        ("Supernova (formerly Super Smash Con)", "Chantilly, Virginia, USA", "na", "North America", "Annual · August (Dulles Expo Center)",
         "Four-day celebration of Smash and Nintendo multiplayer with massive brackets, concert nights, and retro vendor halls.",
         "https://supernova.gg/"),
        ("EVO Championship Series", "Las Vegas, Nevada, USA", "na", "North America", "Annual · Summer (Las Vegas Convention Center)",
         "The flagship global fighting-game tournament with thriving BYOC community arenas and Nintendo side-brackets.",
         "https://www.evo.gg/"),
        ("PAX East &amp; PAX West", "Boston, MA &amp; Seattle, WA, USA", "na", "North America", "Annual · Spring &amp; Labor Day Weekend",
         "Community-first gaming conventions packed with Nintendo booths, handheld lounges, classic console freeplay, and tournaments.",
         "https://www.paxsite.com/"),
        ("Tokyo Game Show", "Chiba (Greater Tokyo), Japan", "apac", "Japan &amp; APAC", "Annual · September (Makuhari Messe)",
         "Japan's premier gaming expo showcasing Japanese RPGs, indie Switch 2 titles, hardware peripherals, and collector merch.",
         "https://tgs.nikkeibp.co.jp/tgs/en/"),
        ("EVO Japan", "Tokyo, Japan", "apac", "Japan &amp; APAC", "Annual · Spring (Tokyo Big Sight)",
         "Major Japanese competitive gaming festival with passionate community side-events and Japanese retro arcade culture.",
         "https://www.evojapan.gg/"),
        ("PAX Australia", "Melbourne, Australia", "apac", "Japan &amp; APAC", "Annual · October (MCEC Melbourne)",
         "Australia's biggest gaming community show featuring console freeplay arenas, indie booths, and local Nintendo tournaments.",
         "https://aus.paxsite.com/"),
    ]

    cards_html = []
    for name, city, rcode, rlabel, window, desc, url in events:
        search_blob = f"{name} {city} {rlabel} {window} {desc}".lower()
        cards_html.append(
            f"<article class='ea-card ea-col-6' data-ev-region='{E(rcode)}' data-ev-search='{E(search_blob)}' style='padding:1.25rem;display:flex;flex-direction:column;justify-content:space-between'>"
            f"<div><div class='cf-meta-row'>"
            f"<span class='cf-badge cf-badge--local'>{rlabel}</span>"
            f"<span class='ea-meta'>{E(city)}</span>"
            f"</div>"
            f"<h3 style='margin:.2rem 0 .35rem'>{E(name)}</h3>"
            f"<p style='font-size:.86rem;color:var(--ea-accent,#d9483b);margin:0 0 .45rem;font-weight:600'>{E(window)}</p>"
            f"<p style='color:var(--ea-muted);margin:0 0 .9rem'>{E(desc)}</p></div>"
            f"<div><a class='btn ghost' href='{E(url)}' rel='noopener nofollow' target='_blank'>Official Event &amp; Signup Page &rarr;</a></div>"
            f"</article>"
        )

    events_js = """
<script>
(function(){
  var region = 'all';
  var q = '';
  var btns = document.querySelectorAll('[data-ev-filter]');
  var input = document.getElementById('ev-search-input');
  var cards = document.querySelectorAll('[data-ev-region]');
  var countEl = document.getElementById('ev-count');
  function apply(){
    var shown = 0;
    cards.forEach(function(c){
      var okR = (region === 'all') || (c.getAttribute('data-ev-region') === region);
      var okQ = !q || (c.getAttribute('data-ev-search') || '').indexOf(q) !== -1;
      var vis = okR && okQ;
      c.classList.toggle('cf-hidden', !vis);
      if (vis) shown++;
    });
    if (countEl) countEl.textContent = shown + ' listed local & regional events';
  }
  btns.forEach(function(b){
    b.addEventListener('click', function(){
      region = b.getAttribute('data-ev-filter');
      btns.forEach(function(x){ x.setAttribute('aria-pressed', x===b ? 'true' : 'false'); });
      apply();
    });
  });
  if (input){
    input.addEventListener('input', function(){
      q = (input.value || '').trim().toLowerCase();
      apply();
    });
  }
})();
</script>
""".strip()

    body = [
        EXTRA_STYLE,
        "<section class='ea-bento' aria-label='Local LAN and Tournament Advert Directory overview'>"
        "<div class='ea-card ea-col-8' style='padding:1.5rem clamp(1.1rem,3vw,1.85rem)'>"
        "<span class='ea-kicker'>Layer 06 · Local City Advert &amp; Directory Portal</span>"
        "<h1 style='margin:.35rem 0 .6rem'>Local Nintendo LANs &amp; Tournament Advert Directory</h1>"
        "<p class='ea-deck' style='margin:0 0 1rem;color:var(--ea-muted);max-width:62ch'>"
        "Discover yearly local Nintendo LANs, Smash majors, and city gaming expos across Norway, Europe, North America, "
        "and Japan/APAC. Every listing links straight to the organizer&rsquo;s official external registration page."
        "</p>"
        "<div class='ea-hero-actions'>"
        "<a class='btn' href='#directory-listings'>Search Local Events &rarr;</a>"
        "<a class='btn ghost' href='#submit-listing'>Submit Your Local LAN / Tournament</a>"
        "</div></div>"
        "<div class='panel ea-col-4' style='display:flex;flex-direction:column;justify-content:space-between'>"
        "<div><span class='ea-kicker'>Directory Policy</span>"
        "<h2 style='margin:.35rem 0 .6rem;font-size:1.15rem'>Advert Portal Only — Never a Host</h2>"
        "<p style='color:var(--ea-muted);margin:0'>RR Plays operates strictly as a city advert and discovery directory. "
        "We never host tournaments, run brackets, or collect entry fees—all signups happen directly on each event&rsquo;s official site.</p>"
        "</div>"
        "<div style='margin-top:1rem'><a class='btn' style='width:100%;text-align:center' href='#submit-listing'>List Your City Event &rarr;</a></div>"
        "</div></section>",

        "<section class='sec' id='directory-listings' aria-label='Searchable Event Directory'>"
        "<div class='sec-head'><div>"
        "<span class='ea-kicker'>Filter by Region or City</span>"
        "<h2>Verified Yearly LANs, Expos &amp; Nintendo Tournaments</h2>"
        "</div><span id='ev-count' class='ea-meta'>16 listed local &amp; regional events</span></div>"
        "<div style='display:flex;flex-wrap:wrap;gap:.75rem;align-items:center;justify-content:space-between;margin-bottom:.75rem'>"
        "<div class='cf-pill-row' style='margin:0' role='group' aria-label='Filter events by region'>"
        "<button class='cf-pill' type='button' data-ev-filter='all' aria-pressed='true'>All Regions</button>"
        "<button class='cf-pill' type='button' data-ev-filter='nordics' aria-pressed='false'>Norway &amp; Nordics</button>"
        "<button class='cf-pill' type='button' data-ev-filter='europe' aria-pressed='false'>Europe</button>"
        "<button class='cf-pill' type='button' data-ev-filter='na' aria-pressed='false'>North America</button>"
        "<button class='cf-pill' type='button' data-ev-filter='apac' aria-pressed='false'>Japan &amp; APAC</button>"
        "</div>"
        "<label style='display:block'><span class='sr-only'>Search city or event</span>"
        "<input id='ev-search-input' class='cf-search' type='search' placeholder='Search city, country, or event (e.g. Hamar, Smash, Tokyo)...'></label>"
        "</div>"
        f"<div class='ea-bento'>{''.join(cards_html)}</div>"
        f"{events_js}</section>",

        "<section class='sec' id='submit-listing' aria-label='Submit Your Local LAN or Tournament Listing'>"
        "<div class='panel' style='padding:1.5rem'>"
        "<span class='ea-kicker'>For Local City Organizers &amp; Gaming Clubs</span>"
        "<h2 style='margin:.35rem 0 .5rem'>Submit Your Local LAN / Tournament Listing</h2>"
        "<p style='color:var(--ea-muted);max-width:68ch;margin:0 0 1rem'>"
        "Running a recurring city LAN, university Smash weekly, or regional Nintendo expo? Send us your event name, city, "
        "yearly date window, and official registration URL. Approved community listings are published as directory adverts "
        "linking directly to your official signup page."
        "</p>"
        "<div class='ea-hero-actions'>"
        f"<a class='btn' href='{GH_DISCUSSIONS_URL}' rel='noopener' target='_blank'>Submit Listing via GitHub Discussions &rarr;</a>"
        f"<a class='btn ghost' href='{DISCORD_URL}' rel='noopener' target='_blank'>Post in Discord #local-events</a>"
        f"<a class='btn ghost' href='{X_URL}' rel='noopener' target='_blank'>Tag @RRendalsvik on X</a>"
        "</div></div></section>",

        _spider_strip("/events/"),
    ]

    crumbs = [("Home", f"{P}/"), ("Network", f"{P}/network/"), ("Local LAN & Events", f"{P}/events/")]
    graph = [{
        "@type": "CollectionPage",
        "@id": canonical + "#collection",
        "url": canonical,
        "name": "Local Nintendo LANs & Tournament Advert Directory | RR Plays",
        "description": "Searchable city advert directory of yearly Nintendo LANs, expos, and tournaments linking directly to official external registration pages.",
        "inLanguage": "en",
        "dateModified": build_iso,
        "isPartOf": {"@id": f"{BASE}/#website"},
    }]
    og = B.card("media/cards/home.jpg", "RR Plays Local LAN & Tournament Directory", "Events Directory")
    html = B.page(
        "Local Nintendo LAN & Tournament Advert Directory | RR Plays",
        "Searchable local city advert directory for yearly Nintendo LANs, gaming expos, and tournaments across Norway, Europe, North America, and Japan/APAC.",
        canonical,
        "\n".join(body),
        crumbs,
        og_img=og,
        section="events",
        graph=graph,
    )
    out = HERE / "events" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    B.write(str(out), html)
    return str(out)


# ---------------------------------------------------------------------------
# 5. /travel/index.html — Nintendo Theme Park Travel & Landmarks Hub
# ---------------------------------------------------------------------------
def build_travel_hub() -> str:
    P, BASE, TODAY, E = B.P, B.BASE, B.TODAY, B.E
    canonical = f"{BASE}/travel/"
    build_iso = TODAY.strftime("%Y-%m-%dT%H:%M:%S+01:00")

    parks = [
        ("Super Nintendo World — Universal Studios Japan", "Osaka, Japan", "Layer 07 · Theme Park",
         "The original land featuring Mario Kart: Koopa's Challenge, Yoshi's Adventure, Kinopio's Cafe, and the Donkey Kong Country Mine-Cart Madness expansion. Book Express Passes early for guaranteed timed entry.",
         "https://www.usj.co.jp/web/en/us/areas/super-nintendo-world", "Official USJ Park Tickets &rarr;"),
        ("Super Nintendo World — Universal Epic Universe", "Orlando, Florida, USA", "Layer 07 · Theme Park",
         "North America's largest Nintendo land inside Universal Epic Universe, combining Super Mario Land and Donkey Kong Country with full Power-Up Band interactivity.",
         "https://www.universalorlando.com/web/en/us/theme-parks/epic-universe/super-nintendo-world", "Official Orlando Park Tickets &rarr;"),
        ("Super Nintendo World — Universal Studios Hollywood", "Los Angeles, California, USA", "Layer 07 · Theme Park",
         "West Coast home of Mario Kart: Bowser's Challenge, Power-Up Band key challenges, and Toadstool Cafe—ideal for a 1-day Southern California itinerary.",
         "https://www.universalstudioshollywood.com/web/en/us/things-to-do/lands/super-nintendo-world", "Official Hollywood Park Tickets &rarr;"),
        ("Nintendo Museum Kyoto", "Uji, Kyoto, Japan", "Layer 08 · Official Landmark",
         "Built on Nintendo's historic Uji Ogura plant, featuring every console generation, giant interactive controller exhibits, Hanafuda workshops, and exclusive museum merchandise. Tickets use an advance monthly lottery.",
         "https://museum.nintendo.com/en/index.html", "Official Museum Ticket Lottery &rarr;"),
    ]
    park_cards = "".join(
        f"<article class='ea-card ea-col-6' style='padding:1.3rem;display:flex;flex-direction:column;justify-content:space-between'>"
        f"<div><div class='cf-meta-row'><span class='cf-badge cf-badge--glob'>{badge}</span><span class='ea-meta'>{loc}</span></div>"
        f"<h3 style='margin:.2rem 0 .45rem'>{name}</h3>"
        f"<p style='color:var(--ea-muted);margin:0 0 .95rem'>{desc}</p></div>"
        f"<div><a class='btn ghost' href='{url}' rel='noopener nofollow' target='_blank'>{cta}</a></div>"
        f"</article>"
        for name, loc, badge, desc, url, cta in parks
    )

    stores = [
        ("Nintendo TOKYO", "Shibuya PARCO 6F, Tokyo, Japan", "First official store in Japan; shares the floor with Pokémon Center Shibuya and Capcom Store.", "https://www.nintendo.com/jp/officialstore/index.html"),
        ("Nintendo OSAKA", "Daimaru Umeda 13F, Osaka, Japan", "Largest Japanese flagship store—easy to pair with a Universal Studios Japan trip.", "https://www.nintendo.com/jp/officialstore/index.html"),
        ("Nintendo KYOTO", "Kyoto Takashimaya S.C. 7F, Kyoto, Japan", "Iconic giant Mario warp-pipe rooftop photo spot; minutes from transit to Uji's Nintendo Museum.", "https://www.nintendo.com/jp/officialstore/index.html"),
        ("Nintendo NEW YORK", "10 Rockefeller Plaza, New York, NY, USA", "Two-story Midtown landmark with museum-case hardware history, Switch 2 demo kiosks, and exclusives.", "https://www.nintendo.com/us/retail-locations/new-york/"),
        ("Nintendo SAN FRANCISCO", "Union Square, San Francisco, CA, USA", "West Coast flagship retail destination featuring exclusive California-edition apparel and hardware.", "https://www.nintendo.com/us/retail-locations/san-francisco/"),
    ]
    store_rows = "".join(
        f"<tr><td><strong>{s}</strong></td><td>{loc}</td><td>{note}</td>"
        f"<td><a class='btn ghost' href='{url}' rel='noopener nofollow' target='_blank'>Store Info &rarr;</a></td></tr>"
        for s, loc, note, url in stores
    )

    partners = [
        ("Hotels Near Parks &amp; Stores", "Compare Osaka Bay, Kyoto Station, Orlando I-Drive, and Midtown NYC stays directly with established hotel booking partners.", "https://www.booking.com/", "Compare Partner Hotels &rarr;"),
        ("International &amp; Regional Flights", "Search flexible multi-city fares (e.g., Oslo &rarr; Osaka/Tokyo or Orlando) via major flight comparison partners.", "https://www.skyscanner.net/", "Search Partner Flights &rarr;"),
        ("Car Rentals &amp; Airport Transfers", "Ideal for Universal Orlando and Hollywood trips; book directly through global rental comparison partners.", "https://www.rentalcars.com/", "Compare Car Rentals &rarr;"),
        ("Park Tickets &amp; Japan Rail Passes", "Reserve official Universal Express Passes, airport rail transfers, and local activities through verified ticketing partners.", "https://www.klook.com/", "Browse Park &amp; Rail Passes &rarr;"),
    ]
    partner_cards = "".join(
        f"<article class='ea-card ea-col-6' style='padding:1.25rem;display:flex;flex-direction:column;justify-content:space-between'>"
        f"<div><span class='ea-kicker'>External Partner Booking · Zero Manual Handling</span>"
        f"<h3 style='margin:.35rem 0 .45rem'>{t}</h3>"
        f"<p style='color:var(--ea-muted);margin:0 0 .9rem'>{d}</p></div>"
        f"<div><a class='btn ghost' href='{u}' rel='noopener nofollow sponsored' target='_blank'>{cta}</a></div>"
        f"</article>"
        for t, d, u, cta in partners
    )

    body = [
        EXTRA_STYLE,
        "<section class='ea-bento' aria-label='Nintendo Theme Park Travel and Landmarks Hub'>"
        "<div class='ea-card ea-col-8' style='padding:1.5rem clamp(1.1rem,3vw,1.85rem)'>"
        "<span class='ea-kicker'>Layers 07 &amp; 08 · Theme Parks, Museum &amp; Flagship Stores</span>"
        "<h1 style='margin:.35rem 0 .6rem'>Nintendo Theme Park Travel, Museum Kyoto &amp; Flagship Store Guide</h1>"
        "<p class='ea-deck' style='margin:0 0 1rem;color:var(--ea-muted);max-width:62ch'>"
        "Plan your bucket-list trip to Super Nintendo World (Osaka, Orlando, Hollywood), the Nintendo Museum in Kyoto, "
        "and all five official Nintendo Flagship Stores—with direct official ticket links and trusted external travel partners."
        "</p>"
        "<div class='ea-hero-actions'>"
        "<a class='btn' href='#parks-museum'>Parks &amp; Museum &rarr;</a>"
        "<a class='btn ghost' href='#flagship-stores'>5 Flagship Stores</a>"
        "<a class='btn ghost' href='#booking-partners'>Hotels, Flights &amp; Tickets</a>"
        "</div></div>"
        "<div class='panel ea-col-4' style='display:flex;flex-direction:column;justify-content:space-between'>"
        "<div><span class='ea-kicker'>Travel Companion Architecture</span>"
        "<h2 style='margin:.35rem 0 .6rem;font-size:1.15rem'>Direct Partner Links · Zero Agency Overhead</h2>"
        "<p style='color:var(--ea-muted);margin:0'>RR Plays publishes independent visitor guides and links straight to official park portals and licensed external booking partners. We never sell packages, hold client funds, or act as a travel agency.</p>"
        "</div></div></section>",

        "<section class='sec' id='parks-museum' aria-label='Super Nintendo World and Nintendo Museum Kyoto'>"
        "<div class='sec-head'><div><span class='ea-kicker'>Layer 07 &amp; Layer 08 Destinations</span><h2>Super Nintendo World Parks &amp; Nintendo Museum Kyoto</h2></div></div>"
        f"<div class='ea-bento'>{park_cards}</div></section>",

        "<section class='sec' id='flagship-stores' aria-label='Official Nintendo Flagship Stores'>"
        "<div class='sec-head'><div><span class='ea-kicker'>Official Retail Landmarks</span><h2>All 5 Official Nintendo Flagship Stores</h2></div></div>"
        "<div class='panel cf-table-wrap'><table class='cf-table'>"
        "<thead><tr><th>Store</th><th>Location</th><th>Visitor Tip</th><th>Official Link</th></tr></thead>"
        f"<tbody>{store_rows}</tbody></table></div></section>",

        "<section class='sec' id='booking-partners' aria-label='External Partner Travel Booking'>"
        "<div class='sec-head'><div><span class='ea-kicker'>Transparent Partner Links</span><h2>Book Hotels, Flights, Car Rentals &amp; Park Passes</h2></div></div>"
        "<div class='cf-notice'><strong>Partner Disclosure:</strong> Links below connect directly to established external booking partners and official park portals. All reservations, payments, and customer support are handled directly by the booking provider.</div>"
        f"<div class='ea-bento'>{partner_cards}</div></section>",

        _spider_strip("/travel/"),
    ]

    crumbs = [("Home", f"{P}/"), ("Network", f"{P}/network/"), ("Theme Park Travel", f"{P}/travel/")]
    graph = [{
        "@type": "CollectionPage",
        "@id": canonical + "#collection",
        "url": canonical,
        "name": "Nintendo Theme Park Travel, Museum Kyoto & Flagship Stores | RR Plays",
        "description": "Independent travel companion for Super Nintendo World (Osaka, Orlando, Hollywood), Nintendo Museum Kyoto, and official Nintendo Flagship Stores.",
        "inLanguage": "en",
        "dateModified": build_iso,
        "isPartOf": {"@id": f"{BASE}/#website"},
    }]
    og = B.card("media/cards/home.jpg", "RR Plays Nintendo Travel & Landmarks Hub", "Travel Hub")
    html = B.page(
        "Super Nintendo World, Nintendo Museum Kyoto & Flagship Stores Guide | RR Plays",
        "Plan your trip to Super Nintendo World (Osaka, Orlando, Hollywood), Nintendo Museum Kyoto, and all 5 official Nintendo Flagship Stores via direct external booking partners.",
        canonical,
        "\n".join(body),
        crumbs,
        og_img=og,
        section="travel",
        graph=graph,
    )
    out = HERE / "travel" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    B.write(str(out), html)
    return str(out)


# ---------------------------------------------------------------------------
# 6. /network/index.html — Full 19-Layer Spiderweb Directory Portal
# ---------------------------------------------------------------------------
def build_network_hub() -> str:
    P, BASE, TODAY, E = B.P, B.BASE, B.TODAY, B.E
    canonical = f"{BASE}/network/"
    build_iso = TODAY.strftime("%Y-%m-%dT%H:%M:%S+01:00")

    layers = [
        ("Layer 01", "Main Flagship Editorial Hub", "global", "Global (Large/Heavy)", "RR Plays Core",
         "Daily Switch 2 coverage, rotating news showcase, franchise hubs, and Playstyle Quiz funnel.", f"{P}/", "Open Main Hub &rarr;"),
        ("Layer 02", "Retro Hub &amp; Community Forum", "global", "Global (Large/Heavy)", "Core Family",
         "NSO Classics (NES to GameCube on Switch 2), collector authentication guides, and community forum boards.", f"{P}/retro/", "Open Retro Hub &rarr;"),
        ("Layer 03", "Nintendo Rumor Reliability Desk", "global", "Global (Large/Heavy)", "Core Family",
         "Tier-graded Verified / Unconfirmed / Debunked Nintendo Switch 2 ledger (zero forum).", f"{P}/rumors/", "Open Rumor Desk &rarr;"),
        ("Layer 04", "Community Pulse &amp; Creator Buzz", "global", "Global (Large/Heavy)", "Core Family",
         "Positive creator spotlights, speedrun highlights, and indie dev breakthroughs (zero forum).", f"{P}/pulse/", "Open Pulse Hub &rarr;"),
        ("Layer 05", "Official Switch 2 Gear &amp; GameChat Camera", "continental", "Continental (Voltage/Region)", "Hardware &amp; Gear",
         "Verified Switch 2 peripherals, 25k-char GameChat Camera review, and regional voltage-matched docks/chargers.", f"{P}/gear/", "Open Gear Hub &rarr;"),
        ("Layer 06", "Local City LAN &amp; Tournament Adverts", "local", "Local (Fast-Ship)", "City Directory",
         "Searchable regional directory of yearly Nintendo LANs and expos linking to official external signups.", f"{P}/events/", "Open Events Directory &rarr;"),
        ("Layer 07", "Super Nintendo World Theme Park Travel", "global", "Global (Large/Heavy)", "Travel Partners",
         "Osaka, Orlando, and Hollywood visitor guides routed to licensed hotel, flight, and park-ticket partners.", f"{P}/travel/#parks-museum", "Open Park Guides &rarr;"),
        ("Layer 08", "Nintendo Museum Kyoto &amp; Flagship Stores", "global", "Global (Large/Heavy)", "Landmarks",
         "Uji Museum lottery timing plus Tokyo, Osaka, Kyoto, New York, and San Francisco flagship store tips.", f"{P}/travel/#flagship-stores", "Open Landmarks &rarr;"),
        ("Layer 09", "Switch 2 Accessories &amp; MicroSD Express", "local", "Local (Fast-Ship)", "Fast-Ship Partners",
         "Cases, tempered glass, thumb grips, USB-C cables, and licensed microSD Express via fast local retailers.", f"{P}/accessories/", "Open Accessories &rarr;"),
        ("Layer 10", "Pro Capture, Monitors &amp; Creator Desk Gear", "continental", "Continental (Voltage/Region)", "Studio Hardware",
         "4K60 HDR capture cards, 120Hz VRR OLED displays, and XLR/USB-C mics matched to EU/US/JP power specs.", f"{P}/gear/#pro-equipment", "Open Pro Setup &rarr;"),
        ("Layer 11", "Collector Editions, amiibo &amp; Imports", "continental", "Continental (Voltage/Region)", "Collector Partners",
         "Limited Switch 2 consoles, Zelda 40th editions, and regional physical releases via verified retailers.", f"{P}/collecting/", "Open Collecting Hub &rarr;"),
        ("Layer 12", "Verified eShop &amp; Retail Deal Radar", "local", "Local (Fast-Ship)", "Regional Deals",
         "Curated price drops, digital gift cards, and regional retail discounts with zero manual fulfillment.", f"{P}/deals/", "Open Deals Hub &rarr;"),
        ("Layer 13", "Release Calendar &amp; Pre-Order Windows", "local", "Local (Fast-Ship)", "Launch Tracker",
         "Confirmed 2026–2027 Switch 2 release dates, pre-order links, and launch-week checklists.", f"{P}/releases/", "Open Releases &rarr;"),
        ("Layer 14", "Franchise Deep-Dive Hubs (7 Series)", "global", "Global (Large/Heavy)", "Evergreen Guides",
         "Dedicated hubs for Mario, Zelda, Pokémon, Metroid, Donkey Kong, Kirby, Mega Man, and Castlevania.", f"{P}/guides/", "Open Guides &rarr;"),
        ("Layer 15", "Performance Benchmarks &amp; Frame Tests", "global", "Global (Large/Heavy)", "Technical Lab",
         "Docked vs. handheld resolution, 60fps/120fps patch checks, and GameChat capture comparisons.", f"{P}/benchmarks/", "Open Benchmarks &rarr;"),
        ("Layer 16", "Global Country Hubs (Multilingual)", "continental", "Continental (Voltage/Region)", "International",
         "Regional language portals, local pricing context, and country-specific Switch 2 buying guides.", f"{P}/global/", "Open Global Hubs &rarr;"),
        ("Layer 17", "Lunar Base Satire &amp; Commentary", "global", "Global (Large/Heavy)", "Satire Desk",
         "Lighthearted off-world Nintendo commentary and humor dispatches kept cleanly separate from news.", f"{P}/lunar-base/", "Open Lunar Base &rarr;"),
        ("Layer 18", "Interactive Playstyle Quiz &amp; Funnels", "local", "Local (Fast-Ship)", "Conversion Layer",
         "Personalized Switch 2 game and accessory matcher routing players into curated lanes and newsletters.", f"{P}/quiz/", "Take Playstyle Quiz &rarr;"),
        ("Layer 19", "Social, Video &amp; Discord Community Web", "global", "Global (Large/Heavy)", "Distribution Layer",
         "Live X dispatches (@RRendalsvik), YouTube video shelf, and Discord community channels.", f"{P}/videos/", "Open Video Shelf &rarr;"),
    ]

    tier_badge = {
        "local": "cf-badge--local",
        "continental": "cf-badge--cont",
        "global": "cf-badge--glob",
    }

    cards_html = []
    for num, title, tier_key, tier_label, group, desc, href, cta in layers:
        cards_html.append(
            f"<article class='ea-card ea-col-4' data-layer-tier='{E(tier_key)}' style='padding:1.2rem;display:flex;flex-direction:column;justify-content:space-between'>"
            f"<div><div class='cf-meta-row'>"
            f"<span class='cf-badge'>{E(num)}</span>"
            f"<span class='cf-badge {tier_badge[tier_key]}'>{E(tier_label)}</span>"
            f"</div>"
            f"<span class='ea-kicker'>{E(group)}</span>"
            f"<h3 style='margin:.25rem 0 .4rem;font-size:1.08rem'>{title}</h3>"
            f"<p style='color:var(--ea-muted);margin:0 0 .9rem;font-size:.93rem'>{desc}</p></div>"
            f"<div><a class='btn ghost' href='{E(href)}'>{cta}</a></div>"
            f"</article>"
        )

    net_js = """
<script>
(function(){
  var btns = document.querySelectorAll('[data-tier-filter]');
  var cards = document.querySelectorAll('[data-layer-tier]');
  btns.forEach(function(b){
    b.addEventListener('click', function(){
      var t = b.getAttribute('data-tier-filter');
      btns.forEach(function(x){ x.setAttribute('aria-pressed', x===b ? 'true' : 'false'); });
      cards.forEach(function(c){
        c.classList.toggle('cf-hidden', t !== 'all' && c.getAttribute('data-layer-tier') !== t);
      });
    });
  });
})();
</script>
""".strip()

    body = [
        EXTRA_STYLE,
        "<section class='ea-bento' aria-label='19-Layer Spiderweb Directory Portal'>"
        "<div class='ea-card ea-col-8' style='padding:1.5rem clamp(1.1rem,3vw,1.85rem)'>"
        "<span class='ea-kicker'>Master Architecture · Layers 01–19 · Zero Manual Handling</span>"
        "<h1 style='margin:.35rem 0 .6rem'>RR Plays 19-Layer Spiderweb Network &amp; Commerce Portal</h1>"
        "<p class='ea-deck' style='margin:0 0 1rem;color:var(--ea-muted);max-width:62ch'>"
        "Every editorial hub, community channel, local event directory, travel guide, and partner commerce layer in one "
        "orderly index—organized by Local (fast-ship), Continental (voltage/region), and Global (large/heavy) fulfillment "
        "with 100% partner-handled shipping and zero warehousing."
        "</p>"
        "<div class='ea-hero-actions'>"
        "<a class='btn' href='#layer-directory'>Browse All 19 Layers &rarr;</a>"
        f"<a class='btn ghost' href='{P}/retro/'>Retro Hub + Forum</a>"
        f"<a class='btn ghost' href='{P}/events/'>Local LANs</a>"
        f"<a class='btn ghost' href='{P}/travel/'>Theme Park Travel</a>"
        "</div></div>"
        "<div class='panel ea-col-4' style='display:flex;flex-direction:column;justify-content:space-between'>"
        "<div><span class='ea-kicker'>Fulfillment Tier Legend</span>"
        "<h2 style='margin:.35rem 0 .6rem;font-size:1.15rem'>Zero-Manual-Handling Partner Model</h2>"
        "<ul style='margin:0;padding-left:1.1rem;color:var(--ea-muted);line-height:1.7'>"
        "<li><span class='cf-badge cf-badge--local'>Local</span> Fast-ship accessories, regional deals &amp; city adverts</li>"
        "<li><span class='cf-badge cf-badge--cont'>Continental</span> Voltage/region-matched hardware &amp; country hubs</li>"
        "<li><span class='cf-badge cf-badge--glob'>Global</span> Editorial cores, travel partners &amp; worldwide directories</li>"
        "</ul></div></div></section>",

        "<section class='sec' id='layer-directory' aria-label='All 19 Network Layers'>"
        "<div class='sec-head'><div><span class='ea-kicker'>Complete Directory Index</span><h2>All 19 Layers (Filter by Fulfillment Tier)</h2></div></div>"
        "<div class='cf-pill-row' role='group' aria-label='Filter 19 layers by fulfillment tier'>"
        "<button class='cf-pill' type='button' data-tier-filter='all' aria-pressed='true'>All 19 Layers</button>"
        "<button class='cf-pill' type='button' data-tier-filter='local' aria-pressed='false'>Local (Fast-Ship)</button>"
        "<button class='cf-pill' type='button' data-tier-filter='continental' aria-pressed='false'>Continental (Voltage/Region)</button>"
        "<button class='cf-pill' type='button' data-tier-filter='global' aria-pressed='false'>Global (Large/Heavy)</button>"
        "</div>"
        f"<div class='ea-bento'>{''.join(cards_html)}</div>"
        f"{net_js}</section>",

        _social_funnel_bar(),
    ]

    crumbs = [("Home", f"{P}/"), ("19-Layer Network Portal", f"{P}/network/")]
    graph = [{
        "@type": "CollectionPage",
        "@id": canonical + "#collection",
        "url": canonical,
        "name": "RR Plays 19-Layer Spiderweb Network & Commerce Portal",
        "description": "Master directory of all 19 RR Plays Nintendo network layers indexed by Local, Continental, and Global partner fulfillment tiers.",
        "inLanguage": "en",
        "dateModified": build_iso,
        "isPartOf": {"@id": f"{BASE}/#website"},
    }]
    og = B.card("media/cards/home.jpg", "RR Plays 19-Layer Network Portal", "19-Layer Portal")
    html = B.page(
        "19-Layer Spiderweb Network & Commerce Portal | RR Plays",
        "Master directory indexing all 19 RR Plays Nintendo hubs, Core Family networks, Local LAN directory, theme park travel guides, and partner commerce tiers.",
        canonical,
        "\n".join(body),
        crumbs,
        og_img=og,
        section="network",
        graph=graph,
    )
    out = HERE / "network" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    B.write(str(out), html)
    return str(out)


def build_sitemap_network() -> str:
    today = B.TODAY.strftime("%Y-%m-%d")
    urls = [
        f"{B.BASE}/retro/",
        f"{B.BASE}/rumors/",
        f"{B.BASE}/pulse/",
        f"{B.BASE}/events/",
        f"{B.BASE}/travel/",
        f"{B.BASE}/network/",
    ]
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for u in urls:
        lines.append(
            f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>daily</changefreq><priority>0.9</priority></url>"
        )
    lines.append("</urlset>\n")
    out = HERE / "sitemap-network.xml"
    B.write(str(out), "\n".join(lines))
    return str(out)


def main() -> int:
    outputs = [
        build_retro_hub(),
        build_rumors_hub(),
        build_pulse_hub(),
        build_events_hub(),
        build_travel_hub(),
        build_network_hub(),
        build_sitemap_network(),
    ]
    for p in outputs:
        print(f"BUILT {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
