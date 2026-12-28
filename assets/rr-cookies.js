/* RR Plays cookie consent (redesign copy, 2026-12-27).
   - Necessary cookies: rr-consent (your choice) and rr-lang (language preference mirror). Always allowed.
   - Optional preference cookies (rr-theme, rr-sfx): only after the visitor allows Preferences.
   - Traffic analytics (GoatCounter): pages carry it as <script type="text/plain" data-rr-gc="...">; it is
     loaded only after the visitor allows Analytics. Nothing is sent to GoatCounter before that.
   - No fingerprinting, no ad cookies, no cross-site trackers. Choices are recorded in the rr-consent cookie
     and in localStorage (rr-consent, rr-consent-log). */
(function () {
  "use strict";
  if (window.__rrCookies) return;
  window.__rrCookies = true;
  var d = document, h = d.documentElement, W = window;
  var R = (h.dataset.root || "/rr-plays-network").replace(/\/$/, "");
  var VERSION = 1, DAYS = 182;

  var T = {
    en: { title: "Cookies on RR Plays", body: "A few necessary cookies remember your language and this choice. With your OK, optional cookies remember preferences like day or night mode, and privacy-friendly GoatCounter counts visits so Ray can see which guides help most. No ads, no fingerprinting, and you can change your mind anytime.", accept: "Accept all", reject: "Reject optional", customize: "Customize", save: "Save my choices", necessary: "Necessary", necessaryD: "Keeps your language choice and remembers this cookie decision. Always on.", prefs: "Preferences", prefsD: "Remembers optional display choices, like day or night mode and select sounds.", analytics: "Traffic analytics", analyticsD: "Lets GoatCounter count visits and popular pages in aggregate. It sets no cookies of its own.", always: "Always on", settings: "Cookie settings", policy: "Privacy details", status: "Your current choice:", stAll: "all optional cookies allowed", stNone: "only necessary cookies", stSome: "custom choices", stUndecided: "not chosen yet" },
    af: { title: "Koekies op RR Plays", body: "'n Paar noodsaaklike koekies onthou jou taal en hierdie keuse. Met jou toestemming onthou opsionele koekies voorkeure soos dag- of nagmodus, en die privaatheidsvriendelike GoatCounter tel besoeke sodat Ray kan sien watter gidse die meeste help. Geen advertensies, geen vingerafdrukke nie, en jy kan enige tyd van plan verander.", accept: "Aanvaar alles", reject: "Verwerp opsionele", customize: "Pas aan", save: "Stoor my keuses", necessary: "Noodsaaklik", necessaryD: "Hou jou taalkeuse en onthou hierdie koekiebesluit. Altyd aan.", prefs: "Voorkeure", prefsD: "Onthou opsionele vertoonkeuses, soos dag- of nagmodus en klanke.", analytics: "Verkeerstatistiek", analyticsD: "Laat GoatCounter besoeke en gewilde bladsye saamgevat tel. Dit stel self geen koekies nie.", always: "Altyd aan", settings: "Koekie-instellings", policy: "Privaatheidsbesonderhede", status: "Jou huidige keuse:", stAll: "alle opsionele koekies toegelaat", stNone: "slegs noodsaaklike koekies", stSome: "pasgemaakte keuses", stUndecided: "nog nie gekies nie" },
    de: { title: "Cookies auf RR Plays", body: "Ein paar notwendige Cookies merken sich deine Sprache und diese Auswahl. Mit deinem OK merken sich optionale Cookies Vorlieben wie den Tag- oder Nachtmodus, und das datenschutzfreundliche GoatCounter zählt Besuche, damit Ray sieht, welche Guides am meisten helfen. Keine Werbung, kein Fingerprinting, und du kannst es jederzeit ändern.", accept: "Alle akzeptieren", reject: "Optionale ablehnen", customize: "Anpassen", save: "Auswahl speichern", necessary: "Notwendig", necessaryD: "Speichert deine Sprachwahl und diese Cookie-Entscheidung. Immer aktiv.", prefs: "Vorlieben", prefsD: "Merkt sich optionale Anzeigevorlieben wie Tag- oder Nachtmodus und Auswahlklänge.", analytics: "Besuchsstatistik", analyticsD: "Lässt GoatCounter Besuche und beliebte Seiten zusammengefasst zählen. Es setzt selbst keine Cookies.", always: "Immer aktiv", settings: "Cookie-Einstellungen", policy: "Datenschutzdetails", status: "Deine aktuelle Auswahl:", stAll: "alle optionalen Cookies erlaubt", stNone: "nur notwendige Cookies", stSome: "eigene Auswahl", stUndecided: "noch nicht gewählt" },
    es: { title: "Cookies en RR Plays", body: "Unas pocas cookies necesarias recuerdan tu idioma y esta elección. Con tu permiso, las cookies opcionales recuerdan preferencias como el modo día o noche, y GoatCounter, respetuoso con la privacidad, cuenta las visitas para que Ray vea qué guías ayudan más. Sin anuncios, sin huella digital, y puedes cambiar de opinión cuando quieras.", accept: "Aceptar todo", reject: "Rechazar opcionales", customize: "Personalizar", save: "Guardar mis elecciones", necessary: "Necesarias", necessaryD: "Guarda tu idioma y recuerda esta decisión sobre cookies. Siempre activas.", prefs: "Preferencias", prefsD: "Recuerda preferencias opcionales de visualización, como el modo día o noche y los sonidos.", analytics: "Estadísticas de visitas", analyticsD: "Permite que GoatCounter cuente visitas y páginas populares de forma agregada. No instala cookies propias.", always: "Siempre activas", settings: "Configuración de cookies", policy: "Detalles de privacidad", status: "Tu elección actual:", stAll: "todas las cookies opcionales permitidas", stNone: "solo cookies necesarias", stSome: "elecciones personalizadas", stUndecided: "aún sin elegir" },
    fr: { title: "Cookies sur RR Plays", body: "Quelques cookies nécessaires retiennent votre langue et ce choix. Avec votre accord, des cookies facultatifs retiennent des préférences comme le mode jour ou nuit, et GoatCounter, respectueux de la vie privée, compte les visites pour que Ray voie quels guides aident le plus. Pas de publicité, pas de fingerprinting, et vous pouvez changer d'avis à tout moment.", accept: "Tout accepter", reject: "Refuser les facultatifs", customize: "Personnaliser", save: "Enregistrer mes choix", necessary: "Nécessaires", necessaryD: "Conserve votre langue et retient cette décision sur les cookies. Toujours actifs.", prefs: "Préférences", prefsD: "Retient des préférences d'affichage facultatives, comme le mode jour ou nuit et les sons.", analytics: "Mesure d'audience", analyticsD: "Permet à GoatCounter de compter les visites et les pages populaires de façon agrégée. Il ne dépose aucun cookie.", always: "Toujours actifs", settings: "Paramètres des cookies", policy: "Détails de confidentialité", status: "Votre choix actuel :", stAll: "tous les cookies facultatifs autorisés", stNone: "cookies nécessaires uniquement", stSome: "choix personnalisés", stUndecided: "pas encore choisi" },
    it: { title: "Cookie su RR Plays", body: "Pochi cookie necessari ricordano la tua lingua e questa scelta. Con il tuo consenso, i cookie facoltativi ricordano preferenze come la modalità giorno o notte, e GoatCounter, rispettoso della privacy, conta le visite così Ray vede quali guide aiutano di più. Niente pubblicità, niente fingerprinting, e puoi cambiare idea quando vuoi.", accept: "Accetta tutto", reject: "Rifiuta facoltativi", customize: "Personalizza", save: "Salva le mie scelte", necessary: "Necessari", necessaryD: "Mantiene la lingua scelta e ricorda questa decisione sui cookie. Sempre attivi.", prefs: "Preferenze", prefsD: "Ricorda preferenze di visualizzazione facoltative, come la modalità giorno o notte e i suoni.", analytics: "Statistiche di traffico", analyticsD: "Permette a GoatCounter di contare visite e pagine popolari in forma aggregata. Non imposta cookie propri.", always: "Sempre attivi", settings: "Impostazioni cookie", policy: "Dettagli sulla privacy", status: "La tua scelta attuale:", stAll: "tutti i cookie facoltativi consentiti", stNone: "solo cookie necessari", stSome: "scelte personalizzate", stUndecided: "non ancora scelta" },
    ja: { title: "RR Plays の Cookie について", body: "必要最小限の Cookie が、言語とこの選択を記憶します。同意いただいた場合のみ、昼/夜モードなどの設定を任意の Cookie が記憶し、プライバシーに配慮した GoatCounter が訪問数を数えて、Ray がどのガイドが役立っているかを知る手がかりになります。広告やフィンガープリントはなく、いつでも変更できます。", accept: "すべて許可", reject: "任意を拒否", customize: "カスタマイズ", save: "選択を保存", necessary: "必須", necessaryD: "言語の選択とこの Cookie の決定を記憶します。常に有効です。", prefs: "設定", prefsD: "昼/夜モードや選択音など、任意の表示設定を記憶します。", analytics: "アクセス解析", analyticsD: "GoatCounter が訪問数や人気ページを集計します。GoatCounter 自体は Cookie を使用しません。", always: "常に有効", settings: "Cookie 設定", policy: "プライバシーの詳細", status: "現在の選択:", stAll: "任意の Cookie をすべて許可", stNone: "必須 Cookie のみ", stSome: "カスタム設定", stUndecided: "未選択" },
    nb: { title: "Informasjonskapsler på RR Plays", body: "Noen få nødvendige informasjonskapsler husker språket ditt og dette valget. Med ditt samtykke husker valgfrie kapsler innstillinger som dag- eller nattmodus, og det personvernvennlige GoatCounter teller besøk slik at Ray ser hvilke guider som hjelper mest. Ingen reklame, ingen fingeravtrykk, og du kan ombestemme deg når som helst.", accept: "Godta alle", reject: "Avvis valgfrie", customize: "Tilpass", save: "Lagre valgene mine", necessary: "Nødvendige", necessaryD: "Tar vare på språkvalget ditt og husker denne kapselbeslutningen. Alltid på.", prefs: "Innstillinger", prefsD: "Husker valgfrie visningsvalg, som dag- eller nattmodus og lyder.", analytics: "Besøksstatistikk", analyticsD: "Lar GoatCounter telle besøk og populære sider samlet. Den setter ingen egne kapsler.", always: "Alltid på", settings: "Kapselinnstillinger", policy: "Personverndetaljer", status: "Ditt nåværende valg:", stAll: "alle valgfrie kapsler tillatt", stNone: "bare nødvendige kapsler", stSome: "egne valg", stUndecided: "ikke valgt ennå" },
    nl: { title: "Cookies op RR Plays", body: "Een paar noodzakelijke cookies onthouden je taal en deze keuze. Met jouw toestemming onthouden optionele cookies voorkeuren zoals dag- of nachtmodus, en het privacyvriendelijke GoatCounter telt bezoeken zodat Ray ziet welke gidsen het meest helpen. Geen advertenties, geen fingerprinting, en je kunt je keuze altijd aanpassen.", accept: "Alles accepteren", reject: "Optionele weigeren", customize: "Aanpassen", save: "Mijn keuzes opslaan", necessary: "Noodzakelijk", necessaryD: "Bewaart je taalkeuze en onthoudt deze cookiebeslissing. Altijd aan.", prefs: "Voorkeuren", prefsD: "Onthoudt optionele weergavevoorkeuren, zoals dag- of nachtmodus en geluiden.", analytics: "Bezoekersstatistieken", analyticsD: "Laat GoatCounter bezoeken en populaire pagina's samen tellen. Het plaatst zelf geen cookies.", always: "Altijd aan", settings: "Cookie-instellingen", policy: "Privacydetails", status: "Je huidige keuze:", stAll: "alle optionele cookies toegestaan", stNone: "alleen noodzakelijke cookies", stSome: "eigen keuzes", stUndecided: "nog niet gekozen" },
    pl: { title: "Pliki cookie w RR Plays", body: "Kilka niezbędnych plików cookie zapamiętuje Twój język i ten wybór. Za Twoją zgodą opcjonalne pliki cookie zapamiętują preferencje, takie jak tryb dzienny lub nocny, a przyjazny dla prywatności GoatCounter liczy odwiedziny, aby Ray widział, które poradniki pomagają najbardziej. Bez reklam, bez fingerprintingu, a zdanie możesz zmienić w każdej chwili.", accept: "Zaakceptuj wszystkie", reject: "Odrzuć opcjonalne", customize: "Dostosuj", save: "Zapisz moje wybory", necessary: "Niezbędne", necessaryD: "Zachowuje wybrany język i zapamiętuje tę decyzję o plikach cookie. Zawsze włączone.", prefs: "Preferencje", prefsD: "Zapamiętuje opcjonalne ustawienia wyświetlania, takie jak tryb dzienny lub nocny i dźwięki.", analytics: "Statystyki odwiedzin", analyticsD: "Pozwala GoatCounter zbiorczo liczyć odwiedziny i popularne strony. Sam nie zapisuje plików cookie.", always: "Zawsze włączone", settings: "Ustawienia cookie", policy: "Szczegóły prywatności", status: "Twój obecny wybór:", stAll: "wszystkie opcjonalne pliki cookie dozwolone", stNone: "tylko niezbędne pliki cookie", stSome: "własne ustawienia", stUndecided: "jeszcze nie wybrano" },
    "pt-BR": { title: "Cookies no RR Plays", body: "Alguns cookies necessários lembram seu idioma e esta escolha. Com a sua permissão, cookies opcionais lembram preferências como o modo dia ou noite, e o GoatCounter, que respeita a privacidade, conta as visitas para o Ray ver quais guias ajudam mais. Sem anúncios, sem fingerprinting, e você pode mudar de ideia quando quiser.", accept: "Aceitar tudo", reject: "Recusar opcionais", customize: "Personalizar", save: "Salvar minhas escolhas", necessary: "Necessários", necessaryD: "Mantém seu idioma e lembra esta decisão sobre cookies. Sempre ativos.", prefs: "Preferências", prefsD: "Lembra preferências opcionais de exibição, como o modo dia ou noite e os sons.", analytics: "Estatísticas de visitas", analyticsD: "Permite que o GoatCounter conte visitas e páginas populares de forma agregada. Ele não cria cookies próprios.", always: "Sempre ativos", settings: "Configurações de cookies", policy: "Detalhes de privacidade", status: "Sua escolha atual:", stAll: "todos os cookies opcionais permitidos", stNone: "apenas cookies necessários", stSome: "escolhas personalizadas", stUndecided: "ainda não escolhido" },
    ru: { title: "Файлы cookie на RR Plays", body: "Несколько необходимых файлов cookie запоминают ваш язык и этот выбор. С вашего согласия необязательные cookie запоминают настройки, например дневной или ночной режим, а бережный к приватности GoatCounter считает посещения, чтобы Ray видел, какие руководства помогают больше всего. Без рекламы, без цифровых отпечатков, и решение можно изменить в любой момент.", accept: "Принять все", reject: "Отклонить необязательные", customize: "Настроить", save: "Сохранить мой выбор", necessary: "Необходимые", necessaryD: "Сохраняют выбранный язык и это решение о cookie. Всегда включены.", prefs: "Настройки", prefsD: "Запоминают необязательные настройки отображения, например дневной или ночной режим и звуки.", analytics: "Статистика посещений", analyticsD: "Позволяет GoatCounter суммарно считать посещения и популярные страницы. Сам он не устанавливает cookie.", always: "Всегда включены", settings: "Настройки cookie", policy: "Подробнее о конфиденциальности", status: "Ваш текущий выбор:", stAll: "все необязательные cookie разрешены", stNone: "только необходимые cookie", stSome: "свои настройки", stUndecided: "ещё не выбрано" },
    "zh-Hans": { title: "RR Plays 的 Cookie 说明", body: "少量必要的 Cookie 会记住你的语言和这次选择。只有在你同意后，可选 Cookie 才会记住日间或夜间模式等偏好，注重隐私的 GoatCounter 才会统计访问量，帮助 Ray 了解哪些攻略最有帮助。没有广告，不做指纹追踪，你随时可以更改选择。", accept: "全部接受", reject: "拒绝可选", customize: "自定义", save: "保存我的选择", necessary: "必要", necessaryD: "保存你的语言选择并记住这次 Cookie 决定。始终开启。", prefs: "偏好", prefsD: "记住可选的显示偏好，例如日间或夜间模式和选择音效。", analytics: "访问统计", analyticsD: "让 GoatCounter 以汇总方式统计访问量和热门页面。它本身不设置 Cookie。", always: "始终开启", settings: "Cookie 设置", policy: "隐私详情", status: "你当前的选择：", stAll: "已允许所有可选 Cookie", stNone: "仅必要 Cookie", stSome: "自定义选择", stUndecided: "尚未选择" }
  };
  T["es-MX"] = T.es;
  var lang = (h.getAttribute("lang") || "en").trim();
  var L = T[lang] || T[lang.split("-")[0]] || T.en;

  /* ---------- storage helpers ---------- */
  function lsGet(k) { try { return W.localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { W.localStorage.setItem(k, v); } catch (e) {} }
  function getCookie(n) {
    var m = d.cookie.match(new RegExp("(?:^|;\\s*)" + n.replace(/[-.]/g, "\\$&") + "=([^;]*)"));
    return m ? decodeURIComponent(m[1]) : null;
  }
  function setCookie(n, v, days) {
    var s = n + "=" + encodeURIComponent(v) + "; Path=/; Max-Age=" + Math.round(days * 86400) + "; SameSite=Lax";
    if (location.protocol === "https:") s += "; Secure";
    d.cookie = s;
  }
  function delCookie(n) {
    d.cookie = n + "=; Path=/; Max-Age=0; SameSite=Lax" + (location.protocol === "https:" ? "; Secure" : "");
  }

  /* ---------- consent record: "v1.p0.a1.<unix seconds>" ---------- */
  function parse(v) {
    var m = /^v(\d+)\.p([01])\.a([01])\.(\d+)$/.exec(v || "");
    if (!m || +m[1] !== VERSION) return null;
    return { p: m[2] === "1", a: m[3] === "1", t: +m[4] };
  }
  function readConsent() {
    var c = parse(getCookie("rr-consent"));
    if (c) return c;
    c = parse(lsGet("rr-consent"));
    if (c) setCookie("rr-consent", lsGet("rr-consent"), DAYS); /* restore cookie from the local record */
    return c;
  }
  function logChoice(v, how) {
    try {
      var log = JSON.parse(lsGet("rr-consent-log") || "[]");
      if (!Array.isArray(log)) log = [];
      log.push({ choice: v, how: how, at: new Date().toISOString(), page: location.pathname });
      lsSet("rr-consent-log", JSON.stringify(log.slice(-20)));
    } catch (e) {}
  }
  var consent = readConsent();

  /* ---------- necessary: language preference cookie ---------- */
  function syncLang() {
    var stored = lsGet("rr-lang");
    if (stored) { if (getCookie("rr-lang") !== stored) setCookie("rr-lang", stored, 365); }
    else {
      var c = getCookie("rr-lang");
      if (c && /^[A-Za-z-]{2,7}$/.test(c)) lsSet("rr-lang", c);
    }
  }
  syncLang();
  d.addEventListener("click", function (e) {
    var a = e.target && e.target.closest ? e.target.closest("a[data-lang-pick]") : null;
    if (!a) return;
    var code = a.getAttribute("hreflang");
    if (code) setCookie("rr-lang", code, 365);
  }, true);

  /* ---------- optional preference cookies ---------- */
  function applyPrefs() {
    if (consent && consent.p) {
      var th = lsGet("rr-theme"); if (th === "dark" || th === "light") setCookie("rr-theme", th, 365);
      var sx = lsGet("rr-sfx"); if (sx === "1" || sx === "0") setCookie("rr-sfx", sx, 365);
    } else {
      delCookie("rr-theme"); delCookie("rr-sfx");
    }
  }
  d.addEventListener("click", function (e) {
    if (!consent || !consent.p || !e.target || !e.target.closest) return;
    if (e.target.closest("[data-theme-toggle],[data-sfx-toggle]")) setTimeout(applyPrefs, 0);
  }, true);

  /* ---------- analytics: GoatCounter only after consent ---------- */
  function gcHolders() { return [].slice.call(d.querySelectorAll("script[data-rr-gc]")); }
  function loadAnalytics() {
    if (!(consent && consent.a) || W.__rrGcLoaded) return;
    var hs = gcHolders();
    if (!hs.length) return;
    W.__rrGcLoaded = true;
    var s = d.createElement("script");
    s.async = true;
    s.setAttribute("data-goatcounter", hs[0].getAttribute("data-rr-gc"));
    s.src = "https://gc.zgo.at/count.js";
    (d.body || h).appendChild(s);
  }
  /* Safety net: if any GoatCounter tag is still executable, it only runs when analytics is allowed. */
  function guardLiveTags() {
    if (consent && consent.a) return;
    [].slice.call(d.querySelectorAll('script[src*="gc.zgo.at/count.js"]')).forEach(function (s) {
      if (s.type === "text/plain") return;
      s.type = "text/plain";
      if (!s.hasAttribute("data-rr-gc")) s.setAttribute("data-rr-gc", s.getAttribute("data-goatcounter") || "https://rrplays.goatcounter.com/count");
      s.removeAttribute("src");
    });
  }
  guardLiveTags();

  /* ---------- UI ---------- */
  var CSS = "" +
    ".rr-cc{position:fixed;left:16px;right:16px;bottom:16px;z-index:90;max-width:560px;margin:0 auto 0 0;background:#07170F;color:#F7FAF8;border:1px solid #D4AF37;border-radius:14px;box-shadow:0 0 0 3px #040D08,0 0 0 4px rgba(212,175,55,.55),0 18px 40px rgba(0,0,0,.55);padding:18px 18px 16px;font:15px/1.5 inherit}" +
    ".rr-cc:before{content:'';position:absolute;inset:5px;border:1px solid rgba(246,226,153,.28);border-radius:10px;pointer-events:none}" +
    ".rr-cc h2{margin:0 0 6px;font-size:1.1rem;color:#F6E299;letter-spacing:.01em}" +
    ".rr-cc p{margin:0 0 12px;color:#F7FAF8}" +
    ".rr-cc-actions{display:flex;flex-wrap:wrap;gap:8px}" +
    ".rr-cc button{font:inherit;cursor:pointer;border-radius:999px;padding:8px 16px;border:1px solid #D4AF37;background:transparent;color:#F7FAF8}" +
    ".rr-cc button:hover{background:#102C1E}" +
    ".rr-cc button:focus-visible,.rr-cc input:focus-visible,.rr-cc a:focus-visible{outline:2px solid #F6E299;outline-offset:2px}" +
    ".rr-cc button.rr-cc-primary{background:#D4AF37;color:#040D08;font-weight:600}" +
    ".rr-cc button.rr-cc-primary:hover{background:#F6E299}" +
    ".rr-cc-opts{margin:4px 0 12px;display:grid;gap:8px}" +
    ".rr-cc-opt{display:grid;grid-template-columns:auto 1fr;gap:4px 10px;padding:8px 10px;border:1px solid rgba(212,175,55,.45);border-radius:10px;background:#0A1E14}" +
    ".rr-cc-opt strong{color:#F6E299}" +
    ".rr-cc-opt small{grid-column:2;color:#B8CEC0}" +
    ".rr-cc-opt input{width:18px;height:18px;margin-top:3px;accent-color:#D4AF37}" +
    ".rr-cc-links{margin:10px 0 0;font-size:.88rem}" +
    ".rr-cc-links a{color:#F6E299}" +
    ".rr-cc-status{font-size:.9rem;color:#B8CEC0}" +
    "[data-theme='light'] .rr-cc{background:#F5F8F5;color:#081C12;border-color:#9E7B22;box-shadow:0 0 0 3px #FFFFFF,0 0 0 4px rgba(158,123,34,.5),0 18px 40px rgba(4,13,8,.25)}" +
    "[data-theme='light'] .rr-cc h2,[data-theme='light'] .rr-cc-opt strong,[data-theme='light'] .rr-cc-links a{color:#0F3824}" +
    "[data-theme='light'] .rr-cc p{color:#081C12}" +
    "[data-theme='light'] .rr-cc button{color:#081C12;border-color:#9E7B22}" +
    "[data-theme='light'] .rr-cc button:hover{background:#EBF2EC}" +
    "[data-theme='light'] .rr-cc button.rr-cc-primary{background:#0F3824;color:#FFFFFF;border-color:#0F3824}" +
    "[data-theme='light'] .rr-cc-opt{background:#FFFFFF}" +
    ".rr-cookie-settings-row{margin:.6rem 0 0}" +
    ".rr-cookie-settings{font:inherit;cursor:pointer;background:none;border:0;padding:0;color:inherit;text-decoration:underline}" +
    ".rr-cookie-settings-float{position:fixed;left:10px;bottom:10px;z-index:80;background:#07170F;color:#F6E299;border:1px solid #D4AF37;border-radius:999px;padding:6px 12px;text-decoration:none}" +
    "@media (max-width:520px){.rr-cc{left:8px;right:8px;bottom:8px;padding:14px}.rr-cc-actions button{flex:1 1 auto}}";
  function addCSS() {
    if (d.getElementById("rr-cc-css")) return;
    var s = d.createElement("style"); s.id = "rr-cc-css"; s.textContent = CSS;
    (d.head || h).appendChild(s);
  }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }

  var panel = null, lastFocus = null;
  function statusText() {
    if (!consent) return L.stUndecided;
    if (consent.p && consent.a) return L.stAll;
    if (!consent.p && !consent.a) return L.stNone;
    return L.stSome;
  }
  function closePanel() {
    if (panel) { panel.remove(); panel = null; }
    if (lastFocus && lastFocus.focus) { try { lastFocus.focus(); } catch (e) {} }
  }
  function showPanel(customize, fromSettings) {
    addCSS();
    if (panel) panel.remove();
    lastFocus = d.activeElement;
    panel = d.createElement("section");
    panel.className = "rr-cc";
    panel.setAttribute("role", "dialog");
    panel.setAttribute("aria-labelledby", "rr-cc-title");
    panel.setAttribute("aria-describedby", "rr-cc-body");
    var html = "<h2 id='rr-cc-title'>" + esc(L.title) + "</h2><p id='rr-cc-body'>" + esc(L.body) + "</p>";
    if (fromSettings) html += "<p class='rr-cc-status'>" + esc(L.status) + " " + esc(statusText()) + "</p>";
    if (customize) {
      var p = consent ? consent.p : false, a = consent ? consent.a : false;
      html += "<div class='rr-cc-opts'>" +
        "<label class='rr-cc-opt'><input type='checkbox' checked disabled><span><strong>" + esc(L.necessary) + "</strong> · " + esc(L.always) + "</span><small>" + esc(L.necessaryD) + "</small></label>" +
        "<label class='rr-cc-opt'><input type='checkbox' data-rr-p" + (p ? " checked" : "") + "><span><strong>" + esc(L.prefs) + "</strong></span><small>" + esc(L.prefsD) + "</small></label>" +
        "<label class='rr-cc-opt'><input type='checkbox' data-rr-a" + (a ? " checked" : "") + "><span><strong>" + esc(L.analytics) + "</strong></span><small>" + esc(L.analyticsD) + "</small></label>" +
        "</div><div class='rr-cc-actions'><button type='button' class='rr-cc-primary' data-rr-save>" + esc(L.save) + "</button><button type='button' data-rr-accept>" + esc(L.accept) + "</button><button type='button' data-rr-reject>" + esc(L.reject) + "</button></div>";
    } else {
      html += "<div class='rr-cc-actions'><button type='button' class='rr-cc-primary' data-rr-accept>" + esc(L.accept) + "</button><button type='button' data-rr-reject>" + esc(L.reject) + "</button><button type='button' data-rr-custom>" + esc(L.customize) + "</button></div>";
    }
    html += "<p class='rr-cc-links'><a href='" + R + "/support/#cookies'>" + esc(L.policy) + "</a></p>";
    panel.innerHTML = html;
    panel.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b) return;
      if (b.hasAttribute("data-rr-accept")) save(true, true, "accept");
      else if (b.hasAttribute("data-rr-reject")) save(false, false, "reject");
      else if (b.hasAttribute("data-rr-custom")) showPanel(true, fromSettings);
      else if (b.hasAttribute("data-rr-save")) {
        var pc = panel.querySelector("[data-rr-p]"), ac = panel.querySelector("[data-rr-a]");
        save(!!(pc && pc.checked), !!(ac && ac.checked), "customize");
      }
    });
    panel.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && consent) closePanel();
    });
    d.body.appendChild(panel);
    var f = panel.querySelector("button"); if (f) f.focus({ preventScroll: true });
  }
  function save(p, a, how) {
    var hadAnalytics = !!(consent && consent.a);
    var v = "v" + VERSION + ".p" + (p ? 1 : 0) + ".a" + (a ? 1 : 0) + "." + Math.floor(Date.now() / 1000);
    setCookie("rr-consent", v, DAYS);
    lsSet("rr-consent", v);
    logChoice(v, how);
    consent = parse(v);
    applyPrefs();
    closePanel();
    if (a) loadAnalytics();
    else if (hadAnalytics && W.__rrGcLoaded) location.reload(); /* stop analytics already running on this page */
  }
  function addSettingsLink() {
    if (d.querySelector(".rr-cookie-settings")) return;
    addCSS();
    var b = d.createElement("button");
    b.type = "button"; b.className = "rr-cookie-settings"; b.textContent = L.settings;
    b.addEventListener("click", function () { showPanel(true, true); });
    var foot = d.querySelector("footer.foot") || d.querySelector("footer");
    if (foot) {
      var wraps = foot.querySelectorAll(".wrap"), host = wraps.length ? wraps[wraps.length - 1] : foot;
      var p = d.createElement("p"); p.className = "rr-cookie-settings-row"; p.appendChild(b); host.appendChild(p);
    } else { b.classList.add("rr-cookie-settings-float"); d.body.appendChild(b); }
    [].slice.call(d.querySelectorAll("[data-rr-cookie-settings]")).forEach(function (x) {
      x.addEventListener("click", function (e) { e.preventDefault(); showPanel(true, true); });
    });
  }
  function start() {
    applyPrefs();
    loadAnalytics();
    addSettingsLink();
    if (!consent) showPanel(false, false);
  }
  if (d.body) start(); else d.addEventListener("DOMContentLoaded", start, { once: true });

  W.RRCookies = {
    get: function () { return consent ? { preferences: consent.p, analytics: consent.a, at: consent.t } : null; },
    open: function () { showPanel(true, true); }
  };
})();
