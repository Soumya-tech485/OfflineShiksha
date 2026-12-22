import os, sys, json, subprocess
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server")
SC = os.path.join(R, "scripts"); DO = os.path.join(R, "docs"); AS = os.path.join(R, "android_app", "app", "src", "main", "assets")
sys.path.insert(0, S)
import syllabus_data
os.makedirs(AS, exist_ok=True)

# --- 1. export capsules + syllabus for the APK ---
ST = os.path.join(S, "capsules_store"); caps = []
for cid in sorted(os.listdir(ST)):
    mp = os.path.join(ST, cid, "manifest.json"); cp = os.path.join(ST, cid, "content.json")
    if os.path.isfile(mp) and os.path.isfile(cp):
        m = json.load(open(mp, encoding="utf-8")); c = json.load(open(cp, encoding="utf-8"))
        if m.get("review_status") == "teacher-verified": caps.append(dict(manifest=m, **c))
ids = {c["manifest"]["id"] for c in caps}
json.dump(caps, open(os.path.join(AS, "capsules.json"), "w", encoding="utf-8"), ensure_ascii=False)
SYL = {}
for g, subs in syllabus_data.SYLLABUS.items():
    SYL[g] = {subj: [{"num": n, "id": i, "title_en": te, "title_hi": th, "capsule_id": cap, "ready": bool(cap) and cap in ids}
                     for (n, i, te, th, cap) in rows] for subj, rows in subs.items()}
print("APK capsules:", len(caps))

# --- 2. new self-contained APK student app with syllabus picker ---
APP = r'''<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--bg:#f5f6fb;--sf:#fff;--sf2:#f8f9fd;--tx:#0d1220;--mu:#667085;--ln:#e6e8f0;--br:#4f46e5;--brs:#eef0ff;--ok:#0a8754;--oks:#e8f7ef;--wn:#b45309;--wns:#fdf4e3;--bd:#dc2653;--bds:#fdecef;--gd:linear-gradient(135deg,#4f46e5,#7c3aed 52%,#c026d3)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans","Noto Sans Devanagari",sans-serif;line-height:1.55;padding:14px;max-width:640px;margin:auto}
.card{background:var(--sf);border:1px solid var(--ln);border-radius:20px;padding:20px;margin-bottom:14px;box-shadow:0 1px 2px rgba(16,24,40,.05),0 12px 32px -16px rgba(16,24,40,.18)}
.hero{background:var(--gd);border:none;color:#fff}.hero h1,.hero p{color:#fff}h1{font-size:26px;margin:0 0 4px;letter-spacing:-.03em}h2{font-size:17px;margin:0 0 12px}
.sub{color:var(--mu);font-size:13.5px}.hero .sub{color:rgba(255,255,255,.85)}
.btn{display:block;width:100%;padding:14px;border:none;border-radius:14px;background:var(--gd);color:#fff;font:inherit;font-weight:700;cursor:pointer;margin-top:8px}
.btn.ghost{background:var(--sf2);color:var(--tx);border:1px solid var(--ln)}.btn.warn{background:var(--wns);color:var(--wn);border:1px solid var(--wn)}
.seg{display:flex;background:var(--sf2);border:1px solid var(--ln);border-radius:999px;padding:4px;gap:4px;margin-top:12px}
.seg button{flex:1;border:none;background:transparent;border-radius:999px;padding:10px;color:var(--mu);font-weight:700;cursor:pointer}
.seg button.on{background:var(--gd);color:#fff}
input,select,textarea{width:100%;background:var(--sf2);color:var(--tx);border:1.5px solid var(--ln);border-radius:14px;padding:12px 14px;font:inherit;margin-bottom:8px}
.row{display:flex;align-items:center;gap:10px;width:100%;text-align:left;padding:13px 15px;border:1px solid var(--ln);border-radius:14px;background:var(--sf);cursor:pointer;font:inherit;color:var(--tx);margin-bottom:8px}
.row b{font-size:15px}.chip{margin-left:auto;padding:4px 11px;border-radius:999px;font-size:12px;font-weight:700}
.chip.ok{background:var(--oks);color:var(--ok)}.chip.wn{background:var(--wns);color:var(--wn)}
.opt{display:block;width:100%;text-align:left;border:1.5px solid var(--ln);background:var(--sf);border-radius:14px;padding:14px 16px;margin-bottom:9px;font-size:16px;font-weight:600;cursor:pointer}
.opt.sel{border-color:var(--br);background:var(--brs)}
.mcbox{background:var(--bds);border-left:4px solid var(--bd);border-radius:12px;padding:14px;margin-top:12px}
.okbox{background:var(--oks);border-left:4px solid var(--ok);border-radius:12px;padding:14px;margin-top:12px}
.pillrow{display:flex;gap:8px;align-items:center;margin-bottom:12px}.pill{padding:4px 11px;border-radius:999px;font-size:12px;font-weight:700}
.pill.ok{background:var(--oks);color:var(--ok)}.pill.bd{background:var(--bds);color:var(--bd)}
.hide{display:none!important}.aitxt{margin-top:12px;padding:14px;background:var(--sf2);border-radius:12px;border-left:4px solid var(--br);white-space:pre-wrap;font-size:15px}
</style></head><body>
<div class="card hero"><h1>OfflineShiksha</h1><p class="sub">Your whole year, in your pocket, with zero internet.</p>
<div class="seg"><button id="ben" class="on" onclick="setLang('en')">English</button><button id="bhi" onclick="setLang('hi')">हिंदी</button></div></div>
<div class="card" id="login"><h2>Enter classroom</h2>
<input id="stu" value="STU011" placeholder="Student code">
<select id="gs"><option value="6">Class 6</option><option value="7" selected>Class 7</option><option value="8">Class 8</option></select>
<button class="btn" onclick="start()">Enter</button></div>
<div class="card hide" id="picker"><div class="pillrow"><span class="pill ok" id="net">offline-ready</span><span class="pill bd" id="pend">0 pending</span>
<button class="btn ghost" style="width:auto;margin:0 0 0 auto;padding:9px 14px" onclick="sync()">Sync</button></div>
<div id="pl" class="stack"></div></div>
<div class="card hide" id="lesson"><h2 id="lt"></h2><p id="lx" style="font-size:16px"></p><button class="btn" onclick="showQuiz()">Start quiz</button></div>
<div class="card hide" id="quiz"><h2 id="qq"></h2><div id="qo"></div><button class="btn hide" id="sub" onclick="check()">Submit</button></div>
<div class="card hide" id="fb"><div id="fbc"></div><button class="btn hide" id="next" onclick="next()">Next concept</button>
<button class="btn warn" onclick="flag()">Flag confusing item</button></div>
<div class="card hide" id="aicard"><h2>Ask the AI tutor</h2><textarea id="aq" rows="3" placeholder="Your doubt..."></textarea>
<button class="btn" onclick="ask()">Ask</button><div id="ar" class="aitxt hide"></div></div>
<div class="card hide" id="set"><h2>Teacher hub</h2><input id="hub" placeholder="http://192.168.1.5:8000">
<button class="btn ghost" onclick="save()">Save settings</button></div>
<script>
var SYL=__SYL__;var CAPS=JSON.parse(Android.capsules());
var lang='en',code='STU011',cap=null,ci=0,cq=null,cqR=null,sel=-1,mode='main';
function show(i){document.getElementById(i).classList.remove('hide')}function hide(i){document.getElementById(i).classList.add('hide')}
function grade(){return localStorage.getItem('os_grade')||'7'}
function pend(){document.getElementById('pend').textContent=Android.pending()+' pending'}
function save(){Android.setHub(document.getElementById('hub').value);Android.setStudent(code)}
function sync(){document.getElementById('pend').textContent=Android.sync();pend()}
function start(){code=document.getElementById('stu').value||'STU011';localStorage.setItem('os_grade',document.getElementById('gs').value);
 document.getElementById('hub').value=Android.hub();hide('login');show('picker');show('aicard');show('set');renderPicker();pend()}
function setLang(l){lang=l;document.getElementById('ben').className=l==='en'?'on':'';document.getElementById('bhi').className=l==='hi'?'on':'';if(cap)lesson();if(cq)render()}
function renderPicker(){var g=grade(),s=SYL[g]||{},h='',cur='';
 for(var subj in s){h+='<div class="sub" style="margin:10px 0 6px;text-transform:uppercase;letter-spacing:.07em;font-weight:800">'+subj+'</div>';
  s[subj].forEach(function(ch){ if(ch.ready){h+='<button class="row" onclick="pick(\''+ch.capsule_id+'\')"><div><b>'+ch.num+'. '+ch.title_en+'</b> · '+ch.title_hi+'</div><span class="chip ok">Open</span></button>';}
   else{h+='<button class="row" onclick="req(\''+ch.id+'\',\''+ch.title_en.replace(/'/g,'')+'\')"><div><b>'+ch.num+'. '+ch.title_en+'</b> · '+ch.title_hi+'<div class="sub">in preparation</div></div><span class="chip wn">Request</span></button>';} });}
 document.getElementById('pl').innerHTML=h}
function req(cid,t){Android.queue(JSON.stringify({path:'/api/request',data:{student_code:code,grade:grade(),chapter:cid,title:t}}));pend()}
function pick(id){for(var i=0;i<CAPS.length;i++)if(CAPS[i].manifest.id===id){cap=CAPS[i];ci=0;hide('picker');lesson();return}}
function lesson(){if(ci>=cap.concepts.length){document.getElementById('lt').textContent='Chapter complete';document.getElementById('lx').textContent='';show('lesson');hide('quiz');hide('fb');return}
 var c=cap.concepts[ci],l=null;for(var i=0;i<cap.lessons.length;i++)if(cap.lessons[i].concept_id===c.id)l=cap.lessons[i];
 document.getElementById('lt').textContent=c['title_'+lang];document.getElementById('lx').textContent=l['text_'+lang];show('lesson');hide('quiz');hide('fb')}
function showQuiz(){var c=cap.concepts[ci];cq=null;for(var i=0;i<cap.quizzes.length;i++)if(cap.quizzes[i].concept_id===c.id)cq=cap.quizzes[i];mode='main';sel=-1;render();hide('lesson');show('quiz')}
function render(){var q=mode==='main'?cq:cqR;document.getElementById('qq').textContent=q['question_'+lang];var b=document.getElementById('qo');b.innerHTML='';sel=-1;hide('sub');
 q.options.forEach(function(o,i){var t=typeof o==='string'?o:o.text;var d=document.createElement('button');d.className='opt';d.textContent=t;
  d.onclick=function(){sel=i;var a=b.querySelectorAll('.opt');for(var k=0;k<a.length;k++)a[k].className='opt';d.className='opt sel';show('sub')};b.appendChild(d)})}
function send(qid,con,ch,ok,mc){Android.queue(JSON.stringify({path:'/api/submit_result',data:{student_code:code,capsule_id:cap.manifest.id,question_id:qid,concept_id:con,chosen:ch,correct:ok?1:0,misconception_id:mc}}));pend()}
function check(){if(sel<0)return;
 if(mode==='main'){var ok=sel===cq.correct,mc=cq.options[sel].misconception_id||'';send(cq.id,cq.concept_id,sel,ok,mc);hide('quiz');show('fb');hide('next');
  if(ok){document.getElementById('fbc').innerHTML='<div class="okbox"><b>Correct.</b> This concept is sticking.</div>';show('next')}
  else{var m=cap.misconceptions[mc]||{};document.getElementById('fbc').innerHTML='<div class="mcbox"><b>Not quite.</b> '+((m['mini_lesson_'+lang])||'Review and retry.')+'</div>';
   if(m.retest){cqR=m.retest;mode='retest';render();show('quiz');hide('fb')}}}
 else{var ok2=sel===cqR.correct;send(cq.id+'-retest',cq.concept_id,sel,ok2,'');hide('quiz');show('fb');
  document.getElementById('fbc').innerHTML=ok2?'<div class="okbox"><b>Re-test passed.</b> Misconception fixed.</div>':'<div class="mcbox">Review again tomorrow.</div>';show('next');mode='main'}}
function next(){ci++;lesson()}
function flag(){var n=prompt('What is confusing?')||'';Android.queue(JSON.stringify({path:'/api/flag',data:{student_code:code,capsule_id:cap.manifest.id,item_id:cq?cq.id:'lesson',note:n}}));pend()}
function ask(){var q=document.getElementById('aq').value.trim();if(!q||!cap)return;var a=Android.ask(q,cap.manifest.id,cap.manifest.subject);
 var r=document.getElementById('ar');r.textContent=a;show('ar')}
</script></body></html>'''
open(os.path.join(AS, "app.html"), "w", encoding="utf-8").write(APP.replace("__SYL__", json.dumps(SYL, ensure_ascii=False)))
print("APK app.html refreshed with syllabus picker")

# --- 3. regenerate docs ---
subprocess.run([sys.executable, os.path.join(SC, "make_submission.py")], check=False)
MAP = [
 ("§1 Offline knowledge layer; swap the capsule", "Multi-capsule engine; maths+science+health+agri on one engine", "/learn"),
 ("§4 Five components", "Factory, student app (web+PWA+APK), hub, sync, dashboard — all present", "/ , /student"),
 ("§5 Device tiers", "Tier 0 no-LLM web+APK; Tier 2 hub Qwen2.5-1.5B; APK bundles Tier 0", "/student"),
 ("§6 Capsule format + delta", "Signed manifest/concepts/lessons/quizzes/misconceptions; delta patches kilobytes", "/delta"),
 ("§7 Factory + review gate", "Authoring, auto checks, staging, teacher approve, sign-on-publish", "/author, /review"),
 ("§8.1.15 Misconception routing", "Wrong option -> mini-lesson -> re-test", "/student"),
 ("§8.1.16 Mastery + streaks", "BKT mastery map, private, no leaderboards", "/me"),
 ("§8.2 Grounded AI + not-sure", "AI answers from ALL approved chapters + reference notes; refusals log gaps", "/api/ask_global"),
 ("§10 Dashboard v1", "Heatmap+activity, who-needs-help, feedback, trust, content-requests", "/"),
 ("§11 Distribution", "Signed chunks, USB seeding, tamper reject, resumable, revocation", "/delta"),
 ("§12 Privacy DPDP", "On-hub data; PIN anonymized aggregates export", "/export"),
 ("NEW Class-wise syllabus", "Full CBSE year per class, chapter-numbered; ready vs in-preparation + Request", "/student picker"),
 ("NEW Role separation", "Student nav vs teacher nav; teacher pages PIN-gated", "ui.js gate"),
 ("NEW Assignments", "Teacher broadcasts to a class; pinned banner in student app", "/ dashboard card"),
]
rows = "".join("<tr><td><b>" + a + "</b></td><td>" + b + "</td><td><code>" + c + "</code></td></tr>" for a, b, c in MAP)
open(os.path.join(DO, "system_map.html"), "w", encoding="utf-8").write(
 "<html><head><meta charset='utf-8'><title>System Map</title><style>body{font-family:system-ui;max-width:900px;margin:auto;padding:24px}h1{color:#4f46e5}table{width:100%;border-collapse:collapse;font-size:13px}td{padding:8px;border-bottom:1px solid #e2e8f0;vertical-align:top}code{background:#eef2ff;padding:1px 6px;border-radius:6px}</style></head><body><h1>OfflineShiksha — coverage map (updated)</h1><table><tr><th>Doc / feature</th><th>Built</th><th>See</th></tr>" + rows + "</table></body></html>")
RB = ["# Demo-Day Runbook (updated)",
 "## Before", "- ./run.sh then python3 verify_all.py; all CORE PASS.",
 "- Print submission.html, system_map.html, judge_qa.html, runbook.html.",
 "- Phone same Wi-Fi; open /student once; tap Save lessons for offline.",
 "## Demo beats", "- Dashboard: heatmap + who-needs-help + content-requests card.",
 "- Student: pick class -> full-year chapter list; open a READY chapter; switch Hindi.",
 "- Wrong tagged answer -> red misconception box -> re-test -> green fixed.",
 "- Request an in-preparation chapter -> appears in teacher content-requests.",
 "- AI in-syllabus doubt (any chapter of the class) -> grounded answer; off-syllabus -> not sure + logged.",
 "- Broadcast assignment -> student sees pinned banner -> Start assignment.",
 "- /review publish blocked until approved; approve; publish+sign.",
 "- /delta kilobytes fix; /export wrong PIN 403 then anonymized.",
 "## Fallbacks", "- Server down: ./run.sh. Phone can't reach: two laptop tabs as two phones.",
 "- Teacher pages ask PIN 1234 (change in server/hub_pin.txt).",
 "- AI offline: lessons/quizzes still work; say AI is an upgrade, Tier 0 never depends on it.",
 "## Do NOT claim", "- No village pilot yet. No voice/OCR (Phase 2-3). APK is debug-signed CI build."]
out = []
for ln in RB:
    if ln.startswith("## "): out.append("<h2>" + ln[3:] + "</h2>")
    elif ln.startswith("# "): out.append("<h1>" + ln[2:] + "</h1>")
    elif ln.startswith("- "): out.append("<li>" + ln[2:] + "</li>")
    else: out.append("<p>" + ln + "</p>")
open(os.path.join(DO, "runbook.html"), "w", encoding="utf-8").write(
 "<html><head><meta charset='utf-8'><title>Runbook</title><style>body{font-family:system-ui;max-width:800px;margin:auto;padding:24px;line-height:1.6}h1{color:#4f46e5}li{margin-left:18px}</style></head><body>" + "".join(out) + "</body></html>")
open(os.path.join(DO, "runbook.md"), "w", encoding="utf-8").write("\n".join(RB) + "\n")
print("docs regenerated")
subprocess.run([sys.executable, os.path.join(SC, "make_bundle.py")], check=False)
print("STEP23 FINISH COMPLETE")
