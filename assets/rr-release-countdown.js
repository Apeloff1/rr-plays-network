/* RR Plays release countdown for unreleased games.
   Timezone: the visitor's own timezone from Intl.DateTimeFormat().resolvedOptions().timeZone.
   A dated release counts down to 00:00 on the announced release day in the visitor's timezone,
   because the official announcements give a day but no release hour. Remaining time is the
   real elapsed time to that moment, shown as days, hours, minutes and seconds.
   Language: labels follow the page's <html lang>. */
(function () {
  var L = {
    en: { up: "Upcoming", cd: "Countdown to release", d: "days", h: "hours", m: "minutes", s: "seconds", rel: "Release date", win: "Announced release window", winNote: "No release day has been announced, so there is no day-by-day countdown yet.", none: "Release date not announced", out: "Released", tz: "Your timezone", src: "Source", local: "Counts to the start of release day in your timezone." },
    de: { up: "Demnächst", cd: "Countdown bis zur Veröffentlichung", d: "Tage", h: "Stunden", m: "Minuten", s: "Sekunden", rel: "Veröffentlichungsdatum", win: "Angekündigter Veröffentlichungszeitraum", winNote: "Ein Veröffentlichungstag wurde noch nicht angekündigt, daher gibt es noch keinen Countdown.", none: "Veröffentlichungsdatum nicht angekündigt", out: "Erschienen", tz: "Deine Zeitzone", src: "Quelle", local: "Zählt bis zum Beginn des Veröffentlichungstags in deiner Zeitzone." },
    es: { up: "Próximamente", cd: "Cuenta atrás para el lanzamiento", d: "días", h: "horas", m: "minutos", s: "segundos", rel: "Fecha de lanzamiento", win: "Periodo de lanzamiento anunciado", winNote: "Aún no se ha anunciado un día de lanzamiento, así que todavía no hay cuenta atrás.", none: "Fecha de lanzamiento no anunciada", out: "Ya disponible", tz: "Tu zona horaria", src: "Fuente", local: "Cuenta hasta el inicio del día de lanzamiento en tu zona horaria." },
    fr: { up: "À venir", cd: "Compte à rebours avant la sortie", d: "jours", h: "heures", m: "minutes", s: "secondes", rel: "Date de sortie", win: "Période de sortie annoncée", winNote: "Aucun jour de sortie n'a encore été annoncé, il n'y a donc pas encore de compte à rebours.", none: "Date de sortie non annoncée", out: "Disponible", tz: "Votre fuseau horaire", src: "Source", local: "Compte jusqu'au début du jour de sortie dans votre fuseau horaire." },
    it: { up: "In arrivo", cd: "Conto alla rovescia all'uscita", d: "giorni", h: "ore", m: "minuti", s: "secondi", rel: "Data di uscita", win: "Periodo di uscita annunciato", winNote: "Non è ancora stato annunciato un giorno di uscita, quindi non c'è ancora un conto alla rovescia.", none: "Data di uscita non annunciata", out: "Disponibile", tz: "Il tuo fuso orario", src: "Fonte", local: "Conta fino all'inizio del giorno di uscita nel tuo fuso orario." },
    ja: { up: "発売予定", cd: "発売までのカウントダウン", d: "日", h: "時間", m: "分", s: "秒", rel: "発売日", win: "発表済みの発売時期", winNote: "発売日はまだ発表されていないため、日単位のカウントダウンはまだ表示できません。", none: "発売日は未発表です", out: "発売済み", tz: "お使いのタイムゾーン", src: "出典", local: "お使いのタイムゾーンでの発売日の開始時点までを数えます。" },
    nb: { up: "Kommer snart", cd: "Nedtelling til lansering", d: "dager", h: "timer", m: "minutter", s: "sekunder", rel: "Lanseringsdato", win: "Annonsert lanseringsperiode", winNote: "Ingen lanseringsdag er annonsert ennå, så det er ingen nedtelling ennå.", none: "Lanseringsdato ikke annonsert", out: "Lansert", tz: "Din tidssone", src: "Kilde", local: "Teller ned til starten av lanseringsdagen i din tidssone." },
    nl: { up: "Binnenkort", cd: "Aftellen naar de release", d: "dagen", h: "uur", m: "minuten", s: "seconden", rel: "Releasedatum", win: "Aangekondigde releaseperiode", winNote: "Er is nog geen releasedag aangekondigd, dus er is nog geen aftelling.", none: "Releasedatum niet aangekondigd", out: "Uitgebracht", tz: "Jouw tijdzone", src: "Bron", local: "Telt af tot het begin van de releasedag in jouw tijdzone." },
    pl: { up: "Wkrótce", cd: "Odliczanie do premiery", d: "dni", h: "godz.", m: "min", s: "sek.", rel: "Data premiery", win: "Zapowiedziany okres premiery", winNote: "Dzień premiery nie został jeszcze ogłoszony, więc nie ma jeszcze odliczania.", none: "Data premiery nie została ogłoszona", out: "Wydana", tz: "Twoja strefa czasowa", src: "Źródło", local: "Odlicza do początku dnia premiery w Twojej strefie czasowej." },
    pt: { up: "Em breve", cd: "Contagem regressiva para o lançamento", d: "dias", h: "horas", m: "minutos", s: "segundos", rel: "Data de lançamento", win: "Período de lançamento anunciado", winNote: "Nenhum dia de lançamento foi anunciado ainda, então ainda não há contagem regressiva.", none: "Data de lançamento não anunciada", out: "Lançado", tz: "Seu fuso horário", src: "Fonte", local: "Conta até o início do dia de lançamento no seu fuso horário." },
    ru: { up: "Скоро", cd: "Обратный отсчёт до выхода", d: "дн.", h: "ч", m: "мин", s: "с", rel: "Дата выхода", win: "Объявленный период выхода", winNote: "День выхода пока не объявлен, поэтому обратного отсчёта пока нет.", none: "Дата выхода не объявлена", out: "Вышла", tz: "Ваш часовой пояс", src: "Источник", local: "Отсчёт до начала дня выхода в вашем часовом поясе." },
    zh: { up: "即将推出", cd: "发售倒计时", d: "天", h: "小时", m: "分钟", s: "秒", rel: "发售日", win: "已公布的发售时间", winNote: "尚未公布具体发售日，因此暂无逐日倒计时。", none: "发售日尚未公布", out: "已发售", tz: "您的时区", src: "来源", local: "倒计时至您所在时区发售日的开始时刻。" },
    af: { up: "Binnekort", cd: "Aftelling tot vrystelling", d: "dae", h: "ure", m: "minute", s: "sekondes", rel: "Vrystellingsdatum", win: "Aangekondigde vrystellingstydperk", winNote: "Geen vrystellingsdag is nog aangekondig nie, so daar is nog geen aftelling nie.", none: "Vrystellingsdatum nie aangekondig nie", out: "Vrygestel", tz: "Jou tydsone", src: "Bron", local: "Tel af tot die begin van die vrystellingsdag in jou tydsone." }
  };
  function lang() {
    var l = (document.documentElement.getAttribute("lang") || "en").toLowerCase();
    if (l.indexOf("zh") === 0) return "zh";
    if (l.indexOf("pt") === 0) return "pt";
    if (l.indexOf("es") === 0) return "es";
    if (l === "no" || l.indexOf("nb") === 0 || l.indexOf("nn") === 0) return "nb";
    var k = l.split("-")[0];
    return L[k] ? k : "en";
  }
  function tzName() {
    try { return Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (e) { return ""; }
  }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function fmtDate(iso, lg) {
    var p = iso.split("-").map(Number);
    var d = new Date(p[0], p[1] - 1, p[2]);
    try { return new Intl.DateTimeFormat(document.documentElement.lang || lg, { year: "numeric", month: "long", day: "numeric" }).format(d); }
    catch (e) { return iso; }
  }
  function unit(v, label) {
    return '<span class="rr-rc-unit"><b>' + v + '</b><small>' + label + '</small></span>';
  }
  function render(el, t) {
    var kind = el.getAttribute("data-rr-kind");
    var compact = el.getAttribute("data-rr-compact") === "1";
    var srcLabel = el.getAttribute("data-rr-source-label");
    var srcUrl = el.getAttribute("data-rr-source-url");
    var srcHtml = (!compact && srcLabel && srcUrl) ? ' <a class="rr-rc-src" href="' + srcUrl + '" target="_blank" rel="noopener">' + t.src + ': ' + srcLabel + '</a>' : "";
    if (kind === "window") {
      var w = el.getAttribute("data-rr-window") || "";
      el.innerHTML = '<span class="rr-rc-badge">' + t.up + '</span> <span class="rr-rc-text">' + t.win + ': <b>' + w + '</b></span>' + (compact ? "" : ' <span class="rr-rc-note">' + t.winNote + '</span>' + srcHtml);
      return;
    }
    if (kind !== "date") {
      el.innerHTML = '<span class="rr-rc-badge">' + t.up + '</span> <span class="rr-rc-text">' + t.none + '</span>';
      return;
    }
    var iso = el.getAttribute("data-rr-date");
    var p = iso.split("-").map(Number);
    // Start of the announced release day in the visitor's own timezone.
    var target = new Date(p[0], p[1] - 1, p[2], 0, 0, 0, 0).getTime();
    var diff = target - Date.now();
    var dateTxt = fmtDate(iso, lang());
    if (diff <= 0) {
      el.innerHTML = '<span class="rr-rc-badge">' + t.out + '</span> <span class="rr-rc-text">' + t.rel + ': <b>' + dateTxt + '</b></span>';
      return;
    }
    var sec = Math.floor(diff / 1000);
    var dd = Math.floor(sec / 86400), hh = Math.floor((sec % 86400) / 3600), mm = Math.floor((sec % 3600) / 60), ss = sec % 60;
    if (compact) {
      el.innerHTML = '<span class="rr-rc-badge">' + t.up + '</span> <span class="rr-rc-compact">' + dd + ' ' + t.d + ' ' + pad(hh) + ':' + pad(mm) + ':' + pad(ss) + '</span>';
      return;
    }
    var tz = tzName();
    el.innerHTML = '<div class="rr-rc-head"><span class="rr-rc-badge">' + t.up + '</span> <span class="rr-rc-title">' + t.cd + '</span></div>' +
      '<div class="rr-rc-clock" role="timer" aria-live="off">' + unit(dd, t.d) + unit(pad(hh), t.h) + unit(pad(mm), t.m) + unit(pad(ss), t.s) + '</div>' +
      '<div class="rr-rc-meta">' + t.rel + ': <b>' + dateTxt + '</b>' + (tz ? ' &middot; ' + t.tz + ': <b>' + tz + '</b>' : '') + srcHtml + '</div>' +
      '<div class="rr-rc-note">' + t.local + '</div>';
  }
  function tick() {
    var t = L[lang()];
    var els = document.querySelectorAll("[data-rr-countdown]");
    for (var i = 0; i < els.length; i++) render(els[i], t);
  }
  function start() { tick(); setInterval(tick, 1000); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
