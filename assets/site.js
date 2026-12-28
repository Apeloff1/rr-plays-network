/* RR Plays Network UI: theme, search, Switch 2 style selection, gallery, blurbs, newsletter */
(()=>{"use strict";
const d=document,h=d.documentElement,R=h.dataset.root||"",CFG=window.RR||{};
const RM=matchMedia("(prefers-reduced-motion: reduce)").matches;
const ls={g(k){try{return localStorage.getItem(k)}catch(e){return null}},s(k,v){try{localStorage.setItem(k,v)}catch(e){}}};
const ss={g(k){try{return sessionStorage.getItem(k)}catch(e){return null}},s(k,v){try{sessionStorage.setItem(k,v)}catch(e){}}};
const $$=(s,c=d)=>[...c.querySelectorAll(s)];
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const vt=f=>{if(d.startViewTransition&&!RM)d.startViewTransition(f);else f()};

/* theme */
const tb=d.querySelector("[data-theme-toggle]");
const paintT=()=>{if(!tb)return;const dk=h.dataset.theme==="dark";tb.setAttribute("aria-pressed",String(dk));tb.setAttribute("aria-label",dk?"Switch to day mode":"Switch to night mode");tb.title=tb.getAttribute("aria-label")};
paintT();
if(tb)tb.addEventListener("click",()=>{const n=h.dataset.theme==="dark"?"light":"dark";ls.s("rr-theme",n);vt(()=>{h.dataset.theme=n;paintT()})});
matchMedia("(prefers-color-scheme: dark)").addEventListener("change",e=>{if(!ls.g("rr-theme")){h.dataset.theme=e.matches?"dark":"light";paintT()}});

/* select sound, off by default */
let sfx=ls.g("rr-sfx")==="1",ac=null,lastSel=null;
const sb=d.querySelector("[data-sfx-toggle]");
const paintS=()=>{if(!sb)return;sb.setAttribute("aria-pressed",String(sfx));sb.setAttribute("aria-label",sfx?"Turn select sound off":"Turn select sound on");sb.title=sb.getAttribute("aria-label");sb.classList.toggle("on",sfx)};
paintS();
const blip=(f=880)=>{if(!sfx)return;try{ac=ac||new(window.AudioContext||window.webkitAudioContext)();const t=ac.currentTime,o=ac.createOscillator(),g=ac.createGain();o.type="triangle";o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f*1.5,t+.05);g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(.07,t+.01);g.gain.exponentialRampToValueAtTime(.0001,t+.11);o.connect(g).connect(ac.destination);o.start(t);o.stop(t+.12)}catch(e){}};
if(sb)sb.addEventListener("click",()=>{sfx=!sfx;ls.s("rr-sfx",sfx?"1":"0");paintS();blip(1200)});
d.addEventListener("focusin",e=>{const s=e.target.closest&&e.target.closest(".sel");if(s&&s!==lastSel){lastSel=s;blip()}});
d.addEventListener("pointerover",e=>{const s=e.target.closest&&e.target.closest(".sel");if(s&&s!==lastSel){lastSel=s;blip()}});

/* arrow-key navigation between cards, like the Switch 2 home menu */
d.addEventListener("keydown",e=>{
 const k=e.key;if(!["ArrowLeft","ArrowRight","ArrowUp","ArrowDown"].includes(k)||e.altKey||e.ctrlKey||e.metaKey)return;
 const a=d.activeElement;if(!a||!a.classList||!a.classList.contains("sel"))return;
 const scope=a.closest("dialog")||d.body;const items=$$(".sel",scope).filter(x=>x.offsetParent!==null&&!x.closest("[hidden]"));
 const r=a.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2,hz=k==="ArrowLeft"||k==="ArrowRight";
 let best=null,bd=1e9;
 for(const x of items){if(x===a)continue;const q=x.getBoundingClientRect(),dx=q.left+q.width/2-cx,dy=q.top+q.height/2-cy;
  const ok=k==="ArrowRight"?dx>4:k==="ArrowLeft"?dx<-4:k==="ArrowDown"?dy>4:dy<-4;if(!ok)continue;
  const dist=hz?Math.abs(dx)+Math.abs(dy)*3:Math.abs(dy)+Math.abs(dx)*.6;if(dist<bd){bd=dist;best=x}}
 if(best){e.preventDefault();best.focus({preventScroll:true});best.scrollIntoView({block:"nearest",inline:"nearest",behavior:RM?"instant":"smooth"})}
});

/* scroll reveal */
const rv=$$(".reveal");
if(!RM&&"IntersectionObserver" in window){
 const vh=innerHeight;rv.forEach(x=>{if(x.getBoundingClientRect().top<vh)x.classList.add("in")});h.classList.add("rv");
 const io=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){en.target.classList.add("in");io.unobserve(en.target)}}),{rootMargin:"0px 0px -6% 0px"});
 rv.forEach(x=>{if(!x.classList.contains("in"))io.observe(x)});
}

/* reading progress + back to top */
const pb=d.querySelector(".progress span"),tt=d.querySelector(".totop");let tick=false;
const onS=()=>{tick=false;const y=scrollY,m=d.documentElement.scrollHeight-innerHeight;if(pb)pb.style.transform="scaleX("+(m>0?Math.min(1,y/m):0)+")";if(tt)tt.classList.toggle("show",y>700)};
addEventListener("scroll",()=>{if(!tick){tick=true;requestAnimationFrame(onS)}},{passive:true});onS();
if(tt)tt.addEventListener("click",()=>{scrollTo({top:0,behavior:RM?"instant":"smooth"});const f=d.querySelector("h1");if(f){f.setAttribute("tabindex","-1");f.focus({preventScroll:true})}});

/* galleries */
$$(".gallery").forEach(g=>{const t=g.querySelector(".g-track"),sl=$$(".g-slide",g),p=g.querySelector(".g-prev"),n=g.querySelector(".g-next"),c=g.querySelector(".g-count");if(!t)return;
 const cur=()=>{let i=0,b=1e9;sl.forEach((s,j)=>{const dd=Math.abs(s.offsetLeft-t.scrollLeft-t.offsetLeft);if(dd<b){b=dd;i=j}});return i};
 const up=()=>{const i=cur();if(c)c.textContent=(i+1)+" / "+sl.length;if(p)p.disabled=t.scrollLeft<8;if(n)n.disabled=t.scrollLeft+t.clientWidth>=t.scrollWidth-8};
 const go=dir=>{const i=Math.max(0,Math.min(sl.length-1,cur()+dir));t.scrollTo({left:sl[i].offsetLeft-t.offsetLeft,behavior:RM?"instant":"smooth"});blip(dir>0?990:780)};
 if(p)p.addEventListener("click",()=>go(-1));if(n)n.addEventListener("click",()=>go(1));
 t.addEventListener("keydown",e=>{if(e.key==="ArrowRight"){e.preventDefault();go(1)}if(e.key==="ArrowLeft"){e.preventDefault();go(-1)}});
 t.addEventListener("scroll",()=>requestAnimationFrame(up),{passive:true});up();
});

/* rotating blurbs: variant 1 is in the HTML, the rest rotate for visitors */
const bl=$$("[data-alt]");
if(bl.length){
 let visit=+ss.g("rr-visit")||0;if(!visit){visit=(+ls.g("rr-visits")||0)+1;ls.s("rr-visits",visit);ss.s("rr-visit",visit)}
 bl.forEach(el=>{let v=[el.textContent];try{v=v.concat(JSON.parse(el.dataset.alt))}catch(e){}el._v=v;
  
  el._i=0});
 /* measure variant heights off the critical path so long blurbs never jump */
 const idle=window.requestIdleCallback||(f=>setTimeout(f,400));
 idle(()=>{bl.forEach(el=>{const v=el._v;let mx=0;const o=el.textContent;for(const t of v){el.textContent=t;mx=Math.max(mx,el.offsetHeight)}el.textContent=o;if(mx)el.style.minHeight=mx+"px";
  const start=(visit-1)%v.length;if(start&&!RM){el._i=start;el.textContent=v[start]}})});
 /* 2027 calm reading: static blurbs, no timed text-swap flicker */
}

/* favourite series chips reorder the home grid */
const favs=new Set((ls.g("rr-favs")||"").split(",").filter(Boolean));
const applyF=()=>{$$("[data-favgrid] [data-fr]").forEach(t=>{t.style.order=favs.has(t.dataset.fr)?"-1":"0"});$$("[data-fav]").forEach(c=>c.setAttribute("aria-pressed",String(favs.has(c.dataset.fav))))};
$$("[data-fav]").forEach(c=>c.addEventListener("click",()=>{const f=c.dataset.fav;favs.has(f)?favs.delete(f):favs.add(f);ls.s("rr-favs",[...favs].join(","));vt(applyF);blip(favs.has(f)?1100:700)}));
applyF();

/* share */
$$("[data-share=copy]").forEach(b=>b.addEventListener("click",async()=>{try{await navigator.clipboard.writeText(location.href.split("#")[0]);const o=b.textContent;b.textContent="Link copied";setTimeout(()=>b.textContent=o,1800)}catch(e){}}));
$$("[data-share=native]").forEach(b=>{if(!navigator.share){b.hidden=true;return}b.addEventListener("click",()=>navigator.share({title:d.title,url:location.href.split("#")[0]}).catch(()=>{}))});

/* modal helper with focus trap */
const trap=dl=>dl.addEventListener("keydown",e=>{if(e.key!=="Tab")return;const f=$$("a[href],button:not([disabled]),input,[tabindex]:not([tabindex='-1'])",dl).filter(x=>x.offsetParent!==null);if(!f.length)return;const a=f[0],z=f[f.length-1];if(e.shiftKey&&d.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&d.activeElement===z){e.preventDefault();a.focus()}});

/* instant search (Ctrl/Cmd-K) */
let idx=null,sd=null;
const loadIdx=()=>idx?Promise.resolve(idx):fetch(R+"/search.json").then(r=>r.json()).then(j=>idx=j).catch(()=>idx=[]);
const norm=s=>s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"");
const renderS=()=>{const q=norm(sd.querySelector(".s-in").value.trim()),ul=sd.querySelector(".s-res");if(!idx){ul.innerHTML="<li class='s-hint'>Loading…</li>";return}
 const tk=q.split(/\s+/).filter(Boolean);let res;
 if(!tk.length)res=idx.filter(x=>x.p).slice(0,10);else res=idx.map(x=>{const t=norm(x.t),s=norm(x.s+" "+(x.k||""));let sc=0;for(const w of tk){if(t.startsWith(w))sc+=6;else if(t.includes(" "+w))sc+=4;else if(t.includes(w))sc+=3;else if(s.includes(w))sc+=1;else return null}return[sc+(x.p?1:0),x]}).filter(Boolean).sort((a,b)=>b[0]-a[0]).slice(0,14).map(a=>a[1]);
 ul.innerHTML=res.length?res.map(x=>"<li><a class='sel' href='"+esc(x.u)+"'><b>"+esc(x.t)+"</b><small>"+esc(x.s)+"</small></a></li>").join(""):"<li class='s-hint'>No matches yet. Try a game, a series or a console.</li>"};
const openS=q=>{if(!sd){sd=d.createElement("dialog");sd.className="search";sd.setAttribute("aria-label","Search the RR Plays Network");
 sd.innerHTML="<div class='dlg framed'><button class='x' type='button' aria-label='Close search'>×</button><label for='rr-q' class='k' style='font-weight:800;color:var(--red);font-size:.8rem;text-transform:uppercase;letter-spacing:.08em'>Search games, series and news</label><input id='rr-q' class='s-in' type='search' placeholder='Try “Kirby”, “Metroid Prime” or “Game Boy”'><ul class='s-res'></ul><p class='s-hint'>↑ ↓ to move · Enter to open · Esc to close</p></div>";
 d.body.appendChild(sd);const inp=sd.querySelector(".s-in");inp.setAttribute("autocomplete","off");inp.setAttribute("spellcheck","false");
 inp.addEventListener("input",renderS);inp.addEventListener("keydown",e=>{if(e.key==="ArrowDown"){const f=sd.querySelector(".s-res a");if(f){e.preventDefault();f.focus()}}if(e.key==="Enter"){const f=sd.querySelector(".s-res a");if(f){e.preventDefault();location.href=f.href}}});
 sd.querySelector(".x").addEventListener("click",()=>sd.close());sd.addEventListener("click",e=>{if(e.target===sd)sd.close()});trap(sd)}
 const inp=sd.querySelector(".s-in");if(typeof q==="string")inp.value=q;sd.showModal();inp.focus();renderS();loadIdx().then(renderS)};
$$("[data-search]").forEach(b=>b.addEventListener("click",()=>openS()));
d.addEventListener("keydown",e=>{if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==="k"){e.preventDefault();openS()}else if(e.key==="/"&&!/INPUT|TEXTAREA|SELECT/.test(d.activeElement.tagName)&&!(sd&&sd.open)){e.preventDefault();openS()}});
const qp=new URLSearchParams(location.search).get("q");if(qp)openS(qp);
const mac=/Mac|iPhone|iPad/.test(navigator.platform||navigator.userAgent);$$(".kbd[data-k]").forEach(k=>k.textContent=mac?"⌘K":"Ctrl K");

/* newsletter popup after the 3rd click-through */
let depth=+ss.g("rr-depth")||0;
try{const u=new URL(d.referrer);if(u.origin===location.origin&&u.pathname.startsWith(R+"/")&&u.pathname!==location.pathname){depth++;ss.s("rr-depth",depth)}}catch(e){}
const NL="rr-nl-done";
const done=v=>ls.s(NL,v||"1");
const showNL=()=>{if(ls.g(NL)||d.querySelector("dialog[open]"))return;
 const dl=d.createElement("dialog");dl.className="nl";dl.setAttribute("aria-labelledby","nl-t");dl.setAttribute("aria-describedby","nl-d");
 const T=CFG.nl||{},ep=CFG.nlEndpoint,page=CFG.nlPage||(R+"/newsletter/"),feed=CFG.nlFeed||(R+"/newsletter/feed.xml");
 const form=ep?"<form class='row nl-form' novalidate><label for='nl-e' class='k' style='flex-basis:100%'>"+esc(T.email||"Your email")+"</label><input id='nl-e' name='email' type='email' required autocomplete='email' class='s-in' placeholder='you@example.com'><input class='nl-hp' name='company' type='text' tabindex='-1' autocomplete='off' aria-hidden='true'><button class='btn' type='submit'>"+esc(T.btn||"Sign me up")+"</button></form><p class='nl-msg' role='status' aria-live='polite' hidden></p>":"<div class='row'><a class='btn sel' href='"+esc(page)+"' data-nl-go>Get Switch 2 Sunday</a><a class='btn ghost sel' href='"+esc(feed)+"' data-nl-go>Follow by RSS</a></div>";
 dl.innerHTML="<div class='dlg framed'><button class='x' type='button' aria-label='"+esc(T.close||"Close newsletter offer")+"'>×</button><p class='k'>"+esc(T.k||"Free weekly newsletter")+"</p><h2 id='nl-t'>"+esc(T.t||"Get Switch 2 Sunday")+"</h2><p id='nl-d'>"+esc(T.d||"")+"</p>"+form+"<p class='consent'>"+esc(T.consent||"We only send the weekly Nintendo newsletter, unsubscribe anytime.")+"</p></div>";
 d.body.appendChild(dl);trap(dl);
 const close=()=>{done("dismissed");dl.close()};
 dl.querySelector(".x").addEventListener("click",close);dl.addEventListener("cancel",()=>done("dismissed"));dl.addEventListener("click",e=>{if(e.target===dl)close()});
 $("[data-nl-go]",dl).forEach(a=>a.addEventListener("click",()=>{done("signup");d.dispatchEvent(new CustomEvent("rr:nl",{detail:"signup"}))}));
  const fit="https://api.follow.it/subscription-form/T3d1ZW5GQkh6WEUzLzlkRGNPTnFDY0xEdGhwOTRFa09NZFl4dytFYk42bm1VOEZNeTh6VWxRSVFPVWRpZjc4a0RQOU1BaVRCL2RrSzg2NjQ0Y0E1dnZ2NzIyQitTQXMzeVd3VWk4NEZ4dXhDdjZvY0VKTmpSMjRyWlYxejRnT3p8SDludW4rR0U4Sm11T1B0bTcweExzOXVOb0Jqdm5iZ1czZXJGNU5YOTNRaz0=/8";
  const f=dl.querySelector("form");if(f){f.action=fit;f.method="post";f.addEventListener("submit",e=>{
  const inp=f.querySelector("input[type=email]");if(!inp.checkValidity()||!inp.value.trim()){e.preventDefault();inp.reportValidity();return}
  const hp=f.querySelector(".nl-hp");if(hp&&hp.value){e.preventDefault();return}
  if(hp)hp.disabled=true;
  done("signup");d.dispatchEvent(new CustomEvent("rr:nl",{detail:"signup"}));
 });}
 dl.showModal();(dl.querySelector("input,a.btn")||dl.querySelector(".x")).focus();d.dispatchEvent(new CustomEvent("rr:nl",{detail:"shown"}))};
if(depth>=3&&!ls.g(NL)&&!location.pathname.includes("/newsletter/"))setTimeout(showNL,1400);

/* journeys layer (Starter Pack, follow paths, welcome back, saved games): loaded after the page settles so it never slows the first paint */
const jl=()=>{if(window.__rrj||d.getElementById("rrj-js"))return;const me=d.querySelector("script[src*='/assets/site.js']"),v=me?(me.src.split("?v=")[1]||""):"";const s=d.createElement("script");s.id="rrj-js";s.src=R+"/assets/journey.js"+(v?"?v="+v:"");s.defer=true;d.body.appendChild(s)};
if(d.readyState==="complete")setTimeout(jl,200);else addEventListener("load",()=>setTimeout(jl,200),{once:true});

/* === 2027 Switch 2 Showcase: Category Filter Toolbar, Zero-CLS Inline MP4 & YouTube Facade === */
let activeMedia = null;
const stopActiveMedia = () => {
  if (!activeMedia) return;
  const { box, btn } = activeMedia;
  const vid = box.querySelector("video");
  if (vid) { try { vid.pause(); } catch(e){} }
  box.innerHTML = "";
  box.appendChild(btn);
  activeMedia = null;
};

const activateFacade = (btn) => {
  const box = btn.closest(".ea-video-media");
  if (!box) return;
  stopActiveMedia();
  const type = btn.dataset.videoType || "mp4";
  const src = btn.dataset.src || "";
  const poster = btn.dataset.poster || "";
  const title = btn.dataset.title || "RR Plays video";
  activeMedia = { box, btn };
  if (type === "youtube") {
    const ifr = d.createElement("iframe");
    ifr.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(src) + "?autoplay=1&rel=0";
    ifr.title = title;
    ifr.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
    ifr.allowFullscreen = true;
    ifr.loading = "eager";
    box.innerHTML = "";
    box.appendChild(ifr);
    ifr.focus();
  } else {
    const v = d.createElement("video");
    v.controls = true;
    v.autoplay = true;
    v.playsInline = true;
    v.preload = "metadata";
    if (poster) v.poster = poster;
    v.width = 1280;
    v.height = 720;
    const s = d.createElement("source");
    s.src = src;
    s.type = "video/mp4";
    v.appendChild(s);
    v.addEventListener("error", () => {
      box.innerHTML = '<div style="padding:1rem;color:#F8FAFC">Playback unavailable. <a href="' + esc(src) + '" target="_blank" rel="noopener">Open video directly &rarr;</a></div>';
    });
    box.innerHTML = "";
    box.appendChild(v);
    v.focus();
  }
};

d.addEventListener("click", (e) => {
  const btn = e.target && e.target.closest ? e.target.closest(".ea-vfacade") : null;
  if (btn) { e.preventDefault(); activateFacade(btn); }
});

/* Showcase Filter Toolbar (roving tabindex + aria-live + live JSON hydration) */
const fmtDur = (sec) => {
  const s = Math.max(0, Math.round(Number(sec) || 0));
  const m = Math.floor(s / 60), r = s % 60;
  return String(m).padStart(2, "0") + ":" + String(r).padStart(2, "0");
};
const ytIdOf = (u) => {
  const m = String(u || "").match(/(?:v=|youtu\.be\/|embed\/|shorts\/)([A-Za-z0-9_-]{11})/);
  return m ? m[1] : "";
};
const tagFor = (text, cat) => {
  const s = (String(text || "") + " " + String(cat || "")).toLowerCase();
  const tags = ["all"];
  if (/direct/.test(s)) tags.push("nintendo-direct");
  if (/switch 2|hardware|joy-con|mouse mode|120fps|hdr/.test(s)) tags.push("switch-2-hardware");
  if (/mario|kart|galaxy|jamboree/.test(s)) tags.push("mario");
  if (/zelda|hyrule|ocarina|link/.test(s)) tags.push("zelda");
  if (/pok[eé]mon|pikachu|silvally|legends/.test(s)) tags.push("pokemon");
  if (/metroid|samus|prime|ravenous/.test(s)) tags.push("metroid");
  if (/deal|eshop|sale|discount|bundle|offer/.test(s)) tags.push("deals");
  return tags;
};

$$("[data-ea-showcase]").forEach((root) => {
  const bar = root.querySelector(".ea-filter-bar");
  const grid = root.querySelector(".ea-showcase-grid");
  const status = root.querySelector("[data-ea-status]");
  if (!bar || !grid) return;

  const chips = [...bar.querySelectorAll("button[data-filter]")];
  let activeFilter = "all";

  const applyFilter = (f) => {
    activeFilter = f || "all";
    chips.forEach((c) => {
      const on = c.dataset.filter === activeFilter;
      c.setAttribute("aria-pressed", String(on));
      c.tabIndex = on ? 0 : -1;
    });
    const cards = [...grid.querySelectorAll("[data-tags]")];
    let shown = 0;
    cards.forEach((card) => {
      const t = (card.dataset.tags || "").split(",");
      const match = activeFilter === "all" || t.includes(activeFilter);
      card.hidden = !match;
      if (match) shown++;
    });
    const emptyEl = grid.querySelector(".ea-empty");
    if (emptyEl) emptyEl.remove();
    if (shown === 0) {
      const label = (chips.find((c) => c.dataset.filter === activeFilter) || {}).textContent || activeFilter;
      const box = d.createElement("div");
      box.className = "ea-empty";
      box.innerHTML = '<p>No items match <strong>' + esc(label) + '</strong> today.</p><button class="btn" type="button" data-reset-filter>Reset to All</button>';
      box.querySelector("[data-reset-filter]").addEventListener("click", () => applyFilter("all"));
      grid.appendChild(box);
    }
    if (status) status.textContent = "Showing " + shown + " Switch 2 items";
  };

  chips.forEach((c, idx) => {
    c.tabIndex = idx === 0 ? 0 : -1;
    c.addEventListener("click", () => applyFilter(c.dataset.filter));
    c.addEventListener("keydown", (e) => {
      let next = -1;
      if (e.key === "ArrowRight") next = (idx + 1) % chips.length;
      else if (e.key === "ArrowLeft") next = (idx - 1 + chips.length) % chips.length;
      else if (e.key === "Home") next = 0;
      else if (e.key === "End") next = chips.length - 1;
      if (next >= 0) { e.preventDefault(); chips[next].focus(); applyFilter(chips[next].dataset.filter); }
    });
  });

  // Progressive hydration: enrich with official YouTube trailers from api/daily-news.json
  const limit = Number(root.dataset.ytLimit || 6);
  if (limit > 0 && typeof fetch === "function") {
    const idle = window.requestIdleCallback || ((fn) => setTimeout(fn, 350));
    idle(() => {
      fetch(R + "/api/daily-news.json").then((r) => r.ok ? r.json() : null).then((data) => {
        const vids = (data && data.official_videos) || [];
        const existing = new Set([...grid.querySelectorAll("[data-src]")].map((x) => x.dataset.src));
        let added = 0;
        for (const v of vids) {
          if (added >= limit) break;
          const id = ytIdOf(v.url);
          if (!id || existing.has(id)) continue;
          existing.add(id);
          const tags = [...new Set([...tagFor(v.title, v.source), "official-trailers"])];
          const art = d.createElement("article");
          art.className = "ea-video-card ea-card";
          art.dataset.tags = tags.join(",");
          const pub = String(v.published || "").slice(0, 10);
          art.innerHTML =
            '<div class="ea-video-media">' +
              '<button class="ea-vfacade" type="button" data-video-type="youtube" data-src="' + esc(id) + '" data-title="' + esc(v.title) + '" aria-label="Play video: ' + esc(v.title) + '">' +
                '<img src="https://i.ytimg.com/vi/' + esc(id) + '/hqdefault.jpg" width="480" height="360" loading="lazy" decoding="async" alt="' + esc(v.title) + '">' +
                '<span class="ea-vpill">Official Trailer</span>' +
                '<span class="ea-play-medallion" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor"><path d="M8 5v14l11-7z"/></svg></span>' +
              '</button>' +
            '</div>' +
            '<div class="ea-vbody">' +
              '<span class="ea-kicker">' + esc(v.source || "Nintendo") + '</span>' +
              '<h3>' + esc(v.title) + '</h3>' +
              '<div class="ea-vfoot"><time class="ea-meta" datetime="' + esc(pub) + '">' + esc(pub) + '</time><a href="' + esc(v.url) + '" target="_blank" rel="noopener">Watch on YouTube &rarr;</a></div>' +
            '</div>';
          grid.appendChild(art);
          added++;
        }
        if (added > 0) applyFilter(activeFilter);
      }).catch(() => {});
    });
  }
});

/* Optional Event Countdown Bar (updates once per minute, zero per-second DOM churn) */
const evEl = d.querySelector("[data-ea-countdown]");
if (evEl) {
  const target = Date.parse(evEl.dataset.eaCountdown || "");
  const tick = () => {
    if (!target || isNaN(target)) return;
    const diff = target - Date.now();
    if (diff <= 0) { evEl.textContent = "Live / Archive Ready"; return; }
    const mins = Math.floor(diff / 60000);
    const days = Math.floor(mins / 1440);
    const hrs = Math.floor((mins % 1440) / 60);
    const m = mins % 60;
    evEl.textContent = (days ? days + "d " : "") + hrs + "h " + String(m).padStart(2, "0") + "m";
  };
  tick();
  setInterval(tick, 60000);
}

})();

/* Ray's Switch 2 Toolkit JS (2026-12-21) */
(function(){
  'use strict';

  function copyText(text, btn, doneLabel){
    var orig = btn ? btn.textContent : '';
    function flash(){
      if(!btn) return;
      btn.textContent = doneLabel || 'Copied!';
      setTimeout(function(){ btn.textContent = orig; }, 1600);
    }
    if(navigator.clipboard && navigator.clipboard.writeText){
      navigator.clipboard.writeText(text).then(flash).catch(function(){ fallbackCopy(text); flash(); });
    } else {
      fallbackCopy(text);
      flash();
    }
  }
  function fallbackCopy(text){
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); } catch(e){}
    ta.remove();
  }

  function initQuickChecks(){
    document.querySelectorAll('[data-check-group]').forEach(function(group){
      var boxes = Array.from(group.querySelectorAll('input[type="checkbox"]'));
      var counter = group.querySelector('[data-check-count]');
      var resetBtn = group.querySelector('[data-check-reset]');
      function update(){
        var done = 0;
        boxes.forEach(function(cb){
          var li = cb.closest('.ea-check-item');
          if(cb.checked){ done++; if(li) li.classList.add('done'); }
          else if(li) li.classList.remove('done');
        });
        if(counter) counter.textContent = done + ' / ' + boxes.length + ' checked';
      }
      boxes.forEach(function(cb){ cb.addEventListener('change', update); });
      if(resetBtn) resetBtn.addEventListener('click', function(){
        boxes.forEach(function(cb){ cb.checked = false; });
        update();
      });
      update();
    });
  }

  function initKartCalc(){
    var form = document.querySelector('[data-kart-calc]');
    if(!form) return;
    var status = document.getElementById('kart-status');
    var table = document.getElementById('kart-result');
    var tbody = table && table.tBodies && table.tBodies[0];
    var copyBtn = form.querySelector('[data-kart-copy]');
    var lastSummary = '';

    function parseMs(val){
      var m = /^(?:(\d{1,2}):)?(\d{1,3})(?:\.(\d{1,3}))?$/.exec(String(val||'').trim());
      if(!m || (m[1]!==undefined && Number(m[2])>59)){
        throw new Error('Use lap times like 40.250 or 0:40.250 (up to 3 decimals).');
      }
      var n = (60*Number(m[1]||0)+Number(m[2]))*1000 + Number((m[3]||'').padEnd(3,'0'));
      if(!n) throw new Error('Every lap time has to be above zero.');
      return n;
    }
    function fmtDelta(n){
      return (n<0?'\u2212':n>0?'+':'') + (Math.abs(n)/1000).toFixed(3) + 's';
    }
    function run(){
      if(!tbody || !table || !status) return;
      tbody.replaceChildren();
      table.hidden = true;
      try {
        var fd = new FormData(form);
        var track = String(fd.get('track') || '').trim() || 'Mario Kart World';
        var vals = ['a1','a2','a3','b1','b2','b3'].map(function(k){ return parseMs(fd.get(k)); });
        var deltas = [vals[3]-vals[0], vals[4]-vals[1], vals[5]-vals[2]];
        var total = deltas[0]+deltas[1]+deltas[2];
        var bestIdx = 0;
        for(var i=1;i<3;i++){ if(deltas[i] < deltas[bestIdx]) bestIdx = i; }
        deltas.concat([total]).forEach(function(d, idx){
          var tr = tbody.insertRow();
          var c1 = tr.insertCell();
          var c2 = tr.insertCell();
          var c3 = tr.insertCell();
          c1.textContent = idx===3 ? 'Total (3 laps)' : 'Lap ' + (idx+1);
          c2.textContent = fmtDelta(d);
          c2.className = d < 0 ? 'ea-delta-fast' : (d > 0 ? 'ea-delta-slow' : '');
          c3.textContent = idx===3 ? (d<0?'New run faster':d>0?'Baseline faster':'Dead even') : (idx===bestIdx && d<0 ? 'Biggest gain' : (d<0?'Faster':'Slower / tied'));
        });
        status.textContent = track + ' — Total: ' + fmtDelta(total) + ' (Lap ' + (bestIdx+1) + ' swung ' + fmtDelta(deltas[bestIdx]) + ').';
        lastSummary = track + ' — Lap Splits (New vs. Baseline)\n'
          + 'Lap 1: ' + fmtDelta(deltas[0]) + ' | Lap 2: ' + fmtDelta(deltas[1]) + ' | Lap 3: ' + fmtDelta(deltas[2]) + '\n'
          + 'Total: ' + fmtDelta(total) + ' (biggest swing: Lap ' + (bestIdx+1) + ' at ' + fmtDelta(deltas[bestIdx]) + ')\n'
          + 'Calculator: https://apeloff1.github.io/rr-plays-network/toolkit/#lap-splits';
        table.hidden = false;
      } catch(err){
        status.textContent = err.message || 'Check your lap time format.';
      }
    }
    form.addEventListener('submit', function(e){ e.preventDefault(); run(); });
    var resetBtn = form.querySelector('[data-kart-reset]');
    if(resetBtn) resetBtn.addEventListener('click', function(){ form.reset(); run(); });
    if(copyBtn) copyBtn.addEventListener('click', function(){
      if(!lastSummary) run();
      if(lastSummary) copyText(lastSummary, copyBtn, 'Summary copied');
    });
    run();
  }

  function initSessionDeck(){
    var form = document.querySelector('[data-session-deck]');
    var dataEl = document.getElementById('rr-sessions-data');
    if(!form || !dataEl) return;
    var deck;
    try { deck = JSON.parse(dataEl.textContent || '{}'); } catch(e){ return; }
    var prompts = deck.prompts || [];
    var vibes = deck.vibes || [];
    if(!prompts.length || !vibes.length) return;

    var gameEl = document.getElementById('sd-game');
    var vibeEl = document.getElementById('sd-vibe');
    var pickEl = document.getElementById('sd-pick');
    var shufBtn = document.getElementById('sd-shuffle');
    var resBox = document.getElementById('sd-result');
    var resTitle = document.getElementById('sd-res-title');
    var resGoal = document.getElementById('sd-res-goal');
    var resTip = document.getElementById('sd-res-tip');
    var resGuide = document.getElementById('sd-res-guide');
    var copyBtn = document.getElementById('sd-copy');
    var dlBtn = document.getElementById('sd-download');

    var games = [];
    prompts.forEach(function(p){ if(games.indexOf(p.game)===-1) games.push(p.game); });
    games.forEach(function(g){ var o=document.createElement('option'); o.value=g; o.textContent=g; gameEl.appendChild(o); });
    vibes.forEach(function(v){ var o=document.createElement('option'); o.value=v.id; o.textContent=v.label; vibeEl.appendChild(o); });

    function listForGame(){
      return prompts.filter(function(p){ return p.game === gameEl.value; });
    }
    function syncPicks(){
      var list = listForGame();
      pickEl.replaceChildren();
      list.forEach(function(p, idx){
        var o = document.createElement('option');
        o.value = String(idx);
        o.textContent = p.title;
        pickEl.appendChild(o);
      });
    }

    var lastText = '';
    function render(){
      var list = listForGame();
      var item = list[Number(pickEl.value) || 0] || prompts[0];
      var vibe = vibes.find(function(v){ return v.id === vibeEl.value; }) || vibes[0];
      resTitle.textContent = item.game + ' — ' + item.title + ' (' + vibe.label + ')';
      resGoal.textContent = item.goal;
      resTip.textContent = 'Ray\'s note: ' + item.tip + ' ' + vibe.note;
      resGuide.href = item.href || '/rr-plays-network/guides/';
      resBox.hidden = false;
      lastText = item.game + ' — ' + item.title + ' (' + vibe.label + ')\n'
        + 'Goal: ' + item.goal + '\n'
        + 'Note: ' + item.tip + ' ' + vibe.note + '\n'
        + 'RR Plays Toolkit: https://apeloff1.github.io/rr-plays-network/toolkit/#session-deck\n';
    }

    gameEl.addEventListener('change', function(){ syncPicks(); render(); });
    vibeEl.addEventListener('change', render);
    pickEl.addEventListener('change', render);
    form.addEventListener('submit', function(e){ e.preventDefault(); render(); });
    if(shufBtn) shufBtn.addEventListener('click', function(){
      var r = prompts[Math.floor(Math.random() * prompts.length)];
      gameEl.value = r.game;
      syncPicks();
      var list = listForGame();
      var idx = list.findIndex(function(x){ return x.title === r.title; });
      pickEl.value = String(idx >= 0 ? idx : 0);
      render();
    });
    if(copyBtn) copyBtn.addEventListener('click', function(){
      if(!lastText) render();
      copyText(lastText, copyBtn, 'Prompt copied');
    });
    if(dlBtn) dlBtn.addEventListener('click', function(){
      if(!lastText) render();
      var blob = new Blob([lastText], {type:'text/plain;charset=utf-8'});
      var url = URL.createObjectURL(blob);
      var a = document.createElement('a');
      a.href = url;
      a.download = 'rr-plays-session.txt';
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(function(){ URL.revokeObjectURL(url); }, 1000);
    });

    syncPicks();
    render();
  }

  function boot(){ initQuickChecks(); initKartCalc(); initSessionDeck(); }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();

/* RR Plays 2027 Rotating News Carousel & YouTube Shelf JS */
(function(){
  'use strict';
  var RM = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function initNewsCarousels(){
    document.querySelectorAll('[data-rr-carousel]').forEach(function(root){
      var slides = Array.from(root.querySelectorAll('[data-nc-slide]'));
      if(!slides.length) return;
      var dots = Array.from(root.querySelectorAll('[data-nc-dot]'));
      var prevBtn = root.querySelector('[data-nc-prev]');
      var nextBtn = root.querySelector('[data-nc-next]');
      var toggleBtn = root.querySelector('[data-nc-toggle]');
      var countEl = root.querySelector('[data-nc-count]');
      var viewport = root.querySelector('[data-nc-viewport]');
      var intervalMs = Math.max(4000, Number(root.dataset.interval || 6500));
      var index = 0;
      var paused = RM;
      var hoverPaused = false;
      var timer = null;

      function show(nextIdx, announce){
        index = (nextIdx + slides.length) % slides.length;
        slides.forEach(function(s, i){
          var on = i === index;
          s.hidden = !on;
          s.classList.toggle('is-active', on);
        });
        dots.forEach(function(d, i){
          var on = i === index;
          d.classList.toggle('is-active', on);
          d.setAttribute('aria-pressed', String(on));
        });
        if(countEl) countEl.textContent = (index + 1) + ' / ' + slides.length;
        if(viewport) viewport.setAttribute('aria-live', announce ? 'polite' : 'off');
      }

      function stopTimer(){
        if(timer){ clearInterval(timer); timer = null; }
      }
      function startTimer(){
        stopTimer();
        if(paused || hoverPaused || slides.length < 2) return;
        timer = setInterval(function(){ show(index + 1, false); }, intervalMs);
      }
      function syncToggle(){
        if(!toggleBtn) return;
        toggleBtn.setAttribute('aria-pressed', String(paused));
        toggleBtn.textContent = paused ? 'Resume' : 'Pause';
        toggleBtn.setAttribute('aria-label', paused ? 'Resume slide rotation' : 'Pause slide rotation');
      }

      if(prevBtn) prevBtn.addEventListener('click', function(){ show(index - 1, true); startTimer(); });
      if(nextBtn) nextBtn.addEventListener('click', function(){ show(index + 1, true); startTimer(); });
      if(toggleBtn) toggleBtn.addEventListener('click', function(){
        paused = !paused;
        syncToggle();
        if(paused) stopTimer(); else startTimer();
      });
      dots.forEach(function(d, i){
        d.addEventListener('click', function(){ show(i, true); startTimer(); });
      });
      root.addEventListener('mouseenter', function(){ hoverPaused = true; stopTimer(); });
      root.addEventListener('mouseleave', function(){ hoverPaused = false; startTimer(); });
      root.addEventListener('focusin', function(){ hoverPaused = true; stopTimer(); });
      root.addEventListener('focusout', function(){ hoverPaused = false; startTimer(); });
      root.addEventListener('keydown', function(e){
        if(e.key === 'ArrowLeft'){ e.preventDefault(); show(index - 1, true); startTimer(); }
        else if(e.key === 'ArrowRight'){ e.preventDefault(); show(index + 1, true); startTimer(); }
      });

      syncToggle();
      show(0, false);
      startTimer();
    });
  }

  function initYtShelves(){
    document.querySelectorAll('[data-yt-shelf]').forEach(function(root){
      var track = root.querySelector('[data-yt-track]');
      var cards = Array.from(root.querySelectorAll('[data-yt-tags]'));
      var chips = Array.from(root.querySelectorAll('[data-yt-filter]'));
      var prevBtn = root.querySelector('[data-yt-prev]');
      var nextBtn = root.querySelector('[data-yt-next]');
      var layoutBtn = root.querySelector('[data-yt-layout]');
      var status = root.querySelector('[data-yt-status]');
      if(!track) return;

      function applyFilter(f){
        var tag = f || 'all';
        var shown = 0;
        chips.forEach(function(c){
          var on = c.dataset.ytFilter === tag;
          c.setAttribute('aria-pressed', String(on));
        });
        cards.forEach(function(card){
          var tags = (card.dataset.ytTags || '').split(',');
          var match = tag === 'all' || tags.indexOf(tag) !== -1;
          card.hidden = !match;
          if(match) shown++;
        });
        if(status) status.textContent = 'Showing ' + shown + ' YouTube videos';
      }

      chips.forEach(function(c){
        c.addEventListener('click', function(){ applyFilter(c.dataset.ytFilter); });
      });

      if(prevBtn) prevBtn.addEventListener('click', function(){
        track.scrollBy({ left: -340, behavior: RM ? 'auto' : 'smooth' });
      });
      if(nextBtn) nextBtn.addEventListener('click', function(){
        track.scrollBy({ left: 340, behavior: RM ? 'auto' : 'smooth' });
      });
      if(layoutBtn) layoutBtn.addEventListener('click', function(){
        var isGrid = root.dataset.layout === 'grid';
        root.dataset.layout = isGrid ? 'carousel' : 'grid';
        layoutBtn.setAttribute('aria-pressed', String(!isGrid));
        layoutBtn.textContent = isGrid ? 'Grid view' : 'Carousel view';
      });
    });
  }

  function boot2027(){ initNewsCarousels(); initYtShelves(); }
  if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot2027);
  else boot2027();
})();

/* RR Plays 2027 Left/Right Sticky Advert Rails + Universal Spiderweb Network Bar */
(function(){
  "use strict";
  var d = document, h = d.documentElement, R = h.dataset.root || "/rr-plays-network";
  var RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var esc = function(s){ return String(s).replace(/[&<>"']/g, function(c){ return ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]; }); };

  var FALLBACK_RESELLER = [
    { name: "Switch 2 GameChat Camera", price_display: "$63.24", merchant: "Official Nintendo Store", fulfillment_tier: "Local Fast-Ship" },
    { name: "Switch 2 Pro Controller", price_display: "$97.74", merchant: "Official Nintendo Store", fulfillment_tier: "Local Fast-Ship" },
    { name: "Pokémon Center Pikachu Plush", price_display: "$34.49", merchant: "Pokémon Center Official", fulfillment_tier: "Continental" },
    { name: "Pokémon TCG Elite Trainer Box", price_display: "$57.49", merchant: "Pokémon Center Official", fulfillment_tier: "Continental" }
  ];
  var FALLBACK_RETRO = [
    { name: "NSO Classic Wireless Pads", price_display: "$63.24", merchant: "Official Nintendo Store", fulfillment_tier: "Local Fast-Ship" },
    { name: "RetroTINK 4K & 5X-Pro", price_display: "$373.75", merchant: "RetroTINK Official", fulfillment_tier: "Global" },
    { name: "Sitting Cuties Classic Plush", price_display: "$19.54", merchant: "Pokémon Center Official", fulfillment_tier: "Continental" },
    { name: "RetroProtection PET Cases", price_display: "$22.99", merchant: "RetroProtection Official", fulfillment_tier: "Continental" }
  ];

  var SPIDER_HUBS = [
    ["Home", R + "/"],
    ["Gear Hub", R + "/gear/"],
    ["Switch 2 Store", R + "/shop/switch-2/"],
    ["Retro Store", R + "/shop/retro/"],
    ["Global (45k Cities)", R + "/global/cities/"],
    ["NZ Release Cascade", R + "/global/release-cascade/"],
    ["Retro + Forum", R + "/retro/"],
    ["Rumor Desk", R + "/rumors/"],
    ["Community Pulse", R + "/pulse/"],
    ["LAN Directory", R + "/events/"],
    ["Nintendo Travel", R + "/travel/"],
    ["19-Layer Network", R + "/network/"],
    ["Lunar Base", R + "/lunar-base/"],
    ["Venus Cloud", R + "/venus-cloud/"],
    ["Mars Outpost", R + "/mars-outpost/"],
    ["Playstyle Quiz", R + "/quiz/"],
    ["X @RRendalsvik", "https://x.com/RRendalsvik"],
    ["YouTube", "https://www.youtube.com/@RRPlays"],
    ["Discord", R + "/follow/"]
  ];

  function buildRail(side, kicker, title, ctaText, href, fallbackItems, jsonUrl){
    if (d.querySelector(".rr-ad-rail-" + side)) return;
    var aside = d.createElement("aside");
    aside.className = "rr-ad-rail rr-ad-rail-" + side;
    aside.setAttribute("aria-label", title + " Spotlight");
    aside.innerHTML =
      '<div class="rr-ad-kicker"><span>' + esc(kicker) + '</span><span>LIVE</span></div>' +
      '<p class="rr-ad-title">' + esc(title) + '</p>' +
      '<div class="rr-ad-item" data-rr-rail-slot></div>' +
      '<a class="rr-ad-cta rr-shop-btn-glow" href="' + esc(href) + '">' + esc(ctaText) + ' &rarr;</a>';
    d.body.appendChild(aside);

    var slot = aside.querySelector("[data-rr-rail-slot]");
    var list = fallbackItems.slice();
    var idx = 0, paused = false;

    function paint(){
      if (!slot || !list.length) return;
      var it = list[idx % list.length];
      slot.innerHTML =
        '<span class="rr-ad-stock">● In Stock · ' + esc(it.fulfillment_tier || "Verified") + '</span>' +
        '<span class="rr-ad-item-name">' + esc(it.name) + '</span>' +
        '<span class="rr-ad-item-meta">' + esc(it.price_display || "") + ' · ' + esc(it.merchant || "") + '</span>';
    }
    paint();

    aside.addEventListener("mouseenter", function(){ paused = true; });
    aside.addEventListener("mouseleave", function(){ paused = false; });
    aside.addEventListener("focusin", function(){ paused = true; });
    aside.addEventListener("focusout", function(){ paused = false; });

    if (!RM) {
      setInterval(function(){
        if (!paused && list.length > 1) { idx = (idx + 1) % list.length; paint(); }
      }, 8000);
    }

    if (typeof fetch === "function") {
      fetch(jsonUrl, { credentials: "same-origin" })
        .then(function(r){ return r.ok ? r.json() : null; })
        .then(function(data){
          if (!data || !Array.isArray(data.items)) return;
          var live = data.items.filter(function(x){ return x.stock_status === "in_stock"; });
          var featured = live.filter(function(x){ return x.featured_rail; });
          if (featured.length) { list = featured; idx = 0; paint(); }
          else if (live.length) { list = live.slice(0, 6); idx = 0; paint(); }
        })
        .catch(function(){});
    }
  }

  function injectMobileStrip(){
    if (d.querySelector(".rr-ad-mobile-strip")) return;
    var foot = d.querySelector("footer");
    if (!foot || !foot.parentNode) return;
    var wrap = d.createElement("section");
    wrap.className = "rr-ad-mobile-strip";
    wrap.setAttribute("aria-label", "Featured RR Plays Shops");
    wrap.innerHTML =
      '<a class="rr-ad-mobile-card switch2" href="' + esc(R + "/shop/switch-2/") + '">' +
        '<span class="rr-ad-kicker" style="color:#F6E299">SWITCH 2 STORE · IN WAREHOUSE</span>' +
        '<strong>Switch 2 Gear, Nintendo Plushies, TCG Cards &amp; Stationery &rarr;</strong>' +
        '<span>In-warehouse Switch 2 gear, official plushies, TCG, stationery, live Mail/Parcel/Express calculator &amp; Support the Stream merch.</span>' +
      '</a>' +
      '<a class="rr-ad-mobile-card retro" href="' + esc(R + "/shop/retro/") + '">' +
        '<span class="rr-ad-kicker" style="color:#A8E0BE">RETRO STORE · IN WAREHOUSE</span>' +
        '<strong>NSO Classic Pads, 4K Scalers, Rare Merch &amp; Collector Cases &rarr;</strong>' +
        '<span>Strictly verified in-warehouse stock, realistic dispatch ETAs, c/o addressing &amp; Support the Stream merch.</span>' +
      '</a>';
    foot.parentNode.insertBefore(wrap, foot);
  }

  function injectSpiderweb(){
    if (d.querySelector(".rr-spiderweb-bar")) return;
    var foot = d.querySelector("footer");
    if (!foot) return;
    var container = foot.querySelector(".wrap") || foot;
    var nav = d.createElement("nav");
    nav.className = "rr-spiderweb-bar";
    nav.setAttribute("aria-label", "RR Plays Connected Hubs");
    var links = SPIDER_HUBS.map(function(pair){
      var ext = /^https?:\/\//.test(pair[1]);
      return '<a href="' + esc(pair[1]) + '"' + (ext ? ' target="_blank" rel="noopener"' : '') + '>' + esc(pair[0]) + '</a>';
    }).join("");
    nav.innerHTML =
      '<div class="rr-spiderweb-head">RR Plays Connected Hubs · All 19 Channels</div>' +
      '<div class="rr-spiderweb-links">' + links + '</div>';
    container.appendChild(nav);
  }

  function bootRails(){
    if (!d.body) return;
    buildRail("left", "Switch 2 Store", "Switch 2 &amp; Official Merch", "Shop Switch 2", R + "/shop/switch-2/", FALLBACK_RESELLER, R + "/data/shop-reseller.json");
    buildRail("right", "Retro Store", "Retro Nintendo Vault", "Shop Retro", R + "/shop/retro/", FALLBACK_RETRO, R + "/data/shop-retro.json");
    injectMobileStrip();
    injectSpiderweb();
  }

  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", bootRails);
  else bootRails();
})();


/* ==========================================================================
   RR PLAYS 2027 — Gilded Forest Brand Crest, Slide Carousel, Longform
   Magazine-Feature Blog Format & 12-Platform Social Share Bar
   ========================================================================== */
(function(){
  "use strict";
  var d = document;
  var ROOT = "/rr-plays-network";

  /* 1. Bespoke Original Gold Petal-and-Thorn Brand Crest in Header */
  var crestSvg =
    '<svg viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
    '<defs><linearGradient id="rrGoldGrad" x1="4" y1="2" x2="32" y2="34" gradientUnits="userSpaceOnUse">' +
    '<stop offset="0%" stop-color="#FFF7DA"/><stop offset="45%" stop-color="#E8C96A"/><stop offset="100%" stop-color="#A67F20"/></linearGradient></defs>' +
    '<path d="M18 3C20.5 8.5 25 11.5 31 14C25 16.5 20.5 20.5 18 33C15.5 20.5 11 16.5 5 14C11 11.5 15.5 8.5 18 3Z" stroke="url(#rrGoldGrad)" stroke-width="1.8" fill="rgba(212,175,55,0.14)"/>' +
    '<path d="M18 7C21.5 12 24 16 18 28C12 16 14.5 12 18 7Z" stroke="url(#rrGoldGrad)" stroke-width="1.35" fill="none"/>' +
    '<path d="M9 19L12.5 17.5M27 19L23.5 17.5M11 10L14 12M25 10L22 12" stroke="#F6E299" stroke-width="1.25" stroke-linecap="round"/>' +
    '<circle cx="18" cy="14.5" r="2.1" fill="#FFF7DA"/>' +
    '</svg>';
  d.querySelectorAll(".brand-mark").forEach(function(el){
    if (!el.querySelector("svg")) el.innerHTML = crestSvg;
  });

  /* 2. Swipeable Slide-Style Visual Carousel Controller */
  d.querySelectorAll("[data-rr-slide-carousel]").forEach(function(wrap){
    var track = wrap.querySelector("[data-rr-sc-track]");
    var cards = Array.prototype.slice.call(wrap.querySelectorAll(".rr-sc-card"));
    var prevBtn = wrap.querySelector("[data-rr-sc-prev]");
    var nextBtn = wrap.querySelector("[data-rr-sc-next]");
    var dotsWrap = wrap.querySelector("[data-rr-sc-dots]");
    if (!track || !cards.length) return;

    var dots = [];
    if (dotsWrap) {
      dotsWrap.innerHTML = "";
      cards.forEach(function(_, i){
        var b = d.createElement("button");
        b.type = "button";
        b.className = "rr-sc-dot" + (i === 0 ? " is-active" : "");
        b.setAttribute("aria-label", "Go to slide " + (i + 1));
        b.addEventListener("click", function(){
          track.scrollTo({ left: cards[i].offsetLeft - 24, behavior: "smooth" });
        });
        dotsWrap.appendChild(b);
        dots.push(b);
      });
    }

    function activeIdx(){
      var sl = track.scrollLeft + 36;
      var best = 0, dist = 1e9;
      cards.forEach(function(c, i){
        var dd = Math.abs(c.offsetLeft - sl);
        if (dd < dist) { dist = dd; best = i; }
      });
      return best;
    }
    function syncDots(){
      var idx = activeIdx();
      dots.forEach(function(b, i){ b.classList.toggle("is-active", i === idx); });
    }
    function step(dir){
      var idx = Math.max(0, Math.min(cards.length - 1, activeIdx() + dir));
      track.scrollTo({ left: cards[idx].offsetLeft - 24, behavior: "smooth" });
    }
    if (prevBtn) prevBtn.addEventListener("click", function(){ step(-1); });
    if (nextBtn) nextBtn.addEventListener("click", function(){ step(1); });
    track.addEventListener("scroll", function(){ requestAnimationFrame(syncDots); }, { passive: true });

    var isDown = false, startX = 0, startLeft = 0, moved = false;
    track.addEventListener("mousedown", function(e){
      isDown = true; moved = false; startX = e.pageX; startLeft = track.scrollLeft;
      track.classList.add("is-dragging");
    });
    window.addEventListener("mouseup", function(){
      if (!isDown) return;
      isDown = false;
      track.classList.remove("is-dragging");
    });
    track.addEventListener("mousemove", function(e){
      if (!isDown) return;
      var dx = e.pageX - startX;
      if (Math.abs(dx) > 6) moved = true;
      track.scrollLeft = startLeft - dx;
    });
    track.addEventListener("click", function(e){
      if (moved) { e.preventDefault(); moved = false; }
    }, true);
  });

  /* 3. Editorial Colophon in Footer */
  var foot = d.querySelector("footer .wrap");
  if (foot && !foot.querySelector(".rr-colophon")) {
    var col = d.createElement("div");
    col.className = "rr-colophon";
    col.innerHTML =
      '<span aria-hidden="true">✦</span>' +
      '<span><strong>No trees were harmed</strong> making these blogs &middot; <strong>Gold for prosperity</strong></span>';
    foot.appendChild(col);
  }

  /* 4. Longform Magazine-Feature Blog Format (applies to all article pages) */
  var main = d.querySelector("main#main");
  if (!main) return;
  var isHome = !!main.querySelector(".ea-bento");
  var isArticle = !isHome && (!!main.querySelector(".byline") || !!main.querySelector(".crumbs") || main.querySelectorAll("section h2").length >= 2);
  /* Park floating buttons off the mobile homepage carousel captions while that carousel is on screen */
  var carousel = d.getElementById("visual-slide-carousel");
  if (carousel && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        d.body.classList.toggle("rr-carousel-inview", en.isIntersecting);
      });
    }, { threshold: 0.05 });
    io.observe(carousel);
  }
  if (carousel) {
    var placeFloaters = function(){
      var launch = d.querySelector(".rrj-launch");
      var totop = d.querySelector(".totop");
      if (!launch) return;
      /* Desktop uses the same avoidance as mobile, including artwork that carries labels. */
      var obstacles = [];
      var walker = d.createTreeWalker(d.body, NodeFilter.SHOW_TEXT);
      var node;
      while ((node = walker.nextNode())) {
        if (!node.textContent.trim()) continue;
        var parent = node.parentElement;
        if (!parent || parent.closest(".rrj-launch,.totop,script,style,noscript")) continue;
        var range = d.createRange();
        range.selectNodeContents(node);
        var rects = range.getClientRects();
        for (var i = 0; i < rects.length; i++) {
          var rr = rects[i];
          if (rr.width < 1 || rr.height < 1 || rr.bottom < 0 || rr.top > window.innerHeight) continue;
          obstacles.push(rr);
        }
      }
      d.querySelectorAll("a,button,.chip,.rr-pill-sm,.rr-sc-btn,.rr-sc-tag,.rr-sc-dot").forEach(function(el){
        if (el.closest(".rrj-launch,.totop")) return;
        var r = el.getBoundingClientRect();
        if (r.width < 2 || r.height < 2 || r.bottom < 0 || r.top > window.innerHeight || r.right < 0 || r.left > window.innerWidth) return;
        var cs = getComputedStyle(el);
        if (cs.visibility === "hidden" || cs.display === "none" || Number(cs.opacity) < 0.05) return;
        /* Card-sized links are not solid obstacles; their text is already measured.
           Large buttons, such as video play facades, stay obstacles. */
        if (el.tagName !== "BUTTON" && r.width > 160 && r.height > 72) return;
        obstacles.push(r);
      });
      /* Whole series tiles and carousel slides are obstacles, including empty card corners. */
      d.querySelectorAll("#series a.tile, .rr-sc-card, .ea-card, a.tile, .panel, .rr-ornate-box, .rr-rank-card, .rr-selector-stage").forEach(function(el){
        if (el.closest(".rrj-launch,.totop")) return;
        var r = el.getBoundingClientRect();
        if (r.width < 48 || r.height < 48 || r.bottom < 0 || r.top > window.innerHeight || r.right < 0 || r.left > window.innerWidth) return;
        var cs = getComputedStyle(el);
        if (cs.visibility === "hidden" || cs.display === "none" || Number(cs.opacity) < 0.05) return;
        obstacles.push(r);
      });
      /* Artwork can carry labels, such as the series-card game counts, so keep buttons off images too. */
      d.querySelectorAll("img").forEach(function(el){
        if (el.closest(".rrj-launch,.totop")) return;
        var r = el.getBoundingClientRect();
        if (r.width < 48 || r.height < 48 || r.bottom < 0 || r.top > window.innerHeight || r.right < 0 || r.left > window.innerWidth) return;
        var cs = getComputedStyle(el);
        if (cs.visibility === "hidden" || cs.display === "none" || Number(cs.opacity) < 0.05) return;
        obstacles.push(r);
      });
      var hits = function(box){
        for (var i = 0; i < obstacles.length; i++) {
          var q = obstacles[i];
          if (!(q.right < box.l + 2 || q.left > box.r - 2 || q.bottom < box.t + 2 || q.top > box.b - 2)) return true;
        }
        return false;
      };
      var apply = function(el, left, top){
        if (top < 76) top = 76;
        el.style.setProperty("left", left + "px", "important");
        el.style.setProperty("top", top + "px", "important");
        el.style.setProperty("right", "auto", "important");
        el.style.setProperty("bottom", "auto", "important");
      };
      var lw = launch.getBoundingClientRect().width || 50;
      var lh = launch.getBoundingClientRect().height || 50;
      var showTop = totop && totop.classList.contains("show") && getComputedStyle(totop).display !== "none";
      var tw = showTop ? (totop.getBoundingClientRect().width || 48) : 0;
      var th = showTop ? (totop.getBoundingClientRect().height || 48) : 0;
      var gap = 8;
      var vw = window.innerWidth, vh = window.innerHeight;
      var candidates = [];
      var header = d.querySelector("header, .top");
      var headerBottom = header ? header.getBoundingClientRect().bottom : 150;
      var arrows = carousel.querySelector(".rr-sc-btn");
      if (arrows) {
        var ar = arrows.getBoundingClientRect();
        if (ar.bottom > 0 && ar.top < vh) candidates.push({top: ar.top + (ar.height - lh) / 2, mode: "row"});
      }
      candidates.unshift({top: vh - lh - 12, mode: "row"});
      candidates.push({top: Math.max(8, headerBottom + 6), mode: "row"});
      for (var y = 8; y < vh - lh - 8; y += 12) candidates.push({top: y, mode: "row"});
      var chosen = null;
      for (var c = 0; c < candidates.length && !chosen; c++) {
        var top = Math.round(candidates[c].top);
        if (top < 4 || top + lh > vh - 4) continue;
        var launchLeft = vw - lw - 8;
        var launchBox = {l: launchLeft, t: top, r: launchLeft + lw, b: top + lh};
        if (hits(launchBox)) continue;
        if (showTop) {
          var topLeft = launchLeft - tw - gap;
          var topTop = top + (lh - th) / 2;
          var topBox = {l: topLeft, t: topTop, r: topLeft + tw, b: topTop + th};
          if (topLeft < 4 || hits(topBox)) {
            var stackTop = top + lh + gap;
            var stackBox = {l: launchLeft + (lw - tw) / 2, t: stackTop, r: launchLeft + (lw - tw) / 2 + tw, b: stackTop + th};
            if (stackTop + th > vh - 4 || hits(stackBox)) continue;
            chosen = {launchLeft: launchLeft, top: top, topLeft: stackBox.l, topTop: stackTop};
          } else {
            chosen = {launchLeft: launchLeft, top: top, topLeft: topLeft, topTop: topTop};
          }
        } else {
          chosen = {launchLeft: launchLeft, top: top};
        }
      }
      if (!chosen) {
        var best = null, bestScore = 1e9;
        var xs = [];
        for (var xx = vw - lw - 8; xx >= 8; xx -= 16) xs.push(xx);
        for (var yy = 8; yy < vh - lh - 8; yy += 10) {
          for (var xi = 0; xi < xs.length; xi++) {
            var lx = xs[xi];
            var lb = {l: lx, t: yy, r: lx + lw, b: yy + lh};
            var score = 0;
            for (var oi = 0; oi < obstacles.length; oi++) {
              var oq = obstacles[oi];
              if (!(oq.right < lb.l + 2 || oq.left > lb.r - 2 || oq.bottom < lb.t + 2 || oq.top > lb.b - 2)) score += 4;
            }
            var tl = lx, tt = yy, placedTop = false;
            if (showTop) {
              var opts = [
                {l: lx - tw - gap, t: yy + (lh - th) / 2},
                {l: lx + (lw - tw) / 2, t: yy + lh + gap},
                {l: lx + (lw - tw) / 2, t: yy - th - gap},
                {l: lx + lw + gap, t: yy + (lh - th) / 2}
              ];
              var bestTop = null, bestTopScore = 1e9;
              for (var oi2 = 0; oi2 < opts.length; oi2++) {
                var op = opts[oi2];
                if (op.l < 4 || op.t < 4 || op.l + tw > vw - 4 || op.t + th > vh - 4) continue;
                if (!(op.l + tw < lx || op.l > lx + lw || op.t + th < yy || op.t > yy + lh)) continue;
                var tb = {l: op.l, t: op.t, r: op.l + tw, b: op.t + th};
                var ts = 0;
                for (var oj = 0; oj < obstacles.length; oj++) {
                  var oq2 = obstacles[oj];
                  if (!(oq2.right < tb.l + 2 || oq2.left > tb.r - 2 || oq2.bottom < tb.t + 2 || oq2.top > tb.b - 2)) ts += 4;
                }
                if (ts < bestTopScore) { bestTopScore = ts; bestTop = op; }
              }
              if (!bestTop) continue;
              score += bestTopScore;
              tl = bestTop.l; tt = bestTop.t; placedTop = true;
            }
            score += (vw - (lx + lw)) * 0.01;
            if (score < bestScore) {
              bestScore = score;
              best = {launchLeft: lx, top: yy, topLeft: tl, topTop: tt};
            }
          }
        }
        chosen = best;
      }
      var overlapArea = function(box){
        var area = 0;
        for (var i = 0; i < obstacles.length; i++) {
          var q = obstacles[i];
          var w = Math.min(box.r, q.right) - Math.max(box.l, q.left);
          var h = Math.min(box.b, q.bottom) - Math.max(box.t, q.top);
          if (w > 0 && h > 0) area += w * h;
        }
        return area;
      };
      var currentBad = false;
      if (chosen) {
        currentBad = overlapArea({l: chosen.launchLeft, t: chosen.top, r: chosen.launchLeft + lw, b: chosen.top + lh}) > 1;
        if (showTop && chosen.topLeft != null) {
          currentBad = currentBad || overlapArea({l: chosen.topLeft, t: chosen.topTop, r: chosen.topLeft + tw, b: chosen.topTop + th}) > 1;
        }
      } else currentBad = true;
      if (currentBad) {
        var launchSpots = [];
        var topSpots = [];
        for (var sy = 8; sy <= vh - lh - 8; sy += 8) {
          for (var sx = 8; sx <= vw - lw - 8; sx += 8) {
            var sb = {l: sx, t: sy, r: sx + lw, b: sy + lh};
            var sa = overlapArea(sb);
            if (sa <= 1) launchSpots.push({x: sx, y: sy, a: sa});
          }
        }
        if (showTop) {
          for (var ty = 8; ty <= vh - th - 8; ty += 8) {
            for (var tx = 8; tx <= vw - tw - 8; tx += 8) {
              var tb2 = {l: tx, t: ty, r: tx + tw, b: ty + th};
              if (overlapArea(tb2) <= 1) topSpots.push({x: tx, y: ty});
            }
          }
        }
        var bestPair = null, bestPairScore = 1e12;
        for (var li = 0; li < launchSpots.length; li++) {
          var ls = launchSpots[li];
          if (!showTop) {
            var sc0 = (vw - (ls.x + lw)) * 0.02 + (vh - (ls.y + lh)) * 0.03;
            if (sc0 < bestPairScore) { bestPairScore = sc0; bestPair = {launchLeft: ls.x, top: ls.y}; }
            continue;
          }
          for (var ti = 0; ti < topSpots.length; ti++) {
            var ts2 = topSpots[ti];
            if (!(ts2.x + tw + 4 < ls.x || ts2.x > ls.x + lw + 4 || ts2.y + th + 4 < ls.y || ts2.y > ls.y + lh + 4)) continue;
            var sc = (vw - (ls.x + lw)) * 0.02 + (vh - (ls.y + lh)) * 0.03 + Math.abs(ts2.y - ls.y) * 0.01;
            if (sc < bestPairScore) {
              bestPairScore = sc;
              bestPair = {launchLeft: ls.x, top: ls.y, topLeft: ts2.x, topTop: ts2.y};
            }
          }
        }
        if (bestPair) chosen = bestPair;
      }
      if (!chosen) return;
      apply(launch, chosen.launchLeft, chosen.top);
      if (showTop) apply(totop, chosen.topLeft, chosen.topTop);
    };
    var scheduled = false;
    var schedulePlace = function(){
      if (scheduled) return;
      scheduled = true;
      requestAnimationFrame(function(){ scheduled = false; placeFloaters(); });
    };
    window.addEventListener("scroll", schedulePlace, {passive: true});
    window.addEventListener("resize", schedulePlace);
    setTimeout(placeFloaters, 80);
    setTimeout(placeFloaters, 600);
  }
  if (!isArticle || d.querySelector(".rr-guide-layout, .rr-wiki-layout, .rr-selector-stage")) return;

  main.classList.add("rr-is-article");

  var h1 = main.querySelector("h1");
  var byline = main.querySelector(".byline");
  var lead = main.querySelector(".lead");
  var stampWrap = main.querySelector(".ea-stamp");
  var kickerRow = main.querySelector("p.kicker");

  /* Compute real reading time & replace literal {RT} */
  var words = (main.textContent || "").trim().split(/\s+/).length;
  var mins = Math.max(2, Math.round(words / 220));
  if (byline && byline.innerHTML.indexOf("{RT}") !== -1) {
    byline.innerHTML = byline.innerHTML.replace(/\{RT\}/g, String(mins));
  }

  /* Determine lane & matching copyright-safe original RR Plays 16:9 hero artwork */
  var pathLower = (window.location.pathname + " " + (h1 ? h1.textContent : "")).toLowerCase();
  var laneLabel = "Feature Briefing";
  var heroImg = ROOT + "/assets/brand-2027/hero-best-games-2026.jpg";
  var heroCaption = "RR Plays original deep-forest and gold editorial artwork — copyright-safe feature edition.";
  if (pathLower.indexOf("zelda") !== -1) {
    laneLabel = "The Legend of Zelda Desk · Feature";
    heroImg = ROOT + "/assets/brand-2027/hero-zelda-40.jpg";
    heroCaption = "RR Plays original collector art — Zelda Briefing Desk.";
  } else if (pathLower.indexOf("metroid") !== -1) {
    laneLabel = "Metroid Desk · Feature";
    heroImg = ROOT + "/assets/brand-2027/hero-metroid-ravenous.jpg";
    heroCaption = "RR Plays original forest-green and gold feature art — Metroid Briefing Desk.";
  } else if (pathLower.indexOf("mario") !== -1) {
    laneLabel = "Mario & Co-Op Desk · Feature";
    heroImg = ROOT + "/assets/brand-2027/hero-mario-kart-open.jpg";
    heroCaption = "RR Plays original forest-green and gold feature art — Mario & Co-Op Desk.";
  } else if (pathLower.indexOf("deal") !== -1 || pathLower.indexOf("sale") !== -1 || pathLower.indexOf("eshop") !== -1) {
    laneLabel = "Deals & eShop Desk · Feature";
    heroImg = ROOT + "/assets/brand-2027/hero-holiday-eshop.jpg";
    heroCaption = "RR Plays original forest-green and gold feature art — Verified Deals Desk.";
  } else if (pathLower.indexOf("switch-2") !== -1 || pathLower.indexOf("hardware") !== -1 || pathLower.indexOf("direct") !== -1) {
    laneLabel = "Nintendo Switch 2 Desk · Feature";
    heroImg = ROOT + "/assets/brand-2027/hero-famitsu-switch2.jpg";
    heroCaption = "RR Plays original forest-green and gold hardware feature art — Switch 2 Desk.";
  } else if (pathLower.indexOf("rpg") !== -1 || pathLower.indexOf("fire-emblem") !== -1 || pathLower.indexOf("kotor") !== -1) {
    laneLabel = "Tactical RPG Desk · Feature";
    heroImg = ROOT + "/assets/brand-2027/hero-kotor.jpg";
    heroCaption = "RR Plays original forest-green and gold feature art — Tactical RPG Desk.";
  }

  /* 4a. Build Magazine Editorial Header (Gold Kicker -> Serif H1 -> Standfirst Deck -> Gold-Ruled Byline) */
  if (h1 && !main.querySelector(".rr-mag-header")) {
    var header = d.createElement("header");
    header.className = "rr-mag-header";

    var kickerEl = d.createElement("p");
    kickerEl.className = "rr-mag-kicker";
    kickerEl.textContent = laneLabel;
    header.appendChild(kickerEl);

    h1.parentNode.insertBefore(header, h1);
    header.appendChild(h1);

    if (lead) {
      var deck = d.createElement("p");
      deck.className = "rr-mag-deck";
      deck.textContent = lead.textContent.trim();
      header.appendChild(deck);
      lead.style.display = "none";
    }

    if (byline) {
      byline.classList.add("rr-mag-byline");
      header.appendChild(byline);
    }

    /* Hide redundant raw kicker chip row if present so top stays serene & magazine-clean */
    if (kickerRow) kickerRow.style.display = "none";

    /* 4b. Full-Width Hero Image with Quiet Caption */
    var heroFig = d.createElement("figure");
    heroFig.className = "rr-mag-hero";
    heroFig.innerHTML =
      '<img src="' + heroImg + '" alt="' + (h1.textContent || "RR Plays Feature").replace(/"/g, "&quot;") + '" loading="eager">' +
      '<figcaption>' + heroCaption + '</figcaption>';
    header.insertAdjacentElement("afterend", heroFig);

    /* 4c. "At a Glance" Facts Box strictly from existing verification stamps / metadata */
    var facts = [];
    if (stampWrap) {
      stampWrap.querySelectorAll(".ea-badge").forEach(function(b){
        var txt = (b.textContent || "").trim();
        if (!txt) return;
        var idx = txt.indexOf(":");
        if (idx > 0 && idx < 20) {
          facts.push({ k: txt.slice(0, idx).trim(), v: txt.slice(idx + 1).trim() });
        } else {
          facts.push({ k: "Verification", v: txt });
        }
      });
      stampWrap.style.display = "none";
    }
    if (facts.length) {
      var glance = d.createElement("aside");
      glance.className = "rr-at-a-glance";
      glance.setAttribute("aria-label", "At a glance");
      glance.innerHTML =
        '<p class="rr-at-a-glance-title"><span aria-hidden="true">✦</span> At a Glance</p>' +
        '<dl class="rr-at-a-glance-grid">' +
        facts.map(function(f){
          return '<div class="rr-at-a-glance-item"><dt>' + f.k + '</dt><dd>' + f.v + '</dd></div>';
        }).join("") +
        '</dl>';
      heroFig.insertAdjacentElement("afterend", glance);
    }
  }

  /* 4d. Gilded Drop Cap on Opening Body Paragraph */
  var contentSections = Array.prototype.slice.call(main.querySelectorAll("section.reveal, section.ea-article-2027"));
  for (var si = 0; si < contentSections.length; si++) {
    var firstP = contentSections[si].querySelector("p");
    if (firstP && firstP.textContent && firstP.textContent.trim().length > 60) {
      firstP.classList.add("rr-dropcap");
      break;
    }
  }

  /* 4e. Pull Quote in Italic Serif with Gold Rules (strictly extracted from existing prose, never invented) */
  if (contentSections.length >= 3 && !main.querySelector(".rr-pull-quote")) {
    var quoteText = "";
    for (var qi = 1; qi < Math.min(contentSections.length, 5); qi++) {
      var ps = contentSections[qi].querySelectorAll("p");
      for (var pi = 0; pi < ps.length; pi++) {
        var rawQuote = (ps[pi].textContent || "").trim();
        var sentences = [];
        var qStart = 0;
        for (var qi2 = 0; qi2 < rawQuote.length; qi2++) {
          var qch = rawQuote.charAt(qi2);
          if (qch !== "." && qch !== "!" && qch !== "?") continue;
          var qRest = rawQuote.slice(qi2 + 1);
          var qNext = qRest.match(/^\s+(\S)/);
          var qEnd = qi2 === rawQuote.length - 1;
          /* Do not split inside domains such as Nintendo.com, where the next word is lowercase. */
          if (qEnd || (qNext && /[A-Z“"']/.test(qNext[1]))) {
            sentences.push(rawQuote.slice(qStart, qi2 + 1).trim());
            qStart = qi2 + 1;
          }
        }
        for (var k = 0; k < sentences.length; k++) {
          var cand = sentences[k].trim();
          if (cand.length >= 70 && cand.length <= 175 && cand.indexOf("http") === -1) {
            quoteText = cand;
            break;
          }
        }
        if (quoteText) break;
      }
      if (quoteText) break;
    }
    if (quoteText) {
      var pq = d.createElement("blockquote");
      pq.className = "rr-pull-quote";
      pq.innerHTML = '<p>&ldquo;' + quoteText + '&rdquo;</p><cite>RR Plays Editorial Desk</cite>';
      contentSections[1].insertAdjacentElement("afterend", pq);
    }
  }

  /* 4f. Quick-Jump TOC Pills for 3+ H2 sections */
  var h2s = Array.prototype.slice.call(main.querySelectorAll("section h2")).filter(function(h){
    return h.textContent && h.textContent.trim().length > 0 && !h.closest(".rr-share-panel") && !h.closest(".rr-sources-card");
  });
  if (h2s.length >= 3 && !main.querySelector(".rr-article-toc")) {
    var toc = d.createElement("nav");
    toc.className = "rr-article-toc";
    toc.setAttribute("aria-label", "In this briefing");
    var listHtml = h2s.slice(0, 7).map(function(h, i){
      if (!h.id) h.id = "sec-" + (i + 1);
      var t = h.textContent.trim(); if (t.length > 38) t = t.slice(0, 38).replace(/\s+\S*$/, '') + '…'; return '<a class="rr-pill-sm" href="#' + h.id + '">' + t + '</a>';
    }).join("");
    toc.innerHTML = '<p class="rr-article-toc-label">In This Briefing</p><div class="rr-article-toc-list">' + listHtml + '</div>';
    var afterTarget = main.querySelector(".rr-at-a-glance") || main.querySelector(".rr-mag-hero") || main.querySelector(".rr-mag-header");
    if (afterTarget) afterTarget.insertAdjacentElement("afterend", toc);
  }

  /* 4g. Sources & Related Stories End Module */
  if (!main.querySelector(".rr-sources-card")) {
    var srcCard = d.createElement("section");
    srcCard.className = "rr-sources-card";
    srcCard.setAttribute("aria-labelledby", "rr-related-h");
    srcCard.innerHTML =
      '<span class="ea-kicker">✦ Sources &amp; Continue Reading</span>' +
      '<h2 id="rr-related-h">Related Briefings &amp; Official Source Index</h2>' +
      '<div class="rr-related-grid">' +
        '<a class="rr-related-item" href="' + ROOT + '/sources/"><span class="rr-related-tag">Verification</span><span class="rr-related-title">Official Nintendo Sources &amp; Audit Policy &rarr;</span></a>' +
        '<a class="rr-related-item" href="' + ROOT + '/trending/switch-2/switch-2-reanimal-trailer-dec22/"><span class="rr-related-tag">Switch 2</span><span class="rr-related-title">Switch 2 New Trailer: Verified Facts &amp; Watch Guide &rarr;</span></a>' +
        '<a class="rr-related-item" href="' + ROOT + '/guides/"><span class="rr-related-tag">Library</span><span class="rr-related-title">Browse All 438 All-Ages Game Guides &rarr;</span></a>' +
      '</div>';
    main.appendChild(srcCard);
  }

  /* 4h. 12-Platform Social Share Bar (X, TikTok, YouTube, YouTube Kids, Instagram, Threads, Facebook, Pinterest, Reddit, Bluesky, Mastodon, Rumble) */
  if (!main.querySelector("#rr-share-bar")) {
    var canonical = d.querySelector('link[rel="canonical"]');
    var shareUrl = (canonical && canonical.getAttribute("href")) || window.location.href;
    var shareTitle = (h1 && h1.textContent.trim()) || d.title || "RR Plays Briefing";
    var encUrl = encodeURIComponent(shareUrl);
    var encTitle = encodeURIComponent(shareTitle);
    var encCombo = encodeURIComponent(shareTitle + " " + shareUrl);

    var shareIcon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg>';
    var copyIcon = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>';

    var platforms = [
      { name: "X", mode: "Share", href: "https://x.com/intent/tweet?text=" + encTitle + "&url=" + encUrl + "&via=RRendalsvik" },
      { name: "Threads", mode: "Share", href: "https://www.threads.net/intent/post?text=" + encCombo },
      { name: "Facebook", mode: "Share", href: "https://www.facebook.com/sharer/sharer.php?u=" + encUrl },
      { name: "Pinterest", mode: "Share", href: "https://pinterest.com/pin/create/button/?url=" + encUrl + "&description=" + encTitle },
      { name: "Reddit", mode: "Share", href: "https://www.reddit.com/submit?url=" + encUrl + "&title=" + encTitle },
      { name: "Bluesky", mode: "Share", href: "https://bsky.app/intent/compose?text=" + encCombo },
      { name: "Mastodon", mode: "Share", href: "https://mastodon.social/share?text=" + encCombo },
      { name: "TikTok", mode: "Copy Link", copy: true, note: "TikTok has no web share URL — link copied for your TikTok caption or bio." },
      { name: "YouTube", mode: "Copy Link", copy: true, note: "YouTube has no web share URL — link copied for your YouTube post or description." },
      { name: "YouTube Kids", mode: "Copy Link", copy: true, note: "YouTube Kids has no web share URL — family-safe article link copied." },
      { name: "Instagram", mode: "Copy Link", copy: true, note: "Instagram has no web share URL — link copied for your Instagram story or bio." },
      { name: "Rumble", mode: "Copy Link", copy: true, note: "Rumble has no web share URL — link copied for your Rumble post." }
    ];

    var panel = d.createElement("section");
    panel.id = "rr-share-bar";
    panel.className = "rr-share-panel";
    panel.setAttribute("aria-labelledby", "rr-share-heading");

    var buttonsHtml = platforms.map(function(p){
      if (p.href) {
        return '<a class="rr-share-btn" href="' + p.href + '" target="_blank" rel="noopener noreferrer" title="Share on ' + p.name + '">' +
          '<span class="rr-share-btn-left">' + shareIcon + '<span>' + p.name + '</span></span>' +
          '<span class="rr-share-mode">' + p.mode + '</span></a>';
      }
      return '<button type="button" class="rr-share-btn" data-rr-copy-platform="' + p.name + '" data-rr-copy-note="' + p.note + '" title="' + p.note + '">' +
        '<span class="rr-share-btn-left">' + copyIcon + '<span>' + p.name + '</span></span>' +
        '<span class="rr-share-mode">' + p.mode + '</span></button>';
    }).join("");

    panel.innerHTML =
      '<div class="rr-share-head">' +
        '<div><span class="ea-kicker">✦ Share This Briefing</span><h2 id="rr-share-heading">Share Across Every Social Platform</h2>' +
        '<p class="rr-share-sub">Direct share URLs where supported; one-tap copy-link for platforms without a web share composer.</p></div>' +
      '</div>' +
      '<div class="rr-share-wide-row">' +
        '<button type="button" class="rr-btn-wide rr-btn-wide--primary" data-rr-copy-all>Copy Briefing Link &amp; Title</button>' +
      '</div>' +
      '<div class="rr-share-grid">' + buttonsHtml + '</div>' +
      '<p class="rr-share-toast" role="status" aria-live="polite" data-rr-share-toast></p>';

    main.appendChild(panel);

    var toast = panel.querySelector("[data-rr-share-toast]");
    function copyText(text, msg){
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function(){
          if (toast) toast.textContent = msg;
        }).catch(function(){
          if (toast) toast.textContent = msg + " (" + shareUrl + ")";
        });
      } else if (toast) {
        toast.textContent = msg + " (" + shareUrl + ")";
      }
    }
    var copyAll = panel.querySelector("[data-rr-copy-all]");
    if (copyAll) {
      copyAll.addEventListener("click", function(){
        copyText(shareTitle + " — " + shareUrl, "Copied briefing title and link to clipboard.");
      });
    }
    panel.querySelectorAll("[data-rr-copy-platform]").forEach(function(btn){
      btn.addEventListener("click", function(){
        var note = btn.getAttribute("data-rr-copy-note") || "Link copied.";
        copyText(shareTitle + " — " + shareUrl, note);
      });
    });
  }

  /* Respect hash navigation to dynamically mounted editorial blocks */
  if (window.location.hash) {
    var target = d.querySelector(window.location.hash);
    if (target) {
      target.scrollIntoView({ behavior: "instant", block: "start" });
    }
  }
})();


/* Auto-load RR Plays 2026-12-25 Ornate CSS & Interactive Engines */
(function(){
  var d = document, R = (d.documentElement.dataset.root || "/rr-plays-network").replace(/\/$/, "");
  if (!d.querySelector('link[href*="rr-ornate.css"]')) {
    var lnk = d.createElement("link");
    lnk.rel = "stylesheet";
    lnk.href = R + "/assets/rr-ornate.css";
    (d.head || d.documentElement).appendChild(lnk);
  }
  if (!d.querySelector('script[src*="rr-engines.js"]')) {
    var sc = d.createElement("script");
    sc.src = R + "/assets/rr-engines.js";
    sc.defer = true;
    (d.head || d.documentElement).appendChild(sc);
  }
})();

/* cookie consent layer (rr-cookies.js): consent choice, necessary language cookie, optional preference cookies, consent-gated GoatCounter */
(function(){
  var d = document, R = (d.documentElement.dataset.root || "/rr-plays-network").replace(/\/$/, "");
  if (window.__rrCookies || d.querySelector('script[src*="rr-cookies.js"]')) return;
  var sc = d.createElement("script");
  sc.src = R + "/assets/rr-cookies.js?v=20261227";
  sc.defer = true;
  (d.head || d.documentElement).appendChild(sc);
})();
