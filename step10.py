import os, json, sqlite3, subprocess, sys
from datetime import datetime, date, timedelta
R = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(R, "server"); T = os.path.join(S, "templates")
ST = os.path.join(S, "capsules_store"); SG = os.path.join(R, "factory", "staging")
KEY = os.path.join(R, "factory", "signing_key.pem")
for d in (T, ST, SG): os.makedirs(d, exist_ok=True)
sys.path.insert(0, S)
import database as db

PENDING = {
 "manifest": {"id":"math-g7-decimals","version":"0.9.0","subject":"mathematics","grade":7,"board":"CBSE",
  "languages":["en","hi"],"title_en":"Comparing Decimals","title_hi":"दशमलव की तुलना",
  "created":str(date.today()),"review_status":"unreviewed"},
 "concepts":[{"id":"dec-compare","title_en":"Comparing Decimals","title_hi":"दशमलव की तुलना","prereq":[]}],
 "lessons":[{"concept_id":"dec-compare",
  "text_en":"Compare decimals place by place, from left to right. First the tenths, then the hundredths. 0.5 means 5 tenths, which is 50 hundredths. 0.45 means 45 hundredths. So 0.5 is bigger than 0.45. More digits does not mean a bigger number.",
  "text_hi":"दशमलव की तुलना बाएँ से दाएँ, स्थान-स्थान करके करें। पहले दसवाँ हिस्सा, फिर सौवाँ। 0.5 यानी 5 दसवें = 50 सौवें। 0.45 यानी 45 सौवें। इसलिए 0.5, 0.45 से बड़ा है। ज़्यादा अंक होने का मतलब बड़ी संख्या नहीं है।",
  "examples":["0.5 = 0.50 > 0.45","0.9 > 0.89"],
  "summary_en":"Compare left to right; add zeros to match length.",
  "summary_hi":"बाएँ से तुलना करें; लंबाई बराबर करने के लिए शून्य जोड़ें।"}],
 "quizzes":[{"id":"d1","concept_id":"dec-compare",
  "question_en":"Which is bigger: 0.5 or 0.45?",
  "question_hi":"कौन बड़ा है: 0.5 या 0.45?",
  "options":[{"text":"0.45, it has more digits","misconception_id":"MC-MORE-DIGITS"},
             {"text":"0.5","misconception_id":""},
             {"text":"Both equal","misconception_id":"MC-IGNORE-PLACE"}],
  "correct":1}],
 "misconceptions":{
  "MC-MORE-DIGITS":{"desc_en":"Thinks more digits means a larger decimal","desc_hi":"सोचता है ज़्यादा अंक यानी बड़ी संख्या",
   "mini_lesson_en":"Write 0.5 as 0.50. Now compare 50 hundredths with 45 hundredths. 0.50 is bigger.",
   "mini_lesson_hi":"0.5 को 0.50 लिखें। अब 50 सौवें और 45 सौवें की तुलना करें। 0.50 बड़ा है।",
   "activity_en":"5-min: money cards - Rs 0.50 vs Rs 0.45, which buys more?",
   "activity_hi":"5 मिनट: पैसे के कार्ड - 0.50 रुपये या 0.45 रुपये, किससे ज़्यादा मिलेगा?",
   "retest":{"question_en":"Which is bigger: 0.9 or 0.89?","question_hi":"कौन बड़ा है: 0.9 या 0.89?","options":["0.89","0.9","Equal"],"correct":1}},
  "MC-IGNORE-PLACE":{"desc_en":"Ignores place value when comparing","desc_hi":"तुलना में स्थान-मान अनदेखा करता है",
   "mini_lesson_en":"Line up the decimal points and compare each place from the left. Tenths first.",
   "mini_lesson_hi":"दशमलव बिंदु सीध में रखें और बाएँ से हर स्थान की तुलना करें। पहले दसवाँ।",
   "activity_en":"5-min: place-value grid race with 0.3, 0.29, 0.30.",
   "activity_hi":"5 मिनट: स्थान-मान ग्रिड खेल, 0.3, 0.29, 0.30 के साथ।",
   "retest":{"question_en":"0.30 equals?","question_hi":"0.30 बराबर है?","options":["0.3","0.03","3.0"],"correct":0}}}}
pd = os.path.join(SG, "math-g7-decimals"); os.makedirs(pd, exist_ok=True)
json.dump(PENDING["manifest"], open(os.path.join(pd,"manifest.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump({k:v for k,v in PENDING.items() if k!="manifest"}, open(os.path.join(pd,"content.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("staging capsule ready: math-g7-decimals (unreviewed)")

db.init_db()
c = db.get_conn()
c.execute("CREATE TABLE IF NOT EXISTS review(capsule_id TEXT, item_id TEXT, decision TEXT, note TEXT, edit_en TEXT, edit_hi TEXT, ts TEXT, PRIMARY KEY(capsule_id,item_id))")
try:
    c.execute("CREATE VIRTUAL TABLE IF NOT EXISTS capsule_fts USING fts5(capsule_id, concept_id, title, body)")
    print("FTS5 available")
except Exception as e:
    c.execute("CREATE TABLE IF NOT EXISTS capsule_fts(capsule_id TEXT, concept_id TEXT, title TEXT, body TEXT)")
    print("FTS5 unavailable, using LIKE fallback")
c.commit(); c.close()

def reindex():
    c = db.get_conn(); c.execute("DELETE FROM capsule_fts"); n = 0
    for cid in sorted(os.listdir(ST)):
        p = os.path.join(ST, cid, "content.json")
        if not os.path.isfile(p): continue
        d = json.load(open(p, encoding="utf-8"))
        titles = {x["id"]: x.get("title_en","") for x in d.get("concepts",[])}
        for l in d.get("lessons", []):
            c.execute("INSERT INTO capsule_fts VALUES(?,?,?,?)",
                      (cid, l["concept_id"], titles.get(l["concept_id"],""), l.get("text_en","")+" "+l.get("text_hi","")))
            n += 1
    c.commit(); c.close(); return n
print("indexed lesson rows:", reindex())

open(os.path.join(S, "review_extra.py"), "w", encoding="utf-8").write('''import os, json, subprocess
from datetime import datetime, date, timedelta
from fastapi import Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import database as db
BASE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(BASE)
T = os.path.join(BASE, "templates"); ST = os.path.join(BASE, "capsules_store")
SG = os.path.join(ROOT, "factory", "staging"); KEY = os.path.join(ROOT, "factory", "signing_key.pem")
def pin():
    p = os.path.join(BASE, "hub_pin.txt")
    if not os.path.isfile(p): open(p, "w").write("1234")
    return open(p).read().strip()
def items(d):
    out = []
    for l in d.get("lessons", []): out.append(("lesson:"+l["concept_id"], "lesson", l.get("text_en",""), l.get("text_hi","")))
    for q in d.get("quizzes", []): out.append(("quiz:"+q["id"], "quiz", q.get("question_en",""), q.get("question_hi","")))
    for k, v in d.get("misconceptions", {}).items(): out.append(("mc:"+k, "misconception", v.get("mini_lesson_en",""), v.get("mini_lesson_hi","")))
    return out
def decisions(cid):
    c = db.get_conn(); r = c.execute("SELECT item_id,decision,note FROM review WHERE capsule_id=?", (cid,)).fetchall(); c.close()
    return {a: {"decision": b, "note": n} for a, b, n in r}
def reindex():
    c = db.get_conn(); c.execute("DELETE FROM capsule_fts")
    for cid in sorted(os.listdir(ST)):
        p = os.path.join(ST, cid, "content.json")
        if not os.path.isfile(p): continue
        d = json.load(open(p, encoding="utf-8"))
        ti = {x["id"]: x.get("title_en","") for x in d.get("concepts",[])}
        for l in d.get("lessons", []):
            c.execute("INSERT INTO capsule_fts VALUES(?,?,?,?)", (cid, l["concept_id"], ti.get(l["concept_id"],""), l.get("text_en","")+" "+l.get("text_hi","")))
    c.commit(); c.close()
def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    tpl = Jinja2Templates(directory=T)
    def page(req, name):
        try: return tpl.TemplateResponse(req, name, {})
        except TypeError: return tpl.TemplateResponse(name, {"request": req})
    async def review_page(request: Request): return page(request, "review.html")
    async def me_page(request: Request): return page(request, "me.html")
    async def learn_page(request: Request): return page(request, "learn.html")
    async def queue(p: str = ""):
        if p != pin(): raise HTTPException(403, "wrong teacher PIN")
        out = []
        if os.path.isdir(SG):
            for cid in sorted(os.listdir(SG)):
                f = os.path.join(SG, cid, "content.json")
                if not os.path.isfile(f): continue
                d = json.load(open(f, encoding="utf-8")); dec = decisions(cid)
                its = [{"id": i, "kind": k, "en": e, "hi": h, "decision": dec.get(i, {}).get("decision", ""), "note": dec.get(i, {}).get("note", "")} for i, k, e, h in items(d)]
                done = sum(1 for x in its if x["decision"] in ("approve", "edit"))
                out.append({"capsule_id": cid, "title": d.get("quizzes", [{}])[0].get("concept_id", cid), "items": its, "ready": done == len(its) and len(its) > 0})
        return out
    async def decide(capsule_id: str = Form(...), item_id: str = Form(...), decision: str = Form(...),
                     note: str = Form(""), edit_en: str = Form(""), edit_hi: str = Form(""), p: str = Form("")):
        if p != pin(): raise HTTPException(403, "wrong teacher PIN")
        c = db.get_conn()
        c.execute("INSERT INTO review VALUES(?,?,?,?,?,?,?) ON CONFLICT(capsule_id,item_id) DO UPDATE SET decision=?,note=?,edit_en=?,edit_hi=?,ts=?",
                  (capsule_id, item_id, decision, note, edit_en, edit_hi, datetime.now().isoformat(), decision, note, edit_en, edit_hi, datetime.now().isoformat()))
        c.commit(); c.close(); return {"status": "saved"}
    async def metrics():
        c = db.get_conn(); r = c.execute("SELECT decision, COUNT(*) FROM review GROUP BY decision").fetchall(); c.close()
        m = dict(r); tot = sum(m.values())
        return {"decisions": m, "total": tot, "edit_rate": round(m.get("edit", 0)/tot, 3) if tot else 0, "approval_rate": round((m.get("approve",0)+m.get("edit",0))/tot, 3) if tot else 0}
    async def publish(capsule_id: str = Form(...), p: str = Form("")):
        if p != pin(): raise HTTPException(403, "wrong teacher PIN")
        src = os.path.join(SG, capsule_id); f = os.path.join(src, "content.json")
        if not os.path.isfile(f): raise HTTPException(404, "not in staging")
        d = json.load(open(f, encoding="utf-8")); man = json.load(open(os.path.join(src, "manifest.json"), encoding="utf-8"))
        dec = decisions(capsule_id); its = items(d)
        missing = [i for i, k, e, h in its if dec.get(i, {}).get("decision") not in ("approve", "edit")]
        if missing: raise HTTPException(400, "unreviewed items remain: " + ", ".join(missing))
        c = db.get_conn(); ed = c.execute("SELECT item_id,edit_en,edit_hi FROM review WHERE capsule_id=? AND decision='edit'", (capsule_id,)).fetchall(); c.close()
        emap = {a: (b, cc) for a, b, cc in ed}
        for l in d.get("lessons", []):
            k = "lesson:" + l["concept_id"]
            if k in emap:
                if emap[k][0]: l["text_en"] = emap[k][0]
                if emap[k][1]: l["text_hi"] = emap[k][1]
        man["review_status"] = "teacher-verified"; man["reviewed_at"] = datetime.now().isoformat()
        dst = os.path.join(ST, capsule_id); os.makedirs(dst, exist_ok=True)
        json.dump(man, open(os.path.join(dst, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        json.dump(d, open(os.path.join(dst, "content.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        if os.path.isfile(KEY):
            subprocess.run(["openssl","pkeyutl","-sign","-inkey",KEY,"-rawin","-in",os.path.join(dst,"manifest.json"),"-out",os.path.join(dst,"signature.sig")], check=True)
        reindex()
        try:
            import mule; mule.build_bundle()
        except Exception: pass
        return {"status": "published", "capsule_id": capsule_id, "signed": os.path.isfile(KEY)}
    async def search(q: str = ""):
        q = q.strip()
        if not q: return []
        c = db.get_conn(); rows = []
        try:
            m = " OR ".join(t + "*" for t in q.split() if len(t) > 1) or q
            rows = c.execute("SELECT capsule_id,concept_id,title,substr(body,1,220) FROM capsule_fts WHERE capsule_fts MATCH ? LIMIT 8", (m,)).fetchall()
        except Exception:
            rows = c.execute("SELECT capsule_id,concept_id,title,substr(body,1,220) FROM capsule_fts WHERE body LIKE ? LIMIT 8", ("%" + q + "%",)).fetchall()
        c.close()
        return [{"capsule_id": a, "concept_id": b, "title": cc, "snippet": d} for a, b, cc, d in rows]
    async def progress(code: str):
        c = db.get_conn()
        ms = c.execute("SELECT concept_id,p_known,attempts FROM mastery WHERE student_code=? ORDER BY p_known DESC", (code,)).fetchall()
        ts = c.execute("SELECT ts FROM results WHERE student_code=?", (code,)).fetchall(); c.close()
        days = sorted({(x[0] or "")[:10] for x in ts if x[0]})
        streak = 0; cur = date.today()
        if days and days[-1] == str(cur - timedelta(days=1)): cur = cur - timedelta(days=1)
        while str(cur) in days: streak += 1; cur = cur - timedelta(days=1)
        return {"student": code, "streak_days": streak, "active_days": len(days),
                "mastered": sum(1 for _, p, _ in ms if p >= 0.8),
                "mastery": [{"concept": a, "pct": round(p*100), "attempts": n} for a, p, n in ms]}
    for path, fn, meth in [("/review", review_page, ["GET"]), ("/me", me_page, ["GET"]), ("/learn", learn_page, ["GET"]),
                           ("/api/review/queue", queue, ["GET"]), ("/api/review/decide", decide, ["POST"]),
                           ("/api/review/metrics", metrics, ["GET"]), ("/api/review/publish", publish, ["POST"]),
                           ("/api/search", search, ["GET"]), ("/api/progress/{code}", progress, ["GET"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
''')

open(os.path.join(T, "review.html"), "w", encoding="utf-8").write("""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Teacher Review</title><style>
body{font-family:system-ui;max-width:820px;margin:auto;padding:18px;background:#f8fafc;color:#0f172a}
h1{color:#2563eb;font-size:22px}.card{background:#fff;border-radius:12px;padding:16px;margin-bottom:14px;box-shadow:0 2px 8px rgba(0,0,0,.06)}
.it{border:1px solid #e2e8f0;border-radius:10px;padding:12px;margin-bottom:10px}
.k{font-size:11px;background:#e0e7ff;color:#3730a3;padding:2px 8px;border-radius:10px}
button{padding:9px 14px;border:none;border-radius:8px;font-weight:600;cursor:pointer;margin-right:6px}
.a{background:#16a34a;color:#fff}.e{background:#f59e0b;color:#fff}.r{background:#dc2626;color:#fff}.p{background:#2563eb;color:#fff}
input,textarea{padding:9px;border:1px solid #cbd5e1;border-radius:8px;font-family:inherit;font-size:14px}
.st{font-size:12px;font-weight:700}.ok{color:#166534}.no{color:#b91c1c}
</style></head><body><h1>🧑‍🏫 Teacher Review — nothing ships unreviewed</h1>
<div class="card">PIN <input id="pin" type="password" value="1234" style="width:110px"> <button class="p" onclick="load()">Load review queue</button> <span id="met" class="st"></span></div>
<div id="q"></div>
<script>
let P=()=>document.getElementById('pin').value;
async function load(){
 const r=await fetch('/api/review/queue?p='+P()); if(r.status===403){alert('Wrong PIN');return;}
 const qs=await r.json(); const m=await (await fetch('/api/review/metrics')).json();
 document.getElementById('met').textContent='items '+m.total+' · edit rate '+(m.edit_rate*100)+'% · approval '+(m.approval_rate*100)+'%';
 let h='';
 for(const c of qs){h+='<div class="card"><h3>'+c.capsule_id+' '+(c.ready?'<span class="st ok">ready to publish</span>':'<span class="st no">review pending</span>')+'</h3>';
  for(const i of c.items){h+='<div class="it"><span class="k">'+i.kind+'</span> <b>'+i.id+'</b> <span class="st">'+(i.decision||'pending')+'</span><p>'+i.en+'</p><p style="color:#475569">'+i.hi+'</p>'
   +(i.kind==='lesson'?'<textarea id="en_'+i.id.replace(/[^a-z0-9]/gi,'')+'" rows="2" style="width:100%" placeholder="Edited English text (optional)"></textarea>':'')
   +'<div style="margin-top:8px"><button class="a" onclick="dec(\\''+c.capsule_id+'\\',\\''+i.id+'\\',\\'approve\\')">Approve</button>'
   +'<button class="e" onclick="dec(\\''+c.capsule_id+'\\',\\''+i.id+'\\',\\'edit\\')">Save edit</button>'
   +'<button class="r" onclick="dec(\\''+c.capsule_id+'\\',\\''+i.id+'\\',\\'reject\\')">Reject</button></div></div>';}
  h+='<button class="p" onclick="pub(\\''+c.capsule_id+'\\')">Publish + sign capsule 📦</button></div>';}
 document.getElementById('q').innerHTML=h||'Nothing in staging.';
}
async function dec(cid,iid,d){const fd=new FormData();fd.append('capsule_id',cid);fd.append('item_id',iid);fd.append('decision',d);fd.append('p',P());
 fd.append('note',d==='reject'?(prompt('Why reject?')||''):'');
 if(d==='edit'){const el=document.getElementById('en_'+iid.replace(/[^a-z0-9]/gi,''));fd.append('edit_en',el?el.value:'');}
 await fetch('/api/review/decide',{method:'POST',body:fd});load();}
async function pub(cid){const fd=new FormData();fd.append('capsule_id',cid);fd.append('p',P());
 const r=await fetch('/api/review/publish',{method:'POST',body:fd});const j=await r.json();
 alert(r.ok?('Published + signed: '+j.capsule_id):('Blocked: '+(j.detail||'error')));load();}
</script></body></html>""")

open(os.path.join(T, "me.html"), "w", encoding="utf-8").write("""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>My Progress</title><style>
body{font-family:system-ui;max-width:640px;margin:auto;padding:18px;background:#f8fafc;color:#0f172a}
h1{color:#2563eb;font-size:22px}.card{background:#fff;border-radius:12px;padding:16px;margin-bottom:14px;box-shadow:0 2px 8px rgba(0,0,0,.06)}
.big{font-size:30px;font-weight:800;color:#2563eb}.bar{height:10px;background:#e2e8f0;border-radius:6px;overflow:hidden}.fill{height:100%;background:#16a34a}
input{padding:10px;border:1px solid #cbd5e1;border-radius:8px}button{padding:10px 14px;border:none;border-radius:8px;background:#2563eb;color:#fff;font-weight:600;cursor:pointer}
table{width:100%;border-collapse:collapse;font-size:14px}td{padding:7px;border-bottom:1px solid #e2e8f0}
</style></head><body><h1>📈 My Mastery Map</h1>
<div class="card"><input id="c" value="STU002"> <button onclick="go()">Show my progress</button></div>
<div id="o"></div><p style="font-size:13px;color:#64748b">No leaderboards. This is only your own growth.</p>
<script>
async function go(){const d=await (await fetch('/api/progress/'+document.getElementById('c').value)).json();
 let h='<div class="card"><span class="big">'+d.streak_days+'</span> day streak · <b>'+d.mastered+'</b> concepts mastered · '+d.active_days+' active days</div>';
 h+='<div class="card"><table>'+d.mastery.map(m=>'<tr><td>'+m.concept+'</td><td style="width:45%"><div class="bar"><div class="fill" style="width:'+m.pct+'%"></div></div></td><td>'+m.pct+'%</td><td>'+m.attempts+' tries</td></tr>').join('')+'</table></div>';
 document.getElementById('o').innerHTML=h;}
go();
</script></body></html>""")

open(os.path.join(T, "learn.html"), "w", encoding="utf-8").write("""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Library</title><style>
body{font-family:system-ui;background:#f8fafc;max-width:660px;margin:auto;padding:18px;color:#0f172a}
h1{color:#2563eb;font-size:22px}.c{background:#fff;border-radius:14px;padding:16px;margin-bottom:12px;box-shadow:0 2px 8px rgba(0,0,0,.06)}
a.b{display:block;text-align:center;background:#2563eb;color:#fff;padding:12px;border-radius:10px;text-decoration:none;font-weight:600;margin-top:10px}
.tag{font-size:12px;background:#e0e7ff;color:#3730a3;padding:2px 8px;border-radius:12px;margin-right:6px}.ok{background:#dcfce7;color:#166534}
input{width:100%;padding:12px;border:1px solid #cbd5e1;border-radius:10px;box-sizing:border-box;font-size:16px}
.sn{font-size:13px;color:#475569}
</style></head><body><h1>📚 Capsule Library</h1>
<p><a href="/me">📈 My progress</a> · <a href="/review">🧑‍🏫 Teacher review</a> · <a href="/">🏫 Dashboard</a></p>
<div class="c"><input id="q" placeholder="Search a topic: fraction, heat, decimal, भिन्न" oninput="s()"><div id="r"></div></div>
<div id="l">Loading…</div>
<script>
let t=null;
function s(){clearTimeout(t);t=setTimeout(async()=>{const q=document.getElementById('q').value.trim();
 if(!q){document.getElementById('r').innerHTML='';return;}
 const d=await (await fetch('/api/search?q='+encodeURIComponent(q))).json();
 document.getElementById('r').innerHTML=d.length?d.map(x=>'<div style="border-top:1px solid #e2e8f0;padding:8px 0"><b>'+x.title+'</b> <span class="tag">'+x.capsule_id+'</span><div class="sn">'+x.snippet+'…</div><a href="/student?capsule='+x.capsule_id+'">Open capsule ➡️</a></div>').join(''):'<p class="sn">No match. Ask your teacher.</p>';},250);}
(async()=>{const cs=await (await fetch('/api/capsules')).json();let h='';
for(const c of cs){let v={valid:false};try{v=await (await fetch('/api/verify/'+c.id)).json();}catch(e){}
h+='<div class="c"><h3>'+c.title_en+' · '+c.title_hi+'</h3><span class="tag">'+c.subject+'</span><span class="tag">Class '+c.grade+'</span> '+(v.valid?'<span class="tag ok">signed ✅</span>':'<span class="tag">unsigned</span>')+'<a class="b" href="/student?capsule='+c.id+'">Study ➡️</a></div>';}
document.getElementById('l').innerHTML=h||'No capsules yet.';})();
</script></body></html>""")

mp = os.path.join(S, "main.py"); src = open(mp, encoding="utf-8").read()
if "# OFFLINE_STEP10_V1" not in src:
    open(mp, "a", encoding="utf-8").write("\n# OFFLINE_STEP10_V1\nimport review_extra as _rev\n_rev.setup(app)\n")
    print("main.py: review/search/progress routes added")
else: print("main.py already has Step10")

dp = os.path.join(T, "dashboard.html")
if os.path.isfile(dp):
    d = open(dp, encoding="utf-8").read()
    if 'href="/review"' not in d:
        d = d.replace('<div class="grid">', '<p style="margin-bottom:14px"><a href="/review">🧑‍🏫 Teacher review</a> · <a href="/me">📈 Student progress</a> · <a href="/learn">📚 Library</a></p><div class="grid">', 1)
        open(dp, "w", encoding="utf-8").write(d); print("dashboard nav added")
    else: print("dashboard nav already present")
print("STEP10 COMPLETE")
