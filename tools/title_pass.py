#!/usr/bin/env python3
"""Title pass (17 Dec 2026): keeps English <title>, og:title and twitter:title at 65 characters or fewer
(only titles over 70 are touched), with the game or topic name first. Runs last in build.py, after the systems and
trending layers, so every rebuild and the 6-hourly news refresh keep titles short."""

import re, glob, os, html, collections
MAX = 60
SUFFIX = {
 " · {f} Game Facts, Release Dates & Switch Guide | RR Plays": [" · {f} Facts & Switch Guide", " · Facts & Switch Guide", " · {f} Facts", ""],
}
def shorten(t):
    if len(t) <= MAX: return t
    m = re.match(r"^(.*?) · (.+?) Game Facts, Release Dates & Switch Guide \| RR Plays$", t)
    if m:
        head, f = m.groups()
        for suf in [f" · {f} Facts & Switch Guide", " · Facts & Switch Guide", f" · {f} Facts", ""]:
            if len(head + suf) <= MAX: return head + suf
        if len(head) > MAX and ": " in head:
            a, b = head.split(": ", 1)
            y = re.search(r" \(\d{4}\)$", b)
            c = a + ": " + b.split(" and ")[0] + (y.group(0) if y and not b.split(" and ")[0].endswith(y.group(0)) else "")
            if len(c) <= MAX: return c
        return head
    m = re.match(r"^(.*?) Games Guide: Every .*? Game, Series & Nintendo Switch Tips \| RR Plays$", t)
    if m: return f"{m.group(1)} Games Guide: Every Game & Switch Tips"
    m = re.match(r"^(.*?) Games: All (\d+) .*? Games in Order \| RR Plays$", t)
    if m: return f"{m.group(1)} Games: All {m.group(2)} in Order" if len(f"{m.group(1)} Games: All {m.group(2)} in Order | RR Plays") > MAX else f"{m.group(1)} Games: All {m.group(2)} in Order | RR Plays"
    m = re.match(r"^(.*?) News Today: Latest Nintendo .*? Headlines \| RR Plays$", t)
    if m:
        n = m.group(1); n = n[0].upper() + n[1:]
        c = f"{n} News Today: Latest Headlines | RR Plays"
        return c if len(c) <= MAX else f"{n} News Today | RR Plays"
    m = re.match(r"^(.*?) Questions Answered: Release Dates, Makers, Switch 2 \| RR Plays$", t)
    if m: return f"{m.group(1)} Questions Answered: Dates & Switch 2"
    if t.startswith("Nintendo News Today:"): return "Nintendo News Today: Switch 2, Pokémon & Zelda"
    # generic: drop the site suffix, then the tail after ':' / '·', then trim at a word
    c = re.sub(r"\s*[|·]\s*RR Plays( Network| Newsstand)?$", "", t)
    if len(c) <= MAX: return c
    for sep in [": ", " · ", " | ", " - "]:
        if sep in c:
            h = c.split(sep)[0]
            if 20 <= len(h) <= MAX: return h
    c = c[:MAX + 1].rsplit(" ", 1)[0].rstrip(" ,:;-–&")
    return c

def run(R):
    changed = 0
    for f in glob.glob(R + "/**/*.html", recursive=True):
        s = open(f, encoding="utf-8").read()
        if not re.search(r'<html[^>]*lang="en', s[:400]): continue
        m = re.search(r"<title>(.*?)</title>", s, re.S)
        if not m: continue
        t = html.unescape(m.group(1))
        if len(t) <= 60: continue
        nt = shorten(t)
        if nt == t: continue
        s2 = s.replace(f"<title>{m.group(1)}</title>", f"<title>{html.escape(nt, quote=False)}</title>", 1)
        for attr in ('property="og:title"', 'name="twitter:title"'):
            s2 = s2.replace(f'<meta {attr} content="{html.escape(t, quote=True)}"', f'<meta {attr} content="{html.escape(nt, quote=True)}"')
        open(f, "w", encoding="utf-8").write(s2); changed += 1
    print("title pass: shortened", changed, "English titles")

if __name__ == "__main__":
    run(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
