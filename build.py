#!/usr/bin/env python3
"""Build the RR Plays standalone network on GitHub Pages (apeloff1.github.io).
Static franchise sub-sites from data/*.csv, news pages and the newsletter page.
News refreshes via .github/workflows/refresh-news.yml (python build.py --news-only).
Media (cards + official art pools) comes from tools/make_media.py; UI lives in assets/.
House style (17 Dec 2026): positive, heartfelt juxtaposition that is abundantly helpful, style_tag positive-heartfelt-juxtaposition-helpful.
Warm contrasts (then vs now, small vs big, first try vs mastery, childhood memory vs Switch 2) plus something useful for players (tips, where to play, what news means).
Keep every fact as sourced; never put down a classic or anything Nintendo made; no visible "auto" wording."""
import csv, glob, html, json, os, re, shutil, sys, hashlib
from email.utils import parsedate_to_datetime, format_datetime
from datetime import datetime, timezone
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "data") if os.path.isdir(os.path.join(HERE, "data")) else os.path.join(HERE, "..", "franchises")
OUT = HERE if os.path.isdir(os.path.join(HERE, ".github")) else os.path.join(HERE, "site")
BASE = "https://apeloff1.github.io/rr-plays-network"
HUB = os.environ.get("RR_HUB_URL", "https://rr-plays.apps.grok.bot")   # data source only; never linked in public HTML
X = "https://x.com/RRendalsvik"
E = html.escape

FR = {
 "pokemon":    dict(name="Pokémon",     site="Pokémon Pages",     accent="#e3350d", accent2="#ffcb05", feeds=["pokemon"]),
 "donkey-kong":dict(name="Donkey Kong", site="Donkey Kong Pages", accent="#8b4513", accent2="#ffd23f", feeds=["kong-series","bananza"]),
 "mario":      dict(name="Mario",       site="Mario Pages",       accent="#e52521", accent2="#049cd8", feeds=["mario-series","kart-series","jamboree","mario-kart-world"]),
 "kirby":      dict(name="Kirby",       site="Kirby Pages",       accent="#e86aa6", accent2="#5bc0eb", feeds=["kirby"]),
 "mega-man":   dict(name="Mega Man",    site="Mega Man Pages",    accent="#1f6fd1", accent2="#7fd3ff", feeds=[]),
 "castlevania":dict(name="Castlevania", site="Castlevania Pages", accent="#5c3d7a", accent2="#d4af37", feeds=[]),
 "metroid":    dict(name="Metroid",     site="Metroid Pages",     accent="#d35400", accent2="#2ecc71", feeds=["metroid"]),
}
NEWS = {
 "pokemon":"Pokémon", "kirby":"Kirby", "metroid":"Metroid", "zelda-series":"Zelda", "switch-2-hardware":"Switch 2",
 "nintendo-direct":"Nintendo Direct", "release-calendar":"Release calendar", "retro-nso":"Retro & Nintendo Classics",
 "eshop-deals":"eShop deals", "family-gaming":"Family gaming", "kid-friendly":"Kid-friendly games", "game-music":"Game music",
}

NEG = re.compile(r"\b(lawsuit|sued|sue|controvers\w*|critic\w*|disappoint\w*|flop\w*|fail\w*|worst|terrible|boring|scandal\w*|delay\w*|cancel\w*|layoff\w*|fired|recall\w*|ban(ned)?|hack\w*|leak\w*|death|died|dies|kill\w*|rip|outrage\w*|backlash|drama|problem\w*|issue[sd]? with|broken|bug(s|gy)?|crash\w*|downgrad\w*|nerf\w*|shut(s|ting)? down|closure|lost|loss|bad|awful|poor|hate|angry|upset|complain\w*|meme stock|stock (fall|drop)|plunge\w*|drop(s|ped)?|slump\w*|debate\w*|guilt\w*|concern\w*|warn\w*|scam\w*|fake|stolen|piracy|pirat\w*|emulat\w*|tariff\w*|price (hike|increase)|rare discount)\b", re.I)
BADSRC = re.compile(r"lawsuit|flop|delay|closure|critic|review|not-quite|worst|controvers", re.I)

def slugify(s):
    s = s.lower().replace("&","and")
    s = re.sub(r"[^a-z0-9]+","-",s).strip("-")
    return s or "x"

def gox(src): return FOLLOW_PROFILE  # direct X profile link (the old /go/x redirect lived on the noindex host)
FOLLOW_PROFILE = "https://x.com/RRendalsvik"
FIT = "https://api.follow.it/subscription-form/T3d1ZW5GQkh6WEUzLzlkRGNPTnFDY0xEdGhwOTRFa09NZFl4dytFYk42bm1VOEZNeTh6VWxRSVFPVWRpZjc4a0RQOU1BaVRCL2RrSzg2NjQ0Y0E1dnZ2NzIyQitTQXMzeVd3VWk4NEZ4dXhDdjZvY0VKTmpSMjRyWlYxejRnT3p8SDludW4rR0U4Sm11T1B0bTcweExzOXVOb0Jqdm5iZ1czZXJGNU5YOTNRaz0=/8"
def nl_form(btn):
    return (f"<form class='row nl-form' action='{FIT}' method='post' target='_blank'><input type='email' name='email' required autocomplete='email' class='s-in' placeholder='you@example.com' aria-label='Email'>"
            f"<button class='btn' type='submit'>{E(btn)}</button></form>")
def unhub(u):
    """Map any old hub link to the matching RR Plays Network page."""
    if not u or not u.startswith(HUB): return u
    m = re.search(r"/news/([a-z0-9-]+)", u)
    if "newsletter" in u: return BASE + "/newsletter/"
    if m and m.group(1) in NEWS: return f"{BASE}/news/{m.group(1)}/"
    if m and m.group(1) in FR: return f"{BASE}/{m.group(1)}/news/"
    return BASE + "/news/"

def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)

def rfc822(dt): return format_datetime(dt)

# ---------------- franchise sub-sites ----------------
AUTO_WORDS = [(r"(?i)\bautomatically\b", "on its own"), (r"(?i)\bauto-?run(ning|ner)?\b", "one-tap running"), (r"(?i)\bauto-battle", "quick-battle"), (r"(?i)\bauto-correct\w*", "fixing"), (r"(?i)\bauto-?save\w*", "quick save"), (r"(?i)\bauto-?\b", "self-")]
def soft(v):
    for a, b in AUTO_WORDS: v = re.sub(a, b, v)
    return v

def load(fr):
    rows = list(csv.DictReader(open(os.path.join(SRC, f"{fr}.csv"), encoding="utf-8")))
    seen=set(); out=[]
    for r in rows:
        if r["slug"] in seen: continue
        seen.add(r["slug"])
        for k in r:
            if isinstance(r[k], str): r[k] = soft(r[k])
        out.append(r)
    return out

def year(r):
    for k in ("release_year_jp","release_year_na","release_year_eu"):
        if r[k].strip(): return r[k].strip()
    return ""

def clean_sources(*vals):
    urls=[]
    for v in vals:
        for u in re.findall(r"https?://[^\s\"'<>]+", v or ""):
            u=u.rstrip(".,;)")
            if BADSRC.search(u): continue
            if u not in urls: urls.append(u)
    return urls

INTROS = [
 "{t} first arrived in {y} on {p}, and it still feels special today. This {g} game from {d} belongs to the {s} part of the {f} series, and the facts and where-to-play notes below help you pick it up.",
 "Back in {y}, {t} brought {g} fun to {p}. Developed by {d}, it sits in the {s} branch of {f}, and this page shows where you can play it now.",
 "{t} started small in {y} on {p} and grew into a favourite many players still return to. Developed by {d} and published by {pub}, it is a {g} entry in the {s} line of {f}.",
 "From its {y} debut on {p} to today's Nintendo Switch and Switch 2 line-up, {t} keeps its charm. A {g} game by {d}, it sits within {f}'s {s} games.",
]
FACT_HEADS = ["Did you know?","Fun facts","Little details fans love","Good to know"]

def fetch(url):
    req=urllib.request.Request(url, headers={"User-Agent":"RRPlaysNewsBot/1.0 (+https://apeloff1.github.io/rr-plays-network/)"})
    return urllib.request.urlopen(req, timeout=30).read()

def parse_feed(data):
    try: root=ET.fromstring(data)
    except ET.ParseError: return []
    out=[]
    for it in root.iter("item"):
        t=(it.findtext("title") or "").strip()
        g=(it.findtext("guid") or "").strip()
        l=(it.findtext("link") or "").strip()
        d=(it.findtext("description") or "").strip()
        p=(it.findtext("pubDate") or "").strip()
        src = g if g.startswith("http") else ""
        m=re.search(r"Source:\s*(https?://\S+)", d)
        if not src and m: src=m.group(1)
        frm=re.match(r"From ([^:]+):", d)
        try: dt=parsedate_to_datetime(p)
        except Exception: dt=datetime.now(timezone.utc)
        out.append(dict(title=fix_title(t), link=l, source=src or l, outlet=(frm.group(1).strip() if frm else ""), dt=dt))
    return out

MATURE = re.compile(r"crushed nuts|aliens|warframe|duskblood|fromsoftware|resident evil|silent hill|call of duty|mortal kombat|\bdoom\b|bloodborne|elden ring|dark souls|horror|\bgore\b|shooter|fireteam|commandos|guardians of the galaxy|marvel|\bgta\b|grand theft|nsfw|18\+|mature|rated m|cyberpunk|witcher|zombie|assassin|hitman|gal guardians|servants of the dark|vampire survivors|\bwar\b|\bgun\b|bundle deal|\bgambl", re.I)
OPINION = re.compile(r"\breview|impressions|ranked|rumou?r|reportedly|allegedly|all but confirmed|\bvs\.?\b|versus|opinion|should|\bwhy\b|worth it|hands-on|preview|\bport(s)? (teased|confirmed)", re.I)

# ---------------- shared settings ----------------
P = "/rr-plays-network"                      # site root path on GitHub Pages
FOLLOW = "https://x.com/intent/follow?screen_name=RRendalsvik"
NL_UI = {
 "en": {
  "k": "Free weekly newsletter",
  "t": "Get Switch 2 Sunday",
  "d": "The happiest Nintendo news of the week, gathered by Ray every Sunday: new games, Switch 2 tips and Nintendo Direct recaps.",
  "email": "Your email",
  "btn": "Sign me up",
  "sending": "Sending…",
  "ok": "Thanks! Please check your inbox to confirm your subscription.",
  "err": "Sorry, the sign-up didn't go through. You can subscribe on the newsletter page instead:",
  "link": "Open the newsletter page",
  "consent": "We only send the weekly Nintendo newsletter, and you can unsubscribe anytime.",
  "close": "Close newsletter offer"
 },
 "de": {
  "k": "Kostenloser Wochen-Newsletter",
  "t": "Switch 2 Sunday holen",
  "d": "Die schönsten Nintendo-News der Woche, jeden Sonntag von Ray gesammelt: neue Spiele, Switch-2-Tipps und Nintendo-Direct-Rückblicke.",
  "email": "Deine E-Mail-Adresse",
  "btn": "Anmelden",
  "sending": "Wird gesendet…",
  "ok": "Danke! Bitte bestätige deine Anmeldung in deinem Posteingang.",
  "err": "Leider hat die Anmeldung nicht geklappt. Du kannst dich stattdessen auf der Newsletter-Seite anmelden:",
  "link": "Zur Newsletter-Seite",
  "consent": "Wir senden nur den wöchentlichen Nintendo-Newsletter, Abmeldung jederzeit möglich.",
  "close": "Newsletter-Angebot schließen"
 },
 "pl": {
  "k": "Darmowy cotygodniowy newsletter",
  "t": "Odbierz Switch 2 Sunday",
  "d": "Najprzyjemniejsze wiadomości Nintendo z tygodnia, zbierane przez Raya w każdą niedzielę: nowe gry, porady do Switcha 2 i podsumowania Nintendo Direct.",
  "email": "Twój adres e-mail",
  "btn": "Zapisz mnie",
  "sending": "Wysyłanie…",
  "ok": "Dziękujemy! Sprawdź skrzynkę odbiorczą i potwierdź zapis.",
  "err": "Niestety zapis się nie powiódł. Możesz zapisać się na stronie newslettera:",
  "link": "Otwórz stronę newslettera",
  "consent": "Wysyłamy tylko cotygodniowy newsletter o Nintendo, z którego możesz zrezygnować w każdej chwili.",
  "close": "Zamknij ofertę newslettera"
 },
 "ru": {
  "k": "Бесплатная еженедельная рассылка",
  "t": "Получать Switch 2 Sunday",
  "d": "Самые приятные новости Nintendo за неделю, которые Ray собирает каждое воскресенье: новые игры, советы по Switch 2 и обзоры Nintendo Direct.",
  "email": "Ваш адрес электронной почты",
  "btn": "Подписаться",
  "sending": "Отправка…",
  "ok": "Спасибо! Проверьте почту и подтвердите подписку.",
  "err": "К сожалению, подписаться не удалось. Вы можете оформить подписку на странице рассылки:",
  "link": "Открыть страницу рассылки",
  "consent": "Мы отправляем только еженедельную рассылку о Nintendo; отписаться можно в любой момент.",
  "close": "Закрыть предложение рассылки"
 },
 "es": {
  "k": "Boletín semanal gratuito",
  "t": "Recibe Switch 2 Sunday",
  "d": "Las noticias más alegres de Nintendo de la semana, reunidas por Ray cada domingo: nuevos juegos, consejos de Switch 2 y resúmenes de los Nintendo Direct.",
  "email": "Tu correo electrónico",
  "btn": "Quiero recibirlo",
  "sending": "Enviando…",
  "ok": "¡Gracias! Revisa tu bandeja de entrada para confirmar la suscripción.",
  "err": "Lo sentimos, no se pudo completar la suscripción. Puedes suscribirte en la página del boletín:",
  "link": "Abrir la página del boletín",
  "consent": "Solo enviamos el boletín semanal de Nintendo y puedes darte de baja cuando quieras.",
  "close": "Cerrar la oferta del boletín"
 },
 "fr": {
  "k": "Newsletter hebdo gratuite",
  "t": "Recevoir Switch 2 Sunday",
  "d": "Les meilleures nouvelles Nintendo de la semaine, réunies par Ray chaque dimanche : nouveaux jeux, astuces Switch 2 et résumés des Nintendo Direct.",
  "email": "Votre adresse e-mail",
  "btn": "Je m'inscris",
  "sending": "Envoi…",
  "ok": "Merci ! Consultez votre boîte mail pour confirmer votre inscription.",
  "err": "Désolé, l'inscription n'a pas abouti. Vous pouvez vous inscrire depuis la page de la newsletter :",
  "link": "Ouvrir la page de la newsletter",
  "consent": "Nous n'envoyons que la newsletter Nintendo hebdomadaire, et vous pouvez vous désabonner à tout moment.",
  "close": "Fermer l'offre de newsletter"
 },
 "it": {
  "k": "Newsletter settimanale gratuita",
  "t": "Ricevi Switch 2 Sunday",
  "d": "Le notizie Nintendo più belle della settimana, raccolte da Ray ogni domenica: nuovi giochi, consigli per Switch 2 e riassunti dei Nintendo Direct.",
  "email": "La tua email",
  "btn": "Iscrivimi",
  "sending": "Invio in corso…",
  "ok": "Grazie! Controlla la posta per confermare l'iscrizione.",
  "err": "Spiacenti, l'iscrizione non è andata a buon fine. Puoi iscriverti dalla pagina della newsletter:",
  "link": "Apri la pagina della newsletter",
  "consent": "Inviamo solo la newsletter settimanale su Nintendo e puoi annullare l'iscrizione quando vuoi.",
  "close": "Chiudi l'offerta della newsletter"
 },
 "pt-BR": {
  "k": "Newsletter semanal gratuita",
  "t": "Receba Switch 2 Sunday",
  "d": "As notícias mais alegres da Nintendo na semana, reunidas por Ray todo domingo: jogos novos, dicas de Switch 2 e resumos dos Nintendo Direct.",
  "email": "Seu e-mail",
  "btn": "Quero receber",
  "sending": "Enviando…",
  "ok": "Obrigado! Confira sua caixa de entrada para confirmar a inscrição.",
  "err": "Desculpe, não foi possível concluir a inscrição. Você pode se inscrever na página da newsletter:",
  "link": "Abrir a página da newsletter",
  "consent": "Enviamos apenas a newsletter semanal de Nintendo, e você pode cancelar quando quiser.",
  "close": "Fechar a oferta da newsletter"
 },
 "ja": {
  "k": "無料の週刊ニュースレター",
  "t": "Switch 2 Sundayを受け取る",
  "d": "Rayが毎週日曜日にまとめる、その週のうれしいNintendoニュース。新作ゲーム、Switch 2のヒント、Nintendo Directの振り返りをお届けします。",
  "email": "メールアドレス",
  "btn": "登録する",
  "sending": "送信中…",
  "ok": "ありがとうございます！受信トレイを確認して、登録を完了してください。",
  "err": "申し訳ありません、登録できませんでした。ニュースレターのページから登録できます：",
  "link": "ニュースレターのページを開く",
  "consent": "お送りするのは週1回のNintendoニュースレターだけで、いつでも配信を止められます。",
  "close": "ニュースレターのお知らせを閉じる"
 }
}
NEWSLETTER_ENDPOINT = FIT   # the popup form posts to follow.it (see assets/site.js)
NEWSLETTER_PAGE = BASE + "/newsletter/#subscribe"
TODAY = datetime.now(timezone.utc)
ASSET_V = "2026122202"
ACCOUNTS = [
 ("X", "https://x.com/RRendalsvik"), ("TikTok", "https://www.tiktok.com/@fenris1332"),
 ("YouTube", "https://www.youtube.com/@battlebrothers9934"), ("YouTube Kids", "https://www.youtube.com/@RRPlaysKids"),
 ("Instagram", "https://www.instagram.com/rrendalsvik.plays"), ("Threads", "https://www.threads.com/@rrendalsvik.plays"),
 ("Facebook", "https://www.facebook.com/profile.php?id=61597705705423"), ("Pinterest", "https://www.pinterest.com/raymondrendalsvik"),
 ("Reddit", "https://www.reddit.com/user/RRendalsvik"), ("Twitch", "https://www.twitch.tv/rrendalsvik"), ("Kick", "https://kick.com/rrendalsvik"),
 ("Bluesky", "https://bsky.app/profile/rrendalsvik.bsky.social"), ("Mastodon", "https://mastodon.social/@rrendalsvik"),
 ("Discord", "https://discord.gg/n2mPDVCrST"),
]
BLOGS = [("Blogger", "https://battlebrothersstreams.blogspot.com/"), ("WordPress", "https://rrplaysguides.wordpress.com"),
 ("Tumblr", "https://www.tumblr.com/rrendalsvik"), ("Hashnode", "https://rrplays.hashnode.dev")]
SAMEAS = [u for _, u in ACCOUNTS] + [u for _, u in BLOGS]
FRPOOL = {"pokemon": ["pokemon", "switch2"], "mario": ["mario", "switch2"], "donkey-kong": ["donkey-kong", "switch2"], "kirby": ["kirby", "switch2"],
          "mega-man": ["retro", "switch2"], "castlevania": ["retro", "switch2"], "metroid": ["retro", "switch2"]}
NEWSPOOL = {"pokemon": "pokemon", "kirby": "kirby", "metroid": "retro", "zelda-series": "zelda", "switch-2-hardware": "switch2", "nintendo-direct": "switch2",
            "release-calendar": "switch2", "retro-nso": "retro", "eshop-deals": "switch2", "family-gaming": "family", "kid-friendly": "family", "game-music": "music"}
NEWS_ABOUT = {
 "pokemon": "new Pokémon games, Pokémon Legends: Z-A, Pokopia and events", "kirby": "Kirby games, Kirby Air Riders and Dream Land updates",
 "metroid": "Samus Aran, Metroid Prime 4 and classic Metroid", "zelda-series": "The Legend of Zelda games, Hyrule and Link's adventures",
 "switch-2-hardware": "Nintendo Switch 2 console features, Joy-Con 2 and GameChat", "nintendo-direct": "Nintendo Direct showcases and announcements",
 "release-calendar": "upcoming Nintendo Switch 2 and Switch release dates", "retro-nso": "Nintendo Switch Online classics and GameCube games",
 "eshop-deals": "Nintendo eShop sales and great-value picks", "family-gaming": "family-friendly Nintendo games to play together",
 "kid-friendly": "all-ages Nintendo games for kids", "game-music": "Nintendo game music, soundtracks and Nintendo Music",
}
SEEN_IMG = {}   # page url -> list of image dicts (for the image sitemap)
REGISTRY = []   # search index entries
PAGES = {}      # section -> list of (url, lastmod, images)

def _media():
    p = os.path.join(HERE, "media", "media.json")
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return {"pools": {}}
MEDIA = _media()

# ---------------- i18n (localized pages; source data lives in i18n/*.json) ----------------
def _i18n():
    out = {}
    for p in sorted(glob.glob(os.path.join(HERE, "i18n", "*.json"))):
        out[os.path.splitext(os.path.basename(p))[0]] = json.load(open(p, encoding="utf-8"))
    return out
I18N = _i18n()
EN = I18N.get("en", {})
LANGS = [l for l in ("de", "pl", "ru", "es", "es-MX", "fr", "it", "pt-BR", "nl", "nb", "af", "ja", "zh-Hans") if l in I18N]
# Geo-to-SEO: extra hreflang codes that point at the same localized URL (regional / legacy codes searchers use)
HREF_ALIASES = {"es-MX": ["es-419", "es-US"], "pt-BR": ["pt"], "nb": ["no", "nn"], "zh-Hans": ["zh-CN", "zh-SG"]}
LANG_BADGE = {"es-MX": "MX", "pt-BR": "PT", "zh-Hans": "中文", "nb": "NO"}
for _l in LANGS:
    if I18N[_l].get("nl_ui"): NL_UI.setdefault(_l, I18N[_l]["nl_ui"])
def LF(lang, fr):
    """Localized series name (e.g. 宝可梦 for Chinese); falls back to the English brand name."""
    return (I18N.get(lang, {}).get("franchises", {}).get(fr, {}).get("name") if lang != "en" else None) or FR[fr]["name"]
TOP = EN.get("top", {})
LANG_NAMES = dict([("en", "English")] + [(l, I18N[l]["name"]) for l in LANGS])
OG_LOCALE = dict([("en", "en_US")] + [(l, I18N[l]["locale"]) for l in LANGS])

def _loc_paths():
    ps = ["/", "/news/", "/newsletter/"]
    for fr in FR:
        ps.append(f"/{fr}/")
        for sl in TOP.get(fr, []):
            if all(sl in I18N[l].get("games", {}) for l in LANGS): ps.append(f"/{fr}/{sl}/")
    return ps
LOC_PATHS = set(_loc_paths()) if LANGS else set()

def lurl(lang, path): return BASE + ("" if lang == "en" else "/" + lang) + path

def alternates(path):
    if path not in LOC_PATHS: return [("en", lurl("en", path))]
    return [("en", lurl("en", path))] + [(l, lurl(l, path)) for l in LANGS]

def hreflang_codes(alts):
    """(code, url) pairs for hreflang tags: every real language plus its regional aliases, then x-default (English)."""
    out = []
    for l, h in alts:
        out.append((l, h)); out += [(a, h) for a in HREF_ALIASES.get(l, [])]
    return out + [("x-default", alts[0][1])]

def split_lang(u):
    """Absolute URL -> (lang, language-neutral path)."""
    rest = u[len(BASE):] if u.startswith(BASE) else u
    for l in LANGS:
        if rest.startswith("/" + l + "/"): return l, rest[len(l) + 1:]
    return "en", rest or "/"

UIEN = dict(home="Home", series="Series", news="News", newsletter="Newsletter", search="Search", search_label="Search the site", skip="Skip to content",
    follow_short="Follow Ray", follow_title="Follow Ray on X", follow_btn="Follow @RRendalsvik", follow_on="on X", by="By", updated="Updated", min_read="min read",
    share="Share", copy="Copy link", more="More…", lang_label="Language", sources="Sources", quick="Quick answers", key_games="Key {f} games at a glance",
    col_game="Game", col_year="Year", col_platform="Platform", col_genre="Genre",
    footer_about="Friendly, all-ages Nintendo guides, game facts and happy news, made by Ray. Unofficial fan site, not affiliated with Nintendo or its partners. Game names and artwork belong to their owners.",
    footer_series="Series sites", footer_find="Find Ray everywhere", footer_blogs="Blogs", ray_on_x="Ray on X", all_feeds="All feeds (OPML)", sitemap="Sitemap")

def ui(lang):
    d = dict(UIEN)
    if lang != "en": d.update(I18N.get(lang, {}).get("ui", {}))
    return d

class _D(dict):
    def __missing__(self, k): return ""
def _fmt(_s, **kw): return (_s or "").format_map(_D(kw))

def L_genre(L, g):
    gs = L.get("genres", {})
    return gs.get(g or "") or gs.get("_", [g or "", g or ""])

def L_plat(L, p):
    p = p or ""
    for a, b in L.get("platforms", []): p = p.replace(a, b)
    return p

def nice_date(lang):
    return TODAY.strftime("%Y年%m月%d日") if lang in ("ja", "zh-Hans") else (TODAY.strftime("%d %b %Y") if lang == "en" else TODAY.strftime("%d.%m.%Y"))

def byline(lang, src, rt=True):
    u = ui(lang)
    return (f'<p class="byline"><span>{E(u["by"])} <a href="{gox(src)}" rel="noopener">Ray</a></span><span>{E(u["updated"])} <time datetime="{TODAY.strftime("%Y-%m-%d")}">{nice_date(lang)}</time></span>'
            + (f'<span>{{RT}} {E(u["min_read"])}</span>' if rt else "") + "</p>")

def news_dup(fr):
    fe = FR[fr]["feeds"]
    return fe[0] if len(fe) == 1 and fe[0] in NEWS else None

def news_url(fr):
    d = news_dup(fr)
    return f"{P}/news/{d}/" if d else f"{P}/{fr}/news/"

def _exists(rel): return os.path.exists(os.path.join(HERE, rel))

def pic(i, sizes, attrs, alt=None):
    """Responsive image: AVIF + WebP sources with a 640w variant when the files exist."""
    src = i["src"]; a = E(i["alt"] if alt is None else alt)
    wh = f'width="{i["w"]}" height="{i["h"]}"'
    rel = src[len(P) + 1:] if src.startswith(P + "/") else ""
    if not rel.endswith(".webp"):
        return f'<img src="{E(src)}" alt="{a}" {wh} {attrs}>'
    stem = rel[:-5]
    ss = f' srcset="{P}/{stem}-640.webp 640w, {E(src)} {i["w"]}w" sizes="{sizes}"' if _exists(stem + "-640.webp") else ""
    img = f'<img src="{E(src)}"{ss} alt="{a}" {wh} {attrs}>'
    if _exists(stem + ".avif"):
        av = f"{P}/{stem}.avif"
        avs = f"{P}/{stem}-640.avif 640w, {av} {i['w']}w" if _exists(stem + "-640.avif") else av
        return f'<picture><source type="image/avif" srcset="{avs}" sizes="{sizes}">{img}</picture>'
    return img

def h8(s): return int(hashlib.md5(s.encode("utf-8")).hexdigest()[:8], 16)

def card(rel, alt, cap=None):
    if not os.path.exists(os.path.join(HERE, rel)): return None
    return dict(src=f"{P}/{rel}", abs=f"{BASE}/{rel}", alt=alt, w=1200, h=630, cap=cap or alt)

def pool_pick(keys, seed, n, used=()):
    out = []; seen = set(used)
    for key in keys:
        lst = MEDIA.get("pools", {}).get(key, [])
        if not lst: continue
        start = h8(seed + key) % len(lst)
        for i in range(len(lst)):
            x = lst[(start + i * 7) % len(lst)] if len(lst) % 7 else lst[(start + i) % len(lst)]
            if x["f"] in seen: continue
            seen.add(x["f"])
            out.append(dict(src=f"{P}/{x['f']}", abs=f"{BASE}/{x['f']}", alt=x["alt"], w=x["w"], h=x["h"], cap=x["alt"].replace(" (official Nintendo artwork)", "") + " · © Nintendo"))
            if len(out) >= n: return out
            break
    # second pass if still short
    for key in keys:
        for x in MEDIA.get("pools", {}).get(key, []):
            if len(out) >= n: return out
            if x["f"] in seen: continue
            seen.add(x["f"])
            out.append(dict(src=f"{P}/{x['f']}", abs=f"{BASE}/{x['f']}", alt=x["alt"], w=x["w"], h=x["h"], cap=x["alt"].replace(" (official Nintendo artwork)", "") + " · © Nintendo"))
    return out

def gallery(imgs, label):
    imgs = [i for i in imgs if i]
    seen = set(); uniq = []
    for i in imgs:
        if i["src"] in seen: continue
        seen.add(i["src"]); uniq.append(i)
    if not uniq: return ""
    sl = []
    for n, i in enumerate(uniq):
        load = 'loading="eager" fetchpriority="high"' if n == 0 else 'loading="lazy"'
        sl.append(f'<figure class="g-slide">' + pic(i, "(max-width:720px) 94vw, 760px", f'{load} decoding="async"') + f'<figcaption>{E(i["cap"])}</figcaption></figure>')
    nav = f'<div class="g-nav"><span class="g-count" aria-live="polite">1 / {len(uniq)}</span><button class="g-btn g-prev" type="button" aria-label="Previous image">‹</button><button class="g-btn g-next" type="button" aria-label="Next image">›</button></div>' if len(uniq) > 1 else ""
    return f'<section class="gallery" aria-label="{E(label)}"><div class="g-track" tabindex="0" role="group" aria-label="{E(label)}, use arrow keys">' + "".join(sl) + "</div>" + nav + "</section>"

def blurb(tag, variants, cls="blurb", extra=""):
    vs = []
    for v in variants:
        v = re.sub(r"\s+", " ", (v or "")).strip()
        if v and v not in vs: vs.append(v)
    if not vs: return ""
    alt = f" data-alt='{E(json.dumps(vs[1:4], ensure_ascii=False), quote=True)}'" if len(vs) > 1 else ""
    return f'<{tag} class="{cls}"{alt}{extra}>{E(vs[0])}</{tag}>'

def tile(href, title, kicker, variants, n="", fr=None, big=False, img=None):
    attrs = f' data-fr="{fr}"' if fr else ""
    style = f' style="--fa:{FR[fr]["accent"]}"' if fr in FR else ""
    cls = "tile sel" + (" big" if big else "") + (" has-img" if img else "")
    inner = (f'<span class="k">{E(kicker)}</span>' if kicker else "") + f"<b>{E(title)}</b>" + blurb("span", variants) + (f'<span class="n">{E(n)}</span>' if n else "")
    if img:
        inner = pic(dict(img, w=1200, h=630), "(max-width:720px) 94vw, 400px", 'loading="lazy" decoding="async"', alt="") + f'<span class="tb">{inner}</span>'
    return f'<a class="{cls}" href="{E(href)}"{attrs}{style}>{inner}</a>'

def follow_box(lines, lang="en"):
    u = ui(lang)
    return (f'<aside class="follow reveal" aria-label="{E(u["follow_title"])}"><p><strong>{E(u["follow_title"])}</strong>'
            + blurb("span", lines, cls="blurb") + f'</p><a class="cta" href="{FOLLOW}" rel="noopener" target="_blank">{E(u["follow_btn"])} <span>{E(u["follow_on"])}</span> →</a></aside>')

def share_row(url, text, lang="en"):
    lu = ui(lang)
    from urllib.parse import quote
    u = quote(url, safe=""); t = quote(text, safe="")
    return (f'<div class="share" aria-label="{E(lu["share"])}"><span class="lbl">{E(lu["share"])}</span>'
            f'<a class="chip sel" href="https://x.com/intent/post?text={t}&amp;url={u}&amp;via=RRendalsvik" target="_blank" rel="noopener">X</a>'
            f'<a class="chip sel" href="https://bsky.app/intent/compose?text={t}%20{u}" target="_blank" rel="noopener">Bluesky</a>'
            f'<a class="chip sel" href="https://www.reddit.com/submit?url={u}&amp;title={t}" target="_blank" rel="noopener">Reddit</a>'
            f'<a class="chip sel" href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener">Facebook</a>'
            f'<button class="chip sel" type="button" data-share="copy">{E(lu["copy"])}</button><button class="chip sel" type="button" data-share="native">{E(lu["more"])}</button></div>')

def crumbs_html(crumbs):
    li = []
    for i, (name, url) in enumerate(crumbs):
        if i == len(crumbs) - 1: li.append(f'<li aria-current="page">{E(name)}</li>')
        else: li.append(f'<li><a href="{E(url)}">{E(name)}</a></li>')
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol>' + "".join(li) + "</ol></nav>"

def ld_base(crumbs):
    person = {"@type": "Person", "@id": f"{BASE}/#ray", "name": "Ray", "alternateName": "RRendalsvik", "url": "https://x.com/RRendalsvik",
              "description": "Nintendo streamer and creator of the RR Plays fan network.", "sameAs": SAMEAS}
    org = {
        "@type": ["NewsMediaOrganization", "Organization"],
        "@id": f"{BASE}/#org",
        "name": "RR Plays Network",
        "url": BASE + "/",
        "logo": {"@type": "ImageObject", "url": f"{BASE}/media/cards/home.jpg", "width": 1200, "height": 630},
        "founder": {"@id": f"{BASE}/#ray"},
        "description": "Unofficial, all-ages Nintendo fan network: proof-first Switch 2 news, guides and video briefings. Not affiliated with Nintendo.",
        "publishingPrinciples": f"{BASE}/support/",
        "correctionsPolicy": f"{BASE}/support/",
        "actionableFeedbackPolicy": f"{BASE}/support/",
        "sameAs": SAMEAS,
    }
    site = {"@type": "WebSite", "@id": f"{BASE}/#website", "url": f"{BASE}/", "name": "RR Plays Network", "alternateName": "RR Plays", "inLanguage": ["en"] + LANGS,
            "description": "All-ages Nintendo fan guides, game facts and friendly news by Ray.", "publisher": {"@id": f"{BASE}/#org"},
            "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": f"{BASE}/search.json?q={{search_term_string}}"}, "query-input": "required name=search_term_string"}}
    bc = {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": (u if u.startswith("http") else BASE + u[len(P):])} for i, (n, u) in enumerate(crumbs)]}
    return [site, org, person, bc]

def ld_script(graph):
    s = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script type="application/ld+json">{s}</script>'

ICON_SUN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
ICON_SND = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M11 5 6 9H2v6h4l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14"/></svg>'
ICON_SRCH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'

BOOT = ("(function(){var h=document.documentElement;try{var t=localStorage.getItem('rr-theme');"
        "if(!t)t='dark';h.dataset.theme=t}catch(e){h.dataset.theme='dark'}"
        "h.classList.add('js')})();")

# Geo + language landing: on an English page, send first-time human visitors to their own language version
# (browser language first, then the time-zone region as the location signal). Crawlers, a remembered manual
# choice (rr-lang) and in-site navigation are never redirected. Source: tools/geo_redirect.js
GEO = open(os.path.join(HERE, "tools", "geo_redirect.js"), encoding="utf-8").read().strip()


def _next_direct():
    """Earliest official Nintendo Direct in data/next-direct.json that has not finished."""
    from datetime import timedelta
    try:
        data = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "next-direct.json"), encoding="utf-8"))
    except Exception:
        return None
    now = datetime.now(timezone.utc)
    best = None
    for d in data.get("directs", []):
        start = datetime.fromisoformat(d["start"])
        if start + timedelta(hours=d.get("duration_hours", 1)) > now and (best is None or start < best[0]):
            best = (start, d)
    return best[1] if best else None


def _next_direct_text():
    from datetime import timedelta, timezone as _tz
    d = _next_direct()
    if not d:
        return "Next Nintendo Direct: date to be announced by Nintendo"
    start = datetime.fromisoformat(d["start"]).astimezone(_tz(timedelta(hours=1)))
    return f"{html.escape(d['title'], quote=False)} · {start.strftime('%b')} {start.day}, {start.strftime('%H:%M')} CET"


def _next_direct_start():
    d = _next_direct()
    return d["start"] if d else ""


def page(title, desc, canonical, body, crumbs, og_img=None, kind="website", graph=None, section="", feed=None, feed_title=None, article=False, subnav="", images=None, lastmod=None, index=True, lang="en"):
    u = ui(lang)
    og = og_img or card("media/cards/home.webp", "RR Plays Network by Ray")
    path = canonical[len(BASE):] if canonical.startswith(BASE) else "/"
    if lang != "en" and path.startswith(f"/{lang}/"): path = path[len(lang) + 1:]
    alts = alternates(path) if index else [(lang, canonical)]
    hreflang = "".join(f'<link rel="alternate" hreflang="{l}" href="{h}">' for l, h in hreflang_codes(alts))
    ogalt = "".join(f'<meta property="og:locale:alternate" content="{OG_LOCALE[l]}">' for l, _ in alts if l != lang)
    webpage = {"@type": "WebPage", "@id": canonical + "#webpage", "url": canonical, "name": title, "description": desc, "inLanguage": lang,
               "isPartOf": {"@id": f"{BASE}/#website"}, "dateModified": lastmod or TODAY.isoformat()}
    graph = ld_base(crumbs) + [webpage] + (graph or [])
    root = f"{P}/" if lang == "en" else f"{P}/{lang}/"
    if lang == "en":
        nav_items = [(u["home"], root, "home"), (u["news"], root + "news/", "news"), ("Videos", f"{P}/videos/", "videos"), ("Guides", f"{P}/guides/", "guides"), ("Releases", f"{P}/releases/", "releases"), ("Deals", f"{P}/deals/", "deals"), ("Gear", f"{P}/gear/", "gear"), ("Shop", f"{P}/shop/", "shop"), ("Quiz", f"{P}/quiz/", "quiz")]
    else:
        nav_items = [(u["home"], root, "home"), (u["series"], root + "#series", "series"), (u["news"], root + "news/", "news"), (u["newsletter"], root + "newsletter/", "newsletter")]
    nav = "".join(f'<a href="{u2}"' + (' class="rr-shop-btn-glow"' if k == "shop" else "") + (' aria-current="page"' if section == k else "") + f">{E(n)}</a>" for n, u2, k in nav_items)
    feedlink = f'<link rel="alternate" type="application/rss+xml" title="{E(feed_title or title)}" href="{feed}">' if feed else ""
    robots = "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1" if index else "noindex,follow"
    og_abs = og["abs"]
    if og_abs.endswith("/media/cards/home.webp"):
        og_abs = og_abs[:-5] + ".jpg"
    og_type = "image/jpeg" if og_abs.endswith(".jpg") else "image/webp"
    hero_preload = ""
    event_bar = (f'<div class="ea-event-bar" role="region" aria-label="Upcoming Nintendo Direct"><div class="wrap">'
                 f'<span class="ea-event-pill">Next Direct</span>'
                 f'<span>{_next_direct_text()}</span>'
                 f'<span data-ea-countdown="{_next_direct_start()}"></span>'
                 f'<a href="{P}/videos/">Watch Briefing &rarr;</a>'
                 f'</div></div>') if lang == "en" else ""
    accounts = "".join(f'<li><a href="{u2}" rel="me noopener" target="_blank">{E(n)}</a></li>' for n, u2 in ACCOUNTS)
    blogs = "".join(f'<li><a href="{u2}" rel="noopener" target="_blank">{E(n)}</a></li>' for n, u2 in BLOGS)
    if lang == "en":
        series = "".join(f'<li><a href="{P}/{fr}/">{E(m["site"])}</a></li>' for fr, m in FR.items())
    else:
        series = "".join(f'<li><a href="{P}/{lang}/{fr}/">{E(_fmt(I18N[lang]["tpl"]["site"], f=m["name"]))}</a></li>' for fr, m in FR.items())
    langlinks = " · ".join(f'<a href="{P}/{"" if l == "en" else l + "/"}" hreflang="{l}" lang="{l}" data-lang-pick>{E(n)}</a>' for l, n in LANG_NAMES.items())
    langsw = ""
    if len(alts) > 1:
        items = "".join(f'<a href="{E(rel_url(h))}" hreflang="{l}" lang="{l}"' + (' aria-current="true"' if l == lang else "") + f" data-lang-pick>{E(LANG_NAMES[l])}</a>" for l, h in alts)
        langsw = f'<details class="langsw"><summary class="ibtn"><span aria-hidden="true">{LANG_BADGE.get(lang, lang[:2].upper())}</span><span class="vh">{E(u["lang_label"])}: {E(LANG_NAMES[lang])}</span></summary><div class="langmenu">{items}</div></details>'
    cfg = json.dumps({"nlEndpoint": NEWSLETTER_ENDPOINT, "nlPage": NEWSLETTER_PAGE, "nlFeed": f"{P}/newsletter/feed.xml", "lang": lang, "nl": NL_UI.get(lang, NL_UI["en"])})
    if images is not None: SEEN_IMG[canonical] = images
    return f"""<!doctype html>
<html lang="{lang}" data-root="{P}" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<script>{BOOT}</script>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canonical}">
{hreflang}
<script>{GEO}</script>
<meta name="robots" content="{robots}">
<meta name="author" content="Ray">
<meta name="theme-color" content="#120a0c">
<meta name="color-scheme" content="dark light">
<meta property="og:site_name" content="RR Plays Network"><meta property="og:locale" content="{OG_LOCALE.get(lang, 'en_US')}">{ogalt}
<meta property="og:type" content="{kind}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_abs}"><meta property="og:image:secure_url" content="{og_abs}"><meta property="og:image:type" content="{og_type}"><meta property="og:image:width" content="{og['w']}"><meta property="og:image:height" content="{og['h']}"><meta property="og:image:alt" content="{E(og['alt'])}">
<meta property="article:publisher" content="https://www.facebook.com/profile.php?id=61597705705423">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@RRendalsvik"><meta name="twitter:creator" content="@RRendalsvik">
<meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{og_abs}"><meta name="twitter:image:alt" content="{E(og['alt'])}">
{f'<meta property="article:author" content="https://x.com/RRendalsvik"><meta property="article:modified_time" content="{lastmod or TODAY.isoformat()}">' if kind == "article" else ""}
<link rel="preconnect" href="https://i.ytimg.com" crossorigin>
<link rel="preconnect" href="https://www.youtube-nocookie.com">
<link rel="dns-prefetch" href="https://gc.zgo.at">
<link rel="preload" href="{P}/assets/fonts/anton.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{P}/assets/fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
{hero_preload}
<link rel="stylesheet" href="{P}/assets/site.css?v={ASSET_V}">
<link rel="icon" href="{P}/assets/icon.svg" type="image/svg+xml">
<link rel="me" href="https://x.com/RRendalsvik"><link rel="me" href="https://mastodon.social/@rrendalsvik">
{feedlink}
<script>window.RR={cfg}</script>
<script src="{P}/assets/site.js?v={ASSET_V}" defer></script>
<script src="{P}/assets/shop-2027.js?v={ASSET_V}" defer></script>
{ld_script(graph)}
</head>
<body>
<a class="skip" href="#main">{E(u["skip"])}</a>
{'<div class="progress" aria-hidden="true"><span></span></div>' if article else ''}
{event_bar}
<header class="top"><div class="wrap">
<a class="brand" href="{root}" aria-label="RR Plays Network"><span class="brand-mark" aria-hidden="true">RR</span><span class="bt">RR Plays</span></a>
<nav class="mainnav" aria-label="Main">{nav}</nav>
<div class="tools">
<button class="ibtn sbtn" type="button" data-search aria-label="{E(u['search_label'])}">{ICON_SRCH}<span class="t">{E(u['search'])}</span><span class="kbd" data-k>Ctrl K</span></button>
{langsw}
<button class="ibtn" type="button" data-theme-toggle aria-label="Switch day or night mode">{ICON_SUN}</button>
<button class="ibtn" type="button" data-sfx-toggle aria-pressed="false" aria-label="Turn select sound on">{ICON_SND}</button>
<a class="pill" href="{FOLLOW}" rel="noopener" target="_blank" aria-label="𝕏 {E(u['follow_short'])} (X)">𝕏 <span class="t">{E(u['follow_short'])}</span></a>
</div></div></header>
<main id="main" class="wrap">
{crumbs_html(crumbs) if len(crumbs) > 1 else ''}
{subnav}
{body}
</main>
<footer class="foot">
<div class="ea-foot-disclaimer"><div class="wrap"><p><strong>Unofficial Nintendo Fan Site:</strong> {E(u["footer_about"]) if lang != "en" else "RR Plays is an independent, all-ages Nintendo Switch 2 news, video, and guide hub run by Ray. Not affiliated with, endorsed by, or sponsored by Nintendo Co., Ltd. or its partners. All game titles, trademarks, and official artwork belong to their respective owners."}</p></div></div>
<div class="wrap">
<div class="cols">
<div><h3>RR Plays Network</h3><p><a href="{gox('gh-footer')}" rel="noopener">{E(u["ray_on_x"])}</a> · <a href="{P}/gear/">Switch 2 Gear Hub</a> · <a href="{P}/toolkit/">Switch 2 Toolkit</a> · <a href="{P}/quiz/">Playstyle Quiz</a> · <a href="{P}/support/">Support &amp; Disclosures</a> · <a href="{P}/opml.xml">{E(u["all_feeds"])}</a> · <a href="{P}/sitemap.xml">{E(u["sitemap"])}</a></p><p class="langs">{langlinks}</p></div>
<div><h3>{E(u["footer_series"])}</h3><ul>{series}</ul></div>
<div><h3>{E(u["footer_find"])}</h3><nav aria-label="Ray on social"><ul>{accounts}</ul></nav></div>
<div><h3>{E(u["footer_blogs"])}</h3><ul>{blogs}</ul></div>
</div></div></footer>
<button class="totop" type="button" aria-label="↑ Top">↑</button>
</body></html>"""


# ---------------- helpers for text ----------------
def clip(s, n=155):
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) <= n: return s
    return s[:n].rsplit(" ", 1)[0].rstrip(",;:·-") + "…"

def read_time(html_text):
    words = len(re.sub(r"<[^>]+>", " ", html_text).split())
    return max(1, round(words / 220))

def rel_url(abs_url): return P + abs_url[len(BASE):]

def reg(t, u, s, k="", p=0): REGISTRY.append(dict(t=t, u=rel_url(u) if u.startswith(BASE) else u, s=s, k=k, p=p))

def addpage(section, url, images, lastmod=None):
    PAGES.setdefault(section, []).append((url, (lastmod or TODAY).strftime("%Y-%m-%d"), images or []))

def follow_lines(topic):
    return [f"Live Nintendo streams, {topic} tips and happy news, straight from Ray.",
            f"Ray streams Nintendo Switch 2 games live. Say hi and talk {topic}!",
            f"Daily {topic} fun, polls and stream alerts on Ray's X.",
            f"Join the friendly RR Plays crew for {topic} chats and live play."]

def game_tile(x, fr, kicker=None):
    y = year(x); t = x["title"]; s = x["subseries"]
    v1 = " ".join(p for p in [y, x["platforms_original"], (x["genre"] or "").lower() or "game", ("by " + x["developer"]) if x["developer"] else ""] if p)
    return tile(f"{P}/{fr}/{x['slug']}/", t, kicker if kicker is not None else s, [v1, f"A {s} favourite" + (f" from {y}" if y else ""), f"Fun facts and release dates for {t}", f"Where to play {t} today"], fr=fr)

# ---------------- franchise sub-sites ----------------
def game_page(fr, meta, r, groups, idx):
    t = r["title"]; f = meta["name"]; y = year(r); s = r["subseries"]
    p = r["platforms_original"] or "its original platform"; g = (r["genre"] or "Nintendo").lower(); d = r["developer"] or "its developer"; pub = r["publisher"] or d
    yy = y or "its debut year"
    base = f"{BASE}/{fr}/"; canon = f"{base}{r['slug']}/"
    v1 = (f"{t} is a {y + ' ' if y else ''}{g} game for {p}, made by {d}" + (f" and published by {pub}" if pub != d else "") +
          f". Explore {f} facts, release dates and how to play {t} on Nintendo Switch and Switch 2 today.")
    alts = [INTROS[(idx + k) % len(INTROS)].format(t=t, g=g, d=d, pub=pub, y=yy, p=p, s=s, f=f) for k in (1, 2, 3)]
    alts[1] += " It is a lovely pick for players of every age, whether it is your first try or a happy return."
    alts[2] += f" Ray's notes below cover the fun details and where to play {t} today."
    facts = []
    for k in ("fun_fact_1", "fun_fact_2", "fun_fact_3"):
        v = (r[k] or "").strip()
        if v and v not in facts and not NEG.search(v): facts.append(v)
    rows = [("Franchise", f), ("Series", s), ("Original platform", r["platforms_original"]), ("Japan", r["release_year_jp"]), ("North America", r["release_year_na"]),
            ("Europe", r["release_year_eu"]), ("Developer", r["developer"]), ("Publisher", r["publisher"]), ("Genre", r["genre"])]
    tbl = "".join(f"<tr><th scope='row'>{E(a)}</th><td>{E(b)}</td></tr>" for a, b in rows if (b or "").strip())
    sw = (r["switch_availability"] or "").strip()
    srcs = clean_sources(r["wikipedia_url"], r["fun_fact_1_sources"], r["fun_fact_2_sources"], r["fun_fact_3_sources"])
    c1 = card(f"media/cards/{fr}/{r['slug']}-1.webp", f"Title card for {t}: {f}, {s}" + (f", {y}" if y else "") + f", {r['platforms_original']}", f"{t} · RR Plays title card")
    c2 = card(f"media/cards/{fr}/{r['slug']}-2.webp", (f"Fun fact card about {t}: " + facts[0]) if facts else f"At-a-glance card for {t}", f"{'Did you know?' if facts else 'At a glance'} · {t}")
    ph = pool_pick(FRPOOL[fr], r["slug"], 1)
    imgs = [i for i in [c1, c2] + ph if i]
    sibs = [x for x in groups[s] if x["slug"] != r["slug"]]
    order = groups[s]; pos = [x["slug"] for x in order].index(r["slug"])
    prv = order[pos - 1] if pos > 0 else None; nxt = order[pos + 1] if pos + 1 < len(order) else None
    others = [x for ss, lst in groups.items() if ss != s for x in lst]
    rel = []
    if others:
        st = h8(r["slug"]) % len(others)
        for k in range(len(others)):
            x = others[(st + k * 11) % len(others)]
            if x not in rel: rel.append(x)
            if len(rel) >= 3: break
    faq = game_qa_en(r, f)
    parts = [f"<h1>{E(t)}</h1>",
             '<p class="byline"><span>By <a href="' + gox(f"gh-{fr}-byline") + '" rel="noopener">Ray</a></span><span>Updated <time datetime="' + TODAY.strftime("%Y-%m-%d") + '">' + TODAY.strftime("%d %b %Y") + "</time></span><span>{RT} min read</span></p>",
             blurb("p", [v1] + alts, cls="lead blurb"),
             gallery(imgs, f"{t} pictures"),
             qa_html(faq[:1]),
             f"<section class='reveal'><h2>{E(t)} at a glance</h2><table class='glance'>{tbl}</table></section>"]
    if facts:
        parts.append(f"<section class='reveal'><h2>{FACT_HEADS[idx % len(FACT_HEADS)]}</h2><ul class='facts'>" + "".join(f"<li>{E(x)}</li>" for x in facts) + "</ul></section>")
    parts.append(follow_box(follow_lines(f)))
    parts.append(qa_html(faq[1:]))
    parts.append(share_row(canon, f"{t}: facts, release dates and where to play"))
    if sibs:
        parts.append(f"<section class='reveal'><h2>More from {E(s)}</h2><div class='grid'>" + "".join(game_tile(x, fr) for x in sibs[:8]) + "</div></section>")
    if rel:
        parts.append(f"<section class='reveal'><h2>You might also like</h2><div class='grid'>" + "".join(game_tile(x, fr) for x in rel) + "</div></section>")
    pn = ""
    if prv: pn += f"<a class='sel prev' href='{P}/{fr}/{prv['slug']}/'><small>← Previous in {E(s)}</small>{E(prv['title'])}</a>"
    else: pn += "<span></span>"
    if nxt: pn += f"<a class='sel next' href='{P}/{fr}/{nxt['slug']}/'><small>Next in {E(s)} →</small>{E(nxt['title'])}</a>"
    parts.append(f"<nav class='pn' aria-label='Series navigation'>{pn}</nav>")
    parts.append(f"<section class='reveal'><h2>Keep exploring</h2><p>Playing {E(t)} live? Follow Ray on <a href='{FOLLOW_PROFILE}' rel='noopener'>X @RRendalsvik</a> for streams, polls and clips. See every game in <a href='{P}/{fr}/{slugify(s)}/'>{E(s)}</a> or the whole <a href='{P}/{fr}/'>{E(meta['site'])}</a> guide" + (f", and catch the latest <a href='{news_url(fr)}'>{E(f)} news</a>." if meta["feeds"] else ".") + "</p></section>")
    if srcs:
        parts.append("<section class='sources'><h2>Sources</h2><ul>" + "".join(f"<li><a href='{E(u)}' rel='nofollow noopener'>{E(re.sub(r'^https?://(www\\.)?','',u).split('/')[0])}</a></li>" for u in srcs[:6]) + "</ul></section>")
    body = "\n".join(parts)
    body = body.replace("{RT}", str(read_time(body)))
    title = f"{t}" + (f" ({y})" if y else "") + f" · {f} Game Facts, Release Dates & Switch Guide | RR Plays"
    desc = clip(v1)
    crumbs = [("Home", f"{P}/"), (meta["site"], f"{P}/{fr}/"), (s, f"{P}/{fr}/{slugify(s)}/"), (t, f"{P}/{fr}/{r['slug']}/")]
    vg = {"@type": "VideoGame", "@id": canon + "#game", "name": t, "url": canon, "description": v1, "genre": r["genre"] or None,
          "gamePlatform": [x.strip() for x in re.split(r"[,/;]", r["platforms_original"]) if x.strip()] or None,
          "author": {"@type": "Organization", "name": d} if r["developer"] else None, "publisher": {"@type": "Organization", "name": pub} if r["publisher"] else None,
          "datePublished": y or None, "image": [i["abs"] for i in imgs] or None, "isPartOf": {"@type": "VideoGameSeries", "name": f}, "sameAs": r["wikipedia_url"] or None}
    vg = {k: v for k, v in vg.items() if v}
    art = {"@type": "Article", "headline": f"{t}: facts, release dates and where to play", "about": {"@id": canon + "#game"}, "author": {"@id": f"{BASE}/#ray"},
           "publisher": {"@id": f"{BASE}/#org"}, "dateModified": TODAY.isoformat(), "mainEntityOfPage": canon, "image": [i["abs"] for i in imgs], "inLanguage": "en"}
    fq = faq_ld(faq)
    html_out = page(title, desc, canon, body, crumbs, og_img=c1, kind="article", graph=[vg, art, fq], section="series", feed=f"{P}/{fr}/feed.xml", feed_title=meta["site"], article=True, images=imgs)
    reg(t, canon, f"{f} · {s}" + (f" · {y}" if y else ""), r["platforms_original"])
    addpage(fr, canon, imgs)
    return html_out, v1, imgs

def build_franchise(fr, manifest):
    meta = FR[fr]; rows = load(fr); f = meta["name"]
    root = os.path.join(OUT, fr); base = f"{BASE}/{fr}/"
    groups = {}
    for r in rows: groups.setdefault(r["subseries"], []).append(r)
    for s in groups: groups[s].sort(key=lambda x: (year(x) or "9999", x["title"]))
    items = []
    for i, r in enumerate(rows):
        html_out, intro, imgs = game_page(fr, meta, r, groups, i)
        write(os.path.join(root, r["slug"], "index.html"), html_out)
        canon = f"{base}{r['slug']}/"
        items.append(dict(title=f"{r['title']}: {f} facts and where to play", link=canon, date=rfc822(TODAY), desc=intro, img=imgs[0]["abs"] if imgs else None))
        manifest.append(dict(site=base, page=canon, title=r["title"], src=f"gh-{fr}-{r['slug']}"[:90]))
    subnav = "<nav class='subnav' aria-label='" + E(meta["site"]) + " sections'>" + f"<a class='chip' href='{P}/{fr}/'>All {E(f)}</a>" + "".join(f"<a class='chip' href='{P}/{fr}/{slugify(s)}/'>{E(s)}</a>" for s in groups) + (f"<a class='chip' href='{news_url(fr)}'>{E(f)} news</a>" if meta["feeds"] else "") + f"<a class='chip' href='{P}/{fr}/feed.xml'>RSS</a></nav>"
    for s, gs in groups.items():
        sl = slugify(s); canon = f"{base}{sl}/"
        first, last = gs[0], gs[-1]
        span = f"{year(first)}–{year(last)}" if year(first) and year(last) and year(first) != year(last) else (year(first) or "")
        v = [f"All {len(gs)} {s} games from the {f} series in release order" + (f" ({span})" if span else "") + f", from {first['title']} to {last['title']}, with facts, release dates and Nintendo Switch tips.",
             f"From the earliest {s} days to the newest release, every {s} adventure sits in one friendly list, ready for your next play session.",
             f"Pick a {s} game below to see when it came out, who made it and how to play it today.",
             f"{s} is one of the best-loved corners of {f}. Here is the whole line-up, oldest first."]
        sc = card(f"media/cards/{fr}/series-{sl}.webp", f"{s}: {len(gs)} {f} games", f"{s} · RR Plays")
        imgs = [sc] + pool_pick(FRPOOL[fr], "series" + sl, 2)
        imgs = [i for i in imgs if i]
        body = (f"<h1>{E(s)} <span class='accent'>games</span></h1>" + blurb("p", v, cls="lead blurb") + gallery(imgs, f"{s} pictures") +
                f"<section class='reveal'><h2>All {len(gs)} games</h2><div class='grid'>" + "".join(game_tile(x, fr, kicker=year(x) or s) for x in gs) + "</div></section>" + follow_box(follow_lines(s)) +
                f"<section class='reveal'><h2>Other {E(f)} series</h2><div class='grid'>" + "".join(tile(f"{P}/{fr}/{slugify(o)}/", o, f, [f"{len(groups[o])} {o} games with facts and Switch tips", f"Explore the {o} line", f"Every {o} release in order", f"Your next {o} favourite is here"], n=f"{len(groups[o])} games", fr=fr) for o in groups if o != s) + "</div></section>")
        title = f"{s} Games: All {len(gs)} {f} Games in Order | RR Plays"
        crumbs = [("Home", f"{P}/"), (meta["site"], f"{P}/{fr}/"), (s, f"{P}/{fr}/{sl}/")]
        il = {"@type": "CollectionPage", "name": f"{s} games", "url": canon, "mainEntity": {"@type": "ItemList", "numberOfItems": len(gs), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{base}{x['slug']}/", "name": x["title"]} for i, x in enumerate(gs)]}}
        write(os.path.join(root, sl, "index.html"), page(title, clip(v[0]), canon, body, crumbs, og_img=sc, graph=[il], section="series", feed=f"{P}/{fr}/feed.xml", feed_title=meta["site"], subnav=subnav, images=imgs))
        reg(f"{s} games", canon, f"{f} series · {len(gs)} games", "", 1); addpage(fr, canon, imgs)
    # franchise home
    ic = card(f"media/cards/{fr}/index.webp", f"{meta['site']}: {len(rows)} {f} games", f"{meta['site']} · RR Plays")
    imgs = [i for i in [ic] + pool_pick(FRPOOL[fr], "index" + fr, 3) if i]
    v = [f"The friendly, all-ages {f} games guide: {len(rows)} {f} games across {len(groups)} series lines, with release dates, fun facts and how to play them on Nintendo Switch and Switch 2.",
         f"From the very first {f} game to the newest adventure on Switch 2, everything {f} lives in one cheerful place, with where-to-play tips for each game.",
         f"Choose a {f} series below and find your next favourite game in seconds.",
         f"Ray's {f} corner of the RR Plays Network: facts, history and play tips for every game."]
    starters = [gs[0] for gs in groups.values()][:8]
    hqa = hub_qa("en", fr, len(rows))
    body = (f"<h1>{E(meta['site'])}</h1>" + byline("en", f"gh-{fr}-hub", rt=False) + blurb("p", v, cls="lead blurb") + gallery(imgs, f"{f} pictures") + qa_html(hqa) + key_table("en", {}, fr, rows) +
            f"<section class='reveal' id='lines'><h2>{E(f)} series</h2><div class='grid'>" + "".join(tile(f"{P}/{fr}/{slugify(s)}/", s, f, [f"{len(gs)} {s} games with facts and release dates", f"Start with {gs[0]['title']}", f"From {gs[0]['title']} to {gs[-1]['title']}", f"Every {s} game, oldest first"], n=f"{len(gs)} games", fr=fr, big=True) for s, gs in groups.items()) + "</div></section>" +
            f"<section class='reveal'><h2>Where it all began</h2><div class='grid'>" + "".join(game_tile(x, fr) for x in starters) + "</div></section>")
    if meta["feeds"]:
        body += f"<section class='reveal'><h2>{E(f)} news</h2><div class='grid'>" + tile(f"{news_url(fr)}", f"{f} News", "Updated daily", [f"Fresh, friendly {f} headlines from trusted outlets, gathered by Ray", f"Today's happiest {f} stories", f"Catch up on {f} in a minute", f"{f} news with an RSS feed"], fr=fr, big=True) + "</div></section>"
    body += follow_box(follow_lines(f)) + f"<p>Streams, polls and {E(f)} clips happen on X: <a href='{FOLLOW_PROFILE}' rel='noopener'>follow Ray @RRendalsvik</a>.</p>"
    title = f"{f} Games Guide: Every {f} Game, Series & Nintendo Switch Tips | RR Plays"
    crumbs = [("Home", f"{P}/"), (meta["site"], f"{P}/{fr}/")]
    cp = {"@type": "CollectionPage", "name": meta["site"], "url": base, "about": {"@type": "VideoGameSeries", "name": f}, "hasPart": [{"@type": "CollectionPage", "name": s, "url": f"{base}{slugify(s)}/"} for s in groups]}
    write(os.path.join(root, "index.html"), page(title, clip(v[0]), base, body, crumbs, og_img=ic, graph=[cp, faq_ld(hqa)], section="series", feed=f"{P}/{fr}/feed.xml", feed_title=meta["site"], subnav=subnav, images=imgs))
    reg(meta["site"], base, f"{f} guide · {len(rows)} games", "", 2); addpage(fr, base, imgs)
    write(os.path.join(root, "feed.xml"), rss(meta["site"], base, f"{f} game guides from {meta['site']} by Ray: then-and-now facts, release dates and where to play each game today. Follow @RRendalsvik on X for streams.", items, base + "feed.xml"))
    return groups

# ---------------- news outlets ----------------
AUTO = re.compile(r"\bauto|raymond rendalsvik", re.I)
TITLE_FIXES = [(re.compile(r"\bDir" + r"zect\b"), "Direct")]  # correct a misspelt source headline
def fix_title(t):
    for rx, rep in TITLE_FIXES: t = rx.sub(rep, t)
    return t
def ok_item(it):
    return it["title"] and not NEG.search(it["title"]) and not MATURE.search(it["title"]) and not OPINION.search(it["title"]) and not AUTO.search(it["title"]) and "dagonay" not in (it["title"] + it["source"]).lower()

def news_intro(n, about):
    return [f"The latest {n} news for Nintendo fans: {about}. Fresh headlines from trusted outlets, gathered through the day by Ray on the RR Plays News Desk.",
            f"From small announcements to big Direct moments, happy {n} headlines sit in one tidy place, each linking straight to its original source.",
            f"Catch up on {about} with a quick, friendly scroll.",
            f"Your {n} front page: short, sweet and refreshed several times a day."]


# ---------------- direct news sources (17 Dec 2026) ----------------
# The old news desk feeds behind HUB froze on 15 Dec 2026 (every topic URL now redirects to one stale desk feed),
# so the 6-hourly refresh kept re-publishing 15 Dec headlines. Headlines now also come straight from trusted
# Nintendo outlets' public RSS feeds, filtered per topic and by the same all-ages / positive rules (ok_item).
DIRECT_FEEDS = [
    ("Nintendo Life", "https://www.nintendolife.com/feeds/latest"),
    ("My Nintendo News", "https://mynintendonews.com/feed/"),
    ("Nintendo Everything", "https://nintendoeverything.com/feed/"),
    ("Gematsu", "https://www.gematsu.com/feed"),
    ("Nintendo World Report", "https://www.nintendoworldreport.com/rss"),
]
NINTENDO_REL = re.compile(r"nintendo|\bswitch\b|mario|luigi|zelda|hyrule|pok[eé]mon|pikachu|kirby|metroid|samus|donkey kong|bananza|yoshi|splatoon|animal crossing|fire emblem|xenoblade|smash bros|pikmin|wario|eshop|game boy|gamecube|\bn64\b|\bsnes\b|\bnes\b|mega man|castlevania|famitsu", re.I)
NOT_ON_SWITCH = re.compile(r"\b(pc|ps4|ps5|playstation|xbox|steam)\b", re.I)
SWITCH_WORD = re.compile(r"switch|nintendo", re.I)
NEWS_SKIP = re.compile(r"how to|walkthrough|\bguide\b|\b\d+ (\w+ )?games\b|better than|face-off|\bbest deals\b|possible reasons|\bgoty\b|all confirmed|release dates - all|upcoming switch 2 games|mahjong|bunny garden|dracula|revamp|postpon|post launch discussion|\bremastered on pc\b|^\s*(review|mini review|import review|random|podcast|episode)\b|\breview:|\bepisode \d+|\bpodcast\b|\bclaims?\b|\breport\b|almost (pulled|cancel)|merger|\bmerge\b|lawsuit|layoff|acqui", re.I)
TOPIC_RX = {
 "pokemon": r"pok[eé]mon|pikachu|pokopia",
 "kirby": r"kirby",
 "metroid": r"metroid|samus",
 "zelda-series": r"zelda|hyrule|link's awakening|ocarina",
 "switch-2-hardware": r"switch 2",
 "nintendo-direct": r"\bdirect\b|nintendo presents|showcase",
 "release-calendar": r"launch|release date|releases|coming|out now|available|dated|arrives|debut|announced|this week|nintendo download|downloads",
 "retro-nso": r"classics|nintendo switch online|\bnso\b|retro|snes|super nintendo|\bnes\b|nintendo 64|\bn64\b|gamecube|game boy|arcade archives|game & watch|virtual",
 "eshop-deals": r"\bsale\b|\bdeal|discount|% off|\boff\b|price drop|lowest price|free update|free demo|giveaway|giving away",
 "family-gaming": r"family|kids|co-op|multiplayer|party|couch|all ages|mario party|kirby|yoshi|animal crossing",
 "kid-friendly": r"kids|family|all ages|kirby|yoshi|mario|animal crossing|pok[eé]mon|pikmin|party",
 "game-music": r"music|soundtrack|\bost\b|concert|composer|orchestr|theme song",
 "donkey-kong": r"donkey kong|\bdk\b|bananza|diddy|dixie",
 "mario": r"mario|luigi|bowser|peach|yoshi|toad|wario|waluigi",
 "mega-man": r"mega ?man",
 "castlevania": r"castlevania|belmont",
}
_DIRECT_CACHE = None
def direct_items():
    """All items from the direct outlet feeds, fetched once per build."""
    global _DIRECT_CACHE
    if _DIRECT_CACHE is not None: return _DIRECT_CACHE
    out = []
    for outlet, url in DIRECT_FEEDS:
        try:
            data = fetch(url)
            root = ET.fromstring(data)
        except Exception as ex:
            print("direct feed fail", outlet, ex, file=sys.stderr); continue
        for it in root.iter("item"):
            t = fix_title(html.unescape((it.findtext("title") or "").strip()))
            l = (it.findtext("link") or "").strip()
            cats = " ".join((c.text or "") for c in it.findall("category"))
            try: dt = parsedate_to_datetime((it.findtext("pubDate") or "").strip())
            except Exception: continue
            if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
            if not t or not l.startswith("http") or NEWS_SKIP.search(t): continue
            if not (NINTENDO_REL.search(t) or NINTENDO_REL.search(cats)): continue
            if NOT_ON_SWITCH.search(t) and not SWITCH_WORD.search(t): continue
            out.append(dict(title=t, link=l, source=l, outlet=outlet, dt=dt))
    _DIRECT_CACHE = out
    print("direct news items", len(out), file=sys.stderr)
    return out

# Google News topic searches (public RSS), the same kind of source the old desk used (774 of the archived headlines).
import urllib.parse as _up
GOOGLE_NEWS_Q = {
 "pokemon": "Pokémon Nintendo when:7d", "kirby": "Kirby Nintendo when:14d", "metroid": "Metroid Nintendo when:14d",
 "zelda-series": "Zelda Nintendo when:7d", "switch-2-hardware": "\"Nintendo Switch 2\" when:3d", "nintendo-direct": "\"Nintendo Direct\" when:14d",
 "release-calendar": "Nintendo Switch release date when:3d", "retro-nso": "\"Nintendo Classics\" OR \"Nintendo Switch Online\" when:7d",
 "eshop-deals": "Nintendo eShop sale OR deal when:3d", "family-gaming": "Nintendo family games when:7d", "kid-friendly": "Nintendo kids games when:7d",
 "game-music": "Nintendo music OR soundtrack when:14d", "donkey-kong": "\"Donkey Kong\" Nintendo when:14d", "mario": "Mario Nintendo when:3d",
 "mega-man": "\"Mega Man\" when:14d", "castlevania": "Castlevania when:14d",
}
GN_OUTLET_OK = re.compile(r"nintendo|ign|gonintendo|eurogamer|gematsu|ign|gamespot|polygon|the verge|videogameschronicle|vgc|gamesradar|kotaku|siliconera|gameinformer|destructoid|nintend|screenrant|comicbook|comic book|pc gamer|vg247|thegamer|gamesindustry|vice|engadget|techradar|toucharcade|windows central|pure xbox|push square|well-played|rpg site|rpgsite", re.I)
_GN_CACHE = {}
def google_news_items(slug):
    q = GOOGLE_NEWS_Q.get(slug)
    if not q: return []
    if slug in _GN_CACHE: return _GN_CACHE[slug]
    out = []
    url = "https://news.google.com/rss/search?" + _up.urlencode({"q": q, "hl": "en-US", "gl": "US", "ceid": "US:en"})
    try: root = ET.fromstring(fetch(url))
    except Exception as ex:
        print("google news fail", slug, ex, file=sys.stderr); _GN_CACHE[slug] = out; return out
    for it in root.iter("item"):
        t = fix_title(html.unescape((it.findtext("title") or "").strip()))
        l = (it.findtext("link") or "").strip()
        src_el = it.find("source")
        outlet = (src_el.text or "").strip() if src_el is not None else ""
        if " - " in t:
            head, tail = t.rsplit(" - ", 1)
            if not outlet or tail.strip().lower() == outlet.lower() or len(tail) < 40: t = head.strip(); outlet = outlet or tail.strip()
        try: dt = parsedate_to_datetime((it.findtext("pubDate") or "").strip())
        except Exception: continue
        if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
        if not t or not l.startswith("http") or NEWS_SKIP.search(t): continue
        if outlet and not GN_OUTLET_OK.search(outlet) and outlet.lower() != "nintendo": continue
        if not NINTENDO_REL.search(t): continue
        if NOT_ON_SWITCH.search(t) and not SWITCH_WORD.search(t): continue
        out.append(dict(title=t, link=l, source=l, outlet=outlet or "Google News", dt=dt))
    _GN_CACHE[slug] = out
    return out

def build_news(slug, title, feeds, src, accent="#e0242b", accent2="#2a6df4", path=None, archive=None, name=None, pool="switch2", fr=None):
    items = []; seen = set()
    for f in feeds:
        try: got = parse_feed(fetch(f"{HUB}/en/news/{f}/feed.xml"))
        except Exception as ex: print("feed fail", f, ex, file=sys.stderr); got = []
        for it in got:
            key = re.sub(r"\W+", "", it["title"].lower())
            if key in seen or not ok_item(it): continue
            seen.add(key); items.append(it)
    rx = TOPIC_RX.get(slug)
    if rx:
        for it in direct_items():
            key = re.sub(r"\W+", "", it["title"].lower())
            if key in seen or not ok_item(it) or not re.search(rx, it["title"], re.I): continue
            seen.add(key); items.append(dict(it))
        for it in google_news_items(slug):
            key = re.sub(r"\W+", "", it["title"].lower())
            if key in seen or not ok_item(it): continue
            if slug not in ("switch-2-hardware", "release-calendar") and not re.search(rx, it["title"], re.I): continue
            seen.add(key); items.append(dict(it))
    if archive is not None:
        for it in archive.get(slug, []):
            it = dict(it); it["title"] = fix_title(it["title"])
            key = re.sub(r"\W+", "", it["title"].lower())
            if key not in seen and ok_item(it):
                seen.add(key); it = dict(it); it["dt"] = datetime.fromisoformat(it["dt"]); items.append(it)
        archive[slug] = [dict(title=i["title"], link=unhub(i["link"]), source=i["source"], outlet=i["outlet"], dt=i["dt"].isoformat()) for i in items][:300]
    items.sort(key=lambda i: i["dt"], reverse=True)
    items = items[:120]
    rel = path or f"news/{slug}"
    base = f"{BASE}/{rel}/"
    n = name or title
    about = NEWS_ABOUT.get(slug, f"{n} games and updates")
    cardrel = f"media/cards/{fr}/news.webp" if fr else f"media/cards/news/{slug}.webp"
    nc = card(cardrel, f"{n} news from the RR Plays Newsstand", f"{n} News · RR Plays")
    imgs = [i for i in [nc] + pool_pick([pool, "switch2"], "news" + rel, 2) if i]
    byday = {}
    for it in items: byday.setdefault(it["dt"].strftime("%A, %d %B %Y"), []).append(it)
    body = [f"<h1>{E(n)} <span class='accent'>News</span></h1>", blurb("p", news_intro(n, about), cls="lead blurb"), gallery(imgs, f"{n} news pictures")]
    if not items: body.append(f"<p>Fresh headlines are on their way. Meanwhile, browse <a href='{P}/news/'>all news topics</a> or follow <a href='{FOLLOW_PROFILE}' rel='noopener'>Ray on X</a> for live updates.</p>")
    for day, lst in byday.items():
        body.append(f"<section class='news-day reveal'><h2>{E(day)}</h2><ul class='news-list'>")
        for it in lst:
            o = f"<span class='o'>{E(it['outlet'])} · opens the original story</span>" if it["outlet"] else "<span class='o'>Opens the original story</span>"
            body.append(f"<li><a class='news-item sel' href='{E(it['source'])}' rel='noopener nofollow' target='_blank'><b>{E(it['title'])}</b>{o}</a></li>")
        body.append("</ul></section>")
    body.append(follow_box(follow_lines(n)))
    body.append(f"<p>Get live reactions on <a href='{FOLLOW_PROFILE}' rel='noopener'>X @RRendalsvik</a>. Subscribe with any reader: <a href='{P}/{rel}/feed.xml'>{E(n)} RSS</a>. Browse <a href='{P}/news/'>all news topics</a> or get the weekly <a href='{P}/newsletter/'>Switch 2 Sunday newsletter</a>.</p>")
    if fr:
        crumbs = [("Home", f"{P}/"), (FR[fr]["site"], f"{P}/{fr}/"), (f"{n} News", f"{P}/{rel}/")]
    else:
        crumbs = [("Home", f"{P}/"), ("News", f"{P}/news/"), (f"{n} News", f"{P}/{rel}/")]
    subnav = "<nav class='subnav' aria-label='News topics'>" + f"<a class='chip' href='{P}/news/'>All topics</a>" + "".join(f"<a class='chip' href='{P}/news/{s}/'>{E(nm)}</a>" for s, nm in NEWS.items()) + "</nav>"
    lm = items[0]["dt"] if items else TODAY
    lm_cet = lm.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+01:00")
    il = {"@type": "CollectionPage", "name": f"{n} News", "url": base, "dateModified": lm_cet,
          "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": it["source"], "name": it["title"]} for i, it in enumerate(items[:20])]}}
    ngraph = [il]
    if items:
        lead = items[0]
        ngraph.append({
            "@type": "NewsArticle",
            "headline": clip(lead["title"], 110),
            "image": [f"{BASE}/media/cards/home.jpg", nc["abs"]],
            "datePublished": lead["dt"].astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+01:00"),
            "dateModified": lm_cet,
            "author": {"@id": f"{BASE}/#ray"},
            "publisher": {"@id": f"{BASE}/#org"},
            "mainEntityOfPage": base,
            "isBasedOn": lead["source"],
        })
    d = os.path.join(OUT, rel)
    write(os.path.join(d, "index.html"), page(f"{n} News Today: Latest Nintendo {n} Headlines | RR Plays", clip(news_intro(n, about)[0]), base, "\n".join(body), crumbs, og_img=nc, graph=ngraph, section="news", feed=f"{P}/{rel}/feed.xml", feed_title=title, subnav=subnav, images=imgs, lastmod=lm_cet))
    ritems = [dict(title=i["title"], link=i["source"], date=rfc822(i["dt"]), desc=(f"From {i['outlet']}. " if i["outlet"] else "") + f"More Nintendo news and streams: follow @RRendalsvik on X {X}") for i in items[:50]]
    write(os.path.join(d, "feed.xml"), rss(title, base, f"{n} news: friendly Nintendo headlines gathered by Ray, each linking to its source.", ritems, base + "feed.xml"))
    write(os.path.join(d, "sitemap.xml"), sitemap([(base, lm.strftime("%Y-%m-%d"), imgs)]))
    reg(f"{n} News", base, "News", about, 1)
    return len(items), base, imgs, lm


def rss(title, link, desc, items, self_url):
    out = [f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/"><channel><title>{E(title)}</title><link>{link}</link><description>{E(desc)}</description><language>en</language><copyright>RR Plays Network by Ray</copyright><image><url>{BASE}/media/cards/home.webp</url><title>{E(title)}</title><link>{link}</link></image><atom:link rel="self" type="application/rss+xml" href="{self_url}"/><atom:link rel="hub" href="https://pubsubhubbub.appspot.com/"/>']
    for it in items:
        out.append(f"<item><title>{E(it['title'])}</title><link>{E(it['link'])}</link><guid isPermaLink=\"true\">{E(it['link'])}</guid><pubDate>{it['date']}</pubDate><dc:creator>Ray</dc:creator><description>{E(it['desc'])}</description></item>")
    out.append("</channel></rss>\n")
    return "".join(out)

def sitemap(entries):
    out = ['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n']
    for e in entries:
        if isinstance(e, str): e = (e, TODAY.strftime("%Y-%m-%d"), [])
        u, lm, imgs = e
        im = "".join(f"<image:image><image:loc>{E(i['abs'])}</image:loc></image:image>" for i in (imgs or []))
        _l, _p = split_lang(u)
        alts = alternates(_p) if u in (lurl(_l, _p),) else [("en", u)]
        xl = "".join(f'<xhtml:link rel="alternate" hreflang="{c}" href="{h}"/>' for c, h in hreflang_codes(alts)) if len(alts) > 1 else ""
        out.append(f"<url><loc>{u}</loc><lastmod>{lm}</lastmod>{xl}{im}</url>\n")
    out.append("</urlset>\n")
    return "".join(out)

def build_newsletter(archive):
    try: got = parse_feed(fetch(f"{HUB}/feeds/newsletter.xml"))
    except Exception: got = []
    try: top = parse_feed(fetch(f"{HUB}/feeds/desk-top-stories.xml"))
    except Exception: top = []
    base = f"{BASE}/newsletter/"
    nc = card("media/cards/newsletter.webp", "Switch 2 Sunday, the weekly Nintendo newsletter by Ray", "Switch 2 Sunday · RR Plays")
    imgs = [i for i in [nc] + pool_pick(["family", "switch2"], "newsletter", 2) if i]
    v = ["Switch 2 Sunday is Ray's free weekly Nintendo newsletter: the happiest Nintendo Switch 2 news, new game releases and Nintendo Direct highlights, every Sunday.",
         "One cheerful round-up of the Nintendo week, from treasured classics to the newest Switch 2 news, ready with your Sunday breakfast, with release dates, deals and tips.",
         "New games, sweet updates and Switch 2 tips, gathered in one place every week.",
         "Short, friendly and all-ages: the best of the Nintendo week in a few minutes."]
    body = ["<h1>Switch 2 <span class='accent'>Sunday</span></h1>", blurb("p", v, cls="lead blurb"), gallery(imgs, "Newsletter pictures")]
    issues = [i for i in got if ok_item(i)]
    if issues:
        body.append("<section class='reveal'><h2>Issues</h2><ul class='news-list'>" + "".join(f"<li><a class='news-item sel' href='{E(unhub(i['link']))}'><b>{E(i['title'])}</b><span class='o'>{E(i['dt'].strftime('%d %b %Y'))}</span></a></li>" for i in issues) + "</ul></section>")
    # Switch 2 Sunday pro-template issue preview (page only; never added to newsletter/feed.xml before the Sunday 04:30 publish)
    _prev = os.path.join(HERE, "newsletter", "issues", "2026-12-20.fragment.html")
    if os.path.exists(_prev):
        body.append("<section class='reveal' id='issue-preview'>" + open(_prev, encoding="utf-8").read() + "</section>")
    wk = [i for i in top if ok_item(i)]
    if wk:
        body.append("<section class='reveal'><h2>This week's top stories</h2><ul class='news-list'>" + "".join(f"<li><a class='news-item sel' href='{E(i['source'])}' rel='noopener nofollow' target='_blank'><b>{E(i['title'])}</b><span class='o'>Opens the original story</span></a></li>" for i in wk[:10]) + "</ul></section>")
    body.append(f"<section class='reveal' id='subscribe'><h2>Get it every Sunday</h2><div class='panel'><p>Get each issue by email or follow it with any feed reader. It is free, and you can stop anytime.</p>" + nl_form("Get Switch 2 Sunday") + f"<p><a class='btn ghost sel' href='{P}/newsletter/feed.xml'>Newsletter RSS</a></p><p class='sources'>We only send the weekly Nintendo newsletter, and you can unsubscribe anytime.</p></div></section>")
    body.append("<section class='reveal'><h2>Newsletters by topic</h2><div class='grid'>" + "".join(tile(f"{P}/news/{s}/", f"{n} news", "Topic feed", [f"{NEWS_ABOUT[s][0].upper() + NEWS_ABOUT[s][1:]}", f"Follow {n} news by RSS", f"{n} headlines, updated daily", f"The friendliest {n} stories"]) for s, n in NEWS.items()) + "</div></section>")
    body.append(follow_box(follow_lines("Switch 2")))
    crumbs = [("Home", f"{P}/"), ("Newsletter", f"{P}/newsletter/")]
    d = os.path.join(OUT, "newsletter")
    write(os.path.join(d, "index.html"), page("Switch 2 Sunday: Free Weekly Nintendo Newsletter by Ray | RR Plays", clip(v[0]), base, "\n".join(body), crumbs, og_img=nc, graph=[{"@type": "CollectionPage", "name": "Switch 2 Sunday", "url": base, "author": {"@id": f"{BASE}/#ray"}}], section="newsletter", feed=f"{P}/newsletter/feed.xml", feed_title="Switch 2 Sunday", images=imgs))
    ri = [dict(title=i["title"], link=unhub(i["link"]), date=rfc822(i["dt"]), desc="Switch 2 Sunday issue") for i in issues] or [dict(title=i["title"], link=i["source"], date=rfc822(i["dt"]), desc="Top story this week") for i in wk[:10]]
    write(os.path.join(d, "feed.xml"), rss("Switch 2 Sunday", base, "Ray's weekly Nintendo newsletter: happy Nintendo news, release dates, eShop deals and helpful tips every Sunday.", ri, base + "feed.xml"))
    write(os.path.join(d, "sitemap.xml"), sitemap([(base, TODAY.strftime("%Y-%m-%d"), imgs)]))
    reg("Switch 2 Sunday newsletter", base, "Weekly newsletter", "email subscribe", 2)

def _load_json_safe(rel, default):
    p = os.path.join(HERE, rel)
    if os.path.exists(p):
        try: return json.load(open(p, encoding="utf-8"))
        except Exception: return default
    return default

def _showcase_tags(title, cat=""):
    s = f"{title} {cat}".lower()
    tags = ["all", "studio-videos"]
    if "direct" in s: tags.append("nintendo-direct")
    if any(k in s for k in ("switch 2", "hardware", "joy-con", "mouse mode", "120fps")): tags.append("switch-2-hardware")
    if any(k in s for k in ("mario", "kart", "galaxy", "jamboree")): tags.append("mario")
    if any(k in s for k in ("zelda", "hyrule", "ocarina")): tags.append("zelda")
    if any(k in s for k in ("pokémon", "pokemon", "pikachu", "silvally")): tags.append("pokemon")
    if any(k in s for k in ("metroid", "samus", "ravenous", "prime")): tags.append("metroid")
    if any(k in s for k in ("deal", "eshop", "sale", "offer", "bundle")): tags.append("deals")
    return ",".join(dict.fromkeys(tags))

def build_root(fr_counts, news_counts, groups_by_fr, archive=None):
    base = BASE + "/"
    hc = card("media/cards/home.webp", "RR Plays Network: Nintendo fan guides and news by Ray", "RR Plays Network · by Ray")
    imgs = [i for i in [hc] + pool_pick(["switch2"], "home", 3) if i]
    total = sum(fr_counts.values())

    trending_items = _load_json_safe("api/trending.json", [])[:5]
    vmanifest = _load_json_safe("api/videos-manifest.json", {})
    studio_vids = vmanifest.get("videos", [])[:6]
    arch = archive or _load_json_safe("news-archive.json", {})

    hero_card = (
        "<article class='ea-card ea-card--hero ea-col-8'>"
        "<!-- text-free Ember Archive layered CSS hero backdrop -->"
        "<div class='ea-hero-body'>"
        "<span class='ea-kicker'>Switch 2 Flagship Hub · Updated Daily by Ray</span>"
        "<h1>Nintendo Switch 2 news, video briefings <span class='accent'>&amp; 438 game guides</span></h1>"
        f"<p class='ea-deck'>Proof-first Nintendo Direct briefings, Switch 2 hardware coverage, and {total} all-ages game guides across Pokémon, Mario, Zelda, Donkey Kong, Kirby, Metroid, Mega Man &amp; Castlevania.</p>"
        "<div class='ea-hero-actions'>"
        f"<a class='btn' href='{P}/news/switch-2-hardware/'>Switch 2 Hub &rarr;</a>"
        f"<a class='btn ghost' href='{P}/videos/'>Watch Studio Briefings</a>"
        f"<a class='btn ghost' href='{P}/guides/'>Browse Guides</a>"
        "</div></div></article>"
    )

    rail_rows = []
    for idx, tr in enumerate(trending_items, 1):
        u = tr.get("url", f"{P}/trending/")
        if u.startswith(BASE): u = P + u[len(BASE):]
        topic = tr.get("topic", "Switch 2")
        rail_rows.append(
            f"<li><a href='{E(u)}'><span class='ea-rank'>{idx:02d}</span>"
            f"<span><span class='ea-rail-title'>{E(tr.get('title', 'Nintendo Update'))}</span>"
            f"<span class='ea-rail-sub'>{E(topic)}</span></span></a></li>"
        )
    if not rail_rows:
        rail_rows.append(f"<li><a href='{P}/news/switch-2-hardware/'><span class='ea-rank'>01</span><span><span class='ea-rail-title'>Switch 2 Hardware &amp; Direct Hub</span><span class='ea-rail-sub'>Switch 2</span></span></a></li>")
    trending_rail = (
        "<aside class='ea-trending-rail ea-card ea-col-4' aria-labelledby='trending-rail-h'>"
        f"<div class='ea-rail-head'><h2 id='trending-rail-h'>Trending Now</h2><a class='ea-meta' href='{P}/trending/'>All &rarr;</a></div>"
        "<ol class='ea-rail-list'>" + "".join(rail_rows) + "</ol></aside>"
    )

    lead_vid = studio_vids[0] if studio_vids else {}
    spot_1_img = lead_vid.get("poster_url") or f"{P}/media/cards/news/index.webp"
    spotlights = (
        f"<a class='ea-card ea-card--spot ea-col-4' href='{P}/videos/'>"
        f"<div class='ea-spot-img'><img src='{E(spot_1_img)}' width='1280' height='720' loading='lazy' decoding='async' alt='RR Plays 60fps Studio Video Briefings'></div>"
        "<div class='ea-spot-body'><span class='ea-kicker'>Studio Briefings</span>"
        "<h3>60fps Switch 2 Video Briefings &amp; Official Directs</h3>"
        "<p>Watch Ray's concise Switch 2 video dispatches and official Nintendo trailers in one ad-free player.</p>"
        f"<span class='ea-meta'>{len(studio_vids)} Studio Videos + Official Trailers</span></div></a>"

        f"<a class='ea-card ea-card--spot ea-col-4' href='{P}/deals/'>"
        f"<div class='ea-spot-img'><img src='{P}/media/cards/mario/index.webp' width='1200' height='630' loading='lazy' decoding='async' alt='Nintendo eShop Deals and Switch 2 Releases'></div>"
        "<div class='ea-spot-body'><span class='ea-kicker'>Deals &amp; Calendar</span>"
        "<h3>eShop Deals &amp; Upcoming Switch 2 Releases</h3>"
        "<p>Track verified Nintendo eShop discounts, release dates, and family-friendly picks for Switch &amp; Switch 2.</p>"
        "<span class='ea-meta'>Updated Daily · All-Ages Picks</span></div></a>"

        f"<a class='ea-card ea-card--spot ea-col-4' href='{P}/start/'>"
        f"<div class='ea-spot-img'><img src='{P}/media/cards/pokemon/index.webp' width='1200' height='630' loading='lazy' decoding='async' alt='Switch 2 Starter Pack and Guides'></div>"
        "<div class='ea-spot-body'><span class='ea-kicker'>Starter Pack</span>"
        "<h3>New to Switch 2? Start Here</h3>"
        "<p>Quick-setup tips, 120fps display checks, Virtual Game Cards, and where to play Nintendo's greatest series.</p>"
        f"<span class='ea-meta'>{total} Guides · 14 Languages</span></div></a>"
    )

    filter_defs = [
        ("all", "All"), ("nintendo-direct", "Nintendo Direct"), ("switch-2-hardware", "Switch 2 Hardware"),
        ("studio-videos", "Studio Videos"), ("official-trailers", "Official Trailers"),
        ("mario", "Mario"), ("zelda", "Zelda"), ("pokemon", "Pokémon"), ("metroid", "Metroid"), ("deals", "Deals"),
    ]
    filter_btns = "".join(
        f"<button class='chip' type='button' data-filter='{k}' aria-pressed='{'true' if k == 'all' else 'false'}'>{E(lbl)}</button>"
        for k, lbl in filter_defs
    )
    vid_cards = []
    video_ld = []
    for v in studio_vids:
        dur_s = int(round(float(v.get("duration_sec", 60))))
        mm, ss = divmod(dur_s, 60)
        dur_txt = f"{mm:02d}:{ss:02d}"
        dur_iso = f"PT{mm}M{ss}S"
        vtitle = v.get("title", "Switch 2 Briefing")
        vposter = v.get("poster_url", f"{P}/media/cards/home.webp")
        vmedia = v.get("media_url", "")
        vpub = v.get("published_date", TODAY.strftime("%Y-%m-%d"))
        vcat = v.get("category", "Switch 2")
        vtags = _showcase_tags(vtitle, vcat)
        vid_cards.append(
            f"<article class='ea-video-card ea-card' data-tags='{E(vtags)}'>"
            "<div class='ea-video-media'>"
            f"<button class='ea-vfacade' type='button' data-video-type='mp4' data-src='{E(vmedia)}' data-poster='{E(vposter)}' data-title='{E(vtitle)}' aria-label='Play video: {E(vtitle)}'>"
            f"<img src='{E(vposter)}' width='1280' height='720' loading='lazy' decoding='async' alt='{E(vtitle)}'>"
            "<span class='ea-vpill studio'>Studio Briefing</span>"
            f"<span class='ea-duration'>{dur_txt}</span>"
            "<span class='ea-play-medallion' aria-hidden='true'><svg viewBox='0 0 24 24' width='22' height='22' fill='currentColor'><path d='M8 5v14l11-7z'/></svg></span>"
            "</button></div>"
            f"<div class='ea-vbody'><span class='ea-kicker'>{E(vcat)}</span><h3>{E(vtitle)}</h3>"
            f"<div class='ea-vfoot'><time class='ea-meta' datetime='{E(vpub)}'>{E(vpub)}</time><a href='{P}/videos/'>Full Video Hub &rarr;</a></div></div></article>"
        )
        video_ld.append({
            "@type": "VideoObject",
            "name": vtitle,
            "description": f"{vtitle} — proof-first Switch 2 video briefing by Ray ({vcat}, {vpub}).",
            "thumbnailUrl": [v.get("poster_url_abs", f"{BASE}/media/cards/home.jpg")],
            "uploadDate": f"{vpub}T18:00:00+01:00",
            "duration": dur_iso,
            "contentUrl": v.get("media_url_abs", ""),
            "publisher": {"@id": f"{BASE}/#org"},
            "inLanguage": "en",
            "isFamilyFriendly": True,
        })

    showcase_html = (
        "<section class='ea-showcase ea-section' aria-labelledby='showcase-h' data-ea-showcase data-yt-limit='6'>"
        "<div class='ea-showcase-head'>"
        "<div><span class='ea-kicker'>Interactive Switch 2 Hub</span><h2 id='showcase-h'>Switch 2 Video Briefings &amp; Official Trailers</h2></div>"
        f"<a class='btn ghost' href='{P}/videos/'>Open Full Video Hub &rarr;</a>"
        "</div>"
        f"<div class='ea-filter-bar' role='toolbar' aria-label='Filter Switch 2 showcase'>{filter_btns}</div>"
        f"<p class='vh' role='status' aria-live='polite' data-ea-status>Showing {len(vid_cards)} Switch 2 items</p>"
        "<div class='ea-showcase-grid'>" + "".join(vid_cards) + "</div></section>"
    )

    chips = "<div class='subnav' role='group' aria-label='Favourite series'><span class='sources' style='align-self:center'>Pin your favourites:</span>" + "".join(f"<button class='chip sel' type='button' data-fav='{fr}' aria-pressed='false'>{E(m['name'])}</button>" for fr, m in FR.items()) + "</div>"
    tiles = []
    for fr, m in FR.items():
        ic = card(f"media/cards/{fr}/index.webp", f"{m['site']} guide hub")
        tiles.append(tile(f"{P}/{fr}/", m["site"], m["name"], [f"{fr_counts[fr]} {m['name']} games with facts, release dates and Switch 2 tips"], n=f"{fr_counts[fr]} games", fr=fr, img=ic))
    news_tiles = "".join(tile(f"{P}/news/{s}/", f"{n} news", "News", [NEWS_ABOUT[s][0].upper() + NEWS_ABOUT[s][1:]], n=f"{news_counts.get(s, 0)} headlines") for s, n in NEWS.items())
    langs = "".join(f"<a class='chip sel' href='{P}/{l}/' hreflang='{l}' lang='{l}' data-lang-pick>{E(LANG_NAMES[l])}</a>" for l in LANGS)

    feat_raw = []
    for k in ("switch-2-hardware", "nintendo-direct", "release-calendar"):
        for it in arch.get(k, [])[:6]:
            if ok_item(it): feat_raw.append(it)
    feat_raw.sort(key=lambda x: x.get("dt", ""), reverse=True)
    feat_seen, feat_items = set(), []
    for it in feat_raw:
        t = it.get("title", "")
        if t in feat_seen: continue
        feat_seen.add(t)
        feat_items.append(it)
        if len(feat_items) >= 10: break

    featured_ld = {
        "@type": "ItemList",
        "@id": f"{BASE}/#featured",
        "name": "Featured Switch 2 stories",
        "itemListOrder": "https://schema.org/ItemListOrderDescending",
        "numberOfItems": len(feat_items),
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": it.get("link") or f"{BASE}/news/switch-2-hardware/", "name": it.get("title", "")}
            for i, it in enumerate(feat_items)
        ],
    }

    home_sales_spot = (
        "<section class='rr-home-sales-spot reveal' id='shop-spotlight' aria-labelledby='shop-spot-h'>"
        "<div class='rr-sales-spot-head'>"
        "<div><span class='ea-kicker'>2027 Dual-Storefront Showcase · Verified In-Warehouse Stock</span>"
        "<h2 id='shop-spot-h'>RR Plays Switch 2 Store &amp; Retro Store</h2></div>"
        "<div class='rr-sales-spot-ctas'>"
        f"<a class='btn rr-shop-btn-glow' href='{P}/shop/switch-2/'>Shop Switch 2 &amp; Merch &rarr;</a>"
        f"<a class='btn rr-shop-btn-glow' href='{P}/shop/retro/'>Shop Retro Vault &rarr;</a>"
        "<button type='button' class='btn ghost' data-rr-cart-open>Cart &amp; Calculator (<span data-rr-cart-count>0</span>)</button>"
        "</div></div>"
        "<div class='rr-spot-grid'>"
        "<article class='rr-spot-card'>"
        "<div class='rr-spot-card-top'><span class='ea-kicker'>Switch 2 Store</span><span class='shop-highlight'>In Warehouse</span></div>"
        "<h3>Nintendo Switch 2 GameChat Camera (USB-C)</h3>"
        "<p>Dispatches in 1–3 business days · Tracked delivery · c/o addressing supported.</p>"
        "<div class='rr-spot-card-foot'><strong data-rr-base-usd='54.99'>$63.24</strong>"
        "<button type='button' class='btn' data-rr-add-cart='switch2-gamechat-camera' data-rr-name='Nintendo Switch 2 GameChat Camera (USB-C)' data-rr-shop='switch-2' data-rr-base='54.99' data-rr-weight='0.32' data-rr-vendor='Official Nintendo Store' data-rr-dmin='1' data-rr-dmax='3' data-rr-img='/rr-plays-network/assets/media/switch2-gamechat-camera/nintendo-switch-2-camera-box-official.jpg'>Add to Cart +</button></div></article>"
        "<article class='rr-spot-card'>"
        "<div class='rr-spot-card-top'><span class='ea-kicker'>Official Nintendo Merch</span><span class='shop-highlight'>Official Plush</span></div>"
        "<h3>Pokémon Center Official Pikachu Deluxe Plush</h3>"
        "<p>Dispatches in 2–5 business days · Tracked delivery · Mail, Parcel &amp; Express rates live.</p>"
        "<div class='rr-spot-card-foot'><strong data-rr-base-usd='29.99'>$34.49</strong>"
        "<button type='button' class='btn' data-rr-add-cart='pokemon-center-pikachu-plush' data-rr-name='Pokémon Center Official Pikachu Deluxe Plush (12 in)' data-rr-shop='switch-2' data-rr-base='29.99' data-rr-weight='0.34' data-rr-vendor='Pokémon Center Official' data-rr-dmin='2' data-rr-dmax='5' data-rr-img='/rr-plays-network/media/cards/pokemon/index.webp'>Add to Cart +</button></div></article>"
        "<article class='rr-spot-card'>"
        "<div class='rr-spot-card-top'><span class='ea-kicker'>Retro Store</span><span class='shop-highlight'>Official NSO</span></div>"
        "<h3>Official NSO Classic Wireless Controllers</h3>"
        "<p>Dispatches in 1–3 business days · Tracked delivery · zero discontinued memorabilia.</p>"
        "<div class='rr-spot-card-foot'><strong data-rr-base-usd='54.99'>$63.24</strong>"
        "<button type='button' class='btn' data-rr-add-cart='nso-classic-controllers' data-rr-name='Official NSO Classic Wireless Controllers (NES / SNES / N64 / GameCube)' data-rr-shop='retro' data-rr-base='54.99' data-rr-weight='0.34' data-rr-vendor='Official Nintendo Store' data-rr-dmin='1' data-rr-dmax='3' data-rr-img='/rr-plays-network/media/cards/mario/index.webp'>Add to Cart +</button></div></article>"
        "<article class='rr-spot-card'>"
        "<div class='rr-spot-card-top'><span class='ea-kicker'>Support the Stream</span><span class='shop-highlight'>Original Merch</span></div>"
        "<h3>RR Plays Studio Heavyweight Hoodie</h3>"
        "<p>Dispatches in 3–6 business days · Tracked studio fulfillment · direct print-on-demand fulfillment.</p>"
        "<div class='rr-spot-card-foot'><strong data-rr-base-usd='58.00'>$66.70</strong>"
        "<button type='button' class='btn' data-rr-add-cart='rrplays-studio-hoodie' data-rr-name='RR Plays Studio Heavyweight Hoodie (Ember Archive Edition)' data-rr-shop='switch-2' data-rr-base='58.00' data-rr-weight='0.65' data-rr-vendor='Fourthwall' data-rr-dmin='3' data-rr-dmax='6' data-rr-img='/rr-plays-network/media/cards/home.jpg'>Add to Cart +</button></div></article>"
        "</div></section>"
    )

    body = [
        f"<section class='ea-bento' aria-label='Featured Switch 2 coverage'>{hero_card}{trending_rail}{spotlights}</section>",
        home_sales_spot,
        showcase_html,
        "<section class='ea-section reveal' id='toolkit' aria-labelledby='toolkit-h'>"
        "<div class='ea-showcase-head'><div><span class='ea-kicker'>Built for Daily Play &amp; Streams · By Ray</span>"
        "<h2 id='toolkit-h'>Ray&rsquo;s Switch 2 Toolkit</h2></div>"
        f"<a class='btn ghost' href='{P}/toolkit/'>Open Toolkit &rarr;</a></div>"
        "<div class='ea-bento' style='margin-top:.85rem'>"
        f"<a class='ea-card ea-card--spot ea-col-4' href='{P}/toolkit/#lap-splits'>"
        "<div class='ea-spot-body'><span class='ea-kicker'>Mario Kart World</span>"
        "<h3>Lap Split Calculator</h3>"
        "<p>Drop in two 3-lap runs, spot the exact lap that gained or lost time, and copy a clean summary straight into notes or X.</p>"
        "<span class='ea-meta'>100% Local · One-Click Copy</span></div></a>"
        f"<a class='ea-card ea-card--spot ea-col-4' href='{P}/toolkit/#check-120hz'>"
        "<div class='ea-spot-body'><span class='ea-kicker'>Switch 2 Quick-Checks</span>"
        "<h3>120 Hz TV &amp; eShop Gifting Checks</h3>"
        "<p>Two fast tickable checklists I use before recording docked 120 fps footage or gifting a digital game inside a family group.</p>"
        "<span class='ea-meta'>Interactive Checklists · Zero Fluff</span></div></a>"
        f"<a class='ea-card ea-card--spot ea-col-4' href='{P}/toolkit/#session-deck'>"
        "<div class='ea-spot-body'><span class='ea-kicker'>Stream &amp; Couch Ideas</span>"
        "<h3>Tonight&rsquo;s Nintendo Session Deck</h3>"
        "<p>Pick a game and how much time you have — Mario Kart World, Disgaea, Ocarina, Bananza, Kirby, Jamboree — and grab a clean prompt.</p>"
        "<span class='ea-meta'>24 Original Prompts · Copy or Save</span></div></a>"
        "</div></section>",
        "<section class='ea-section reveal' id='series'><h2>Series guide hubs</h2>" + chips + "<div class='grid wide' data-favgrid style='margin-top:1rem'>" + "".join(tiles) + "</div></section>",
        follow_box(follow_lines("Nintendo")),
        "<section class='ea-section reveal' aria-labelledby='news-topics-h'><h2 id='news-topics-h'>News by topic</h2><div class='grid'>" + tile(f"{P}/news/", "RR Plays Newsstand", "All topics", ["Every Nintendo news topic on one friendly front page"], big=True) + news_tiles + "</div></section>",
        "<section class='ea-bento ea-section reveal' aria-label='Newsletter and creator profile'>"
        f"<div class='panel ea-col-7'><h2>Switch 2 Sunday</h2><p>Ray's free weekly Nintendo newsletter with the happiest Switch 2 news, release dates, eShop deals, and tips every Sunday.</p><p><a class='btn' href='{P}/newsletter/'>Read Switch 2 Sunday &rarr;</a></p></div>"
        f"<div class='panel ea-col-5'><h2>About Ray</h2><p>Hi, I'm Ray. I stream Nintendo Switch 2 games and run the RR Plays Network as an independent, all-ages hub for proof-first news and game guides. Say hi on <a href='{gox('gh-root-about')}' rel='noopener'>X @RRendalsvik</a>.</p></div>"
        "</section>",
        "<section class='ea-section reveal' id='languages'><h2>Ray's guides in your language</h2><div class='panel'><p>Every series guide, the most-loved game pages, the newsstand and Switch 2 Sunday are written for players in "
        + str(len(LANGS)) + " more languages. Switch anytime with the language menu in the header.</p>"
        + f"<div class='subnav' role='group' aria-label='Languages'>{langs}</div></div></section>",
    ]

    build_iso = TODAY.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+01:00")
    hero_img_ld = {"@type": "ImageObject", "@id": f"{BASE}/#hero", "url": f"{BASE}/media/cards/home.jpg", "width": 1200, "height": 630, "caption": "RR Plays Network: Nintendo fan guides and news by Ray"}
    write(os.path.join(OUT, "index.html"), page(
        "RR Plays: Nintendo Switch 2 News, Guides & Facts | Ray",
        "Proof-first Nintendo Switch 2 news, official Direct briefings, and 438 game guides across Pokémon, Mario, Zelda, Kirby, Metroid, Mega Man & Castlevania.",
        base, "\n".join(body), [("Home", f"{P}/")], og_img=hc,
        graph=[hero_img_ld, featured_ld] + video_ld,
        section="home", feed=f"{P}/news/feed.xml", images=imgs, lastmod=build_iso
    ))
    reg("RR Plays Network home", base, "Home", "", 3)
    return imgs


def build_toolkit():
    """Build /toolkit/index.html: Ray's original Switch 2 Toolkit (Lap Split Calculator, 120 Hz & eShop Gifting Quick-Checks, Session Deck)."""
    base = f"{BASE}/toolkit/"
    hc = card("media/cards/home.webp", "Ray's Switch 2 Toolkit: Lap Split Calculator, Quick-Checks & Session Deck", "Ray's Switch 2 Toolkit")
    deck_data = _load_json_safe("data/sessions.json", {"vibes": [], "prompts": []})
    deck_json = json.dumps(deck_data, ensure_ascii=False, separators=(",", ":"))

    body = [
        "<section class='ea-card' style='padding:1.4rem 1.5rem;margin-bottom:1.25rem'>"
        "<span class='ea-kicker'>RR Plays · Player-to-Player Tools by Ray</span>"
        "<h1>Ray&rsquo;s Switch 2 Toolkit</h1>"
        "<p class='ea-deck'>The small tools and checklists I actually pull up when I&rsquo;m testing Switch 2 setups, comparing Mario Kart World laps, or picking tonight&rsquo;s game. Everything runs locally in your browser — no accounts, no pop-ups, and nothing sent off your device.</p>"
        "<div class='ea-hero-actions' style='margin-top:1rem'>"
        "<a class='btn' href='#lap-splits'>Lap Split Calculator</a>"
        "<a class='btn ghost' href='#check-120hz'>120 Hz TV Check</a>"
        "<a class='btn ghost' href='#check-gifting'>eShop Gifting Check</a>"
        "<a class='btn ghost' href='#session-deck'>Tonight&rsquo;s Session Deck</a>"
        "</div></section>",

        # Tool 1: Mario Kart World Lap Split Calculator
        "<section class='ea-tool-card' id='lap-splits' aria-labelledby='kart-h'>"
        "<span class='ea-badge'>Tool 1 · 100% Local</span>"
        "<h2 id='kart-h'>Mario Kart World Lap Split Calculator</h2>"
        "<p>Compare two 3-lap runs on the same course and class. Type <code>40.250</code> or <code>0:40.250</code> — negative means your new run was faster. Hit <strong>Copy summary</strong> to paste the readout straight into stream notes, a YouTube description, or X.</p>"
        "<form class='ea-tool-form' data-kart-calc novalidate>"
        "<label class='ea-tool-label'>Track &amp; mode (for your copied summary) <input class='ea-tool-input' name='track' value='Mario Kart World · 150cc' placeholder='e.g. DK Pass · 150cc Time Trial'></label>"
        "<div class='ea-tool-grid'>"
        "<fieldset class='ea-tool-fieldset'><legend>Baseline Run</legend>"
        "<label class='ea-tool-label'>Lap 1 <input class='ea-tool-input' name='a1' required value='40.250' inputmode='decimal'></label>"
        "<label class='ea-tool-label'>Lap 2 <input class='ea-tool-input' name='a2' required value='39.810' inputmode='decimal'></label>"
        "<label class='ea-tool-label'>Lap 3 <input class='ea-tool-input' name='a3' required value='39.640' inputmode='decimal'></label>"
        "</fieldset>"
        "<fieldset class='ea-tool-fieldset'><legend>New Run</legend>"
        "<label class='ea-tool-label'>Lap 1 <input class='ea-tool-input' name='b1' required value='40.120' inputmode='decimal'></label>"
        "<label class='ea-tool-label'>Lap 2 <input class='ea-tool-input' name='b2' required value='39.750' inputmode='decimal'></label>"
        "<label class='ea-tool-label'>Lap 3 <input class='ea-tool-input' name='b3' required value='39.480' inputmode='decimal'></label>"
        "</fieldset>"
        "</div>"
        "<div class='ea-tool-actions'>"
        "<button class='btn' type='submit'>Compare Runs</button>"
        "<button class='btn ghost' type='button' data-kart-copy>Copy Summary</button>"
        "<button class='btn ghost' type='button' data-kart-reset>Reset</button>"
        f"<a class='btn ghost' href='{P}/mario/'>Mario Guides &rarr;</a>"
        "</div>"
        "</form>"
        "<p class='ea-tool-status' id='kart-status' aria-live='polite'></p>"
        "<table class='ea-tool-table' id='kart-result' hidden><caption>New run minus baseline (negative = faster)</caption>"
        "<thead><tr><th scope='col'>Split</th><th scope='col'>Delta</th><th scope='col'>Readout</th></tr></thead><tbody></tbody></table>"
        "</section>",

        # Quick-Check 1: 120 Hz Docked TV Check
        "<section class='ea-tool-card' id='check-120hz' aria-labelledby='hz-h' data-check-group>"
        "<span class='ea-badge ok'>Quick-Check 1 · Before Recording or Playing</span>"
        "<h2 id='hz-h'>Switch 2 Docked 120 Hz Check</h2>"
        "<div class='ea-tldr'><strong>Bottom line:</strong> Turning on 120 Hz in System Settings doesn&rsquo;t prove your TV or capture card is running at 120 Hz. The Switch 2 HOME Menu stays at 60 Hz, so you have to check while a 120 fps game mode is actually running.</div>"
        "<ul class='ea-check-list'>"
        "<li class='ea-check-item'><label><input type='checkbox'><span><b>1. Check Display settings, then launch a 120 fps mode:</b> Confirm TV resolution and 120 Hz output in <em>System Settings &gt; Display</em>, then boot a game with a real 120 fps mode (for example, <em>Metroid Prime 4: Beyond — Nintendo Switch 2 Edition</em> lists docked Quality at 4K/60 fps and docked Performance at 1080p/120 fps).</span></label></li>"
        "<li class='ea-check-item'><label><input type='checkbox'><span><b>2. Read your TV&rsquo;s own HDMI signal info:</b> Pop open the TV&rsquo;s input/signal banner while gameplay is live. Don&rsquo;t judge from the HOME Menu or System Settings, since Nintendo keeps those at 60 Hz.</span></label></li>"
        "<li class='ea-check-item'><label><input type='checkbox'><span><b>3. Test Dock &rarr; TV directly first:</b> Before blaming a capture card or buying new cables, plug the dock straight into a 120 Hz HDMI port (with HDMI Enhanced/Game Mode on). Once that reads 120 Hz, add your capture chain back in on the same port.</span></label></li>"
        "<li class='ea-check-item'><label><input type='checkbox'><span><b>4. Keep HDR and VRR steady while testing:</b> Change one thing at a time. Nintendo&rsquo;s UK update log lists TV-mode VRR as added in firmware <code>23.0.0</code>, so note your system version if you&rsquo;re sharing test results.</span></label></li>"
        "</ul>"
        "<div class='ea-check-bar'><span data-check-count>0 / 4 checked</span><button class='btn ghost' type='button' data-check-reset>Reset Checklist</button></div>"
        "</section>",

        # Quick-Check 2: eShop Family Gifting Check
        "<section class='ea-tool-card' id='check-gifting' aria-labelledby='gift-h' data-check-group>"
        "<span class='ea-badge amber'>Quick-Check 2 · Before Buying a Digital Gift</span>"
        "<h2 id='gift-h'>Switch &amp; Switch 2 eShop Gifting Check</h2>"
        "<div class='ea-tldr'><strong>Bottom line:</strong> Direct console eShop gifting only works inside the <em>same Nintendo Account family group</em> and same account country. For regular friends outside your family group, grab a region-matched eShop Gift Card or a physical copy instead.</div>"
        "<ul class='ea-check-list'>"
        "<li class='ea-check-item'><label><input type='checkbox'><span><b>1. Same Nintendo Account family group:</b> Both accounts have to be in the same family group before the console eShop will let you gift directly.</span></label></li>"
        "<li class='ea-check-item'><label><input type='checkbox'><span><b>2. Same account country + prior eShop login:</b> Both accounts need the same country/region setting, and the person receiving the gift must have opened Nintendo eShop at least once before.</span></label></li>"
        "<li class='ea-check-item'><label><input type='checkbox'><span><b>3. Account &amp; item limits:</b> Child accounts can&rsquo;t send eShop gifts, and pre-orders plus certain eShop items are excluded from gifting.</span></label></li>"
        "<li class='ea-check-item'><label><input type='checkbox'><span><b>4. Console compatibility check:</b> Gifting a Switch 2–only game won&rsquo;t make it playable on an original Switch. Double-check which console they actually own before paying.</span></label></li>"
        "</ul>"
        "<div class='ea-check-bar'><span data-check-count>0 / 4 checked</span><button class='btn ghost' type='button' data-check-reset>Reset Checklist</button></div>"
        "</section>",

        # Tool 2: Tonight's Nintendo Session Deck
        "<section class='ea-tool-card' id='session-deck' aria-labelledby='sd-h'>"
        "<span class='ea-badge'>Tool 2 · 24 Original Prompts</span>"
        "<h2 id='sd-h'>Tonight&rsquo;s Nintendo Session Deck</h2>"
        "<p>Not sure what to boot up for a quick clip, a 30-minute couch run, or tonight&rsquo;s stream? Pick a game and your time slot, or hit <strong>Shuffle</strong> for a fresh idea.</p>"
        "<form class='ea-tool-form' data-session-deck>"
        "<div class='ea-tool-grid'>"
        "<label class='ea-tool-label'>Game / Track <select class='ea-tool-select' id='sd-game'></select></label>"
        "<label class='ea-tool-label'>Time &amp; vibe <select class='ea-tool-select' id='sd-vibe'></select></label>"
        "<label class='ea-tool-label'>Session prompt <select class='ea-tool-select' id='sd-pick'></select></label>"
        "</div>"
        "<div class='ea-tool-actions'>"
        "<button class='btn' type='submit'>Load Prompt</button>"
        "<button class='btn ghost' type='button' id='sd-shuffle'>Shuffle Random</button>"
        "</div>"
        "</form>"
        "<div class='ea-tool-result' id='sd-result' hidden aria-live='polite'>"
        "<h3 id='sd-res-title'></h3>"
        "<p class='ea-big' id='sd-res-goal'></p>"
        "<p id='sd-res-tip'></p>"
        "<div class='ea-tool-actions' style='margin-top:.85rem'>"
        "<button class='btn' type='button' id='sd-copy'>Copy Prompt</button>"
        "<button class='btn ghost' type='button' id='sd-download'>Save .txt</button>"
        f"<a class='btn ghost' id='sd-res-guide' href='{P}/guides/'>Open Guide Hub &rarr;</a>"
        "</div>"
        "</div>"
        f"<script id='rr-sessions-data' type='application/json'>{deck_json}</script>"
        "<noscript><p class='ea-fine'>Turn on JavaScript to browse the local session deck. Nothing is tracked or saved online.</p></noscript>"
        "</section>",
    ]

    tk_graph = [
        {
            "@type": "HowTo",
            "name": "How to Check Docked 120 Hz Output on Nintendo Switch 2",
            "description": "Quick 4-step checklist to verify real 120 Hz output on your TV and capture setup while running a compatible Switch 2 game mode.",
            "step": [
                {"@type": "HowToStep", "position": 1, "name": "Check Display settings and boot a 120 fps mode", "text": "Confirm TV resolution and 120 Hz output in System Settings > Display, then launch a game with a 120 fps mode such as Metroid Prime 4: Beyond — Nintendo Switch 2 Edition in docked Performance mode."},
                {"@type": "HowToStep", "position": 2, "name": "Check your TV's native HDMI signal readout", "text": "Read your TV input info screen while gameplay is running, since the HOME Menu and System Settings stay at 60 Hz."},
                {"@type": "HowToStep", "position": 3, "name": "Test Dock to TV directly first", "text": "Plug the dock straight into a 120 Hz HDMI port before testing through a capture card."},
                {"@type": "HowToStep", "position": 4, "name": "Keep HDR and VRR steady", "text": "Change one variable at a time and note your firmware version (Nintendo UK lists TV-mode VRR as added in firmware 23.0.0)."},
            ],
        },
        {
            "@type": "WebApplication",
            "name": "Ray's Mario Kart World Lap Split Calculator",
            "url": f"{base}#lap-splits",
            "applicationCategory": "GameApplication",
            "operatingSystem": "Any (Web Browser)",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        },
        {
            "@type": "WebApplication",
            "name": "Ray's Tonight's Nintendo Session Deck",
            "url": f"{base}#session-deck",
            "applicationCategory": "GameApplication",
            "operatingSystem": "Any (Web Browser)",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        },
    ]

    build_iso = TODAY.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+01:00")
    write(os.path.join(OUT, "toolkit", "index.html"), page(
        "Ray's Switch 2 Toolkit: Lap Split Calculator & Quick-Checks | RR Plays",
        "Free local Switch 2 tools and checklists by Ray: Mario Kart World Lap Split Calculator with one-click copy, docked 120 Hz & eShop gifting quick-checks, and Tonight's Nintendo Session Deck.",
        base, "\n".join(body), [("Home", f"{P}/"), ("Switch 2 Toolkit", f"{P}/toolkit/")],
        og_img=hc, graph=tk_graph, section="guides", images=[hc] if hc else [], lastmod=build_iso
    ))
    reg("Ray's Switch 2 Toolkit", base, "Tools", "120 Hz eShop gifting Mario Kart lap split calculator session deck", 3)
    return base, [hc] if hc else []

def build_news_index(news_counts):
    base = f"{BASE}/news/"
    nc = card("media/cards/news/index.webp", "RR Plays Newsstand: Nintendo news by topic", "RR Plays Newsstand")
    imgs = [i for i in [nc] + pool_pick(["switch2", "family"], "newsindex", 2) if i]
    v = ["Nintendo news by topic: Switch 2, Pokémon, Zelda, Kirby, Metroid, Nintendo Direct, release dates, eShop deals and more, with every headline linking to its source.",
         "Yesterday's classics and today's announcements, side by side: pick a topic and catch up on the friendliest Nintendo stories in a minute.",
         "Twelve tidy news topics, each with its own RSS feed.",
         "Your Nintendo front page, refreshed several times a day."]
    body = ["<h1>RR Plays <span class='accent'>Newsstand</span></h1>", blurb("p", v, cls="lead blurb"), gallery(imgs, "Newsstand pictures"), "<section class='reveal'><h2>Topics</h2><div class='grid'>"]
    for s, n in NEWS.items():
        body.append(tile(f"{P}/news/{s}/", f"{n} news", f"{news_counts.get(s, 0)} headlines", [NEWS_ABOUT[s][0].upper() + NEWS_ABOUT[s][1:], f"Today's happiest {n} stories", f"{n} headlines with an RSS feed", f"Quick {n} catch-up"]))
    body.append("</div></section>")
    body.append("<section class='reveal'><h2>Series news</h2><div class='grid'>" + "".join(tile(f"{news_url(fr)}", f"{m['name']} News", m["site"], [f"{m['name']} headlines on the {m['site']} site", f"Friendly {m['name']} stories", f"{m['name']} news, updated daily", f"Follow {m['name']} by RSS"], fr=fr) for fr, m in FR.items() if m["feeds"]) + "</div></section>")
    body.append(follow_box(follow_lines("Nintendo news")))
    write(os.path.join(OUT, "news", "index.html"), page("Nintendo News Today: Switch 2, Pokémon, Zelda & More | RR Plays Newsstand", clip(v[0]), base, "\n".join(body), [("Home", f"{P}/"), ("News", f"{P}/news/")], og_img=nc, section="news", images=imgs))
    write(os.path.join(OUT, "news", "sitemap.xml"), sitemap([(base, TODAY.strftime("%Y-%m-%d"), imgs)] + [(f"{base}{s}/", TODAY.strftime("%Y-%m-%d"), SEEN_IMG.get(f"{base}{s}/", [])) for s in NEWS]))
    reg("RR Plays Newsstand", base, "All news topics", "", 2)

def build_404():
    body = (f"<section class='e404'><p class='big'>404</p><h1>This level is still loading</h1><p class='lead' style='margin:0 auto 1.4rem'>The page you wanted has moved or never existed. Try a search, or warp back to a series below.</p>"
            f"<p><button class='btn sel' type='button' data-search>Search the network</button> <a class='btn ghost sel' href='{P}/'>Go home</a></p></section>"
            "<section><h2>Popular series</h2><div class='grid'>" + "".join(tile(f"{P}/{fr}/", m["site"], m["name"], [f"Every {m['name']} game with facts and Switch tips"], fr=fr) for fr, m in FR.items()) + "</div></section>")
    write(os.path.join(OUT, "404.html"), page("Page not found | RR Plays Network", "This page is not here, but every Nintendo series guide is one click away.", f"{BASE}/404.html", body, [("Home", f"{P}/")], index=False))

def redirect_page(rel, target, label, noindex=False):
    t = f"{BASE}{target}"
    rob = "noindex,follow" if noindex else "index,follow"
    write(os.path.join(OUT, rel, "index.html"), f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved to {E(label)}</title><meta name="robots" content="{rob}"><link rel="canonical" href="{t}"><meta http-equiv="refresh" content="0; url={P}{target}"><script>location.replace("{P}{target}")</script></head><body><p>This page moved to <a href="{P}{target}">{E(label)}</a>.</p></body></html>""")


def write_all_news(archive):
    allitems = []
    for s in NEWS:
        for it in archive.get(s, [])[:15]:
            if ok_item(it): allitems.append(it)
    allitems.sort(key=lambda i: i["dt"], reverse=True)
    write(os.path.join(OUT, "news", "feed.xml"), rss("RR Plays Newsstand", f"{BASE}/news/", "Friendly Nintendo headlines from every topic, classics and new releases alike, gathered by Ray.", [dict(title=i["title"], link=i["source"], date=rfc822(datetime.fromisoformat(i["dt"])), desc=(f"From {i['outlet']}. " if i["outlet"] else "") + f"Follow @RRendalsvik on X {X}") for i in allitems[:60]], f"{BASE}/news/feed.xml"))


# ---------------- AI-citation blocks (question-led answers, facts tables) ----------------
def _an(w): return "an" if (w or "x")[0].lower() in "aeiou" else "a"

def regions_en(r):
    return "".join(f"{lab}: {r[k].strip()}. " for lab, k in (("Japan", "release_year_jp"), ("North America", "release_year_na"), ("Europe", "release_year_eu")) if re.fullmatch(r"\d{4}", (r[k] or "").strip()))

def game_qa_en(r, f):
    t = r["title"]; y = year(r); yy = y or "its debut year"; p = r["platforms_original"] or "its original platform"
    g = (r["genre"] or "Nintendo").lower(); d = r["developer"] or "its developer"; pub = r["publisher"] or d; s = r["subseries"]
    sw = (r["switch_availability"] or "").strip()
    a1 = (f"{t} was first released in {yy} on {p}. {regions_en(r)}It was developed by {d}" + (f" and published by {pub}" if pub != d else "") +
          f". The game belongs to the {s} line of the {f} series, and the facts below show why fans still love it.")
    a2 = ((sw if sw.endswith(".") else sw + ".") if sw else f"Ray's sources do not list a Nintendo Switch release of {t} yet.") + (
          " Nintendo Switch 2 can also play nearly every original Nintendo Switch game, so your library comes along. For re-releases and updates, check the Nintendo eShop and follow Ray on X at @RRendalsvik.")
    if len(a2.split()) < 40: a2 += f" The fun facts on this page make a great warm-up before you start {t}."
    a3 = (f"{t} is {_an(g)} {g} game in the {s} line of the {f} series, made by {d} for {p}" + (f" in {y}" if y else "") +
          f". It suits players of every age, and the quick facts on this page help you decide whether it should be your next {f} adventure.")
    return [(f"When was {t} released?", a1), (f"Can I play {t} on Nintendo Switch 2?", a2), (f"What kind of game is {t}?", a3)]

def qa_html(qa):
    return "<div class='answers'>" + "".join(f"<section class='qa'><h2>{E(q)}</h2><p>{E(a)}</p></section>" for q, a in qa) + "</div>"

def faq_ld(qa):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}

def key_table(lang, L, fr, rows, link_lang=None):
    u = ui(lang); bys = {r["slug"]: r for r in rows}; out = []
    for sl in EN.get("key_games", {}).get(fr, []):
        r = bys.get(sl)
        if not r: continue
        if lang == "en":
            t = r["title"]; plat = r["platforms_original"]; gen = r["genre"]; href = f"{P}/{fr}/{sl}/"
        else:
            G = L.get("games", {}).get(sl)
            t = G["t"] if G else r["title"]; plat = L_plat(L, r["platforms_original"]); gen = L_genre(L, r["genre"])[1]
            href = f"{P}/{lang}/{fr}/{sl}/" if f"/{fr}/{sl}/" in LOC_PATHS else f"{P}/{fr}/{sl}/"
        out.append(f"<tr><th scope='row'><a href='{href}'>{E(t)}</a></th><td>{E(year(r))}</td><td>{E(plat)}</td><td>{E(gen)}</td></tr>")
    if not out: return ""
    f = LF(lang, fr)
    return (f"<section class='reveal'><h2>{E(_fmt(u['key_games'], f=f))}</h2><div class='tscroll'><table class='keyg'><thead><tr><th scope='col'>{E(u['col_game'])}</th><th scope='col'>{E(u['col_year'])}</th>"
            f"<th scope='col'>{E(u['col_platform'])}</th><th scope='col'>{E(u['col_genre'])}</th></tr></thead><tbody>" + "".join(out) + "</tbody></table></div></section>")

def hub_qa(lang, fr, n):
    src = EN.get("qa", {}).get(fr, []) if lang == "en" else I18N[lang]["franchises"][fr]["qa"]
    return [(q, _fmt(a, n=n)) for q, a in src]

# ---------------- localized pages ----------------
def L_pool(lang, keys, seed, n):
    u = ui(lang); out = []
    for i in pool_pick(keys, seed, n):
        name = i["alt"].split(" (official")[0].split(":")[0].strip()
        i = dict(i); i["alt"] = f"{name} ({u['official']})"; i["cap"] = f"{name} · © Nintendo"; out.append(i)
    return out

def L_game_tile(lang, L, fr, r):
    G = L["games"][r["slug"]]; y = year(r)
    v1 = " · ".join(x for x in [y, L_plat(L, r["platforms_original"]), L_genre(L, r["genre"])[1]] if x)
    return tile(f"{P}/{lang}/{fr}/{r['slug']}/", G["t"], LF(lang, fr), [v1, _fmt(L["ui"]["tile_game"], t=G["t"])], fr=fr)

def L_sw(L, code):
    k, _, x = (code or "none").partition(":")
    return _fmt(L["sw"].get(k) or L["sw"]["none"], x=x)

def L_regions(L, r):
    rg = L["ui"]["regions"]
    return "".join(f"{rg[k]}: {r[c].strip()}. " for k, c in (("jp", "release_year_jp"), ("na", "release_year_na"), ("eu", "release_year_eu")) if re.fullmatch(r"\d{4}", (r[c] or "").strip()))

def sources_html(lang, srcs):
    if not srcs: return ""
    return (f"<section class='sources'><h2>{E(ui(lang)['sources'])}</h2><ul>" + "".join(f"<li><a href='{E(x)}' rel='nofollow noopener'>{E(re.sub(r'^https?://(www[.])?', '', x).split('/')[0])}</a></li>" for x in srcs[:6]) + "</ul></section>")

def L_game(lang, L, fr, r, tops):
    u = ui(lang); f = LF(lang, fr); sl = r["slug"]; G = L["games"][sl]; t = G["t"]; T = L["tpl"]
    y = year(r) or ""; p = L_plat(L, r["platforms_original"]); d = r["developer"] or "Nintendo"; pub = r["publisher"] or d; s = r["subseries"]
    ga, gp = L_genre(L, r["genre"])
    canon = lurl(lang, f"/{fr}/{sl}/")
    lead = [_fmt(x, t=t, g_art=ga, d=d, y=y, p=p, f=f) for x in T["lead"]]
    c1 = card(f"media/cards/{lang}/{fr}/{sl}-1.webp", _fmt(u["alt_title"], t=t) + f" ({f}, {y}, {p})", _fmt(u["alt_title"], t=t))
    c2 = card(f"media/cards/{lang}/{fr}/{sl}-2.webp", _fmt(u["alt_fact"], t=t, x=G["f"][0]), f"{u['card_fact']} · {t}")
    imgs = [i for i in [c1, c2] + L_pool(lang, FRPOOL[fr], sl, 1) if i]
    rows = [(u["row_franchise"], f), (u["row_series"], s), (u["row_platform"], p), (u["row_year"], y), (u["row_developer"], r["developer"]), (u["row_publisher"], r["publisher"]), (u["row_genre"], gp)]
    tbl = "".join(f"<tr><th scope='row'>{E(a)}</th><td>{E(b)}</td></tr>" for a, b in rows if (b or "").strip())
    qa = [(_fmt(T["q_when"], t=t), _fmt(T["a_when"], t=t, y=y, p=p, regions=L_regions(L, r), d=d, pub=pub, s=s, f=f)),
          (_fmt(T["q_switch"], t=t), _fmt(T["a_switch"], sw=L_sw(L, EN.get("sw", {}).get(sl))))]
    aka = L.get("games", {}).get(sl, {}).get("aka")
    en_url = f"{P}/{fr}/{sl}/"
    parts = [f"<h1>{E(t)}" + (f" <span class='aka' lang='{lang}'>({E(aka)})</span>" if aka else "") + "</h1>",
             byline(lang, f"gh-{lang}-{fr}-byline"),
             blurb("p", lead, cls="lead blurb"),
             gallery(imgs, _fmt(u["gallery"], t=t)),
             qa_html(qa[:1]),
             f"<section class='reveal'><h2>{E(t)} {E(u['glance'])}</h2><table class='glance'>{tbl}</table></section>",
             f"<section class='reveal'><h2>{E(u['facts_head'])}</h2><ul class='facts'>" + "".join(f"<li>{E(x)}</li>" for x in G["f"]) + "</ul></section>",
             qa_html(qa[1:]),
             follow_box([_fmt(x, x=f) for x in L["follow"]], lang),
             share_row(canon, f"{t} · RR Plays", lang)]
    others = [x for x in tops if x["slug"] != sl]
    if others:
        parts.append(f"<section class='reveal'><h2>{E(_fmt(u['more_in'], f=f))}</h2><div class='grid'>" + "".join(L_game_tile(lang, L, fr, x) for x in others) + "</div></section>")
    link = f"<a href='{en_url}' hreflang='en' lang='en'>{E(u['full_en'])}</a>"
    parts.append(f"<section class='reveal'><p>{_fmt(E(u['full_en_text']), link=link)} <a href='{P}/{lang}/{fr}/'>{E(_fmt(T['site'], f=f))}</a></p></section>")
    parts.append(sources_html(lang, clean_sources(r["wikipedia_url"], r["fun_fact_1_sources"], r["fun_fact_2_sources"], r["fun_fact_3_sources"])))
    body = "\n".join(parts); body = body.replace("{RT}", str(read_time(body)))
    title = _fmt(T["title"], t=t, y=y)
    crumbs = [(u["home"], f"{P}/{lang}/"), (_fmt(T["site"], f=f), f"{P}/{lang}/{fr}/"), (t, f"{P}/{lang}/{fr}/{sl}/")]
    vg = {"@type": "VideoGame", "@id": canon + "#game", "name": t, "alternateName": [x for x in [r["title"], aka] if x and x != t] or None, "url": canon, "inLanguage": lang,
          "description": lead[0], "genre": gp or None, "gamePlatform": [x.strip() for x in re.split(r"[,/;]", r["platforms_original"]) if x.strip()] or None,
          "author": {"@type": "Organization", "name": r["developer"]} if r["developer"] else None, "publisher": {"@type": "Organization", "name": r["publisher"]} if r["publisher"] else None,
          "datePublished": y or None, "image": [i["abs"] for i in imgs] or None, "isPartOf": {"@type": "VideoGameSeries", "name": f}, "sameAs": r["wikipedia_url"] or None}
    vg = {k: v for k, v in vg.items() if v}
    art = {"@type": "Article", "headline": title.split(" | ")[0], "about": {"@id": canon + "#game"}, "author": {"@id": f"{BASE}/#ray"}, "publisher": {"@id": f"{BASE}/#org"},
           "dateModified": TODAY.isoformat(), "mainEntityOfPage": canon, "image": [i["abs"] for i in imgs], "inLanguage": lang, "isBasedOn": f"{BASE}/{fr}/{sl}/"}
    html_out = page(title, clip(lead[0]), canon, body, crumbs, og_img=c1, kind="article", graph=[vg, art, faq_ld(qa)], section="series", article=True, images=imgs, lang=lang)
    write(os.path.join(OUT, lang, fr, sl, "index.html"), html_out)
    reg(t, canon, f"{f} · {LANG_NAMES[lang]}", r["title"], 0); addpage("lang:" + lang, canon, imgs)

def L_hub(lang, L, fr, rows, groups, tops):
    u = ui(lang); f = LF(lang, fr); T = L["tpl"]; n = len(rows); canon = lurl(lang, f"/{fr}/")
    h1 = _fmt(T["site"], f=f)
    lead = [_fmt(x, f=f, n=n) for x in T["hub_lead"]]
    ic = card(f"media/cards/{lang}/{fr}/index.webp", f"{h1}: {_fmt(u['games_n'], n=n)}", h1)
    imgs = [i for i in [ic] + L_pool(lang, FRPOOL[fr], "index" + fr + lang, 2) if i]
    qa = hub_qa(lang, fr, n)
    chips = "".join(f"<a class='chip sel' href='{P}/{fr}/{slugify(s)}/' hreflang='en'>{E(s)}</a>" for s in groups)
    body = (f"<h1>{E(h1)}</h1>" + byline(lang, f"gh-{lang}-{fr}-hub", rt=False) + blurb("p", lead, cls="lead blurb") + gallery(imgs, _fmt(u["gallery"], t=f)) +
            qa_html(qa) + key_table(lang, L, fr, rows) +
            (f"<section class='reveal'><h2>{E(_fmt(u['top_games'], f=f))}</h2><div class='grid'>" + "".join(L_game_tile(lang, L, fr, x) for x in tops) + "</div></section>" if tops else "") +
            follow_box([_fmt(x, x=f) for x in L["follow"]], lang) +
            f"<section class='reveal'><h2>{E(_fmt(u['series_en'], f=f))}</h2><div class='subnav'>{chips}</div><p><a class='btn ghost sel' href='{P}/{fr}/' hreflang='en'>{E(_fmt(u['all_en'], f=f, n=n))}</a></p></section>")
    title = _fmt(T["hub_title"], f=f, aka=(f" ({L['aka'][fr]})" if L.get("aka", {}).get(fr) else ""))
    crumbs = [(u["home"], f"{P}/{lang}/"), (h1, f"{P}/{lang}/{fr}/")]
    cp = {"@type": "CollectionPage", "name": h1, "url": canon, "inLanguage": lang, "about": {"@type": "VideoGameSeries", "name": f},
          "hasPart": [{"@type": "WebPage", "name": L["games"][x["slug"]]["t"], "url": lurl(lang, f"/{fr}/{x['slug']}/")} for x in tops]}
    write(os.path.join(OUT, lang, fr, "index.html"), page(title, clip(lead[0]), canon, body, crumbs, og_img=ic, graph=[cp, faq_ld(qa)], section="series", images=imgs, lang=lang))
    reg(h1, canon, f"{LANG_NAMES[lang]} · {_fmt(u['games_n'], n=n)}", "", 1); addpage("lang:" + lang, canon, imgs)

def L_home(lang, L, fr_counts, tops_by_fr):
    u = ui(lang); H = L["home"]; T = L["tpl"]; canon = lurl(lang, "/")
    hc = card(f"media/cards/{lang}/home.webp", H["title"].split(":")[0] + " · Ray", "RR Plays Network")
    imgs = [i for i in [hc] + L_pool(lang, ["switch2"], "home" + lang, 2) if i]
    tiles = []
    for fr, m in FR.items():
        ic = card(f"media/cards/{lang}/{fr}/index.webp", "")
        tiles.append(tile(f"{P}/{lang}/{fr}/", _fmt(T["site"], f=LF(lang, fr)), LF(lang, fr), [_fmt(x, f=LF(lang, fr), n=fr_counts[fr]) for x in u["tile_hub"]], n=_fmt(u["games_n"], n=fr_counts[fr]), fr=fr, img=ic))
    picks = [L_game_tile(lang, L, fr, x) for fr in FR for x in tops_by_fr.get(fr, [])[:2]]
    nl = L["newsletter"]
    body = [f"<section class='hero'><h1>{E(H['h1'])} <span class='accent'>{E(H['h1b'])}</span></h1>", blurb("p", H["lead"], cls="lead blurb"), "</section>", gallery(imgs, "RR Plays Network"),
            f"<section class='reveal' id='series'><h2>{E(H['series_h'])}</h2><div class='grid wide'>" + "".join(tiles) + "</div></section>",
            f"<section class='reveal'><h2>{E(H['picks_h'])}</h2><div class='grid'>" + "".join(picks) + "</div></section>",
            follow_box([_fmt(x, x="Nintendo") for x in L["follow"]], lang),
            f"<section class='reveal'><h2>{E(u['news'])}</h2><div class='panel'>" + blurb("p", L["newsindex"]["lead"]) + f"<p><a class='btn sel' href='{P}/{lang}/news/'>{E(L['newsindex']['h1'])}</a></p></div></section>",
            f"<section class='reveal'><h2>Switch 2 Sunday</h2><div class='panel'>" + blurb("p", nl["lead"]) + f"<p><a class='btn sel' href='{P}/{lang}/newsletter/'>{E(u['sw_more'])}</a></p></div></section>",
            f"<section class='reveal'><h2>{E(H['about_h'])}</h2><div class='panel'><p>{E(H['about'])}</p><p>{E(H['en_note'])} <a href='{P}/' hreflang='en' lang='en'>RR Plays Network (English)</a></p></div></section>"]
    write(os.path.join(OUT, lang, "index.html"), page(H["title"], clip(H["lead"][0]), canon, "\n".join(body), [(u["home"], f"{P}/{lang}/")], og_img=hc, section="home", images=imgs, lang=lang))
    reg(H["title"].split(":")[0] + f" · {LANG_NAMES[lang]}", canon, LANG_NAMES[lang], "", 1); addpage("lang:" + lang, canon, imgs)

def L_newsletter(lang, L):
    u = ui(lang); N = L["newsletter"]; canon = lurl(lang, "/newsletter/")
    nc = card(f"media/cards/{lang}/newsletter.webp", f"Switch 2 Sunday · {N['lead'][1]}", "Switch 2 Sunday")
    imgs = [i for i in [nc] + L_pool(lang, ["family", "switch2"], "newsletter" + lang, 2) if i]
    body = ["<h1>Switch 2 <span class='accent'>Sunday</span></h1>", blurb("p", N["lead"], cls="lead blurb"), gallery(imgs, "Switch 2 Sunday"),
            f"<section class='reveal' id='subscribe'><h2>{E(N['sub_h'])}</h2><div class='panel'><p>{E(N['sub'])}</p>" + nl_form(N['btn']) + f"<p><a class='btn ghost sel' href='{P}/newsletter/feed.xml'>{E(N['rss'])}</a></p><p class='sources'>{E(N['consent'])}</p></div></section>",
            follow_box([_fmt(x, x="Switch 2") for x in L["follow"]], lang)]
    write(os.path.join(OUT, lang, "newsletter", "index.html"), page(N["title"], clip(N["lead"][0]), canon, "\n".join(body), [(u["home"], f"{P}/{lang}/"), (u["newsletter"], f"{P}/{lang}/newsletter/")],
          og_img=nc, graph=[{"@type": "CollectionPage", "name": "Switch 2 Sunday", "url": canon, "inLanguage": lang, "author": {"@id": f"{BASE}/#ray"}}], section="newsletter", feed=f"{P}/newsletter/feed.xml", feed_title="Switch 2 Sunday", images=imgs, lang=lang))
    addpage("lang:" + lang, canon, imgs)

def L_news(lang, L, news_counts):
    u = ui(lang); N = L["newsindex"]; canon = lurl(lang, "/news/")
    nc = card(f"media/cards/{lang}/news.webp", f"{N['h1']} · {u['news']}", N['h1'])
    imgs = [i for i in [nc] + L_pool(lang, ["switch2", "family"], "news" + lang, 2) if i]
    tiles = "".join(tile(f"{P}/news/{s}/", L["topics"].get(s, n), u["news_kicker"], [_fmt(x, n=L["topics"].get(s, n)) for x in u["topic_tile"]], n=f"{news_counts.get(s, 0)}") for s, n in NEWS.items())
    body = [f"<h1>{E(N['h1'])}</h1>", blurb("p", N["lead"], cls="lead blurb"), f"<p class='sources'>{E(N['note'])}</p>", gallery(imgs, N['h1']),
            f"<section class='reveal'><h2>{E(N['topics_h'])}</h2><div class='grid'>{tiles}</div></section>", follow_box([_fmt(x, x="Nintendo") for x in L["follow"]], lang)]
    write(os.path.join(OUT, lang, "news", "index.html"), page(N["title"], clip(N["lead"][0]), canon, "\n".join(body), [(u["home"], f"{P}/{lang}/"), (u["news"], f"{P}/{lang}/news/")], og_img=nc, section="news", images=imgs, lang=lang))
    addpage("lang:" + lang, canon, imgs)

def build_lang(lang, fr_counts, groups_by_fr, news_counts):
    L = I18N[lang]; tops_by_fr = {}
    for fr in FR:
        rows = load(fr); bys = {r["slug"]: r for r in rows}
        tops = [bys[s] for s in TOP.get(fr, []) if s in bys and f"/{fr}/{s}/" in LOC_PATHS]
        tops_by_fr[fr] = tops
        for r in tops: L_game(lang, L, fr, r, tops)
        L_hub(lang, L, fr, rows, groups_by_fr[fr], tops)
    L_home(lang, L, fr_counts, tops_by_fr); L_newsletter(lang, L); L_news(lang, L, news_counts)
    write(os.path.join(OUT, lang, "sitemap.xml"), sitemap(PAGES.get("lang:" + lang, [])))
    return len(PAGES.get("lang:" + lang, []))

# ---------------- llms.txt and robots ----------------
SEARCH_BOTS = ["Googlebot", "Bingbot", "DuckDuckBot", "YandexBot", "Applebot"]
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "ClaudeBot", "Claude-SearchBot", "Google-Extended", "Applebot-Extended", "CCBot"]

def robots_txt():
    out = ["# RR Plays Network: all search engines and AI search crawlers welcome.", "User-agent: *", "Allow: /", ""]
    for b in SEARCH_BOTS + AI_BOTS: out += [f"User-agent: {b}", "Allow: /", ""]
    out += [
        f"Sitemap: {BASE}/sitemap_index.xml",
        f"Sitemap: {BASE}/sitemap.xml",
        f"Sitemap: {BASE}/sitemap-news.xml",
        f"Sitemap: {BASE}/sitemap-videos.xml",
        f"Sitemap: {BASE}/sitemap-images.xml",
    ]
    return "\n".join(out) + "\n"

def build_llms(rows_by_fr, fr_counts):
    total = sum(fr_counts.values()); day = TODAY.strftime("%Y-%m-%d")
    head = [f"# RR Plays Network", "",
            f"> All-ages Nintendo fan guides by Ray (@RRendalsvik on X): {total} games across Pokémon, Mario, Donkey Kong, Kirby, Metroid, Mega Man and Castlevania, with release years, original platforms, genres, developers, fun facts and Nintendo Switch / Switch 2 play tips. Unofficial fan site, not affiliated with Nintendo.", "",
            f"Updated {day}. Each game page lists its sources at the bottom. Guides are also available in " + ", ".join(LANG_NAMES[l] for l in LANGS) + ".", ""]
    a = head + ["## Series guides"]
    for fr, m in FR.items(): a.append(f"- [{m['site']}]({BASE}/{fr}/): every {m['name']} game ({fr_counts[fr]}), with release dates, facts and Switch tips")
    a += ["", "## Quick answers"]
    for fr in FR:
        for q, ans in hub_qa("en", fr, fr_counts[fr]): a.append(f"- {q} {ans} ({BASE}/{fr}/)")
    a += ["", "## Popular game pages"]
    for fr in FR:
        bys = {r["slug"]: r for r in rows_by_fr[fr]}
        for s in TOP.get(fr, []):
            if s in bys: a.append(f"- [{bys[s]['title']}]({BASE}/{fr}/{s}/): {year(bys[s])}, {bys[s]['platforms_original']}, {bys[s]['genre']}")
    a += ["", "## Other languages"] + [f"- [{LANG_NAMES[l]}]({BASE}/{l}/)" for l in LANGS]
    a += ["", "## News and newsletter", f"- [RR Plays Newsstand]({BASE}/news/): Nintendo news by topic, each headline links to its original source", f"- [Switch 2 Sunday]({BASE}/newsletter/): Ray's free weekly Nintendo newsletter",
          f"- [Ray on X](https://x.com/RRendalsvik): live Nintendo streams and polls", "", "## Optional", f"- [Full game list for language models]({BASE}/llms-full.txt)", f"- [Sitemap]({BASE}/sitemap.xml)"]
    write(os.path.join(OUT, "llms.txt"), "\n".join(a) + "\n")
    b = head[:]
    for fr, m in FR.items():
        b += [f"## {m['name']} ({fr_counts[fr]} games)", f"Guide: {BASE}/{fr}/", ""]
        for q, ans in hub_qa("en", fr, fr_counts[fr]): b += [f"### {q}", ans, ""]
        b.append("### Games")
        for r in rows_by_fr[fr]:
            facts = " ".join(v.strip() for v in (r["fun_fact_1"], r["fun_fact_2"]) if (v or "").strip() and not NEG.search(v))
            sw = (r["switch_availability"] or "").strip()
            b.append(f"- {r['title']} ({year(r) or 'n/a'}) | {r['platforms_original']} | {r['genre']} | {r['developer']} | {BASE}/{fr}/{r['slug']}/" + (f" | Switch: {sw}" if sw else "") + (f" | {facts}" if facts else ""))
        b.append("")
    write(os.path.join(OUT, "llms-full.txt"), "\n".join(b) + "\n")


# ---------------- GoatCounter visitor stats (free, no cookies) ----------------
GC_SCRIPT = '<script defer src="/rr-plays-network/assets/rr-cookies.js?v=20261227" data-rr-gc="https://rrplays.goatcounter.com/count"></script>'
X_LINK_RE = re.compile(r"""<a\b[^>]*?href=(["'])https://(?:x|twitter)\.com/(?:RRendalsvik/?|intent/follow\?[^"']*)\1[^>]*>""", re.I)
def _gc_section(tag, before):
    if 'class="pill"' in tag: return "header"
    if 'class="cta"' in tag: return "follow-box"
    if 'class="btn' in tag: return "button"
    if "s2s-" in tag: return "newsletter"
    if "byline" in before[-160:]: return "byline"
    tail = before.rstrip()
    if 'rel="me noopener"' in tag or tail.endswith("<li>"): return "footer-accounts"
    if re.search(r"</p>\s*<p>$", tail): return "footer-note"
    return "content"
# ---------------- journeys (conversion, activation, retention) ----------------
# assets/journey.js is loaded by assets/site.js after the page settles. This pass only keeps the static
# hooks it upgrades in place (so nothing jumps) and the small redirects that keep every crosslink alive.
STARTER_HOOK = ("<section class='reveal' id='starter' data-starter><div class='panel'><h2>Your Nintendo Starter Pack</h2>"
                "<p>Three quick taps, a whole network that feels made for you: pick where you play, the series that makes you smile and what would make your day, "
                "and get the right guides, release dates and deals in one friendly path.</p>"
                f"<p><a class='btn sel' href='{P}/start/'>Build my Starter Pack</a></p></div></section>")
JOURNEY_REDIRECTS = {"mario": ("/mario/news/", "Mario News"), "donkey-kong": ("/donkey-kong/news/", "Donkey Kong News"),
                     "mega-man": ("/trending/mega-man/", "Mega Man trending now"), "castlevania": ("/trending/castlevania/", "Castlevania trending now")}
def journey_pass():
    """Idempotent; runs at the end of goatcounter_pass(), so every build path (full, --news-only, systems, trending) keeps it."""
    home = os.path.join(OUT, "index.html")
    if os.path.exists(home):
        s = open(home, encoding="utf-8").read()
        if "data-starter" not in s and "<section class='reveal' id='series'>" in s:
            s = s.replace("<section class='reveal' id='series'>", STARTER_HOOK + "\n<section class='reveal' id='series'>", 1)
            open(home, "w", encoding="utf-8").write(s)
    for fr, (target, label) in JOURNEY_REDIRECTS.items():
        if not os.path.exists(os.path.join(OUT, "news", fr, "index.html")) and os.path.exists(os.path.join(OUT, target.strip("/"), "index.html")):
            redirect_page(f"news/{fr}", target, label)

def goatcounter_pass():
    """Add the GoatCounter script to every page and mark every X follow link as a click event.
    Idempotent, and runs after every build (including the 6-hourly news refresh)."""
    pages = tagged = 0
    for f in glob.glob(os.path.join(OUT, "**", "*.html"), recursive=True):
        s = open(f, encoding="utf-8").read()
        if "</body>" not in s: continue
        orig = s
        rel = os.path.relpath(f, OUT).replace(os.sep, "/")
        page_path = "/rr-plays-network/" + (rel[:-len("index.html")] if rel.endswith("index.html") else rel)
        spans = []
        for m in X_LINK_RE.finditer(s):
            tag = m.group(0)
            if "data-goatcounter-click" in tag: continue
            sec = _gc_section(tag, s[:m.start()])
            spans.append((m.start(), m.end(), tag[:-1].rstrip() + f' data-goatcounter-click="x-follow-{sec}" data-goatcounter-referrer="{html.escape(page_path)}">'))
            tagged += 1
        for a, b, new in reversed(spans): s = s[:a] + new + s[b:]
        if "gc.zgo.at/count.js" not in s and "data-rr-gc" not in s:  # consent-gated GoatCounter loader carries data-rr-gc
            i = s.rfind("</body>")
            s = s[:i] + GC_SCRIPT + "\n" + s[i:]
        if s != orig:
            open(f, "w", encoding="utf-8").write(s); pages += 1
    print("goatcounter: pages updated", pages, "x follow links tagged", tagged)
    journey_pass()

def main():
    only_news = "--news-only" in sys.argv
    arch_path = os.path.join(HERE, "news-archive.json")
    archive = json.load(open(arch_path)) if os.path.exists(arch_path) else {}
    manifest = []
    os.makedirs(OUT, exist_ok=True)
    if not only_news:
        for dname in list(FR) + ["news", "newsletter", "fan-wire"] + LANGS:
            p = os.path.join(OUT, dname)
            if dname == "newsletter" and os.path.isdir(os.path.join(p, "issues")):
                # keep the newsletter issue previews (newsletter/issues/*.fragment.html) across full rebuilds
                _keep = os.path.join(HERE, ".newsletter-issues-keep")
                if os.path.isdir(_keep): shutil.rmtree(_keep)
                shutil.copytree(os.path.join(p, "issues"), _keep)
            if os.path.isdir(p): shutil.rmtree(p)
            if dname == "newsletter":
                _keep = os.path.join(HERE, ".newsletter-issues-keep")
                if os.path.isdir(_keep):
                    os.makedirs(p, exist_ok=True)
                    shutil.copytree(_keep, os.path.join(p, "issues"))
                    shutil.rmtree(_keep)
    fr_counts = {fr: len(load(fr)) for fr in FR}
    groups_by_fr = {}
    for fr in FR:
        g = {}
        for r in load(fr): g.setdefault(r["subseries"], []).append(r)
        groups_by_fr[fr] = g
    if not only_news:
        for fr in FR: build_franchise(fr, manifest)
    news_counts = {}
    for s, n in NEWS.items():
        c, b, imgs, lm = build_news(s, f"{n} News · RR Plays Newsstand", [s], f"gh-news-{s}", archive=archive, name=n, pool=NEWSPOOL.get(s, "switch2")); news_counts[s] = c
    for fr, m in FR.items():
        if m["feeds"] and not news_dup(fr):
            c, b, imgs, lm = build_news(fr, f"{m['name']} News · {m['site']}", m["feeds"], f"gh-{fr}-news", m["accent"], m["accent2"], path=f"{fr}/news", archive=archive, name=m["name"], pool=FRPOOL[fr][0], fr=fr)
            if not only_news: addpage(fr, b, imgs, lm)
    build_news_index(news_counts)
    build_newsletter(archive)
    write_all_news(archive)
    for fr in FR:
        d = news_dup(fr)
        if d and os.path.exists(os.path.join(OUT, "news", d, "feed.xml")):
            os.makedirs(os.path.join(OUT, fr, "news"), exist_ok=True)
            shutil.copyfile(os.path.join(OUT, "news", d, "feed.xml"), os.path.join(OUT, fr, "news", "feed.xml"))
    home_imgs = build_root(fr_counts, news_counts, groups_by_fr, archive)
    ft_url, ft_imgs = build_toolkit()
    from tools.niche_and_quiz import run_niche_and_quiz_pass
    niche_urls, quiz_url, quiz_imgs = run_niche_and_quiz_pass(sys.modules[__name__])
    from tools.gear_hub import run_gear_hub_pass
    run_gear_hub_pass(sys.modules[__name__])
    from tools.solar_comedy_blogs import main as run_solar_comedy_pass
    run_solar_comedy_pass()
    from tools.storefronts_2027 import main as run_storefronts_pass
    run_storefronts_pass()
    json.dump(archive, open(arch_path, "w"), indent=0)
    if only_news:
        goatcounter_pass()
        print("news refreshed", news_counts); return
    lang_counts = {l: build_lang(l, fr_counts, groups_by_fr, news_counts) for l in LANGS}
    build_llms({fr: load(fr) for fr in FR}, fr_counts)
    for fr in FR:
        write(os.path.join(OUT, fr, "sitemap.xml"), sitemap(PAGES.get(fr, [])))
    write(os.path.join(OUT, "sitemap-pages.xml"), sitemap([(BASE + "/", TODAY.strftime("%Y-%m-%d"), home_imgs), (ft_url, TODAY.strftime("%Y-%m-%d"), ft_imgs), (BASE + "/support/", TODAY.strftime("%Y-%m-%d"), [])]))
    sms = [f"{BASE}/sitemap-pages.xml"] + [f"{BASE}/{fr}/sitemap.xml" for fr in FR] + [f"{BASE}/news/sitemap.xml", f"{BASE}/newsletter/sitemap.xml"] + [f"{BASE}/{l}/sitemap.xml" for l in LANGS] + [f"{BASE}/image-sitemap.xml"]
    write(os.path.join(OUT, "sitemap.xml"), '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<sitemap><loc>{u}</loc><lastmod>{TODAY.strftime('%Y-%m-%d')}</lastmod></sitemap>\n" for u in sms) + "</sitemapindex>\n")
    write(os.path.join(OUT, "image-sitemap.xml"), sitemap([(u, TODAY.strftime("%Y-%m-%d"), im) for u, im in SEEN_IMG.items() if im]))
    write(os.path.join(OUT, "robots.txt"), robots_txt())
    write(os.path.join(OUT, ".nojekyll"), "")
    ol = [(m["site"], f"{BASE}/{fr}/feed.xml") for fr, m in FR.items()] + [(f"{n} News", f"{BASE}/news/{s}/feed.xml") for s, n in NEWS.items()] + [(f"{m['name']} News", f"{BASE}/{fr}/news/feed.xml") for fr, m in FR.items() if m["feeds"] and not news_dup(fr)] + [("Switch 2 Sunday", f"{BASE}/newsletter/feed.xml")]
    write(os.path.join(OUT, "opml.xml"), '<?xml version="1.0" encoding="UTF-8"?>\n<opml version="2.0"><head><title>RR Plays Network feeds by Ray</title></head><body>' + "".join(f'<outline type="rss" text="{E(t)}" title="{E(t)}" xmlUrl="{u}"/>' for t, u in ol) + "</body></opml>\n")
    redirect_page("fan-wire", "/news/", "RR Plays Newsstand", noindex=True)
    for fr in FR:
        if news_dup(fr): redirect_page(f"{fr}/news", f"/news/{news_dup(fr)}/", f"{FR[fr]['name']} News")
    redirect_page("news/fan-wire", "/news/", "RR Plays Newsstand", noindex=True)
    build_404()
    REGISTRY.sort(key=lambda x: -x["p"])
    write(os.path.join(OUT, "search.json"), json.dumps(REGISTRY, ensure_ascii=False, separators=(",", ":")))
    if manifest: json.dump(manifest, open(os.path.join(HERE, "tools", "manifest.json"), "w"), indent=0)
    goatcounter_pass()
    print("built", fr_counts, news_counts, "langs", lang_counts, "pages", sum(len(v) for v in PAGES.values()))

def systems_pass():
    """Systems layer (tools/systems_site.py): data API, deals, releases, anniversaries, answers, follow page, feeds."""
    f = os.path.join(HERE, "tools", "systems_site.py")
    if os.path.exists(f):
        import subprocess; subprocess.run([sys.executable, f], check=False)

def trending_pass():
    """Trending now layer (tools/trending.py): radar-driven trending pages, home/franchise crosslinks, sitemap and RSS."""
    f = os.path.join(HERE, "tools", "trending.py")
    if os.path.exists(f):
        import subprocess; subprocess.run([sys.executable, f], check=False)

def title_pass():
    """Short English page titles (tools/title_pass.py); runs last so it also covers the systems and trending layers."""
    f = os.path.join(HERE, "tools", "title_pass.py")
    if os.path.exists(f):
        import subprocess; subprocess.run([sys.executable, f], check=False)


def videos_hub_pass():
    """Upgrade /videos/index.html with zero-CLS interactive Switch 2 Video Hub, explicit img dims, and VideoObject JSON-LD."""
    vm = _load_json_safe("api/videos-manifest.json", {})
    vids = vm.get("videos", [])
    if not vids:
        return
    filter_defs = [
        ("all", "All"), ("nintendo-direct", "Nintendo Direct"), ("switch-2-hardware", "Switch 2 Hardware"),
        ("studio-videos", "Studio Videos"), ("official-trailers", "Official Trailers"),
        ("mario", "Mario"), ("zelda", "Zelda"), ("pokemon", "Pokémon"), ("metroid", "Metroid"), ("deals", "Deals"),
    ]
    fbtns = "".join(f"<button class='chip' type='button' data-filter='{k}' aria-pressed='{'true' if k == 'all' else 'false'}'>{E(lbl)}</button>" for k, lbl in filter_defs)
    vcards, v_ld = [], []
    for idx, v in enumerate(vids):
        dur_s = int(round(float(v.get("duration_sec", 60))))
        mm, ss = divmod(dur_s, 60)
        dur_txt = f"{mm:02d}:{ss:02d}"
        dur_iso = f"PT{mm}M{ss}S"
        t = v.get("title", "Switch 2 Briefing")
        poster = v.get("poster_url", f"{P}/media/cards/home.webp")
        media = v.get("media_url", "")
        pub = v.get("published_date", TODAY.strftime("%Y-%m-%d"))
        cat = v.get("category", "Switch 2")
        ld_attr = "loading='eager' fetchpriority='high'" if idx == 0 else "loading='lazy'"
        vcards.append(
            f"<article class='ea-video-card ea-card' data-tags='{E(_showcase_tags(t, cat))}'>"
            "<div class='ea-video-media'>"
            f"<button class='ea-vfacade' type='button' data-video-type='mp4' data-src='{E(media)}' data-poster='{E(poster)}' data-title='{E(t)}' aria-label='Play video: {E(t)}'>"
            f"<img src='{E(poster)}' width='1280' height='720' {ld_attr} decoding='async' alt='{E(t)}'>"
            "<span class='ea-vpill studio'>Studio Briefing</span>"
            f"<span class='ea-duration'>{dur_txt}</span>"
            "<span class='ea-play-medallion' aria-hidden='true'><svg viewBox='0 0 24 24' width='22' height='22' fill='currentColor'><path d='M8 5v14l11-7z'/></svg></span>"
            "</button></div>"
            f"<div class='ea-vbody'><span class='ea-kicker'>{E(cat)}</span><h3>{E(t)}</h3>"
            f"<div class='ea-vfoot'><time class='ea-meta' datetime='{E(pub)}'>{E(pub)}</time><a href='{E(media)}' download>MP4 &rarr;</a></div></div></article>"
        )
        v_ld.append({
            "@type": "VideoObject",
            "name": t,
            "description": f"{t} — proof-first Switch 2 video briefing by Ray ({cat}, {pub}).",
            "thumbnailUrl": [v.get("poster_url_abs", f"{BASE}/media/cards/home.jpg")],
            "uploadDate": f"{pub}T18:00:00+01:00",
            "duration": dur_iso,
            "contentUrl": v.get("media_url_abs", ""),
            "publisher": {"@id": f"{BASE}/#org"},
            "inLanguage": "en",
            "isFamilyFriendly": True,
        })
    body = (
        "<section class='hero'>"
        "<span class='ea-kicker'>60fps Studio Briefings &amp; Official Nintendo Directs</span>"
        "<h1>Switch 2 Video Hub <span class='accent'>&amp; Official Trailers</span></h1>"
        "<p class='lead'>Play Ray's proof-first Switch 2 video briefings inline with zero layout shift, or browse verified official Nintendo trailers without leaving the page.</p>"
        "</section>"
        "<section class='ea-showcase' aria-labelledby='videos-hub-h' data-ea-showcase data-yt-limit='18'>"
        f"<div class='ea-showcase-head'><h2 id='videos-hub-h'>All Switch 2 Videos &amp; Directs</h2><a class='btn ghost' href='{P}/guides/watch/'>Watch Companion Guides &rarr;</a></div>"
        f"<div class='ea-filter-bar' role='toolbar' aria-label='Filter Switch 2 videos'>{fbtns}</div>"
        f"<p class='vh' role='status' aria-live='polite' data-ea-status>Showing {len(vcards)} Switch 2 items</p>"
        "<div class='ea-showcase-grid'>" + "".join(vcards) + "</div></section>"
    )
    vc = card("media/cards/home.webp", "RR Plays Switch 2 Video Hub by Ray")
    cp = {"@type": "CollectionPage", "name": "Switch 2 Video Hub", "url": f"{BASE}/videos/"}
    write(os.path.join(OUT, "videos", "index.html"), page(
        "Nintendo News Videos & Official Direct Broadcasts | RR Plays",
        "Watch official Nintendo Direct streams, Switch 2 trailers, and Ray's proof-first 60fps Nintendo news video briefings in one ad-free hub.",
        f"{BASE}/videos/", body, [("Home", f"{P}/"), ("Videos", f"{P}/videos/")],
        og_img=vc, graph=[cp] + v_ld, section="videos", feed=f"{P}/videos/feed.xml"
    ))

def niches_only_pass():
    from tools.niche_and_quiz import run_niche_and_quiz_pass
    niche_urls, quiz_url, quiz_imgs = run_niche_and_quiz_pass(sys.modules[__name__])
    from tools.carousel_and_embeds import run_carousel_and_embeds_pass
    run_carousel_and_embeds_pass()
    goatcounter_pass()
    print("built niches+quiz:", len(niche_urls), "hubs +", quiz_url)

if __name__ == "__main__":
    if "--niches-only" in sys.argv:
        niches_only_pass()
        sys.exit(0)
    main()
    systems_pass()
    trending_pass()
    videos_hub_pass()
    from tools.carousel_and_embeds import run_carousel_and_embeds_pass
    run_carousel_and_embeds_pass()
    title_pass()
