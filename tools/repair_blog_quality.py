#!/usr/bin/env python3
"""Keep RR Plays blog pages reader-friendly.

1. English Trending now blog pages that still carry the older template sections
   ("Deep-dive breakdown", "proof-first" wording and similar labels) are rewritten
   into natural, friendly prose. Facts, dates, source links, tables and pictures stay.
2. Translated Trending now blog pages that still show the broken "{RT}" reading-time
   placeholder get the computed reading time in its place. Nothing else on those
   pages changes.

Both repairs are safe to run again: pages that are already repaired are left alone.
"""
import glob
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

OLD_MARKERS = ("Deep-dive breakdown", "proof-first", "Proof-First", "Proof Card", "playbook", "coverage log", "ledger")


def read(p):
    return open(p, encoding="utf-8").read()


def write(p, s):
    open(p, "w", encoding="utf-8").write(s)


def read_minutes(s):
    words = len(re.sub(r"<[^>]+>", " ", s).split())
    return str(max(1, round(words / 220)))


# Whole template paragraphs that carry no story facts, replaced by friendly prose.
PARAGRAPH_REWRITES = [
    (re.compile(r"<p><b>Format and editorial focus \([^)]*\):</b>.*?</p>", re.S),
     "<p>Below you will find the sources for this story, a little history of the series, and friendly tips for enjoying it.</p>"),
]

# Exact template phrases, rewritten. Order matters: longer phrases first.
PHRASES = [
    # Headings
    ("Deep-dive breakdown: what actually happened and why it matters", "What happened and why it matters"),
    ("Verified source &amp; coverage log", "Sources for this story"),
    ("Regional verification &amp; storefront reference", "Regional times and stores"),
    ("Then and now: four decades of Nintendo craft", "Then and now"),
    ("Platform, edition &amp; access comparison", "Where to play it"),
    ("Player action playbook: step-by-step checklist", "Simple steps for players"),
    ("Library, format &amp; 2026–2027 calendar guide", "Your library and the calendar ahead"),
    ("Watch &amp; official video briefing", "Watch the official videos"),
    ("How Ray verifies Nintendo stories on the RR Plays Network", "How stories are checked on the RR Plays Network"),
    ("Keep exploring across the RR Plays Network", "Keep exploring"),
    ("Verification &amp; limits", "What is confirmed so far"),
    ("Verified facts on record", "The facts so far"),
    # Bold labels
    ("Concrete outcome first:", "The story so far:"),
    ("Hardware and ecosystem context:", "Where to enjoy it:"),
    ("Community context:", "For the community:"),
    ("Practical hardware check:", "A handy tip:"),
    ("Step 1 · Confirm the primary source:", "Step 1 · Read the original source:"),
    ("Step 2 · Stamp your region and edition:", "Step 2 · Check your region and edition:"),
    ("Step 3 · Prepare your Switch 2 hardware:", "Step 3 · Get your Switch 2 ready:"),
    ("Step 4 · Check Nintendo Switch Online Classics:", "Step 4 · Look in Nintendo Switch Online:"),
    ("Step 5 · Watch official replays without spoiler noise:", "Step 5 · Watch the official videos:"),
    ("Step 6 · Bookmark the RR Plays hubs:", "Step 6 · Keep the RR Plays pages handy:"),
    ("Display &amp; TV signal verification:", "Display and TV settings:"),
    ("Storage &amp; download preparation:", "Storage and downloads:"),
    ("Save data &amp; Nintendo Account safety:", "Save data and your Nintendo Account:"),
    ("Controllers, audio &amp; accessibility:", "Controllers, sound and accessibility:"),
    ("Choosing between digital eShop, physical editions, and Nintendo Switch Online:", "Digital, physical, or Nintendo Switch Online:"),
    ("Tracking official follow-ups without rumor fatigue:", "Following official updates:"),
    ("Connecting this story to the wider Nintendo calendar:", "This story and the wider Nintendo calendar:"),
    ("Proof over hype:", "Clear sources:"),
    ("Built for real players:", "Made for players:"),
    # Picture captions
    ("Frame-1 Proof Card:", "Story card:"),
    ("Inspectable verification stamp for ", "A quick overview of this story for "),
    ("Frame-1 Proof Card for ", "Story card for "),
    ("Radar Momentum Graph:", "Sharing so far:"),
    ("Signal strength, source breadth, and verification confidence", "How widely the story is being shared"),
    ("Heritage &amp; Verification Timeline:", "Then and now timeline:"),
    ("Platform &amp; Access Matrix:", "Where to play:"),
    ("Zero hype · Inspectable paths", "Switch 2, Nintendo Switch and Nintendo Classics"),
    ("Curated Media Showcase:", "Picture gallery:"),
    ("Verified RR Plays library visuals for ", "Pictures from the RR Plays library for "),
    ("Local WebP · Flash-free", "Official artwork"),
    ("Official Video &amp; Watch-Deck:", "Official videos:"),
    ("Official Video Briefing:", "Official video:"),
    # Picture text
    ("Proof-First · Ray", "RR Plays · Ray"),
    ("Direct &amp; Press Proof", "Directs and news"),
    ("Ray's proof-first video briefings", "Ray's friendly video briefings"),
    ("Ray&#x27;s proof-first video briefings", "Ray&#x27;s friendly video briefings"),
    # Sentences
    ("Every headline tracked for this story is logged below with its source tier and timestamp converted to Europe/Oslo (CET). Official Nintendo channels always outrank secondary summaries.",
     "Every headline for this story is listed below with its source and the time it was logged, in Oslo time (CET)."),
    ("Browse all primary official feeds on ", "You can browse the official feeds on "),
    ("Use this side-by-side matrix to see how today's story connects to the hardware and memberships you already own.",
     "This table shows how today's story connects to the hardware and memberships you already own."),
    ("Primary proof &amp; replay archive", "Official streams and replays"),
    ("Practical, low-friction steps you can run through in five minutes to stay ahead of the story without chasing rumors.",
     "Here are a few simple steps for following this story at an easy pace."),
    ("Today&#x27;s Official Sources ledger", "Today&#x27;s Official Sources page"),
    ("Today's Official Sources ledger", "Today's Official Sources page"),
    ("Every time Nintendo updates an official page or uploads a trailer, we stamp the exact Europe/Oslo (CET) verification time and note what actually changed.",
     "Whenever Nintendo updates an official page or uploads a trailer, the time is noted in Oslo time (CET), along with what changed."),
    ("Below: what is verified today, practical next steps, and what remains unconfirmed.",
     "Below are the sources, a little history, and friendly tips for players."),
    ("Below: the inspectable facts, official verification trail, practical Switch 2 and Nintendo Classics steps, and explicit limits.",
     "Below are the sources, a little history, and friendly tips for players."),
    ("Every trending briefing on the RR Plays Network leads with the concrete outcome and stamps its verification tier, platform scope, and Europe/Oslo (CET) check time.",
     "Every trending story on the RR Plays Network starts with what happened and notes its sources, the platforms involved, and the time it was checked, in Oslo time (CET)."),
    ("every guide here pairs warm Nintendo history with inspectable steps you can actually use today.",
     "every guide here pairs warm Nintendo history with simple steps you can use today."),
    ("Stamping those boundaries upfront saves players time and keeps expectations accurate.",
     "Saying clearly what is official saves players time and keeps expectations fair."),
    # Hidden alternate lead lines that rotate into view for returning visitors
    ("Sources</a> ledger", "Sources</a> page"),
    ("in the coverage log above", "in the source list above"),
    ("briefing ·", "story ·"),
    ("briefing (", "story ("),
    ("concrete outcomes, official-vs-press source audit, platform readiness, and player FAQs.",
     "with the sources, a little history, and friendly tips for players."),
    ("desk update (", "news ("),
    ("key verified facts first, followed by step-by-step preparation and honest caveats.",
     "with what is known so far and friendly tips for players."),
]

READINESS = re.compile(r"Switch 2 &amp; console readiness guide for ([^<]+?) players")

ALT_PROOF = re.compile(r"Proof-first ([^\"<]*?) story \(")


def rewrite_english(s):
    for rx, new in PARAGRAPH_REWRITES:
        s = rx.sub(new, s)
    for old, new in PHRASES:
        if old in s:
            s = s.replace(old, new)
    s = READINESS.sub(lambda m: "Getting your Switch 2 ready" if m.group(1) == "Switch 2" else "Getting your Switch 2 ready for " + m.group(1), s)
    s = ALT_PROOF.sub(lambda m: "A friendly " + m.group(1) + " story (", s)
    s = re.sub(r"(: with the sources, a little history)", lambda m: ", with the sources, a little history", s)
    s = re.sub(r"(: with what is known so far)", lambda m: ", with what is known so far", s)
    # Site description inside the page's structured data.
    s = s.replace("proof-first Switch 2 news", "friendly Switch 2 news")
    s = s.replace("proof-first video briefings", "friendly video briefings")
    # Any remaining proof-first wording on the page.
    s = re.sub(r"(?i)proof-first\s*", "friendly ", s)
    return s


def is_old_english(s):
    return any(m in s for m in OLD_MARKERS)


def repair_english_blogs():
    changed = []
    for f in sorted(glob.glob("trending/*/*/index.html")):
        s = read(f)
        if not is_old_english(s):
            continue
        new = rewrite_english(s)
        # Keep the reading time in step with the rewritten text.
        m = re.search(r"<span>(\d+) min read</span>", new)
        if m:
            new = new.replace(m.group(0), "<span>" + read_minutes(new) + " min read</span>", 1)
        if new != s:
            write(f, new)
            changed.append(f)
    return changed


def repair_translated_reading_time():
    changed = []
    for f in sorted(glob.glob("*/trending/*/*/index.html")):
        s = read(f)
        if "{RT}" not in s:
            continue
        new = s.replace("{RT}", read_minutes(s))
        if new != s:
            write(f, new)
            changed.append(f)
    return changed


def main():
    en = repair_english_blogs()
    tr = repair_translated_reading_time()
    left_en = [f for f in glob.glob("trending/*/*/index.html") if is_old_english(read(f))]
    left_tr = [f for f in glob.glob("*/trending/*/*/index.html") if "{RT}" in read(f)]
    print(f"english blog pages rewritten: {len(en)}")
    print(f"translated blog pages given a reading time: {len(tr)}")
    print(f"english blog pages still with old template wording: {len(left_en)}")
    print(f"translated blog pages still showing {{RT}}: {len(left_tr)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
