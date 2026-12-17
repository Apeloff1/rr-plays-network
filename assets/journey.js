/* RR Plays journeys: conversion, activation and retention layer.
   One goal: help happy visitors follow Ray on X (@RRendalsvik), with the Discord hub and Switch 2 Sunday as friendly side doors.
   Funnel events go to GoatCounter as j/<event>/<franchise>/<stage>/<surface>/<source>. Everything else stays in this browser (localStorage). */
(()=>{"use strict";
if(window.__rrj)return;window.__rrj=1;
const d=document,h=d.documentElement,W=window,NOW=Date.now(),DAY=864e5;
const DR=h.dataset.root,ROOT=(DR===undefined||DR==="")&&!location.pathname.startsWith("/rr-plays-network")?"/rr-plays-network":(DR||"");
const ONROOT=!location.pathname.startsWith("/rr-plays-network");
const XF="https://x.com/intent/follow?screen_name=RRendalsvik",DISCORD="https://discord.gg/n2mPDVCrST";
const RM=matchMedia("(prefers-reduced-motion: reduce)").matches;
const ls={g(k){try{return localStorage.getItem(k)}catch(e){return null}},s(k,v){try{localStorage.setItem(k,v)}catch(e){}},j(k,f){try{const v=JSON.parse(localStorage.getItem(k));return v==null?f:v}catch(e){return f}},J(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
const ss={g(k){try{return sessionStorage.getItem(k)}catch(e){return null}},s(k,v){try{sessionStorage.setItem(k,v)}catch(e){}}};
const $=(s,c=d)=>c.querySelector(s),$$=(s,c=d)=>[...c.querySelectorAll(s)];
const esc=s=>String(s==null?"":s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const slug=s=>String(s||"").toLowerCase().replace(/[^a-z0-9.]+/g,"-").replace(/^-|-$/g,"").slice(0,40)||"none";
const idle=f=>(W.requestIdleCallback||(g=>setTimeout(g,300)))(f,{timeout:2500});

/* ---------- language ---------- */
const LANGS=["de","pl","ru","es","es-MX","fr","it","pt-BR","nl","nb","af","ja","zh-Hans"];
const lang=(()=>{const l=h.lang||"en";if(LANGS.includes(l))return l;const b=l.split("-")[0].toLowerCase();if(b==="zh")return"zh-Hans";if(b==="pt")return"pt-BR";if(b==="no"||b==="nn")return"nb";return LANGS.includes(b)?b:"en"})();
let S={"pack":"My Nintendo Starter Pack","packLead":"Three quick taps and Ray's network becomes your own little Nintendo corner: guides, dates and deals picked just for you.","q1":"Where do you play?","c_s2":"Nintendo Switch 2","c_s1":"Nintendo Switch","c_retro":"Classic consoles","q2":"Which series makes you smile most?","q3":"What would make your day?","w_news":"Fresh news","w_deals":"Happy deals","w_guides":"Deep guides","w_streams":"Cozy streams","step":"Step {n} of 3","ready":"Your Starter Pack is ready!","picks":"Picked just for you","hub":"The full {f} guide","fnews":"{f} news","rel":"Release calendar","deals":"eShop deals today","lastStep":"Last step: follow Ray on X so new {f} news finds you first.","followBtn":"Follow @RRendalsvik","why":"Why follow Ray on X?","v1":"Nintendo news the moment it lands, told kindly","v2":"eShop deals worth smiling about","v3":"Cozy streams, polls and clips every week","honest":"Free, all-ages and all Nintendo. Unfollow anytime.","redo":"Start over","pollQ":"Quick one: what would you love more of?","pollThanks":"Lovely choice! Ray shares {w} on X every day, so the next one comes straight to you.","ctx":"Loving {f}? Ray posts {f} news, clips and polls on X.","ctxAll":"Enjoying this? Ray posts Nintendo news, clips and polls on X every day.","later":"Maybe later","close":"Close","wb":"Welcome back!","wbSince":"Since your last visit on {d}:","wbNew":"Fresh trending pages: {n}","wbRel":"Releases in the next two weeks: {n}","wbSaved":"Your saved dates this week: {n}","cont":"Continue where you left off","save":"Save","saved":"Saved","remind":"Remind me","myPack":"My Pack","checklist":"Your Starter Pack checklist","progress":"{n} of 5 done","c_pack":"Build your Starter Pack","c_read":"Read a full guide","c_save":"Save a game or release","c_rel":"Peek at the release calendar","c_follow":"Follow Ray on X","savedT":"My saved games and dates","empty":"Nothing saved yet. Tap Save on any game, page or release.","ics":"Add my saved dates to my calendar","remove":"Remove","streak":"{n}-day Nintendo streak. Lovely to see you!","trail":"Your recent pages","discord":"Join the Discord hub","nl":"Get Switch 2 Sunday by email","build":"Build my pack","saveThis":"Save this page"};
const t=(k,v)=>{let s=S[k]||k;if(v)for(const x in v)s=s.split("{"+x+"}").join(v[x]);return s};

/* ---------- page context: franchise, stage ---------- */
const FR={pokemon:"Pokémon",mario:"Mario","donkey-kong":"Donkey Kong",kirby:"Kirby",metroid:"Metroid","mega-man":"Mega Man",castlevania:"Castlevania"};
const NEWSU={pokemon:"/news/pokemon/",mario:"/mario/news/","donkey-kong":"/donkey-kong/news/",kirby:"/news/kirby/",metroid:"/news/metroid/","mega-man":"/trending/mega-man/",castlevania:"/trending/castlevania/"};
const path=location.pathname,rel=ONROOT?path.replace(/^\/+/,""):path.slice(ROOT.length).replace(/^\/+/,"");
let seg=rel.split("/").filter(x=>x&&x!=="index.html");
const plang=LANGS.includes(seg[0])?seg.shift():"";
const ctx={fr:"",stage:"page"};const is404=/\/404\.html$/.test(($("link[rel=canonical]")||{}).href||"");
if(FR[seg[0]])ctx.fr=seg[0];else if(["trending","news","answers"].includes(seg[0])&&FR[seg[1]])ctx.fr=seg[1];
if(ONROOT)ctx.stage="root";
else if(!seg.length)ctx.stage=plang?"lang-home":"home";
else if(FR[seg[0]])ctx.stage=seg.length===1?"hub":seg[1]==="news"?"news":seg.length===2&&$("main .byline")?"guide":"series";
else if(seg[0]==="trending")ctx.stage=seg.length>=3?"trending-article":"trending";
if(is404)ctx.stage="404";else if(["news","deals","releases","answers","follow","newsletter","start","anniversaries"].includes(seg[0]))ctx.stage=seg[0];
const pk0=ls.j("rrj-pack",null);
const favFr=ctx.fr||(pk0&&pk0.fr)||"";

/* ---------- attribution: first touch, session source, visits ---------- */
const q=new URLSearchParams(location.search);
const refHost=(()=>{try{const u=new URL(d.referrer);return u.host===location.host?"":u.host.replace(/^www\./,"")}catch(e){return""}})();
const srcNow=slug(q.get("utm_source")||q.get("ref")||refHost||"");
let first=ls.j("rrj-first",null);
if(!first){first={src:srcNow!=="none"?srcNow:"direct",land:"/"+rel,ts:NOW,med:slug(q.get("utm_medium")||""),camp:slug(q.get("utm_campaign")||"")};ls.J("rrj-first",first)}
let src=ss.g("rrj-src");
const newSession=!src;
if(newSession){src=srcNow!=="none"?srcNow:"direct";ss.s("rrj-src",src)}
const prevVisit=+ls.g("rrj-last")||0;
if(newSession){ss.s("rrj-prev",String(prevVisit));ls.s("rrj-sessions",String((+ls.g("rrj-sessions")||0)+1))}
ls.s("rrj-last",String(NOW));
const lastSeen=+ss.g("rrj-prev")||0;
const spv=(+ss.g("rrj-pv")||0)+1;ss.s("rrj-pv",String(spv));
/* visit-day streak */
const today=new Date().toISOString().slice(0,10);
let st=ls.j("rrj-streak",{d:"",n:0});
if(st.d!==today){const y=new Date(NOW-DAY).toISOString().slice(0,10);st={d:today,n:st.d===y?st.n+1:1};ls.J("rrj-streak",st)}
/* reading trail across apeloff1.github.io and the RR Plays Network (same origin, shared storage) */
const title=(($("main h1")||{}).textContent||d.title||"").trim().replace(/\s+/g," ").slice(0,90);
let trail=ls.j("rrj-trail",[]).filter(x=>x&&x.u!==path);
if(title&&!is404){trail.unshift({u:path,t:title,ts:NOW});trail=trail.slice(0,12);ls.J("rrj-trail",trail)}

/* ---------- GoatCounter funnel events ---------- */
const Qe=[];let qTry=0;
const flush=()=>{const gc=W.goatcounter;if(!gc||typeof gc.count!=="function"){if(qTry++<20)setTimeout(flush,800);return}while(Qe.length){try{gc.count(Qe.shift())}catch(e){}}};
const once=new Set();
const ev=(name,surface,key)=>{const k=name+"|"+(surface||"")+"|"+(key||"");if(once.has(k))return;once.add(k);
 const p=["j",name,ctx.fr||"all",ctx.stage,surface||"page",src||"direct"].map(slug).join("/");
 Qe.push({path:p,title:"Journey: "+name+" ("+(ctx.fr||"all")+", "+ctx.stage+", "+(surface||"page")+", from "+(src||"direct")+")",event:true});flush()};
W.rrJourney={ev,ctx,first:()=>first};
if(newSession)ev(lastSeen?"return":"land",first.src===src?"first-touch":"session");

/* ---------- Starter Pack checklist state ---------- */
const DONE=ls.j("rrj-done",{});let launcher=null;
const mark=k=>{if(DONE[k])return;DONE[k]=NOW;ls.J("rrj-done",DONE);ev("check-"+k,"checklist");paintLauncher();if(Object.keys(DONE).length>=5)ev("pack-complete","checklist")};
if(ctx.stage==="releases")mark("rel");
const followed=()=>!!ls.g("rrj-followed");

/* follow clicks anywhere (header, footer, buttons, cards) */
d.addEventListener("click",e=>{const a=e.target.closest&&e.target.closest("a[href]");if(!a)return;const u=a.href;
 if(/^https:\/\/(x|twitter)\.com\/(RRendalsvik\/?($|\?)|intent\/follow\?[^#]*RRendalsvik)/i.test(u)){
  const sf=a.dataset.jSurface||(a.dataset.goatcounterClick||"").replace(/^x-follow-/,"")||"link";
  ls.s("rrj-followed",String(Date.now()));ev("follow-click",sf);mark("follow");hideNudge()}
 else if(u.indexOf("discord.gg/")>-1)ev("discord-click",a.dataset.jSurface||"link");
 else if(/\/newsletter\/?($|#)/.test(u))ev("newsletter-click",a.dataset.jSurface||"link");
},true);
d.addEventListener("rr:nl",e=>{ev("nl-"+(e.detail||"shown"),"popup");if(e.detail==="signup")mark("nl")});

/* ---------- styles (Nintendo red & white, a touch of blue, soft and round) ---------- */
const css=".rrj-card{position:relative;background:var(--surface,#fff);color:var(--text,#1c1418);border:1px solid var(--line,#f0d4d4);border-radius:24px;padding:1.1rem 1.2rem;box-shadow:var(--shadow,0 12px 32px -14px rgba(130,10,22,.35));margin:1.6rem 0}"
+".rrj-card h2,.rrj-card h3{margin:.1rem 0 .5rem}.rrj-k{font-size:.78rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--red,#d1121f);margin:0 0 .3rem}"
+".rrj-chips{display:flex;flex-wrap:wrap;gap:.5rem;margin:.6rem 0}.rrj-chip{font:inherit;font-weight:700;font-size:.95rem;border:2px solid var(--line,#f0d4d4);background:var(--bg,#fff7f5);color:var(--text,#1c1418);border-radius:999px;padding:.5rem 1rem;cursor:pointer;min-height:44px;transition:background .2s,border-color .2s,transform .2s}"
+".rrj-chip:hover{border-color:var(--red,#d1121f)}.rrj-chip[aria-pressed=true]{background:var(--red,#d1121f);border-color:var(--red,#d1121f);color:#fff}[data-theme=dark] .rrj-chip[aria-pressed=true]{color:#1a0a0d}"
+".rrj-btn{display:inline-flex;align-items:center;gap:.45rem;font:inherit;font-weight:800;border:0;border-radius:999px;padding:.65rem 1.15rem;min-height:44px;cursor:pointer;text-decoration:none;background:var(--cta,#c8102e);color:#fff;box-shadow:0 0 0 3px color-mix(in srgb,var(--blue,#1f5fd6) 35%,transparent)}"
+".rrj-btn:hover{color:#fff;filter:brightness(1.07)}[data-theme=dark] .rrj-btn{background:#ff5a63;color:#1a0a0d}[data-theme=dark] .rrj-btn:hover{color:#1a0a0d}"
+".rrj-ghost{background:transparent;color:var(--text,#1c1418);box-shadow:inset 0 0 0 2px var(--line,#f0d4d4)}.rrj-ghost:hover{color:var(--red,#d1121f)}[data-theme=dark] .rrj-ghost{background:transparent;color:var(--text)}"
+".rrj-row{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center;margin-top:.7rem}.rrj-muted{color:var(--muted,#5d4a50);font-size:.88rem;margin:.5rem 0 0}"
+".rrj-dots{display:flex;gap:.35rem;margin:.2rem 0 .6rem}.rrj-dots i{width:28px;height:6px;border-radius:6px;background:var(--line,#f0d4d4)}.rrj-dots i.on{background:var(--red,#d1121f)}.rrj-dots i.on:last-child{background:linear-gradient(90deg,var(--red,#d1121f) 70%,var(--blue,#1f5fd6) 70%)}"
+".rrj-list{list-style:none;padding:0;margin:.4rem 0;display:grid;gap:.45rem}.rrj-list a{display:block;padding:.6rem .8rem;border-radius:16px;background:var(--bg2,#ffeceb);color:var(--text,#1c1418);text-decoration:none;font-weight:650}.rrj-list a:hover{color:var(--red,#d1121f)}.rrj-list small{display:block;color:var(--muted,#5d4a50);font-weight:500}"
+".rrj-val{margin:.4rem 0;padding-left:1.2rem}.rrj-val li{margin:.15rem 0}.rrj-val li::marker{color:var(--red,#d1121f)}"
+".rrj-toast{position:fixed;z-index:70;left:50%;bottom:1rem;transform:translate(-50%,calc(100% + 2rem));width:min(440px,calc(100vw - 1.5rem));margin:0;transition:transform .45s cubic-bezier(.2,.9,.25,1.15)}.rrj-toast.in{transform:translate(-50%,0)}"
+"@media (min-width:900px){.rrj-toast{left:auto;right:5rem;transform:translateY(calc(100% + 2rem))}.rrj-toast.in{transform:none}}"
+".rrj-x{position:absolute;top:.5rem;right:.5rem;width:40px;height:40px;border-radius:50%;border:0;background:transparent;color:var(--muted,#5d4a50);font-size:1.4rem;cursor:pointer}.rrj-x:hover{background:var(--bg2,#ffeceb);color:var(--red,#d1121f)}"
+".rrj-launch{position:fixed;z-index:45;left:1rem;bottom:1rem;display:flex;align-items:center;gap:.5rem;border:0;border-radius:999px;padding:.45rem .9rem .45rem .45rem;min-height:48px;font:inherit;font-weight:800;font-size:.9rem;background:var(--surface,#fff);color:var(--text,#1c1418);box-shadow:var(--shadow,0 12px 32px -14px rgba(130,10,22,.35)),inset 0 0 0 2px var(--line,#f0d4d4);cursor:pointer;opacity:0;transform:translateY(10px);transition:opacity .3s,transform .3s}.rrj-launch.in{opacity:1;transform:none}"
+".rrj-ring{--p:0;width:36px;height:36px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(var(--red,#d1121f) calc(var(--p)*1%),color-mix(in srgb,var(--blue,#1f5fd6) 22%,transparent) 0);font-size:.75rem}.rrj-ring b{width:28px;height:28px;border-radius:50%;display:grid;place-items:center;background:var(--surface,#fff)}"
+"@media (max-width:520px){.rrj-launch .rrj-lt{display:none}.rrj-launch{padding:.45rem}}"
+"dialog.rrj-drawer{margin:0 0 0 auto;height:100dvh;max-height:100dvh;width:min(420px,100vw);border:0;padding:0;background:var(--bg,#fff7f5);color:var(--text,#1c1418);border-radius:28px 0 0 28px;box-shadow:var(--shadow)}dialog.rrj-drawer::backdrop{background:rgba(30,6,10,.45);backdrop-filter:blur(3px)}"
+"dialog.rrj-drawer[open]{animation:rrj-in .35s cubic-bezier(.2,.9,.25,1.1)}@keyframes rrj-in{from{transform:translateX(40px);opacity:0}}.rrj-dw{padding:1.2rem 1.2rem 2rem;overflow:auto;height:100%}.rrj-dw h2{font-size:1.35rem;margin:.2rem 0 .8rem}.rrj-dw h3{font-size:1.02rem;margin:1.2rem 0 .4rem}"
+".rrj-check{list-style:none;padding:0;margin:.3rem 0;display:grid;gap:.35rem}.rrj-check li{display:flex;gap:.6rem;align-items:center;padding:.45rem .6rem;border-radius:14px;background:var(--surface,#fff)}.rrj-check li::before{content:'';flex:none;width:20px;height:20px;border-radius:50%;box-shadow:inset 0 0 0 2px var(--line,#f0d4d4)}.rrj-check li.ok::before{background:var(--red,#d1121f) url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='3.5'%3E%3Cpath d='m5 12 5 5 9-10'/%3E%3C/svg%3E\") center/14px no-repeat;box-shadow:none}.rrj-check li.ok{color:var(--muted,#5d4a50)}"
+".rrj-save{font:inherit;font-size:.85rem;font-weight:800;border:2px solid var(--line,#f0d4d4);background:var(--surface,#fff);color:var(--text,#1c1418);border-radius:999px;padding:.2rem .75rem;min-height:32px;cursor:pointer;margin-left:.4rem;white-space:nowrap}.rrj-save[aria-pressed=true]{background:var(--red,#d1121f);border-color:var(--red,#d1121f);color:#fff}[data-theme=dark] .rrj-save[aria-pressed=true]{color:#1a0a0d}"
+".rrj-del{border:0;background:none;color:var(--muted,#5d4a50);cursor:pointer;font:inherit;font-size:.8rem;text-decoration:underline;padding:.2rem}"
+"@media (max-width:520px){.rrj-toast{padding:.9rem 1rem}.rrj-toast .rrj-val,.rrj-toast .rrj-why,.rrj-toast .rrj-ghost{display:none}.rrj-toast .rrj-row{margin-top:.5rem}}"
+"@media (prefers-reduced-motion:reduce){.rrj-toast,.rrj-launch,dialog.rrj-drawer[open]{transition:none;animation:none}}";
const sty=d.createElement("style");sty.id="rrj-css";sty.textContent=css;d.head.appendChild(sty);

/* ---------- shared bits ---------- */
const frName=f=>FR[f]||"Nintendo";
const followBlock=(surface,f)=>"<p class='rrj-k rrj-why'>"+esc(t("why"))+"</p><ul class='rrj-val'><li>"+esc(t("v1"))+"</li><li>"+esc(t("v2"))+"</li><li>"+esc(t("v3"))+"</li></ul><div class='rrj-row'><a class='rrj-btn sel' href='"+XF+"' target='_blank' rel='noopener' data-j-surface='"+surface+"'>𝕏 "+esc(t("followBtn"))+"</a><a class='rrj-btn rrj-ghost sel' href='"+DISCORD+"' target='_blank' rel='noopener' data-j-surface='"+surface+"'>"+esc(t("discord"))+"</a></div><p class='rrj-muted'>"+esc(t("honest"))+"</p>";
const watchCTA=(el,surface)=>{if(!("IntersectionObserver" in W)){ev("cta-view",surface);return}const io=new IntersectionObserver(es=>{if(es.some(x=>x.isIntersecting)){ev("cta-view",surface);io.disconnect()}},{threshold:.5});io.observe(el)};
const fmtD=ts=>{try{return new Date(ts).toLocaleDateString(lang==="en"?undefined:lang,{day:"numeric",month:"short"})}catch(e){return new Date(ts).toDateString()}};
const getJ=u=>fetch(ROOT+u,{cache:"no-cache"}).then(r=>r.ok?r.json():[]).catch(()=>[]);

/* ---------- saved games, pages and release dates ---------- */
let SAVED=ls.j("rrj-saved",[]);
const isSaved=u=>SAVED.some(x=>x.u===u);
const toggleSave=(item,btn)=>{if(isSaved(item.u))SAVED=SAVED.filter(x=>x.u!==item.u);else{SAVED.unshift(Object.assign({ts:Date.now()},item));SAVED=SAVED.slice(0,80);ev("save",item.k||"page");mark("save")}ls.J("rrj-saved",SAVED);if(btn)paintSave(btn,item.u,item.k==="release");paintLauncher()};
const paintSave=(b,u,rem)=>{b.dataset.u=u;b.dataset.rem=rem?"1":"";const on=isSaved(u);b.setAttribute("aria-pressed",String(on));b.textContent=(on?"★ "+t("saved"):"☆ "+(rem?t("remind"):t("save")))};
const icsEsc=s=>String(s).replace(/[\\;,]/g,m=>"\\"+m).replace(/\n/g,"\\n");
const exportICS=()=>{const ds=SAVED.filter(x=>x.date);if(!ds.length)return;
 const L=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//RR Plays//My saved Nintendo dates//EN","CALSCALE:GREGORIAN","X-WR-CALNAME:My Nintendo dates (RR Plays)"];
 const stamp=new Date().toISOString().replace(/[-:]/g,"").replace(/\.\d+Z$/,"Z");
 for(const x of ds){const a=x.date.replace(/-/g,""),nd=new Date(Date.parse(x.date+"T00:00:00Z")+DAY).toISOString().slice(0,10).replace(/-/g,"");
  L.push("BEGIN:VEVENT","UID:"+slug(x.u)+"-"+a+"@rr-plays","DTSTAMP:"+stamp,"DTSTART;VALUE=DATE:"+a,"DTEND;VALUE=DATE:"+nd,"SUMMARY:"+icsEsc(x.t),"URL:"+location.origin+x.u,"DESCRIPTION:"+icsEsc("Saved on the RR Plays Network. Launch-day news, clips and polls: https://x.com/RRendalsvik"),"BEGIN:VALARM","ACTION:DISPLAY","DESCRIPTION:"+icsEsc(x.t),"TRIGGER:-PT12H","END:VALARM","END:VEVENT")}
 L.push("END:VCALENDAR");const b=new Blob([L.join("\r\n")+"\r\n"],{type:"text/calendar"}),a=d.createElement("a");a.href=URL.createObjectURL(b);a.download="my-nintendo-dates.ics";d.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},500);ev("ics-export","drawer")};

/* save button on game, trending and answer pages (sits in the byline so nothing jumps) */
const addPageSave=()=>{if(!["guide","trending-article","answers","news","series"].includes(ctx.stage))return;const by=$("main .byline");if(!by||$(".rrj-save",by))return;
 const it={u:path,t:title,k:ctx.stage==="guide"?"game":"page"};const b=d.createElement("button");b.type="button";b.className="rrj-save";paintSave(b,path,false);b.addEventListener("click",()=>toggleSave(it,b));const sp=d.createElement("span");sp.appendChild(b);by.appendChild(sp)};
/* remind-me buttons on the release calendar, matched to /api/releases.json */
const addReleaseSaves=()=>{if(ctx.stage!=="releases")return;getJ("/api/releases.json").then(rs=>{if(!Array.isArray(rs))return;$$("main .newslist li").forEach(li=>{const nm=(($("strong",li)||{}).textContent||"").trim();const r=rs.find(x=>x.name===nm);if(!r||$(".rrj-save",li))return;
 const u=ROOT+"/releases/#"+slug(r.event_id||r.name);const it={u,t:r.name,k:"release",date:r.date};const b=d.createElement("button");b.type="button";b.className="rrj-save";paintSave(b,u,true);b.addEventListener("click",()=>toggleSave(it,b));li.appendChild(b)})})};

/* ---------- activation: Starter Pack (3 taps to a tailored path) ---------- */
let PACK=ls.j("rrj-pack",{});
let STARTER=null;const loadStarter=()=>STARTER?Promise.resolve(STARTER):getJ("/api/starter.json").then(j=>STARTER=(j&&j.series)||{});
const picksFor=p=>loadStarter().then(sr=>{const f=p.fr,pre=ROOT+"/"+f+"/",S0=sr[f]||{};
 const games=(p.c==="retro"?(S0.classic||[]).concat(S0.switch||[]):(S0.switch||[]).concat(S0.classic||[]));
 const out=[];const add=(u,tt,s)=>{if(u&&!out.some(o=>o.u===u))out.push({u,t:tt,s:s||""})};
 const lead={news:[ROOT+NEWSU[f],t("fnews",{f:frName(f)})],deals:[ROOT+"/deals/",t("deals")],guides:[pre,t("hub",{f:frName(f)})],streams:[ROOT+"/follow/",t("w_streams")]}[p.w]||[pre,t("hub",{f:frName(f)})];
 add(lead[0],lead[1],"");games.slice(0,3).forEach(g=>add(g.u,g.t,[g.y,g.how].filter(Boolean).join(" · ")));add(pre,t("hub",{f:frName(f)}),"");add(ROOT+"/releases/",t("rel"),"");if(p.w!=="deals")add(ROOT+"/deals/",t("deals"),"");
 return out.slice(0,6)});
const renderPack=(box,surface)=>{let step=PACK.done?4:PACK.w?4:PACK.fr?3:PACK.c?2:1;
 const chip=(k,v,lab)=>"<button type='button' class='rrj-chip sel' data-k='"+k+"' data-v='"+esc(v)+"' aria-pressed='"+(PACK[k]===v)+"'>"+esc(lab)+"</button>";
 const dots=n=>"<div class='rrj-dots' aria-hidden='true'>"+[1,2,3].map(i=>"<i class='"+(i<=n?"on":"")+"'></i>").join("")+"</div>";
 let html="<p class='rrj-k'>"+esc(t("pack"))+"</p>";
 if(step===1)html+="<h2>"+esc(t("q1"))+"</h2>"+dots(1)+"<p class='rrj-muted' style='margin:0 0 .4rem'>"+esc(t("packLead"))+"</p><div class='rrj-chips' role='group' aria-label='"+esc(t("q1"))+"'>"+chip("c","s2",t("c_s2"))+chip("c","s1",t("c_s1"))+chip("c","retro",t("c_retro"))+"</div><p class='rrj-muted'>"+esc(t("step",{n:1}))+"</p>";
 else if(step===2)html+="<h2>"+esc(t("q2"))+"</h2>"+dots(2)+"<div class='rrj-chips' role='group' aria-label='"+esc(t("q2"))+"'>"+Object.keys(FR).map(f=>chip("fr",f,FR[f])).join("")+"</div><p class='rrj-muted'>"+esc(t("step",{n:2}))+"</p>";
 else if(step===3)html+="<h2>"+esc(t("q3"))+"</h2>"+dots(3)+"<div class='rrj-chips' role='group' aria-label='"+esc(t("q3"))+"'>"+["news","deals","guides","streams"].map(w=>chip("w",w,t("w_"+w))).join("")+"</div><p class='rrj-muted'>"+esc(t("step",{n:3}))+"</p>";
 else html+="<h2>"+esc(t("ready"))+"</h2><p class='rrj-k' style='margin-top:.6rem'>"+esc(t("picks"))+"</p><ul class='rrj-list' data-picks><li><a href='"+ROOT+"/"+esc(PACK.fr)+"/'>"+esc(t("hub",{f:frName(PACK.fr)}))+"</a></li></ul><p style='margin:.9rem 0 .2rem;font-weight:700'>"+esc(t("lastStep",{f:frName(PACK.fr)}))+"</p>"+followBlock(surface+"-pack",PACK.fr)+"<div class='rrj-row'><button type='button' class='rrj-del' data-redo>"+esc(t("redo"))+"</button></div>";
 box.innerHTML=html;box.setAttribute("aria-live","polite");
 $$(".rrj-chip",box).forEach(b=>b.addEventListener("click",()=>{PACK[b.dataset.k]=b.dataset.v;PACK.ts=Date.now();
  if(b.dataset.k==="fr"){try{const fv=new Set((localStorage.getItem("rr-favs")||"").split(",").filter(Boolean));fv.add(b.dataset.v);localStorage.setItem("rr-favs",[...fv].join(","))}catch(e){}}
  ev("pack-"+b.dataset.k+"-"+b.dataset.v,surface);if(PACK.c&&PACK.fr&&PACK.w&&!PACK.done){PACK.done=1;ev("activated",surface);mark("pack")}
  ls.J("rrj-pack",PACK);renderPack(box,surface);const f=$(".rrj-chip,.rrj-list a",box);if(f)f.focus({preventScroll:true})}));
 const r=$("[data-redo]",box);if(r)r.addEventListener("click",()=>{PACK={};ls.J("rrj-pack",PACK);renderPack(box,surface)});
 const pl=$("[data-picks]",box);if(pl){picksFor(PACK).then(ps=>{pl.innerHTML=ps.map(p=>"<li><a class='sel' href='"+esc(p.u)+"' data-j-surface='pack-pick'>"+esc(p.t)+(p.s?"<small>"+esc(p.s)+"</small>":"")+"</a></li>").join("")});const fb=$(".rrj-btn",box);if(fb)watchCTA(fb,surface+"-pack")}};
const mountPack=()=>{let hook=$("[data-starter]");
 if(!hook&&ctx.stage==="lang-home"){const secs=$$("main > section");const after=secs.find((s,i)=>i>0&&s.getBoundingClientRect().top>innerHeight);if(after){hook=d.createElement("section");hook.setAttribute("data-starter","");after.parentNode.insertBefore(hook,after)}}
 if(!hook)return;let box=$(".rrj-pack",hook);if(!box){hook.innerHTML="";box=d.createElement("div");box.className="rrj-card rrj-pack";hook.appendChild(box)}renderPack(box,ctx.stage);ev("pack-view",ctx.stage)};

/* ---------- conversion: micro-commitment poll, then a matched follow ask ---------- */
const mountPoll=()=>{if(!["guide","trending-article","news","answers","series","hub"].includes(ctx.stage)||followed())return;
 const main=$("main");if(!main)return;const hs=$$("main h2").filter(x=>!x.closest(".rrj-card,nav,aside,footer,dialog"));if(hs.length<2)return;
 const vh=innerHeight;let anchor=hs.find((x,i)=>i>=Math.floor(hs.length/2)&&x.getBoundingClientRect().top>vh*1.1)||hs.find(x=>x.getBoundingClientRect().top>vh*1.1);if(!anchor)return;
 const sec=anchor.closest("section")||anchor;const card=d.createElement("aside");card.className="rrj-card reveal in";card.setAttribute("aria-label",t("pollQ"));
 const f=favFr;const lead=f?t("ctx",{f:frName(f)}):t("ctxAll");
 card.innerHTML="<p class='rrj-k'>"+esc(lead)+"</p><h3>"+esc(t("pollQ"))+"</h3><div class='rrj-chips'>"+["news","deals","guides","streams"].map(w=>"<button type='button' class='rrj-chip sel' data-w='"+w+"'>"+esc(t("w_"+w))+"</button>").join("")+"</div><div data-after hidden></div>";
 sec.parentNode.insertBefore(card,sec);ev("poll-view","inline");
 $$(".rrj-chip",card).forEach(b=>b.addEventListener("click",()=>{$$(".rrj-chip",card).forEach(x=>x.setAttribute("aria-pressed",String(x===b)));const w=b.dataset.w;ls.s("rrj-want",w);ev("poll-"+w,"inline");
  const a=$("[data-after]",card);a.hidden=false;a.innerHTML="<p style='font-weight:700;margin:.6rem 0 .2rem'>"+esc(t("pollThanks",{w:t("w_"+w).toLowerCase()}))+"</p>"+followBlock("inline-poll",f);watchCTA($(".rrj-btn",a),"inline-poll")}))};

/* ---------- conversion: depth and exit aware follow nudge (once per session, never on top of a dialog) ---------- */
let nudgeEl=null,nudged=!!ss.g("rrj-nudged");
const hideNudge=()=>{if(nudgeEl){nudgeEl.classList.remove("in");const n=nudgeEl;setTimeout(()=>n.remove(),500);nudgeEl=null}};
const nlDue=()=>{const dep=+ss.g("rr-depth")||0;return dep>=3&&!ls.g("rr-nl-done")&&!path.includes("/newsletter/")};
const canNudge=()=>!nudged&&!followed()&&!["follow","newsletter"].includes(ctx.stage)&&(+ls.g("rrj-nudge-snooze")||0)<Date.now()&&!$("dialog[open]")&&!nlDue()&&!$(".rrj-toast");
const showNudge=why=>{if(!canNudge())return;nudged=true;ss.s("rrj-nudged","1");
 const f=favFr,el=d.createElement("aside");el.className="rrj-card rrj-toast";el.setAttribute("role","complementary");el.setAttribute("aria-label",t("followBtn"));
 el.innerHTML="<button type='button' class='rrj-x' aria-label='"+esc(t("close"))+"'>×</button><p class='rrj-k'>"+esc(f?t("ctx",{f:frName(f)}):t("ctxAll"))+"</p>"+followBlock("nudge-"+why,f)+"<div class='rrj-row'><button type='button' class='rrj-del' data-later>"+esc(t("later"))+"</button></div>";
 d.body.appendChild(el);nudgeEl=el;requestAnimationFrame(()=>requestAnimationFrame(()=>el.classList.add("in")));ev("nudge-view",why);
 const snooze=()=>{ls.s("rrj-nudge-snooze",String(Date.now()+3*DAY));ev("nudge-dismiss",why);hideNudge()};
 $(".rrj-x",el).addEventListener("click",snooze);$("[data-later]",el).addEventListener("click",snooze);el.addEventListener("keydown",e=>{if(e.key==="Escape")snooze()})};
/* engagement: 55% scroll depth or 40 s of visible reading */
let engaged=false,vis=0,vt=null;
const onEngaged=why=>{if(engaged)return;engaged=true;ev("engaged",why);if(["guide","trending-article"].includes(ctx.stage))mark("read");if(spv>=2||why==="time")setTimeout(()=>showNudge("depth"),1200)};
const depthChk=()=>{const m=d.documentElement.scrollHeight-innerHeight;if(m>200&&scrollY/m>=.55)onEngaged("scroll")};
addEventListener("scroll",()=>{if(!engaged)requestAnimationFrame(depthChk)},{passive:true});
vt=setInterval(()=>{if(d.hidden)return;vis+=5;if(vis>=40){clearInterval(vt);onEngaged("time")}},5000);
if(matchMedia("(pointer:fine)").matches)d.addEventListener("mouseout",e=>{if(!e.relatedTarget&&e.clientY<8&&(spv>=2||vis>=20))showNudge("exit")});

/* ---------- retention: welcome back with what changed ---------- */
const welcomeBack=()=>{if(!lastSeen||NOW-lastSeen<30*60*1000||ss.g("rrj-wb"))return;ss.s("rrj-wb","1");
 Promise.all([getJ("/api/trending.json"),getJ("/api/releases.json")]).then(([tr,rs])=>{
  const nNew=(Array.isArray(tr)?tr:[]).filter(x=>Date.parse(x.published||x.updated||0)>lastSeen).length;
  const td=new Date().toISOString().slice(0,10),in14=new Date(NOW+14*DAY).toISOString().slice(0,10),in7=new Date(NOW+7*DAY).toISOString().slice(0,10);
  const nRel=(Array.isArray(rs)?rs:[]).filter(x=>x.date>=td&&x.date<=in14).length;
  const nSaved=SAVED.filter(x=>x.date&&x.date>=td&&x.date<=in7).length;
  const cont=trail.find(x=>x.u!==path);
  const items=[];if(nNew)items.push("<li><a class='sel' href='"+ROOT+"/trending/' data-j-surface='welcome'>"+esc(t("wbNew",{n:nNew}))+"</a></li>");
  if(nSaved)items.push("<li><a class='sel' href='"+ROOT+"/releases/' data-j-surface='welcome'>"+esc(t("wbSaved",{n:nSaved}))+"</a></li>");
  if(nRel)items.push("<li><a class='sel' href='"+ROOT+"/releases/' data-j-surface='welcome'>"+esc(t("wbRel",{n:nRel}))+"</a></li>");
  if(cont)items.push("<li><a class='sel' href='"+esc(cont.u)+"' data-j-surface='welcome'>"+esc(t("cont"))+"<small>"+esc(cont.t)+"</small></a></li>");
  if(!items.length||$("dialog[open]")||$(".rrj-toast"))return;
  const el=d.createElement("aside");el.className="rrj-card rrj-toast";el.setAttribute("role","status");
  el.innerHTML="<button type='button' class='rrj-x' aria-label='"+esc(t("close"))+"'>×</button><p class='rrj-k'>"+esc(t("wb"))+(st.n>1?" · "+esc(t("streak",{n:st.n})):"")+"</p><p style='margin:.1rem 0 .4rem;font-weight:700'>"+esc(t("wbSince",{d:fmtD(lastSeen)}))+"</p><ul class='rrj-list'>"+items.join("")+"</ul>";
  d.body.appendChild(el);requestAnimationFrame(()=>requestAnimationFrame(()=>el.classList.add("in")));ev("welcome-view","toast");
  const close=()=>{el.classList.remove("in");setTimeout(()=>el.remove(),500)};$(".rrj-x",el).addEventListener("click",close);el.addEventListener("click",e=>{if(e.target.closest("a"))ev("welcome-click","toast")});setTimeout(close,16000)})};

/* ---------- My Pack launcher + drawer (checklist, saved list, trail, streak) ---------- */
function paintLauncher(){if(!launcher)return;const n=["pack","read","save","rel","follow"].filter(k=>DONE[k]).length;const r=$(".rrj-ring",launcher);r.style.setProperty("--p",String(n*20));$("b",r).textContent=n+"/5";launcher.setAttribute("aria-label",t("myPack")+": "+t("progress",{n}))}
const openDrawer=()=>{ev("drawer-open","launcher");let dl=$("dialog.rrj-drawer");if(!dl){dl=d.createElement("dialog");dl.className="rrj-drawer";dl.setAttribute("aria-labelledby","rrj-dt");d.body.appendChild(dl);dl.addEventListener("click",e=>{if(e.target===dl)dl.close()})}
 const n=["pack","read","save","rel","follow"].filter(k=>DONE[k]).length;
 const ck=[["pack",ROOT+"/start/"],["read",ROOT+(PACK.fr?"/"+PACK.fr+"/":"/#series")],["save",""],["rel",ROOT+"/releases/"],["follow",XF]].map(([k,u])=>"<li class='"+(DONE[k]?"ok":"")+"'>"+(u&&!DONE[k]?"<a href='"+u+"'"+(k==="follow"?" target='_blank' rel='noopener' data-j-surface='drawer'":"")+">"+esc(t("c_"+k))+"</a>":esc(t("c_"+k)))+"</li>").join("");
 const sv=SAVED.length?"<ul class='rrj-list'>"+SAVED.slice(0,20).map((x,i)=>"<li><a href='"+esc(x.u)+"'>"+esc(x.t)+(x.date?"<small>"+esc(x.date)+"</small>":"")+"</a><button type='button' class='rrj-del' data-del='"+i+"'>"+esc(t("remove"))+"</button></li>").join("")+"</ul>"+(SAVED.some(x=>x.date)?"<div class='rrj-row'><button type='button' class='rrj-btn rrj-ghost' data-ics>📅 "+esc(t("ics"))+"</button></div>":""):"<p class='rrj-muted'>"+esc(t("empty"))+"</p>";
 const canSaveHere=!ONROOT&&title&&!isSaved(path)&&!["home","lang-home"].includes(ctx.stage);
 const tr=trail.filter(x=>x.u!==path).slice(0,5);
 dl.innerHTML="<div class='rrj-dw'><button type='button' class='rrj-x' aria-label='"+esc(t("close"))+"'>×</button><p class='rrj-k'>"+esc(t("myPack"))+(st.n>1?" · "+esc(t("streak",{n:st.n})):"")+"</p><h2 id='rrj-dt'>"+esc(t("checklist"))+"</h2><p class='rrj-muted' style='margin:0'>"+esc(t("progress",{n}))+"</p><ul class='rrj-check'>"+ck+"</ul>"
  +"<h3>"+esc(t("savedT"))+"</h3>"+(canSaveHere?"<div class='rrj-row' style='margin:.2rem 0 .5rem'><button type='button' class='rrj-btn rrj-ghost' data-save-here>☆ "+esc(t("saveThis"))+"</button></div>":"")+sv
  +(tr.length?"<h3>"+esc(t("trail"))+"</h3><ul class='rrj-list'>"+tr.map(x=>"<li><a href='"+esc(x.u)+"' data-j-surface='trail'>"+esc(x.t)+"</a></li>").join("")+"</ul>":"")
  +(followed()?"<div class='rrj-row'><a class='rrj-btn rrj-ghost' href='"+DISCORD+"' target='_blank' rel='noopener' data-j-surface='drawer'>"+esc(t("discord"))+"</a><a class='rrj-btn rrj-ghost' href='"+ROOT+"/newsletter/' data-j-surface='drawer'>"+esc(t("nl"))+"</a></div>":"<div style='margin-top:1.2rem'>"+followBlock("drawer",favFr)+"</div>")+"</div>";
 $(".rrj-x",dl).addEventListener("click",()=>dl.close());
 $$("[data-del]",dl).forEach(b=>b.addEventListener("click",()=>{SAVED.splice(+b.dataset.del,1);ls.J("rrj-saved",SAVED);$(".rrj-save").forEach(x=>paintSave(x,x.dataset.u,x.dataset.rem==="1"));paintLauncher();openDrawer()}));
 const ic=$("[data-ics]",dl);if(ic)ic.addEventListener("click",exportICS);
 const sh=$("[data-save-here]",dl);if(sh)sh.addEventListener("click",()=>{toggleSave({u:path,t:title,k:ctx.stage==="guide"?"game":"page"});const pb=$("main .rrj-save");if(pb)paintSave(pb,path,false);openDrawer()});
 if(!dl.open)dl.showModal();const fb=$(".rrj-x",dl);if(fb)fb.focus()};
const mountLauncher=()=>{if(launcher)return;launcher=d.createElement("button");launcher.type="button";launcher.className="rrj-launch";launcher.innerHTML="<span class='rrj-ring' aria-hidden='true'><b>0/5</b></span><span class='rrj-lt'>"+esc(t("myPack"))+"</span>";launcher.addEventListener("click",openDrawer);d.body.appendChild(launcher);paintLauncher();setTimeout(()=>launcher.classList.add("in"),60)};

/* ---------- boot ---------- */
const boot=()=>{mountPack();addPageSave();addReleaseSaves();mountPoll();mountLauncher();setTimeout(welcomeBack,2200)};
const go=()=>{if(lang==="en"){boot();return}
 fetch(ROOT+"/assets/journey/"+lang+".json").then(r=>r.ok?r.json():{}).then(j=>{S=Object.assign({},S,j)}).catch(()=>{}).then(boot)};
if(d.readyState==="loading")d.addEventListener("DOMContentLoaded",()=>idle(go));else idle(go);
})();
