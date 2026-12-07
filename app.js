var AMFB='ይህ ገጽ እስካሁን ወደ አማርኛ አልተተረጎመም። ለጊዜው በዕብራይስጥ ቀርቧል። ትርጉሙ በቅርቡ ይጨመራል።';
document.documentElement.classList.add('js');
/* 07.12: A+ масштабирует корневой шрифт (html.big) — шапка, меню, языки и текст вместе */
try{if(localStorage.big==='1')document.documentElement.classList.add('big')}catch(e){}
function setL(l){var want=l;if(l=='am'&&!document.querySelector('.lang button.amok'))l='he';var bc=document.body.className.split(' ').filter(function(c){return c&&c!='amfb'&&!/^(ru|he|ar|en|am)$/.test(c)});if(want!=l)bc.push('amfb');document.body.className=[l].concat(bc).join(' ');try{var h=location.hash.replace(/^#/,''),nh=/(^|&)lang=(ru|he|ar|en|am)/.test(h)?h.replace(/lang=(ru|he|ar|en|am)/,'lang='+want):(h?h+'&':'')+'lang='+want;if(h!=nh)history.replaceState(null,'',location.pathname+location.search+'#'+nh)}catch(e){}var d=(l=='ru'||l=='en'||l=='am')?'ltr':'rtl';document.documentElement.dir=d;document.documentElement.lang=l;
document.querySelectorAll('.lang button').forEach(function(b){b.classList.toggle('on',b.dataset.k==want);b.setAttribute('aria-pressed',b.dataset.k==want?'true':'false')});var h1=document.querySelector('header [data-l='+l+'] h1');if(h1)document.title=h1.textContent.trim();try{localStorage.lang=want}catch(e){}if(want!=l&&!document.querySelector('.amnote')){var mn=document.querySelector('main');if(mn)mn.insertAdjacentHTML('beforebegin','<p class="amnote" lang="am">'+AMFB+'</p>')}
var fv=0;document.querySelectorAll('video:not(.hero)').forEach(function(v){if(v.closest('[data-l='+l+']')){if(!fv&&v.preload=='none')v.preload='metadata';fv=1}else{v.pause();if(v.networkState!=1)v.preload='none'}});
if(window.__rv)window.__rv()}
function seek(l,t){var v=document.getElementById('v_'+l);v.currentTime=t;v.play();return false}

/* ===== Оформление: иконки, цвет тревоги, рассвет, появление блоков (тексты страниц не меняются) ===== */
(function(){
var P={
info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7.5v.5"/>',
check:'<rect x="5" y="4" width="14" height="17" rx="2.5"/><path d="M9 4.5V3h6v1.5M8.5 11.5l2 2 4-4M8.5 17h7"/>',
pill:'<rect x="3.5" y="8.5" width="17" height="7" rx="3.5" transform="rotate(-35 12 12)"/><path d="M9.6 8.6l4.8 6.8"/>',
drop:'<path d="M12 3.5c3.2 4 5.5 7 5.5 10a5.5 5.5 0 0 1-11 0c0-3 2.3-6 5.5-10z"/>',
shower:'<path d="M4 20V8a4 4 0 0 1 8 0"/><path d="M9 8h6"/><path d="M11 12v1M14 12v1M17 12v1M12 16v1M15 16v1M18 16v1"/>',
cup:'<path d="M5 8h11v5a5 5 0 0 1-5 5h-1a5 5 0 0 1-5-5z"/><path d="M16 9.5h1.5a2.5 2.5 0 0 1 0 5H16M8 3.5v2M11 3.5v2"/>',
bag:'<rect x="4" y="7.5" width="16" height="12.5" rx="2.5"/><path d="M9 7.5V5.5a3 3 0 0 1 6 0v2"/>',
tag:'<rect x="3" y="8" width="18" height="8" rx="4"/><path d="M8 12h5"/>',
nosmoke:'<rect x="3" y="12" width="14" height="4" rx="1"/><path d="M19 12v4M17 6c0 2 2 2 2 4M3 3l18 18"/>',
bandage:'<rect x="2.5" y="8" width="19" height="8" rx="4" transform="rotate(-45 12 12)"/><path d="M10.5 10.5h.01M13.5 13.5h.01M13.5 10.5h.01M10.5 13.5h.01"/>',
heart:'<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.6 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/>',
people:'<circle cx="9" cy="8" r="3"/><path d="M3.5 19a5.5 5.5 0 0 1 11 0"/><circle cx="17" cy="9" r="2.3"/><path d="M15.5 14.2a4.5 4.5 0 0 1 5 4.8"/>',
image:'<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><circle cx="9" cy="10" r="1.8"/><path d="M20 16l-4.5-4.5L7 19.5"/>',
joint:'<circle cx="12" cy="8" r="3.5"/><path d="M12 11.5V21M7.5 5.5c-2 1-3 3-2.5 5M16.5 5.5c2 1 3 3 2.5 5"/>',
bone:'<path d="M8.5 15.5l7-7M6.2 13.2a2.2 2.2 0 1 0 2.6 3.6 2.2 2.2 0 1 0 2.6 2.6M17.8 10.8a2.2 2.2 0 1 0-2.6-3.6 2.2 2.2 0 1 0-2.6-2.6"/><path d="M14.5 8.5l-2-2M9.5 15.5l2 2"/>',
spine:'<rect x="9" y="2.5" width="6" height="3.6" rx="1.3"/><rect x="8.5" y="7.6" width="7" height="3.6" rx="1.3"/><rect x="8.5" y="12.8" width="7" height="3.6" rx="1.3"/><rect x="9" y="18" width="6" height="3.6" rx="1.3"/>',
sun:'<path d="M3 18h18M7 18a5 5 0 0 1 10 0M12 6v3M5.6 10.6l1.8 1.8M18.4 10.6l-1.8 1.8"/>',
shield:'<path d="M12 3l7.5 3v5.5c0 4.5-3.2 7.9-7.5 9.5-4.3-1.6-7.5-5-7.5-9.5V6z"/><path d="M12 8.5v4M12 15.5v.5"/>',
walk:'<circle cx="13" cy="4.5" r="2"/><path d="M10 21l2.5-6.5L15 17v4M8 11l3-3.5 3 1.5 2 3M12.5 14.5l-1-6"/>',
cal:'<rect x="4" y="5.5" width="16" height="15" rx="2.5"/><path d="M4 10h16M8.5 3.5v4M15.5 3.5v4"/>',
play:'<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M10.5 9.2v5.6l4.6-2.8z"/>',
book:'<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 1 6.5 18H20v3H6.5"/>',
alert:'<path d="M12 3.5l9.5 16.5h-19z"/><path d="M12 10v4.5M12 17.2v.3"/>',
phone:'<path d="M6.5 3.5h3l1.5 4.5-2 1.3a10.5 10.5 0 0 0 5.7 5.7l1.3-2 4.5 1.5v3a2 2 0 0 1-2 2A16.5 16.5 0 0 1 4.5 5.5a2 2 0 0 1 2-2z"/>',
hosp:'<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M12 8v8M8 12h8"/>',
leaf:'<path d="M5 19c0-8 5-13 14-14 0 9-5 14-13 14z"/><path d="M5 19l7-7"/>'};
function ic(n){return '<span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'+(P[n]||P.info)+'</svg></span>'}
var R=[
[/^Call 101/,'phone','danger'],[/right away|immediately|urgent/i,'alert','danger'],[/same day|tell the ward/i,'phone','warn'],[/is normal/i,'heart','calm'],[/^Video/,'play'],[/sources/i,'book'],[/[Mm]edicine|Clexane/,'pill'],[/[Dd]rain/,'drop'],[/wash with|[Ww]ipes|[Ss]kin|[Ss]hower/,'shower'],[/^Food/,'cup'],[/bring/,'bag'],[/wristband/,'tag'],[/[Ss]moking/,'nosmoke'],[/wound/i,'bandage'],[/delirium/,'people'],[/X-ray|looks like/,'image'],[/implant|joint|replacement|anterior approach/i,'joint'],[/complications|risk/i,'shield'],[/[Mm]ovements/,'walk'],[/[Pp]repar/,'check'],[/[Aa]fter surgery|recover|discharge/,'sun'],[/fracture/i,'bone'],[/emergency department to/,'hosp'],[/^(What|Who)/,'info'],[/^When/,'cal'],[/waiting|Modern|Types/,'leaf'],
[/101/,'phone','danger'],
[/срочн|немедленно|בדחיפות|דחופה|(^|\s)מיד|فور|عاجل/i,'alert','danger'],
[/в тот же день|באותו יום|اليوم نفسه/,'phone','warn'],
[/Когда сообщить|מתי להודיע|متى تبلغون/,'phone','warn'],
[/нормально|תקין|طبيعي/,'heart','calm'],
[/Видео|סרטון|فيديو/,'play'],[/источник|מקורות|مصادر/,'book'],
[/Лекарств|лекарств|תרופות|أدوية|الأدوية|Клексан|קלקסן|كليكسان/,'pill'],
[/Дренаж|נקז|تصريف/,'drop'],[/Чем мыться|במה להתקלח|بماذا تستحمون|Салфетки|מגבונים|مناديل/,'shower'],[/кож|Душ|העור|מקלחת|الجلد|الاستحمام/,'shower'],
[/Еда|אוכל|الطعام/,'cup'],[/взять|להביא|تحضرون/,'bag'],[/браслет|צמיד|سوار/,'tag'],
[/Курени|עישון|التدخين/,'nosmoke'],[/Рана|הפצע|الجرح/,'bandage'],
[/делирий|דליריום|الهذيان/,'people'],[/рентген|רנטגן|الأشعة|выглядит|נראית|تبدو/,'image'],
[/Эндопротез|תותבת|صناعي/,'joint'],[/осложнен|סיבוכים|المضاعفات/,'shield'],
[/Движени|תנועות|الحركة/,'walk'],[/риск|הסיכון|الخطر/,'shield'],
[/Подготов|подготов|להתכונן|הכנה|التحضير|تستعدون/,'check'],
[/После|после|восстанав|выпис|אחרי|מחלימים|החלמה|השחרור|بعد|تتعاف|التعافي|الخروج/,'sun'],
[/сустав|מפרק|مفصل|доступ|גישה|المدخل/,'joint'],[/перелом|השבר|الكسر/,'bone'],
[/приёмного|מהמיון|الطوارئ إلى/,'hosp'],[/Что это|Что такое|Что происходит|Для кого|^מה |^מהי|למי|^ما |لمن/,'info'],[/Когда|מתי|متى/,'cal'],[/ожидани|ההמתנה|الانتظار|операция$|הניתוח כיום|العملية اليوم/,'leaf']];
function pick(t){for(var i=0;i<R.length;i++)if(R[i][0].test(t))return R[i];return [0,'info']}
document.querySelectorAll('section>h2').forEach(function(h){var r=pick(h.textContent);h.insertAdjacentHTML('afterbegin',ic(r[1]));if(r[2])h.parentNode.classList.add(r[2])});
var T=[[/^Joints/,'joint'],[/^Fractures/,'bone'],[/^Spine/,'spine'],[/^Preparing/,'check'],[/^After/,'sun'],[/101/,'alert'],[/^General/,'leaf'],[/Суставы|מפרקים|المفاصل/,'joint'],[/Перелом|שברים|الكسور/,'bone'],[/Позвоночник|עמוד השדרה|العمود الفقري/,'spine'],[/Подготовка|הכנה|التحضير/,'check'],[/После|אחרי|بعد/,'sun'],[/101/,'alert'],[/Общие|כלליים|عامة/,'leaf']];
document.querySelectorAll('h2.topich').forEach(function(h){for(var i=0;i<T.length;i++)if(T[i][0].test(h.textContent)){h.insertAdjacentHTML('afterbegin',ic(T[i][1]));break}});
var A=[[/postop/,'alert'],[/v=1/,'play'],[/thr|tkr/,'joint'],[/hip-fracture/,'bone'],[/kypho|lamin|fusion|spine/,'spine'],[/preop/,'check'],[/why-wait/,'leaf']];
document.querySelectorAll('a.op').forEach(function(a){var h=a.getAttribute('href'),n='info';for(var i=0;i<A.length;i++)if(A[i][0].test(h)){n=A[i][1];break}
a.innerHTML=ic(n)+'<span class="tx">'+a.innerHTML+'</span>';if(/postop/.test(h))a.classList.add('urgent')});
/* главная: рассвет + подзаголовок */
var hd=document.querySelector('header');
if(hd&&!document.querySelector('header .back')){
var tg={en:'Your surgery explained clearly, step by step',ru:'Понятно о вашей операции — шаг за шагом',he:'הסבר ברור על הניתוח שלכם — צעד אחר צעד',ar:'شرح واضح لعمليتكم — خطوة بخطوة',am:'የቀዶ ጥገናዎ ሂደት በቀላሉ፣ ደረጃ በደረጃ'};
hd.querySelectorAll('[data-l]').forEach(function(d){d.insertAdjacentHTML('beforeend','<p class="tag">'+tg[d.dataset.l]+'</p>')});
hd.querySelector('.lang').insertAdjacentHTML('beforebegin',heroSVG()+'<p class="herocap"><span data-l="am">እያንዳንዱ ሰው የሚያገግምበት ፍጥነት የተለየ ነው። የመራመጃ መሣሪያዎን መቼ መቀየር እንደሚችሉና ያለ መሣሪያ መቼ መራመድ እንደሚችሉ ከሐኪምዎ ወይም ከፊዚዮቴራፒ ባለሙያዎ ጋር ተስማሙ።</span><span data-l="en">Everyone recovers differently. Agree with your doctor or physiotherapist on when to change walking aids and when to walk without them.</span><span data-l="ru">Восстановление у каждого проходит по-разному. Переход между средствами опоры и ходьбу без них согласуйте с врачом или физиотерапевтом.</span><span data-l="he">ההחלמה שונה אצל כל אחד. את המעבר בין אמצעי העזר להליכה ואת ההליכה בלעדיהם תאמו עם הרופא או הפיזיותרפיסט.</span><span data-l="ar">يختلف التعافي من شخص لآخر. نسّقوا الانتقال بين وسائل المساعدة على المشي والمشي من دونها مع الطبيب أو أخصائي العلاج الطبيعي.</span></p>');startHero()}
function startHero(){var v=document.querySelector('video.hero');if(!v)return;v.muted=true;v.defaultMuted=true;var p=v.play();if(p&&p.catch)p.catch(function(){})}
function heroSVG(){var base=location.pathname.indexOf('/ops/')>-1?'../':'';
var red=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
if(red)return '<img class="hero hv" src="'+base+'media/video/hero_end.webp" width="720" height="360" alt="">';
return '<video class="hero hv" autoplay muted playsinline preload="auto" width="720" height="360" poster="'+base+'media/video/hero_start.webp" aria-hidden="true"><source src="'+base+'media/video/hero.webm" type="video/webm"><source src="'+base+'media/video/hero.mp4" type="video/mp4"></video>'}
/* мягкое появление */
var els=[].slice.call(document.querySelectorAll('main section,main a.op,main figure,main .soon,main .disc'));
els.forEach(function(e){e.classList.add('rv')});
var red=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
if(red||!('IntersectionObserver' in window)){els.forEach(function(e){e.classList.add('in')})}
else{var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}})},{rootMargin:'0px 0px -6% 0px'});
window.__rv=function(){els.forEach(function(e){if(!e.classList.contains('in'))io.observe(e)})};window.__rv();
setTimeout(function(){els.forEach(function(e){if(e.getBoundingClientRect().top<innerHeight)e.classList.add('in')})},60)}
})();

(function(){var b=document.querySelector('.lang button[data-k=am]');if(b&&document.querySelector('main [data-l=am]')&&/(\/|index\.html|-path\.html|sitemap\.html)$/.test(location.pathname))b.classList.add('amok')})();window.AMON=!!document.querySelector('.lang button[data-k=am]');var q=(location.hash.match(/lang=(ru|he|ar|en|am)/)||[])[1];if(q=='am'&&!window.AMON)q=null;setL(q||(function(){try{var v=localStorage.lang;return v=='am'&&!window.AMON?null:v}catch(e){}})()||'he');
(function(){if(!/[?&#]v=1/.test(location.search+location.hash))return;function go(){var l=document.body.className.split(' ')[0]||'he',e=document.getElementById('video_'+l);if(e)e.scrollIntoView({behavior:'smooth',block:'start'})}if(document.readyState=='loading')document.addEventListener('DOMContentLoaded',go);else go();setTimeout(go,400)})();
/* 04.11: duration on the video label */
document.querySelectorAll('.vtop').forEach(function(s){var v=s.querySelector('video'),d=s.querySelector('.vdur');if(!v||!d)return;function f(){if(!isFinite(v.duration))return;var t=Math.floor(v.duration),m=Math.floor(t/60),x=t%60;d.textContent='· '+m+':'+(x<10?'0':'')+x}v.addEventListener('loadedmetadata',f);f()});

/* 07.11: одновременно играет только одно видео */
document.addEventListener('play',function(e){var t=e.target;if(t.tagName!='VIDEO'||t.classList.contains('hero'))return;document.querySelectorAll('video:not(.hero)').forEach(function(v){if(v!==t&&!v.paused)v.pause()})},true);

/* 08.11: #lang=xx&to=s1 — прокрутка к разделу на нужном языке */
(function(){var m=location.hash.match(/to=([a-z0-9]+)/);if(!m)return;function go(){var l=document.body.className.split(' ')[0]||'he',e=document.getElementById(m[1]+'_'+l);if(e)e.scrollIntoView({block:'start'})}if(document.readyState=='loading')document.addEventListener('DOMContentLoaded',go);else go();setTimeout(go,500)})();

/* 08.11 (аудит): язык меняется при ручной смене #lang= без перезагрузки */
window.addEventListener('hashchange',function(){var q=(location.hash.match(/lang=(ru|he|ar|en|am)/)||[])[1];if(q=='am'&&!window.AMON)q=null;if(q&&q!=document.body.className.split(' ')[0])setL(q)});
/* 08.11 (аудит): «101» в тексте — кнопка звонка; в разделах тревоги — крупная красная кнопка */
(function(){
var CALL={ru:'Позвонить 101',he:'להתקשר ל־101',ar:'اتصلوا بـ 101',en:'Call 101',am:'ወደ 101 ይደውሉ'};
function wrap(root){var w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,null),list=[],n;
while(n=w.nextNode()){if(/(^|[^\d])101([^\d]|$)/.test(n.nodeValue)&&!n.parentNode.closest('a,button,header,h1,h2,h3'))list.push(n)}
list.forEach(function(t){var f=document.createDocumentFragment(),parts=t.nodeValue.split(/(101)/);parts.forEach(function(x,i){if(x==='101'&&!/\d$/.test(parts[i-1]||'')&&!/^\d/.test(parts[i+1]||'')){var a=document.createElement('a');a.href='tel:101';a.className='tel';a.textContent='101';f.appendChild(a)}else f.appendChild(document.createTextNode(x))});t.parentNode.replaceChild(f,t)})}
var m=document.querySelector('main');if(!m)return;wrap(m);
document.querySelectorAll('main section.danger').forEach(function(sec){if(!sec.querySelector('a.tel'))return;var d=sec.closest('[data-l]'),l=d?d.getAttribute('data-l'):'he';var b=document.createElement('a');b.href='tel:101';b.className='callbtn';b.innerHTML='<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/></svg><span>'+CALL[l]+'</span>';sec.appendChild(b)});
})();
/* фото страницы: шапка с фото, фото-обложка, прозрачный фон разделов, плавное появление */
(function(){
var pg=(location.pathname.match(/ops\/([a-z0-9-]+)\.html/)||[])[1];if(!pg||pg=='sitemap')return;
var OWN=['achilles-repair','admission','drain','after-surgery','breathing','cellulitis','cpe-vre','delirium','diabetic-foot','dressings','durotomy','falls','log-roll','osteosynthesis','pain','postop','pressure-sores','purulent-infection','shoulder-fracture','spine-other','swelling','thr-home','walker','why-wait','wrist-fracture','rehab','enoxaparin-injections'];
var SEC={'after-anaesthesia':'sec_after','shoulder-replacement':'p/sec_arm','thr':'sec_hip','thr-anterior':'sec_hip','hip-fracture':'sec_hip','tkr':'sec_knee','knee-arthroscopy':'sec_knee','rotator-cuff':'p/shoulder-fracture','ankle-fracture':'p/sec_leg','amputation':'sec_after','laminectomy':'sec_spine','fusion-discectomy':'sec_spine','kyphoplasty':'sec_spine','oxygen-sleep':'sec_after','preop':'sec_preop'};
var f=OWN.indexOf(pg)>=0?'p/'+pg:SEC[pg];if(!f)return;
var u='../media/img/'+f+'.webp';
document.body.style.setProperty('--ph','url("'+new URL(u,location.href).href+'")');document.body.classList.add('hasph');
var h=document.querySelector('header');if(h)h.classList.add('ph');
document.querySelectorAll('main>[data-l]').forEach(function(d){var fig=document.createElement('div');fig.className='phero';fig.innerHTML='<img src="'+u+'" alt="" width="1200" height="800" decoding="async">';d.prepend(fig)});
if('IntersectionObserver' in window&&!matchMedia('(prefers-reduced-motion: reduce)').matches){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});document.querySelectorAll('main section').forEach(function(s){s.classList.add('rv');io.observe(s)})}
})();
/* крупный шрифт (А+) — запоминается на этом устройстве */
(function(){try{document.querySelectorAll('header').forEach(function(h){if(h.querySelector('.back'))h.classList.add('tph')})}catch(e){}try{var on=localStorage.big==='1';if(on)document.body.classList.add('big');document.documentElement.classList.toggle('big',on);document.querySelectorAll('.lang').forEach(function(lg){var b=document.createElement('button');b.type='button';b.className='bigbtn';b.textContent='A+';b.setAttribute('aria-pressed',on?'true':'false');var AL={ru:'Увеличить текст',he:'הגדלת טקסט',ar:'تكبير النص',en:'Larger text'};var setAL=function(){var c=document.body.className.split(' ')[0];var x=AL[c]||AL.he;b.setAttribute('aria-label',x);b.title=x};setAL();new MutationObserver(setAL).observe(document.body,{attributes:true,attributeFilter:['class']});b.onclick=function(){var v=document.body.classList.toggle('big');document.documentElement.classList.toggle('big',v);b.setAttribute('aria-pressed',v?'true':'false');try{localStorage.big=v?'1':'0'}catch(e){}};lg.parentNode.insertBefore(b,lg.nextSibling)})}catch(e){}})();
/* обложки и миниатюры — фоном (background-size:cover): на iPhone/Telegram object-fit сплющивал фото (14.11) */
(function(){var L=document.querySelectorAll('.phero img,.th img,.card img,.regh img');if(!L.length)return;
var io='IntersectionObserver' in window?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){var s=e.target;s.style.backgroundImage='url("'+s.dataset.bg+'")';io.unobserve(s)}})},{rootMargin:'400px 0px'}):null;
L.forEach(function(im){var s=document.createElement('span');s.className='bgi';var a=im.getAttribute('alt');if(a){s.setAttribute('role','img');s.setAttribute('aria-label',a)}else s.setAttribute('aria-hidden','true');
s.dataset.bg=new URL(im.getAttribute('src'),location.href).href;im.parentNode.replaceChild(s,im);if(io)io.observe(s);else s.style.backgroundImage='url("'+s.dataset.bg+'")'})})();

/* 28.11 (аудит Gemini): на постере нарисована кнопка «▶ Видео · м:сс», а панель плеера её перекрывала. До запуска панель скрыта: клик/Enter по постеру — воспроизведение, затем обычные элементы управления */
(function(){var LB={ru:'Смотреть видео',he:'צפייה בסרטון',ar:'مشاهدة الفيديو',en:'Watch the video',am:'ቪዲዮ ይመልከቱ'};
document.querySelectorAll('video.vid[poster]').forEach(function(v){if(v.classList.contains('hero'))return;var d=v.closest('[data-l]'),l=d?d.getAttribute('data-l'):'he';
v.removeAttribute('controls');v.setAttribute('tabindex','0');v.setAttribute('role','button');v.setAttribute('aria-label',LB[l]||LB.he);v.style.cursor='pointer';
var done=0;function go(e){if(done)return;done=1;if(e&&e.preventDefault)e.preventDefault();v.controls=true;v.removeAttribute('role');v.removeAttribute('aria-label');v.style.cursor='';var p=v.play();if(p&&p.catch)p.catch(function(){})}
v.addEventListener('click',go);v.addEventListener('keydown',function(e){if(e.key=='Enter'||e.key==' ')go(e)});v.addEventListener('play',function(){if(!done){done=1;v.controls=true;v.removeAttribute('role');v.removeAttribute('aria-label');v.style.cursor=''}})})})();
/* 28.11: у каждого языкового блока — свой lang (правильные переносы hyphens:auto, озвучка экранного диктора) */
document.querySelectorAll('[data-l]').forEach(function(e){var l=e.getAttribute('data-l');if(l&&!e.lang)e.lang=l});

/* кнопка «пауза» для фонового ролика на главной (ролик 13 с, играет сам) */
(function(){var v=document.querySelector('video.hero');if(!v||v.parentNode.classList.contains('hvw'))return;
var T={ru:['Пауза','Смотреть'],he:['השהיה','הפעלה'],ar:['إيقاف مؤقت','تشغيل'],en:['Pause','Play'],am:['ለአፍታ አቁም','አጫውት']};
var w=document.createElement('div');w.className='hvw';v.parentNode.insertBefore(w,v);w.appendChild(v);
var b=document.createElement('button');b.type='button';b.className='hvp';w.appendChild(b);
function L(){var c=document.body.className.match(/\b(ru|he|ar|en|am)\b/);return T[c?c[1]:(document.documentElement.lang||'he').slice(0,2)]||T.he}
function draw(){var on=!v.paused&&!v.ended,t=L();b.innerHTML='<span aria-hidden="true">'+(on?'❚❚':'▶')+'</span> '+(on?t[0]:t[1]);b.setAttribute('aria-pressed',on?'false':'true')}
b.addEventListener('click',function(){if(v.paused||v.ended){var p=v.play();if(p&&p.catch)p.catch(function(){})}else v.pause()});
['play','pause','ended','playing'].forEach(function(e){v.addEventListener(e,draw)});
if(window.MutationObserver)new MutationObserver(draw).observe(document.body,{attributes:true,attributeFilter:['class']});
draw()})();
/* Главная: разделы свёрнуты, открываются по нажатию (04.12.2026) — чтобы пожилому человеку не листать 13 экранов */
(function(){var R=document.querySelectorAll('main section.reg[id^="r_"]');if(R.length<4)return;
function key(e){return e.id.replace(/_(ru|he|ar|en|am)$/,'')}
function set(k,on,only){for(var i=0;i<R.length;i++){var e=R[i],m=key(e)==k;if(m)e.classList[on?'add':'remove']('op');else if(only)e.classList.remove('op');var h=e.querySelector('.regh');if(h)h.setAttribute('aria-expanded',e.classList.contains('op')?'true':'false')}}
for(var i=0;i<R.length;i++){(function(e){e.classList.add('acc');var h=e.querySelector('.regh');if(!h)return;var n=e.querySelectorAll('a.pc').length;if(n){var c=document.createElement('span');c.className='regn';c.textContent=n;h.appendChild(c)}h.setAttribute('role','button');h.setAttribute('tabindex','0');h.setAttribute('aria-expanded','false');
function tg(){set(key(e),!e.classList.contains('op'),false)}
h.addEventListener('click',tg);h.addEventListener('keydown',function(v){if(v.key=='Enter'||v.key==' '){v.preventDefault();tg()}})})(R[i])}
function fromHash(){var m=location.hash.match(/^#(r_[a-z0-9]+)_(ru|he|ar|en|am)/);if(!m)return;set(m[1],true,true);var e=document.getElementById(m[0].slice(1));if(e)setTimeout(function(){e.scrollIntoView({block:'start'})},30)}
document.addEventListener('click',function(v){var a=v.target.closest&&v.target.closest('a[href^="#r_"]');if(!a)return;var m=a.getAttribute('href').match(/^#(r_[a-z0-9]+)_/);if(m)set(m[1],true,true)},true);
window.addEventListener('hashchange',fromHash);fromHash()})();

/* Страницы операций: подразделы внутри этапов свёрнуты, открываются по нажатию (04.12.2026). «Когда срочно обращаться» всегда открыт. */
(function(){var S=document.querySelectorAll('main .stage>section[id]');if(S.length<3)return;
function h2of(e){for(var c=e.firstElementChild;c;c=c.nextElementSibling)if(c.tagName=='H2')return c;return null}
function set(e,on){e.classList[on?'add':'remove']('op');var h=h2of(e);if(h)h.setAttribute('aria-expanded',on?'true':'false')}
var U=/срочно|когда (сообщить|обращаться|сказать|звонить)|сразу (сообщите|скажите)|urgent|emergency|when to |right away|immediately|מתי |דחוף|דחיפות|מיון|מייד|متى|فور|عاجل|طوارئ/i;
for(var i=0;i<S.length;i++){(function(e){var h=h2of(e);if(!h||/^(urg|u101|uer|uday)_/.test(e.id)||/(^| )(warn|key)( |$)/.test(e.className)||U.test(h.textContent)||(!/источник|sources|מקורות|مصادر/i.test(h.textContent)&&/(^|[^0-9.\/])101([^0-9]|$)/.test(e.textContent)))return;e.classList.add('sacc');h.setAttribute('role','button');h.setAttribute('tabindex','0');h.setAttribute('aria-expanded','false');
function tg(){set(e,!e.classList.contains('op'))}
h.addEventListener('click',tg);h.addEventListener('keydown',function(v){if(v.key=='Enter'||v.key==' '){v.preventDefault();tg()}})})(S[i])}
function reveal(id){var t=id&&document.getElementById(id);if(!t)return;var p=t.closest('section.sacc');if(p&&!p.classList.contains('op')){set(p,true);setTimeout(function(){t.scrollIntoView({block:'start'})},30)}}
function fromHash(){var m=location.hash.match(/^#([A-Za-z0-9_-]+)$/);if(m)reveal(m[1])}
document.addEventListener('click',function(v){var a=v.target.closest&&v.target.closest('a[href*="#"]');if(!a)return;var k=a.getAttribute('href').split('#')[1];if(k&&k.indexOf('=')<0)reveal(k)},true);
window.addEventListener('hashchange',fromHash);fromHash();
window.addEventListener('beforeprint',function(){for(var i=0;i<S.length;i++)if(S[i].classList.contains('sacc'))set(S[i],true)})})();

/* Длинные страницы без этапов (подготовка, после операции и др.): разделы свёрнуты, если их 8 и больше (04.12.2026). Всегда открыты: видео, «Главное», разделы «когда срочно/сообщить» и всё, где есть номер 101. */
(function(){if(document.querySelector('main .stage'))return;var B=document.querySelectorAll('main>div[data-l]'),U=/срочно|когда (сообщить|обращаться|сказать|звонить)|сразу (сообщите|скажите)|urgent|emergency|when to |right away|immediately|מתי |דחוף|דחיפות|מיון|מייד|متى|فور|عاجل|طوارئ/i,any=false;
function h2of(e){for(var c=e.firstElementChild;c;c=c.nextElementSibling)if(c.tagName=='H2')return c;return null}
function set(e,on){e.classList[on?'add':'remove']('op');var h=h2of(e);if(h)h.setAttribute('aria-expanded',on?'true':'false')}
for(var b=0;b<B.length;b++){var S=[],k=B[b].children;for(var i=0;i<k.length;i++)if(k[i].tagName=='SECTION'&&k[i].id&&h2of(k[i])&&!k[i].classList.contains('reg'))S.push(k[i]);if(S.length<8)continue;
for(var j=0;j<S.length;j++){(function(e){var h=h2of(e);var src=/источник|sources|מקורות|مصادر|المصادر/i.test(h.textContent);if(/^(urg|u101|uer|uday)_/.test(e.id)||/(^| )(vfirst|key|warn|seeprep)( |$)/.test(e.className)||U.test(h.textContent)||(!src&&(/(^|[^0-9.\/])101([^0-9]|$)/.test(e.textContent)||e.querySelector('a[href^="tel:"]'))))return;any=true;e.classList.add('sacc');h.setAttribute('role','button');h.setAttribute('tabindex','0');h.setAttribute('aria-expanded','false');
function tg(){set(e,!e.classList.contains('op'))}
h.addEventListener('click',tg);h.addEventListener('keydown',function(v){if(v.key=='Enter'||v.key==' '){v.preventDefault();tg()}})})(S[j])}}
if(!any)return;
function reveal(id){var t=id&&document.getElementById(id);if(!t)return;var p=t.closest('section.sacc');if(p&&!p.classList.contains('op')){set(p,true);setTimeout(function(){t.scrollIntoView({block:'start'})},30)}}
function fromHash(){var m=location.hash.match(/^#([A-Za-z0-9_-]+)$/);if(m)reveal(m[1])}
document.addEventListener('click',function(v){var a=v.target.closest&&v.target.closest('a[href*="#"]');if(!a)return;var q=a.getAttribute('href').split('#')[1];if(q&&q.indexOf('=')<0)reveal(q)},true);
window.addEventListener('hashchange',fromHash);fromHash();
window.addEventListener('beforeprint',function(){var s=document.querySelectorAll('section.sacc');for(var i=0;i<s.length;i++)set(s[i],true)})})();

/* Видео: до нажатия на странице стоит лёгкая обложка с большой кнопкой «Смотреть видео», сам плеер появляется только после нажатия (04.12.2026). Так видно, где видео, и прокрутка не дёргается. */
(function(){var LB={ru:'Смотреть видео',he:'צפייה בסרטון',ar:'مشاهدة الفيديو',en:'Watch the video',am:'ቪዲዮ ይመልከቱ'};
var V=document.querySelectorAll('video.vid[poster]');for(var i=0;i<V.length;i++){(function(v){if(v.classList.contains('hero')||v.parentNode.classList.contains('vfw'))return;
var d=v.closest('[data-l]'),l=d?d.getAttribute('data-l'):'he',w=document.createElement('div'),b=document.createElement('button'),im=document.createElement('img'),p=document.createElement('span');
w.className='vfw '+(v.classList.contains('v16')?'v16':'v9');w.style.aspectRatio=v.style.aspectRatio||((v.getAttribute('width')||9)+'/'+(v.getAttribute('height')||16));
b.type='button';b.className='vfb';b.setAttribute('aria-label',LB[l]||LB.he);
im.alt='';im.loading='lazy';im.decoding='async';im.width=v.getAttribute('width')||1080;im.height=v.getAttribute('height')||1920;im.src=v.getAttribute('poster');
p.className='vfp';p.innerHTML='<i aria-hidden="true"></i><b></b>';p.lastChild.textContent=LB[l]||LB.he;
b.appendChild(im);b.appendChild(p);v.parentNode.insertBefore(w,v);w.appendChild(b);w.appendChild(v);v.preload='none';
var on=0;function show(){if(on)return;on=1;w.classList.add('on');if(b.parentNode)w.removeChild(b);v.controls=true;v.removeAttribute('role');v.removeAttribute('aria-label');v.removeAttribute('tabindex');v.style.cursor=''}
b.addEventListener('click',function(){show();v.preload='auto';var q=v.play();if(q&&q.catch)q.catch(function(){});try{v.focus({preventScroll:true})}catch(e){}});
v.addEventListener('play',show)})(V[i])}})();

/* Голосовой поиск: перед первым использованием объяснить, куда уходит голос (приватность, 05.12.2026) */
(function(){var M={ru:['Голос распознаёт ваш браузер и может передать запись своему поставщику (Google, Apple). Не называйте имя, номер удостоверения и другие личные данные.','Понятно, говорить','Отмена'],he:['הדפדפן שלכם מזהה את הדיבור ועשוי להעביר את ההקלטה לספק שלו (Google,‏ Apple). אל תאמרו שם, מספר ת״ז או פרטים אישיים אחרים.','הבנתי, לדבר','ביטול'],ar:['يتعرّف متصفحكم على الصوت وقد يرسل التسجيل إلى مزوّده (Google، Apple). لا تذكروا الاسم أو رقم الهوية أو معلومات شخصية أخرى.','فهمت، تحدّث','إلغاء'],en:['Your browser recognises your voice and may send the recording to its provider (Google, Apple). Do not say your name, ID number or other personal details.','OK, speak','Cancel']};
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.gmic');if(!b||b._ok)return;try{if(localStorage.micok==='1')return}catch(_){}
e.preventDefault();e.stopImmediatePropagation();var c=document.body.className.match(/(^| )(ru|he|ar|en)( |$)/),t=M[c?c[2]:'he']||M.he;var host=b.closest('label')||b.parentNode;if(host.nextElementSibling&&host.nextElementSibling.classList.contains('micnote'))return;
var n=document.createElement('div');n.className='micnote';n.setAttribute('role','note');n.textContent=t[0];n.appendChild(document.createElement('br'));
var y=document.createElement('button');y.type='button';y.textContent=t[1];var x=document.createElement('button');x.type='button';x.className='no';x.textContent=t[2];n.appendChild(y);n.appendChild(x);host.insertAdjacentElement('afterend',n);y.focus();
y.onclick=function(){try{localStorage.micok='1'}catch(_){}n.remove();b._ok=1;b.click()};x.onclick=function(){n.remove();b.focus()}},true)})();

/* Полоса «Срочно» вверху страницы: кнопка 101 и ссылка на раздел срочной помощи (аудит 05.12.2026) */
(function(){if(!/\/ops\//.test(location.pathname)||/(sitemap|research|about)\.html/.test(location.pathname))return;
var T={ru:['Позвонить 101','Когда срочно: 101 или приёмное'],he:['חיוג 101','מתי דחוף: 101 או חדר מיון'],ar:['اتصال 101','متى يكون الأمر عاجلًا: 101 أو الطوارئ'],en:['Call 101','When it is urgent: 101 or the ER']},
U=/срочно|когда (сообщить|обращаться|сказать|звонить)|urgent|emergency|when to get|when to seek|מתי |דחוף|דחיפות|متى|عاجل|طوارئ|101/i;
document.querySelectorAll('main>div[data-l]').forEach(function(b){var l=b.getAttribute('data-l'),t=T[l];if(!t||b.querySelector('.sosbar'))return;var tg=null,S=b.querySelectorAll('section[id]');
for(var i=0;i<S.length&&!tg;i++){var e=S[i];if(/(^| )(vfirst|key)( |$)/.test(e.className))continue;var h=e.querySelector('h2');if(/^(urg|u101|uer)_/.test(e.id)||(h&&U.test(h.textContent)&&!/источник|sources|מקורות|مصادر/i.test(h.textContent)))tg=e}
var d=document.createElement('div');d.className='sosbar';d.innerHTML='<a class="call" href="tel:101">'+t[0]+'</a>'+(tg?'<a class="go" href="#'+tg.id+'">'+t[1]+'</a>':'');b.insertBefore(d,b.firstChild)})})();

/* 06.12.2026: обложки видео-карточек — название темы на картинке и значок «▶ время», чтобы было сразу видно, что это видео и о чём оно */
(function(){var A=document.querySelectorAll('a.pc.vd');for(var i=0;i<A.length;i++){var a=A[i],th=a.querySelector('.th'),pt=a.querySelector('.pt'),ch=a.querySelector('.chip');if(!th||!pt||th.querySelector('.cov'))continue;
var full=pt.textContent.replace(/\s+/g,' ').trim(),m=full.match(/^(.{4,}?)(?::\s+|\s+—\s+)(.+)$/),short=m?m[1]:full,rest=m?m[2]:'';
var c=document.createElement('span');c.className='cov';c.setAttribute('aria-hidden','true');var t=document.createElement('span');t.className='ctt'+(/\S{14,}/.test(short)||short.length>44?' lw':'');t.textContent=short.replace(/[A-Za-zА-Яа-яЁё]{14,}/g,function(w){return w.replace(/([аеёиоуыэюяaeiouy])(?=[^аеёиоуыэюяaeiouyьъй]{1,2}[аеёиоуыэюяaeiouy])/gi,function(x,v,o){return o>2&&o<w.length-3?v+'­':v})});c.appendChild(t);
var im=th.querySelector('img'),bg=th.querySelector('.bgi'),src=(im&&im.getAttribute('src'))||(bg&&bg.getAttribute('data-bg'))||'';
var BK=' acdf_ar acdf_en acdf_he acdf_ru admv_ar admv_en admv_he admv_ru anest_ar anest_en anest_he anest_ru ankle_ar ankle_en ankle_he ankle_ru arth_ar arth_en arth_he arth_ru breath_ar breath_en breath_he breath_ru cpe_ar cpe_en cpe_he cpe_ru cuff_ar cuff_en cuff_he cuff_ru delir_ar delir_en delir_he delir_ru dfv_ar dfv_en dfv_he dfv_ru drain_ar drain_en drain_he drain_ru dress_ar dress_en dress_he dress_ru dura_ar dura_en dura_he dura_ru enox_ar enox_en enox_he enox_ru fusion_ar fusion_en fusion_he fusion_ru hipfxv_ar hipfxv_en hipfxv_he hipfxv_ru kyphoplasty_ar kyphoplasty_en kyphoplasty_he kyphoplasty_ru laminectomy_ar laminectomy_en laminectomy_he laminectomy_ru logroll_ar logroll_en logroll_he logroll_ru o2_ar o2_en o2_he o2_ru opday_ar opday_en opday_he opday_ru osteo_ar osteo_en osteo_he osteo_ru pain_ar pain_en pain_he pain_ru piv_ar piv_en piv_he piv_ru postop_ar postop_en postop_he postop_ru preopv_ar preopv_en preopv_he preopv_ru rehabv_ar rehabv_en rehabv_he rehabv_ru shoulder_ar shoulder_en shoulder_he shoulder_ru shrepl_ar shrepl_en shrepl_he shrepl_ru spinelong_ar spinelong_en spinelong_he spinelong_ru spinimp_ar spinimp_en spinimp_he spinimp_ru stage_ar stairs_ar stairs_en stairs_he stairs_ru thr2v_ar thr2v_en thr2v_he thr2v_ru thr3av_ar thr3av_en thr3av_he thr3av_ru thr3bv_ar thr3bv_en thr3bv_he thr3bv_ru thr_anterior_ar thr_anterior_en thr_anterior_he thr_anterior_ru tibplat_ar tibplat_en tibplat_he tibplat_ru tkr_ar tkr_en tkr_he tkr_ru wait_ar wait_en wait_he wait_ru ',bn=(src.match(/video\/t\/([^.\/?]+)\.jpg/)||[])[1];if(!bn||BK.indexOf(' '+bn+' ')<0){var d=ch&&ch.textContent.match(/\d+:\d\d/);var b=document.createElement('span');b.className='cbd';b.innerHTML='<i></i>'+(d?d[0]:'');c.appendChild(b)}
th.appendChild(c);th.classList.add('hascov');
if(short.length>34){pt.classList.add('psub')}else if(rest){pt.textContent=rest.charAt(0).toUpperCase()+rest.slice(1);pt.classList.add('psub')}else pt.classList.add('vh');a.setAttribute('aria-label',full+(ch?' · '+ch.textContent:''))}})();
(function(){var B=document.querySelectorAll('main>div[data-l]');for(var i=0;i<B.length;i++)if(!B[i].lang)B[i].lang=B[i].getAttribute('data-l')})();

(function(){try{var m=location.pathname.match(/([\w-]+)\.html$/),pg=m?m[1]:'index';if(pg=='about'||pg=='sitemap')return;var pre=/\/ops\//.test(location.pathname)?'../':'';var T={ru:'QR-код этой страницы',he:'קוד QR של הדף הזה',ar:'رمز QR لهذه الصفحة',en:'QR code for this page'},S={ru:'Наведите камеру телефона, чтобы открыть эту страницу на своём телефоне. Печатается вместе со страницей.',he:'כוונו את מצלמת הטלפון כדי לפתוח את הדף הזה בטלפון שלכם. מודפס יחד עם הדף.',ar:'وجّهوا كاميرا الهاتف لفتح هذه الصفحة على هاتفكم. تُطبع مع الصفحة.',en:'Point a phone camera at it to open this page on that phone. It prints with the page.'};var h='<section class="pageqr" aria-label="QR">';['ru','he','ar','en'].forEach(function(L){h+='<div data-l="'+L+'" lang="'+L+'"'+(L=='he'||L=='ar'?' dir="rtl"':'')+'><img src="'+pre+'qr/page/'+pg+'_'+L+'.svg" width="132" height="132" loading="lazy" alt="'+T[L]+'"><div><b>'+T[L]+'</b><p>'+S[L]+'</p></div></div>'});h+='</section>';var mn=document.querySelector('main');if(mn)mn.insertAdjacentHTML('afterend',h)}catch(e){}})();
