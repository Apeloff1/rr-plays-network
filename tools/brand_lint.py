#!/usr/bin/env python3
"""RR Plays Network — 2027 Brand, Compliance, SEO & Cache-Bust Gate Linter.
Checks all generated HTML pages for:
  1. Zero visible forbidden copy ("auto"/"automated"/"autoblog"/"bot"/"scraper"/"cron", "Raymond Rendalsvik", "Battle Brothers", "Fan Wire", "@dagonay", "rr-plays.apps.grok.bot")
  2. Canonical unofficial Nintendo fan disclaimer on English pages
  3. Valid JSON-LD blocks (no unrendered {{placeholders}}, NewsMediaOrganization + ItemList on /, VideoObject + NewsArticle coverage)
  4. /fan-wire/ redirects carry robots noindex
  5. Unified assets/site.css?v= cache-bust token across all HTML pages
  6. Explicit width & height on <img> tags on primary hub pages
"""
import json, os, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NON_EN = {"af", "de", "es", "es-MX", "fr", "it", "ja", "nb", "nl", "pl", "pt-BR", "ru", "zh-Hans"}
FORBIDDEN_RE = re.compile(
    r"\b(auto|automated|automatically|auto-updated|auto-refresh|autoblog|scraper|cron|raymond\s+rendalsvik|battle\s+brothers|fan\s+wire|sunbro|sunbro\s+nation)\b|@dagonay|rr-plays\.apps\.grok\.bot",
    re.I,
)

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = False
        self.in_ld = False
        self.ld_buf = []
        self.ld_blocks = []
        self.chunks = []
        self.imgs = []
        self.metas = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in ("script", "style", "noscript", "svg"):
            if tag == "script" and d.get("type") == "application/ld+json":
                self.in_ld = True
                self.ld_buf = []
            self.skip = True
        elif tag == "img":
            self.imgs.append(d)
        elif tag == "meta":
            self.metas.append(d)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg"):
            if tag == "script" and self.in_ld:
                self.ld_blocks.append("".join(self.ld_buf))
                self.in_ld = False
            self.skip = False

    def handle_data(self, data):
        if self.in_ld:
            self.ld_buf.append(data)
        elif not self.skip:
            self.chunks.append(data)

def main():
    errors = []
    warnings = []
    css_versions = {}
    video_obj_pages = 0
    news_art_pages = 0
    total = 0

    for p in sorted(ROOT.rglob("*.html")):
        if ".git" in p.parts:
            continue
        rel = str(p.relative_to(ROOT))
        total += 1
        raw = p.read_text(encoding="utf-8", errors="replace")

        for m in re.findall(r'assets/site\.css\?v=([0-9A-Za-z_-]+)', raw):
            css_versions[m] = css_versions.get(m, 0) + 1

        parser = PageParser()
        parser.feed(raw)
        vis = " ".join(" ".join(parser.chunks).split())

        # 1. Forbidden strings in visible prose (ignore redirect stubs & newsletter fragments if needed? No, check ALL!)
        for m in FORBIDDEN_RE.finditer(vis):
            ctx = vis[max(0, m.start() - 25):min(len(vis), m.end() + 25)]
            # Allow legit game titles containing "Grand Theft Auto" or "Auto-Save" if any
            if re.search(r"grand theft auto", ctx, re.I):
                continue
            errors.append(f"FORBIDDEN_COPY {rel}: {m.group(0)!r} in ...{ctx}...")
            break

        # 2. Pinterest handle leak in newsletter
        if rel.startswith("newsletter/") and re.search(r"raymondrendalsvik|raymond\s+rendalsvik", vis, re.I):
            errors.append(f"PINTEREST_LEAK {rel}: visible Raymond/Pinterest handle found")

        # 3. /fan-wire/ noindex check
        if rel.startswith("fan-wire/") or rel.startswith("news/fan-wire/"):
            has_noindex = any(m.get("name", "").lower() == "robots" and "noindex" in m.get("content", "").lower() for m in parser.metas)
            if not has_noindex:
                errors.append(f"NOINDEX_MISSING {rel}: redirect missing robots noindex")

        # 4. JSON-LD validation
        for i, block in enumerate(parser.ld_blocks):
            if "{{" in block:
                errors.append(f"LD_PLACEHOLDER {rel} #{i}")
                continue
            try:
                json.loads(block)
            except Exception as e:
                errors.append(f"LD_INVALID {rel} #{i}: {e}")
            if '"VideoObject"' in block:
                video_obj_pages += 1
            if '"NewsArticle"' in block:
                news_art_pages += 1

        # 5. Primary hub img width/height check
        if rel in ("index.html", "videos/index.html", "news/index.html", "news/switch-2-hardware/index.html", "support/index.html"):
            no_wh = [im.get("src") for im in parser.imgs if not (im.get("width") and im.get("height"))]
            if no_wh:
                errors.append(f"IMG_NO_WH {rel}: {len(no_wh)} images missing width/height")


        # 7. Enforce canonical theme-color #120a0c on all non-redirect pages (Sev2-4)
        is_redirect = 'http-equiv="refresh"' in raw.lower()
        is_fragment = rel.endswith(".fragment.html")
        if not is_redirect and not is_fragment:
            tcs = [m.get("content", "").lower() for m in parser.metas if m.get("name", "").lower() == "theme-color"]
            if tcs != ["#120a0c"]:
                errors.append(f"THEME_COLOR {rel}: got {tcs}, expected ['#120a0c']")
            # 8. Enforce max-image-preview:large on all indexable pages (preserving noindex on fan-wire & 404)
            robs = [m.get("content", "").lower() for m in parser.metas if m.get("name", "").lower() == "robots"]
            is_noindex = any("noindex" in r for r in robs)
            if not is_noindex and not any("max-image-preview:large" in r for r in robs):
                errors.append(f"ROBOTS_PREVIEW {rel}: missing max-image-preview:large")

        # 6. Homepage specific schema & meta checks
        if rel == "index.html":
            if '"NewsMediaOrganization"' not in raw:
                errors.append("index.html: missing NewsMediaOrganization")
            if '"ItemList"' not in raw or "#featured" not in raw:
                errors.append("index.html: missing ItemList (#featured)")
            if "max-image-preview:large" not in raw:
                errors.append("index.html: missing max-image-preview:large")
            if "media/cards/home.jpg" not in raw:
                errors.append("index.html: missing uniform media/cards/home.jpg OG card")
            if 'content="#120a0c"' not in raw:
                errors.append("index.html: missing canonical theme-color #120a0c")

    css_txt = (ROOT / "assets" / "site.css").read_text(encoding="utf-8", errors="replace")
    if "space grotesk" in css_txt.lower() or "space-grotesk" in css_txt.lower():
        errors.append("FONT_DRIFT: Space Grotesk still referenced in assets/site.css")
    if (ROOT / "assets" / "fonts" / "space-grotesk-var.woff2").exists():
        errors.append("FONT_DRIFT: assets/fonts/space-grotesk-var.woff2 still exists")
    if len(css_versions) != 1:
        warnings.append(f"CSS_VERSION_DRIFT: {css_versions}")
    if video_obj_pages == 0:
        errors.append("SITE_WIDE: 0 VideoObject JSON-LD pages")
    if news_art_pages == 0:
        errors.append("SITE_WIDE: 0 NewsArticle JSON-LD pages")

    print(f"brand_lint scanned={total} errors={len(errors)} warnings={len(warnings)} css_versions={css_versions} video_obj_pages={video_obj_pages} news_art_pages={news_art_pages}")
    for e in errors[:25]:
        print("  ERR:", e)
    for w in warnings[:10]:
        print("  WARN:", w)
    sys.exit(1 if errors else 0)

if __name__ == "__main__":
    main()
