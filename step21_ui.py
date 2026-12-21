import os
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server")
ST = os.path.join(S, "static"); T = os.path.join(S, "templates")
os.makedirs(ST, exist_ok=True); os.makedirs(T, exist_ok=True)
HEAD = '<link rel="stylesheet" href="/static/ui.css"><!--ui-v2-->\n<script src="/static/ui.js" defer></script>\n<meta name="theme-color" content="#4f46e5">\n'

open(os.path.join(ST, "ui.css"), "w", encoding="utf-8").write(r'''/* OfflineShiksha Design System v2 */
:root{--bg:#f5f6fb;--sf:#fff;--sf2:#f8f9fd;--tx:#0d1220;--mu:#667085;--ln:#e6e8f0;
--br:#4f46e5;--br2:#7c3aed;--brs:#eef0ff;--ok:#0a8754;--oks:#e8f7ef;--wn:#b45309;--wns:#fdf4e3;
--bd:#dc2653;--bds:#fdecef;--r:20px;--rs:14px;--tb:rgba(255,255,255,.86);
--sh:0 1px 2px rgba(16,24,40,.05),0 12px 32px -16px rgba(16,24,40,.18);
--shl:0 2px 6px rgba(16,24,40,.07),0 28px 56px -28px rgba(16,24,40,.30);
--gd:linear-gradient(135deg,#4f46e5 0%,#7c3aed 52%,#c026d3 100%);
--ft:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans","Noto Sans Devanagari",sans-serif}
[data-theme=dark]{--bg:#0a0e1c;--sf:#131a2e;--sf2:#0f1526;--tx:#e8ecf8;--mu:#98a2b8;--ln:#252e48;
--brs:#1d2440;--oks:#07271c;--wns:#2b1d06;--bds:#2b0d16;--tb:rgba(13,18,32,.86);
--sh:0 1px 2px rgba(0,0,0,.5),0 16px 40px -20px rgba(0,0,0,.7)}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--tx);font-family:var(--ft);line-height:1.55;
-webkit-font-smoothing:antialiased;padding:76px 0 48px;font-size:16px}
.wrap{max-width:680px;margin:0 auto;padding:0 16px}
.wrap.wide{max-width:1180px}
h1{font-size:clamp(26px,4.4vw,38px);font-weight:800;letter-spacing:-.035em;margin:0 0 4px}
h2{font-size:17px;font-weight:700;letter-spacing:-.015em;margin:0 0 14px}
h3{font-size:15px;font-weight:700;margin:0 0 8px}
p{margin:0 0 10px}.sub{color:var(--mu);font-size:14px}
a{color:var(--br);text-decoration:none}a:hover{text-decoration:underline}
/* top bar */
.ui-topbar{position:fixed;inset:0 0 auto 0;height:64px;display:flex;align-items:center;gap:12px;padding:0 16px;
background:var(--tb);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);border-bottom:1px solid var(--ln);z-index:60}
.ui-brand{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:-.02em;font-size:16.5px;white-space:nowrap}
.ui-logo{width:36px;height:36px;border-radius:11px;background:var(--gd);display:grid;place-items:center;color:#fff;
box-shadow:0 10px 20px -10px rgba(79,70,229,.8);flex:0 0 auto}
.ui-nav{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none;margin-left:auto;padding:4px}
.ui-nav::-webkit-scrollbar{display:none}
.ui-nav a{padding:8px 14px;border-radius:999px;color:var(--mu);font-weight:600;font-size:13.5px;white-space:nowrap}
.ui-nav a:hover{color:var(--tx);background:var(--sf2);text-decoration:none}
.ui-nav a.active{background:var(--brs);color:var(--br)}
.ui-btn{width:40px;height:40px;border-radius:12px;border:1px solid var(--ln);background:var(--sf);color:var(--tx);
display:grid;place-items:center;cursor:pointer;flex:0 0 auto}
.ui-dot{width:10px;height:10px;border-radius:50%;background:var(--ok);box-shadow:0 0 0 4px var(--oks);flex:0 0 auto}
.ui-dot.off{background:var(--bd);box-shadow:0 0 0 4px var(--bds)}
@media(max-width:760px){.ui-nav{display:none}}
/* cards */
.card{background:var(--sf);border:1px solid var(--ln);border-radius:var(--r);box-shadow:var(--sh);
padding:22px;margin-bottom:16px;transition:box-shadow .25s,transform .25s}
.card:hover{box-shadow:var(--shl);transform:translateY(-2px)}
.card.plain:hover{transform:none;box-shadow:var(--sh)}
.hero{background:var(--gd);border:none;color:#fff;padding:30px 24px}
.hero h1,.hero p{color:#fff}.hero .sub{color:rgba(255,255,255,.85)}
.stack{display:flex;flex-direction:column;gap:10px}
.grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));align-items:start}
.tiles{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));margin-bottom:16px}
.tile{background:var(--sf);border:1px solid var(--ln);border-radius:var(--rs);padding:16px 18px;box-shadow:var(--sh)}
.tile b{display:block;font-size:30px;font-weight:800;letter-spacing:-.03em;background:var(--gd);
-webkit-background-clip:text;background-clip:text;color:transparent}
.tile span{font-size:12px;font-weight:700;color:var(--mu);text-transform:uppercase;letter-spacing:.06em}
/* buttons */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;width:100%;padding:14px 18px;border:none;
border-radius:var(--rs);background:var(--gd);color:#fff;font:inherit;font-weight:700;cursor:pointer;
box-shadow:0 12px 24px -12px rgba(79,70,229,.7);transition:transform .15s,filter .15s}
.btn:hover{transform:translateY(-1px);filter:brightness(1.06)}.btn:active{transform:scale(.98)}
.btn.ghost{background:var(--sf2);color:var(--tx);border:1px solid var(--ln);box-shadow:none}
.btn.warn{background:var(--wns);color:var(--wn);border:1px solid var(--wn);box-shadow:none}
.btn.danger{background:var(--bd);box-shadow:none}
.btn.sm{width:auto;padding:9px 14px;font-size:13.5px;border-radius:10px}
button{font:inherit}
:focus-visible{outline:3px solid rgba(79,70,229,.5);outline-offset:2px;border-radius:8px}
/* forms */
input,select,textarea{width:100%;background:var(--sf2);color:var(--tx);border:1.5px solid var(--ln);
border-radius:var(--rs);padding:13px 15px;font:inherit;transition:border-color .2s,box-shadow .2s}
input:focus,select:focus,textarea:focus{border-color:var(--br);box-shadow:0 0 0 4px rgba(79,70,229,.15);outline:none}
label{display:block;font-size:12.5px;font-weight:700;color:var(--mu);margin:0 0 6px;letter-spacing:.02em}
.seg{display:flex;background:var(--sf2);border:1px solid var(--ln);border-radius:999px;padding:4px;gap:4px}
.seg button{flex:1;border:none;background:transparent;border-radius:999px;padding:10px;color:var(--mu);font-weight:700;cursor:pointer}
.seg button.on{background:var(--gd);color:#fff}
/* tables + lists */
table{width:100%;border-collapse:collapse;font-size:14px}
th{color:var(--mu);text-transform:uppercase;font-size:11px;letter-spacing:.08em;text-align:left;padding:8px 10px}
td{padding:12px 10px;border-bottom:1px solid var(--ln)}
tr:last-child td{border-bottom:none}tr:hover td{background:var(--sf2)}
.row{display:flex;align-items:center;gap:12px;padding:13px 15px;border:1px solid var(--ln);border-radius:var(--rs);
background:var(--sf);cursor:pointer;transition:border-color .2s,transform .12s;text-align:left;width:100%;font:inherit;color:var(--tx)}
.row:hover{border-color:var(--br);transform:translateX(3px)}
.row b{font-size:15px}.row .sub{margin:0}
/* badges */
.chip{display:inline-flex;align-items:center;gap:5px;padding:4px 11px;border-radius:999px;font-size:12px;font-weight:700}
.chip.br{background:var(--brs);color:var(--br)}.chip.ok{background:var(--oks);color:var(--ok)}
.chip.bd{background:var(--bds);color:var(--bd)}.chip.wn{background:var(--wns);color:var(--wn)}
.chip.mu{background:var(--sf2);color:var(--mu);border:1px solid var(--ln)}
/* quiz */
.opt{display:block;width:100%;text-align:left;border:1.5px solid var(--ln);background:var(--sf);border-radius:var(--rs);
padding:15px 17px;margin-bottom:10px;font-size:16px;font-weight:600;color:var(--tx);cursor:pointer;
transition:border-color .2s,background .2s,transform .12s}
.opt:hover{border-color:var(--br);background:var(--brs);transform:translateX(3px)}
.opt.sel{border-color:var(--br);background:var(--brs);box-shadow:0 0 0 4px rgba(79,70,229,.15)}
.mcbox{background:var(--bds);border-left:4px solid var(--bd);border-radius:12px;padding:16px;margin-top:14px}
.mcbox h3{color:var(--bd)}.okbox{background:var(--oks);border-left:4px solid var(--ok);border-radius:12px;padding:16px;margin-top:14px}
.okbox h3{color:var(--ok)}
/* bars */
.bar{height:9px;background:var(--ln);border-radius:999px;overflow:hidden}
.fill{height:100%;background:var(--gd);border-radius:999px;transition:width .6s cubic-bezier(.2,.7,.3,1)}
.hm{display:grid;grid-template-columns:110px 1fr 34px;gap:10px;align-items:center;margin-bottom:6px}
.hm .act{grid-column:1/-1;font-size:12.5px;color:var(--mu);margin:-2px 0 8px}
/* status pills */
.pillrow{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:14px}
.empty{color:var(--mu);font-size:14px;padding:8px 0}
.hide{display:none!important}
.assign{border:1.5px solid var(--wn);background:var(--wns)}
.assign .tagline{font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--wn);margin-bottom:6px}
.ai{border:1.5px solid var(--br)}
.aitxt{margin-top:14px;padding:16px;background:var(--sf2);border-radius:12px;border-left:4px solid var(--br);white-space:pre-wrap;font-size:15px}
/* toast + motion */
.ui-toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:var(--tx);color:var(--bg);
padding:13px 22px;border-radius:999px;font-weight:700;box-shadow:var(--shl);z-index:99;animation:rise .3s both}
@keyframes rise{from{opacity:0;transform:translate(-50%,10px)}to{opacity:1;transform:translate(-50%,0)}}
@keyframes cardin{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
body.ui-ready .card,body.ui-ready .tile{animation:cardin .45s cubic-bezier(.2,.7,.3,1) both}
body.ui-ready .grid>.card:nth-child(2),body.ui-ready .tiles>.tile:nth-child(2){animation-delay:.05s}
body.ui-ready .grid>.card:nth-child(3),body.ui-ready .tiles>.tile:nth-child(3){animation-delay:.1s}
body.ui-ready .grid>.card:nth-child(4),body.ui-ready .tiles>.tile:nth-child(4){animation-delay:.15s}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@media print{.ui-topbar,.ui-toast,.btn{display:none!important}body{padding:0;background:#fff}}
''')

open(os.path.join(ST, "ui.js"), "w", encoding="utf-8").write(r'''(function(){
var d=document,r=d.documentElement;
var pref=localStorage.getItem("os-theme")||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light");
r.setAttribute("data-theme",pref);
function meta(){var m=d.querySelector('meta[name=theme-color]');if(m)m.setAttribute("content",pref==="dark"?"#0a0e1c":"#4f46e5");}
meta();
if(!d.getElementById("ui-topbar")){
 var L=[["/","Dashboard"],["/learn","Library"],["/student","Student"],["/review","Review"],["/author","Author"],["/delta","Updates"],["/bench","Device Lab"]];
 var nav=L.map(function(x){return '<a href="'+x[0]+'"'+(location.pathname===x[0]?' class="active"':'')+'>'+x[1]+"</a>";}).join("");
 var b=d.createElement("header");b.id="ui-topbar";b.className="ui-topbar";
 b.innerHTML='<span class="ui-brand"><span class="ui-logo"><svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><path d="M2 4h7a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H2z"/><path d="M22 4h-7a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h8z"/></svg></span>OfflineShiksha</span><nav class="ui-nav">'+nav+'</nav><span class="ui-dot" id="ui-net" title="online"></span><button class="ui-btn" id="ui-theme" aria-label="Toggle theme"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>';
 d.body.prepend(b);
 d.getElementById("ui-theme").onclick=function(){pref=(r.getAttribute("data-theme")==="dark")?"light":"dark";r.setAttribute("data-theme",pref);localStorage.setItem("os-theme",pref);meta();};
 var dot=d.getElementById("ui-net");
 function net(){var on=navigator.onLine;dot.className="ui-dot"+(on?"":" off");dot.title=on?"online":"offline";}
 addEventListener("online",net);addEventListener("offline",net);net();
}
window.uiToast=function(m){var t=d.createElement("div");t.className="ui-toast";t.textContent=m;d.body.appendChild(t);setTimeout(function(){t.remove();},3000);};
requestAnimationFrame(function(){d.body.classList.add("ui-ready");});
})();
''')

# ---------------- STUDENT APP (mobile-first) ----------------
open(os.path.join(T, "student.html"), "w", encoding="utf-8").write(HEAD + r'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<link rel="manifest" href="/manifest.webmanifest"><link rel="apple-touch-icon" href="/static/icon-192.png">
<title>OfflineShiksha · Student</title></head><body>
<main class="wrap">
 <section id="login" class="card hero">
  <h1>OfflineShiksha</h1>
  <p class="sub">Learn without internet. Your class, your language, your pace.</p>
  <div style="margin:18px 0 6px"><label style="color:rgba(255,255,255,.85)">Student code</label>
   <input id="stu" value="STU011" style="background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.35);color:#fff"></div>
  <div style="margin-bottom:16px"><label style="color:rgba(255,255,255,.85)">Your class</label>
   <select id="grade-select" style="background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.35);color:#fff">
    <option value="6">Class 6</option><option value="7" selected>Class 7</option><option value="8">Class 8</option></select></div>
  <button class="btn" style="background:#fff;color:#4f46e5;box-shadow:none" onclick="start()">Enter classroom</button>
  <button class="btn ghost" style="background:rgba(255,255,255,.14);color:#fff;border-color:rgba(255,255,255,.35)" onclick="warm()">Save lessons for offline</button>
  <button class="btn ghost hide" id="inst" style="background:rgba(255,255,255,.14);color:#fff;border-color:rgba(255,255,255,.35)" onclick="install()">Install app on this phone</button>
 </section>

 <section id="picker" class="hide">
  <div id="as-banner" class="card assign hide">
   <div class="tagline">Teacher's assignment</div>
   <b id="as-title"></b><p class="sub" id="as-msg" style="margin:6px 0 12px"></p>
   <button class="btn" style="background:var(--wn);box-shadow:none" onclick="openAs()">Start assignment</button>
  </div>
  <div class="card plain"><h2>Choose a lesson</h2><div id="pick-list" class="stack"></div></div>
 </section>

 <section id="app" class="hide">
  <div class="pillrow">
   <span class="chip ok" id="net">online</span>
   <span class="chip bd" id="pend">0 pending</span>
   <button class="btn sm ghost" style="margin-left:auto" onclick="flush()">Sync with teacher</button>
  </div>
  <div class="seg" style="margin-bottom:14px">
   <button id="ben" class="on" onclick="setLang('en')">English</button>
   <button id="bhi" onclick="setLang('hi')">हिंदी</button>
  </div>
  <div class="card plain" id="lesson"><h2 id="lt">Loading…</h2><p id="lx" style="font-size:16px"></p>
   <button class="btn" onclick="showQuiz()">Start quiz</button></div>
  <div class="card plain hide" id="quizcard"><h2 id="qq"></h2><div id="qo"></div>
   <button class="btn hide" id="sub" onclick="check()">Submit answer</button></div>
  <div class="card plain hide" id="fb"><div id="fbc"></div>
   <button class="btn hide" id="next" onclick="next()">Next concept</button>
   <button class="btn warn" style="margin-top:8px" onclick="flag()">Flag confusing item</button></div>
  <div class="card plain ai"><h2>Ask the AI tutor</h2>
   <p class="sub">Answers only from your verified lesson. Off-syllabus questions are refused.</p>
   <textarea id="aq" rows="3" placeholder="Why do we need LCM? / LCM की क्यों जरूरत है?"></textarea>
   <button class="btn" id="abtn" onclick="askAI()" style="margin-top:10px">Ask</button>
   <div id="ar" class="aitxt hide"></div></div>
 </section>
</main>
<script>
if('serviceWorker' in navigator){navigator.serviceWorker.register('/sw.js').catch(function(){});}
var deferred=null;addEventListener('beforeinstallprompt',function(e){e.preventDefault();deferred=e;document.getElementById('inst').classList.remove('hide');});
function install(){if(deferred){deferred.prompt();deferred=null;}}
var QK='os_queue_v1',CK='os_capsule_v1';
var cap=null,lang='en',code='STU011',ci=0,cq=null,sel=-1,mode='main',cqR=null,ALL=[],curId=null,asCap=null;
function show(i){document.getElementById(i).classList.remove('hide');}
function hide(i){document.getElementById(i).classList.add('hide');}
function net(){var o=navigator.onLine,e=document.getElementById('net');e.textContent=o?'online':'offline';e.className='chip '+(o?'ok':'bd');}
addEventListener('online',function(){net();flush();});addEventListener('offline',net);net();
function queue(u,d){var q=JSON.parse(localStorage.getItem(QK)||'[]');q.push({url:u,d:d});localStorage.setItem(QK,JSON.stringify(q));pend();}
function pend(){var n=JSON.parse(localStorage.getItem(QK)||'[]').length;document.getElementById('pend').textContent=n+' pending';}
async function flush(){var q=JSON.parse(localStorage.getItem(QK)||'[]');if(!q.length)return;var left=[],sent=0;
 for(var i=0;i<q.length;i++){try{var fd=new FormData();for(var k in q[i].d)fd.append(k,q[i].d[k]);
  var r=await fetch(q[i].url,{method:'POST',body:fd});if(r.ok)sent++;else left.push(q[i]);}catch(e){left.push(q[i]);}}
 localStorage.setItem(QK,JSON.stringify(left));pend();if(sent)uiToast('Synced '+sent+' to teacher');}
setInterval(flush,15000);pend();
async function fetchAll(){try{ALL=await (await fetch('/api/capsules')).json();}catch(e){ALL=[];}}
function grade(){return localStorage.getItem('os_grade')||'7';}
async function start(){
 code=document.getElementById('stu').value||'STU011';
 localStorage.setItem('os_grade',document.getElementById('grade-select').value);
 hide('login');await fetchAll();fetchAs();renderPicker();show('picker');
}
function renderPicker(){
 var list=ALL.filter(function(c){return String(c.grade)===grade();});
 var h=list.map(function(c){return '<button class="row" onclick="pick(\''+c.id+'\')"><div><b>'+c.title_en+'</b> · '+c.title_hi+
  '<div class="sub">'+c.subject+' · Class '+c.grade+'</div></div><span class="chip br" style="margin-left:auto">Open</span></button>';}).join('');
 document.getElementById('pick-list').innerHTML=h||'<p class="empty">No lessons for this class yet.</p>';
}
async function fetchAs(){try{var a=await (await fetch('/api/assignments?grade='+grade())).json();
 if(a.length){asCap=a[0].capsule_id;document.getElementById('as-title').textContent=a[0].title;
  document.getElementById('as-msg').textContent=a[0].msg;show('as-banner');}}catch(e){}}
function openAs(){if(asCap)pick(asCap);}
async function pick(id){
 curId=id;hide('picker');show('app');
 try{cap=await (await fetch('/api/capsules/'+id+'/content')).json();localStorage.setItem(CK+'_'+id,JSON.stringify(cap));}
 catch(e){var s=localStorage.getItem(CK+'_'+id);if(s)cap=JSON.parse(s);}
 ci=0;load();
}
async function warm(){await fetchAll();var g=grade(),n=0;
 for(var i=0;i<ALL.length;i++){if(String(ALL[i].grade)!==g)continue;
  try{var c=await (await fetch('/api/capsules/'+ALL[i].id+'/content')).json();localStorage.setItem(CK+'_'+ALL[i].id,JSON.stringify(c));n++;}catch(e){}}
 uiToast(n?('Saved '+n+' lessons offline'):'Could not reach teacher hub');}
function setLang(l){lang=l;document.getElementById('ben').className=l==='en'?'on':'';document.getElementById('bhi').className=l==='hi'?'on':'';load();if(cq)render();}
function load(){if(!cap){document.getElementById('lt').textContent='No lesson saved. Connect to the teacher hub once.';return;}
 if(ci>=cap.concepts.length){document.getElementById('lt').textContent='Capsule complete 🎉';document.getElementById('lx').textContent='Great work. Ask your teacher for the next lesson.';show('lesson');hide('quizcard');hide('fb');return;}
 var c=cap.concepts[ci],l=null;for(var i=0;i<cap.lessons.length;i++)if(cap.lessons[i].concept_id===c.id)l=cap.lessons[i];
 document.getElementById('lt').textContent=c['title_'+lang];document.getElementById('lx').textContent=l['text_'+lang];
 show('lesson');hide('quizcard');hide('fb');}
function showQuiz(){var c=cap.concepts[ci];cq=null;for(var i=0;i<cap.quizzes.length;i++)if(cap.quizzes[i].concept_id===c.id)cq=cap.quizzes[i];
 mode='main';sel=-1;render();hide('lesson');show('quizcard');}
function render(){var q=mode==='main'?cq:cqR;document.getElementById('qq').textContent=q['question_'+lang];
 var b=document.getElementById('qo');b.innerHTML='';sel=-1;hide('sub');
 q.options.forEach(function(o,i){var t=typeof o==='string'?o:o.text;var d=document.createElement('button');
  d.className='opt';d.type='button';d.textContent=t;
  d.onclick=function(){sel=i;var all=b.querySelectorAll('.opt');for(var k=0;k<all.length;k++)all[k].className='opt';d.className='opt sel';show('sub');};
  b.appendChild(d);});}
function send(qid,con,ch,ok,mc){queue('/api/submit_result',{student_code:code,capsule_id:cap.manifest.id,question_id:qid,concept_id:con,chosen:ch,correct:ok?1:0,misconception_id:mc});flush();}
function check(){if(sel<0)return;
 if(mode==='main'){var ok=sel===cq.correct,mc=cq.options[sel].misconception_id||'';send(cq.id,cq.concept_id,sel,ok,mc);
  hide('quizcard');show('fb');hide('next');
  if(ok){document.getElementById('fbc').innerHTML='<div class="okbox"><h3>Correct</h3>Nice work — this concept is sticking.</div>';show('next');}
  else{var m=cap.misconceptions[mc]||{};document.getElementById('fbc').innerHTML='<div class="mcbox"><h3>Not quite — here is why</h3><p>'+(m['mini_lesson_'+lang]||'Review the lesson and try again.')+'</p></div>';
   if(m.retest){cqR=m.retest;mode='retest';render();show('quizcard');hide('fb');}}}
 else{var ok2=sel===cqR.correct;send(cq.id+'-retest',cq.concept_id,sel,ok2,'');hide('quizcard');show('fb');
  document.getElementById('fbc').innerHTML=ok2?'<div class="okbox"><h3>Re-test passed</h3>Misconception fixed. You are ready to move on.</div>':'<div class="mcbox"><h3>Review again</h3>We will revisit this tomorrow.</div>';show('next');mode='main';}}
function next(){ci++;load();}
function flag(){var n=prompt('What is confusing?')||'';queue('/api/flag',{student_code:code,capsule_id:cap.manifest.id,item_id:cq?cq.id:'lesson',note:n});flush();uiToast('Flag sent to teacher');}
async function askAI(){var q=document.getElementById('aq').value.trim();if(!q||!cap)return;
 var b=document.getElementById('abtn');b.textContent='Thinking…';b.disabled=true;
 var fd=new FormData();fd.append('question',q);fd.append('capsule_id',cap.manifest.id);fd.append('subject',cap.manifest.subject);
 try{var d=await (await fetch('/api/ask',{method:'POST',body:fd})).json();var r=document.getElementById('ar');r.textContent=d.answer;show('ar');}
 catch(e){var r2=document.getElementById('ar');r2.textContent='AI needs the teacher hub. Lessons and quizzes still work offline.';show('ar');}
 b.textContent='Ask';b.disabled=false;}
</script></body></html>''')

# ---------------- TEACHER DASHBOARD (laptop) ----------------
open(os.path.join(T, "dashboard.html"), "w", encoding="utf-8").write(HEAD + r'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>OfflineShiksha · Teacher Hub</title></head><body>
<main class="wrap wide">
 <h1>Teacher hub</h1><p class="sub">Live class intelligence · runs fully offline on this machine</p>
 <div class="tiles" style="margin-top:18px">
  <div class="tile"><b>{{ students|length }}</b><span>Students</span></div>
  <div class="tile"><b>{{ heatmap|length }}</b><span>Misconceptions</span></div>
  <div class="tile"><b>{{ help_list|length }}</b><span>Need help</span></div>
  <div class="tile"><b id="t-caps">–</b><span>Capsules signed</span></div>
 </div>
 <div class="card plain" style="border:1.5px solid var(--wn);background:var(--wns)">
  <h2 style="color:var(--wn)">Broadcast assignment to a class</h2>
  <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(180px,1fr))">
   <div><label>Class</label><select id="as-grade"><option>6</option><option selected>7</option><option>8</option></select></div>
   <div><label>Capsule</label><select id="as-cap"></select></div>
   <div><label>Title</label><input id="as-title" value="Weekly practice"></div>
   <div><label>Message</label><input id="as-msg" value="Complete the quiz by Friday"></div>
  </div>
  <button class="btn" style="background:var(--wn);box-shadow:none;margin-top:14px;max-width:260px" onclick="sendAs()">Send to class</button>
  <span id="as-status" style="margin-left:12px;font-weight:700;color:var(--ok)"></span>
 </div>
 <div class="grid">
  <div class="card plain"><h2>Misconception heatmap</h2>
   {% if heatmap %}{% for m,c in heatmap %}
   <div class="hm"><span class="chip bd">{{ m }}</span><div class="bar"><div class="fill" data-c="{{ c }}" style="width:0"></div></div><b>{{ c }}</b>
    <div class="act" data-mc="{{ m }}"></div></div>{% endfor %}
   {% else %}<p class="empty">No misconceptions recorded yet.</p>{% endif %}</div>
  <div class="card plain"><h2>Students</h2>
   {% if students %}<table><tr><th>Code</th><th>Name</th><th>Class</th></tr>
   {% for code,name,g in students %}<tr><td><a href="#" onclick="mastery('{{ code }}');return false">{{ code }}</a></td><td>{{ name }}</td><td>{{ g }}</td></tr>{% endfor %}</table>
   <div id="mastery" style="margin-top:12px"></div>
   {% else %}<p class="empty">No students registered.</p>{% endif %}</div>
  <div class="card plain"><h2>Needs intervention</h2>
   {% if help_list %}<table><tr><th>Student</th><th>Concept</th><th>Mastery</th></tr>
   {% for s,c,p,a in help_list %}<tr><td>{{ s }}</td><td>{{ c }}</td><td><span class="chip wn">{{ '%.0f'|format(p*100) }}%</span></td></tr>{% endfor %}</table>
   {% else %}<p class="empty">Everyone is on track.</p>{% endif %}</div>
  <div class="card plain"><h2>Content gaps (AI refusals)</h2><div id="gaps"><p class="empty">Loading…</p></div></div>
  <div class="card plain"><h2>Feedback flags</h2><div id="fb"><p class="empty">Loading…</p></div></div>
  <div class="card plain"><h2>Content trust</h2><div id="trust" class="okbox" style="margin:0">Checking signatures…</div>
   <p class="sub" style="margin-top:12px"><a href="/delta">Delta patches & key revocation</a> · <a href="/export">Anonymized export</a> · <a href="/review">Review queue</a></p></div>
 </div>
</main>
<script>
async function j(u){return (await fetch(u)).json();}
(async()=>{
 const caps=await j('/api/capsules');
 document.getElementById('t-caps').textContent=caps.length;
 document.getElementById('as-cap').innerHTML=caps.map(c=>'<option value="'+c.id+'">'+c.title_en+' ('+c.subject+')</option>').join('');
 const acts={};for(const c of caps){try{const cc=await j('/api/capsules/'+c.id+'/content');
  for(const k in cc.misconceptions)acts[k]=cc.misconceptions[k].activity_en||'';}catch(e){}}
 document.querySelectorAll('.act').forEach(el=>{el.textContent=acts[el.dataset.mc]?('Suggested: '+acts[el.dataset.mc]):'';});
 const mx=Math.max(...[...document.querySelectorAll('.fill')].map(f=>+f.dataset.c),1);
 document.querySelectorAll('.fill').forEach(f=>{f.style.width=(+f.dataset.c/mx*100)+'%';});
 const g=await j('/api/gaps');
 document.getElementById('gaps').innerHTML=g.length?('<table><tr><th>Question</th><th>Count</th></tr>'+g.map(x=>'<tr><td>'+x.question+'</td><td><b>'+x.count+'</b></td></tr>').join('')+'</table>'):'<p class="empty">No gaps logged.</p>';
 const f=await j('/api/feedback');
 document.getElementById('fb').innerHTML=f.length?('<table><tr><th>Student</th><th>Item</th><th>Note</th></tr>'+f.map(x=>'<tr><td>'+x.student+'</td><td>'+x.item+'</td><td>'+x.note+'</td></tr>').join('')+'</table>'):'<p class="empty">No flags.</p>';
 let ok=0;for(const c of caps){try{const v=await j('/api/verify/'+c.id);if(v.valid)ok++;}catch(e){}}
 document.getElementById('trust').innerHTML=ok===caps.length&&caps.length?'<h3>All capsules signed & verified</h3>Ed25519 signatures valid. Tampered content is rejected automatically.':'<h3>Signature problem</h3>'+ok+'/'+caps.length+' capsules valid.';
})();
async function mastery(code){const d=await j('/api/performance/'+code);
 document.getElementById('mastery').innerHTML='<h3>'+code+' mastery</h3>'+d.mastery.map(m=>
  '<div class="hm"><span class="chip mu">'+m.concept+'</span><div class="bar"><div class="fill" style="width:'+m.pct+'%"></div></div><b>'+m.pct+'%</b></div>').join('');}
async function sendAs(){const fd=new FormData();
 fd.append('grade',document.getElementById('as-grade').value);fd.append('capsule_id',document.getElementById('as-cap').value);
 fd.append('title',document.getElementById('as-title').value);fd.append('msg',document.getElementById('as-msg').value);
 fd.append('p',prompt('Teacher PIN:','1234'));
 const r=await fetch('/api/assign',{method:'POST',body:fd});
 document.getElementById('as-status').textContent=r.ok?'Sent to Class '+document.getElementById('as-grade').value:'Failed';}
</script></body></html>''')

# ---------------- LIBRARY ----------------
open(os.path.join(T, "learn.html"), "w", encoding="utf-8").write(HEAD + r'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>OfflineShiksha · Library</title></head><body>
<main class="wrap">
 <h1>Library</h1><p class="sub">Verified, signed capsules. Search in English or Hindi.</p>
 <div class="card plain" style="margin-top:18px">
  <label>Search a topic</label>
  <input id="q" placeholder="fraction, heat, decimal, भिन्न, पौधे" oninput="search()">
  <div id="r" style="margin-top:12px"></div>
 </div>
 <div class="card plain"><div style="display:flex;gap:10px;align-items:center;margin-bottom:14px">
   <h2 style="margin:0">Capsules</h2>
   <select id="gf" onchange="render()" style="margin-left:auto;max-width:140px">
    <option value="all">All classes</option><option value="6">Class 6</option><option value="7">Class 7</option><option value="8">Class 8</option></select></div>
  <div id="l" class="stack"><p class="empty">Loading…</p></div>
 </div>
 <p class="sub"><a href="/me">My progress</a> · <a href="/review">Teacher review</a> · <a href="/">Dashboard</a></p>
</main>
<script>
var ALL=[];let t=null;
async function load(){ALL=await (await fetch('/api/capsules')).json();render();}
function render(){const g=document.getElementById('gf').value;
 const list=g==='all'?ALL:ALL.filter(c=>String(c.grade)===g);
 document.getElementById('l').innerHTML=list.map(c=>
  '<button class="row" onclick="location.href=\'/student?capsule='+c.id+'\'"><div><b>'+c.title_en+'</b> · '+c.title_hi+
  '<div class="sub">'+c.subject+' · Class '+c.grade+'</div></div><span class="chip ok" style="margin-left:auto">signed</span></button>').join('')
  ||'<p class="empty">No capsules for this class.</p>';}
function search(){clearTimeout(t);t=setTimeout(async()=>{const q=document.getElementById('q').value.trim();
 if(!q){document.getElementById('r').innerHTML='';return;}
 const d=await (await fetch('/api/search?q='+encodeURIComponent(q))).json();
 document.getElementById('r').innerHTML=d.length?d.map(x=>'<div class="row" style="cursor:pointer" onclick="location.href=\'/student?capsule='+x.capsule_id+'\'"><div><b>'+x.title+'</b><div class="sub">'+x.snippet+'…</div></div><span class="chip br" style="margin-left:auto">'+x.capsule_id+'</span></div>').join(''):'<p class="empty">No match. Ask your teacher.</p>';},250);}
load();
</script></body></html>''')
print("STEP21 COMPLETE: ui.css v2 + student + dashboard + library rebuilt")
