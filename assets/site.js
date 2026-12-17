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
 if(!RM){const seen=new Set();const io=("IntersectionObserver" in window)?new IntersectionObserver(es=>es.forEach(en=>en.isIntersecting?seen.add(en.target):seen.delete(en.target))):null;
  if(io)bl.forEach(x=>io.observe(x));
  setInterval(()=>{if(d.hidden)return;bl.forEach((el,j)=>{if(io&&!seen.has(el))return;if(el.closest(".sel:hover"))return;
   setTimeout(()=>{el.classList.add("swap");setTimeout(()=>{el._i=(el._i+1)%el._v.length;el.textContent=el._v[el._i];el.classList.remove("swap")},360)},(j%6)*140)})},6000)}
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
})();
