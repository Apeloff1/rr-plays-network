#!/usr/bin/env python3
"""RR Plays Network — Niche Category Hubs & Interactive Email-Capture Questionnaire (/quiz/)."""
import json, os, re

DISCORD_URL = "https://discord.gg/n2mPDVCrST"
X_URL = "https://x.com/RRendalsvik"

NICHE_HUBS = [
    {
        "slug": "indie-gems",
        "title": "Indie & Hidden Gems",
        "short": "Indie Gems",
        "kicker": "Curated eShop & Switch 2 Indies",
        "seo_title": "Switch 2 Indie & Hidden Gems Hub | RR Plays",
        "desc": "Proof-first Nintendo Switch 2 indie recommendations by Ray: 60fps hidden gems under €20, Metroidvanias, cozy adventures, and eShop standouts worth your time.",
        "summary": "60fps eShop standouts, inventive Metroidvanias, and under-€20 hidden gems tested on Switch 2.",
        "discord_channel": "#switch-2-cheatsheets",
        "toolkit_hash": "#session-deck",
        "toolkit_label": "Tonight's Session Deck",
        "related_existing": [
            ("eShop Deals & Sales", "/deals/", "Live Nintendo eShop price drops and value picks."),
            ("eShop Deals News", "/news/eshop-deals/", "Fresh eShop sale coverage and bundle updates."),
            ("Metroid Pages", "/metroid/", "Exploration-first action lineage for Metroidvania fans."),
            ("Castlevania Pages", "/castlevania/", "43 gothic action classics and modern Switch collections."),
        ],
        "picks": [
            ("60fps Under-€20 Picks", "Value Proof", "Compact, high-craft indies that run locked at 60fps in both handheld and docked Switch 2 play without filler.", "/deals/"),
            ("Modern Metroidvanias", "Exploration", "Tight combat, crisp map design, and quick-resume friendly exploration loops inspired by Super Metroid and Symphony of the Night.", "/metroid/"),
            ("Cozy & Inventive Gems", "All-Ages", "Warm puzzle-adventures, narrative indies, and short weekend completions that shine on the Switch 2 handheld screen.", "/news/kid-friendly/"),
            ("eShop Sale Timing", "Smart Buying", "Track historical lows and weekend publisher sales before paying full price on digital indies.", "/news/eshop-deals/"),
        ],
        "checklist": [
            ("Frame-rate check", "Prioritize indies that hold a steady 60fps or 120fps target in handheld mode."),
            ("Session length", "Keep one 20-minute run-based indie installed alongside your main 60-hour adventure."),
            ("eShop wishlist rhythm", "Check Friday eShop refreshes and our Deals hub before buying full-price digital titles."),
            ("Physical vs digital", "Save cartridge space for flagship releases and keep fast-boot indies on internal or microSD Express storage."),
        ],
        "keywords": "indie games switch 2 hidden gems eshop under 20 metroidvania cozy",
    },
    {
        "slug": "tactical-rpgs",
        "title": "Tactical RPGs & Disgaea",
        "short": "Tactical RPGs",
        "kicker": "Grid Strategy & Deep Systems",
        "seo_title": "Tactical RPGs & Disgaea on Switch 2 | RR Plays",
        "desc": "Grid-based strategy, Disgaea Item World builds, Fire Emblem-style tactics, and turn-based RPG guides for Nintendo Switch 2 players.",
        "summary": "Disgaea Item World notes, grid strategy builds, and deep turn-based RPGs built for long Switch 2 sessions.",
        "discord_channel": "#switch-2-cheatsheets",
        "toolkit_hash": "#session-deck",
        "toolkit_label": "Disgaea & RPG Session Prompts",
        "related_existing": [
            ("Switch 2 Toolkit", "/toolkit/#session-deck", "Grab a focused Disgaea or RPG session prompt in one click."),
            ("Pokémon Pages", "/pokemon/", "77 turn-based & action RPG entries from Red & Blue to Legends: Z-A."),
            ("Release Calendar", "/releases/", "Upcoming Nintendo Switch 2 RPG and strategy release dates."),
            ("Switch 2 News", "/news/switch-2-hardware/", "Firmware and backward-compatibility notes for long RPG saves."),
        ],
        "picks": [
            ("Disgaea & Item World Loops", "Deep Systems", "Fast floor-clearing setups, team synergy tips, and clean ways to structure 45-minute Item World grinds without burnout.", "/toolkit/#session-deck"),
            ("Grid-Based Tactics", "Turn-Based", "Positioning fundamentals, turn-order control, and class-promotion planning across Nintendo's strategy library.", "/releases/"),
            ("Handheld Suspend Power", "Switch 2 Edge", "Sleep-mode resume turns 100-hour tactical campaigns into effortless 15-minute couch or travel chapters.", "/guides/nintendo-switch-2-setup/"),
            ("RPG Release Radar", "Upcoming", "Stay ahead of new Switch 2 tactical RPG announcements, Direct reveals, and physical launch windows.", "/news/nintendo-direct/"),
        ],
        "checklist": [
            ("Build a core 5-unit squad", "Focus resources on a tight front line plus one support caster instead of spreading XP thin."),
            ("Use sleep-mode bookmarks", "Suspend mid-battle on Switch 2 when a long tactical map runs past midnight."),
            ("Keep one build note", "Log your party roles and skill goals before a multi-day break so you resume cleanly."),
            ("Check backward-compat smoothness", "Older Switch tactical RPGs benefit from faster load times on Switch 2 storage."),
        ],
        "keywords": "tactical rpg disgaea item world fire emblem strategy turn based switch 2",
    },
    {
        "slug": "benchmarks",
        "title": "Speedruns, Mechanics & Benchmarks",
        "short": "Benchmarks",
        "kicker": "120 Hz Proof & Lap Splits",
        "seo_title": "Switch 2 Benchmarks, 120 Hz & Speedrun Mechanics | RR Plays",
        "desc": "Hands-on Nintendo Switch 2 performance proof: docked 120 Hz verification, Mario Kart World lap split tracking, frame-rate notes, and movement mechanics.",
        "summary": "Docked 120 Hz checks, Mario Kart World lap splits, frame-time proof, and clean movement mechanics.",
        "discord_channel": "#clip-drop-and-feedback",
        "toolkit_hash": "#lap-splits",
        "toolkit_label": "Lap Split Calculator & 120 Hz Check",
        "related_existing": [
            ("Lap Split Calculator", "/toolkit/#lap-splits", "Compare two 3-lap Mario Kart World runs and copy exact deltas."),
            ("120 Hz Docked Guide", "/guides/nintendo-switch-2-120fps/", "Verify real 120 Hz TV and capture output step by step."),
            ("Switch 2 Hardware News", "/news/switch-2-hardware/", "Firmware, VRR, HDR, and display-mode updates."),
            ("Video Briefings", "/videos/", "60fps studio briefings and Switch 2 gameplay proof clips."),
        ],
        "picks": [
            ("Mario Kart World Lap Splits", "Time Trials", "Compare two 3-lap attempts lap-by-lap, isolate the exact corner that gained or lost time, and copy a clean delta card.", "/toolkit/#lap-splits"),
            ("Docked 120 Hz Verification", "Display Proof", "Confirm your HDMI 2.1 port, TV signal readout, and in-game Performance mode—since the HOME Menu stays at 60 Hz.", "/toolkit/#check-120hz"),
            ("Metroid & Mario Movement Tech", "Mechanics", "Master crisp platforming lines, boss punish windows, and consistent movement across Metroid Prime 4 and Mario Kart World.", "/metroid/"),
            ("Capture & Frame-Time Discipline", "Recording", "Test dock-to-TV direct first, hold HDR and VRR steady, and log firmware versions alongside every benchmark clip.", "/guides/nintendo-switch-2-120fps/"),
        ],
        "checklist": [
            ("Verify in active gameplay", "Read your TV's native HDMI signal info while a 120 fps mode is running, not on the HOME Menu."),
            ("Change one setting at a time", "Toggle HDR, VRR, or capture passthrough individually so you know what fixed a signal drop."),
            ("Log lap splits immediately", "Drop times into Ray's Lap Split Calculator right after a run while the line is fresh."),
            ("Share 15–45s proof clips", "Drop tight gameplay clips in #clip-drop-and-feedback on Discord for fast route feedback."),
        ],
        "keywords": "switch 2 120hz 120fps benchmarks speedruns mario kart world lap splits frame rate",
    },
    {
        "slug": "accessories",
        "title": "Accessories, Controllers & Handheld Tech",
        "short": "Accessories",
        "kicker": "Controllers, Docks & Storage",
        "seo_title": "Switch 2 Accessories, Controllers & Handheld Tech | RR Plays",
        "desc": "Practical Nintendo Switch 2 accessory and setup guides by Ray: Joy-Con 2 ergonomics, Pro controllers, docks, microSD Express storage, and travel Wi-Fi.",
        "summary": "Joy-Con 2 ergonomics, Pro controllers, HDMI 2.1 docks, microSD Express storage, and travel setups.",
        "discord_channel": "#switch-2-cheatsheets",
        "toolkit_hash": "#check-120hz",
        "toolkit_label": "120 Hz TV & Setup Check",
        "related_existing": [
            ("Switch 2 Gear & Pro Hub", "/gear/", "Official Switch 2 gear, GameChat Camera review, special editions & 2026 capture setup."),
            ("Switch 2 Setup Guide", "/guides/nintendo-switch-2-setup/", "Day-one Switch 2 settings, display calibration, and transfers."),
            ("Hotel Wi-Fi Guide", "/guides/nintendo-switch-2-hotel-wifi/", "Connect Switch 2 cleanly on captive-portal hotel networks."),
            ("Switch 2 Hardware News", "/news/switch-2-hardware/", "Official hardware announcements, firmware notes, and peripherals."),
            ("Holiday & Bundle Offers", "/guides/nintendo-switch-2-holiday-offers/", "Current Switch 2 console bundles and value checks."),
        ],
        "picks": [
            ("Day-One Dock & TV Setup", "Docked Play", "Pair the official Switch 2 dock with a verified high-speed HDMI cable and native 120 Hz TV input for clean HDR and VRR.", "/guides/nintendo-switch-2-setup/"),
            ("Joy-Con 2 & Pro Control", "Ergonomics", "Choose the right controller for long Mario Kart World races, mouse-mode precision, or relaxed handheld nights.", "/news/switch-2-hardware/"),
            ("Storage & Travel Kit", "Portable", "Plan microSD Express storage capacity, slim protective cases, and USB-C power banks before a flight or weekend trip.", "/guides/nintendo-switch-2-hotel-wifi/"),
            ("Capture & Stream Desk", "Creators", "Clean pass-through cabling, audio routing, and zero-clutter desk checks before going live.", "/toolkit/#check-120hz"),
        ],
        "checklist": [
            ("Verify HDMI cable spec", "Use the included Ultra High Speed HDMI cable for docked 4K / 120 Hz reliability."),
            ("Confirm microSD Express", "Switch 2 requires microSD Express cards for fast game loads—check the EX mark before buying."),
            ("Test travel Wi-Fi early", "Bookmark our hotel Wi-Fi walkthrough before traveling so captive portals never stall a session."),
            ("Keep one spare USB-C cable", "A dedicated PD-rated cable in your travel case saves dock tear-downs."),
        ],
        "keywords": "switch 2 accessories controllers joy-con 2 pro controller dock microsd express handheld",
    },
    {
        "slug": "coop-multiplayer",
        "title": "Co-op & Local Multiplayer",
        "short": "Co-op & Party",
        "kicker": "Couch Co-op & Family Nights",
        "seo_title": "Switch 2 Co-op & Local Multiplayer Hub | RR Plays",
        "desc": "Best Nintendo Switch 2 couch co-op, 4-player family nights, Mario Kart World races, Super Mario Party Jamboree boards, and split-screen picks.",
        "summary": "Couch co-op sessions, 4-player Mario Kart World & Jamboree nights, and all-ages local multiplayer.",
        "discord_channel": "#live-on-x",
        "toolkit_hash": "#session-deck",
        "toolkit_label": "Couch Co-op Session Deck",
        "related_existing": [
            ("Family Gaming News", "/news/family-gaming/", "All-ages Nintendo news and co-op updates."),
            ("Kid-Friendly Games", "/news/kid-friendly/", "Welcoming picks for younger players and mixed-skill couches."),
            ("Mario Pages", "/mario/", "160 Mario games including Mario Kart World, Wonder, and Jamboree."),
            ("Kirby Pages", "/kirby/", "39 joyful co-op adventures including Forgotten Land and Air Riders."),
        ],
        "picks": [
            ("Mario Kart World Couch Nights", "4-Player Racing", "Open-world cruises, knockout cups, and balanced rulesets so newcomers and veterans both laugh all night.", "/mario/mario-kart-world/"),
            ("Super Mario Party Jamboree", "Party Boards", "Pick board length by group energy—10 turns for weeknights, 20 turns for Friday marathons.", "/mario/super-mario-party-jamboree/"),
            ("Kirby & Wonder Co-op", "Drop-In Fun", "Forgiving co-op platformers where second players can jump in without pressure or frustrating timers.", "/kirby/kirby-and-the-forgotten-land/"),
            ("eShop Family Gifting Check", "Family Groups", "Verify region and family-group settings before gifting digital co-op games to another Switch 2.", "/toolkit/#check-gifting"),
        ],
        "checklist": [
            ("Charge extra controllers early", "Sync all Joy-Con 2 and Pro controllers 30 minutes before guests arrive."),
            ("Match turn count to the clock", "Use our Session Deck to pick a 30-, 60-, or 90-minute multiplayer format."),
            ("Turn on Smart Steering for newcomers", "In Mario Kart, assist toggles keep mixed-skill couches competitive from race one."),
            ("Rotate one co-op + one party game", "Pair a team adventure like Kirby or Wonder with a competitive closer like Mario Kart World."),
        ],
        "keywords": "switch 2 co-op local multiplayer couch coop family games mario kart party jamboree",
    },
    {
        "slug": "collecting",
        "title": "Game Collecting & Physical Editions",
        "short": "Collecting",
        "kicker": "Physical Carts & Preservation",
        "seo_title": "Nintendo Game Collecting & Physical Editions Hub | RR Plays",
        "desc": "Physical Switch & Switch 2 cartridge notes, collector editions, retro Nintendo preservation, NSO Classics comparisons, and franchise checklists by Ray.",
        "summary": "Physical Switch 2 cartridges, collector editions, retro preservation, and complete franchise checklists.",
        "discord_channel": "#switch-2-cheatsheets",
        "toolkit_hash": "#session-deck",
        "toolkit_label": "Retro & Classic Session Deck",
        "related_existing": [
            ("Retro & Nintendo Classics", "/news/retro-nso/", "NSO Classics library drops and retro reissue news."),
            ("NSO Expansion Pack Guide", "/guides/nintendo-switch-online-expansion-pack-games/", "Complete guide to classic consoles included in NSO."),
            ("Nintendo Anniversaries", "/anniversaries/", "Milestone birthdays across Nintendo's biggest franchises."),
            ("Mega Man Pages", "/mega-man/", "72 classic games and Legacy Collections mapped by release year."),
        ],
        "picks": [
            ("Switch & Switch 2 Physicals", "Cartridge Notes", "Track complete-on-cartridge editions, first-party flagship prints, and regional releases worth shelving.", "/releases/"),
            ("Classic Collections on Switch", "Preservation", "Mega Man Legacy, Castlevania Dominus, and NSO Classics make 40 years of Nintendo history playable on one console.", "/castlevania/"),
            ("Franchise Milestone Checklists", "438 Guides", "Browse every Pokémon, Mario, Donkey Kong, Kirby, Metroid, Mega Man, and Castlevania entry in release order.", "/#series"),
            ("Anniversary & Heritage Radar", "History", "Follow landmark Nintendo release anniversaries and celebrate classic eras alongside Switch 2.", "/anniversaries/"),
        ],
        "checklist": [
            ("Check complete-on-cart status", "Note whether a physical release carries the full build on cartridge or requires a download."),
            ("Store carts out of direct sun", "Keep spine art crisp and dry away from heat vents or bright windows."),
            ("Track release order", "Use our 7 franchise hubs to spot missing entries or affordable anthology collections."),
            ("Balance physical + NSO", "Buy physical for forever favorites and use NSO Expansion Pack to sample deep retro cuts first."),
        ],
        "keywords": "nintendo game collecting physical cartridges switch 2 collector editions retro preservation nso",
    },
]

QUIZ_SEGMENTS = {
    "benchmarks": {
        "tag": "benchmarks",
        "archetype": "Frame-Rate & Mechanics Hunter",
        "badge": "120 Hz & Proof Track",
        "summary": "You care about real numbers: locked 60/120 fps modes, Mario Kart World lap splits, clean capture setups, and zero-fluff performance proof.",
        "hub_url": "/benchmarks/",
        "hub_name": "Speedruns, Mechanics & Benchmarks",
        "secondary_url": "/news/switch-2-hardware/",
        "secondary_name": "Switch 2 Hardware News",
        "toolkit_url": "/toolkit/#lap-splits",
        "toolkit_name": "Mario Kart World Lap Split Calculator",
        "discord_channel": "#clip-drop-and-feedback",
        "pack_items": [
            "Docked 120 Hz & VRR verification checklist",
            "Mario Kart World 3-lap split delta calculator",
            "Weekly Switch 2 performance & firmware proof in Switch 2 Sunday",
        ],
    },
    "tactical-rpgs": {
        "tag": "tactical-rpgs",
        "archetype": "Grid & Systems Strategist",
        "badge": "Tactical RPG Track",
        "summary": "You love deep progression loops, Disgaea Item World builds, turn-based planning, and 100-hour Switch 2 handheld campaigns.",
        "hub_url": "/tactical-rpgs/",
        "hub_name": "Tactical RPGs & Disgaea",
        "secondary_url": "/pokemon/",
        "secondary_name": "Pokémon Pages (77 RPGs)",
        "toolkit_url": "/toolkit/#session-deck",
        "toolkit_name": "Tonight's Disgaea & RPG Session Deck",
        "discord_channel": "#switch-2-cheatsheets",
        "pack_items": [
            "Disgaea & grid-strategy squad-building checklist",
            "RPG release radar & Switch 2 suspend-play tips",
            "Weekly curated Nintendo RPG highlights in Switch 2 Sunday",
        ],
    },
    "indie-gems": {
        "tag": "indie-gems",
        "archetype": "eShop Hidden-Gem Scout",
        "badge": "Indie Gems Track",
        "summary": "You hunt for inventive 60fps indies, crisp Metroidvanias, and under-€20 eShop gems that punch way above their price tag.",
        "hub_url": "/indie-gems/",
        "hub_name": "Indie & Hidden Gems",
        "secondary_url": "/deals/",
        "secondary_name": "Live eShop Deals Hub",
        "toolkit_url": "/toolkit/#session-deck",
        "toolkit_name": "Tonight's Session Deck",
        "discord_channel": "#switch-2-cheatsheets",
        "pack_items": [
            "Under-€20 60fps Switch 2 indie shortlist",
            "Friday eShop sale-timing checklist",
            "Weekly hidden-gem & deal roundups in Switch 2 Sunday",
        ],
    },
    "collecting": {
        "tag": "collecting",
        "archetype": "Physical & Retro Archivist",
        "badge": "Collecting & NSO Track",
        "summary": "You value physical cartridges, complete franchise timelines, retro preservation, and celebrating Nintendo's history alongside Switch 2.",
        "hub_url": "/collecting/",
        "hub_name": "Game Collecting & Physical Editions",
        "secondary_url": "/news/retro-nso/",
        "secondary_name": "Retro & Nintendo Classics News",
        "toolkit_url": "/guides/nintendo-switch-online-expansion-pack-games/",
        "toolkit_name": "NSO Expansion Pack Guide",
        "discord_channel": "#switch-2-cheatsheets",
        "pack_items": [
            "Physical cartridge & complete-on-cart checklist",
            "438-game franchise release-order archive access",
            "Weekly retro & NSO drop recaps in Switch 2 Sunday",
        ],
    },
    "coop-multiplayer": {
        "tag": "coop-multiplayer",
        "archetype": "Couch Co-op Captain",
        "badge": "Co-op & Party Track",
        "summary": "Your best Nintendo nights happen on the couch—4-player Mario Kart World cups, Jamboree boards, and welcoming co-op games for everyone.",
        "hub_url": "/coop-multiplayer/",
        "hub_name": "Co-op & Local Multiplayer",
        "secondary_url": "/news/family-gaming/",
        "secondary_name": "Family Gaming News",
        "toolkit_url": "/toolkit/#session-deck",
        "toolkit_name": "Couch Co-op Session Deck",
        "discord_channel": "#live-on-x",
        "pack_items": [
            "30 / 60 / 90-minute couch co-op session formats",
            "Family-group eShop gifting quick-check",
            "Weekly all-ages multiplayer news in Switch 2 Sunday",
        ],
    },
    "accessories": {
        "tag": "accessories",
        "archetype": "Switch 2 Hardware & Setup Tinkerer",
        "badge": "Hardware & Gear Track",
        "summary": "You want a dialed-in Switch 2 rig—the right controllers, verified HDMI 2.1 dock cabling, microSD Express storage, and smooth travel Wi-Fi.",
        "hub_url": "/accessories/",
        "hub_name": "Accessories, Controllers & Handheld Tech",
        "secondary_url": "/guides/nintendo-switch-2-setup/",
        "secondary_name": "Switch 2 Setup Guide",
        "toolkit_url": "/toolkit/#check-120hz",
        "toolkit_name": "120 Hz TV & Dock Quick-Check",
        "discord_channel": "#switch-2-cheatsheets",
        "pack_items": [
            "Switch 2 dock, HDMI 2.1 & microSD Express checklist",
            "Captive-portal hotel Wi-Fi connection guide",
            "Weekly Switch 2 hardware & firmware briefings in Switch 2 Sunday",
        ],
    },
}

def build_niche_hubs(B):
    """Generate all 6 niche category hubs using build.py's canonical page() template."""
    P, BASE, TODAY, E = B.P, B.BASE, B.TODAY, B.E
    build_iso = TODAY.strftime("%Y-%m-%dT%H:%M:%S+01:00")
    hc = B.card("media/cards/home.webp", "RR Plays Niche Category Hubs", "RR Plays Niche Hubs")
    urls = []

    for hub in NICHE_HUBS:
        slug = hub["slug"]
        base = f"{BASE}/{slug}/"

        pick_cards = [
            f"<a class='ea-card ea-card--spot ea-col-6' href='{P}{pu}'>"
            f"<div class='ea-spot-body'><span class='ea-kicker'>{E(pk)}</span>"
            f"<h3>{E(pt)}</h3><p>{E(pd)}</p>"
            f"<span class='ea-meta'>Explore Guide &rarr;</span></div></a>"
            for pt, pk, pd, pu in hub["picks"]
        ]
        check_rows = "".join(f"<li><strong>{E(k)}:</strong> {E(v)}</li>" for k, v in hub["checklist"])
        rel_tiles = "".join(B.tile(f"{P}{u}", t, "Related Hub", [d]) for t, u, d in hub["related_existing"])
        other_niches = "".join(f"<a class='chip' href='{P}/{h['slug']}/'>{E(h['short'])}</a>" for h in NICHE_HUBS if h["slug"] != slug)

        body = [
            "<section class='ea-bento' aria-label='Niche hub overview'>"
            "<div class='ea-card ea-col-8' style='padding:1.5rem clamp(1.1rem,3vw,1.85rem)'>"
            f"<span class='ea-kicker'>{E(hub['kicker'])} · By Ray</span>"
            f"<h1 style='margin:.35rem 0 .6rem'>{E(hub['title'])}</h1>"
            f"<p class='ea-deck' style='margin:0 0 1rem;color:var(--ea-muted);max-width:60ch'>{E(hub['desc'])}</p>"
            "<div class='ea-hero-actions'>"
            f"<a class='btn' href='{P}/quiz/?lane={slug}'>Take the Playstyle Quiz &rarr;</a>"
            f"<a class='btn ghost' href='{DISCORD_URL}' rel='noopener' target='_blank'>Join Ray&rsquo;s Discord ({E(hub['discord_channel'])})</a>"
            f"<a class='btn ghost' href='{X_URL}' rel='noopener' target='_blank'>Follow @RRendalsvik</a>"
            "</div></div>"
            "<div class='panel ea-col-4' style='display:flex;flex-direction:column;justify-content:space-between'>"
            "<div><span class='ea-kicker'>Quick Utility</span>"
            f"<h2 style='margin:.35rem 0 .5rem;font-size:1.18rem'>{E(hub['toolkit_label'])}</h2>"
            "<p style='margin:0 0 .85rem;color:var(--ea-muted)'>Jump straight into Ray&rsquo;s local Switch 2 Toolkit or unlock your segmented Proof Pack via the 60-second Playstyle Quiz.</p></div>"
            f"<p style='margin:0'><a class='btn ghost' href='{P}/toolkit/{hub['toolkit_hash']}'>Open Tool &rarr;</a></p>"
            "</div></section>",

            "<section class='ea-section reveal' aria-labelledby='picks-h'>"
            f"<h2 id='picks-h'>Featured {E(hub['short'])} Proof &amp; Guides</h2>"
            "<div class='ea-bento' style='margin-top:.85rem'>" + "".join(pick_cards) + "</div></section>",

            "<section class='ea-section reveal' aria-labelledby='check-h'>"
            "<div class='panel'>"
            "<span class='ea-kicker'>Field-Tested Playbook</span>"
            f"<h2 id='check-h' style='margin-top:.25rem'>{E(hub['short'])} Quick-Start Checklist</h2>"
            f"<ul style='margin:.75rem 0 0;padding-left:1.2rem;display:grid;gap:.55rem'>{check_rows}</ul>"
            "</div></section>",

            "<section class='ea-section reveal' aria-labelledby='funnel-h'>"
            "<div class='panel' style='border-color:var(--ea-amber)'>"
            "<span class='ea-kicker'>Free Weekly Proof Pack · Switch 2 Sunday</span>"
            f"<h2 id='funnel-h' style='margin-top:.25rem'>Get {E(hub['short'])} Picks in Your Inbox</h2>"
            "<p>Take the 60-second Playstyle Quiz for a custom Proof Pack, or subscribe directly to Ray&rsquo;s free weekly Switch 2 Sunday digest below.</p>"
            + B.nl_form("Send Weekly Proof Pack") +
            f"<p style='margin:.85rem 0 0'><a class='btn ghost' href='{P}/quiz/?lane={slug}'>Match My Exact Switch 2 Playstyle &rarr;</a> "
            f"<a class='btn ghost' href='{DISCORD_URL}' rel='noopener' target='_blank'>Join Discord Community</a></p>"
            "</div></section>",

            "<section class='ea-section reveal' aria-labelledby='rel-h'>"
            "<h2 id='rel-h'>Connected RR Plays Hubs</h2>"
            "<div class='grid'>" + rel_tiles + "</div>"
            "<div class='subnav' role='navigation' aria-label='More niche hubs' style='margin-top:1rem'>"
            "<span class='ea-kicker' style='align-self:center;margin-right:.35rem'>More Niches:</span>"
            + other_niches + "</div></section>",
        ]

        graph = [
            {"@type": "CollectionPage", "@id": base + "#collection", "url": base, "name": hub["title"], "description": hub["desc"], "inLanguage": "en", "isPartOf": {"@id": f"{BASE}/#website"}},
            {"@type": "ItemList", "name": f"{hub['title']} Featured Guides", "numberOfItems": len(hub["picks"]), "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": pt, "url": f"{BASE}{pu}"} for i, (pt, _, _, pu) in enumerate(hub["picks"])]},
        ]

        B.write(
            os.path.join(B.OUT, slug, "index.html"),
            B.page(
                hub["seo_title"], hub["desc"], base, "\n".join(body),
                [("Home", f"{P}/"), (hub["title"], f"{P}/{slug}/")],
                og_img=hc, graph=graph, section="guides", feed=f"{P}/news/feed.xml",
                images=[hc] if hc else [], lastmod=build_iso,
            ),
        )
        B.reg(f"{hub['title']} Hub", base, "Niche Hub", hub["keywords"], 3)
        urls.append((base, TODAY.strftime("%Y-%m-%d"), [hc] if hc else []))

    return urls

def build_quiz(B):
    """Build /quiz/index.html: Interactive 5-Step Switch 2 Playstyle Quiz & Email-Capture Community Pipeline."""
    P, BASE, TODAY, E, FIT = B.P, B.BASE, B.TODAY, B.E, B.FIT
    base = f"{BASE}/quiz/"
    build_iso = TODAY.strftime("%Y-%m-%dT%H:%M:%S+01:00")
    hc = B.card("media/cards/home.webp", "Find Your Switch 2 Playstyle & Custom Proof Pack", "Switch 2 Playstyle Quiz")
    segs_json = json.dumps(QUIZ_SEGMENTS, ensure_ascii=False, separators=(",", ":"))

    quiz_css = """<style>
.rrq-shell{max-width:860px;margin:0 auto}
.rrq-prog{height:8px;border-radius:999px;background:var(--ea-surface-raised,#1C132E);overflow:hidden;margin:1rem 0 1.25rem;border:1px solid var(--ea-border,#48366C)}
.rrq-prog>span{display:block;height:100%;width:20%;background:linear-gradient(90deg,var(--ea-amber,#F59E0B),var(--ea-lavender-strong,#A78BFA));border-radius:999px;transition:width .32s cubic-bezier(.22,1,.36,1)}
.rrq-step-meta{display:flex;justify-content:space-between;align-items:center;gap:.75rem;flex-wrap:wrap}
.rrq-opts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.75rem;margin-top:1rem}
@media(max-width:640px){.rrq-opts{grid-template-columns:1fr}}
.rrq-opt{text-align:left;cursor:pointer;padding:1rem 1.1rem;border-radius:var(--ea-radius-md,16px);background:var(--ea-surface,#130D1F);border:1.5px solid var(--ea-border,#48366C);color:var(--ea-text,#F8FAFC);transition:transform .16s ease,border-color .16s ease,background .16s ease;display:flex;flex-direction:column;gap:.25rem}
.rrq-opt:hover,.rrq-opt:focus-visible{border-color:var(--ea-amber,#F59E0B);background:var(--ea-surface-raised,#1C132E);transform:translateY(-2px);outline:none}
.rrq-opt[aria-pressed="true"]{border-color:var(--ea-amber,#F59E0B);box-shadow:0 0 0 2px rgba(245,158,11,.28);background:var(--ea-surface-raised,#1C132E)}
.rrq-opt strong{font-size:1rem;line-height:1.3}
.rrq-opt span{font-size:.86rem;color:var(--ea-muted,#B6AECC);line-height:1.4}
.rrq-nav{display:flex;justify-content:space-between;align-items:center;gap:.75rem;margin-top:1.15rem;flex-wrap:wrap}
.rrq-badge{display:inline-flex;align-items:center;gap:.4rem;padding:.3rem .75rem;border-radius:999px;background:rgba(245,158,11,.14);border:1px solid var(--ea-amber,#F59E0B);color:var(--ea-amber-bright,#FCD34D);font-family:var(--ea-font-mono,monospace);font-size:.78rem;font-weight:600}
.rrq-list{margin:.75rem 0 1rem;padding-left:1.2rem;display:grid;gap:.45rem}
.rrq-route-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.85rem;margin-top:1rem}
@media(max-width:640px){.rrq-route-grid{grid-template-columns:1fr}}
.rrq-hp{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}
.rrq-note{font-size:.84rem;color:var(--ea-muted,#B6AECC);margin-top:.6rem}
.rrq-linkbtn{background:none;border:0;padding:0;color:var(--ea-lavender,#C4B5FD);text-decoration:underline;cursor:pointer;font:inherit;font-size:.88rem}
.rrq-linkbtn:hover{color:var(--ea-amber-bright,#FCD34D)}
</style>"""

    quiz_js = (
        "<script>(function(){"
        + "const ROOT=" + json.dumps(P) + ";"
        + "const DISCORD=" + json.dumps(DISCORD_URL) + ";"
        + "const X_URL=" + json.dumps(X_URL) + ";"
        + "const FIT=" + json.dumps(FIT) + ";"
        + "const SEGS=" + segs_json + ";"
        + r"""
  const QUESTIONS = [
    {id:"lane",kicker:"Step 1 of 5 · Primary Nintendo Lane",q:"Which Nintendo lane pulls you in first on Switch 2?",opts:[
      {k:"benchmarks",t:"Speedruns, 120 Hz & Mechanics",d:"Mario Kart World lap splits, locked 60/120 fps modes, and real frame-rate proof."},
      {k:"tactical-rpgs",t:"Tactical RPGs & Disgaea",d:"Item World grinds, grid strategy, Fire Emblem-style squads, and deep systems."},
      {k:"indie-gems",t:"Indie & Hidden Gems",d:"Under-€20 eShop standouts, crisp Metroidvanias, and inventive 60fps indies."},
      {k:"collecting",t:"Retro Classics & Physical Collecting",d:"Complete-on-cart editions, NSO Classics, and full franchise timelines."},
      {k:"coop-multiplayer",t:"Couch Co-op & Family Nights",d:"4-player Mario Kart World, Jamboree boards, and welcoming local multiplayer."},
      {k:"accessories",t:"Accessories, Controllers & Gear",d:"Joy-Con 2 ergonomics, HDMI 2.1 docks, microSD Express, and travel setups."}
    ]},
    {id:"style",kicker:"Step 2 of 5 · Play Style",q:"How do you play Nintendo Switch 2 most nights?",opts:[
      {k:"benchmarks",t:"Docked 120 Hz TV or Capture Desk",d:"Big screen, crisp signal readout, and serious gameplay clips."},
      {k:"indie-gems",t:"Handheld Everywhere",d:"Quick-resume sessions on the couch, commute, or before bed."},
      {k:"coop-multiplayer",t:"Couch Co-op with Friends or Family",d:"Multiple controllers synced and ready for local multiplayer."},
      {k:"tactical-rpgs",t:"Late-Night Deep Strategy Grinds",d:"Long campaigns, build planning, and sleep-mode chapter bookmarks."}
    ]},
    {id:"budget",kicker:"Step 3 of 5 · eShop & Buying Priority",q:"How do you prefer to build your Switch 2 library?",opts:[
      {k:"indie-gems",t:"Under-€20 Hidden Gems & eShop Sales",d:"Smart digital buying and Friday eShop price-drop hunting."},
      {k:"collecting",t:"Day-One Physical Cartridges",d:"Shelf-worthy boxes, collector editions, and real game preservation."},
      {k:"collecting",t:"Nintendo Classics & NSO Library",d:"Mixing modern Switch 2 launches with NES, SNES, N64, and GameCube gems."},
      {k:"benchmarks",t:"Proven 60/120 fps Technical Standouts",d:"Only games that earn their keep with crisp performance and tight feel."}
    ]},
    {id:"proof",kicker:"Step 4 of 5 · What Proof Matters Most",q:"What makes a Nintendo guide or post worth bookmarking for you?",opts:[
      {k:"benchmarks",t:"Real 120 Hz & Frame-Rate Tests",d:"Concrete numbers, signal checks, and zero hype."},
      {k:"tactical-rpgs",t:"Build Guides, Lap Splits & Mechanics",d:"Actionable tips you can use on your very next run."},
      {k:"indie-gems",t:"Honest Curated Picks (Zero Fluff)",d:"Shortlists that respect your time and budget."},
      {k:"accessories",t:"Controllers, Docks & Setup Checklists",d:"Hardware and travel fixes that just work."}
    ]}
  ];
  const state = {step:0, answers:{}};
  const stage = document.getElementById("rrq-stage");
  const prog = document.getElementById("rrq-prog-bar");
  const stepLbl = document.getElementById("rrq-step-lbl");
  const params = new URLSearchParams(location.search);
  const preLane = params.get("lane");
  if (preLane && SEGS[preLane]) { state.answers.lane = preLane; }
  function esc(s){ return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }
  function track(ev){ try { if (window.goatcounter && typeof window.goatcounter.count === "function") window.goatcounter.count({path:ev, event:true}); } catch(e){} }
  function computeSegment(){
    const tally = {};
    for (let i = 0; i < QUESTIONS.length; i++){
      const q = QUESTIONS[i], val = state.answers[q.id];
      if (!val) continue;
      tally[val] = (tally[val] || 0) + (q.id === "lane" ? 2 : 1);
    }
    let best = state.answers.lane || "benchmarks", bestScore = -1;
    for (const k in tally){ if (tally[k] > bestScore && SEGS[k]) { best = k; bestScore = tally[k]; } }
    return SEGS[best] || SEGS.benchmarks;
  }
  function saveProfile(seg, subscribed){
    try { localStorage.setItem("rr_quiz_profile", JSON.stringify({segment:seg.tag, archetype:seg.archetype, answers:state.answers, subscribed:!!subscribed, ts:new Date().toISOString()})); } catch(e){}
  }
  function renderQuestion(idx){
    const q = QUESTIONS[idx];
    prog.style.width = Math.round(((idx + 1) / 5) * 100) + "%";
    stepLbl.textContent = q.kicker;
    let optsHtml = "";
    for (let i = 0; i < q.opts.length; i++){
      const o = q.opts[i], sel = state.answers[q.id] === o.k;
      optsHtml += "<button type=\"button\" class=\"rrq-opt\" data-opt=\"" + i + "\" aria-pressed=\"" + (sel ? "true" : "false") + "\"><strong>" + esc(o.t) + "</strong><span>" + esc(o.d) + "</span></button>";
    }
    stage.innerHTML = "<h2 style=\"margin:.2rem 0 .4rem\">" + esc(q.q) + "</h2><div class=\"rrq-opts\">" + optsHtml + "</div><div class=\"rrq-nav\">" + (idx > 0 ? "<button type=\"button\" class=\"btn ghost\" id=\"rrq-back\">&larr; Back</button>" : "<span></span>") + "<span class=\"ea-meta\">Tap an answer to continue</span></div>";
    stage.querySelectorAll(".rrq-opt").forEach(function(btn, i){
      btn.addEventListener("click", function(){ state.answers[q.id] = q.opts[i].k; state.step = idx + 1; render(); });
    });
    const back = document.getElementById("rrq-back");
    if (back) back.addEventListener("click", function(){ state.step = Math.max(0, idx - 1); render(); });
  }
  function renderEmailStep(){
    const seg = computeSegment();
    prog.style.width = "92%";
    stepLbl.textContent = "Step 5 of 5 · Unlock Your Custom Proof Pack";
    let packLis = "";
    for (let i = 0; i < seg.pack_items.length; i++) packLis += "<li>" + esc(seg.pack_items[i]) + "</li>";
    stage.innerHTML = "<span class=\"rrq-badge\">Matched Track: " + esc(seg.badge) + "</span>"
      + "<h2 style=\"margin:.6rem 0 .35rem\">You&rsquo;re a " + esc(seg.archetype) + "</h2>"
      + "<p style=\"margin:0 0 .75rem;color:var(--ea-muted)\">" + esc(seg.summary) + "</p>"
      + "<p style=\"margin:0;font-weight:600\">Your Custom Proof Pack &amp; Weekly Switch 2 Sunday Digest includes:</p>"
      + "<ul class=\"rrq-list\">" + packLis + "</ul>"
      + "<form class=\"row nl-form\" id=\"rrq-form\" action=\"" + esc(FIT) + "\" method=\"post\" target=\"_blank\" style=\"margin-top:.85rem\">"
      + "<label for=\"rrq-email\" class=\"vh\">Email address</label>"
      + "<input id=\"rrq-email\" type=\"email\" name=\"email\" required autocomplete=\"email\" class=\"s-in\" placeholder=\"you@example.com\" aria-label=\"Email address\">"
      + "<input class=\"rrq-hp\" type=\"text\" name=\"company\" tabindex=\"-1\" autocomplete=\"off\" aria-hidden=\"true\">"
      + "<button class=\"btn\" type=\"submit\">Send My Proof Pack &amp; Subscribe &rarr;</button></form>"
      + "<p class=\"rrq-note\">Free weekly Switch 2 Sunday digest by Ray via follow.it. Zero spam, unsubscribe in one click. Confirm your inbox to activate delivery.</p>"
      + "<div class=\"rrq-nav\"><button type=\"button\" class=\"btn ghost\" id=\"rrq-back\">&larr; Edit Answers</button>"
      + "<button type=\"button\" class=\"rrq-linkbtn\" id=\"rrq-skip\">Preview my match &amp; community links first</button></div>";
    document.getElementById("rrq-back").addEventListener("click", function(){ state.step = QUESTIONS.length - 1; render(); });
    document.getElementById("rrq-skip").addEventListener("click", function(){ saveProfile(seg, false); track("quiz-preview-" + seg.tag); renderResult(seg, false); });
    const form = document.getElementById("rrq-form");
    form.addEventListener("submit", function(e){
      const inp = document.getElementById("rrq-email");
      const hp = form.querySelector(".rrq-hp");
      if (!inp.checkValidity() || !inp.value.trim()){ e.preventDefault(); inp.reportValidity(); return; }
      if (hp && hp.value){ e.preventDefault(); return; }
      if (hp) hp.disabled = true;
      saveProfile(seg, true);
      track("quiz-email-submit-" + seg.tag);
      setTimeout(function(){ renderResult(seg, true); }, 120);
    });
  }
  function renderResult(seg, subscribed){
    prog.style.width = "100%";
    stepLbl.textContent = "Complete · Your Personalized Community Route";
    const statusBanner = subscribed ? "<p class=\"rrq-badge\" style=\"margin-bottom:.75rem\">Almost done: check your inbox to confirm Switch 2 Sunday</p>" : "<p class=\"rrq-badge\" style=\"margin-bottom:.75rem\">Segment Tag: " + esc(seg.tag) + "</p>";
    const extraForm = !subscribed ? "<div class=\"panel\" style=\"margin-top:1rem;border-color:var(--ea-amber)\"><p style=\"margin:0 0 .5rem;font-weight:700\">Want the weekly " + esc(seg.badge) + " roundup by email?</p><form class=\"row nl-form\" action=\"" + esc(FIT) + "\" method=\"post\" target=\"_blank\"><input type=\"email\" name=\"email\" required autocomplete=\"email\" class=\"s-in\" placeholder=\"you@example.com\" aria-label=\"Email address\"><button class=\"btn\" type=\"submit\">Join Switch 2 Sunday</button></form></div>" : "";
    stage.innerHTML = statusBanner
      + "<h2 style=\"margin:.25rem 0 .4rem\">" + esc(seg.archetype) + " — Your Custom Route</h2>"
      + "<p style=\"margin:0 0 .9rem;color:var(--ea-muted)\">" + esc(seg.summary) + "</p>"
      + "<div class=\"rrq-route-grid\">"
      + "<a class=\"ea-card ea-card--spot\" href=\"" + esc(ROOT + seg.hub_url) + "\"><div class=\"ea-spot-body\"><span class=\"ea-kicker\">1 · Matched Niche Hub</span><h3>" + esc(seg.hub_name) + "</h3><p>Start with Ray&rsquo;s curated proof notes, picks, and quick-start checklist for your exact lane.</p><span class=\"ea-meta\">Open Niche Hub &rarr;</span></div></a>"
      + "<a class=\"ea-card ea-card--spot\" href=\"" + esc(DISCORD) + "\" rel=\"noopener\" target=\"_blank\"><div class=\"ea-spot-body\"><span class=\"ea-kicker\">2 · Discord Community</span><h3>Join Ray&rsquo;s Switch 2 Discord</h3><p>Drop into <strong>" + esc(seg.discord_channel) + "</strong> to swap proof cards, setups, and session picks with Nintendo players.</p><span class=\"ea-meta\">Join Discord &rarr;</span></div></a>"
      + "<a class=\"ea-card ea-card--spot\" href=\"" + esc(ROOT + seg.toolkit_url) + "\"><div class=\"ea-spot-body\"><span class=\"ea-kicker\">3 · Matched Switch 2 Tool</span><h3>" + esc(seg.toolkit_name) + "</h3><p>Jump straight into the interactive tool that pairs best with your playstyle.</p><span class=\"ea-meta\">Launch Tool &rarr;</span></div></a>"
      + "<a class=\"ea-card ea-card--spot\" href=\"" + esc(X_URL) + "\" rel=\"noopener\" target=\"_blank\"><div class=\"ea-spot-body\"><span class=\"ea-kicker\">4 · Live Streams &amp; Proof on X</span><h3>Follow @RRendalsvik on X</h3><p>Catch daily Switch 2 proof clips, live streams, and Direct briefings as they happen.</p><span class=\"ea-meta\">Open X Profile &rarr;</span></div></a>"
      + "</div>" + extraForm
      + "<div class=\"rrq-nav\" style=\"margin-top:1.1rem\"><div class=\"ea-hero-actions\" style=\"margin:0\"><button type=\"button\" class=\"btn ghost\" id=\"rrq-copy\">Copy My Playstyle Card</button><a class=\"btn ghost\" href=\"" + esc(ROOT + seg.secondary_url) + "\">Also Visit: " + esc(seg.secondary_name) + " &rarr;</a></div><button type=\"button\" class=\"rrq-linkbtn\" id=\"rrq-reset\">Retake Quiz</button></div>"
      + "<p id=\"rrq-copy-msg\" class=\"rrq-note\" role=\"status\" aria-live=\"polite\"></p>";
    document.getElementById("rrq-copy").addEventListener("click", function(){
      const txt = "My Switch 2 Playstyle: " + seg.archetype + " (" + seg.badge + ") — matched to " + seg.hub_name + " on RR Plays. Find yours: https://apeloff1.github.io/rr-plays-network/quiz/";
      const msg = document.getElementById("rrq-copy-msg");
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(function(){ msg.textContent = "Copied your Playstyle Card! Paste it in Discord or X."; }).catch(function(){ msg.textContent = txt; });
      else msg.textContent = txt;
      track("quiz-copy-card-" + seg.tag);
    });
    document.getElementById("rrq-reset").addEventListener("click", function(){ state.step = 0; state.answers = {}; render(); });
  }
  function render(){ if (state.step < QUESTIONS.length) renderQuestion(state.step); else renderEmailStep(); }
  render();
})();</script>"""
    )

    niche_chips = "".join(f"<a class='chip' href='{P}/{h['slug']}/'>{E(h['title'])}</a>" for h in NICHE_HUBS)
    body = [
        quiz_css,
        "<section class='rrq-shell'>"
        "<div class='panel' style='padding:1.5rem clamp(1.1rem,3vw,1.9rem)'>"
        "<div class='rrq-step-meta'>"
        "<span class='ea-kicker'>60-Second Interactive Questionnaire · By Ray</span>"
        "<span class='ea-meta' id='rrq-step-lbl'>Step 1 of 5 · Primary Nintendo Lane</span>"
        "</div>"
        "<h1 style='margin:.35rem 0 .45rem'>Find Your Switch 2 Playstyle &amp; Get Your Custom Proof Pack</h1>"
        "<p style='margin:0;color:var(--ea-muted)'>Four quick taps to match your Nintendo lane, unlock your custom Proof Pack via Switch 2 Sunday, and route you straight into the right RR Plays hub and Discord channel.</p>"
        "<div class='rrq-prog' aria-hidden='true'><span id='rrq-prog-bar'></span></div>"
        "<div id='rrq-stage'>"
        "<noscript><p>JavaScript is turned off. Subscribe directly to Switch 2 Sunday below or browse all 6 niche hubs:</p>"
        + B.nl_form("Subscribe to Switch 2 Sunday") + "</noscript>"
        "</div></div></section>",
        "<section class='ea-section reveal rrq-shell' aria-labelledby='all-niches-h'>"
        "<h2 id='all-niches-h'>Or Browse All 6 Niche Category Hubs</h2>"
        f"<div class='subnav' role='navigation' aria-label='Niche category hubs'>{niche_chips}</div>"
        "</section>",
        quiz_js,
    ]

    graph = [{"@type": "WebApplication", "@id": base + "#quizapp", "name": "Switch 2 Playstyle Quiz & Custom Proof Pack", "url": base, "applicationCategory": "GameApplication", "operatingSystem": "Any (Web Browser)", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}]

    B.write(
        os.path.join(B.OUT, "quiz", "index.html"),
        B.page(
            "Switch 2 Playstyle Quiz & Custom Proof Pack | RR Plays",
            "Take Ray's 60-second Switch 2 Playstyle Quiz to match your Nintendo niche, unlock your free weekly Switch 2 Sunday Proof Pack, and join the right Discord channel.",
            base, "\n".join(body), [("Home", f"{P}/"), ("Playstyle Quiz", f"{P}/quiz/")],
            og_img=hc, graph=graph, section="quiz", feed=f"{P}/newsletter/feed.xml",
            images=[hc] if hc else [], lastmod=build_iso,
        ),
    )
    B.reg("Switch 2 Playstyle Quiz & Proof Pack", base, "Quiz", "questionnaire email newsletter playstyle switch 2 proof pack discord", 4)
    return base, [hc] if hc else []

def homepage_niche_and_quiz_html(P, E):
    """Return the idempotent Homepage HTML sections for the Playstyle Quiz CTA and 6 Niche Category Hubs."""
    niche_cards = [
        f"<a class='ea-card ea-card--spot ea-col-4' href='{P}/{h['slug']}/'>"
        f"<div class='ea-spot-body'><span class='ea-kicker'>{E(h['kicker'])}</span>"
        f"<h3>{E(h['title'])}</h3><p>{E(h['summary'])}</p>"
        f"<span class='ea-meta'>Open Niche Hub &rarr;</span></div></a>"
        for h in NICHE_HUBS
    ]
    quiz_banner = (
        "<!--rr-quiz-cta--><section class='ea-section reveal' id='playstyle-quiz' aria-labelledby='quiz-cta-h'>"
        "<div class='panel' style='border-color:var(--ea-amber);display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:1.1rem'>"
        "<div style='flex:1 1 360px'>"
        "<span class='ea-kicker'>60-Second Questionnaire · Free Custom Proof Pack</span>"
        "<h2 id='quiz-cta-h' style='margin:.3rem 0 .4rem'>Find Your Switch 2 Playstyle</h2>"
        "<p style='margin:0;color:var(--ea-muted)'>Answer 4 quick taps to get your matched RR Plays niche hub, weekly Switch 2 Sunday Proof Pack by email, and direct route into Ray&rsquo;s Discord &amp; X community.</p>"
        "</div>"
        "<div class='ea-hero-actions' style='margin:0'>"
        f"<a class='btn' href='{P}/quiz/'>Take the Playstyle Quiz &rarr;</a>"
        f"<a class='btn ghost' href='{DISCORD_URL}' rel='noopener' target='_blank'>Join Discord</a>"
        "</div></div></section><!--/rr-quiz-cta-->"
    )
    niches_sec = (
        "<!--rr-niche-hubs--><section class='ea-section reveal' id='niches' aria-labelledby='niches-h'>"
        "<div class='ea-showcase-head'><div><span class='ea-kicker'>Expanded Nintendo Coverage · 6 Dedicated Lanes</span>"
        "<h2 id='niches-h'>Niche Category Hubs</h2></div>"
        f"<a class='btn ghost' href='{P}/quiz/'>Match My Lane &rarr;</a></div>"
        "<div class='ea-bento' style='margin-top:.85rem'>" + "".join(niche_cards) + "</div></section><!--/rr-niche-hubs-->"
    )
    return quiz_banner + "\n" + niches_sec

def patch_existing_site_files(B, niche_urls, quiz_url, quiz_imgs):
    """Idempotently inject the new Niche Hubs & Quiz into index.html, sitemap-pages.xml, llms.txt, and search.json."""
    P, BASE, TODAY, E = B.P, B.BASE, B.TODAY, B.E
    today_str = TODAY.strftime("%Y-%m-%d")

    home_path = os.path.join(B.OUT, "index.html")
    if os.path.exists(home_path):
        s = open(home_path, encoding="utf-8").read()
        deals_nav = f'<a href="{P}/deals/">Deals</a></nav>'
        quiz_nav = f'<a href="{P}/deals/">Deals</a><a href="{P}/quiz/">Quiz</a></nav>'
        if deals_nav in s and f'href="{P}/quiz/"' not in s.split("</header>")[0]:
            s = s.replace(deals_nav, quiz_nav, 1)
        tk_foot = f'<a href="{P}/toolkit/">Switch 2 Toolkit</a>'
        if tk_foot in s and f'<a href="{P}/quiz/">Playstyle Quiz</a>' not in s:
            s = s.replace(tk_foot, tk_foot + f' · <a href="{P}/quiz/">Playstyle Quiz</a>', 1)
        s = re.sub(r"<!--rr-quiz-cta-->.*?<!--/rr-quiz-cta-->\s*", "", s, flags=re.S)
        s = re.sub(r"<!--rr-niche-hubs-->.*?<!--/rr-niche-hubs-->\s*", "", s, flags=re.S)
        block = homepage_niche_and_quiz_html(P, E) + "\n"
        anchor = "<section class='ea-section reveal' id='series'>"
        if anchor in s:
            s = s.replace(anchor, block + anchor, 1)
        elif "<section class='reveal' id='series'>" in s:
            s = s.replace("<section class='reveal' id='series'>", block + "<section class='reveal' id='series'>", 1)
        open(home_path, "w", encoding="utf-8").write(s)

    sp_path = os.path.join(B.OUT, "sitemap-pages.xml")
    if os.path.exists(sp_path):
        sp = open(sp_path, encoding="utf-8").read()
        new_locs = [(quiz_url, today_str)] + [(u, lm) for u, lm, _ in niche_urls]
        add_xml = [f"<url><loc>{u}</loc><lastmod>{lm}</lastmod></url>" for u, lm in new_locs if f"<loc>{u}</loc>" not in sp]
        if add_xml:
            sp = sp.replace("</urlset>", "\n".join(add_xml) + "\n</urlset>", 1)
            open(sp_path, "w", encoding="utf-8").write(sp)

    llms_path = os.path.join(B.OUT, "llms.txt")
    if os.path.exists(llms_path):
        lt = open(llms_path, encoding="utf-8").read()
        lt = re.sub(r"\n## Niche category hubs.*?(?=\n## |\Z)", "", lt, flags=re.S)
        sec = ["", "## Niche category hubs & Playstyle Quiz"]
        sec.append(f"- [Switch 2 Playstyle Quiz & Custom Proof Pack]({BASE}/quiz/): 60-second interactive questionnaire that matches your Nintendo niche, delivers Switch 2 Sunday by email, and routes into Ray's Discord and X community")
        for h in NICHE_HUBS:
            sec.append(f"- [{h['title']}]({BASE}/{h['slug']}/): {h['summary']}")
        sec_txt = "\n".join(sec) + "\n"
        if "## News and newsletter" in lt:
            lt = lt.replace("## News and newsletter", sec_txt.lstrip("\n") + "\n## News and newsletter", 1)
        else:
            lt = lt.rstrip() + "\n" + sec_txt
        open(llms_path, "w", encoding="utf-8").write(lt)

    sj_path = os.path.join(B.OUT, "search.json")
    if os.path.exists(sj_path):
        try:
            data = json.load(open(sj_path, encoding="utf-8"))
        except Exception:
            data = []
        existing_u = {row.get("u") for row in data if isinstance(row, dict)}
        additions = [
            {"t": "Switch 2 Playstyle Quiz & Proof Pack", "u": f"{P}/quiz/", "s": "Quiz", "k": "questionnaire email newsletter playstyle switch 2 proof pack discord", "p": 4}
        ] + [
            {"t": f"{h['title']} Hub", "u": f"{P}/{h['slug']}/", "s": "Niche Hub", "k": h["keywords"], "p": 3}
            for h in NICHE_HUBS
        ]
        changed = False
        for row in additions:
            if row["u"] not in existing_u:
                data.append(row)
                changed = True
        if changed:
            data.sort(key=lambda x: -x.get("p", 0))
            open(sj_path, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, separators=(",", ":")))

def run_niche_and_quiz_pass(B):
    niche_urls = build_niche_hubs(B)
    quiz_url, quiz_imgs = build_quiz(B)
    patch_existing_site_files(B, niche_urls, quiz_url, quiz_imgs)
    return niche_urls, quiz_url, quiz_imgs
