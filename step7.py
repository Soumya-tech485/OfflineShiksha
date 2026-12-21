"""OfflineShiksha Step 7: PWA + offline queue + device bench + pilot proposal. Idempotent."""
import os, sys, json, zlib, struct, sqlite3
ROOT = os.path.dirname(os.path.abspath(__file__)); SERVER = os.path.join(ROOT, "server")
STATIC = os.path.join(SERVER, "static"); TEMPL = os.path.join(SERVER, "templates")
SCRIPTS = os.path.join(ROOT, "scripts"); DOCS = os.path.join(ROOT, "docs")
for d in (STATIC, TEMPL, SCRIPTS, DOCS): os.makedirs(d, exist_ok=True)
def put(p, t): open(p, "w", encoding="utf-8").write(t); print("wrote", os.path.relpath(p, ROOT))

def png(path, w, h):
    def px(x, y):
        if 0.22*w < x < 0.78*w and 0.28*h < y < 0.74*h:
            if abs(x - 0.5*w) < 0.02*w: return (37, 99, 235)
            return (255, 255, 255)
        return (37, 99, 235)
    raw = b"".join(b"\x00" + b"".join(bytes(px(x, y)) for x in range(w)) for y in range(h))
    def ch(t, d): return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                           + ch(b"IDAT", zlib.compress(raw, 9)) + ch(b"IEND", b""))
png(os.path.join(STATIC, "icon-192.png"), 192, 192); png(os.path.join(STATIC, "icon-512.png"), 512, 512)
print("icons generated")

put(os.path.join(STATIC, "manifest.webmanifest"), json.dumps({
 "name": "OfflineShiksha", "short_name": "OfflineShiksha", "start_url": "/student", "scope": "/",
 "display": "standalone", "background_color": "#f8fafc", "theme_color": "#2563eb",
 "icons": [{"src": "/static/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
           {"src": "/static/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}, indent=2))

put(os.path.join(STATIC, "sw.js"), r'''const C = 'offlineshiksha-v1';
const CAP = '/api/capsules/math-g7-fractions/content';
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => c.addAll(['/student', CAP, '/static/icon-192.png'])).catch(()=>{}).then(()=>self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const p = new URL(e.request.url).pathname;
  if (p.startsWith('/api/capsules') || p.startsWith('/static') || p === '/manifest.webmanifest') {
    e.respondWith(caches.match(e.request).then(r => { const n = fetch(e.request).then(res => { caches.open(C).then(c => c.put(e.request, res.clone())); return res; }).catch(()=>r); return r || n; }));
  } else if (p === '/student') {
    e.respondWith(fetch(e.request).then(res => { caches.open(C).then(c => c.put(e.request, res.clone())); return res; }).catch(() => caches.match('/student')));
  }
});''')

put(os.path.join(SERVER, "pwa_extra.py"), r'''import os, json, sqlite3
from datetime import datetime
from fastapi import Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import database as db
BASE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(BASE)
STATIC = os.path.join(BASE, "static"); TEMPL = os.path.join(BASE, "templates")
def init_bench():
    c = db.get_conn(); c.executescript("""CREATE TABLE IF NOT EXISTS bench(
      id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT, model TEXT, ram TEXT, cores TEXT,
      cold_ms INTEGER, fetch_ms INTEGER, offline INTEGER, battery_before TEXT, battery_after TEXT,
      notes TEXT, ts TEXT);"""); c.commit(); c.close()
def setup(app):
    init_bench(); ex = {getattr(r, "path", "") for r in app.routes}
    if "/static" not in ex: app.mount("/static", StaticFiles(directory=STATIC), name="static")
    tpl = Jinja2Templates(directory=TEMPL)
    def page(req, name):
        try: return tpl.TemplateResponse(req, name, {})
        except TypeError: return tpl.TemplateResponse(name, {"request": req})
    async def sw(): return FileResponse(os.path.join(STATIC, "sw.js"), media_type="application/javascript",
                                        headers={"Service-Worker-Allowed": "/", "Cache-Control": "no-cache"})
    async def mani(): return FileResponse(os.path.join(STATIC, "manifest.webmanifest"), media_type="application/manifest+json")
    async def bench_page(request: Request): return page(request, "bench.html")
    async def bench_save(brand: str = Form(""), model: str = Form(""), ram: str = Form(""), cores: str = Form(""),
                         cold_ms: int = Form(0), fetch_ms: int = Form(0), offline: int = Form(0),
                         battery_before: str = Form(""), battery_after: str = Form(""), notes: str = Form("")):
        c = db.get_conn(); c.execute("INSERT INTO bench(brand,model,ram,cores,cold_ms,fetch_ms,offline,battery_before,battery_after,notes,ts) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (brand, model, ram, cores, cold_ms, fetch_ms, offline, battery_before, battery_after, notes, datetime.now().isoformat())); c.commit(); c.close()
        return {"status": "saved"}
    async def bench_list():
        c = db.get_conn(); r = c.execute("SELECT brand,model,ram,cores,cold_ms,fetch_ms,offline,battery_before,battery_after,ts FROM bench ORDER BY id DESC LIMIT 30").fetchall(); c.close()
        return [dict(zip(["brand","model","ram","cores","cold_ms","fetch_ms","offline","battery_before","battery_after","ts"], x)) for x in r]
    async def proposal():
        p = os.path.join(ROOT, "docs", "pilot_proposal.md")
        md = open(p, encoding="utf-8").read() if os.path.isfile(p) else "Run: python3 scripts/make_proposal.py"
        out = []
        for ln in md.split("\n"):
            if ln.startswith("## "): out.append("<h2>" + ln[3:] + "</h2>")
            elif ln.startswith("# "): out.append("<h1>" + ln[2:] + "</h1>")
            elif ln.startswith("- "): out.append("<li>" + ln[2:] + "</li>")
            elif ln.strip(): out.append("<p>" + ln + "</p>")
        return HTMLResponse("<html><head><meta charset='utf-8'><title>Pilot Proposal</title><style>body{font-family:system-ui;max-width:800px;margin:auto;padding:24px;line-height:1.6;color:#0f172a}h1{color:#2563eb}h2{margin-top:22px;border-bottom:2px solid #e2e8f0;padding-bottom:6px}li{margin-left:18px}@media print{button{display:none}}</style></head><body><button onclick='window.print()' style='padding:10px 16px;border:none;border-radius:8px;background:#2563eb;color:#fff;font-weight:600;cursor:pointer'>🖨️ Print / Save PDF</button>" + "".join(out) + "</body></html>")
    for path, fn, meth in [("/sw.js", sw, ["GET"]), ("/manifest.webmanifest", mani, ["GET"]),
                           ("/bench", bench_page, ["GET"]), ("/api/bench", bench_save, ["POST"]),
                           ("/api/bench/list", bench_list, ["GET"]), ("/proposal", proposal, ["GET"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
''')

put(os.path.join(TEMPL, "student.html"), r'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#2563eb"><link rel="apple-touch-icon" href="/static/icon-192.png">
<title>OfflineShiksha</title><style>
body{font-family:system-ui,sans-serif;background:#f8fafc;color:#0f172a;margin:0;padding:16px;max-width:600px;margin:auto}
.card{background:#fff;border-radius:16px;padding:20px;box-shadow:0 4px 6px rgba(0,0,0,.05);margin-bottom:16px}
h1{color:#2563eb;font-size:24px;margin:0 0 8px}h2{color:#334155;font-size:18px;margin-top:0}
.btn{display:block;width:100%;padding:14px;border:none;border-radius:12px;font-size:16px;font-weight:600;cursor:pointer;margin-top:10px}
.btn-primary{background:#2563eb;color:#fff}.btn-secondary{background:#e2e8f0;color:#334155}.btn-flag{background:#fff7ed;color:#c2410c;border:1px solid #fdba74}
.opt{border:2px solid #e2e8f0;padding:14px;border-radius:10px;margin-bottom:10px;cursor:pointer;font-size:16px}.opt.selected{border-color:#2563eb;background:#dbeafe;font-weight:600}
.bar{display:flex;gap:8px;align-items:center;margin-bottom:12px;font-size:13px}
.pill{padding:4px 10px;border-radius:20px;font-weight:600}.on{background:#dcfce7;color:#166534}.off{background:#fee2e2;color:#991b1b}
.lang-toggle{display:flex;gap:10px;margin-bottom:16px}.lang-btn{flex:1;padding:10px;border-radius:8px;border:1px solid #cbd5e1;background:#fff;cursor:pointer;font-weight:600}.lang-btn.active{background:#2563eb;color:#fff}
.hidden{display:none}.mc-box{background:#fef2f2;border-left:4px solid #dc2626;padding:16px;border-radius:8px;margin-top:16px}.mc-box h3{color:#991b1b;margin-top:0;font-size:16px}
.success-box{background:#f0fdf4;border-left:4px solid #16a34a;padding:16px;border-radius:8px;margin-top:16px}
textarea,input{width:100%;padding:12px;border-radius:8px;border:1px solid #cbd5e1;box-sizing:border-box;font-size:16px;font-family:inherit}
</style></head><body>
<div class="bar"><span id="net" class="pill on">online</span><span id="pend" class="pill off">0 pending</span><button onclick="flush()" style="margin-left:auto;padding:6px 12px;border:none;border-radius:8px;background:#2563eb;color:#fff;font-weight:600;cursor:pointer">Sync with teacher 🔄</button></div>
<div id="login" class="card"><h1>📖 OfflineShiksha</h1><p>Student App · works without internet</p>
<label style="font-weight:600">Student Code:</label><input id="stu" value="STU011">
<button class="btn btn-primary" onclick="start()">Enter Classroom 🏫</button>
<button class="btn btn-secondary hidden" id="inst" onclick="install()">📲 Install app on this phone</button>
<button class="btn btn-secondary" onclick="warm()">⬇️ Save lesson for offline</button></div>
<div id="app" class="hidden">
 <div class="lang-toggle"><button class="lang-btn active" id="ben" onclick="setLang('en')">English</button><button class="lang-btn" id="bhi" onclick="setLang('hi')">हिंदी</button></div>
 <div class="card" id="lesson"><h2 id="lt">Loading…</h2><p id="lx" style="line-height:1.6"></p><button class="btn btn-primary" onclick="quiz()">Start Quiz 📝</button></div>
 <div class="card hidden" id="quizcard"><h2 id="qq"></h2><div id="qo"></div><button class="btn btn-secondary hidden" id="sub" onclick="check()">Submit</button></div>
 <div class="card hidden" id="fb"><div id="fbc"></div><button class="btn btn-primary hidden" id="next" onclick="next()">Next Concept ➡️</button><button class="btn btn-flag" onclick="flag()">🚩 Flag confusing item</button></div>
 <div class="card" style="border:2px solid #2563eb"><h2 style="color:#2563eb">🤖 Ask the AI Tutor</h2>
  <textarea id="aq" rows="3" placeholder="Why do we need LCM? / LCM की क्यों जरूरत है?"></textarea>
  <button class="btn btn-primary" id="abtn" onclick="askAI()">Ask AI ✨</button><div id="ar" class="hidden" style="margin-top:16px;padding:16px;background:#f8fafc;border-radius:8px;border-left:4px solid #2563eb;white-space:pre-wrap"></div></div>
</div>
<script>
if('serviceWorker' in navigator){navigator.serviceWorker.register('/sw.js').catch(()=>{});}
let deferred=null;window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();deferred=e;document.getElementById('inst').classList.remove('hidden');});
function install(){if(deferred){deferred.prompt();deferred=null;}}
const QK='os_queue_v1',CK='os_capsule_v1';
let cap=null,lang='en',code='STU011',ci=0,cq=null,sel=-1,mode='main',cqR=null;
function net(){const o=navigator.onLine;const e=document.getElementById('net');e.textContent=o?'online':'offline';e.className='pill '+(o?'on':'off');}
window.addEventListener('online',()=>{net();flush();});window.addEventListener('offline',net);net();
function queue(url,d){const q=JSON.parse(localStorage.getItem(QK)||'[]');q.push({url,d});localStorage.setItem(QK,JSON.stringify(q));pend();}
function pend(){const n=JSON.parse(localStorage.getItem(QK)||'[]').length;const e=document.getElementById('pend');e.textContent=n+' pending';e.className='pill '+(n?'off':'on');}
async function flush(){const q=JSON.parse(localStorage.getItem(QK)||'[]');if(!q.length)return;const left=[];let sent=0;
 for(const it of q){try{const fd=new FormData();for(const k in it.d)fd.append(k,it.d[k]);const r=await fetch(it.url,{method:'POST',body:fd});if(r.ok)sent++;else left.push(it);}catch(e){left.push(it);}}
 localStorage.setItem(QK,JSON.stringify(left));pend();}
setInterval(flush,15000);pend();
async function loadCap(){try{const r=await fetch('/api/capsules/math-g7-fractions/content');cap=await r.json();localStorage.setItem(CK,JSON.stringify(cap));}
 catch(e){const s=localStorage.getItem(CK);if(s)cap=JSON.parse(s);}if(cap&&document.getElementById('app').classList.contains('hidden')===false)load();}
loadCap();
async function warm(){await loadCap();alert(cap?'Lesson saved on this phone ✅':'Could not reach teacher hub');}
function start(){code=document.getElementById('stu').value||'STU011';document.getElementById('login').classList.add('hidden');document.getElementById('app').classList.remove('hidden');load();}
function setLang(l){lang=l;document.getElementById('ben').classList.toggle('active',l==='en');document.getElementById('bhi').classList.toggle('active',l==='hi');load();if(cq)render();}
function show(i){document.getElementById(i).classList.remove('hidden');}function hide(i){document.getElementById(i).classList.add('hidden');}
function load(){if(!cap){document.getElementById('lt').innerText='No lesson saved yet. Connect to teacher hub once.';return;}
 if(ci>=cap.concepts.length){document.getElementById('lesson').innerHTML='<h2>🎉 All Done!</h2>';return;}
 const c=cap.concepts[ci],l=cap.lessons.find(x=>x.concept_id===c.id);
 document.getElementById('lt').innerText=c['title_'+lang];document.getElementById('lx').innerText=l['text_'+lang];
 show('lesson');hide('quizcard');hide('fb');}
function quiz(){cq=cap.quizzes.find(q=>q.concept_id===cap.concepts[ci].id);sel=-1;mode='main';render();hide('lesson');show('quizcard');}
function render(){const q=mode==='main'?cq:cqR;document.getElementById('qq').innerText=q['question_'+lang];
 const b=document.getElementById('qo');b.innerHTML='';sel=-1;hide('sub');
 q.options.forEach((o,i)=>{const t=typeof o==='string'?o:o.text;const d=document.createElement('div');d.className='opt';d.innerText=t;
  d.onclick=()=>{sel=i;document.querySelectorAll('.opt').forEach(e=>e.classList.remove('selected'));d.classList.add('selected');show('sub');};b.appendChild(d);});}
function send(qid,con,ch,ok,mc){queue('/api/submit_result',{student_code:code,capsule_id:cap.manifest.id,question_id:qid,concept_id:con,chosen:ch,correct:ok?1:0,misconception_id:mc});flush();}
function check(){if(sel<0)return;
 if(mode==='main'){const ok=sel===cq.correct,mc=cq.options[sel].misconception_id||'';send(cq.id,cq.concept_id,sel,ok,mc);
  hide('quizcard');show('fb');hide('next');
  if(ok){document.getElementById('fbc').innerHTML='<div class="success-box"><h2 style="color:#16a34a;margin-top:0">✅ Correct!</h2></div>';show('next');}
  else{const m=cap.misconceptions[mc];document.getElementById('fbc').innerHTML='<h2 style="color:#dc2626">❌ Not quite</h2><div class="mc-box"><h3>Hint ('+mc+'):</h3><p>'+m['mini_lesson_'+lang]+'</p></div>';
   if(m.retest){cqR=m.retest;mode='retest';render();show('quizcard');hide('fb');}}}
 else{const ok=sel===cqR.correct;send(cq.id+'-retest',cq.concept_id,sel,ok,'');hide('quizcard');show('fb');
  document.getElementById('fbc').innerHTML=ok?'<div class="success-box"><h2 style="color:#16a34a;margin-top:0">✅ Re-test passed! Misconception fixed.</h2></div>':'<div class="mc-box"><h3>Review again tomorrow.</h3></div>';show('next');mode='main';}}
function next(){ci++;load();}
function flag(){const n=prompt('What is confusing?')||'';queue('/api/flag',{student_code:code,capsule_id:cap.manifest.id,item_id:cq?cq.id:'lesson',note:n});flush();alert('Saved. Will reach teacher on next sync ✅');}
async function askAI(){const q=document.getElementById('aq').value.trim();if(!q)return;const b=document.getElementById('abtn');b.innerText='Thinking… 🧠';b.disabled=true;
 const fd=new FormData();fd.append('question',q);fd.append('capsule_id',cap.manifest.id);fd.append('subject',cap.manifest.subject);
 try{const d=await (await fetch('/api/ask',{method:'POST',body:fd})).json();const r=document.getElementById('ar');r.innerHTML='<strong>🤖 AI Tutor:</strong><br>'+d.answer;r.classList.remove('hidden');}
 catch(e){const r=document.getElementById('ar');r.innerHTML='AI needs the teacher hub. Lessons and quizzes still work offline.';r.classList.remove('hidden');}
 b.innerText='Ask AI ✨';b.disabled=false;}
</script></body></html>''')

put(os.path.join(TEMPL, "bench.html"), r'''<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Device Lab</title><style>
body{font-family:system-ui;max-width:700px;margin:auto;padding:18px;background:#f8fafc;color:#0f172a}
.card{background:#fff;border-radius:12px;padding:18px;box-shadow:0 2px 8px rgba(0,0,0,.06);margin-bottom:14px}
h1{color:#2563eb;font-size:22px}table{width:100%;border-collapse:collapse;font-size:13px}td,th{padding:6px;border-bottom:1px solid #e2e8f0;text-align:left}
.pass{color:#166534;font-weight:700}.warn{color:#b45309;font-weight:700}input{padding:9px;border:1px solid #cbd5e1;border-radius:8px;width:100%;box-sizing:border-box;margin-bottom:8px}
button{padding:12px 16px;border:none;border-radius:10px;background:#2563eb;color:#fff;font-weight:600;cursor:pointer;width:100%}</style></head><body>
<h1>🔬 Device Lab — Phase 0 Benchmarks</h1>
<div class="card"><h3>Auto-measured on this phone</h3><table id="m"></table></div>
<div class="card"><h3>Manual entry</h3>
<input id="brand" placeholder="Brand (Xiaomi / Realme / Vivo / Samsung)"><input id="model" placeholder="Model + price (e.g. Redmi A3, ₹7000)">
<input id="bb" placeholder="Battery % before 30-min session"><input id="ba" placeholder="Battery % after 30-min session">
<input id="notes" placeholder="Notes (lag, heating, sync issues)"><button onclick="save()">Save to hub 📤</button></div>
<div class="card"><h3>Device lab results</h3><table id="hist"></table></div>
<script>
let R={};const t0=performance.now();
function row(k,v,ok){return '<tr><td>'+k+'</td><td>'+v+'</td><td class="'+(ok===null?'':(ok?'pass':'warn'))+'">'+(ok===null?'':(ok?'PASS':'CHECK'))+'</td></tr>';}
async function run(){
 const ram=navigator.deviceMemory||'n/a',cores=navigator.hardwareConcurrency||'n/a';
 const cold=Math.round(performance.getEntriesByType('navigation')[0]?.domContentLoadedEventEnd||t0);
 const s=performance.now();let ok=false;try{const r=await fetch('/api/capsules/math-g7-fractions/content');await r.json();ok=true;}catch(e){}
 const fetchMs=Math.round(performance.now()-s);
 const sw=('serviceWorker' in navigator)&&!!(await navigator.serviceWorker?.getRegistration?.());
 R={ram:String(ram),cores:String(cores),cold_ms:cold,fetch_ms:fetchMs,offline:sw?1:0};
 document.getElementById('m').innerHTML=row('RAM (GB)',ram,ram==='n/a'?null:ram>=2)+row('CPU cores',cores,null)+row('Cold start (ms)',cold,cold<3000)+row('Capsule fetch (ms)',fetchMs,ok&&fetchMs<2000)+row('Offline ready (SW)',sw?'yes':'no',sw);
 const h=await (await fetch('/api/bench/list')).json();
 document.getElementById('hist').innerHTML='<tr><th>Brand</th><th>RAM</th><th>Cold</th><th>Fetch</th><th>Battery Δ</th></tr>'+h.map(x=>'<tr><td>'+x.brand+' '+x.model+'</td><td>'+x.ram+'</td><td>'+x.cold_ms+'</td><td>'+x.fetch_ms+'</td><td>'+(x.battery_before&&x.battery_after?(x.battery_before-x.battery_after)+'%':'—')+'</td></tr>').join('');
}
async function save(){const fd=new FormData();fd.append('brand',document.getElementById('brand').value);fd.append('model',document.getElementById('model').value);
 fd.append('battery_before',document.getElementById('bb').value);fd.append('battery_after',document.getElementById('ba').value);fd.append('notes',document.getElementById('notes').value);
 for(const k in R)fd.append(k,R[k]);await fetch('/api/bench',{method:'POST',body:fd});alert('Saved ✅');run();}
run();
</script></body></html>''')

put(os.path.join(SCRIPTS, "make_proposal.py"), r'''import os, sys, json, sqlite3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "server"))
import database as db
CAP = os.path.join(ROOT, "server", "capsules_store", "math-g7-fractions")
size = sum(os.path.getsize(os.path.join(CAP, f)) for f in os.listdir(CAP) if os.path.isfile(os.path.join(CAP, f)))
c = db.get_conn()
n_stu = c.execute("SELECT COUNT(*) FROM students").fetchone()[0]
n_res = c.execute("SELECT COUNT(*) FROM results").fetchone()[0]
mc = c.execute("SELECT misconception_id, COUNT(*) FROM results WHERE misconception_id!='' GROUP BY misconception_id ORDER BY 2 DESC").fetchall()
try: gaps = c.execute("SELECT COUNT(*) FROM gaps").fetchone()[0]
except Exception: gaps = 0
try: bench = c.execute("SELECT brand,model,cold_ms,fetch_ms FROM bench").fetchall()
except Exception: bench = []
c.close()
L = []
L.append("# OfflineShiksha — One-Page Pilot Proposal")
L.append("## The problem")
L.append("Rural students in Classes 6-10 have no subject teachers for every topic and no reliable internet. Cloud AI tutors fail without signal and cost data. Existing offline apps are libraries, not tutors.")
L.append("## What we built (working software, not slides)")
L.append("- Teacher Hub server on one laptop/phone: serves lessons, assigns practice, collects results — fully offline over a local hotspot.")
L.append("- Bilingual Learning Capsule (English + Hindi), teacher-verified, Ed25519 signed.")
L.append("- Misconception-tagged quizzes: every wrong option maps to a known misconception, triggers a targeted mini-lesson, then a re-test.")
L.append("- Teacher dashboard: misconception heatmap with a suggested 5-minute classroom activity, who-needs-help list, per-student mastery map.")
L.append("- Grounded AI tutor: answers only from verified capsule text; says 'I am not sure' otherwise; every 'not sure' is logged as a content gap.")
L.append("- Village distribution: signed, content-addressed chunks; USB/SD seeding; resumable sync; tampered chunks rejected.")
L.append("- Privacy: student data stays on the hub; only anonymized concept-level aggregates export, behind a teacher PIN.")
L.append("## Measured evidence from this build")
L.append("- Capsule size on disk: " + str(round(size/1024, 1)) + " KB (target: 150-300 MB per subject-grade with audio).")
L.append("- Students enrolled: " + str(n_stu) + " | Answer events recorded: " + str(n_res) + " | Content gaps logged: " + str(gaps))
L.append("- Top misconceptions detected: " + (", ".join(m + " (" + str(n) + ")" for m, n in mc[:3]) if mc else "none yet"))
L.append("- Device lab runs: " + (str(len(bench)) if bench else "0 (run /bench on 3 budget phones)"))
L.append("## Pilot design (Phase 4)")
L.append("- 2-3 villages, one grade band, one subject first; comparison group or staggered rollout.")
L.append("- Pre-test, mid-test, post-test using school exams plus a short independent assessment.")
L.append("- 150-300 students; 8 weeks of sustained use.")
L.append("## Decision gates")
L.append("- Phase 0: cold start under 3 s and capsule fetch under 2 s on ₹7k/₹9k/₹10k phones; battery under 8% per 30-min session.")
L.append("- Phase 1: 30 students use it unaided for 2 weeks; teachers rate content 4/5 or better.")
L.append("- Phase 2: a new capsule reaches 20 phones without internet in under a day; sync works on 5+ brands.")
L.append("- Phase 3: hallucination rate below agreed threshold on a teacher-graded set; 'not sure' behaviour verified.")
L.append("## Success metrics")
L.append("- Learning: post-test gain vs comparison; concepts mastered.")
L.append("- Engagement: weekly active students, sessions/week, retention at 4 and 8 weeks.")
L.append("- Content: correctness after misconception routing; 'not sure' rate; teacher flag rate.")
L.append("- Network: time to reach 90% of phones; sync success rate; battery per session.")
L.append("- Trust: teacher satisfaction; unprompted dashboard use.")
L.append("## Ask")
L.append("Support for a device lab (6-8 budget phones), teacher reviewer stipends, content licensing, and field logistics for the 8-week pilot. Free for students and families, always; institutions pay per village/district.")
L.append("## Risks and mitigations")
L.append("- Weak language quality: teacher review, pre-generated capsules over live generation.")
L.append("- Cheap phones slower than expected: Tier 0 is fully useful without any LLM; strict resource rules.")
L.append("- Tampered content: signed manifests, chunk hash verification, key revocation plan.")
L.append("- Children's data: on-hub storage, anonymized aggregates only, parental consent flow before launch (DPDP Act 2023).")
open(os.path.join(ROOT, "docs", "pilot_proposal.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("docs/pilot_proposal.md written")
''')

put(os.path.join(SCRIPTS, "make_certs.py"), r'''import os, subprocess, socket
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "certs"); os.makedirs(D, exist_ok=True)
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("8.8.8.8", 80)); ip = s.getsockname()[0]; s.close()
except Exception:
    ip = socket.gethostbyname(socket.gethostname())
ca_key, ca_crt = os.path.join(D, "ca.key"), os.path.join(D, "ca.crt")
srv_key, srv_crt = os.path.join(D, "server.key"), os.path.join(D, "server.crt")
if not os.path.isfile(ca_crt):
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", ca_key, "-out", ca_crt,
                    "-days", "3650", "-subj", "/CN=OfflineShiksha Local CA"], check=True)
if not os.path.isfile(srv_crt):
    csr = os.path.join(D, "server.csr"); ext = os.path.join(D, "san.ext")
    subprocess.run(["openssl", "req", "-newkey", "rsa:2048", "-nodes", "-keyout", srv_key, "-out", csr,
                    "-subj", "/CN=offlineshiksha.local"], check=True)
    open(ext, "w").write("subjectAltName=DNS:offlineshiksha.local,DNS:localhost,IP:" + ip + ",IP:127.0.0.1\n")
    subprocess.run(["openssl", "x509", "-req", "-in", csr, "-CA", ca_crt, "-CAkey", ca_key, "-CAcreateserial",
                    "-out", srv_crt, "-days", "825", "-extfile", ext], check=True)
print("HUB_IP=" + ip)
print("CA to install on phones: " + ca_crt)
''')

mp = os.path.join(SERVER, "main.py"); src = open(mp, encoding="utf-8").read()
if "# OFFLINE_STEP7_V1" not in src:
    open(mp, "a", encoding="utf-8").write("\n# OFFLINE_STEP7_V1\nimport pwa_extra as _pwa\n_pwa.setup(app)\n")
    print("main.py bootstrapped with PWA/bench/proposal routes")
else: print("main.py already has Step7 routes")

dp = os.path.join(TEMPL, "dashboard.html"); d = open(dp, encoding="utf-8").read()
if 'href="/bench"' not in d:
    nav = '<p style="margin-bottom:14px"><a href="/bench">🔬 Device Lab</a> · <a href="/proposal">📄 Pilot Proposal</a> · <a href="/student">📱 Student App</a></p>'
    d = d.replace('<div class="grid">', nav + '<div class="grid">', 1); open(dp, "w", encoding="utf-8").write(d)
    print("dashboard nav added")
else: print("dashboard nav already present")
print("STEP7 UPGRADE COMPLETE")
