#!/usr/bin/env python3
"""RR Plays Network — 2027 Storefronts Generator (/shop/, /shop/switch-2/, /shop/retro/).

Reads verified live in-warehouse catalogs:
  - data/shop-reseller.json -> shop/switch-2/index.html (+ redirect stub at shop/reseller/index.html)
  - data/shop-retro.json    -> shop/retro/index.html
  - dual landing hub        -> shop/index.html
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
ITEM_FACTOR = 1.15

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
    return "2026122202"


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


def display_usd(it: dict[str, Any]) -> float:
    base = float(it.get("base_price_usd") or 0)
    return round(base * ITEM_FACTOR, 2)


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
        ("Home", f"{ROOT_PATH}/", False),
        ("Store Hub", f"{ROOT_PATH}/shop/", True),
        ("Switch 2 Store", f"{ROOT_PATH}/shop/switch-2/", False),
        ("Retro Store", f"{ROOT_PATH}/shop/retro/", False),
        ("Gear", f"{ROOT_PATH}/gear/", False),
        ("Retro Hub", f"{ROOT_PATH}/retro/", False),
        ("News", f"{ROOT_PATH}/news/", False),
        ("Network", f"{ROOT_PATH}/network/", False),
    ]
    nav_parts = []
    for label, href, is_glow in nav_links:
        cls = ' class="rr-shop-btn-glow"' if is_glow else ""
        cur = ' aria-current="page"' if active_nav == label else ""
        nav_parts.append(f'<a{cls} href="{href}"{cur}>{E(label)}</a>')
    nav_html = "".join(nav_parts)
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
<script src="{ROOT_PATH}/assets/shop-2027.js?v={asset_v}" defer></script>
<script type="application/ld+json">{ld_str}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{ROOT_PATH}/"><span class="brand-mark" aria-hidden="true">RR</span><span class="bt">RR Plays</span></a>
    <nav class="mainnav" aria-label="Primary">{nav_html}</nav>
    <div class="tools top-actions">
      <button class="ibtn rr-cart-trigger" type="button" data-rr-cart-open aria-label="Open shopping cart"><span aria-hidden="true">🛒</span><span class="rr-cart-badge" data-rr-cart-count>0</span></button>
      <button class="ibtn" type="button" data-theme-toggle aria-label="Switch theme" title="Switch theme">◐</button>
    </div>
  </div>
</header>
<main id="main" class="wrap" style="padding-top:1.5rem;padding-bottom:3rem">
{body_html}
</main>
<footer class="foot">
  <div class="ea-foot-disclaimer"><div class="wrap"><p><strong>Unofficial Nintendo Fan Site:</strong> RR Plays is an independent, all-ages Nintendo Switch 2 news, video, and store hub run by Ray — not affiliated with, endorsed by, or sponsored by Nintendo Co., Ltd. All game titles, trademarks, and official artwork belong to their respective owners.</p></div></div>
  <div class="wrap">
    <p class="sources" style="margin-top:.8rem">
      <a href="{ROOT_PATH}/">Home</a> ·
      <a href="{ROOT_PATH}/shop/">Store Hub</a> ·
      <a href="{ROOT_PATH}/shop/switch-2/">Switch 2 Store</a> ·
      <a href="{ROOT_PATH}/shop/retro/">Retro Store</a> ·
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
  var streamSec = document.querySelector('[data-stream-section]');
  if(!chips.length || !cards.length) return;
  function apply(cat){{
    var shown = 0;
    chips.forEach(function(c){{
      c.setAttribute('aria-pressed', String(c.getAttribute('data-shop-filter') === cat));
    }});
    cards.forEach(function(card){{
      var cCat = card.getAttribute('data-shop-cat');
      var ok = cat === 'all' || cCat === cat;
      card.hidden = !ok;
      if(ok) shown++;
    }});
    if(streamSec){{
      streamSec.hidden = (cat !== 'all' && cat !== 'support-stream');
    }}
    if(status) status.textContent = 'Showing ' + shown + ' verified in-warehouse items';
  }}
  chips.forEach(function(c){{
    c.addEventListener('click', function(){{ apply(c.getAttribute('data-shop-filter')); }});
  }});
}})();
</script>
</body>
</html>
"""


def render_card(it: dict[str, Any], shop_slug: str, pos: int) -> tuple[str, dict[str, Any]]:
    img = it.get("image") or f"{ROOT_PATH}/media/cards/home.jpg"
    iw = int(it.get("image_w") or 1200)
    ih = int(it.get("image_h") or 630)
    tier = it.get("fulfillment_tier") or "Global"
    tcls = tier_badge_class(tier)
    base_usd = float(it.get("base_price_usd") or 19.99)
    shown_usd = display_usd(it)
    weight_kg = float(it.get("weight_kg") or 0.35)
    dmin = int(it.get("dispatch_days_min") or 2)
    dmax = int(it.get("dispatch_days_max") or 4)
    vendor = it.get("merchant") or "RR Plays Store"
    review_btn = ""
    if it.get("review_url"):
        rlbl = it.get("review_label") or "Read Review"
        review_btn = f'<a class="btn ghost" href="{E(it["review_url"])}">{E(rlbl)} &rarr;</a>'
    price_str = "$" + f"{shown_usd:.2f}"
    card_html = (
        f'<article class="ea-card shop-card" data-shop-card data-shop-cat="{E(it.get("category", "all"))}">'
        f'<div class="shop-card-media">'
        f'<img src="{E(img)}" alt="{E(it["name"])}" width="{iw}" height="{ih}" loading="{"eager" if pos <= 3 else "lazy"}" decoding="async">'
        f'<div class="shop-card-pills">'
        f'<span class="shop-stock-pill">● In Warehouse</span>'
        f'<span class="shop-tier-pill {tcls}">{E(tier)}</span>'
        f'</div></div>'
        f'<div class="shop-card-body">'
        f'<div class="shop-card-meta"><span class="ea-kicker">{E(it.get("category_label", ""))}</span>'
        f'<span class="shop-highlight">{E(it.get("highlight_tag", "In Stock"))}</span></div>'
        f'<h3>{E(it["name"])}</h3>'
        f'<p class="shop-summary">{E(it.get("summary", ""))}</p>'
        f'<div class="shop-dispatch-line"><strong>Dispatches in {dmin}–{dmax} business days</strong> · Tracked delivery · c/o addressing supported</div>'
        f'<div class="shop-price-row">'
        f'<strong data-rr-base-usd="{base_usd:.2f}">{price_str}</strong>'
        f'<span class="sources">{E(vendor)}</span></div>'
        f'<div class="shop-card-actions">'
        f'<button type="button" class="btn" data-rr-add-cart="{E(it["id"])}" '
        f'data-rr-name="{E(it["name"])}" data-rr-shop="{E(shop_slug)}" '
        f'data-rr-base="{base_usd:.2f}" data-rr-weight="{weight_kg:.2f}" '
        f'data-rr-vendor="{E(vendor)}" data-rr-dmin="{dmin}" data-rr-dmax="{dmax}" '
        f'data-rr-img="{E(img)}">Add to Cart +</button>'
        f'<a class="btn ghost" href="{E(it["merchant_url"])}" target="_blank" rel="noopener sponsored">Details &rarr;</a>'
        f'{review_btn}</div></div></article>'
    )
    ld_item = {
        "@type": "ListItem",
        "position": pos,
        "item": {
            "@type": "Product",
            "name": it["name"],
            "description": it.get("summary", ""),
            "image": f"{BASE_URL}{img.replace(ROOT_PATH, '')}" if img.startswith(ROOT_PATH) else img,
            "brand": {"@type": "Brand", "name": vendor},
            "offers": {
                "@type": "Offer",
                "url": it["merchant_url"],
                "availability": "https://schema.org/InStock",
                "priceCurrency": "USD",
                "price": f"{shown_usd:.2f}",
            },
        },
    }
    return card_html, ld_item


def render_storefront_page(
    *,
    data: dict[str, Any],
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
    catalog_items = [it for it in items if not it.get("is_stream_merch")]
    stream_items = [it for it in items if it.get("is_stream_merch")]
    categories = data.get("categories", [{"id": "all", "label": "All In-Stock"}])
    updated_raw = data.get("updated_utc") or dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    updated_date = updated_raw[:10]

    chips_html = "".join(
        f'<button class="chip" type="button" data-shop-filter="{E(c["id"])}" aria-pressed="{"true" if idx == 0 else "false"}">{E(c["label"])}</button>'
        for idx, c in enumerate(categories)
    )

    catalog_cards: list[str] = []
    stream_cards: list[str] = []
    ld_items: list[dict[str, Any]] = []
    pos = 0
    for it in catalog_items:
        pos += 1
        ch, ldi = render_card(it, shop_slug, pos)
        catalog_cards.append(ch)
        ld_items.append(ldi)
    for it in stream_items:
        pos += 1
        ch, ldi = render_card(it, shop_slug, pos)
        stream_cards.append(ch)
        ld_items.append(ldi)

    body_html = f"""
<section class="hero shop-hero">
  <span class="ea-kicker">{E(kicker)}</span>
  <h1>{E(heading_main)} <span class="accent">{E(heading_accent)}</span></h1>
  <p class="lead">{E(lead)}</p>
  <div class="shop-kpi-bar" role="region" aria-label="Storefront verification status">
    <div class="shop-kpi"><strong>{len(items)}</strong><span>In-Warehouse SKUs</span></div>
    <div class="shop-kpi"><strong>0</strong><span>Discontinued Shown</span></div>
    <div class="shop-kpi"><strong>Tracked</strong><span>Mail · Parcel · Express</span></div>
    <div class="shop-kpi"><strong>{E(updated_date)}</strong><span>Warehouse Audit</span></div>
  </div>
  <div style="display:flex;flex-wrap:wrap;gap:.75rem;margin-top:1.15rem;align-items:center">
    <a class="btn rr-shop-btn-glow" href="{companion_href}">{E(companion_label)} &rarr;</a>
    <button type="button" class="btn ghost" data-rr-cart-open>Open Cart &amp; Shipping Calculator &rarr;</button>
    <a class="btn ghost" href="#support-the-stream">Support the Stream Merch &darr;</a>
  </div>
</section>

<section class="rr-inline-calc" data-rr-inline-calc aria-label="Live order and shipping calculator"></section>

<section class="ea-section" aria-label="Filter catalog">
  <div class="shop-filter-bar">
    {chips_html}
    <span class="sources" data-shop-status style="margin-left:auto;align-self:center">Showing {len(items)} verified in-warehouse items</span>
  </div>
  <div class="shop-grid">
    {"".join(catalog_cards)}
  </div>
</section>

<section class="shop-stream-section" id="support-the-stream" data-stream-section aria-labelledby="stream-merch-h">
  <div class="shop-stream-head">
    <div>
      <span class="ea-kicker">Original RR Plays Designs · Studio Collection</span>
      <h2 id="stream-merch-h" style="margin:.25rem 0 0">Support the Stream</h2>
      <p style="margin:.35rem 0 0;color:var(--muted);max-width:68ch">Ray&rsquo;s own original RR Plays studio gear — hoodies, tees, mugs, desk mats, stickers, and notebooks, shipped worldwide under the same Mail, Parcel, and Express rates.</p>
    </div>
    <button type="button" class="btn rr-shop-btn-glow" data-rr-cart-open>View Cart (<span data-rr-cart-count>0</span>)</button>
  </div>
  <div class="shop-grid">
    {"".join(stream_cards)}
  </div>
</section>

<section class="shop-trust-banner" aria-label="Shipping, delivery and checkout info">
  <div class="shop-trust-item">
    <strong>Verified In-Warehouse Stock Only</strong>
    <span>Every listing in the RR Plays Store is checked against current warehouse availability so discontinued or out-of-print items stay off the shelf.</span>
  </div>
  <div class="shop-trust-item">
    <strong>Realistic Send Times &amp; c/o Addressing</strong>
    <span>Each product lists realistic warehouse dispatch times (1–6 business days) paired with live Mail, Parcel, or Express transit windows. Optional c/o recipient lines are supported where destination carriers permit.</span>
  </div>
  <div class="shop-trust-item">
    <strong>Checkout Opening Soon</strong>
    <span>Build your cart and calculate your complete estimated total (items, shipping, flat €5.00 handling fee, and destination VAT) now. Orders are held until payment processing goes live.</span>
  </div>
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
                "name": f"{data.get('shop_name', title)} Active In-Warehouse Catalog",
                "numberOfItems": len(ld_items),
                "itemListElement": ld_items,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "RR Plays", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": "Store", "item": f"{BASE_URL}/shop/"},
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


def render_shop_hub(switch2_count: int, retro_count: int, asset_v: str) -> str:
    body_html = f"""
<section class="hero shop-hero">
  <span class="ea-kicker">RR Plays 2027 Store · Strictly In-Warehouse Stock</span>
  <h1>RR Plays Switch 2 <span class="accent">&amp; Retro Nintendo Store</span></h1>
  <p class="lead">Two curated 2027 storefronts stocked with verified in-warehouse Switch 2 hardware, official &amp; rare Nintendo plushies, trading cards, notebooks, coloring books, diaries, and original Support the Stream merch — zero discontinued memorabilia.</p>
  <div style="display:flex;flex-wrap:wrap;gap:.75rem;margin-top:1.15rem">
    <a class="btn rr-shop-btn-glow" href="{ROOT_PATH}/shop/switch-2/">Enter Switch 2 Store ({switch2_count}) &rarr;</a>
    <a class="btn rr-shop-btn-glow" href="{ROOT_PATH}/shop/retro/">Enter Retro Store ({retro_count}) &rarr;</a>
    <button type="button" class="btn ghost" data-rr-cart-open>Open Cart &amp; Calculator</button>
  </div>
</section>

<section class="rr-inline-calc" data-rr-inline-calc aria-label="Live order and shipping calculator"></section>

<section class="ea-section">
  <div class="shop-grid" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,310px),1fr))">
    <article class="ea-card shop-card" style="padding:1.5rem">
      <span class="ea-kicker">Switch 2 Hardware · Official Merch · TCG · Support the Stream</span>
      <h2 style="margin-top:.35rem">RR Plays Switch 2 Store</h2>
      <p style="margin-top:.5rem;color:var(--muted)">{switch2_count} live in-warehouse Switch 2 consoles, GameChat Camera, Pro Controller 2, microSD Express, 4K60 capture gear, Pokémon/Kirby/Mario/Zelda plushies, TCG boxes, amiibo cards, official notebooks, coloring books, diaries, and Support the Stream merch.</p>
      <div style="margin-top:1.1rem"><a class="btn rr-shop-btn-glow" href="{ROOT_PATH}/shop/switch-2/">Shop Switch 2 &amp; Merch &rarr;</a></div>
    </article>
    <article class="ea-card shop-card" style="padding:1.5rem">
      <span class="ea-kicker">NSO Classics · 4K Scalers · Rare Merch · Support the Stream</span>
      <h2 style="margin-top:.35rem">RR Plays Retro Store</h2>
      <p style="margin-top:.5rem;color:var(--muted)">{retro_count} live in-warehouse NSO wireless controllers, RetroTINK 4K scalers, archival PET cartridge cases, Sitting Cuties &amp; classic plushies, TCG tins, enamel pins, official lore hardcovers, coloring books, diaries, and Support the Stream merch.</p>
      <div style="margin-top:1.1rem"><a class="btn rr-shop-btn-glow" href="{ROOT_PATH}/shop/retro/">Shop Retro &amp; Merch &rarr;</a></div>
    </article>
  </div>
</section>
"""
    json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "name": "RR Plays 2027 Store",
                "url": f"{BASE_URL}/shop/",
                "description": "RR Plays Switch 2 Store and RR Plays Retro Store with verified in-warehouse stock, persistent cart, and live shipping calculator.",
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "RR Plays", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": "Store", "item": f"{BASE_URL}/shop/"},
                ],
            },
        ],
    }
    return render_shell(
        title="RR Plays Switch 2 Store & Retro Nintendo Store (2027) | RR Plays",
        description="Browse verified in-warehouse Switch 2 gear, official Nintendo plushies, trading cards, notebooks, coloring books, diaries, retro classics, and Support the Stream merch.",
        canonical_path="/shop/",
        active_nav="Store Hub",
        body_html=body_html,
        json_ld=json_ld,
        asset_v=asset_v,
    )


def render_redirect_stub(target_path: str) -> str:
    abs_target = f"{BASE_URL}{target_path}"
    rel_target = f"{ROOT_PATH}{target_path}"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#120a0c">
<meta name="robots" content="noindex,follow,max-image-preview:large">
<title>Redirecting to RR Plays Switch 2 Store</title>
<link rel="canonical" href="{abs_target}">
<meta http-equiv="refresh" content="0; url={rel_target}">
<script>location.replace({json.dumps(rel_target)});</script>
</head>
<body style="background:#120a0c;color:#f7eef0;font-family:system-ui,sans-serif;padding:2rem">
<p>Redirecting to <a style="color:#fcd34d" href="{rel_target}">RR Plays Switch 2 Store</a>&hellip;</p>
</body>
</html>
"""


def update_sitemap() -> None:
    sm = REPO / "sitemap-pages.xml"
    if not sm.exists():
        return
    txt = sm.read_text(encoding="utf-8", errors="replace")
    txt = re.sub(r"\s*<url><loc>[^<]*/shop/reseller/</loc>.*?</url>", "", txt)
    today = dt.date.today().isoformat()
    additions = []
    for path in ("/shop/", "/shop/switch-2/", "/shop/retro/"):
        url = f"{BASE_URL}{path}"
        if url not in txt:
            additions.append(f"  <url><loc>{url}</loc><lastmod>{today}</lastmod><priority>0.8</priority></url>")
    if additions and "</urlset>" in txt:
        txt = txt.replace("</urlset>", "\n".join(additions) + "\n</urlset>")
    sm.write_text(txt, encoding="utf-8")


def main() -> dict[str, int]:
    asset_v = detect_asset_version()
    switch2_data = load_json(REPO / "data" / "shop-reseller.json")
    retro_data = load_json(REPO / "data" / "shop-retro.json")
    archived_data = load_json(REPO / "data" / "shop-archived.json")
    archived_items = archived_data.get("items", [])

    switch2_active = [it for it in switch2_data.get("items", []) if it.get("stock_status") == "in_stock"]
    retro_active = [it for it in retro_data.get("items", []) if it.get("stock_status") == "in_stock"]

    switch2_html = render_storefront_page(
        data=switch2_data,
        shop_slug="switch-2",
        title="RR Plays Switch 2 Store — 2027 In-Warehouse Catalog | RR Plays",
        kicker="2027 RR Plays Switch 2 Store · Verified In-Warehouse Stock",
        heading_main="RR Plays",
        heading_accent="Switch 2 Store",
        lead="Verified in-warehouse Nintendo Switch 2 consoles, GameChat Camera, Pro Controller 2, official & rare Nintendo plushies, trading cards, notebooks, coloring books, diaries, and original Support the Stream merch.",
        active_nav="Switch 2 Store",
        companion_label="Visit RR Plays Retro Store",
        companion_href=f"{ROOT_PATH}/shop/retro/",
        asset_v=asset_v,
    )

    retro_html = render_storefront_page(
        data=retro_data,
        shop_slug="retro",
        title="RR Plays Retro Store — 2027 In-Warehouse Classics & Merch | RR Plays",
        kicker="2027 RR Plays Retro Store · Verified In-Warehouse Stock",
        heading_main="RR Plays",
        heading_accent="Retro Store",
        lead="Verified in-warehouse NSO classic wireless controllers, RetroTINK 4K scalers, archival cartridge protection, official Nintendo plushies, trading cards, lore books, coloring books, diaries, and Support the Stream merch.",
        active_nav="Retro Store",
        companion_label="Visit RR Plays Switch 2 Store",
        companion_href=f"{ROOT_PATH}/shop/switch-2/",
        asset_v=asset_v,
    )

    hub_html = render_shop_hub(len(switch2_active), len(retro_active), asset_v)
    redirect_html = render_redirect_stub("/shop/switch-2/")

    for rel, content in (
        ("shop/index.html", hub_html),
        ("shop/switch-2/index.html", switch2_html),
        ("shop/retro/index.html", retro_html),
        ("shop/reseller/index.html", redirect_html),
    ):
        out = REPO / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(content, encoding="utf-8")

    update_sitemap()
    summary = {
        "switch2_active": len(switch2_active),
        "retro_active": len(retro_active),
        "archived_total": len(archived_items),
    }
    print(f"storefronts_2027 built: switch2={summary['switch2_active']} retro={summary['retro_active']} archived={summary['archived_total']}")
    return summary


if __name__ == "__main__":
    main()
