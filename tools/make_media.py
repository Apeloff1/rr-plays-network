#!/usr/bin/env python3
"""Make the RR Plays Network media: page title cards, fact cards and the official-art photo pools.
Runs on the build box (needs Pillow + the RR Plays media library). Output is committed under media/.
build.py only reads media/media.json and the card files, so the news refresh workflow needs no Pillow."""
import glob, hashlib, json, os, sys, textwrap
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import build as B

LIB = os.environ.get("RR_MEDIA_LIB", "/workspace/social/media-library")
FONTS = os.environ.get("RR_FONTS", "/workspace/social/brand/fonts")
MEDIA = os.path.join(ROOT, "media")
W, H = 1200, 630
RED, RED2, RED3, BLUE = (224,36,43), (168,13,24), (255,92,70), (42,109,244)

def font(name, size, var=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f

def big(size, lang="en"):
    """Display font: Anton for Latin scripts, Inter Black where Anton has no glyphs (Cyrillic)."""
    if lang == "ru": return font("Inter-VariableFont_opsz,wght.ttf", int(size * 0.86), "Black")
    if lang == "ja": return jfont(int(size * 0.8), 0)
    if lang == "zh-Hans": return jfont(int(size * 0.8), 2)
    return font("Anton-Regular.ttf", size)

CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
def jfont(size, index=0):
    return ImageFont.truetype(CJK, size, index=index)

def ui_font(size, lang, var="Bold"):
    """Small text font: Noto Sans CJK JP for Japanese, Inter otherwise."""
    if lang == "ja": return jfont(size, 0)
    if lang == "zh-Hans": return jfont(size, 2)
    return font("Inter-VariableFont_opsz,wght.ttf", size, var)

def save_small(im, stem, avif=False):
    """640 px wide WebP (and optionally AVIF) variant for srcset."""
    if im.width <= 700: return
    sm = im.convert("RGB").resize((640, round(im.height * 640 / im.width)), Image.LANCZOS)
    if not os.path.exists(stem + "-640.webp"): sm.save(stem + "-640.webp", "WEBP", quality=72, method=5)
    if avif and not os.path.exists(stem + "-640.avif"): sm.save(stem + "-640.avif", "AVIF", quality=52, speed=6)

S2 = LIB + "/switch2/"
POSTERS = LIB + "/nintendo-posters/"
GENERIC = [S2+"official-expanded/"+x for x in ["gamechat/yt-gamechat-mkw-share.jpg","launch-lineup/yt-launch-trailer-chat.jpg","launch-lineup/yt-launch-trailer-handheld-b.jpg","ncom-features-01.jpg","ncom-features-04.jpg","ncom-features-05.jpg","ncom-features-08.jpg","ncom-features-20.jpg","ncom-features-21.jpg","ncom-features-22.jpg","ncom-features-26.jpg","ncom-features-27.jpg","ncom-features-28.jpg","ncom-features-30.jpg","ncom-features-32.jpg","ncom-home-01.jpg","ncom-home-06.jpg","ncom-home-07.jpg","ncom-news-launchday-01.jpg","ncom-welcome-tour-01.jpg","ncom-welcome-tour-02.jpg","ncom-welcome-tour-15.jpg"]] + [S2+"official/"+x for x in ["ncom-hardware-docked-front.jpg","ncom-lifestyle-tabletop.jpg","ncom-package-front.jpg","ncom-playmode-tabletop.jpg","ncom-playmode-tv.jpg"]]
RETRO = [S2+"official-expanded/"+x for x in ["gamecube/yt-gamecube-classics-controller.jpg","ncom-gc-classics-01.jpg","ncom-gc-classics-02.jpg","ncom-gc-classics-03.jpg","ncom-gc-classics-04.jpg","ncom-nso-expansion-01.jpg"]]
FAMILY = [S2+"official-expanded/ncom-gamechat-0%d.jpg" % i for i in (1,2,3,4,5,7)] + glob.glob(POSTERS+"*00e9_16*") + glob.glob(POSTERS+"*00e9_17*") + glob.glob(POSTERS+"*528f_48*") + sorted(glob.glob(S2+"official-expanded/ncom-lineup-switch-sports-resort-*.jpg"))
POOLS = {
 "pokemon": sorted(glob.glob(S2+"official-expanded/ncom-lineup-pokemon-*.jpg")) + glob.glob(POSTERS+"*pok-mon-sword*"),
 "mario": sorted(glob.glob(POSTERS+"*_mkw_*.jpg") + glob.glob(POSTERS+"*_smpj_*.jpg") + glob.glob(S2+"official-expanded/ncom-lineup-mario-tennis-fever-*.jpg")) + [S2+"official-expanded/ncom-home-04.jpg", S2+"official-expanded/ncom-gc-news-strikers-01.jpg"],
 "donkey-kong": sorted(glob.glob(POSTERS+"*_dkb_*") + glob.glob(S2+"official-expanded/ncom-lineup-dk-bananza-*.jpg")),
 "kirby": sorted(glob.glob(S2+"official-expanded/ncom-lineup-kirby-air-riders-*.jpg")),
 "zelda": sorted(glob.glob(POSTERS+"*_zoot_*.jpg")) + [S2+"official-expanded/gamecube/yt-gamecube-wind-waker.jpg", S2+"official-expanded/ncom-home-03.jpg"],
 "switch2": GENERIC, "retro": RETRO, "family": FAMILY,
 "music": glob.glob(POSTERS+"*zoot_a4a2_62*") + glob.glob(POSTERS+"*zoot_a4a2_67*") + glob.glob(POSTERS+"*0c2d_58*"),
}
NAMES = [("pokemon-pokopia","Pokémon Pokopia"),("pokemon-legends-za","Pokémon Legends: Z-A"),("pok-mon-sword","Pokémon Sword"),("_mkw_","Mario Kart World"),("_smpj_","Super Mario Party Jamboree"),("mario-tennis-fever","Mario Tennis Fever"),("strikers","Super Mario Strikers"),("home-04","Mario Kart World"),("_dkb_","Donkey Kong Bananza"),("dk-bananza","Donkey Kong Bananza"),("kirby-air-riders","Kirby Air Riders"),("_zoot_","The Legend of Zelda"),("wind-waker","The Legend of Zelda: The Wind Waker"),("home-03","The Legend of Zelda"),("gc-classics","Nintendo GameCube classics"),("gamecube-classics","Nintendo GameCube controller"),("nso-expansion","Nintendo Switch Online + Expansion Pack"),("gamechat","GameChat on Nintendo Switch 2"),("switch-sports","Nintendo Switch Sports"),("0c2d_58","Nintendo Music"),("welcome-tour","Nintendo Switch 2 Welcome Tour"),("launch-trailer","Nintendo Switch 2 launch trailer"),("hardware","Nintendo Switch 2 docked"),("lifestyle","Nintendo Switch 2 in tabletop mode"),("package","Nintendo Switch 2 box"),("playmode-tv","Nintendo Switch 2 in TV mode"),("playmode","Nintendo Switch 2 play modes"),("00e9","Nintendo Switch 2 family play"),("528f","Nintendo Switch 2 family group"),("features","Nintendo Switch 2 features"),("home-0","Nintendo Switch 2"),("launchday","Nintendo Switch 2 launch day")]

def alt_for(path):
    b = os.path.basename(path).lower()
    name = next((n for k,n in NAMES if k in b), "Nintendo Switch 2")
    tail = ""
    if b.startswith("20"):
        parts = os.path.splitext(b)[0].split("_")
        if len(parts) >= 5:
            tail = ": " + parts[4].replace("-"," ").strip().capitalize()
    return f"{name}{tail} (official Nintendo artwork)"

def pool_out():
    os.makedirs(os.path.join(MEDIA,"pool"), exist_ok=True)
    out = {}; done = {}
    for key, files in POOLS.items():
        lst = []
        for f in files:
            if not os.path.exists(f) or os.path.getsize(f) < 30000: continue
            h = hashlib.md5(open(f,"rb").read()).hexdigest()[:10]
            name = f"{h}.webp"; dst = os.path.join(MEDIA,"pool",name)
            if h not in done:
                stem = dst[:-5]
                if not (os.path.exists(dst) and os.path.exists(stem + ".avif") and (os.path.exists(stem + "-640.webp") or Image.open(dst).width <= 700)):
                    im = Image.open(f).convert("RGB")
                    if im.width > 1200: im = im.resize((1200, round(im.height*1200/im.width)), Image.LANCZOS)
                    if not os.path.exists(dst): im.save(dst, "WEBP", quality=74, method=5)
                    if not os.path.exists(stem + ".avif"): im.save(stem + ".avif", "AVIF", quality=52, speed=6)
                    save_small(im, stem, avif=True)
                im = Image.open(dst); done[h] = (im.width, im.height)
            w,h2 = done[h]
            if any(x["f"]==f"media/pool/{name}" for x in lst): continue
            lst.append(dict(f=f"media/pool/{name}", alt=alt_for(f), w=w, h=h2))
        out[key] = lst
    return out

def grad(c1, c2):
    base = Image.new("RGB", (W,H), c1)
    top = Image.new("RGB", (W,H), c2)
    v = Image.linear_gradient("L").resize((W,H))
    hz = Image.linear_gradient("L").rotate(90).resize((W,H)).transpose(Image.FLIP_LEFT_RIGHT)
    mask = ImageChops.add(v.point(lambda x: x//2), hz.point(lambda x: x//2))
    return Image.composite(top, base, mask)

def wrap(draw, text, fnt, maxw, maxlines):
    if text and (" " not in text.strip() or any("\u3000" <= c <= "\u9fff" or "\uff00" <= c <= "\uffef" for c in text)):
        lines=[]; cur=""
        for ch in text:
            if draw.textlength(cur + ch, font=fnt) <= maxw or not cur or ch in "、。，）」』》；：！？": cur += ch
            else:
                k = max(cur.rfind(p) for p in "・、。）」』，；：》")
                if k >= len(cur) // 2 and ch not in "・、。）」』，；：》":
                    lines.append(cur[:k+1]); cur = cur[k+1:] + ch
                else: lines.append(cur); cur = ch
        if cur: lines.append(cur)
        if len(lines) > maxlines:
            lines = lines[:maxlines]; lines[-1] = lines[-1].rstrip("、。，") + "…"
        return lines
    words = text.split(); lines=[]; cur=""
    for w in words:
        t = (cur+" "+w).strip()
        if draw.textlength(t, font=fnt) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    if len(lines) > maxlines:
        lines = lines[:maxlines]; lines[-1] = lines[-1].rstrip(".,;") + "…"
    return lines

def footer(d, dark=False, lang="en"):
    f = ui_font(26, lang)
    col = (40,20,24) if dark else (255,255,255)
    u = B.ui(lang)
    d.text((64, H-74), u.get("card_by", "RR Plays · by Ray"), font=f, fill=col)
    label = f"{u['follow_btn']} {u['follow_on']}"
    tw = d.textlength(label, font=f)
    x1 = W-64; x0 = x1 - tw - 48; y0 = H-86
    d.rounded_rectangle((x0,y0,x1,y0+50), radius=25, fill=(255,255,255), outline=BLUE, width=4)
    d.text((x0+24, y0+10), label, font=f, fill=RED2)

def frame(d, col=(255,255,255,90)):
    d.rounded_rectangle((26,26,W-26,H-26), radius=34, outline=col, width=5)

def title_card(path, kicker, title, meta, accent, lang="en"):
    if os.path.exists(path): return
    im = grad(RED2, RED3).convert("RGBA")
    ov = Image.new("RGBA", (W,H), (0,0,0,0)); od = ImageDraw.Draw(ov)
    for i in range(-H, W, 46): od.line([(i,0),(i+H,H)], fill=(255,255,255,14), width=14)
    od.ellipse((W-330,-170,W+130,290), fill=tuple(int(accent.lstrip('#')[j:j+2],16) for j in (0,2,4))+(120,))
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    frame(d)
    fk = ui_font(30, lang)
    d.text((64,70), kicker.upper()[:60], font=fk, fill=(255,240,240))
    d.rounded_rectangle((64,116,184,126), radius=5, fill=BLUE)
    size = 112
    while True:
        ft = big(size, lang)
        lines = wrap(d, title, ft, W-150, 3)
        if (len(lines) <= 2 or size <= 70) and all(d.textlength(l, font=ft) <= W-150 for l in lines) and not (lang in ("ja", "zh-Hans") and len(lines) > 1 and len(lines[-1]) <= 2 and size > 56): break
        size -= 8
    y = 150
    for l in lines:
        d.text((64,y), l, font=ft, fill=(255,255,255)); y += int(size*1.12)
    fm = ui_font(32, lang, "Medium")
    if meta: d.text((64, min(y+12, H-150)), meta[:70], font=fm, fill=(255,232,232))
    footer(d, lang=lang)
    im = im.convert("RGB"); im.save(path, "WEBP", quality=78, method=5); save_small(im, path[:-5])

def fact_card(path, head, text, sub, lang="en"):
    if os.path.exists(path): return
    im = Image.new("RGB", (W,H), (255,246,244)); d = ImageDraw.Draw(im)
    d.rectangle((0,0,W,128), fill=RED); d.rectangle((0,128,W,136), fill=BLUE)
    fk = big(64, lang)
    d.text((64,28), head.upper(), font=fk, fill=(255,255,255))
    fs = ui_font(26, lang)
    tw = d.textlength(sub[:40], font=fs); d.text((W-64-tw, 52), sub[:40], font=fs, fill=(255,232,232))
    d.text((52,150), "“", font=font("Anton-Regular.ttf", 120), fill=BLUE)
    size = 46
    while size >= 30:
        fb = ui_font(size, lang, "Medium")
        lines = wrap(d, text, fb, W-200, 99)
        if len(lines)*size*1.35 <= H-330: break
        size -= 4
    lines = wrap(d, text, fb, W-200, max(1, int((H-330)//(size*1.35))))
    y = 190
    for l in lines: d.text((120,y), l, font=fb, fill=(40,20,24)); y += int(size*1.35)
    d.rounded_rectangle((26,26,W-26,H-26), radius=34, outline=(224,36,43), width=0)
    footer(d, dark=True, lang=lang)
    im.save(path, "WEBP", quality=78, method=5); save_small(im, path[:-5])

def main():
    pools = pool_out()
    cards = os.path.join(MEDIA, "cards")
    n = 0
    for fr, m in B.FR.items():
        rows = B.load(fr); os.makedirs(os.path.join(cards, fr), exist_ok=True)
        groups = {}
        for r in rows: groups.setdefault(r["subseries"], []).append(r)
        for i, r in enumerate(rows):
            y = B.year(r); meta = " · ".join(x for x in [y, r["platforms_original"], r["developer"]] if x)
            title_card(os.path.join(cards, fr, f"{r['slug']}-1.webp"), f"{m['name']} · {r['subseries']}", r["title"], meta, m["accent2"])
            facts = [v.strip() for v in (r["fun_fact_1"], r["fun_fact_2"], r["fun_fact_3"]) if (v or "").strip() and not B.NEG.search(v)]
            if facts:
                fact_card(os.path.join(cards, fr, f"{r['slug']}-2.webp"), "Did you know?", facts[0], r["title"])
            else:
                g = ", ".join(x for x in [r["genre"], r["developer"], y] if x)
                fact_card(os.path.join(cards, fr, f"{r['slug']}-2.webp"), "At a glance", f"{r['title']} is a {g or 'Nintendo'} game first released on {r['platforms_original'] or 'its original platform'}.", m["name"])
            n += 2
        for s, gs in groups.items():
            title_card(os.path.join(cards, fr, f"series-{B.slugify(s)}.webp"), m["site"], s, f"{len(gs)} games", m["accent2"]); n += 1
        title_card(os.path.join(cards, fr, "index.webp"), "RR Plays Network", m["site"], f"{len(rows)} games · guides · news", m["accent2"])
        if m["feeds"]: title_card(os.path.join(cards, fr, "news.webp"), m["site"], f"{m['name']} News", "Friendly headlines, updated daily", m["accent2"])
    os.makedirs(os.path.join(cards, "news"), exist_ok=True)
    for s, nm in B.NEWS.items():
        title_card(os.path.join(cards, "news", f"{s}.webp"), "RR Plays Newsstand", f"{nm} News", "Happy Nintendo headlines, updated daily", "#2a6df4")
    title_card(os.path.join(cards, "news", "index.webp"), "RR Plays Network", "RR Plays Newsstand", "Every topic, one friendly front page", "#2a6df4")
    title_card(os.path.join(cards, "newsletter.webp"), "Weekly newsletter", "Switch 2 Sunday", "The happiest Nintendo news, every Sunday", "#2a6df4")
    title_card(os.path.join(cards, "home.webp"), "Nintendo fan network by Ray", "RR Plays Network", "7 Nintendo series · game guides · news", "#2a6df4")
    for lang in B.LANGS:
        L = B.I18N[lang]; u = B.ui(lang); lc = os.path.join(cards, lang)
        for fr, m in B.FR.items():
            rows = {r["slug"]: r for r in B.load(fr)}; os.makedirs(os.path.join(lc, fr), exist_ok=True)
            site = B._fmt(L["tpl"]["site"], f=m["name"])
            for sl in B.TOP.get(fr, []):
                r = rows.get(sl); G = L["games"].get(sl)
                if not r or not G: continue
                y = B.year(r); meta = " · ".join(x for x in [y, B.L_plat(L, r["platforms_original"]), r["developer"]] if x)
                title_card(os.path.join(lc, fr, f"{sl}-1.webp"), f"{m['name']} · {r['subseries']}", G["t"], meta, m["accent2"], lang)
                fact_card(os.path.join(lc, fr, f"{sl}-2.webp"), u["card_fact"], G["f"][0], G["t"], lang); n += 2
            title_card(os.path.join(lc, fr, "index.webp"), "RR Plays Network", site, B._fmt(u["games_n"], n=len(rows)), m["accent2"], lang); n += 1
        title_card(os.path.join(lc, "home.webp"), "RR Plays Network · Ray", (L["home"]["h1"].rstrip("、") + " " + L["home"]["h1b"]), "Pokémon · Mario · Donkey Kong · Kirby · Metroid", "#2a6df4", lang)
        title_card(os.path.join(lc, "newsletter.webp"), u["newsletter"], "Switch 2 Sunday", L["newsletter"]["lead"][1][:68], "#2a6df4", lang)
        title_card(os.path.join(lc, "news.webp"), "RR Plays Network", "RR Plays Newsstand", u["news"], "#2a6df4", lang); n += 3
    # 640 px variants for every existing card (srcset)
    for p in glob.glob(os.path.join(cards, "**", "*.webp"), recursive=True):
        if p.endswith("-640.webp") or os.path.exists(p[:-5] + "-640.webp"): continue
        save_small(Image.open(p), p[:-5])
    json.dump(dict(pools=pools), open(os.path.join(MEDIA, "media.json"), "w"), indent=1, ensure_ascii=False)
    print("cards", n, {k: len(v) for k, v in pools.items()})

if __name__ == "__main__": main()
