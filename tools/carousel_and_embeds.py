#!/usr/bin/env python3
"""RR Plays Network — Rotating News Carousel & YouTube/Shorts Video Embeds Shelf.

Idempotently builds and injects:
  1. Rotating News Carousel (#news-carousel) into index.html using real deduplicated
     items from data/trending.json and news/feed.xml.
  2. Ray's @battlebrothers9934 YouTube & Shorts Video Embeds Shelf (#youtube-shelf)
     into index.html, videos/index.html, and the 6 niche category hubs using
     lightweight privacy-enhanced youtube-nocookie.com click-to-play facades.
  3. Fixes missing width/height attributes on <img> tags in videos/index.html.
"""
from __future__ import annotations

import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from tools.article_templates import (
    BASE,
    E,
    P,
    YT_CHANNEL_URL,
    load_channel_videos,
    pick_videos_for_topic,
)

ROOT = Path(__file__).resolve().parent.parent

NICHE_VIDEO_MAP: dict[str, tuple[str, str]] = {
    "indie-gems": ("indie-gems", "Watch Ray's Switch 2 & Indie Shorts"),
    "tactical-rpgs": ("tactical-rpgs", "Watch Ray's Disgaea & Tactical RPG Shorts"),
    "benchmarks": ("benchmarks", "Watch Switch 2 Gameplay & Performance Clips"),
    "accessories": ("accessories", "Watch Joy-Con 2 & Switch 2 Hardware Clips"),
    "coop-multiplayer": ("coop-multiplayer", "Watch Mario Kart World & Co-op Clips"),
    "collecting": ("collecting", "Watch Zelda & Nintendo Collecting Clips"),
}


def load_rotating_news_items(limit: int = 10) -> list[dict[str, str]]:
    """Collect deduplicated latest news from data/trending.json and news/feed.xml."""
    items: list[dict[str, str]] = []
    seen_keys: set[str] = set()

    def add_item(title: str, url: str, topic: str, pub: str, source: str, internal: bool) -> None:
        t = " ".join(html.unescape(title or "").split()).strip()
        u = (url or "").strip()
        if not t or not u:
            return
        norm = re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()[:64]
        if norm in seen_keys or u in seen_keys:
            return
        seen_keys.add(norm)
        seen_keys.add(u)
        items.append({
            "title": t,
            "url": u,
            "topic": topic or "Switch 2 News",
            "published": (pub or "")[:10],
            "source": source or "RR Plays",
            "internal": "1" if internal else "0",
        })

    # 1. Internal RR Plays trending briefings first (keeps readers on-site)
    tr_path = ROOT / "data" / "trending.json"
    if tr_path.exists():
        try:
            tr_data = json.loads(tr_path.read_text(encoding="utf-8"))
            if isinstance(tr_data, list):
                for row in tr_data[:6]:
                    url = str(row.get("url") or "")
                    if url.startswith(BASE):
                        url = P + url[len(BASE):]
                    add_item(
                        title=str(row.get("title") or ""),
                        url=url,
                        topic=str(row.get("topic") or "Trending"),
                        pub=str(row.get("updated") or row.get("published") or ""),
                        source="RR Plays Desk",
                        internal=True,
                    )
        except Exception:
            pass

    # 2. Fresh items from news/feed.xml
    feed_path = ROOT / "news" / "feed.xml"
    if feed_path.exists():
        try:
            tree = ET.parse(feed_path)
            for item in tree.findall(".//item"):
                if len(items) >= limit:
                    break
                title = item.findtext("title") or ""
                link = item.findtext("link") or ""
                pub = item.findtext("pubDate") or ""
                desc = item.findtext("description") or ""
                src_m = re.search(r"From\s+([^.\n]+)", desc)
                source = src_m.group(1).strip() if src_m else "Nintendo Newsdesk"
                add_item(
                    title=title,
                    url=link,
                    topic="Nintendo Newsdesk",
                    pub=pub[:16],
                    source=source,
                    internal=link.startswith(BASE) or link.startswith(P),
                )
        except Exception:
            pass

    return items[:limit]


def render_news_carousel_html(items: list[dict[str, str]]) -> str:
    if not items:
        return ""
    slides = []
    dots = []
    total = len(items)
    for idx, it in enumerate(items):
        active_cls = " is-active" if idx == 0 else ""
        hidden_attr = "" if idx == 0 else " hidden"
        ext = "" if it["internal"] == "1" else " target='_blank' rel='noopener nofollow'"
        cta = "Read Briefing &rarr;" if it["internal"] == "1" else "Open Source &rarr;"
        slides.append(
            f"<article class='ea-nc-slide{active_cls}' data-nc-slide='{idx}' role='group' "
            f"aria-roledescription='slide' aria-label='Slide {idx + 1} of {total}'{hidden_attr}>"
            "<div class='ea-nc-meta'>"
            f"<span class='ea-badge amber'>{E(it['topic'])}</span>"
            f"<span class='ea-badge'>{E(it['source'])}</span>"
            f"<time class='ea-meta'>{E(it['published'])}</time>"
            "</div>"
            f"<h3><a href='{E(it['url'])}'{ext}>{E(it['title'])}</a></h3>"
            f"<div class='ea-nc-foot'><a class='btn ghost' href='{E(it['url'])}'{ext}>{cta}</a>"
            f"<a class='ea-meta' href='{P}/news/'>All News &rarr;</a></div>"
            "</article>"
        )
        dots.append(
            f"<button class='ea-nc-dot{' is-active' if idx == 0 else ''}' type='button' "
            f"data-nc-dot='{idx}' aria-label='Show news slide {idx + 1}' "
            f"aria-pressed='{'true' if idx == 0 else 'false'}'></button>"
        )

    return (
        "<!--rr-news-carousel-->"
        "<section class='ea-section ea-news-carousel reveal' id='news-carousel' "
        "role='region' aria-roledescription='carousel' aria-labelledby='nc-heading' "
        "data-rr-carousel data-interval='6500'>"
        "<div class='ea-nc-head'>"
        "<div><span class='ea-kicker'>Live Switch 2 &amp; Nintendo Wire</span>"
        "<h2 id='nc-heading'>Rotating News Desk</h2></div>"
        "<div class='ea-nc-controls'>"
        f"<span class='ea-nc-count' data-nc-count>1 / {total}</span>"
        "<button class='ibtn' type='button' data-nc-prev aria-label='Previous news slide'>&larr;</button>"
        "<button class='ibtn' type='button' data-nc-toggle aria-pressed='false' aria-label='Pause slide rotation'>Pause</button>"
        "<button class='ibtn' type='button' data-nc-next aria-label='Next news slide'>&rarr;</button>"
        "</div></div>"
        "<div class='ea-nc-viewport' data-nc-viewport aria-live='off'>"
        + "".join(slides)
        + "</div>"
        "<div class='ea-nc-dots' role='tablist' aria-label='Choose news slide'>"
        + "".join(dots)
        + "</div></section>"
        "<!--/rr-news-carousel-->"
    )


def render_youtube_shelf_html(
    videos: list[dict[str, Any]],
    *,
    heading: str = "Ray's YouTube & Shorts Shelf",
    kicker: str = "Switch 2 Gameplay, Mario Kart World, Zelda & Disgaea Clips",
    show_filters: bool = True,
    shelf_id: str = "youtube-shelf",
) -> str:
    if not videos:
        return ""
    filter_defs = [
        ("all", "All"),
        ("mario", "Mario Kart"),
        ("zelda", "Zelda"),
        ("tactical-rpgs", "Disgaea / RPG"),
        ("switch-2-hardware", "Switch 2"),
        ("shorts", "Shorts"),
    ]
    filter_html = ""
    if show_filters:
        btns = "".join(
            f"<button class='chip' type='button' data-yt-filter='{k}' aria-pressed='{'true' if k == 'all' else 'false'}'>{E(lbl)}</button>"
            for k, lbl in filter_defs
        )
        filter_html = f"<div class='ea-filter-bar' role='toolbar' aria-label='Filter YouTube videos'>{btns}</div>"

    cards = []
    for v in videos:
        vid = v["id"]
        title = v["title"]
        pub = v.get("published", "")
        kicker_v = v.get("kicker", "Switch 2 · YouTube")
        tags = ",".join(v.get("tags", ["all"]))
        yt_url = v.get("url") or f"https://www.youtube.com/watch?v={vid}"
        cards.append(
            f"<article class='ea-video-card ea-card ea-yt-item' data-yt-tags='{E(tags)}'>"
            "<div class='ea-video-media'>"
            f"<button class='ea-vfacade' type='button' data-video-type='youtube' "
            f"data-src='{E(vid)}' data-title='{E(title)}' aria-label='Play YouTube video: {E(title)}'>"
            f"<img src='https://i.ytimg.com/vi/{E(vid)}/hqdefault.jpg' width='480' height='360' "
            f"loading='lazy' decoding='async' alt='{E(title)}'>"
            "<span class='ea-vpill'>YouTube</span>"
            "<span class='ea-play-medallion' aria-hidden='true'>"
            "<svg viewBox='0 0 24 24' width='22' height='22' fill='currentColor'><path d='M8 5v14l11-7z'/></svg>"
            "</span></button></div>"
            f"<div class='ea-vbody'><span class='ea-kicker'>{E(kicker_v)}</span>"
            f"<h3>{E(title)}</h3>"
            f"<div class='ea-vfoot'><time class='ea-meta' datetime='{E(pub)}'>{E(pub)}</time>"
            f"<a href='{E(yt_url)}' target='_blank' rel='noopener'>Watch on YouTube &rarr;</a></div></div>"
            "</article>"
        )

    return (
        "<!--rr-yt-shelf-->"
        f"<section class='ea-section ea-yt-shelf reveal' id='{E(shelf_id)}' aria-labelledby='{E(shelf_id)}-h' data-yt-shelf data-layout='carousel'>"
        "<div class='ea-showcase-head'>"
        f"<div><span class='ea-kicker'>{E(kicker)}</span><h2 id='{E(shelf_id)}-h'>{E(heading)}</h2></div>"
        "<div class='ea-yt-controls'>"
        "<button class='ibtn' type='button' data-yt-prev aria-label='Scroll videos left'>&larr;</button>"
        "<button class='ibtn' type='button' data-yt-next aria-label='Scroll videos right'>&rarr;</button>"
        "<button class='btn ghost' type='button' data-yt-layout aria-pressed='false'>Grid view</button>"
        f"<a class='btn ghost' href='{YT_CHANNEL_URL}' target='_blank' rel='noopener'>YouTube Channel &rarr;</a>"
        "</div></div>"
        f"{filter_html}"
        f"<p class='vh' role='status' aria-live='polite' data-yt-status>Showing {len(cards)} YouTube videos</p>"
        f"<div class='ea-yt-track' data-yt-track>{''.join(cards)}</div>"
        "</section>"
        "<!--/rr-yt-shelf-->"
    )


def inject_block(html_text: str, marker: str, block: str, anchor_patterns: list[str]) -> str:
    """Idempotently replace marker block or insert before the first matching anchor."""
    pat = re.compile(rf"<!--{re.escape(marker)}-->.*?<!--/{re.escape(marker)}-->\s*", re.S)
    cleaned = pat.sub("", html_text)
    if not block:
        return cleaned
    for anc in anchor_patterns:
        m = re.search(anc, cleaned)
        if m:
            pos = m.start()
            return cleaned[:pos] + block + "\n" + cleaned[pos:]
    # Fallback before </main>
    idx = cleaned.rfind("</main>")
    if idx != -1:
        return cleaned[:idx] + "\n" + block + "\n" + cleaned[idx:]
    return cleaned


def fix_videos_page_img_dims(html_text: str) -> str:
    """Ensure every <img> inside videos/index.html carries explicit width & height."""
    def _add_wh(m: re.Match[str]) -> str:
        tag = m.group(0)
        if "width=" in tag and "height=" in tag:
            return tag
        return tag[:-1] + " width='480' height='360'>" if tag.endswith(">") else tag
    return re.sub(r"<img\b[^>]*>", _add_wh, html_text)


def inject_video_jsonld(html_text: str, videos: list[dict[str, Any]]) -> str:
    """Idempotently inject VideoObject JSON-LD for embedded YouTube channel videos."""
    marker = "rr-yt-jsonld"
    pat = re.compile(rf"<!--{marker}-->.*?<!--/{marker}-->\s*", re.S)
    cleaned = pat.sub("", html_text)
    graph = [
        {
            "@type": "VideoObject",
            "name": v["title"],
            "description": f"{v['title']} — Nintendo Switch 2 gameplay and briefing clip by Ray.",
            "thumbnailUrl": [f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg"],
            "uploadDate": f"{v.get('published', '2026-12-21')}T12:00:00+01:00",
            "embedUrl": f"https://www.youtube-nocookie.com/embed/{v['id']}",
            "contentUrl": v.get("url") or f"https://www.youtube.com/watch?v={v['id']}",
            "publisher": {"@id": f"{BASE}/#org"},
            "inLanguage": "en",
            "isFamilyFriendly": True,
        }
        for v in videos[:12]
    ]
    ld = {"@context": "https://schema.org", "@graph": graph}
    script = (
        f"<!--{marker}-->"
        f"<script type=\"application/ld+json\">{json.dumps(ld, ensure_ascii=False)}</script>"
        f"<!--/{marker}-->"
    )
    pos = cleaned.find("</head>")
    if pos != -1:
        return cleaned[:pos] + script + "\n" + cleaned[pos:]
    return cleaned


def run_carousel_and_embeds_pass() -> dict[str, Any]:
    """Run the full carousel + YouTube embeds pass across home, videos, and niche hubs."""
    videos = load_channel_videos()
    news_items = load_rotating_news_items(limit=10)

    # 1. Homepage: Rotating News Carousel + YouTube & Shorts Shelf
    home_path = ROOT / "index.html"
    if home_path.exists():
        home_html = home_path.read_text(encoding="utf-8")
        carousel_html = render_news_carousel_html(news_items)
        yt_shelf_html = render_youtube_shelf_html(
            videos[:12],
            heading="Ray's YouTube & Shorts Shelf",
            kicker="Play Switch 2, Mario Kart World, Zelda & Disgaea Clips Inline",
            show_filters=True,
            shelf_id="youtube-shelf",
        )
        home_html = inject_block(
            home_html,
            "rr-news-carousel",
            carousel_html,
            [r"<section class='ea-showcase", r"<section[^>]+id='toolkit'", r"</main>"],
        )
        home_html = inject_block(
            home_html,
            "rr-yt-shelf",
            yt_shelf_html,
            [r"<section[^>]+id='toolkit'", r"<!--rr-quiz-cta-->", r"</main>"],
        )
        home_path.write_text(home_html, encoding="utf-8")

    # 2. Videos Hub (/videos/index.html)
    vid_path = ROOT / "videos" / "index.html"
    if vid_path.exists():
        vid_html = vid_path.read_text(encoding="utf-8")
        vid_shelf_html = render_youtube_shelf_html(
            videos,
            heading="Ray's Latest YouTube Videos & Shorts",
            kicker="Direct Privacy-Enhanced Embeds · Zero Layout Shift",
            show_filters=True,
            shelf_id="youtube-shelf",
        )
        vid_html = inject_block(
            vid_html,
            "rr-yt-shelf",
            vid_shelf_html,
            [r"<section class='ea-showcase", r"<section class='reveal'><h2>Latest RR Plays", r"</main>"],
        )
        vid_html = fix_videos_page_img_dims(vid_html)
        vid_html = inject_video_jsonld(vid_html, videos)
        vid_path.write_text(vid_html, encoding="utf-8")

    # 3. 6 Niche Category Hubs
    updated_niches: list[str] = []
    for slug, (tag, heading) in NICHE_VIDEO_MAP.items():
        n_path = ROOT / slug / "index.html"
        if not n_path.exists():
            continue
        n_html = n_path.read_text(encoding="utf-8")
        n_vids = pick_videos_for_topic(tag, limit=4)
        n_shelf = render_youtube_shelf_html(
            n_vids,
            heading=heading,
            kicker="RR Plays YouTube · Privacy-Enhanced Clips",
            show_filters=False,
            shelf_id="youtube-shelf",
        )
        n_html = inject_block(
            n_html,
            "rr-yt-shelf",
            n_shelf,
            [r"<section[^>]+id='playstyle-quiz'", r"</main>"],
        )
        n_path.write_text(n_html, encoding="utf-8")
        updated_niches.append(slug)

    result = {
        "news_slides": len(news_items),
        "youtube_videos": len(videos),
        "updated_niches": updated_niches,
    }
    print("carousel_and_embeds_pass:", json.dumps(result))
    return result


if __name__ == "__main__":
    run_carousel_and_embeds_pass()
