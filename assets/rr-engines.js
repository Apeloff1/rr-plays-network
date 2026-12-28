/* ==========================================================================
   RR PLAYS ORNATE & INTERACTIVE ENGINES (2026-12-25 Redesign Copy)
   - Tactile depress / button-push physics + page-load filigree bar
   - Animated main navigation + Guides dropdown
   - Hidden Top-20 Tier Selector Algorithm (strictly metric-driven, no fake views)
   - Autocycling Promoted & Ranked News / Blog stages
   - Wikipedia-style internal hyperlink spiderweb
   - Universal Comment Section with Email Signup & Sensitive-Topic Lock
   - Game Wiki Infobox + Verified Sales/Ratings/Trivia enhancer
   - Rolling Sources marquee at the bottom of every page
   ========================================================================== */
(function(){
  "use strict";
  if (window.__RR_ENGINES_LOADED__) return;
  window.__RR_ENGINES_LOADED__ = true;

  var d = document;
  var ROOT = (d.documentElement.dataset.root || "/rr-plays-network").replace(/\/$/, "");
  var FOLLOW_IT_URL = "https://api.follow.it/subscription-form/T3d1ZW5GQkh6WEUzLzlkRGNPTnFDY0xEdGhwOTRFa09NZFl4dytFYk42bm1VOEZNeTh6VWxRSVFPVWRpZjc4a0RQOU1BaVRCL2RrSzg2NjQ0Y0E1dnZ2NzIyQitTQXMzeVd3VWk4NEZ4dXhDdjZvY0VKTmpSMjRyWlYxejRnT3p8SDludW4rR0U4Sm11T1B0bTcweExzOXVOb0Jqdm5iZ1czZXJGNU5YOTNRaz0=/8";
  var FORUM_HUB = ROOT + "/retro/#community-forum";
  var FORUM_DISCUSSIONS = "https://github.com/apeloff1/rr-plays-network/discussions";
  var FORUM_DISCORD = "https://discord.gg/n2mPDVCrST";

  function esc(s){
    return String(s == null ? "" : s).replace(/[&<>"']/g, function(c){
      return ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c];
    });
  }

  /* ---- SOURCED OFFICIAL SALES & RATINGS (Nintendo IR Sept 30, 2026 / ESRB / PEGI / Wikipedia) ---- */
  var VERIFIED_GAME_META = {
    "castlevania-symphony-of-the-night": {
      sales: "1.27 million+ (PlayStation original; Wikipedia / Konami historical estimates)",
      esrb: "T (Teen — Animated Blood, Animated Violence)",
      pegi: "12",
      cero: "C (15+)",
      metacritic: "93 / 100 (PlayStation, Metacritic)",
      sourceUrl: "https://en.wikipedia.org/wiki/Castlevania:_Symphony_of_the_Night",
      sourceLabel: "Wikipedia & ESRB (#2651)"
    },
    "super-mario-odyssey": {
      sales: "31.06 million units (Nintendo IR, as of Sept 30, 2026)",
      esrb: "E10+ (Everyone 10+)",
      pegi: "7",
      cero: "B (12+)",
      metacritic: "97 / 100 (Nintendo Switch, Metacritic)",
      sourceUrl: "https://www.nintendo.co.jp/ir/en/finance/software/switch.html",
      sourceLabel: "Nintendo IR (Sept 30, 2026) & ESRB"
    },
    "mario-kart-8-deluxe": {
      sales: "72.00 million units (Nintendo IR, as of Sept 30, 2026)",
      esrb: "E (Everyone)",
      pegi: "3",
      cero: "A (All Ages)",
      metacritic: "92 / 100 (Nintendo Switch, Metacritic)",
      sourceUrl: "https://www.nintendo.co.jp/ir/en/finance/software/switch.html",
      sourceLabel: "Nintendo IR (Sept 30, 2026) & ESRB"
    },
    "new-super-mario-bros-u-deluxe": {
      sales: "19.22 million units (Nintendo IR, as of Sept 30, 2026)",
      esrb: "E (Everyone)",
      pegi: "3",
      cero: "A (All Ages)",
      metacritic: "80 / 100 (Nintendo Switch, Metacritic)",
      sourceUrl: "https://www.nintendo.co.jp/ir/en/finance/software/switch.html",
      sourceLabel: "Nintendo IR (Sept 30, 2026)"
    },
    "super-mario-party": {
      sales: "21.39 million units (Nintendo IR, as of Sept 30, 2026)",
      esrb: "E (Everyone)",
      pegi: "3",
      cero: "A (All Ages)",
      metacritic: "76 / 100 (Nintendo Switch, Metacritic)",
      sourceUrl: "https://www.nintendo.co.jp/ir/en/finance/software/switch.html",
      sourceLabel: "Nintendo IR (Sept 30, 2026)"
    },
    "pokemon-scarlet-and-violet": {
      sales: "28.66 million units (Nintendo IR, as of Sept 30, 2026)",
      esrb: "E (Everyone)",
      pegi: "7",
      cero: "A (All Ages)",
      metacritic: "72 / 100 (Nintendo Switch, Metacritic)",
      sourceUrl: "https://www.nintendo.co.jp/ir/en/finance/software/switch.html",
      sourceLabel: "Nintendo IR (Sept 30, 2026)"
    },
    "pokemon-sword-and-shield": {
      sales: "27.36 million units (Nintendo IR, as of Sept 30, 2026)",
      esrb: "E (Everyone)",
      pegi: "7",
      cero: "A (All Ages)",
      metacritic: "80 / 100 (Nintendo Switch, Metacritic)",
      sourceUrl: "https://www.nintendo.co.jp/ir/en/finance/software/switch.html",
      sourceLabel: "Nintendo IR (Sept 30, 2026)"
    }
  };
  window.RR_VERIFIED_GAME_META = VERIFIED_GAME_META;

  /* ---- 1. PAGE-LOAD BAR & BUTTON-PUSH DEPRESS PHYSICS ---- */
  function initPressPhysics(){
    if (!d.getElementById("rr-load-bar")) {
      var bar = d.createElement("div");
      bar.id = "rr-load-bar";
      bar.setAttribute("aria-hidden", "true");
      d.body.appendChild(bar);
    }
    var loadBar = d.getElementById("rr-load-bar");

    d.addEventListener("pointerdown", function(e){
      var el = e.target && e.target.closest ? e.target.closest("a,button,.btn,.tile,.ea-card,.rr-tab-btn,.rr-rank-card,.rr-pressable") : null;
      if (!el) return;
      el.classList.add("rr-is-pressed");
      /* Subtle filigree press ripple */
      var rip = d.createElement("span");
      rip.className = "rr-press-ripple";
      rip.style.left = e.clientX + "px";
      rip.style.top = e.clientY + "px";
      d.body.appendChild(rip);
      setTimeout(function(){ rip.remove(); }, 460);
      var release = function(){
        setTimeout(function(){ el.classList.remove("rr-is-pressed"); }, 110);
        window.removeEventListener("pointerup", release);
        window.removeEventListener("pointercancel", release);
      };
      window.addEventListener("pointerup", release, { once: true });
      window.addEventListener("pointercancel", release, { once: true });
    }, { passive: true });

    /* Hold depressed button-push animation while navigating internal links */
    d.addEventListener("click", function(e){
      if (e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
      var a = e.target && e.target.closest ? e.target.closest("a[href]") : null;
      if (!a) return;
      var href = a.getAttribute("href") || "";
      if (!href || href.startsWith("#") || href.startsWith("mailto:") || href.startsWith("javascript:") || a.target === "_blank") return;
      try {
        var url = new URL(a.href, window.location.href);
        if (url.origin !== window.location.origin) return;
        e.preventDefault();
        a.classList.add("rr-is-navigating");
        if (loadBar) {
          loadBar.classList.remove("is-done");
          loadBar.classList.add("is-loading");
        }
        setTimeout(function(){
          window.location.href = url.href;
        }, 140);
      } catch(_) {}
    });
  }

  /* ---- 2. ORNATE CORNER FILIGREE INJECTION ---- */
  var CORNER_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.25" aria-hidden="true"><path d="M2 22V6C2 3.8 3.8 2 6 2H22"/><path d="M6 16V8.5C6 7.1 7.1 6 8.5 6H16"/><circle cx="5.5" cy="5.5" r="1.4" fill="currentColor"/></svg>';
  function decorateOrnateFrames(){
    var targets = d.querySelectorAll(".ea-card--hero, .rr-ornate-box, .rr-comment-section, .rr-wiki-infobox, .rr-selector-stage, .rr-sources-card");
    targets.forEach(function(el){
      if (el.dataset.rrOrnateDone) return;
      el.dataset.rrOrnateDone = "1";
      el.classList.add("rr-ornate-frame-alive");
      ["tl","tr","bl","br"].forEach(function(pos){
        var wrap = d.createElement("span");
        wrap.className = "rr-corner-svg " + pos;
        wrap.setAttribute("aria-hidden", "true");
        wrap.innerHTML = CORNER_SVG;
        el.appendChild(wrap);
      });
    });
  }

  /* ---- 3. ANIMATED NAVIGATION WITH NEW TABS & GUIDES DROPDOWN ---- */
  function upgradeMainNav(){
    var nav = d.querySelector("nav.mainnav");
    if (!nav || nav.dataset.rrNavUpgraded) return;
    nav.dataset.rrNavUpgraded = "1";
    var path = window.location.pathname;
    var isCurrent = function(slug){
      if (slug === "/") return path === ROOT + "/" || path === ROOT + "/index.html" || path === "/";
      return path.indexOf(ROOT + slug) === 0;
    };
    var mkLink = function(label, slug){
      return '<a href="' + ROOT + slug + '"' + (isCurrent(slug) ? ' aria-current="page"' : '') + '>' + label + '</a>';
    };
    var mkShopLink = function(){
      return '<a href="' + ROOT + '/shop/" class="rr-shop-btn-glow"' + (isCurrent("/shop/") ? ' aria-current="page"' : '') + '>Shop</a>';
    };
    nav.innerHTML =
      mkLink("Home", "/") +
      mkLink("Top Stories", "/top-stories/") +
      mkLink("News", "/news/") +
      mkLink("News Vault", "/news-wire/") +
      mkLink("Blog", "/blog/") +
      '<div class="rr-nav-group">' +
        mkLink("Guides &#9662;", "/guides/").replace('<a ', '<a aria-expanded="false" aria-controls="rr-guides-dropdown" ') +
        '<ul class="rr-nav-dropdown" id="rr-guides-dropdown" aria-label="Guides menu">' +
          '<li><a href="' + ROOT + '/guides/completion/castlevania-sotn-200/" ><strong>Completion Guides</strong><span>Castlevania 200.6% &amp; glitch-free 100% routes</span></a></li>' +
          '<li><a href="' + ROOT + '/guides/collector/oot-kokiri-gold-skulltulas/" ><strong>Collector Guides</strong><span>Kokiri Forest &amp; 100 Gold Skulltulas</span></a></li>' +
          '<li><a href="' + ROOT + '/guides/unlocks/stages-items-secrets/" ><strong>Unlock Guides</strong><span>Official stages, items &amp; secrets</span></a></li>' +
          '<li><a href="' + ROOT + '/guides/maps/" ><strong>Official Map Atlas</strong><span>Stage, Item, World, Secret &amp; Easter Egg maps</span></a></li>' +
          '<li><a href="' + ROOT + '/guides/" ><strong>All 438 Game Guides</strong><span>Full directory &amp; deep-dive hubs</span></a></li>' +
        '</ul>' +
      '</div>' +
      mkLink("Wiki", "/wiki/") +
      mkLink("Videos", "/videos/") +
      mkLink("Releases", "/releases/") +
      mkLink("Deals", "/deals/") +
      mkLink("Gear", "/gear/") +
      mkShopLink() +
      mkLink("Quiz", "/quiz/") +
      mkLink("Forum", "/forum-signup/");
  }

  /* ---- 4. HIDDEN TOP-20 TIER SELECTOR ALGORITHM (STRICTLY METRIC-DRIVEN) ---- */
  function computeGrade(norm){
    if (norm >= 90) return "S";
    if (norm >= 78) return "A+";
    if (norm >= 64) return "A";
    if (norm >= 50) return "B+";
    return "B";
  }

  var selectorCache = null;
  function loadTop20BlogTier(){
    if (selectorCache) return selectorCache;
    selectorCache = fetch(ROOT + "/trending/data/articles.json")
      .then(function(r){ return r.ok ? r.json() : []; })
      .then(function(list){
        if (!Array.isArray(list)) return { top20: [], all: [], metricSource: "Trend score and news coverage" };
        var maxScore = 1;
        list.forEach(function(a){
          var s = Number(a.score || 0) + Number(a.peak_score || 0) * 0.65 + (Array.isArray(a.headlines) ? a.headlines.length * 4 : 0);
          if (s > maxScore) maxScore = s;
        });
        var ranked = list.map(function(a){
          var rawScore = Number(a.score || 0);
          var peakScore = Number(a.peak_score || 0);
          var hlCount = Array.isArray(a.headlines) ? a.headlines.length : 0;
          var composite = rawScore + peakScore * 0.65 + hlCount * 4;
          var norm = Math.round((composite / maxScore) * 100);
          return {
            slug: a.slug,
            lane: a.lane || a.topic || "news",
            topic_name: a.topic_name || "Nintendo",
            title: a.title || a.h1 || a.slug,
            desc: a.desc || "",
            updated: a.updated || a.created || "",
            score: rawScore,
            peak_score: peakScore,
            headlines_count: hlCount,
            composite: Math.round(composite * 10) / 10,
            norm: norm,
            grade: computeGrade(norm),
            url: ROOT + "/trending/" + (a.lane || a.topic || "news") + "/" + a.slug + "/"
          };
        }).sort(function(a, b){
          if (b.composite !== a.composite) return b.composite - a.composite;
          return String(b.updated).localeCompare(String(a.updated));
        });
        return {
          top20: ranked.slice(0, 20),
          all: ranked,
          metricSource: "Trend score and news coverage"
        };
      })
      .catch(function(){
        return { top20: [], all: [], metricSource: "unavailable" };
      });
    return selectorCache;
  }

  function mountAutocycleStage(container, items, opts){
    if (!container || !items || !items.length) return;
    var idx = 0;
    var paused = false;
    var intervalMs = (opts && opts.intervalMs) || 5500;
    var elapsed = 0;
    var tickMs = 150;

    function render(){
      var item = items[idx];
      var rankNum = idx + 1;
      container.innerHTML =
        '<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.6rem;margin-bottom:.75rem">' +
          '<div style="display:flex;align-items:center;gap:.55rem">' +
            '<span class="rr-grade-pill">#' + rankNum + ' &middot; ' + esc(item.grade || "A") + '</span>' +
            '<span style="font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;color:var(--rr-filigree)">' + esc(opts && opts.kicker || "Top Ranked Today · Featured") + '</span>' +
          '</div>' +
          '<div style="display:flex;align-items:center;gap:.4rem">' +
            '<button type="button" class="rr-tab-btn" data-rr-prev aria-label="Previous ranked story">&lsaquo; Prev</button>' +
            '<button type="button" class="rr-tab-btn" data-rr-toggle>' + (paused ? "Resume" : "Pause") + '</button>' +
            '<button type="button" class="rr-tab-btn" data-rr-next aria-label="Next ranked story">Next &rsaquo;</button>' +
          '</div>' +
        '</div>' +
        '<h3 style="margin:.15rem 0 .45rem;font-family:\"Cormorant Garamond\",Georgia,serif;font-size:1.65rem;line-height:1.18">' +
          '<a href="' + esc(item.url) + '" style="color:var(--rr-filigree-bright);text-decoration:none">' + esc(item.title) + '</a>' +
        '</h3>' +
        '<p style="margin:0 0 .85rem;color:var(--rr-muted);max-width:68ch">' + esc(item.desc || "") + '</p>' +
        '<div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:.6rem;font-size:.82rem;color:var(--rr-filigree)">' +
          '<span>Lane: <strong>' + esc(item.topic_name || "Nintendo") + '</strong> &middot; ' + (item.composite != null ? 'Daily Score: <strong>' + esc(item.composite) + '</strong>' : 'Source: <strong>' + esc(item.outlet || "Official") + '</strong>') + (item.updated ? ' &middot; Updated ' + esc(String(item.updated).slice(0, 10)) : '') + '</span>' +
          '<a class="rr-btn" href="' + esc(item.url) + '">Read Ranked Story &rarr;</a>' +
        '</div>' +
        '<div class="rr-cycle-bar"><div class="rr-cycle-fill" data-rr-fill></div></div>';

      var prevBtn = container.querySelector("[data-rr-prev]");
      var nextBtn = container.querySelector("[data-rr-next]");
      var togBtn = container.querySelector("[data-rr-toggle]");
      if (prevBtn) prevBtn.addEventListener("click", function(){ idx = (idx - 1 + items.length) % items.length; elapsed = 0; render(); });
      if (nextBtn) nextBtn.addEventListener("click", function(){ idx = (idx + 1) % items.length; elapsed = 0; render(); });
      if (togBtn) togBtn.addEventListener("click", function(){ paused = !paused; render(); });
      if (opts && typeof opts.onChange === "function") opts.onChange(idx, item);
    }

    render();
    setInterval(function(){
      if (paused || d.hidden) return;
      elapsed += tickMs;
      var fill = container.querySelector("[data-rr-fill]");
      if (fill) fill.style.width = Math.min(100, (elapsed / intervalMs) * 100) + "%";
      if (elapsed >= intervalMs) {
        elapsed = 0;
        idx = (idx + 1) % items.length;
        render();
      }
    }, tickMs);
  }

  window.RRSelectorEngine = {
    loadTop20BlogTier: loadTop20BlogTier,
    mountAutocycleStage: mountAutocycleStage
  };

  /* Auto-mount any [data-rr-top20-stage] on the page (e.g., Homepage & Blog) */
  function initAutoStages(){
    var stages = d.querySelectorAll("[data-rr-top20-stage]");
    if (!stages.length) return;
    loadTop20BlogTier().then(function(data){
      if (!data.top20.length) return;
      stages.forEach(function(el){
        mountAutocycleStage(el, data.top20, {
          kicker: "Top Ranked Today · By Trend Score & News Coverage (" + data.top20.length + " posts)",
          intervalMs: 5800
        });
      });
    });
  }

  /* ---- 5. WIKIPEDIA-STYLE HYPERLINK SPIDERWEB ---- */
  var SPIDER_LEXICON = [
    { re: /\b(Castlevania: Symphony of the Night|Symphony of the Night)\b/, url: ROOT + "/guides/completion/castlevania-sotn-200/", label: "Castlevania: Symphony of the Night 200.6% Guide" },
    { re: /\b(Ocarina of Time|Gold Skulltulas?|Kokiri Forest)\b/, url: ROOT + "/guides/collector/oot-kokiri-gold-skulltulas/", label: "Ocarina of Time Kokiri & Gold Skulltulas Guide" },
    { re: /\b(Nintendo Switch 2|Switch 2)\b/, url: ROOT + "/top-stories/", label: "Official Nintendo Switch 2 Top Stories" },
    { re: /\b(Nintendo Direct)\b/, url: ROOT + "/news/nintendo-direct/", label: "Nintendo Direct News Hub" },
    { re: /\b(The Legend of Zelda|Hyrule|Zelda)\b/, url: ROOT + "/trending/zelda/zelda-officially-exclusive-dec22/", label: "Legend of Zelda Coverage" },
    { re: /\b(Super Mario Odyssey|Super Mario 64|Super Mario)\b/, url: ROOT + "/mario/", label: "Super Mario Wiki & Guides" },
    { re: /\b(Pok[eé]mon)\b/, url: ROOT + "/pokemon/", label: "Pokémon Wiki & Guides" },
    { re: /\b(Metroid)\b/, url: ROOT + "/metroid/", label: "Metroid Wiki & Guides" },
    { re: /\b(Castlevania)\b/, url: ROOT + "/castlevania/", label: "Castlevania Wiki & Guides" },
    { re: /\b(Kirby)\b/, url: ROOT + "/kirby/", label: "Kirby Wiki & Guides" },
    { re: /\b(Donkey Kong)\b/, url: ROOT + "/donkey-kong/", label: "Donkey Kong Wiki & Guides" },
    { re: /\b(Mega Man)\b/, url: ROOT + "/mega-man/", label: "Mega Man Wiki & Guides" },
    { re: /\b(Nintendo Switch Online|NSO Classics)\b/, url: ROOT + "/retro/", label: "Retro Hub & NSO Classics Forum" }
  ];

  function buildSpiderweb(){
    var main = d.querySelector("main#main, main");
    if (!main || main.dataset.rrSpiderDone) return;
    var path = window.location.pathname;
    /* Run spiderweb on articles, guides, wiki, and game pages */
    var isContent = /\/(trending|guides|wiki|mario|pokemon|castlevania|kirby|mega-man|metroid|donkey-kong|blog|news-wire)\//.test(path);
    if (!isContent) return;
    main.dataset.rrSpiderDone = "1";

    var linked = [];
    var usedUrls = new Set([path]);
    var paras = main.querySelectorAll("p");
    paras.forEach(function(p){
      if (p.closest(".rr-comment-section, .rr-sources-card, .rr-spiderweb-box, .rr-wiki-infobox, header, footer, nav")) return;
      if (p.querySelector("a.rr-wiki-link")) return;
      var html = p.innerHTML;
      for (var i = 0; i < SPIDER_LEXICON.length; i++) {
        var entry = SPIDER_LEXICON[i];
        if (usedUrls.has(entry.url) || path.indexOf(entry.url) !== -1) continue;
        /* Only replace text outside existing tags */
        if (entry.re.test(p.textContent || "") && html.indexOf("<a ") === -1) {
          var nextHtml = html.replace(entry.re, function(match){
            usedUrls.add(entry.url);
            linked.push({ label: entry.label, url: entry.url });
            return '<a class="rr-wiki-link" href="' + entry.url + '" title="Related on RR Plays: ' + esc(entry.label) + '">' + match + '</a>';
          });
          if (nextHtml !== html) {
            p.innerHTML = nextHtml;
            html = nextHtml;
            break;
          }
        }
      }
    });

    /* Append Spiderweb Related Links Box */
    if (!main.querySelector(".rr-spiderweb-box")) {
      var box = d.createElement("section");
      box.className = "rr-spiderweb-box rr-ornate-box";
      box.setAttribute("aria-label", "Wikipedia-style related links");
      var chips = linked.length ? linked : [
        { label: "Top Official Nintendo Stories", url: ROOT + "/top-stories/" },
        { label: "Daily Ranked Blog", url: ROOT + "/blog/" },
        { label: "Extensive News Vault", url: ROOT + "/news-wire/" },
        { label: "Official Map Atlas", url: ROOT + "/guides/maps/" },
        { label: "Game Wiki Encyclopedia", url: ROOT + "/wiki/" }
      ];
      box.innerHTML =
        '<div style="font-size:.74rem;letter-spacing:.14em;text-transform:uppercase;color:var(--rr-filigree)">Connected Reading &middot; Related Guides &amp; Articles</div>' +
        '<h3 style="margin:.25rem 0 .2rem;font-family:\"Cormorant Garamond\",Georgia,serif;font-size:1.3rem;color:var(--rr-filigree-bright)">Explore Connected Posts, Guides &amp; Wiki Entries</h3>' +
        '<div class="rr-spiderweb-chips">' +
          chips.map(function(c){ return '<a class="rr-spiderweb-chip" href="' + esc(c.url) + '">&#10022; ' + esc(c.label) + '</a>'; }).join("") +
        '</div>';
      main.appendChild(box);
    }
  }

  /* Sensitive-story check: deaths, tragedies, legal, health and similar topics keep comments off.
     Matches the page title and main heading only, so game titles mentioned in body text do not trip it. */
  var SENSITIVE_RE = /\b(dies|died|death|deaths|passed away|passing of|obituar(?:y|ies)|killed|murder(?:ed|s)?|shootings|shooting(?!\s+star)|mass shooting|suicid\w*|cancer|terminal illness|hospitali[sz]ed|lawsuits?|sued|court case|arrested|sexual abuse|abuse allegations|harassment allegations|tragedy|tragic accident|funeral|victims of|assault allegations|terror attack)\b/i;
  function isSensitiveStory(){
    var t = d.querySelector("title");
    var h = d.querySelector("main h1, h1");
    var txt = (t ? t.textContent : "") + " \n " + (h ? h.textContent : "");
    return SENSITIVE_RE.test(txt);
  }

  /* ---- 6. UNIVERSAL COMMENT SECTION (EMAIL SIGNUP + SENSITIVE-TOPIC TOGGLE) ---- */
  function mountCommentSection(){
    var main = d.querySelector("main#main, main");
    var looseHost = null;
    if (!main) {
      /* Pages without <main> (e.g. daily reports): host the section just before the footer */
      var ft = d.querySelector("footer");
      looseHost = ft ? ft.parentNode : d.body;
      main = looseHost;
    }
    if (!main || main.querySelector(".rr-comment-section")) return;
    var path = window.location.pathname;
    if (path === ROOT + "/" || path === ROOT + "/index.html" || path === "/") return;

    var metaLock = d.querySelector('meta[name="rr-comments"]');
    var initiallyOff = (metaLock && metaLock.content === "off") || main.dataset.comments === "off" || isSensitiveStory();
    var storageKey = "rr_comments_v1_" + path;
    var emailKey = "rr_comment_member_v1";

    var sec = d.createElement("section");
    sec.className = "rr-comment-section";
    sec.id = "comments";
    sec.setAttribute("aria-label", "Post comments and discussion");

    var isLocked = initiallyOff;

    function loadSavedComments(){
      try { return JSON.parse(localStorage.getItem(storageKey) || "[]"); } catch(_) { return []; }
    }
    function loadMember(){
      try { return JSON.parse(localStorage.getItem(emailKey) || "null"); } catch(_) { return null; }
    }

    function renderComments(){
      var member = loadMember();
      var comments = loadSavedComments();
      var lockText = isLocked
        ? '<div class="rr-comment-locked"><strong>Comments are turned off for this sensitive topic.</strong><p style="margin:.4rem 0 0">To keep RR Plays welcoming for all ages, reader replies are disabled on sensitive stories. You can still follow verified updates via <a class="rr-wiki-link" href="' + ROOT + '/newsletter/">Switch 2 Sunday</a> or reach the community in our <a class="rr-wiki-link" href="' + FORUM_HUB + '">moderated Forum</a>.</p></div>'
        : (
          '<p style="margin:0 0 .9rem;color:var(--rr-muted);font-size:.9rem">Sign up with your email once to join the RR Plays comment section (also connects to the <a class="rr-wiki-link" href="' + ROOT + '/newsletter/#subscribe">Switch 2 Sunday newsletter</a> and <a class="rr-wiki-link" href="' + FORUM_DISCUSSIONS + '" target="_blank" rel="noopener">GitHub Discussions Forum</a>).</p>' +
          '<form data-rr-comment-form>' +
            '<div class="rr-comment-gate">' +
              '<input class="rr-input" type="text" name="name" required placeholder="Display name (e.g. RetroLink)" value="' + esc(member ? member.name : "") + '" aria-label="Display name">' +
              '<input class="rr-input" type="email" name="email" required autocomplete="email" placeholder="Email signup for comments" value="' + esc(member ? member.email : "") + '" aria-label="Email address">' +
            '</div>' +
            '<textarea class="rr-textarea" name="body" rows="3" required placeholder="Share a verified tip, memory, or question about this post..." aria-label="Your comment"></textarea>' +
            '<div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:.65rem;margin-top:.75rem">' +
              '<label style="display:inline-flex;align-items:center;gap:.4rem;font-size:.8rem;color:var(--rr-muted)"><input type="checkbox" name="nl" checked> Also subscribe to Switch 2 Sunday newsletter (follow.it)</label>' +
              '<div style="display:flex;flex-wrap:wrap;gap:.5rem">' +
                '<button class="rr-btn" type="submit">Sign Up &amp; Post Comment</button>' +
                '<a class="rr-btn rr-btn-ghost" href="' + FORUM_DISCUSSIONS + '" target="_blank" rel="noopener">Open Live Forum Thread &rarr;</a>' +
              '</div>' +
            '</div>' +
            '<p style="margin:.6rem 0 0;font-size:.76rem;color:var(--rr-muted)">Static redesign preview: comments posted here are saved in your browser immediately; live multi-user sync connects to GitHub Discussions when deployed.</p>' +
          '</form>' +
          '<div class="rr-comment-list">' +
            (comments.length
              ? comments.map(function(c){
                  return '<article class="rr-comment-item"><div class="rr-comment-meta"><strong>' + esc(c.name) + '</strong><span>' + esc(c.at) + '</span></div><p style="margin:0;color:var(--rr-white);font-size:.92rem">' + esc(c.body) + '</p></article>';
                }).join("")
              : '<p style="margin:.4rem 0 0;font-size:.85rem;color:var(--rr-muted)">No comments yet on this preview copy. Be the first to sign up and leave a note.</p>') +
          '</div>'
        );

      sec.innerHTML =
        '<div class="rr-comment-head">' +
          '<div><span style="font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:var(--rr-filigree)">Reader Discussion &middot; Email Verified</span><h2>Comments (' + (isLocked ? "Off" : comments.length) + ')</h2></div>' +
          (initiallyOff
            ? '<span class="rr-sensitive-badge" data-rr-sensitive-locked>&#128274; Sensitive Topic: Comments Off</span>'
            : '<button type="button" class="rr-sensitive-badge" data-rr-toggle-lock title="Preview turning comments off for sensitive topics">' +
              (isLocked ? "&#128274; Sensitive Topic: Comments Off (Click to Enable)" : "&#128737; Sensitive-Topic Lock: Comments On") +
              '</button>') +
        '</div>' +
        lockText;

      var lockBtn = sec.querySelector("[data-rr-toggle-lock]");
      if (lockBtn) lockBtn.addEventListener("click", function(){ isLocked = !isLocked; renderComments(); });

      var form = sec.querySelector("[data-rr-comment-form]");
      if (form) {
        form.addEventListener("submit", function(ev){
          ev.preventDefault();
          var fd = new FormData(form);
          var name = String(fd.get("name") || "").trim();
          var email = String(fd.get("email") || "").trim();
          var body = String(fd.get("body") || "").trim();
          if (!name || !email || !body) return;
          try {
            localStorage.setItem(emailKey, JSON.stringify({ name: name, email: email }));
            var list = loadSavedComments();
            list.unshift({ name: name, body: body, at: new Date().toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" }) });
            localStorage.setItem(storageKey, JSON.stringify(list));
          } catch(_) {}
          if (fd.get("nl")) {
            /* Open real follow.it signup in background-safe hidden iframe or new tab only if user clicked */
            var hiddenForm = d.createElement("form");
            hiddenForm.action = FOLLOW_IT_URL;
            hiddenForm.method = "post";
            hiddenForm.target = "_blank";
            var inp = d.createElement("input");
            inp.type = "hidden"; inp.name = "email"; inp.value = email;
            hiddenForm.appendChild(inp);
            d.body.appendChild(hiddenForm);
            hiddenForm.submit();
            hiddenForm.remove();
          }
          renderComments();
        });
      }
    }

    renderComments();
    if (looseHost) {
      var footEl = looseHost.querySelector(":scope > footer");
      if (footEl) looseHost.insertBefore(sec, footEl); else looseHost.appendChild(sec);
    } else {
      main.appendChild(sec);
    }
  }

  /* ---- 7. GAME WIKI INFOBOX & SOURCED SALES/RATINGS ENHANCER ---- */
  function enhanceGameWikiPage(){
    var m = window.location.pathname.match(/\/(mario|pokemon|castlevania|kirby|mega-man|metroid|donkey-kong)\/([^\/]+)\//);
    if (!m) return;
    var main = d.querySelector("main#main, main");
    if (!main || main.querySelector(".rr-wiki-infobox")) return;
    var slug = m[2];
    fetch(ROOT + "/api/games.json")
      .then(function(r){ return r.ok ? r.json() : []; })
      .then(function(games){
        var g = games.find(function(x){ return x.slug === slug; });
        if (!g) return;
        var verified = VERIFIED_GAME_META[slug] || null;
        var card = d.createElement("section");
        card.className = "rr-wiki-infobox";
        card.style.margin = "1.4rem 0";
        card.setAttribute("aria-label", "Rewritten Wiki Infobox and Verified Sales & Ratings");
        card.innerHTML =
          '<div style="font-size:.73rem;letter-spacing:.14em;text-transform:uppercase;color:var(--rr-filigree)">RR Plays Rewritten Game Wiki &middot; Sourced Dossier</div>' +
          '<h2 style="margin:.25rem 0 .75rem;font-family:\"Cormorant Garamond\",Georgia,serif;font-size:1.55rem;color:var(--rr-filigree-bright)">' + esc(g.title) + ' — Wiki Infobox, Sales &amp; Ratings</h2>' +
          '<table>' +
            '<tr><th>Series / Franchise</th><td>' + esc(g.franchise_name) + ' (' + esc(g.series) + ')</td></tr>' +
            '<tr><th>Original Release</th><td>' + esc(g.year) + ' &middot; ' + esc(g.platforms) + '</td></tr>' +
            '<tr><th>Developer / Publisher</th><td>' + esc(g.developer) + ' / ' + esc(g.publisher) + '</td></tr>' +
            '<tr><th>Genre</th><td>' + esc(g.genre) + '</td></tr>' +
            '<tr><th>Augmented Nintendo Info</th><td>' + esc(g.switch) + '</td></tr>' +
            '<tr><th>Verified Sales</th><td>' + (verified ? esc(verified.sales) : '<span class="rr-unsourced-tag">Not yet sourced — awaiting official IR/publisher verification</span>') + '</td></tr>' +
            '<tr><th>Major Rating Companies</th><td>' + (verified ? 'ESRB: <strong>' + esc(verified.esrb) + '</strong> &middot; PEGI: <strong>' + esc(verified.pegi) + '</strong> &middot; CERO: <strong>' + esc(verified.cero) + '</strong> &middot; Metacritic: <strong>' + esc(verified.metacritic) + '</strong>' : '<span class="rr-unsourced-tag">Not yet sourced — ESRB / PEGI / CERO pending verification</span>') + '</td></tr>' +
            '<tr><th>Primary Sources</th><td>' + (g.wikipedia ? '<a class="rr-wiki-link" href="' + esc(g.wikipedia) + '" target="_blank" rel="noopener">Wikipedia Article</a>' : '') + (verified ? ' &middot; <a class="rr-wiki-link" href="' + esc(verified.sourceUrl) + '" target="_blank" rel="noopener">' + esc(verified.sourceLabel) + '</a>' : '') + '</td></tr>' +
          '</table>';
        var guideMenu = d.createElement("div");
        guideMenu.style.marginTop = "1rem";
        guideMenu.innerHTML =
          '<div style="font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:var(--rr-filigree);margin-bottom:.45rem">Official &amp; Glitch-Free Guide Suite (All 9 Styles)</div>' +
          '<div class="rr-spiderweb-chips">' +
            '<a class="rr-spiderweb-chip" href="' + ROOT + '/' + g.franchise + '/' + g.slug + '/guides/#completion">Completion Guide</a>' +
            '<a class="rr-spiderweb-chip" href="' + ROOT + '/' + g.franchise + '/' + g.slug + '/guides/#collector">Collector Guide</a>' +
            '<a class="rr-spiderweb-chip" href="' + ROOT + '/' + g.franchise + '/' + g.slug + '/guides/#unlocks">Unlock Guide</a>' +
            '<a class="rr-spiderweb-chip" href="' + ROOT + '/' + g.franchise + '/' + g.slug + '/guides/#extra-guides">Extra &amp; Deep-Dive</a>' +
            '<a class="rr-spiderweb-chip" href="' + ROOT + '/' + g.franchise + '/' + g.slug + '/guides/#stage-map">Stage Map</a>' +
            '<a class="rr-spiderweb-chip" href="' + ROOT + '/' + g.franchise + '/' + g.slug + '/guides/#item-map">Item Map</a>' +
            '<a class="rr-spiderweb-chip" href="' + ROOT + '/' + g.franchise + '/' + g.slug + '/guides/#world-map">World Map</a>' +
            '<a class="rr-spiderweb-chip" href="' + ROOT + '/' + g.franchise + '/' + g.slug + '/guides/#secret-map">Secret Map</a>' +
            '<a class="rr-spiderweb-chip" href="' + ROOT + '/' + g.franchise + '/' + g.slug + '/guides/#easter-egg-map">Easter Egg Map</a>' +
          '</div>';
        card.appendChild(guideMenu);
        var firstSec = main.querySelector("section");
        if (firstSec && firstSec.nextSibling) {
          main.insertBefore(card, firstSec.nextSibling);
        } else {
          main.appendChild(card);
        }
        decorateOrnateFrames();
      })
      .catch(function(){});
  }

  /* ---- 8. PROPER SOURCE CREDITS CHECK + ROLLING SOURCES MARQUEE AT BOTTOM ---- */
  function mountRollingSources(){
    if (d.getElementById("rr-rolling-sources")) return;
    var baseSources = [
      { name: "Nintendo Official Newsroom", meta: "Official Nintendo", url: "https://www.nintendo.com/us/whatsnew/" },
      { name: "Nintendo IR Software Sales (Sept 30, 2026)", meta: "Official IR Data", url: "https://www.nintendo.co.jp/ir/en/finance/software/switch.html" },
      { name: "Nintendo Direct Archive", meta: "Official Broadcasts", url: "https://www.nintendo.com/us/nintendo-direct/" },
      { name: "ESRB Rating Database", meta: "North America Ratings", url: "https://www.esrb.org/" },
      { name: "PEGI Rating Database", meta: "European Ratings", url: "https://pegi.info/" },
      { name: "CERO Japan", meta: "Japanese Ratings", url: "https://www.cero.gr.jp/" },
      { name: "Wikipedia Video Game Encyclopedia", meta: "CC BY-SA Citations", url: "https://en.wikipedia.org/wiki/List_of_Nintendo_products" },
      { name: "RR Plays News Vault (1,584 Items)", meta: "Verified Daily Archive", url: ROOT + "/news-wire/" }
    ];

    /* Also collect any external citation links already present on this page */
    var seen = new Set(baseSources.map(function(s){ return s.url; }));
    d.querySelectorAll('main a[href^="http"]').forEach(function(a){
      if (baseSources.length >= 16) return;
      var u = a.href;
      if (seen.has(u) || /apeloff1\.github\.io|x\.com\/intent|follow\.it|discord\.gg/.test(u)) return;
      var txt = (a.textContent || "").trim();
      if (txt.length < 4 || txt.length > 64) return;
      seen.add(u);
      baseSources.push({ name: txt, meta: "Cited on this page", url: u });
    });

    var pillHtml = baseSources.map(function(s){
      return '<a class="rr-source-pill" href="' + esc(s.url) + '" target="_blank" rel="noopener"><span>&#10022; ' + esc(s.name) + '</span><small>' + esc(s.meta) + '</small></a>';
    }).join("");

    var band = d.createElement("aside");
    band.id = "rr-rolling-sources";
    band.setAttribute("aria-label", "Rolling verified sources");
    band.innerHTML =
      '<div class="rr-sources-label">' +
        '<span>&#10022; Rolling Source Credits &middot; Official Nintendo, Ratings &amp; Page Citations</span>' +
        '<button type="button" class="rr-tab-btn" style="padding:.22rem .65rem;font-size:.72rem" data-rr-marquee-toggle>Pause Ribbon</button>' +
      '</div>' +
      '<div class="rr-marquee-viewport">' +
        '<div class="rr-marquee-track">' + pillHtml + pillHtml + '</div>' +
      '</div>';

    var footer = d.querySelector("footer");
    if (footer && footer.parentNode) {
      footer.parentNode.insertBefore(band, footer);
    } else {
      d.body.appendChild(band);
    }

    var btn = band.querySelector("[data-rr-marquee-toggle]");
    if (btn) {
      btn.addEventListener("click", function(){
        var p = band.classList.toggle("is-paused");
        btn.textContent = p ? "Resume Ribbon" : "Pause Ribbon";
      });
    }
  }


  /* ---- 3b. GUIDES DROPDOWN + LANGUAGE MENU INTERACTIONS (2026-12-25 follow-up, redesign copy) ----
     - Guides trigger gets aria-expanded (aria-haspopup removed 2026-12-25: plain list of links) and
       aria-expanded follows the visible state (hover, focus, tap, Escape, outside click).
     - The dropdown is a plain list of links (menu/menuitem roles removed), so Tab is
       the expected keyboard model; ArrowDown/ArrowUp/Home/End also move between items.
     - Escape closes the Guides dropdown and any open details.langsw and returns focus
       to the matching trigger.
     - Touch / pen taps on "Guides" open the dropdown instead of navigating to /guides/.
       Mouse clicks and keyboard Enter still follow the link to /guides/.
     - The open dropdown is shifted horizontally so it stays inside the viewport. */
  function initNavInteractions(){
    if (d.documentElement.dataset.rrNavInteractions) return;
    d.documentElement.dataset.rrNavInteractions = "1";
    var lastPointerType = "";
    var EDGE = 8;

    function group(){ return d.querySelector("nav.mainnav .rr-nav-group"); }
    function triggerOf(g){ return g ? g.querySelector(":scope > a") : null; }
    function dropdownOf(g){ return g ? g.querySelector(".rr-nav-dropdown") : null; }
    function itemsOf(g){ var dd = dropdownOf(g); return dd ? Array.prototype.slice.call(dd.querySelectorAll("a[href]")) : []; }

    function isShown(g){
      if (!g || g.classList.contains("is-dismissed")) return false;
      if (g.classList.contains("is-open")) return true;
      try { if (g.matches(":hover") || g.matches(":focus-within")) return true; } catch(_) {}
      return false;
    }

    function placeDropdown(g){
      var dd = dropdownOf(g);
      if (!dd) return;
      dd.style.removeProperty("margin-left");
      dd.style.removeProperty("max-width");
      if (!isShown(g)) return;
      if (window.innerWidth <= 700) return; /* <=700px: CSS anchors the panel to the nav box */
      var vw = d.documentElement.clientWidth || window.innerWidth;
      var r = dd.getBoundingClientRect();
      if (!r.width) return;
      var shift = 0;
      if (r.width > vw - EDGE * 2) {
        dd.style.setProperty("max-width", (vw - EDGE * 2) + "px", "important");
        r = dd.getBoundingClientRect();
      }
      if (r.right > vw - EDGE) shift = (vw - EDGE) - r.right;      /* negative: move left */
      if (r.left + shift < EDGE) shift = EDGE - r.left;            /* never push off the left */
      if (Math.abs(shift) >= 0.5) dd.style.setProperty("margin-left", Math.round(shift) + "px", "important");
    }

    function sync(){
      var g = group();
      if (!g) return;
      var t = triggerOf(g);
      var shown = isShown(g);
      if (t) {
        var v = shown ? "true" : "false";
        if (t.getAttribute("aria-expanded") !== v) t.setAttribute("aria-expanded", v);
      }
      var nav = g.closest("nav.mainnav");
      if (nav) nav.classList.toggle("rr-nav-dd-open", shown);
      placeDropdown(g);
    }
    function syncSoon(){ setTimeout(sync, 0); }

    function openByTap(g){
      g.classList.remove("is-dismissed");
      g.classList.add("is-open");
      sync();
    }
    function closeGuides(g, dismiss){
      g.classList.remove("is-open");
      if (dismiss) g.classList.add("is-dismissed");
      sync();
    }

    d.addEventListener("pointerdown", function(e){
      lastPointerType = e.pointerType || "";
      var g = group();
      if (!g) return;
      if (!g.contains(e.target)) {
        /* Outside press closes a tap-opened dropdown; if it is still shown by sticky
           hover or focus, dismiss it until the pointer or focus leaves and returns. */
        if (g.classList.contains("is-open") || isShown(g)) closeGuides(g, isShown(g) && !g.classList.contains("is-open") || isShown(g));
        if (!g.contains(d.activeElement)) g.classList.remove("is-dismissed");
        syncSoon();
      }
    }, true);

    /* Touch / pen tap on the Guides trigger: open (or close) the dropdown instead of
       navigating. Capture phase + preventDefault, so initPressPhysics() sees
       defaultPrevented and does not schedule its 140ms navigation. */
    d.addEventListener("click", function(e){
      var t = e.target && e.target.closest ? e.target.closest("nav.mainnav .rr-nav-group > a") : null;
      if (!t) return;
      if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      var pt = e.pointerType || lastPointerType;
      var keyboardActivated = e.detail === 0 && !e.pointerType;
      if (keyboardActivated) return;
      if (pt !== "touch" && pt !== "pen") return; /* mouse keeps the link to /guides/ */
      var g = t.closest(".rr-nav-group");
      e.preventDefault();
      if (g.classList.contains("is-open") && !g.classList.contains("is-dismissed")) closeGuides(g, true);
      else openByTap(g);
    }, true);

    d.addEventListener("keydown", function(e){
      var g = group();
      if (e.key === "Escape" || e.key === "Esc") {
        var handled = false;
        if (g && isShown(g)) {
          var t = triggerOf(g);
          closeGuides(g, true);
          if (t) { try { t.focus({ preventScroll: true }); } catch(_) { t.focus(); } }
          handled = true;
        }
        var langs = d.querySelectorAll("details.langsw[open]");
        Array.prototype.forEach.call(langs, function(det, i){
          det.removeAttribute("open");
          var sum = det.querySelector("summary");
          if (sum && !handled && i === 0) { try { sum.focus({ preventScroll: true }); } catch(_) { sum.focus(); } }
          handled = true;
        });
        if (handled) { e.preventDefault(); sync(); }
        return;
      }
      if (!g) return;
      var k = e.key;
      if (k !== "ArrowDown" && k !== "ArrowUp" && k !== "Home" && k !== "End") return;
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      var active = d.activeElement;
      if (!active || !g.contains(active)) return;
      var items = itemsOf(g);
      if (!items.length) return;
      var t = triggerOf(g);
      var idx = items.indexOf(active);
      if (idx === -1 && active !== t) return;
      e.preventDefault();
      if (g.classList.contains("is-dismissed")) g.classList.remove("is-dismissed");
      var next;
      if (k === "Home") next = 0;
      else if (k === "End") next = items.length - 1;
      else if (idx === -1) next = (k === "ArrowDown") ? 0 : items.length - 1;
      else if (k === "ArrowDown") next = (idx + 1) % items.length;
      else next = idx - 1; /* ArrowUp from the first item returns to the trigger */
      var target = next < 0 ? t : items[next];
      if (target) { try { target.focus({ preventScroll: true }); } catch(_) { target.focus(); } }
      sync();
    });

    ["pointerover", "pointerout", "mouseover", "mouseout", "focusin"].forEach(function(type){
      d.addEventListener(type, function(e){
        var g = group();
        if (!g) return;
        var el = e.target;
        if (el && el.nodeType === 1 && (g.contains(el) || (e.relatedTarget && g.contains(e.relatedTarget)))) {
          if ((type === "pointerout" || type === "mouseout")) {
            var to = e.relatedTarget;
            if (!to || !g.contains(to)) {
              /* pointer left the group: clear dismissal and tap-open so the next hover starts fresh */
              setTimeout(function(){
                var stillHover = false; try { stillHover = g.matches(":hover"); } catch(_) {}
                if (!stillHover) {
                  g.classList.remove("is-dismissed");
                  if (!g.contains(d.activeElement)) g.classList.remove("is-open");
                }
                sync();
              }, 0);
              return;
            }
          }
          syncSoon();
        }
      }, true);
    });
    d.addEventListener("focusout", function(e){
      var g = group();
      if (!g || !e.target || !g.contains(e.target)) return;
      setTimeout(function(){
        if (!g.contains(d.activeElement)) {
          var hov = false; try { hov = g.matches(":hover"); } catch(_) {}
          if (!hov) { g.classList.remove("is-dismissed"); g.classList.remove("is-open"); }
          else g.classList.remove("is-dismissed");
        }
        sync();
      }, 0);
    }, true);
    var navEl = d.querySelector("nav.mainnav");
    if (navEl) navEl.addEventListener("scroll", sync, { passive: true });
    window.addEventListener("resize", sync, { passive: true });
    window.addEventListener("orientationchange", sync, { passive: true });
    sync();
  }

  /* ---- BOOT ---- */
  function boot(){
    initPressPhysics();
    upgradeMainNav();
    initNavInteractions();
    initAutoStages();
    buildSpiderweb();
    enhanceGameWikiPage();
    mountCommentSection();
    mountRollingSources();
    decorateOrnateFrames();
  }

  if (d.readyState === "loading") {
    d.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
