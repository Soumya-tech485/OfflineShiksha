import os, sys, subprocess
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server")
T = os.path.join(S, "templates")
for d in (T,): os.makedirs(d, exist_ok=True)

# 1. Create the Assignment Module
open(os.path.join(S, "assignment_extra.py"), "w", encoding="utf-8").write('''import os, sqlite3
from datetime import datetime
from fastapi import Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import database as db
BASE = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(BASE, "templates")

def init():
    c = db.get_conn()
    c.execute("""CREATE TABLE IF NOT EXISTS assignments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        grade TEXT, capsule_id TEXT, title TEXT, msg TEXT, created TEXT)""")
    c.commit(); c.close()

def pin():
    p = os.path.join(BASE, "hub_pin.txt")
    if not os.path.isfile(p): open(p, "w").write("1234")
    return open(p).read().strip()

def setup(app):
    init()
    ex = {getattr(r, "path", "") for r in app.routes}
    tpl = Jinja2Templates(directory=T)
    
    async def assign(grade: str = Form(...), capsule_id: str = Form(...), title: str = Form(...), msg: str = Form(""), p: str = Form("")):
        if p != pin(): raise HTTPException(403, "wrong teacher PIN")
        c = db.get_conn()
        c.execute("INSERT INTO assignments(grade, capsule_id, title, msg, created) VALUES(?,?,?,?,?)",
                  (grade, capsule_id, title, msg, datetime.now().isoformat()))
        c.commit(); c.close()
        return {"status": "assigned"}

    async def get_assignments(grade: str = "7"):
        c = db.get_conn()
        rows = c.execute("SELECT capsule_id, title, msg, created FROM assignments WHERE grade=? ORDER BY id DESC LIMIT 1", (grade,)).fetchall()
        c.close()
        return [{"capsule_id": a, "title": b, "msg": cc, "created": d} for a, b, cc, d in rows]

    for path, fn, meth in [("/api/assign", assign, ["POST"]), ("/api/assignments", get_assignments, ["GET"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
''')

# 2. Patch Dashboard to add "Broadcast Assignment" card
dp = os.path.join(T, "dashboard.html")
d = open(dp, encoding="utf-8").read()
if "broadcast-card" not in d:
    card = '''<div class="card" id="broadcast-card">
      <h2>📢 Broadcast Assignment to Class</h2>
      <label>Grade:</label> <select id="as-grade"><option>6</option><option selected>7</option><option>8</option></select>
      <label>Capsule:</label> <select id="as-cap"></select>
      <label>Title:</label> <input id="as-title" value="Weekly Practice: Fractions" style="width:100%;margin-bottom:8px">
      <label>Message to students:</label> <input id="as-msg" value="Complete the quiz by Friday!" style="width:100%;margin-bottom:8px">
      <button onclick="sendAs()" style="background:#2563eb;color:#fff;padding:10px 16px;border:none;border-radius:8px;font-weight:600;cursor:pointer">Send to Class 🚀</button>
      <span id="as-status" style="margin-left:10px"></span>
    </div>'''
    # Insert before the grid
    d = d.replace('<div class="grid">', card + '<div class="grid">', 1)
    
    # Add JS to populate capsules and send
    js = '''<script>
(async()=>{
  const cs=await (await fetch('/api/capsules')).json();
  document.getElementById('as-cap').innerHTML=cs.map(c=>'<option value="'+c.id+'">'+c.title_en+' ('+c.subject+')</option>').join('');
})();
async function sendAs(){
  const fd=new FormData();
  fd.append('grade',document.getElementById('as-grade').value);
  fd.append('capsule_id',document.getElementById('as-cap').value);
  fd.append('title',document.getElementById('as-title').value);
  fd.append('msg',document.getElementById('as-msg').value);
  fd.append('p',prompt('Teacher PIN:','1234'));
  const r=await fetch('/api/assign',{method:'POST',body:fd});
  document.getElementById('as-status').innerHTML=r.ok?'<b style="color:#166534">Sent to Class '+document.getElementById('as-grade').value+'! ✅</b>':'<b style="color:#dc2626">Failed</b>';
}
</script>'''
    d = d.replace('</body>', js + '</body>', 1)
    open(dp, "w", encoding="utf-8").write(d)
    print("dashboard.html: broadcast card added")

# 3. Patch Student App to show pinned assignment
sp = os.path.join(T, "student.html")
s = open(sp, encoding="utf-8").read()
if "assignment-banner" not in s:
    banner = '''<div id="assignment-banner" class="card hide" style="border:2px solid #f59e0b;background:#fffbeb">
      <h2 style="color:#b45309;margin:0 0 8px">📌 Teacher's Assignment</h2>
      <b id="as-b-title"></b>
      <p id="as-b-msg" style="margin:6px 0"></p>
      <button class="btn" style="background:#f59e0b;color:#fff" onclick="openAs()">Start Assignment ➡️</button>
    </div>'''
    # Insert after the language toggle card
    s = s.replace('<div class="card" id="pick">', banner + '<div class="card" id="pick">', 1)
    
    # Add JS to fetch and open
    js = '''
var currentAsCap=null;
async function fetchAs(){
  try{
    const as=await (await fetch('/api/assignments?grade='+(GRADE||7))).json();
    if(as.length>0){
      currentAsCap=as[0].capsule_id;
      document.getElementById('as-b-title').textContent=as[0].title;
      document.getElementById('as-b-msg').textContent=as[0].msg;
      show('assignment-banner');
    }
  }catch(e){}
}
function openAs(){
  if(!currentAsCap)return;
  for(var i=0;i<CAPS.length;i++){
    if(CAPS[i].manifest.id===currentAsCap){open_(i);hide('assignment-banner');return;}
  }
  alert('Assignment capsule not downloaded yet. Connect to hub.');
}
'''
    # Inject fetchAs() call into the start() function
    s = s.replace("function start(){code=document.getElementById('stu').value", "function start(){code=document.getElementById('stu').value; fetchAs();")
    # Also call it on initial load
    s = s.replace("paint();pend();", "paint();pend();fetchAs();")
    open(sp, "w", encoding="utf-8").write(s)
    print("student.html: assignment banner added")

# 4. Wire into main.py
mp = os.path.join(S, "main.py"); src = open(mp, encoding="utf-8").read()
if "# OFFLINE_STEP19_V1" not in src:
    open(mp, "a", encoding="utf-8").write("\n# OFFLINE_STEP19_V1\nimport assignment_extra as _as\n_as.setup(app)\n")
    print("main.py: assignment routes added")

print("STEP19 COMPLETE")
