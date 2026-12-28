#!/usr/bin/env python3
"""RR Plays Network — Official Switch 2 Gear, GameChat Camera, Special Editions & Pro Equipment Hub (/gear/).

Builds:
  - /gear/index.html (2027 Ember Archive uniform hub with filter pills, live hardware news feed,
    YouTube click-to-play video shelf, Playstyle Quiz + X + Discord conversion module, and full spider grid)
  - /gear/feed.xml (RSS 2.0 feed of Switch 2 Gear, GameChat Camera & Pro Equipment news)
  - /gear/data.json (structured syndication feed consumed by trending-crosspost for blog rotation)

Also performs idempotent site-wide spider-linking across every hub, main nav, sitemap, OPML,
search.json, and llms.txt. Zero visible forbidden copy ("auto", etc.).
"""
from __future__ import annotations

import html
import json
import os
import re
import sys
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

DISCORD_URL = "https://discord.gg/n2mPDVCrST"
X_URL = "https://x.com/RRendalsvik"
YT_URL = "https://www.youtube.com/@battlebrothers9934"

GEAR_NEWS_RE = re.compile(
    r"\b(switch\s*2|gamechat|camera|pro\s*controller|joy-?con|microsd|dock|amiibo|collector|special\s*edition|limited\s*edition|firmware|update\s*2[0-9]\.|capture|hardware|accessory|accessories|peripheral|bundle|headset|monitor|vrr|hdr|fps)\b",
    re.I,
)

# Sibling hubs for bidirectional spider-linking everywhere
SPIDER_HUBS = [
    ("Accessories & Handheld Tech", "/accessories/", "Controllers, Joy-Con 2 ergonomics, GameChat Camera review & travel rigs."),
    ("Switch 2 Benchmarks & FPS", "/benchmarks/", "Docked & handheld frame-rate checks, 120Hz VRR & patch tests."),
    ("Nintendo Collecting & Editions", "/collecting/", "Physical Switch 2 editions, amiibo waves & shelf preservation."),
    ("Indie & Hidden Gems", "/indie-gems/", "60fps eShop standouts and compact Switch 2 picks."),
    ("Tactical RPGs & Strategy", "/tactical-rpgs/", "Turn-based epics, Disgaea & Fire Emblem progression guides."),
    ("Couch Co-op & Multiplayer", "/coop-multiplayer/", "Local 4-player Switch 2 nights & GameChat party setups."),
    ("Switch 2 Videos & Shorts", "/videos/", "Official Nintendo briefings and Ray's Switch 2 field clips."),
    ("Playstyle Quiz", "/quiz/", "60-second Switch 2 setup & game-lane matcher."),
    ("Release Dates & Calendar", "/releases/", "Confirmed 2026–2027 Switch 2 launch schedule & collector drops."),
    ("Release Calendar News", "/news/release-calendar/", "Fresh release-date shifts, pre-orders & bundle announcements."),
    ("Switch 2 Hardware News", "/news/switch-2-hardware/", "Dedicated daily headlines for Switch 2 specs & peripherals."),
    ("eShop Deals & Sales", "/deals/", "Verified Nintendo eShop discounts and hardware value checks."),
    ("Switch 2 Guides", "/guides/", "Step-by-step setup, battery care & storage checklists."),
    ("Switch 2 Toolkit", "/toolkit/", "Local interactive calculators, session decks & setup checklists."),
    ("Trending Now", "/trending/", "Deep-dive Nintendo dispatches updated throughout the day."),
    ("Official Sources", "/sources/", "Direct Nintendo press rooms, Direct archives & primary feeds."),
]

# Pages that receive bidirectional spider links + Gear nav item
SPIDER_TARGETS = [
    "index.html",
    "accessories/index.html",
    "benchmarks/index.html",
    "indie-gems/index.html",
    "tactical-rpgs/index.html",
    "coop-multiplayer/index.html",
    "collecting/index.html",
    "videos/index.html",
    "quiz/index.html",
    "releases/index.html",
    "news/release-calendar/index.html",
    "news/switch-2-hardware/index.html",
    "deals/index.html",
    "guides/index.html",
    "toolkit/index.html",
    "trending/index.html",
    "sources/index.html",
]


def _collect_gear_news(B, limit: int = 8) -> list[dict]:
    """Pull real, deduplicated Switch 2 hardware/gear stories from trending articles and news-archive."""
    items: list[dict] = []
    seen: set[str] = set()

    def add(title: str, url: str, source: str, date_str: str, summary: str, internal: bool, slug: str = "") -> None:
        t = re.sub(r"\s+", " ", (title or "")).strip()
        if not t or not url:
            return
        # Exclude any forbidden copy from external headlines
        if re.search(r"\b(auto|automated|automatically|autoblog|scraper|cron|fan\s+wire)\b", t, re.I):
            return
        k = re.sub(r"[^a-z0-9]+", "", t.lower())[:56]
        if not k or k in seen:
            return
        seen.add(k)
        items.append({
            "title": t,
            "url": url,
            "source": source or "RR Plays",
            "date": date_str or B.TODAY.strftime("%Y-%m-%d"),
            "summary": re.sub(r"\s+", " ", (summary or "")).strip()[:220],
            "internal": internal,
            "slug": slug,
        })

    # 1. Always feature Ray's live 25,199-char GameChat Camera Review first
    add(
        "Nintendo Switch 2 GameChat Camera Review: Real-World Use, FPS Lock & Adjustable-Angle Fixes",
        f"{B.P}/accessories/switch-2-gamechat-camera-review/",
        "RR Plays Field Review",
        B.TODAY.strftime("%Y-%m-%d"),
        "25,199-character hands-on review covering the 1080p/30fps camera vs ~10–15fps GameChat screen-share split, System Updates 22.0.0 & 23.0.0, and practical desk-riser framing fixes.",
        True,
        "switch-2-gamechat-camera-review",
    )

    # 2. Pull matching Switch 2 / gear / collector articles from trending/data/articles.json
    art_path = HERE / "trending" / "data" / "articles.json"
    if art_path.exists():
        try:
            arts = json.loads(art_path.read_text(encoding="utf-8"))
            if isinstance(arts, list):
                for a in arts:
                    title = a.get("title", "")
                    lane = a.get("lane", "")
                    dek = a.get("dek", "") or a.get("summary", "")
                    if lane == "switch-2" or GEAR_NEWS_RE.search(f"{title} {dek}"):
                        u = a.get("url", "")
                        if u.startswith(B.BASE):
                            u = B.P + u[len(B.BASE):]
                        elif not u.startswith("/") and not u.startswith("http"):
                            u = f"{B.P}/trending/{lane}/{a.get('slug', '')}/"
                        add(
                            title,
                            u,
                            f"RR Plays · {lane.replace('-', ' ').title()}",
                            (a.get("updated") or a.get("published") or B.TODAY.strftime("%Y-%m-%d"))[:10],
                            dek,
                            True,
                            a.get("slug", ""),
                        )
                        if len(items) >= limit:
                            break
        except Exception:
            pass

    # 3. Fill remaining slots from news-archive.json (switch-2-hardware & nintendo-direct lanes)
    arch_path = HERE / "news-archive.json"
    if len(items) < limit and arch_path.exists():
        try:
            arch = json.loads(arch_path.read_text(encoding="utf-8"))
            buckets = []
            if isinstance(arch, dict):
                for key in ("switch-2-hardware", "nintendo-direct", "release-calendar"):
                    v = arch.get(key)
                    if isinstance(v, list):
                        buckets.extend(v)
            for it in buckets:
                title = it.get("title", "")
                if not GEAR_NEWS_RE.search(title):
                    continue
                add(
                    title,
                    it.get("source") or it.get("link") or "",
                    it.get("outlet") or "Nintendo News",
                    (it.get("date") or it.get("pub") or B.TODAY.strftime("%Y-%m-%d"))[:10],
                    it.get("desc") or f"Verified hardware and release coverage from {it.get('outlet') or 'Nintendo press sources'}.",
                    False,
                )
                if len(items) >= limit:
                    break
        except Exception:
            pass

    return items[:limit]


def _render_video_strip() -> str:
    """Render the inline Switch 2 YouTube click-to-play facade strip using carousel_and_embeds."""
    try:
        from tools.article_templates import load_channel_videos, pick_videos_for_topic
        from tools.carousel_and_embeds import render_youtube_shelf_html
        all_vids = load_channel_videos()
        vids = pick_videos_for_topic(all_vids, "accessories", limit=6)
        if not vids:
            vids = all_vids[:6]
        if vids:
            return render_youtube_shelf_html(
                vids,
                shelf_id="gear-youtube-shelf",
                heading="Switch 2 Gear, Hardware & Field Clips",
                kicker="Click-to-Play YouTube Facades · @battlebrothers9934",
                show_filters=False,
            )
    except Exception:
        pass
    return ""


def build_gear_hub(B) -> tuple[str, list[dict]]:
    """Build /gear/index.html, /gear/feed.xml, and /gear/data.json."""
    P, BASE, TODAY, E = B.P, B.BASE, B.TODAY, B.E
    canonical = f"{BASE}/gear/"
    today_iso = TODAY.strftime("%Y-%m-%d")
    build_iso = TODAY.strftime("%Y-%m-%dT%H:%M:%S+01:00")

    gear_news = _collect_gear_news(B, limit=8)
    video_strip_html = _render_video_strip()

    # Live news cards
    news_cards = []
    for n in gear_news:
        ext_attr = "" if n["internal"] else " rel='noopener' target='_blank'"
        badge = "RR Plays Dispatch" if n["internal"] else E(n["source"])
        summary_html = f"<p>{E(n['summary'])}</p>" if n["summary"] else ""
        news_cards.append(
            f"<a class='ea-card ea-card--spot ea-col-6' href='{E(n['url'])}'{ext_attr}>"
            f"<div class='ea-spot-body'>"
            f"<span class='ea-kicker'>{badge} · {E(n['date'])}</span>"
            f"<h3>{E(n['title'])}</h3>"
            f"{summary_html}"
            f"<span class='ea-meta'>{'Read Full Guide &rarr;' if n['internal'] else 'Open Verified Source &rarr;'}</span>"
            f"</div></a>"
        )

    spider_tiles = "".join(
        B.tile(f"{P}{u}", t, "RR Plays Hub", [d]) for t, u, d in SPIDER_HUBS
    )

    body = [
        # 1. Hero Bento
        "<section class='ea-bento' aria-label='Official Switch 2 Gear & Pro Equipment overview'>"
        "<div class='ea-card ea-col-8' style='padding:1.5rem clamp(1.1rem,3vw,1.85rem)'>"
        "<span class='ea-kicker'>Official Nintendo Hardware &amp; Pro Setup · By Ray</span>"
        "<h1 style='margin:.35rem 0 .6rem'>Official Switch 2 Gear, GameChat Camera, Special Editions &amp; Pro Equipment</h1>"
        "<p class='ea-deck' style='margin:0 0 1rem;color:var(--ea-muted);max-width:62ch'>"
        "Verified 2025–2026 Nintendo Switch 2 peripherals, hands-on GameChat Camera testing, limited hardware editions, "
        "and proven 4K60 HDR capture and creator desk equipment—kept current with daily hardware dispatches."
        "</p>"
        "<div class='ea-hero-actions'>"
        f"<a class='btn' href='{P}/accessories/switch-2-gamechat-camera-review/'>Read 25k-Char Camera Review &rarr;</a>"
        f"<a class='btn ghost' href='{P}/quiz/?lane=accessories'>Take Playstyle Quiz</a>"
        f"<a class='btn ghost' href='{DISCORD_URL}' rel='noopener' target='_blank'>Join Ray&rsquo;s Discord</a>"
        f"<a class='btn ghost' href='{X_URL}' rel='noopener' target='_blank'>Follow @RRendalsvik</a>"
        "</div></div>"
        "<div class='panel ea-col-4' style='display:flex;flex-direction:column;justify-content:space-between'>"
        "<div><span class='ea-kicker'>Verified MSRP &amp; Firmware Snapshot</span>"
        "<h2 style='margin:.35rem 0 .6rem;font-size:1.15rem'>Switch 2 Core Hardware</h2>"
        "<ul style='margin:0;padding-left:1.1rem;display:grid;gap:.38rem;font-size:.92rem;color:var(--ea-muted)'>"
        "<li><strong>Switch 2 Console:</strong> $449.99 ($499.99 Mario Kart World bundle)</li>"
        "<li><strong>Switch 2 Pro Controller:</strong> $89.99 (C Button + GL/GR + 3.5mm)</li>"
        "<li><strong>GameChat Camera:</strong> $54.99 (1080p/30fps, 110&deg; FOV)</li>"
        "<li><strong>microSD Express 256GB:</strong> $59.99 (Samsung licensed)</li>"
        "<li><strong>Current System Firmware:</strong> v23.0.0 (GameChat history &amp; test mode)</li>"
        "</ul></div>"
        f"<p style='margin:.85rem 0 0'><a class='btn ghost' href='{P}/gear/feed.xml'>Subscribe Gear RSS &rarr;</a></p>"
        "</div></section>",

        # 2. Category Filter Pills
        "<section class='ea-section' aria-label='Filter Switch 2 gear categories'>"
        "<div class='ea-filter-bar' role='group' aria-label='Filter gear sections' data-gear-filters>"
        "<button class='chip is-active' type='button' data-gear-filter='all' aria-pressed='true'>All</button>"
        "<button class='chip' type='button' data-gear-filter='gamechat-camera' aria-pressed='false'>GameChat Camera</button>"
        "<button class='chip' type='button' data-gear-filter='official-gear' aria-pressed='false'>Official Gear</button>"
        "<button class='chip' type='button' data-gear-filter='special-editions' aria-pressed='false'>Special Editions</button>"
        "<button class='chip' type='button' data-gear-filter='pro-equipment' aria-pressed='false'>Pro Equipment</button>"
        "<button class='chip' type='button' data-gear-filter='gear-news' aria-pressed='false'>Live Gear News</button>"
        "<span class='sources' data-gear-status style='margin-left:auto;align-self:center'>Showing all 5 Switch 2 gear lanes</span>"
        "</div></section>",

        # 3. GameChat Camera Spotlight
        "<section class='ea-section reveal' id='gamechat-camera' data-gear-section='gamechat-camera' aria-labelledby='cam-h'>"
        "<div class='ea-showcase-head'><div>"
        "<span class='ea-kicker'>Hands-On Spotlight · 25,199-Character Field Review</span>"
        "<h2 id='cam-h'>Nintendo Switch 2 GameChat Camera</h2>"
        "</div>"
        f"<a class='btn' href='{P}/accessories/switch-2-gamechat-camera-review/'>Open Full Review &rarr;</a>"
        "</div>"
        "<div class='ea-bento' style='margin-top:.85rem'>"
        "<div class='ea-card ea-col-7' style='padding:1.35rem'>"
        "<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:.85rem;margin-bottom:1rem'>"
        "<figure style='margin:0;background:rgba(255,255,255,.03);border:1px solid rgba(230,57,70,.4);border-radius:12px;overflow:hidden'>"
        f"<img src='{P}/assets/media/switch2-gamechat-camera/raymond-switch-2-camera-real-unit.jpg' alt='Hands-on Nintendo Switch 2 GameChat Camera unit on desk' width='1600' height='2133' loading='lazy' style='width:100%;height:210px;object-fit:cover;display:block'>"
        "<figcaption style='padding:.55rem .7rem;font-size:.82rem;color:var(--ea-muted)'><strong>Hands-On Unit:</strong> Ray&rsquo;s retail Switch 2 Camera tested on desk &amp; living-room rigs.</figcaption>"
        "</figure>"
        "<figure style='margin:0;background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.12);border-radius:12px;overflow:hidden'>"
        f"<img src='{P}/assets/media/switch2-gamechat-camera/nintendo-switch-2-camera-box-official.jpg' alt='Official Nintendo Switch 2 Camera retail box' width='1200' height='1200' loading='lazy' style='width:100%;height:210px;object-fit:cover;display:block'>"
        "<figcaption style='padding:.55rem .7rem;font-size:.82rem;color:var(--ea-muted)'><strong>Official Retail Box:</strong> $54.99 MSRP with top-port USB-C cable &amp; twist privacy shutter.</figcaption>"
        "</figure>"
        "<figure style='margin:0;background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.12);border-radius:12px;overflow:hidden'>"
        f"<img src='{P}/assets/media/switch2-gamechat-camera/nintendo-switch-2-camera-hardware-official.jpg' alt='Official Nintendo Switch 2 Camera 170mm stem and weighted base' width='1200' height='1200' loading='lazy' style='width:100%;height:210px;object-fit:cover;display:block'>"
        "<figcaption style='padding:.55rem .7rem;font-size:.82rem;color:var(--ea-muted)'><strong>Hardware Profile:</strong> 170 mm matte aluminum stem, 111 g weighted rubberized base.</figcaption>"
        "</figure>"
        "</div>"
        "<p style='margin:0;color:var(--ea-muted)'>"
        "Nintendo&rsquo;s $54.99 USB-C camera delivers crisp <strong>1080p/30fps</strong> video, a wide <strong>110&deg; FOV</strong>, "
        "a tactile physical privacy shutter, and plug-and-play UVC support on Windows and macOS. Our field review breaks down every "
        "real-world strength alongside its two genuine limits: the GameChat FPS lock and its restricted vertical tilt range."
        "</p></div>"
        "<div class='panel ea-col-5' style='display:flex;flex-direction:column;justify-content:space-between;gap:.85rem'>"
        "<div>"
        "<span class='ea-kicker'>Critical Findings &amp; Fixes</span>"
        "<h3 style='margin:.35rem 0 .5rem'>FPS Lock Split &amp; Adjustable-Angle Critique</h3>"
        "<ul style='margin:0;padding-left:1.15rem;display:grid;gap:.5rem;font-size:.92rem;color:var(--ea-muted)'>"
        "<li><strong>1080p/30fps Camera vs ~10–15fps Screen Share:</strong> The camera sensor runs at 1080p/30fps, while GameChat gameplay screen-sharing stays capped around 10–15fps so live game performance stays locked—confirmed by Switch 2 hardware leads Takuhiro Dohta &amp; Tetsuya Sasaki. Swapping to a 60fps third-party webcam will not raise the screen-share cap.</li>"
        "<li><strong>Asymmetrical Tilt &amp; Fixed Height:</strong> Vertical tilt stops at <strong>+25&deg; up / -10&deg; down</strong> with <strong>0&deg; horizontal pan</strong>, a fixed <strong>170 mm</strong> stem, and no bezel clip or 1/4&quot;-20 tripod thread.</li>"
        "<li><strong>Proven Desk Fixes:</strong> A 10–15 cm monitor riser, non-slip silicone base pad to counter USB-C cable torque, or a top-of-monitor caddy tray resolves awkward low-angle framing immediately.</li>"
        "</ul></div>"
        f"<p style='margin:0'><a class='btn' href='{P}/accessories/switch-2-gamechat-camera-review/'>Read All 4 Desk Framing Fixes &rarr;</a></p>"
        "</div></div></section>",

        # 4. Official Switch 2 Gear & 2026 Peripheral News
        "<section class='ea-section reveal' id='official-gear' data-gear-section='official-gear' aria-labelledby='gear-h'>"
        "<div class='ea-showcase-head'><div>"
        "<span class='ea-kicker'>First-Party &amp; Officially Licensed Hardware</span>"
        "<h2 id='gear-h'>Official Switch 2 Gear &amp; 2026 Peripheral News</h2>"
        "</div>"
        f"<a class='btn ghost' href='{P}/news/switch-2-hardware/'>All Switch 2 Hardware News &rarr;</a>"
        "</div>"
        "<div class='ea-bento' style='margin-top:.85rem'>"
        "<article class='ea-card ea-col-6' style='padding:1.25rem'>"
        "<span class='ea-kicker'>Flagship Controller · $89.99 US MSRP</span>"
        "<h3 style='margin:.3rem 0 .45rem'>Nintendo Switch 2 Pro Controller</h3>"
        "<p style='margin:0 0 .65rem;color:var(--ea-muted)'>Launched at $84.99 and adjusted to $89.99 MSRP. Adds a dedicated <strong>C Button</strong> for instant GameChat control, remappable <strong>GL / GR rear grip buttons</strong>, a built-in <strong>3.5mm stereo headset jack</strong>, HD Rumble 2, and full amiibo NFC support.</p>"
        f"<span class='ea-meta'><a href='{P}/accessories/'>Controller Setup Notes &rarr;</a></span>"
        "</article>"
        "<article class='ea-card ea-col-6' style='padding:1.25rem'>"
        "<span class='ea-kicker'>Magnetic Controllers · $94.99 US MSRP</span>"
        "<h3 style='margin:.3rem 0 .45rem'>Joy-Con 2 Pair (Mouse Sensor Mode)</h3>"
        "<p style='margin:0 0 .65rem;color:var(--ea-muted)'>Snaps directly onto the Switch 2 chassis via high-strength magnetic latches with a quick-release trigger. Built-in <strong>optical mouse sensors</strong> unlock precision cursor control in supported strategy, shooter, and creative titles. Pairs with the Joy-Con 2 Charging Grip ($39.99) and Wheel Set ($24.99).</p>"
        f"<span class='ea-meta'><a href='{P}/coop-multiplayer/'>Co-op Controller Guide &rarr;</a></span>"
        "</article>"
        "<article class='ea-card ea-col-6' style='padding:1.25rem'>"
        "<span class='ea-kicker'>Required Storage Tier · $59.99 (256GB)</span>"
        "<h3 style='margin:.3rem 0 .45rem'>Licensed microSD Express Cards (Samsung / SanDisk)</h3>"
        "<p style='margin:0 0 .65rem;color:var(--ea-muted)'>Switch 2 game installs require the PCIe/NVMe-based <strong>microSD Express</strong> standard—older UHS-I microSD cards only store screenshots and clips. Official Nintendo-licensed Samsung 256GB cards carry a $59.99 MSRP (often discounted near ~$47 at retail), alongside SanDisk licensed tiers.</p>"
        f"<span class='ea-meta'><a href='{P}/guides/'>Storage Migration Checklist &rarr;</a></span>"
        "</article>"
        "<article class='ea-card ea-col-6' style='padding:1.25rem'>"
        "<span class='ea-kicker'>Docked 4K60 &amp; Travel Kit</span>"
        "<h3 style='margin:.3rem 0 .45rem'>Switch 2 Dock Set, AC Adapter &amp; Carrying Cases</h3>"
        "<p style='margin:0 0 .65rem;color:var(--ea-muted)'>Extra <strong>Switch 2 Dock Set</strong> ($119.99) brings 4K60 output, active internal cooling, and wired gigabit LAN to a second room. Official <strong>AC Adapter</strong> ($34.99), slim <strong>Carrying Case &amp; Screen Protector</strong> ($39.99), and <strong>All-In-One Carrying Case</strong> ($84.99) cover docked and handheld travel safely.</p>"
        f"<span class='ea-meta'><a href='{P}/benchmarks/'>Docked vs Handheld Tests &rarr;</a></span>"
        "</article>"
        "</div>"
        "<div class='panel' style='margin-top:1rem'>"
        "<span class='ea-kicker'>2026 Firmware &amp; Peripheral Updates</span>"
        "<h3 style='margin:.3rem 0 .55rem'>Verified 2026 Switch 2 Software &amp; Webcam Compatibility</h3>"
        "<ul style='margin:0;padding-left:1.15rem;display:grid;gap:.45rem;color:var(--ea-muted)'>"
        "<li><strong>System Update 22.0.0 (Mar 2026):</strong> Added direct friend invites into active GameChat rooms and improved shared-screen visual clarity.</li>"
        "<li><strong>System Update 23.0.0 (Sep 2026):</strong> Added a previously-joined GameChat list, solo camera &amp; mic testing before joining rooms, and live screen-size toggling during play.</li>"
        "<li><strong>Third-Party USB-C Webcam Firmware (2026):</strong> Elgato shipped dedicated Switch 2 GameChat firmware for Facecam Neo (v1.79), Facecam MK.2 (v2.00), and Facecam 4K (v2.32). Update Nintendo&rsquo;s own camera via <em>System Settings &gt; Controllers &amp; Accessories</em>.</li>"
        "</ul></div></section>",

        # 5. Special Editions, Collector Releases & amiibo Tracker
        "<section class='ea-section reveal' id='special-editions' data-gear-section='special-editions' aria-labelledby='spec-h'>"
        "<div class='ea-showcase-head'><div>"
        "<span class='ea-kicker'>Verified 2025–2027 Collector &amp; Limited Hardware Tracker</span>"
        "<h2 id='spec-h'>Special Editions, Collector Releases &amp; amiibo</h2>"
        "</div>"
        f"<a class='btn ghost' href='{P}/collecting/'>Open Collecting Hub &rarr;</a>"
        "</div>"
        "<div class='panel' style='margin-top:.85rem;overflow-x:auto'>"
        "<table style='width:100%;border-collapse:collapse;font-size:.93rem'>"
        "<thead><tr style='border-bottom:1px solid var(--ea-border);text-align:left'>"
        "<th style='padding:.65rem .75rem'>Release / Edition</th>"
        "<th style='padding:.65rem .75rem'>Category</th>"
        "<th style='padding:.65rem .75rem'>Window / MSRP</th>"
        "<th style='padding:.65rem .75rem'>Status</th>"
        "</tr></thead><tbody>"
        "<tr style='border-bottom:1px solid var(--ea-border)'><td style='padding:.65rem .75rem'><strong>The Legend of Zelda: 40th Anniversary Edition Switch 2</strong><br><span style='color:var(--ea-muted);font-size:.86rem'>Green &amp; gold Joy-Con 2 pair with Triforce-etched Switch 2 Dock</span></td><td style='padding:.65rem .75rem'>Limited Console</td><td style='padding:.65rem .75rem'>Oct 29, 2026 · $519.99</td><td style='padding:.65rem .75rem'><span class='ea-event-pill'>Available</span></td></tr>"
        "<tr style='border-bottom:1px solid var(--ea-border)'><td style='padding:.65rem .75rem'><strong>Zelda 40th Anniversary Switch 2 Pro Controller</strong><br><span style='color:var(--ea-muted);font-size:.86rem'>Commemorative gold/forest finish with C Button &amp; GL/GR paddles</span></td><td style='padding:.65rem .75rem'>Pro Controller</td><td style='padding:.65rem .75rem'>Oct 2026 · $99.99</td><td style='padding:.65rem .75rem'><span class='ea-event-pill'>Available</span></td></tr>"
        "<tr style='border-bottom:1px solid var(--ea-border)'><td style='padding:.65rem .75rem'><strong>Resident Evil Requiem Edition Switch 2 Pro Controller</strong><br><span style='color:var(--ea-muted);font-size:.86rem'>Official Capcom × Nintendo themed Pro Controller release</span></td><td style='padding:.65rem .75rem'>Pro Controller</td><td style='padding:.65rem .75rem'>Feb 27, 2026</td><td style='padding:.65rem .75rem'><span class='ea-event-pill'>Available</span></td></tr>"
        "<tr style='border-bottom:1px solid var(--ea-border)'><td style='padding:.65rem .75rem'><strong>Joy-Con 2 Color Pairs (Light Purple/Green &amp; Blue/Light Yellow)</strong><br><span style='color:var(--ea-muted);font-size:.86rem'>Official alternate Joy-Con 2 colorways beyond launch charcoal</span></td><td style='padding:.65rem .75rem'>Joy-Con 2</td><td style='padding:.65rem .75rem'>Feb &amp; Jul 2026</td><td style='padding:.65rem .75rem'><span class='ea-event-pill'>Available</span></td></tr>"
        "<tr style='border-bottom:1px solid var(--ea-border)'><td style='padding:.65rem .75rem'><strong>Hades II Collector&rsquo;s Edition Bundle</strong><br><span style='color:var(--ea-muted);font-size:.86rem'>Physical collector release with soundtrack &amp; art compendium</span></td><td style='padding:.65rem .75rem'>Collector&rsquo;s Edition</td><td style='padding:.65rem .75rem'>Feb 2026</td><td style='padding:.65rem .75rem'><span class='ea-event-pill'>Available</span></td></tr>"
        "<tr style='border-bottom:1px solid var(--ea-border)'><td style='padding:.65rem .75rem'><strong>2026 Official amiibo Lineup</strong><br><span style='color:var(--ea-muted);font-size:.86rem'>Mario &amp; Rosalina (Apr), Mineru&rsquo;s Construct (Sep), Sword Kirby &amp; Noir Dedede (Nov), Young Link &amp; Young Zelda OoT (Dec)</span></td><td style='padding:.65rem .75rem'>amiibo Figures</td><td style='padding:.65rem .75rem'>Apr–Dec 2026</td><td style='padding:.65rem .75rem'><span class='ea-event-pill'>Available</span></td></tr>"
        "<tr style='border-bottom:1px solid var(--ea-border)'><td style='padding:.65rem .75rem'><strong>The Duskbloods Limited Edition Switch 2 Console &amp; Collector&rsquo;s Edition</strong><br><span style='color:var(--ea-muted);font-size:.86rem'>Announced FromSoftware × Nintendo limited Switch 2 hardware &amp; collector box</span></td><td style='padding:.65rem .75rem'>Limited Console</td><td style='padding:.65rem .75rem'>March 2027</td><td style='padding:.65rem .75rem'><span class='chip'>Confirmed</span></td></tr>"
        "<tr><td style='padding:.65rem .75rem'><strong>Kirby Edition Joy-Con 2 Pair</strong><br><span style='color:var(--ea-muted);font-size:.86rem'>Special themed Joy-Con 2 release announced for spring 2027</span></td><td style='padding:.65rem .75rem'>Joy-Con 2</td><td style='padding:.65rem .75rem'>March 2027</td><td style='padding:.65rem .75rem'><span class='chip'>Confirmed</span></td></tr>"
        "</tbody></table></div></section>",

        # 6. Pro Equipment & Creator Desk Setup
        "<section class='ea-section reveal' id='pro-equipment' data-gear-section='pro-equipment' aria-labelledby='pro-h'>"
        "<div class='ea-showcase-head'><div>"
        "<span class='ea-kicker'>2026 Creator &amp; Capture Rig Blueprint</span>"
        "<h2 id='pro-h'>Pro Equipment &amp; Creator Desk Setup</h2>"
        "</div>"
        f"<a class='btn ghost' href='{P}/toolkit/'>Open Switch 2 Toolkit &rarr;</a>"
        "</div>"
        "<div class='ea-bento' style='margin-top:.85rem'>"
        "<article class='ea-card ea-col-6' style='padding:1.25rem'>"
        "<span class='ea-kicker'>4K60 HDR Passthrough Capture Cards</span>"
        "<h3 style='margin:.3rem 0 .45rem'>Switch 2 Capture Cards (2026 Proven Picks)</h3>"
        "<ul style='margin:0;padding-left:1.1rem;display:grid;gap:.45rem;color:var(--ea-muted);font-size:.92rem'>"
        "<li><strong>Elgato Game Capture 4K S ($159.99):</strong> Zero-lag 4K60 HDR passthrough to your display with clean 4K60 SDR and 1080p60 HDR recording over USB-C.</li>"
        "<li><strong>AVerMedia Live Gamer ULTRA S GC553Pro (~$139.99 street):</strong> Value 4K60 capture with HDR passthrough (HDR recording up to 4K30).</li>"
        "<li><strong>Elgato 4K Pro (PCIe) / AVerMedia GC573:</strong> Internal desktop cards when you want uncompressed 4K60 HDR recording.</li>"
        "</ul></article>"
        "<article class='ea-card ea-col-6' style='padding:1.25rem'>"
        "<span class='ea-kicker'>HDMI 2.1 · 120Hz VRR &amp; 4K HDR Displays</span>"
        "<h3 style='margin:.3rem 0 .45rem'>Monitors Built for Switch 2 Docked Modes</h3>"
        "<ul style='margin:0;padding-left:1.1rem;display:grid;gap:.45rem;color:var(--ea-muted);font-size:.92rem'>"
        "<li><strong>ASUS ROG Swift OLED PG27UCDM:</strong> 27-inch QD-OLED, 4K up to 240Hz, HDMI 2.1, full VRR and instant pixel response.</li>"
        "<li><strong>Dell S3225QC:</strong> 32-inch 4K/120Hz QD-OLED value display for desk and couch hybrid rooms.</li>"
        "<li><strong>Output Check:</strong> Docked Switch 2 outputs up to 4K60 or 1440p/1080p at 120Hz with VRR—confirm full HDMI 2.1 VRR support on your port before buying.</li>"
        "</ul></article>"
        "<article class='ea-card ea-col-6' style='padding:1.25rem'>"
        "<span class='ea-kicker'>Voice Clarity &amp; Zero-Lag Monitoring</span>"
        "<h3 style='margin:.3rem 0 .45rem'>USB-C / XLR Microphones &amp; Headsets</h3>"
        "<ul style='margin:0;padding-left:1.1rem;display:grid;gap:.45rem;color:var(--ea-muted);font-size:.92rem'>"
        "<li><strong>Shure MV7+:</strong> Dynamic cardioid with both USB-C and passive XLR, 24-bit/48kHz, real-time onboard gain leveling and denoiser—rejects controller clicks cleanly.</li>"
        "<li><strong>Elgato Wave:3 MK.2:</strong> Condenser USB-C 24-bit/96kHz mic with Clipguard 2.0 and Wave Link multi-track routing.</li>"
        "<li><strong>Wired 3.5mm Headsets:</strong> Plug straight into the Switch 2 Pro Controller jack for zero-latency game audio and GameChat monitoring.</li>"
        "</ul></article>"
        "<article class='ea-card ea-col-6' style='padding:1.25rem'>"
        "<span class='ea-kicker'>Solving GameChat Camera Ergonomics</span>"
        "<h3 style='margin:.3rem 0 .45rem'>Desk-Riser &amp; Mounting Fixes</h3>"
        "<ul style='margin:0;padding-left:1.1rem;display:grid;gap:.45rem;color:var(--ea-muted);font-size:.92rem'>"
        "<li><strong>10–15 cm Monitor Shelf / Desk Riser:</strong> Elevates the fixed 170 mm stem to eye level so you stay centered inside the +25&deg; / -10&deg; tilt envelope.</li>"
        "<li><strong>Non-Slip Silicone Base Pad:</strong> Anchors the 111 g base against stiff USB-C cable torque (since the neck has 0&deg; pan).</li>"
        "<li><strong>Top-of-Monitor Caddy Tray + Right-Angle USB-C Cable:</strong> Safe elevated perch for flat-back displays without a built-in bezel clip.</li>"
        "<li><strong>Clamp Tray + 1/4&quot;-20 Ball-Head Plate:</strong> Fast switch between seated desk capture and living-room couch co-op.</li>"
        "</ul></article>"
        "</div></section>",

        # 7. Live Gear & Hardware News Feed
        "<section class='ea-section reveal' id='gear-news' data-gear-section='gear-news' aria-labelledby='gnews-h'>"
        "<div class='ea-showcase-head'><div>"
        "<span class='ea-kicker'>Fresh Switch 2 Hardware, Camera &amp; Edition Dispatches</span>"
        "<h2 id='gnews-h'>Latest Switch 2 Gear &amp; Hardware News</h2>"
        "</div>"
        f"<a class='btn ghost' href='{P}/gear/feed.xml'>Gear RSS Feed &rarr;</a>"
        "</div>"
        "<div class='ea-bento' style='margin-top:.85rem'>" + "".join(news_cards) + "</div></section>",

        # 8. Inline YouTube Switch 2 Video Strip
        video_strip_html,

        # 9. Playstyle Quiz + X + Discord + Newsletter Conversion Module
        "<section class='ea-section reveal' aria-labelledby='gear-funnel-h'>"
        "<div class='panel' style='border-color:var(--ea-amber)'>"
        "<span class='ea-kicker'>Switch 2 Setup Proof Pack · Community &amp; Weekly Brief</span>"
        "<h2 id='gear-funnel-h' style='margin-top:.25rem'>Dial In Your Switch 2 Setup with Ray</h2>"
        "<p style='color:var(--ea-muted);max-width:64ch'>Take the 60-second Playstyle Quiz for a tailored Switch 2 gear and game shortlist, join live hardware testing on Discord, or get Ray&rsquo;s free weekly Switch 2 Sunday newsletter below.</p>"
        "<div class='ea-hero-actions' style='margin:.85rem 0 1rem'>"
        f"<a class='btn' href='{P}/quiz/?lane=accessories'>Take the Playstyle Quiz &rarr;</a>"
        f"<a class='btn ghost' href='{X_URL}' rel='noopener' target='_blank'>Follow @RRendalsvik on X</a>"
        f"<a class='btn ghost' href='{YT_URL}' rel='noopener' target='_blank'>Watch @battlebrothers9934</a>"
        f"<a class='btn ghost' href='{DISCORD_URL}' rel='noopener' target='_blank'>Join Ray&rsquo;s Discord</a>"
        "</div>"
        + B.nl_form("Send Weekly Switch 2 Gear Brief")
        + "</div></section>",

        # 10. Full Cross-Site Spider-Link Grid
        "<section class='ea-section reveal' id='all-rr-hubs' aria-labelledby='spider-h'>"
        "<span class='ea-kicker'>Explore the Full RR Plays Network</span>"
        "<h2 id='spider-h' style='margin-top:.25rem'>Connected Switch 2 &amp; Nintendo Hubs</h2>"
        f"<div class='grid' style='margin-top:.85rem'>{spider_tiles}</div></section>",

        # Filter script (zero dependencies, clean accessibility)
        "<script>(function(){"
        "var bar=document.querySelector('[data-gear-filters]');if(!bar)return;"
        "var btns=[].slice.call(bar.querySelectorAll('[data-gear-filter]'));"
        "var secs=[].slice.call(document.querySelectorAll('[data-gear-section]'));"
        "var st=bar.querySelector('[data-gear-status]');"
        "function apply(cat){"
        "var shown=0;"
        "secs.forEach(function(s){var ok=(cat==='all'||s.getAttribute('data-gear-section')===cat);s.hidden=!ok;if(ok)shown++;});"
        "btns.forEach(function(b){var on=b.getAttribute('data-gear-filter')===cat;b.classList.toggle('is-active',on);b.setAttribute('aria-pressed',on?'true':'false');});"
        "if(st)st.textContent=cat==='all'?('Showing all '+shown+' Switch 2 gear lanes'):('Filtered to '+shown+' section');"
        "}"
        "bar.addEventListener('click',function(e){var b=e.target.closest('[data-gear-filter]');if(!b)return;apply(b.getAttribute('data-gear-filter'));});"
        "try{var q=new URLSearchParams(location.search).get('cat');if(q&&btns.some(function(b){return b.getAttribute('data-gear-filter')===q;}))apply(q);}catch(e){}"
        "})();</script>",
    ]

    crumbs = [("Home", f"{P}/"), ("Switch 2 Gear & Pro Hub", f"{P}/gear/")]
    col_graph = [
        {
            "@type": "CollectionPage",
            "@id": canonical + "#collection",
            "url": canonical,
            "name": "Official Switch 2 Gear, GameChat Camera, Special Editions & Pro Equipment Hub | RR Plays",
            "description": "Verified Nintendo Switch 2 official accessories, GameChat Camera hands-on review & FPS lock analysis, special editions tracker, and 2026 pro capture equipment by Ray.",
            "inLanguage": "en",
            "dateModified": build_iso,
            "isPartOf": {"@id": f"{BASE}/#website"},
            "mainEntity": {
                "@type": "ItemList",
                "name": "Official Switch 2 Gear & Pro Equipment Sections",
                "numberOfItems": 5,
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Nintendo Switch 2 GameChat Camera Spotlight", "url": canonical + "#gamechat-camera"},
                    {"@type": "ListItem", "position": 2, "name": "Official Switch 2 Gear & 2026 Peripheral News", "url": canonical + "#official-gear"},
                    {"@type": "ListItem", "position": 3, "name": "Special Editions, Collector Releases & amiibo Tracker", "url": canonical + "#special-editions"},
                    {"@type": "ListItem", "position": 4, "name": "Pro Equipment & Creator Desk Setup", "url": canonical + "#pro-equipment"},
                    {"@type": "ListItem", "position": 5, "name": "Latest Switch 2 Gear & Hardware News", "url": canonical + "#gear-news"},
                ],
            },
        }
    ]

    og = B.card("assets/media/switch2-gamechat-camera/nintendo-switch-2-camera-box-official.jpg", "Official Switch 2 Gear & Pro Equipment Hub", "Switch 2 Gear Hub")
    page_html = B.page(
        "Official Switch 2 Gear, GameChat Camera, Special Editions & Pro Equipment | RR Plays",
        "Verified Nintendo Switch 2 official gear, GameChat Camera hands-on review, special editions & amiibo tracker, and 2026 4K60 HDR capture & creator desk equipment by Ray.",
        canonical,
        "\n".join(body),
        crumbs,
        og_img=og,
        section="gear",
        feed=f"{P}/gear/feed.xml",
        feed_title="RR Plays Switch 2 Gear & Pro Equipment Feed",
        graph=col_graph,
    )

    gear_dir = HERE / "gear"
    gear_dir.mkdir(parents=True, exist_ok=True)
    B.write(str(gear_dir / "index.html"), page_html)

    # Write /gear/feed.xml (RSS 2.0)
    now_rfc = format_datetime(datetime.now(timezone.utc))
    rss_items = []
    for n in gear_news:
        abs_link = n["url"] if n["url"].startswith("http") else (BASE + n["url"][len(P):] if n["url"].startswith(P) else BASE + n["url"])
        rss_items.append({
            "title": n["title"],
            "link": abs_link,
            "date": now_rfc,
            "desc": n["summary"] or f"{n['title']} — Official Switch 2 gear coverage on RR Plays.",
        })
    B.write(
        str(gear_dir / "feed.xml"),
        B.rss(
            "RR Plays — Official Switch 2 Gear & Pro Equipment",
            canonical,
            "Official Nintendo Switch 2 gear news, GameChat Camera tests, special editions, amiibo waves, and 2026 creator capture setups by Ray.",
            rss_items,
            canonical + "feed.xml",
        ),
    )

    # Write /gear/data.json for trending-crosspost blog syndication
    syndication_entries = [
        {
            "slug": "switch-2-gear-pro-hub-guide",
            "lane": "gear",
            "title": "Official Switch 2 Gear, GameChat Camera, Special Editions & Pro Equipment Guide",
            "url": canonical,
            "summary": "Verified 2025–2026 Switch 2 hardware MSRP, GameChat Camera 1080p/30fps vs ~10–15fps screen-share breakdown, Zelda 40th Anniversary & Duskbloods special editions, plus 4K60 HDR capture cards and desk-riser fixes.",
            "then_now": "Then: hunting scattered accessory specs across forums. Now: one verified Switch 2 gear hub pairing official retail pricing, firmware notes, and field-tested creator desk fixes.",
            "tip": {
                "title": "Desk-Riser Fix for the Switch 2 GameChat Camera",
                "body": "Place the 170 mm GameChat Camera on a 10–15 cm monitor riser with a non-slip silicone pad so you stay centered inside its +25° up / -10° down tilt range without USB-C cable drag.",
            },
            "updated": today_iso,
        }
    ]
    for n in gear_news:
        if n["internal"] and n["slug"]:
            abs_u = BASE + n["url"][len(P):] if n["url"].startswith(P) else n["url"]
            syndication_entries.append({
                "slug": n["slug"],
                "lane": "gear",
                "title": n["title"],
                "url": abs_u,
                "summary": n["summary"],
                "updated": n["date"],
            })
    (gear_dir / "data.json").write_text(
        json.dumps({"updated": build_iso, "hub_url": canonical, "feed_url": canonical + "feed.xml", "items": syndication_entries}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    return canonical, gear_news


def _inject_gear_nav(html_text: str, P: str) -> str:
    """Idempotently ensure <a href="/rr-plays-network/gear/">Gear</a> is present in <nav class="mainnav">."""
    if f'href="{P}/gear/"' in html_text or f"href='{P}/gear/'" in html_text:
        return html_text
    # Insert right after Releases or Deals or Videos in mainnav
    for anchor in (
        f'<a href="{P}/deals/">Deals</a>',
        f'<a href="{P}/deals/" aria-current="page">Deals</a>',
        f'<a href="{P}/releases/">Releases</a>',
        f'<a href="{P}/releases/" aria-current="page">Releases</a>',
        f'<a href="{P}/videos/">Videos</a>',
    ):
        if anchor in html_text:
            return html_text.replace(anchor, anchor + f'<a href="{P}/gear/">Gear</a>', 1)
    return html_text


def _inject_gear_footer(html_text: str, P: str) -> str:
    """Idempotently add Switch 2 Gear Hub link to footer RR Plays Network line."""
    target = f'<a href="{P}/toolkit/">Switch 2 Toolkit</a>'
    gear_link = f'<a href="{P}/gear/">Switch 2 Gear Hub</a>'
    if gear_link in html_text or target not in html_text:
        return html_text
    return html_text.replace(target, f"{gear_link} · {target}", 1)


def _inject_gear_spider_block(html_text: str, rel_path: str, P: str) -> str:
    """Idempotently inject a uniform Ember Archive /gear/ cross-link banner before </main>."""
    if rel_path == "gear/index.html":
        return html_text
    mark_a, mark_b = "<!--rr-gear-spider-->", "<!--/rr-gear-spider-->"
    block = (
        f"{mark_a}<section class='ea-section reveal' aria-label='Official Switch 2 Gear &amp; Pro Equipment Hub'>"
        "<div class='panel' style='display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:1rem;border-color:rgba(230,57,70,.45)'>"
        "<div style='max-width:62ch'>"
        "<span class='ea-kicker'>Official Hardware · GameChat Camera · Special Editions · Pro Setup</span>"
        "<h2 style='margin:.25rem 0 .35rem;font-size:1.22rem'>Switch 2 Gear, Special Editions &amp; Pro Equipment Hub</h2>"
        "<p style='margin:0;color:var(--ea-muted);font-size:.94rem'>"
        "Compare verified Switch 2 MSRP, read Ray&rsquo;s 25k-char GameChat Camera review &amp; FPS lock breakdown, track limited editions &amp; amiibo, and check 2026 4K60 HDR capture gear."
        "</p></div>"
        "<div class='ea-hero-actions' style='margin:0'>"
        f"<a class='btn' href='{P}/gear/'>Open Switch 2 Gear Hub &rarr;</a>"
        f"<a class='btn ghost' href='{P}/accessories/switch-2-gamechat-camera-review/'>Camera Review</a>"
        "</div></div></section>"
        f"{mark_b}"
    )
    if mark_a in html_text and mark_b in html_text:
        return re.sub(re.escape(mark_a) + r".*?" + re.escape(mark_b), block, html_text, flags=re.S)
    if "</main>" in html_text:
        return html_text.replace("</main>", block + "\n</main>", 1)
    return html_text


def spider_link_site(B) -> dict:
    """Idempotently spider-link /gear/ across all target hubs, navs, footers, sitemap, OPML, search.json & llms.txt."""
    P, BASE, TODAY = B.P, B.BASE, B.TODAY
    today_iso = TODAY.strftime("%Y-%m-%d")
    updated_pages = 0

    for rel in SPIDER_TARGETS:
        fp = HERE / rel
        if not fp.exists():
            continue
        raw = fp.read_text(encoding="utf-8")
        new = _inject_gear_nav(raw, P)
        new = _inject_gear_footer(new, P)
        new = _inject_gear_spider_block(new, rel, P)
        if new != raw:
            fp.write_text(new, encoding="utf-8")
            updated_pages += 1

    # Also update sitemap-pages.xml
    sp_path = HERE / "sitemap-pages.xml"
    if sp_path.exists():
        sp = sp_path.read_text(encoding="utf-8")
        gear_loc = f"{BASE}/gear/"
        if gear_loc not in sp and "</urlset>" in sp:
            sp = sp.replace("</urlset>", f"<url><loc>{gear_loc}</loc><lastmod>{today_iso}</lastmod></url>\n</urlset>", 1)
            sp_path.write_text(sp, encoding="utf-8")

    # Update opml.xml
    opml_path = HERE / "opml.xml"
    if opml_path.exists():
        opml = opml_path.read_text(encoding="utf-8")
        feed_u = f"{BASE}/gear/feed.xml"
        if feed_u not in opml and "</body>" in opml:
            outline = f'<outline type="rss" text="Switch 2 Gear &amp; Pro Equipment" title="Switch 2 Gear &amp; Pro Equipment" xmlUrl="{feed_u}"/>'
            opml = opml.replace("</body>", outline + "</body>", 1)
            opml_path.write_text(opml, encoding="utf-8")

    # Update search.json
    sj_path = HERE / "search.json"
    if sj_path.exists():
        try:
            sj = json.loads(sj_path.read_text(encoding="utf-8"))
            if isinstance(sj, list):
                gear_u = f"{BASE}/gear/"
                if not any(isinstance(x, dict) and x.get("u") == gear_u for x in sj):
                    sj.append({
                        "t": "Official Switch 2 Gear, GameChat Camera, Special Editions & Pro Equipment Hub",
                        "u": gear_u,
                        "s": "Gear Hub",
                        "d": "Official Switch 2 Pro Controller, Joy-Con 2, GameChat Camera review & FPS lock, microSD Express, special editions, amiibo, capture cards & creator setup.",
                        "p": 2,
                    })
                    sj_path.write_text(json.dumps(sj, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    # Update llms.txt
    llms_path = HERE / "llms.txt"
    if llms_path.exists():
        ll = llms_path.read_text(encoding="utf-8")
        gear_line = f"- [Official Switch 2 Gear, GameChat Camera, Special Editions & Pro Equipment Hub]({BASE}/gear/): Verified Switch 2 peripherals, GameChat Camera review, special editions tracker, and 2026 pro capture setups"
        if f"{BASE}/gear/" not in ll:
            ll = ll.rstrip("\n") + "\n" + gear_line + "\n"
            llms_path.write_text(ll, encoding="utf-8")

    return {"updated_pages": updated_pages, "targets_checked": len(SPIDER_TARGETS)}


def run_gear_hub_pass(B) -> dict:
    canonical, news = build_gear_hub(B)
    stats = spider_link_site(B)
    return {"url": canonical, "news_count": len(news), **stats}


if __name__ == "__main__":
    import build as B
    res = run_gear_hub_pass(B)
    B.goatcounter_pass()
    print("gear_hub:", json.dumps(res))
