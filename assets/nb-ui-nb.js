/* Norwegian Bokmål labels for interface text that shared scripts add to Norwegian pages.
   Runs only when the page's <html lang> is Norwegian. Shared scripts are not changed. */
(function () {
  "use strict";
  var lang = (document.documentElement.getAttribute("lang") || "").toLowerCase();
  if (!(lang === "nb" || lang === "no" || lang.indexOf("nb-") === 0 || lang.indexOf("nn") === 0)) return;

  var M = {
    "News Wire": "Nyhetsstrøm",
    "Verified Daily Wire": "Kontrollert daglig nyhetsstrøm",
    "✦ RR Plays News Archive (1,584 Items)": "✦ Nyhetsarkiv fra RR Plays (1 584 oppføringer)",
    "✦ GitHub Discussions Forum": "✦ Forumet GitHub Discussions",
    "Wikipedia Article": "Wikipedia-artikkel",
    "Read Ranked Story →": "Les saken →",
    "Next ranked story": "Neste sak",
    "Previous ranked story": "Forrige sak",
    "Get Switch 2 Sunday": "Få Switch 2 Sunday",
    "Home": "Hjem",
    "Top Stories": "Toppsaker",
    "News": "Nyheter",
    "News Vault": "Nyhetsarkiv",
    "Blog": "Blogg",
    "Guides ▾": "Guider ▾",
    "Guides menu": "Guidemeny",
    "Completion Guides": "Fullføringsguider",
    "Castlevania 200.6% & glitch-free 100% routes": "Ruter for 200,6 % og feilfri 100 % i Castlevania",
    "Collector Guides": "Samlerguider",
    "Kokiri Forest & 100 Gold Skulltulas": "Kokiri-skogen og 100 Gold Skulltulas",
    "Unlock Guides": "Opplåsingsguider",
    "Official stages, items & secrets": "Offisielle baner, gjenstander og hemmeligheter",
    "Official Map Atlas": "Offisielt kartatlas",
    "Stage, Item, World, Secret & Easter Egg maps": "Kart over baner, gjenstander, verdener, hemmeligheter og påskeegg",
    "All 438 Game Guides": "Alle 438 spillguider",
    "Full directory & deep-dive hubs": "Full oversikt og grundige temasider",
    "Wiki": "Wiki",
    "Videos": "Videoer",
    "Releases": "Utgivelser",
    "Deals": "Tilbud",
    "Gear": "Utstyr",
    "Shop": "Butikk",
    "Quiz": "Quiz",
    "Forum": "Forum",
    "Open shopping cart": "Åpne handlekurven",
    "Shopping Cart and Order Calculator": "Handlekurv og ordrekalkulator",
    "Close cart": "Lukk handlekurven",
    "Decrease quantity": "Reduser antallet",
    "Increase quantity": "Øk antallet",
    "Remove item": "Fjern varen",
    "Display currency": "Visningsvaluta",
    "Shipping destination": "Leveringssted",
    "Cart shipping destination": "Leveringssted for handlekurven",
    "Your cart is empty.": "Handlekurven din er tom.",
    "Items Subtotal": "Delsum for varer",
    "Estimated Total": "Beregnet totalsum",
    "Checkout Opening Soon (Payment Offline)": "Kassen åpner snart (betaling er ikke aktiv)",
    "Checkout Opening Soon": "Kassen åpner snart",
    "Clear": "Tøm",
    "Destination Region": "Leveringsregion",
    "Destination": "Leveringssted",
    "Estimate Shipping, VAT & Delivery Window": "Beregn frakt, merverdiavgift og leveringstid",
    "Live Order & Shipping Calculator · Easyship Carrier Rates": "Ordre- og fraktkalkulator · fraktpriser fra Easyship",
    "Optional c/o Recipient Line": "Valgfri c/o-linje for mottaker",
    "Optional c/o Recipient": "Valgfri c/o-mottaker",
    "Proceed to Partner Checkout →": "Gå til kassen hos partneren →",
    "Shipping Option": "Fraktalternativ",
    "Shipping Speed (Mail · Parcel · Express)": "Frakthastighet (brev · pakke · ekspress)",
    "Switch 2 Store →": "Switch 2-butikken →",
    "Retro Store →": "Retrobutikken →",
    "RR Plays 2027 Store": "RR Plays-butikken 2027",
    "Norway & Nordics": "Norge og Norden",
    "Switch to day mode": "Bytt til dagmodus",
    "Switch to night mode": "Bytt til nattmodus",
    "Switch day or night mode": "Bytt mellom dag- og nattmodus",
    "Turn select sound on": "Slå på lyd ved valg",
    "Turn select sound off": "Slå av lyd ved valg",
    "Previous image": "Forrige bilde",
    "Next image": "Neste bilde",
    "Link copied": "Lenken er kopiert",
    "Copied!": "Kopiert!",
    "Loading…": "Laster …",
    "No matches yet. Try a game, a series or a console.": "Ingen treff ennå. Prøv et spill, en serie eller en konsoll.",
    "Search the RR Plays Network": "Søk på RR Plays Network",
    "Close search": "Lukk søket",
    "Search games, series and news": "Søk etter spill, serier og nyheter",
    "Try “Kirby”, “Metroid Prime” or “Game Boy”": "Prøv «Kirby», «Metroid Prime» eller «Game Boy»",
    "↑ ↓ to move · Enter to open · Esc to close": "↑ ↓ for å flytte · Enter for å åpne · Esc for å lukke",
    "Feature Briefing": "Hovedsak",
    "RR Plays original deep-forest and gold editorial artwork — copyright-safe feature edition.": "Original illustrasjon fra RR Plays i dypgrønt og gull.",
    "In this briefing": "I denne saken",
    "In This Briefing": "I denne saken",
    "RR Plays Editorial Desk": "Redaksjonen i RR Plays",
    "✦ Sources & Continue Reading": "✦ Kilder og videre lesning",
    "Related Briefings & Official Source Index": "Relaterte saker og oversikt over offisielle kilder",
    "Verification": "Verifisering",
    "Official Nintendo Sources & Audit Policy →": "Offisielle Nintendo-kilder og retningslinjer for kontroll →",
    "Switch 2 New Trailer: Verified Facts & Watch Guide →": "Ny trailer for Switch 2: kontrollerte fakta og seerguide →",
    "Library": "Bibliotek",
    "Browse All 438 All-Ages Game Guides →": "Se alle 438 spillguider for alle aldre →",
    "✦ Share This Briefing": "✦ Del denne saken",
    "Share Across Every Social Platform": "Del på alle sosiale plattformer",
    "Direct share URLs where supported; one-tap copy-link for platforms without a web share composer.": "Direkte deling der det støttes, og kopiering av lenken med ett trykk på plattformer uten egen delingsside.",
    "Copy Briefing Link & Title": "Kopier lenke og tittel",
    "Share": "Del",
    "Copy Link": "Kopier lenke",
    "TikTok has no web share URL — link copied for your TikTok caption or bio.": "TikTok har ingen delingslenke på nett, så lenken er kopiert til bildeteksten eller bioen din.",
    "YouTube has no web share URL — link copied for your YouTube post or description.": "YouTube har ingen delingslenke på nett, så lenken er kopiert til innlegget eller beskrivelsen din.",
    "YouTube Kids has no web share URL — family-safe article link copied.": "YouTube Kids har ingen delingslenke på nett, så lenken til artikkelen er kopiert.",
    "Instagram has no web share URL — link copied for your Instagram story or bio.": "Instagram har ingen delingslenke på nett, så lenken er kopiert til storyen eller bioen din.",
    "Rumble has no web share URL — link copied for your Rumble post.": "Rumble har ingen delingslenke på nett, så lenken er kopiert til innlegget ditt.",
    "Post comments and discussion": "Kommentarer og diskusjon",
    "Reader Discussion · Email Verified": "Leserdiskusjon · e-post bekreftet",
    "Preview turning comments off for sensitive topics": "Forhåndsvisning: slå av kommentarer for sensitive temaer",
    "🛡 Sensitive-Topic Lock: Comments On": "🛡 Lås for sensitive temaer: kommentarer er på",
    "Sign up with your email once to join the RR Plays comment section (also connects to the": "Registrer deg én gang med e-postadressen din for å delta i kommentarfeltet til RR Plays (kobles også til",
    "Switch 2 Sunday newsletter": "nyhetsbrevet Switch 2 Sunday",
    "and": "og",
    "GitHub Discussions Forum": "forumet GitHub Discussions",
    "Display name": "Visningsnavn",
    "Display name (e.g. RetroLink)": "Visningsnavn (f.eks. RetroLink)",
    "Email address": "E-postadresse",
    "Email signup for comments": "E-post for å kommentere",
    "Your comment": "Kommentaren din",
    "Share a verified tip, memory, or question about this post...": "Del et tips, et minne eller et spørsmål om denne saken …",
    "Also subscribe to Switch 2 Sunday newsletter (follow.it)": "Abonner også på nyhetsbrevet Switch 2 Sunday (follow.it)",
    "Sign Up & Post Comment": "Registrer deg og legg ut kommentaren",
    "Open Live Forum Thread →": "Åpne forumtråden →",
    "Static redesign preview: comments posted here are saved in your browser immediately; live multi-user sync connects to GitHub Discussions when deployed.": "Forhåndsvisning av redesignet: kommentarer som legges ut her, lagres med en gang i nettleseren din. Synkronisering mellom brukere kobles til GitHub Discussions når siden publiseres.",
    "No comments yet on this preview copy. Be the first to sign up and leave a note.": "Ingen kommentarer ennå i denne forhåndsvisningen. Bli den første til å registrere deg og skrive en hilsen.",
    "Featured RR Plays Shops": "Utvalgte butikker fra RR Plays",
    "SWITCH 2 STORE · IN WAREHOUSE": "SWITCH 2-BUTIKKEN · PÅ LAGER",
    "Switch 2 Gear, Nintendo Plushies, TCG Cards & Stationery →": "Switch 2-utstyr, Nintendo-kosedyr, samlekort og skrivesaker →",
    "In-warehouse Switch 2 gear, official plushies, TCG, stationery, live Mail/Parcel/Express calculator & Support the Stream merch.": "Switch 2-utstyr på lager, offisielle kosedyr, samlekort, skrivesaker, kalkulator for brev, pakke og ekspress, og effekter som støtter strømmen.",
    "RETRO STORE · IN WAREHOUSE": "RETROBUTIKKEN · PÅ LAGER",
    "NSO Classic Pads, 4K Scalers, Rare Merch & Collector Cases →": "Klassiske NSO-kontrollere, 4K-oppskalerere, sjeldne effekter og samleretuier →",
    "Strictly verified in-warehouse stock, realistic dispatch ETAs, c/o addressing & Support the Stream merch.": "Nøye kontrollert lagerbeholdning, realistiske anslag for sending, c/o-adressering og effekter som støtter strømmen.",
    "Rolling verified sources": "Løpende oversikt over kontrollerte kilder",
    "✦ Rolling Source Credits · Official Nintendo, Ratings & Page Citations": "✦ Løpende kildeoversikt · offisielle Nintendo-kilder, aldersgrenser og kildehenvisninger",
    "Pause Ribbon": "Sett båndet på pause",
    "✦ Nintendo Official Newsroom": "✦ Nintendos offisielle nyhetsrom",
    "Official Nintendo": "Offisielt fra Nintendo",
    "Official IR Data": "Offisielle investortall",
    "✦ Nintendo Direct Archive": "✦ Arkiv over Nintendo Direct",
    "Official Broadcasts": "Offisielle sendinger",
    "✦ ESRB Rating Database": "✦ ESRBs database over aldersgrenser",
    "North America Ratings": "Aldersgrenser i Nord-Amerika",
    "✦ PEGI Rating Database": "✦ PEGIs database over aldersgrenser",
    "European Ratings": "Europeiske aldersgrenser",
    "Japanese Ratings": "Japanske aldersgrenser",
    "✦ Wikipedia Video Game Encyclopedia": "✦ Wikipedias spillleksikon",
    "CC BY-SA Citations": "Kildehenvisninger under CC BY-SA",
    "Verified Daily Archive": "Kontrollert daglig arkiv",
    "Cited on this page": "Sitert på denne siden",
    "RR Plays Connected Hubs": "Tilknyttede sider i RR Plays",
    "RR Plays Connected Hubs · All 19 Channels": "Tilknyttede sider i RR Plays · alle 19 kanaler",
    "Gear Hub": "Utstyr",
    "Switch 2 Store": "Switch 2-butikken",
    "Retro Store": "Retrobutikken",
    "Global (45k Cities)": "Globalt (45 000 byer)",
    "NZ Release Cascade": "Utgivelsesoversikt for New Zealand",
    "Retro + Forum": "Retro og forum",
    "Rumor Desk": "Ryktebørs",
    "Community Pulse": "Fellesskapets puls",
    "LAN Directory": "Oversikt over LAN",
    "Nintendo Travel": "Nintendo-reiser",
    "19-Layer Network": "Nettverk i 19 lag",
    "Lunar Base": "Månebasen",
    "Venus Cloud": "Venusskyen",
    "Mars Outpost": "Mars-utposten",
    "Playstyle Quiz": "Spillestilquiz",
    "No trees were harmed": "Ingen trær ble skadet",
    "making these blogs ·": "under arbeidet med disse bloggene ·",
    "Gold for prosperity": "Gull for velstand",
    "Switch 2 & Official Merch Spotlight": "Utvalgt: Switch 2 og offisielle effekter",
    "Switch 2 & Official Merch": "Switch 2 og offisielle effekter",
    "Retro Nintendo Vault Spotlight": "Utvalgt: arkivet for retro-Nintendo",
    "Retro Nintendo Vault": "Arkivet for retro-Nintendo",
    "LIVE": "DIREKTE",
    "● In Stock · Local Fast-Ship": "● På lager · rask lokal levering",
    "● In Stock · Global": "● På lager · global levering",
    "Shop Switch 2 →": "Handle Switch 2 →",
    "Shop Retro →": "Handle retro →",
    "Nintendo Switch 2 Console (Standard Edition)": "Nintendo Switch 2-konsoll (standardutgave)",
    "Official Nintendo Store": "Nintendos offisielle butikk",
    "8BitDo SN30 Pro & 64 Bluetooth Retro Controllers": "Retro-kontrollere fra 8BitDo: SN30 Pro og 64, med Bluetooth",
    "8BitDo Official": "Offisielt fra 8BitDo",
    "Resume": "Fortsett",
    "Pause": "Pause",
    "Playback unavailable.": "Avspilling er ikke tilgjengelig.",
    "Open video directly →": "Åpne videoen direkte →",
    "Reset to All": "Vis alle igjen"
  };

  var PREFIX = [
    [/^Share on (.+)$/, "Del på $1"],
    [/^Play video: (.+)$/, "Spill av video: $1"],
    [/^Comments \((\d+)\)$/, "Kommentarer ($1)"],
    [/^(.+), use arrow keys$/, "$1, bruk piltastene"],
    [/^Showing (\d+) Switch 2 items$/, "Viser $1 Switch 2-oppføringer"],
    [/^No items match (.+) today\.$/, "Ingen oppføringer passer til $1 i dag."],
    [/^Go to slide (\d+)$/, "Gå til bilde $1"],
    [/^(.+) Spotlight$/, "Utvalgt: $1"]
  ];

  function tr(s) {
    if (!s) return s;
    var t = s.replace(/\s+/g, " ").trim();
    if (!t) return s;
    var out = Object.prototype.hasOwnProperty.call(M, t) ? M[t] : null;
    if (out === null) {
      for (var i = 0; i < PREFIX.length; i++) {
        if (PREFIX[i][0].test(t)) { out = t.replace(PREFIX[i][0], PREFIX[i][1]); break; }
      }
    }
    if (out === null || out === t) return s;
    return s.replace(t, out);
  }

  var ATTRS = ["aria-label", "title", "placeholder", "alt"];
  function fixEl(el) {
    if (!el || el.nodeType !== 1) return;
    for (var i = 0; i < ATTRS.length; i++) {
      var a = ATTRS[i];
      if (el.hasAttribute(a)) {
        var v = el.getAttribute(a), n = tr(v);
        if (n !== v) el.setAttribute(a, n);
      }
    }
  }
  function fixText(node) {
    var p = node.parentNode;
    if (!p || /^(SCRIPT|STYLE|NOSCRIPT|TEXTAREA)$/.test(p.nodeName)) return;
    var n = tr(node.nodeValue);
    if (n !== node.nodeValue) node.nodeValue = n;
  }
  function walk(root) {
    if (!root) return;
    if (root.nodeType === 3) { fixText(root); return; }
    if (root.nodeType !== 1) return;
    fixEl(root);
    var w = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
    var n;
    while ((n = w.nextNode())) {
      if (n.nodeType === 3) fixText(n); else fixEl(n);
    }
  }
  var pending = false;
  var queue = [];
  function flush() {
    pending = false;
    var q = queue; queue = [];
    for (var i = 0; i < q.length; i++) walk(q[i]);
  }
  var mo = new MutationObserver(function (muts) {
    for (var i = 0; i < muts.length; i++) {
      var m = muts[i];
      if (m.type === "characterData") queue.push(m.target);
      else if (m.type === "attributes") queue.push(m.target);
      else for (var j = 0; j < m.addedNodes.length; j++) queue.push(m.addedNodes[j]);
    }
    if (!pending) { pending = true; setTimeout(flush, 0); }
  });
  function start() {
    walk(document.documentElement);
    mo.observe(document.documentElement, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ATTRS });
    // Late injections (deferred scripts) get a few follow-up passes.
    [300, 1200, 3000].forEach(function (t) { setTimeout(function () { walk(document.documentElement); }, t); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
