#!/usr/bin/env python3
"""RR Plays Network — 2027-Standard Article Templates & Conversion Modules.

Implements Writing-Style-V1 proof-first editorial architecture:
  - Proof-first lead with edition / platform / patch / region / date stamp
  - Concrete test outcome upfront + explicit limits & failure cases
  - Max 1 primary CTA, zero engagement-bait, zero forbidden visible copy
  - Three specialized 2027 layouts:
      1. Pre-Emptive / Anticipation Article (T-14d / T-3d pre-launch)
      2. Post-Launch Proof Review (T+1d / T+7d desk-tested)
      3. Breaking News Editorial (+1 Breaking / +2 Blue Moon priority)
  - Reusable inline rotating YouTube embed (youtube-nocookie.com facade)
  - Reusable Playstyle Quiz (/quiz/) + X @RRendalsvik + Discord conversion box
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://apeloff1.github.io/rr-plays-network"
P = "/rr-plays-network"
DISCORD_URL = "https://discord.gg/n2mPDVCrST"
X_URL = "https://x.com/RRendalsvik"
YT_CHANNEL_URL = "https://www.youtube.com/@battlebrothers9934"

FORBIDDEN_VISIBLE_RE = re.compile(
    r"\b(auto|automated|automatically|auto-updated|auto-refresh|autoblog|scraper|cron|"
    r"raymond\s+rendalsvik|battle\s+brothers|fan\s+wire|sunbro|sunbro\s+nation)\b|"
    r"@dagonay|rr-plays\.apps\.grok\.bot",
    re.I,
)


def E(val: Any) -> str:
    return html.escape(str(val or ""), quote=True)


def validate_visible_copy(html_fragment: str) -> list[str]:
    """Return list of forbidden copy matches in visible text (empty = clean)."""
    text = re.sub(r"<(script|style|svg|noscript)[^>]*>.*?</\1>", " ", html_fragment, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(" ".join(text.split()))
    hits = []
    for m in FORBIDDEN_VISIBLE_RE.finditer(text):
        ctx = text[max(0, m.start() - 20):min(len(text), m.end() + 20)]
        if re.search(r"grand theft auto", ctx, re.I):
            continue
        hits.append(f"{m.group(0)!r} in ...{ctx}...")
    return hits


def load_channel_videos() -> list[dict[str, Any]]:
    path = ROOT / "data" / "youtube-channel-videos.json"
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        vids = data.get("videos", [])
        seen_titles: set[str] = set()
        out = []
        for v in vids:
            vid = str(v.get("id") or "").strip()
            title = str(v.get("title") or "").strip()
            if not vid or not title:
                continue
            key = title.lower()
            if key in seen_titles:
                continue
            seen_titles.add(key)
            out.append(v)
        return out
    except Exception:
        return []


def pick_videos_for_topic(topic_tag: str = "all", limit: int = 3) -> list[dict[str, Any]]:
    vids = load_channel_videos()
    if not vids:
        return []
    tag = (topic_tag or "all").strip().lower()
    if tag == "all":
        return vids[:limit]
    matched = [v for v in vids if tag in [t.lower() for t in v.get("tags", [])]]
    rest = [v for v in vids if v not in matched]
    return (matched + rest)[:limit]


def render_proof_lead(
    *,
    kicker: str,
    title: str,
    outcome_first: str,
    edition: str = "Retail / eShop",
    platform: str = "Nintendo Switch 2",
    patch: str = "Current build",
    region: str = "EU / NA",
    verified_date: str = "2026-12-21 CET",
    limits: str = "",
) -> str:
    """Writing-Style-V1 proof-first lead block with structured context stamps."""
    stamps = (
        "<div class='ea-stamp' aria-label='Test and verification context'>"
        f"<span class='ea-badge ok'>Platform: {E(platform)}</span>"
        f"<span class='ea-badge'>Edition: {E(edition)}</span>"
        f"<span class='ea-badge'>Patch: {E(patch)}</span>"
        f"<span class='ea-badge'>Region: {E(region)}</span>"
        f"<span class='ea-badge amber'>Verified: {E(verified_date)}</span>"
        "</div>"
    )
    limits_html = (
        f"<p class='ea-limits'><b>Limits &amp; failure cases:</b> {E(limits)}</p>"
        if limits
        else ""
    )
    return (
        "<section class='ea-article-2027 ea-proof-lead reveal'>"
        f"<span class='ea-kicker'>{E(kicker)}</span>"
        f"<h1>{E(title)}</h1>"
        f"{stamps}"
        f"<div class='ea-tldr'><b>Proof-first outcome:</b> {E(outcome_first)}</div>"
        f"{limits_html}"
        "</section>"
    )


def render_inline_video_module(
    *,
    topic_tag: str = "all",
    heading: str = "Watch Ray's Switch 2 Clips Inline",
    limit: int = 3,
    prefix: str = P,
) -> str:
    """Lightweight youtube-nocookie.com click-to-play facade strip for articles."""
    vids = pick_videos_for_topic(topic_tag, limit=limit)
    if not vids:
        return ""
    cards = []
    for v in vids:
        vid = v["id"]
        title = v["title"]
        pub = v.get("published", "")
        kicker = v.get("kicker", "Switch 2 · YouTube")
        yt_url = v.get("url") or f"https://www.youtube.com/watch?v={vid}"
        cards.append(
            "<article class='ea-video-card ea-card'>"
            "<div class='ea-video-media'>"
            f"<button class='ea-vfacade' type='button' data-video-type='youtube' "
            f"data-src='{E(vid)}' data-title='{E(title)}' aria-label='Play YouTube video: {E(title)}'>"
            f"<img src='https://i.ytimg.com/vi/{E(vid)}/hqdefault.jpg' width='480' height='360' "
            f"loading='lazy' decoding='async' alt='{E(title)}'>"
            "<span class='ea-vpill'>YouTube</span>"
            "<span class='ea-play-medallion' aria-hidden='true'>"
            "<svg viewBox='0 0 24 24' width='22' height='22' fill='currentColor'><path d='M8 5v14l11-7z'/></svg>"
            "</span></button></div>"
            f"<div class='ea-vbody'><span class='ea-kicker'>{E(kicker)}</span>"
            f"<h3>{E(title)}</h3>"
            f"<div class='ea-vfoot'><time class='ea-meta' datetime='{E(pub)}'>{E(pub)}</time>"
            f"<a href='{E(yt_url)}' target='_blank' rel='noopener'>YouTube &rarr;</a></div></div>"
            "</article>"
        )
    return (
        "<!--rr-inline-yt--><section class='ea-article-2027 ea-inline-videos reveal' aria-label='Related RR Plays videos'>"
        f"<div class='ea-showcase-head'><div><span class='ea-kicker'>RR Plays YouTube · Privacy-Enhanced Embed</span>"
        f"<h2>{E(heading)}</h2></div>"
        f"<a class='btn ghost' href='{prefix}/videos/'>All Videos &rarr;</a></div>"
        f"<div class='ea-inline-yt-grid'>{''.join(cards)}</div>"
        "</section><!--/rr-inline-yt-->"
    )


def render_quiz_community_module(
    *,
    prefix: str = P,
    heading: str = "Match Your Switch 2 Playstyle",
    summary: str = "Four quick clicks route you to your exact Switch 2 niche hub, weekly Switch 2 Sunday proof pack, and the right Discord room.",
) -> str:
    """Single-CTA Playstyle Quiz conversion card + X & Discord cross-links (zero bait)."""
    return (
        "<!--rr-inline-quiz--><section class='ea-article-2027 ea-quiz-inline reveal' aria-label='Playstyle Quiz and community links'>"
        "<div class='panel ea-quiz-inline-panel'>"
        "<div class='ea-quiz-inline-copy'>"
        "<span class='ea-kicker'>Switch 2 Playstyle Quiz &amp; Community</span>"
        f"<h2>{E(heading)}</h2>"
        f"<p>{E(summary)}</p>"
        "</div>"
        "<div class='ea-quiz-inline-actions'>"
        f"<a class='btn' href='{prefix}/quiz/'>Take the 60-Second Quiz &rarr;</a>"
        f"<a class='btn ghost' href='{X_URL}' target='_blank' rel='noopener'>X @RRendalsvik</a>"
        f"<a class='btn ghost' href='{DISCORD_URL}' target='_blank' rel='noopener'>Join Discord</a>"
        "</div></div></section><!--/rr-inline-quiz-->"
    )


def render_prelaunch_article(spec: dict[str, Any]) -> str:
    """Render a 2027 Pre-Emptive / Anticipation Article (T-14d / T-3d pre-launch)."""
    stage = spec.get("stage", "T-14d Pre-Launch")
    release_date = spec.get("release_date", "TBA 2027")
    lead = render_proof_lead(
        kicker=f"Pre-Launch Anticipation · {stage}",
        title=spec["title"],
        outcome_first=spec["outcome_first"],
        edition=spec.get("edition", "Standard & Switch 2 Edition"),
        platform=spec.get("platform", "Nintendo Switch 2"),
        patch=spec.get("patch", "Pre-release build"),
        region=spec.get("region", "EU / NA / JP"),
        verified_date=spec.get("verified_date", "2026-12-21 CET"),
        limits=spec.get("limits", "Pre-release specs and file sizes remain subject to day-one patch notes."),
    )
    facts_rows = "".join(
        f"<tr><td><b>{E(r['item'])}</b></td><td>{E(r['status'])}</td><td>{E(r['detail'])}</td></tr>"
        for r in spec.get("verified_vs_open", [])
    )
    checklist_items = "".join(
        f"<li><b>{E(c['step'])}:</b> {E(c['note'])}</li>"
        for c in spec.get("prep_checklist", [])
    )
    body = (
        f"{lead}"
        "<section class='ea-article-2027 ea-prelaunch-box reveal'>"
        f"<div class='ea-stamp'><span class='ea-badge amber'>Window: {E(stage)}</span>"
        f"<span class='ea-badge'>Target Release: {E(release_date)}</span></div>"
        "<h2>Verified facts vs. open pre-launch questions</h2>"
        "<div class='ea-table-wrap'><table class='ea-table'>"
        "<thead><tr><th>Area</th><th>Status</th><th>Verified Detail</th></tr></thead>"
        f"<tbody>{facts_rows}</tbody></table></div>"
        "<h2>Pre-load, storage &amp; hardware readiness checklist</h2>"
        f"<ul class='ea-clean-list'>{checklist_items}</ul>"
        "</section>"
        + render_inline_video_module(topic_tag=spec.get("topic_tag", "all"))
        + render_quiz_community_module()
    )
    return body


def render_postlaunch_review(spec: dict[str, Any]) -> str:
    """Render a 2027 Post-Launch Proof Review (T+1d / T+7d desk-tested)."""
    stage = spec.get("stage", "T+1d Post-Launch Proof")
    lead = render_proof_lead(
        kicker=f"Post-Launch Proof Review · {stage}",
        title=spec["title"],
        outcome_first=spec["outcome_first"],
        edition=spec.get("edition", "Retail / Digital"),
        platform=spec.get("platform", "Nintendo Switch 2"),
        patch=spec.get("patch", "v1.0.1"),
        region=spec.get("region", "EU"),
        verified_date=spec.get("verified_date", "2026-12-21 CET"),
        limits=spec.get("limits", "Tested on retail Switch 2 firmware; future patches may alter frame pacing."),
    )
    metrics_html = "".join(
        f"<div class='ea-metric'><span class='lbl'>{E(m['label'])}</span>"
        f"<span class='val'>{E(m['value'])}</span>"
        f"<span class='sub'>{E(m.get('sub', ''))}</span></div>"
        for m in spec.get("metrics", [])
    )
    buy_rows = "".join(
        f"<tr><td><b>{E(r['profile'])}</b></td><td>{E(r['call'])}</td><td>{E(r['why'])}</td></tr>"
        for r in spec.get("buy_matrix", [])
    )
    body = (
        f"{lead}"
        "<section class='ea-article-2027 ea-proof-verdict reveal'>"
        "<h2>Desk-tested Switch 2 metrics</h2>"
        f"<div class='ea-metrics'>{metrics_html}</div>"
        "<h2>Who should buy now vs. wait for a patch or sale</h2>"
        "<div class='ea-table-wrap'><table class='ea-table'>"
        "<thead><tr><th>Player Type</th><th>Call</th><th>Concrete Reason</th></tr></thead>"
        f"<tbody>{buy_rows}</tbody></table></div>"
        "</section>"
        + render_inline_video_module(topic_tag=spec.get("topic_tag", "all"))
        + render_quiz_community_module()
    )
    return body


def render_breaking_editorial(spec: dict[str, Any]) -> str:
    """Render a 2027 Breaking News Editorial card (+1 Breaking / +2 Blue Moon)."""
    tier = spec.get("priority_tier", "+1 Breaking")
    official = bool(spec.get("official", False))
    lead = render_proof_lead(
        kicker=f"Breaking News Editorial · {tier}",
        title=spec["title"],
        outcome_first=spec["outcome_first"],
        edition=spec.get("edition", "Live Briefing"),
        platform=spec.get("platform", "Nintendo Switch 2"),
        patch=spec.get("patch", "Verified live"),
        region=spec.get("region", "Global / CET"),
        verified_date=spec.get("verified_date", "2026-12-21 CET"),
        limits=spec.get("limits", "Developing story; details update only when primary sources confirm."),
    )
    src_rows = "".join(
        f"<tr><td>{i}</td><td><a href='{E(s['url'])}' rel='noopener nofollow' target='_blank'><b>{E(s['headline'])}</b></a></td>"
        f"<td>{E(s['outlet'])}</td><td>{E(s['tier'])}</td></tr>"
        for i, s in enumerate(spec.get("sources", []), 1)
    )
    badge_cls = "ok" if official else "amber"
    badge_txt = "Tier 1 · Official Nintendo Confirmed" if official else "Tier 2 · Press Reported"
    body = (
        f"{lead}"
        "<section class='ea-article-2027 ea-breaking-card reveal'>"
        f"<div class='ea-stamp'><span class='ea-badge {badge_cls}'>{badge_txt}</span>"
        f"<span class='ea-badge amber'>Editorial Slot: {E(tier)}</span>"
        f"<span class='ea-badge'>Signal Score: {E(spec.get('signal_score', '85/100'))}</span></div>"
        f"<div class='ea-panel'><h2>Immediate player action</h2><p>{E(spec.get('player_action', ''))}</p></div>"
        "<h2>Primary source audit</h2>"
        "<div class='ea-table-wrap'><table class='ea-table'>"
        "<thead><tr><th>#</th><th>Headline</th><th>Outlet</th><th>Tier</th></tr></thead>"
        f"<tbody>{src_rows}</tbody></table></div>"
        "</section>"
        + render_inline_video_module(topic_tag=spec.get("topic_tag", "all"))
        + render_quiz_community_module()
    )
    return body


def self_test() -> None:
    """Verify all three 2027 templates render cleanly with zero forbidden copy."""
    samples = [
        ("prelaunch", render_prelaunch_article({
            "title": "Metroid Ravenous (Switch 2): T-14d Pre-Launch Readiness & Open Questions",
            "stage": "T-14d Pre-Launch",
            "release_date": "Q1 2027",
            "outcome_first": "Nintendo has scheduled a dedicated January 2027 briefing; pre-load size and 120fps performance mode remain unconfirmed.",
            "topic_tag": "switch-2-hardware",
            "verified_vs_open": [
                {"item": "Dedicated Direct", "status": "Reported", "detail": "Press points to January 2027 showcase window."},
                {"item": "Switch 2 120fps mode", "status": "Open", "detail": "Awaiting official Nintendo tech sheet."},
            ],
            "prep_checklist": [
                {"step": "Free 25 GB on microSD Express", "note": "Keep headroom for day-one texture patches."},
                {"step": "Check Joy-Con 2 mouse grip", "note": "Useful if aiming mode supports pointer controls."},
            ],
        })),
        ("postlaunch", render_postlaunch_review({
            "title": "Mario Kart World (Switch 2): T+7d Desk-Tested Performance Proof",
            "stage": "T+7d Post-Launch Proof",
            "outcome_first": "Holds 60fps in 2-player docked split-screen; 4-player chaotic tracks dip briefly during heavy item storms.",
            "topic_tag": "mario",
            "metrics": [
                {"label": "Docked Solo", "value": "60 fps", "sub": "Locked across 16 tracks"},
                {"label": "Load to Grid", "value": "4.2 s", "sub": "Internal Switch 2 storage"},
            ],
            "buy_matrix": [
                {"profile": "Couch co-op groups", "call": "Buy", "why": "Fast restart loops and magnetic Joy-Con 2 pairing."},
                {"profile": "Time-trial purists", "call": "Buy", "why": "Consistent input latency in docked mode."},
            ],
        })),
        ("breaking", render_breaking_editorial({
            "title": "Nintendo Direct Breaking Briefing: Confirmed Dates & Action Plan",
            "priority_tier": "+1 Breaking",
            "official": True,
            "signal_score": "92/100",
            "outcome_first": "Official Nintendo stream timestamp confirmed; watch via RR Plays Video Hub for timestamped patch notes.",
            "player_action": "Bookmark the Video Hub and run the 60-second Switch 2 Playstyle Quiz to get the post-Direct breakdown.",
            "topic_tag": "zelda",
            "sources": [
                {"headline": "Official Nintendo Direct Announcement", "outlet": "Nintendo", "tier": "Tier 1 · Official", "url": "https://www.nintendo.com/"},
            ],
        })),
    ]
    for name, html_out in samples:
        hits = validate_visible_copy(html_out)
        if hits:
            raise AssertionError(f"Forbidden copy in {name}: {hits}")
        if "youtube-nocookie.com" in html_out:
            # Facade buttons should not eagerly embed iframes
            raise AssertionError(f"Eager iframe found in {name}; expected lazy facade")
        if "data-video-type='youtube'" not in html_out:
            raise AssertionError(f"Missing YouTube facade in {name}")
        if "/quiz/" not in html_out or DISCORD_URL not in html_out:
            raise AssertionError(f"Missing Quiz/Discord conversion module in {name}")
    print("article_templates self_test PASSED (3/3 layouts, 0 forbidden copy hits)")


if __name__ == "__main__":
    self_test()
