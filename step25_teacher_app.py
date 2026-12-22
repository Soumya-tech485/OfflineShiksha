import os
R = os.path.dirname(os.path.abspath(__file__))
TA = os.path.join(R, "teacher-app")
os.makedirs(TA, exist_ok=True)

# Mobile-optimized HTML
HTML = r'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<link rel="manifest" href="/teacher-app/manifest.webmanifest">
<meta name="theme-color" content="#4f46e5">
<title>OfflineShiksha · Teacher</title>
<style>
:root{--bg:#f5f6fb;--sf:#fff;--sf2:#f8f9fd;--tx:#0d1220;--mu:#667085;--ln:#e6e8f0;--br:#4f46e5;--brs:#eef0ff;--ok:#0a8754;--oks:#e8f7ef;--wn:#b45309;--wns:#fdf4e3;--bd:#dc2653;--bds:#fdecef;--gd:linear-gradient(135deg,#4f46e5,#7c3aed 52%,#c026d3)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans",sans-serif;line-height:1.55;padding:14px;max-width:640px;margin:auto}
.card{background:var(--sf);border:1px solid var(--ln);border-radius:20px;padding:20px;margin-bottom:14px;box-shadow:0 1px 2px rgba(16,24,40,.05),0 12px 32px -16px rgba(16,24,40,.18)}
.hero{background:var(--gd);border:none;color:#fff}.hero h1,.hero p{color:#fff}h1{font-size:26px;margin:0 0 4px;letter-spacing:-.03em}h2{font-size:17px;margin:0 0 12px}
.sub{color:var(--mu);font-size:13.5px}.hero .sub{color:rgba(255,255,255,.85)}
.btn{display:block;width:100%;padding:14px;border:none;border-radius:14px;background:var(--gd);color:#fff;font:inherit;font-weight:700;cursor:pointer;margin-top:8px}
.btn.ghost{background:var(--sf2);color:var(--tx);border:1px solid var(--ln)}.btn.warn{background:var(--wns);color:var(--wn);border:1px solid var(--wn)}
.seg{display:flex;background:var(--sf2);border:1px solid var(--ln);border-radius:999px;padding:4px;gap:4px;margin-bottom:12px}
.seg button{flex:1;border:none;background:transparent;border-radius:999px;padding:10px;color:var(--mu);font-weight:700;cursor:pointer}
.seg button.on{background:var(--gd);color:#fff}
input,select,textarea{width:100%;background:var(--sf2);color:var(--tx);border:1.5px solid var(--ln);border-radius:14px;padding:12px 14px;font:inherit;margin-bottom:8px}
.row{display:flex;align-items:center;gap:10px;width:100%;text-align:left;padding:13px 15px;border:1px solid var(--ln);border-radius:14px;background:var(--sf);cursor:pointer;font:inherit;color:var(--tx);margin-bottom:8px}
.row b{font-size:15px}.chip{margin-left:auto;padding:4px 11px;border-radius:999px;font-size:12px;font-weight:700}
.chip.ok{background:var(--oks);color:var(--ok)}.chip.wn{background:var(--wns);color:var(--wn)}.chip.bd{background:var(--bds);color:var(--bd)}
.hm{display:grid;grid-template-columns:110px 1fr 34px;gap:10px;align-items:center;margin-bottom:6px}
.hm .act{grid-column:1/-1;font-size:12.5px;color:var(--mu);margin:-2px 0 8px}
.bar{height:9px;background:var(--ln);border-radius:999px;overflow:hidden}.fill{height:100%;background:var(--gd);border-radius:999px}
.hide{display:none!important}
.tab{display:none}.tab.show{display:block}
</style></head><body>
<div id="login" class="card hero"><h1>Teacher Hub</h1><p class="sub">Control your classroom from anywhere.</p>
<input id="hub-url" placeholder="Hub URL (e.g. http://192.168.1.5:8000)" value="">
<input id="pin" type="password" placeholder="Teacher PIN" value="1234">
<button class="btn" style="background:#fff;color:#4f46e5;box-shadow:none" onclick="login()">Connect</button></div>
<div id="app" class="hide">
<div class="seg"><button id="tb" class="on" onclick="showTab('dash')">Dashboard</button>
<button id="ta" onclick="showTab('assign')">Broadcast</button>
<button id="tr" onclick="showTab('reqs')">Requests</button>
<button id="te" onclick="showTab('export')">Export</button></div>
<div id="dash" class="tab show">
<div class="card"><h2>Class overview</h2><div id="kpi"></div></div>
<div class="card"><h2>Misconception heatmap</h2><div id="hm"></div></div>
<div class="card"><h2>Students who need help</h2><div id="help"></div></div></div>
<div id="assign" class="tab">
<div class="card"><h2>Broadcast assignment</h2>
<label>Class</label><select id="as-grade"><option>6</option><option selected>7</option><option>8</option></select>
<label>Capsule</label><select id="as-cap"></select>
<label>Title</label><input id="as-title" value="Weekly practice">
<label>Message</label><textarea id="as-msg" rows="2">Complete the quiz by Friday</textarea>
<button class="btn" onclick="sendAs()">Send to class</button>
<span id="as-status" style="margin-top:10px;font-weight:700;color:var(--ok)"></span></div></div>
<div id="reqs" class="tab"><div class="card"><h2>Content requests from students</h2><div id="reqs-list"></div></div></div>
<div id="export" class="tab">
<div class="card"><h2>Anonymized export</h2><p class="sub">Export class-level aggregates (no names, no codes). PIN-protected.</p>
<button class="btn" onclick="exportData()">Generate export</button>
<pre id="export-out" style="margin-top:12px;background:var(--sf2);padding:12px;border-radius:12px;font-size:13px;white-space:pre-wrap"></pre></div></div>
</div>
<script>
var HUB='';
function login(){HUB=document.getElementById('hub-url').value.replace(/\/$/,'');
 var fd=new FormData();fd.append('p',document.getElementById('pin').value);
 fetch(HUB+'/api/teacher_login',{method:'POST',body:fd}).then(r=>{
  if(r.ok){document.getElementById('login').classList.add('hide');document.getElementById('app').classList.remove('hide');load();}
  else{alert('Wrong PIN');}});}
function showTab(t){document.querySelectorAll('.tab').forEach(e=>e.classList.remove('show'));
 document.getElementById(t).classList.add('show');
 document.querySelectorAll('.seg button').forEach(b=>b.classList.remove('on'));
 document.getElementById('t'+t[0]).classList.add('on');}
async function load(){
 var caps=await (await fetch(HUB+'/api/capsules')).json();
 document.getElementById('as-cap').innerHTML=caps.map(c=>'<option value="'+c.id+'">'+c.title_en+'</option>').join('');
 var stu=await (await fetch(HUB+'/api/students')).json();
 var hm=await (await fetch(HUB+'/api/heatmap')).json();
 var help=await (await fetch(HUB+'/api/help')).json();
 document.getElementById('kpi').innerHTML='<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:10px"><div class="row" style="margin:0"><b style="font-size:24px">'+stu.length+'</b><div class="sub">Students</div></div><div class="row" style="margin:0"><b style="font-size:24px">'+Object.keys(hm).length+'</b><div class="sub">Misconceptions</div></div><div class="row" style="margin:0"><b style="font-size:24px">'+help.length+'</b><div class="sub">Need help</div></div></div>';
 var mx=Math.max(...Object.values(hm),1);
 document.getElementById('hm').innerHTML=Object.entries(hm).map(([k,v])=>'<div class="hm"><span class="chip bd">'+k+'</span><div class="bar"><div class="fill" style="width:'+(v/mx*100)+'%"></div></div><b>'+v+'</b></div>').join('')||'<p class="sub">No misconceptions yet.</p>';
 document.getElementById('help').innerHTML=help.length?help.map(h=>'<div class="row"><b>'+h.student+'</b><div class="sub">'+h.concept+' · '+Math.round(h.pct*100)+'%</div><span class="chip wn">Needs help</span></div>').join(''):'<p class="sub">Everyone is on track.</p>';
 var reqs=await (await fetch(HUB+'/api/requests')).json();
 document.getElementById('reqs-list').innerHTML=reqs.length?reqs.map(r=>'<div class="row"><b>'+r.title+'</b><div class="sub">Class '+r.grade+' · '+r.count+' asks</div></div>').join(''):'<p class="sub">No requests yet.</p>';}
async function sendAs(){var fd=new FormData();
 fd.append('grade',document.getElementById('as-grade').value);fd.append('capsule_id',document.getElementById('as-cap').value);
 fd.append('title',document.getElementById('as-title').value);fd.append('msg',document.getElementById('as-msg').value);
 fd.append('p',document.getElementById('pin').value);
 var r=await fetch(HUB+'/api/assign',{method:'POST',body:fd});
 document.getElementById('as-status').textContent=r.ok?'Sent to Class '+document.getElementById('as-grade').value+'!':'Failed';}
async function exportData(){var r=await fetch(HUB+'/api/export',{method:'POST',body:new URLSearchParams({p:document.getElementById('pin').value})});
 var d=await r.json();document.getElementById('export-out').textContent=JSON.stringify(d,null,2);}
</script></body></html>'''

# Manifest for PWA
MANIFEST = '''{"name":"OfflineShiksha Teacher","short_name":"Teacher","start_url":"/teacher-app/","display":"standalone","background_color":"#f5f6fb","theme_color":"#4f46e5","icons":[{"src":"/static/icon-192.png","sizes":"192x192","type":"image/png"},{"src":"/static/icon-512.png","sizes":"512x512","type":"image/png"}]}'''

# Service worker for offline cache
SW = '''self.addEventListener('install',e=>{e.waitUntil(caches.open('teacher-v1').then(c=>c.addAll(['/teacher-app/'])))});
self.addEventListener('fetch',e=>{e.respondWith(caches.match(e.request).then(r=>r||fetch(e.request)))});'''

os.makedirs(os.path.join(TA, "public"), exist_ok=True)
open(os.path.join(TA, "public", "index.html"), "w", encoding="utf-8").write(HTML)
open(os.path.join(TA, "public", "manifest.webmanifest"), "w", encoding="utf-8").write(MANIFEST)
open(os.path.join(TA, "public", "sw.js"), "w", encoding="utf-8").write(SW)

# Wire into FastAPI
mp = os.path.join(R, "server", "main.py")
src = open(mp, encoding="utf-8").read()
if "# OFFLINE_STEP25_V1" not in src:
    open(mp, "a", encoding="utf-8").write('''
# OFFLINE_STEP25_V1
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
app.mount("/teacher-app", StaticFiles(directory="../teacher-app/public", html=True), name="teacher-app")
@app.get("/teacher-app/")
async def teacher_app_root():
    return FileResponse("../teacher-app/public/index.html")
''')
    print("main.py: teacher-app routes added")

# README
open(os.path.join(TA, "README.md"), "w", encoding="utf-8").write('''# OfflineShiksha Teacher App

Mobile-optimized Progressive Web App (PWA) for teachers.

## Install on phone

1. Start the hub: `./run.sh`
2. Get your laptop's IP: `hostname -I | awk '{print $1}'` (e.g. 192.168.1.5)
3. On your phone (same Wi-Fi), open Chrome → `http://192.168.1.5:8000/teacher-app/`
4. Tap **⋮ menu → Add to Home screen**
5. Open the app icon → enter hub URL and PIN (default: 1234)

## Features

- **Dashboard**: Class overview, misconception heatmap, who needs help
- **Broadcast**: Send assignments to a specific class
- **Requests**: See content requests from students
- **Export**: Anonymized class-level aggregates (DPDP-safe)

## Works offline

The app caches on first load. Dashboard data updates when you reconnect to the hub.

## Production deployment

For remote access, run the hub on a cloud server (e.g. Railway, Render, DigitalOcean) and point the app to that URL.
''')

print("STEP25 COMPLETE: teacher-app built")
