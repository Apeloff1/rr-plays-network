#!/usr/bin/env python3
"""RR Plays Network — 2027 Storefronts Generator (/shop/, /shop/reseller/, /shop/retro/).

Reads verified live catalogs:
  - data/shop-reseller.json -> shop/reseller/index.html
  - data/shop-retro.json    -> shop/retro/index.html
  - dual landing hub        -> shop/index.html

Strictly renders ONLY items with stock_status == "in_stock" (zero out-of-stock or
discontinued listings shown). Uniform Ember Archive 2027 design, valid Store + ItemList
+ BreadcrumbList JSON-LD, explicit image width/height, zero forbidden prose.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parent.parent
BASE_URL = "https://apeloff1.github.io/rr-plays-network"
ROOT_PATH = "/rr-plays-network"
E = html.escape

NL_CFG = json.dumps({
    "nlEndpoint": "https://api.follow.it/subscription-form/T3d1ZW5GQkh6WEUzLzlkRGNPTnFDY0xEdGhwOTRFa09NZFl4dytFYk42bm1VOEZNeTh6VWxRSVFPVWRpZjc4a0RQOU1BaVRCL2RrSzg2NjQ0Y0E1dnZ2NzIyQitTQXMzeVd3VWk4NEZ4dXhDdjZvY0VKTmpSMjRyWlYxejRnT3p8SDludW4rR0U4Sm11T1B0bTcweExzOXVOb0Jqdm5iZ1czZXJGNU5YOTNRaz0=/8",
    "nlPage": f"{BASE_URL}/newsletter/#subscribe",
    "nlFeed": f"{ROOT_PATH}/newsletter/feed.xml",
    "lang": "en",
    "nl": {
        "k": "Free weekly newsletter",
        "t": "Get Switch 2 Sunday",
        "d": "The happiest Nintendo news of the week, gathered by Ray every Sunday: new games, Switch 2 tips and Nintendo Direct recaps.",
        "email": "Your email",
        "btn": "Sign me up",
        "sending": "Sending\u2026",
        "ok": "Thanks! Please check your inbox to confirm your subscription.",
        "err": "Sorry, the sign-up didn't go through. You can subscribe on the newsletter page instead:",
        "link": "Open the newsletter page",
        "consent": "We only send the weekly Nintendo newsletter, and you can unsubscribe anytime.",
        "close": "Close newsletter offer",
    },
})


def detect_asset_version() -> str:
    idx = REPO / "index.html"
    if idx.exists():
        m = re.search(r"assets/site\.css\?v=([0-9A-Za-z_-]+)", idx.read_text(encoding="utf-8", errors="replace"))
        if m:
            return m.group(1)
    return "2026122105"


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"items": [], "categories": []}
    return json.loads(path.read_text(encoding="utf-8"))


def tier_badge_class(tier: str) -> str:
    t = tier.lower()
    if "local" in t:
        return "tier-local"
    if "continental" in t:
        return "tier-continental"
    return "tier-global"


def render_shell(
    *,
    title: str,
    description: str,
    canonical_path: str,
    active_nav: str,
    body_html: str,
    json_ld: dict[str, Any],
    asset_v: str,
) -> str:
    canon = f"{BASE_URL}{canonical_path}"
    ld_str = json.dumps(json_ld, ensure_ascii=False, separators=(",", ":"))
    nav_links = [
        ("Home", f"{ROOT_PATH}/"),
        ("Gear", f"{ROOT_PATH}/gear/"),
        ("Reseller Shop", f"{ROOT_PATH}/shop/reseller/"),
        ("Retro Shop", f"{ROOT_PATH}/shop/retro/"),
        ("Global", f"{ROOT_PATH}/global/"),
        ("Retro Hub", f"{ROOT_PATH}/retro/"),
        ("News", f"{ROOT_PATH}/news/"),
        ("Network", f"{ROOT_PATH}/network/"),
    ]
    nav_html = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if active_nav == label else ""}>{E(label)}</a>'
        for label, href in nav_links
    )
    return f"""<!doctype html>
<html lang="en" data-root="{ROOT_PATH}" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<script>(function(){{var h=document.documentElement;try{{var t=localStorage.getItem('rr-theme');if(!t)t='dark';h.dataset.theme=t}}catch(e){{h.dataset.theme='dark'}}h.classList.add('js')}})();</script>
<meta name="description" content="{E(description)}">
<meta name="theme-color" content="#120a0c">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="RR Plays Network">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(description)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE_URL}/media/cards/home.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@RRendalsvik">
<link rel="preload" href="{ROOT_PATH}/assets/fonts/anton.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{ROOT_PATH}/assets/fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{ROOT_PATH}/assets/site.css?v={asset_v}">
<link rel="icon" href="{ROOT_PATH}/assets/icon.svg" type="image/svg+xml">
<link rel="me" href="https://x.com/RRendalsvik">
<script>window.RR={NL_CFG}</script>
<script src="{ROOT_PATH}/assets/site.js?v={asset_v}" defer></script>
<script type="application/ld+json">{ld_str}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{ROOT_PATH}/">RR Plays</a>
    <nav class="nav" aria-label="Primary">{nav_html}</nav>
    <div class="top-actions">
      <button class="icon-btn" type="button" data-theme-toggle aria-label="Switch theme" title="Switch theme">◐</button>
    </div>
  </div>
</header>
<main id="main" class="wrap" style="padding-top:1.5rem;padding-bottom:3rem">
{body_html}
</main>
<footer class="foot">
  <div class="wrap">
    <p class="sources"><strong>Disclosure &amp; Fulfillment:</strong> All storefront listings link directly to verified official manufacturers and authorized partner merchants. Every listing is checked weekly so out-of-stock or discontinued hardware is removed promptly from the active catalog. RR Plays is an independent, unofficial Nintendo fan site by Ray — not affiliated with, sponsored by, or endorsed by Nintendo Co., Ltd.</p>
    <p class="sources" style="margin-top:.6rem">
      <a href="{ROOT_PATH}/">Home</a> ·
      <a href="{ROOT_PATH}/shop/reseller/">Reseller Shop</a> ·
      <a href="{ROOT_PATH}/shop/retro/">Retro Shop</a> ·
      <a href="{ROOT_PATH}/gear/">Gear Hub</a> ·
      <a href="{ROOT_PATH}/retro/">Retro Hub</a> ·
      <a href="{ROOT_PATH}/network/">19-Layer Network</a> ·
      <a href="https://x.com/RRendalsvik" rel="noopener">X @RRendalsvik</a>
    </p>
  </div>
</footer>
<script>
(function(){{
  var chips = document.querySelectorAll('[data-shop-filter]');
  var cards = document.querySelectorAll('[data-shop-card]');
  var status = document.querySelector('[data-shop-status]');
  if(!chips.length || !cards.length) return;
  function apply(cat){{
    var shown = 0;
    chips.forEach(function(c){{
      c.setAttribute('aria-pressed', String(c.getAttribute('data-shop-filter') === cat));
    }});
    cards.forEach(function(card){{
      var ok = cat === 'all' || card.getAttribute('data-shop-cat') === cat;
      card.hidden = !ok;
      if(ok) shown++;
    }});
    if(status) status.textContent = 'Showing ' + shown + ' verified in-stock items';
  }}
  chips.forEach(function(c){{
    c.addEventListener('click', function(){{ apply(c.getAttribute('data-shop-filter')); }});
  }});
}})();
</script>
</body>
</html>
"""


def render_storefront_page(
    *,
    data: dict[str, Any],
    archived_count: int,
    shop_slug: str,
    title: str,
    kicker: str,
    heading_main: str,
    heading_accent: str,
    lead: str,
    active_nav: str,
    companion_label: str,
    companion_href: str,
    asset_v: str,
) -> str:
    items = [it for it in data.get("items", []) if it.get("stock_status") == "in_stock"]
    categories = data.get("categories", [{"id": "all", "label": "All In-Stock"}])
    updated_raw = data.get("updated_utc") or dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    updated_date = updated_raw[:10]

    chips_html = "".join(
        f'<button class="chip" type="button" data-shop-filter="{E(c["id"])}" aria-pressed="{"true" if idx == 0 else "false"}">{E(c["label"])}</button>'
        for idx, c in enumerate(categories)
    )

    cards_html = []
    ld_items = []
    for pos, it in enumerate(items, start=1):
        img = it.get("image") or f"{ROOT_PATH}/media/cards/home.jpg"
        iw = int(it.get("image_w") or 1200)
        ih = int(it.get("image_h") or 630)
        tier = it.get("fulfillment_tier") or "Global"
        tcls = tier_badge_class(tier)
        review_btn = ""
        if it.get("review_url"):
            rlbl = it.get("review_label") or "Read Hands-On Review"
            review_btn = f'<a class="btn ghost" href="{E(it["review_url"])}">{E(rlbl)} &rarr;</a>'

        cards_html.append(
            f'<article class="ea-card shop-card" data-shop-card data-shop-cat="{E(it.get("category", "all"))}">'
            f'<div class="shop-card-media">'
            f'<img src="{E(img)}" alt="{E(it["name"])}" width="{iw}" height="{ih}" loading="{"eager" if pos <= 3 else "lazy"}" decoding="async">'
            f'<span class="shop-stock-pill">● In Stock</span>'
            f'<span class="shop-tier-pill {tcls}">{E(tier)}</span>'
            f'</div>'
            f'<div class="shop-card-body">'
            f'<div class="shop-card-meta"><span class="ea-kicker">{E(it.get("category_label", ""))}</span>'
            f'<span class="shop-highlight">{E(it.get("highlight_tag", "Verified"))}</span></div>'
            f'<h3>{E(it["name"])}</h3>'
            f'<p class="shop-summary">{E(it.get("summary", ""))}</p>'
            f'<div class="shop-price-row"><strong>{E(it.get("price_display", "Check Price"))}</strong>'
            f'<span class="sources">{E(it.get("merchant", ""))}</span></div>'
            f'<div class="shop-card-actions">'
            f'<a class="btn" href="{E(it["merchant_url"])}" target="_blank" rel="noopener sponsored">Check Live Stock &rarr;</a>'
            f'{review_btn}'
            f'</div>'
            f'</div></article>'
        )
        ld_items.append({
            "@type": "ListItem",
            "position": pos,
            "item": {
                "@type": "Product",
                "name": it["name"],
                "description": it.get("summary", ""),
                "image": f"{BASE_URL}{img.replace(ROOT_PATH, '')}" if img.startswith(ROOT_PATH) else img,
                "brand": {"@type": "Brand", "name": it.get("merchant", "Official Partner")},
                "offers": {
                    "@type": "Offer",
                    "url": it["merchant_url"],
                    "availability": "https://schema.org/InStock",
                    "priceCurrency": "USD",
                },
            },
        })

    body_html = f"""
<section class="hero shop-hero">
  <span class="ea-kicker">{E(kicker)}</span>
  <h1>{E(heading_main)} <span class="accent">{E(heading_accent)}</span></h1>
  <p class="lead">{E(lead)}</p>
  <div class="shop-kpi-bar" role="region" aria-label="Storefront verification status">
    <div class="shop-kpi"><strong>{len(items)}</strong><span>Verified In-Stock Listings</span></div>
    <div class="shop-kpi"><strong>0</strong><span>Out-of-Stock Shown</span></div>
    <div class="shop-kpi"><strong>{archived_count}</strong><span>Archived / Resting SKUs</span></div>
    <div class="shop-kpi"><strong>{E(updated_date)}</strong><span>Latest Stock Audit</span></div>
  </div>
  <div style="display:flex;flex-wrap:wrap;gap:.75rem;margin-top:1.1rem">
    <a class="btn" href="{companion_href}">{E(companion_label)} &rarr;</a>
    <a class="btn ghost" href="{ROOT_PATH}/gear/">Official Switch 2 Gear Hub &rarr;</a>
    <a class="btn ghost" href="{ROOT_PATH}/accessories/switch-2-gamechat-camera-review/">GameChat Camera 25k Review &rarr;</a>
  </div>
</section>

<section class="ea-section" aria-label="Filter catalog">
  <div class="shop-filter-bar">
    {chips_html}
    <span class="sources" data-shop-status style="margin-left:auto;align-self:center">Showing {len(items)} verified in-stock items</span>
  </div>
  <div class="shop-grid">
    {"".join(cards_html)}
  </div>
</section>

<section class="ea-card" style="padding:1.35rem;margin-top:2rem">
  <span class="ea-kicker">2027 Storefront Standard · Zero Manual Handling</span>
  <h2 style="margin-top:.35rem">How Our Catalog Stays Current</h2>
  <p style="margin-top:.5rem;color:var(--muted)">Every item in this storefront links directly to verified official manufacturers or authorized fulfillment partners across Local Fast-Ship, Continental, and Global tiers. Weekly stock checks remove any discontinued or sold-out hardware cleanly from the public shelf, and weekly catalog sweeps bring newly released Switch 2 gear, special editions, and retro hardware right into view.</p>
</section>
"""

    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Store",
                "@id": f"{BASE_URL}/shop/{shop_slug}/#store",
                "name": data.get("shop_name", title),
                "url": f"{BASE_URL}/shop/{shop_slug}/",
                "description": lead,
                "image": f"{BASE_URL}/media/cards/home.jpg",
                "parentOrganization": {"@id": f"{BASE_URL}/#org"},
            },
            {
                "@type": "ItemList",
                "@id": f"{BASE_URL}/shop/{shop_slug}/#catalog",
                "name": f"{data.get('shop_name', title)} Active In-Stock Catalog",
                "numberOfItems": len(ld_items),
                "itemListElement": ld_items,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "RR Plays", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": "Shops", "item": f"{BASE_URL}/shop/"},
                    {"@type": "ListItem", "position": 3, "name": active_nav, "item": f"{BASE_URL}/shop/{shop_slug}/"},
                ],
            },
        ],
    }

    return render_shell(
        title=title,
        description=lead,
        canonical_path=f"/shop/{shop_slug}/",
        active_nav=active_nav,
        body_html=body_html,
        json_ld=json_ld,
        asset_v=asset_v,
    )


def render_shop_hub(reseller_count: int, retro_count: int, asset_v: str) -> str:
    body_html = f"""
<section class="hero shop-hero">
  <span class="ea-kicker">RR Plays 2027 Verified Storefronts · Zero Out-of-Stock Listings</span>
  <h1>Official Reseller <span class="accent">&amp; Retro Nintendo Shops</span></h1>
  <p class="lead">Two curated, partner-fulfilled storefronts checked weekly for live availability and refreshed weekly with new Nintendo Switch 2 releases, special editions, capture gear, and classic retro hardware.</p>
</section>
<section class="ea-section">
  <div class="shop-grid" style="grid-template-columns:repeat(auto-fit,minmax(300px,1fr))">
    <article class="ea-card shop-card" style="padding:1.5rem">
      <span class="ea-kicker">Left Rail Spotlight · Switch 2 &amp; Pro Gear</span>
      <h2 style="margin-top:.35rem">Official Switch 2 Reseller Shop</h2>
      <p style="margin-top:.5rem;color:var(--muted)">{reseller_count} live in-stock Switch 2 systems, GameChat Camera, Pro Controller 2, Joy-Con 2 pairs, microSD Express storage, amiibo waves, and 4K60 capture cards.</p>
      <div style="margin-top:1.1rem"><a class="btn" href="{ROOT_PATH}/shop/reseller/">Enter Reseller Shop &rarr;</a></div>
    </article>
    <article class="ea-card shop-card" style="padding:1.5rem">
      <span class="ea-kicker">Right Rail Spotlight · Classics &amp; Collector Vault</span>
      <h2 style="margin-top:.35rem">Retro Nintendo Shop</h2>
      <p style="margin-top:.5rem;color:var(--muted)">{retro_count} live in-stock NSO classic wireless controllers, FPGA consoles, 4K retro upscalers, archival PET cartridge protectors, and official Nintendo lore hardcovers.</p>
      <div style="margin-top:1.1rem"><a class="btn" href="{ROOT_PATH}/shop/retro/">Enter Retro Shop &rarr;</a></div>
    </article>
  </div>
</section>
"""
    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": "RR Plays Verified Shops",
                "url": f"{BASE_URL}/shop/",
                "description": "Official Switch 2 Reseller Shop and Retro Nintendo Shop with live weekly stock verification.",
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "RR Plays", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": "Shops", "item": f"{BASE_URL}/shop/"},
                ],
            },
        ],
    }
    return render_shell(
        title="Official Switch 2 Reseller Shop & Retro Nintendo Shop | RR Plays",
        description="Browse verified in-stock Switch 2 consoles, GameChat Camera, Pro gear, NSO wireless controllers, and retro Nintendo collector essentials.",
        canonical_path="/shop/",
        active_nav="Reseller Shop",
        body_html=body_html,
        json_ld=json_ld,
        asset_v=asset_v,
    )


def update_sitemap() -> None:
    sm = REPO / "sitemap-pages.xml"
    if not sm.exists():
        return
    txt = sm.read_text(encoding="utf-8", errors="replace")
    today = dt.date.today().isoformat()
    additions = []
    for path in ("/shop/", "/shop/reseller/", "/shop/retro/"):
        url = f"{BASE_URL}{path}"
        if url not in txt:
            additions.append(f"  <url><loc>{url}</loc><lastmod>{today}</lastmod><priority>0.8</priority></url>")
    if additions and "</urlset>" in txt:
        txt = txt.replace("</urlset>", "\n".join(additions) + "\n</urlset>")
        sm.write_text(txt, encoding="utf-8")


def main() -> dict[str, int]:
    asset_v = detect_asset_version()
    reseller_data = load_json(REPO / "data" / "shop-reseller.json")
    retro_data = load_json(REPO / "data" / "shop-retro.json")
    archived_data = load_json(REPO / "data" / "shop-archived.json")
    archived_items = archived_data.get("items", [])

    reseller_archived = sum(1 for x in archived_items if x.get("shop") == "reseller")
    retro_archived = sum(1 for x in archived_items if x.get("shop") == "retro")

    reseller_active = [it for it in reseller_data.get("items", []) if it.get("stock_status") == "in_stock"]
    retro_active = [it for it in retro_data.get("items", []) if it.get("stock_status") == "in_stock"]

    reseller_html = render_storefront_page(
        data=reseller_data,
        archived_count=reseller_archived,
        shop_slug="reseller",
        title="Official Switch 2 Reseller Shop — Verified In-Stock Gear | RR Plays",
        kicker="2027 Verified Switch 2 Storefront · Weekly Stock Check",
        heading_main="Official Switch 2",
        heading_accent="Reseller Shop",
        lead="Verified in-stock Nintendo Switch 2 consoles, GameChat Camera, Pro Controller 2, Joy-Con 2 pairs, microSD Express storage, special editions, and 4K60 capture cards—zero sold-out clutter.",
        active_nav="Reseller Shop",
        companion_label="Visit Retro Nintendo Shop",
        companion_href=f"{ROOT_PATH}/shop/retro/",
        asset_v=asset_v,
    )

    retro_html = render_storefront_page(
        data=retro_data,
        archived_count=retro_archived,
        shop_slug="retro",
        title="Retro Nintendo Shop — NSO Controllers, FPGA & Collector Gear | RR Plays",
        kicker="2027 Verified Retro Storefront · Weekly Stock Check",
        heading_main="Retro Nintendo",
        heading_accent="Collector Shop",
        lead="Verified in-stock Nintendo Switch Online classic wireless controllers, FPGA retro hardware, 4K scalers, archival cartridge protection, and official Nintendo lore volumes.",
        active_nav="Retro Shop",
        companion_label="Visit Official Switch 2 Reseller Shop",
        companion_href=f"{ROOT_PATH}/shop/reseller/",
        asset_v=asset_v,
    )

    hub_html = render_shop_hub(len(reseller_active), len(retro_active), asset_v)

    for rel, content in (
        ("shop/index.html", hub_html),
        ("shop/reseller/index.html", reseller_html),
        ("shop/retro/index.html", retro_html),
    ):
        out = REPO / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(content, encoding="utf-8")

    update_sitemap()
    summary = {
        "reseller_active": len(reseller_active),
        "retro_active": len(retro_active),
        "archived_total": len(archived_items),
    }
    print(f"storefronts_2027 built: reseller={summary['reseller_active']} retro={summary['retro_active']} archived={summary['archived_total']}")
    return summary


if __name__ == "__main__":
    main()
