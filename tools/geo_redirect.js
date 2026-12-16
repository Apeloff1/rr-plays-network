(function(){var d=document,h=d.documentElement,n=navigator,S=null;try{S=window.localStorage}catch(e){}
d.addEventListener('click',function(e){var a=e.target&&e.target.closest?e.target.closest('a[data-lang-pick]'):null;if(a&&S){try{S.setItem('rr-lang',a.getAttribute('hreflang'))}catch(x){}}},true);
if(h.lang!=='en')return;
var ua=n.userAgent||'';if(n.webdriver||/bot|crawl|spider|slurp|mediapartners|google|bing|yandex|baidu|duckduck|sogou|exabot|facebookexternalhit|embedly|preview|lighthouse|headless|pagespeed|gtmetrix|semrush|ahrefs|petal|bytespider|gptbot|claude|perplexity|ccbot|applebot|amazonbot|yeti|naver|seznam|qwant|ia_archiver/i.test(ua))return;
var A={},k=0;[].forEach.call(d.querySelectorAll('link[rel="alternate"][hreflang]'),function(l){var c=l.getAttribute('hreflang');if(c!=='x-default'&&c!=='en'){A[c]=l.href;k++}});if(!k)return;
var tz='';try{tz=Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch(e){}
var br=/^America\/(Sao_Paulo|Bahia|Belem|Fortaleza|Recife|Maceio|Manaus|Cuiaba|Campo_Grande|Porto_Velho|Boa_Vista|Rio_Branco|Araguaina|Santarem|Noronha|Eirunepe)$/.test(tz);
var amer=/^America\//.test(tz)&&!br;
function norm(t){t=(t||'').toLowerCase().replace('_','-');var p=t.split('-')[0];if(p==='en')return'en';
if(p==='es')return /-es$/.test(t)?'es':((/-(mx|419|us|ar|bo|cl|co|cr|cu|do|ec|gt|hn|ni|pa|pe|pr|py|sv|uy|ve)$/.test(t)||amer)?'es-MX':'es');
if(p==='pt')return'pt-BR';if(p==='zh')return'zh-Hans';if(p==='no'||p==='nb'||p==='nn')return'nb';return p}
function go(c){var u=A[c];if(!u)return false;try{sessionStorage.setItem('rr-geo','1')}catch(e){}var q=location.search.replace(/([?&])lang=[^&]*&?/,'$1').replace(/[?&]$/,'');location.replace(u+q+location.hash);return true}
var force=null;try{force=new URLSearchParams(location.search).get('lang')}catch(e){}
if(force){force=norm(force);if(S){try{S.setItem('rr-lang',force)}catch(e){}}if(force!=='en')go(force);return}
var pick=null;if(S){try{pick=S.getItem('rr-lang')}catch(e){}}
if(pick){if(pick!=='en')go(pick);return}
var ref=d.referrer||'';if(ref&&ref.indexOf(location.origin+(h.getAttribute('data-root')||'/'))===0)return;
try{if(sessionStorage.getItem('rr-geo'))return}catch(e){}
var L=n.languages&&n.languages.length?n.languages:[n.language||n.userLanguage||''];
for(var i=0;i<L.length;i++){var c=norm(L[i]);if(c==='en')return;if(A[c]){go(c);return}}
var T={'Europe/Oslo':'nb','Arctic/Longyearbyen':'nb','Europe/Amsterdam':'nl','Europe/Berlin':'de','Europe/Vienna':'de','Europe/Zurich':'de','Europe/Busingen':'de','Europe/Vaduz':'de','Europe/Paris':'fr','Europe/Monaco':'fr','Europe/Rome':'it','Europe/San_Marino':'it','Europe/Vatican':'it','Europe/Madrid':'es','Atlantic/Canary':'es','Africa/Ceuta':'es','Europe/Warsaw':'pl','Europe/Moscow':'ru','Europe/Kaliningrad':'ru','Europe/Samara':'ru','Europe/Volgograd':'ru','Asia/Yekaterinburg':'ru','Asia/Novosibirsk':'ru','Asia/Omsk':'ru','Asia/Krasnoyarsk':'ru','Asia/Irkutsk':'ru','Asia/Yakutsk':'ru','Asia/Vladivostok':'ru','Asia/Tokyo':'ja','Asia/Shanghai':'zh-Hans','Asia/Chongqing':'zh-Hans','Asia/Harbin':'zh-Hans','Asia/Urumqi':'zh-Hans'};
var g=T[tz]||(br?'pt-BR':'')||(/^America\/(Mexico_City|Monterrey|Merida|Cancun|Chihuahua|Ciudad_Juarez|Hermosillo|Mazatlan|Tijuana|Matamoros|Bahia_Banderas|Ojinaga|Bogota|Lima|Santiago|Caracas|Guatemala|El_Salvador|Tegucigalpa|Managua|Costa_Rica|Panama|Guayaquil|La_Paz|Asuncion|Montevideo|Havana|Santo_Domingo|Argentina\/.+)$/.test(tz)?'es-MX':'');
if(g&&A[g])go(g)})();