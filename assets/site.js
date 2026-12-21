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
