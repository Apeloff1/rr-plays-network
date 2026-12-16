#!/usr/bin/env python3
"""Make the localized title/fact cards for just the languages named on the command line (or all).
Same look as tools/make_media.py, without touching the English cards or the photo pools.
Usage: python3 tools/make_lang_cards.py nl nb af zh-Hans es-MX"""
import glob, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_media as M
B = M.B

def run(langs):
    cards = os.path.join(M.MEDIA, "cards"); n = 0
    for lang in langs:
        L = B.I18N[lang]; u = B.ui(lang); lc = os.path.join(cards, lang)
        for fr, m in B.FR.items():
            name = B.LF(lang, fr)
            rows = {r["slug"]: r for r in B.load(fr)}; os.makedirs(os.path.join(lc, fr), exist_ok=True)
            site = B._fmt(L["tpl"]["site"], f=name)
            for sl in B.TOP.get(fr, []):
                r = rows.get(sl); G = L["games"].get(sl)
                if not r or not G: continue
                y = B.year(r); meta = " · ".join(x for x in [y, B.L_plat(L, r["platforms_original"]), r["developer"]] if x)
                M.title_card(os.path.join(lc, fr, f"{sl}-1.webp"), f"{name} · {r['subseries']}", G["t"], meta, m["accent2"], lang)
                M.fact_card(os.path.join(lc, fr, f"{sl}-2.webp"), u["card_fact"], G["f"][0], G["t"], lang); n += 2
            M.title_card(os.path.join(lc, fr, "index.webp"), "RR Plays Network", site, B._fmt(u["games_n"], n=len(rows)), m["accent2"], lang); n += 1
        M.title_card(os.path.join(lc, "home.webp"), "RR Plays Network · Ray", (L["home"]["h1"].rstrip("、") + " " + L["home"]["h1b"]), "Pokémon · Mario · Donkey Kong · Kirby · Metroid", "#2a6df4", lang)
        M.title_card(os.path.join(lc, "newsletter.webp"), u["newsletter"], "Switch 2 Sunday", L["newsletter"]["lead"][1][:68], "#2a6df4", lang)
        M.title_card(os.path.join(lc, "news.webp"), "RR Plays Network", "RR Plays Newsstand", u["news"], "#2a6df4", lang); n += 3
        for p in glob.glob(os.path.join(lc, "**", "*.webp"), recursive=True):
            if p.endswith("-640.webp"): continue
            M.save_small(Image.open(p), p[:-5])
    print("cards", n)

if __name__ == "__main__": run(sys.argv[1:] or B.LANGS)
