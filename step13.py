import os, json, sys
from datetime import date
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server")
T = os.path.join(S, "templates"); SG = os.path.join(R, "factory", "staging"); DO = os.path.join(R, "docs")
for d in (T, SG, DO): os.makedirs(d, exist_ok=True)

HEALTH = {
 "manifest": {"id":"health-all-water","version":"1.0.0","subject":"health","grade":0,"board":"community",
  "languages":["en","hi"],"title_en":"Safe Drinking Water","title_hi":"सुरक्षित पीने का पानी",
  "created":str(date.today()),"review_status":"unreviewed"},
 "concepts":[
  {"id":"water-germs","title_en":"Clear water is not always safe","title_hi":"साफ दिखने वाला पानी हमेशा सुरक्षित नहीं","prereq":[]},
  {"id":"water-boil","title_en":"Making water safe at home","title_hi":"घर पर पानी सुरक्षित बनाना","prereq":["water-germs"]}],
 "lessons":[
  {"concept_id":"water-germs",
   "text_en":"Germs in water are too small to see. Handpump or pond water can look clear and still cause diarrhoea, especially in the monsoon. Clear looks and a normal smell do not prove water is safe.",
   "text_hi":"पानी के कीटाणु इतने छोटे होते हैं कि दिखते नहीं। हैंडपंप या तालाब का पानी साफ दिखकर भी दस्त दे सकता है, खासकर बरसात में। साफ दिखना और सामान्य गंध सुरक्षित होने का सबूत नहीं है।",
   "examples":["Monsoon: handpump water looks clear, illness rises","Cloth-strained pond water still causes diarrhoea"],
   "summary_en":"Germs are invisible. Clear is not the same as safe.","summary_hi":"कीटाणु दिखते नहीं। साफ दिखना सुरक्षित होना नहीं है।"},
  {"concept_id":"water-boil",
   "text_en":"Bring water to a rolling boil and keep it boiling for about one minute. Boiling kills germs. Straining through cloth only removes dirt, not germs. Store boiled water covered, and use a clean ladle, not hands.",
   "text_hi":"पानी को उबालें और लगभग एक मिनट तक उबलने दें। उबालने से कीटाणु मरते हैं। कपड़े से छानने पर सिर्फ गंदगी हटती है, कीटाणु नहीं। उबला पानी ढककर रखें और साफ चम्मच से निकालें, हाथ से नहीं।",
   "examples":["Rolling boil for one minute","Covered pot + clean ladle"],
   "summary_en":"Boil, cover, and serve with a clean ladle.","summary_hi":"उबालें, ढकें, साफ चम्मच से परोसें।"}],
 "quizzes":[
  {"id":"w1","concept_id":"water-germs",
   "question_en":"Handpump water looks clear. Is it safe to drink?",
   "question_hi":"हैंडपंप का पानी साफ दिखता है। क्या पीना सुरक्षित है?",
   "options":[{"text":"Yes, clear means safe","misconception_id":"MC-CLEAR-SAFE"},
              {"text":"Not always, germs are invisible","misconception_id":""},
              {"text":"Yes, if it smells normal","misconception_id":"MC-SMELL-TEST"}],
   "correct":1},
  {"id":"w2","concept_id":"water-boil",
   "question_en":"Best way to make water safe at home?",
   "question_hi":"घर पर पानी सुरक्षित बनाने का सबसे अच्छा तरीका?",
   "options":[{"text":"Strain through a cloth","misconception_id":"MC-CLOTH-GERMS"},
              {"text":"Boil it properly","misconception_id":""},
              {"text":"Let it settle overnight","misconception_id":"MC-CLOTH-GERMS"}],
   "correct":1}],
 "misconceptions":{
  "MC-CLEAR-SAFE":{"desc_en":"Believes clear water is safe","desc_hi":"मानता है साफ पानी सुरक्षित है",
   "mini_lesson_en":"Germs cannot be seen. Clear water can still make you ill. Boiling is what makes it safe.",
   "mini_lesson_hi":"कीटाणु दिखते नहीं। साफ पानी भी बीमार कर सकता है। उबालना ही सुरक्षित बनाता है।",
   "activity_en":"5-min: show a glass of clear water and a magnifier; discuss what you cannot see.",
   "activity_hi":"5 मिनट: साफ पानी का गिलास और आवर्धक लेंस दिखाएँ; चर्चा करें जो दिखता नहीं।",
   "retest":{"question_en":"Clear water is always safe?","question_hi":"साफ पानी हमेशा सुरक्षित है?","options":["Yes","No","Only in summer"],"correct":1}},
  "MC-SMELL-TEST":{"desc_en":"Uses smell as a safety test","desc_hi":"गंध को सुरक्षा की कसौटी मानता है",
   "mini_lesson_en":"Smell tells you about rot, not germs. Water with no smell can still carry disease.",
   "mini_lesson_hi":"गंध सड़न बताती है, कीटाणु नहीं। बिना गंध का पानी भी बीमारी दे सकता है।",
   "activity_en":"5-min: smell vs safety sorting cards for milk, water, and food.",
   "activity_hi":"5 मिनट: दूध, पानी, भोजन के लिए गंध बनाम सुरक्षा कार्ड छाँटें।",
   "retest":{"question_en":"No smell means water is safe?","question_hi":"गंध नहीं तो पानी सुरक्षित?","options":["Yes","No","Sometimes yes"],"correct":1}},
  "MC-CLOTH-GERMS":{"desc_en":"Thinks cloth straining or settling removes germs","desc_hi":"सोचता है कपड़े से छानना या बैठने देना कीटाणु हटाता है",
   "mini_lesson_en":"Cloth removes dirt. Settling drops mud. Neither kills germs. Only boiling does.",
   "mini_lesson_hi":"कपड़ा गंदगी हटाता है। बैठने से मिट्टी बैठती है। दोनों कीटाणु नहीं मारते। सिर्फ उबालना मारता है।",
   "activity_en":"5-min: muddy water through cloth, then ask what is still in it.",
   "activity_hi":"5 मिनट: गंदा पानी कपड़े से छानें, फिर पूछें उसमें अब भी क्या है।",
   "retest":{"question_en":"Which kills germs?","question_hi":"कौन कीटाणु मारता है?","options":["Cloth filter","Boiling","Settling"],"correct":1}}}}

hd = os.path.join(SG, "health-all-water"); os.makedirs(hd, exist_ok=True)
json.dump(HEALTH["manifest"], open(os.path.join(hd,"manifest.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump({k:v for k,v in HEALTH.items() if k!="manifest"}, open(os.path.join(hd,"content.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("staged second-domain capsule: health-all-water")

open(os.path.join(S,"author_extra.py"),"w",encoding="utf-8").write('''import os, json
from datetime import date
from fastapi import Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
BASE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(BASE)
T = os.path.join(BASE, "templates"); SG = os.path.join(ROOT, "factory", "staging")
def pin():
    p = os.path.join(BASE, "hub_pin.txt")
    if not os.path.isfile(p): open(p, "w").write("1234")
    return open(p).read().strip()
def build(d):
    cid = d["capsule_id"].strip()
    mc = "MC-" + cid.upper().replace("-", "")[:10] + "-1"
    opts = [{"text": d["o0"], "misconception_id": mc}, {"text": d["o1"], "misconception_id": ""}, {"text": d["o2"], "misconception_id": mc}]
    correct = int(d["correct"])
    opts[correct]["misconception_id"] = ""
    for i, o in enumerate(opts):
        if i != correct: o["misconception_id"] = mc
    con = d["capsule_id"] + "-c1"
    return {"manifest": {"id": cid, "version": "1.0.0", "subject": d["subject"], "grade": int(d["grade"]),
              "board": "custom", "languages": ["en","hi"], "title_en": d["title_en"], "title_hi": d["title_hi"],
              "created": str(date.today()), "review_status": "unreviewed"},
            "concepts": [{"id": con, "title_en": d["concept_en"], "title_hi": d["concept_hi"], "prereq": []}],
            "lessons": [{"concept_id": con, "text_en": d["text_en"], "text_hi": d["text_hi"],
                         "examples": [], "summary_en": d["concept_en"], "summary_hi": d["concept_hi"]}],
            "quizzes": [{"id": "a1", "concept_id": con, "question_en": d["q_en"], "question_hi": d["q_hi"],
                         "options": opts, "correct": correct}],
            "misconceptions": {mc: {"desc_en": d["mc_en"], "desc_hi": d["mc_hi"],
              "mini_lesson_en": d["mini_en"], "mini_lesson_hi": d["mini_hi"],
              "activity_en": d["act_en"], "activity_hi": d["act_hi"],
              "retest": {"question_en": d["rt_en"], "question_hi": d["rt_hi"],
                         "options": [d["r0"], d["r1"], d["r2"]], "correct": int(d["rcorrect"])}}}}
def validate(c):
    e = []
    if not c["manifest"]["id"]: e.append("capsule id empty")
    for l in c["lessons"]:
        if not l["text_en"].strip() or not l["text_hi"].strip(): e.append("lesson needs both languages")
        avg = sum(len(s.split()) for s in l["text_en"].split(".")) / max(1, len(l["text_en"].split(".")))
        if avg > 25: e.append("reading level too high (avg words/sentence " + str(round(avg)) + ")")
    for q in c["quizzes"]:
        if not (0 <= q["correct"] < len(q["options"])): e.append("correct index out of range")
        if any(not o["text"].strip() for o in q["options"]): e.append("empty option")
        if q["options"][q["correct"]]["misconception_id"]: e.append("correct option must not be tagged")
        for i, o in enumerate(q["options"]):
            if i != q["correct"] and o["misconception_id"] not in c["misconceptions"]: e.append("distractor tag unresolved")
    for k, v in c["misconceptions"].items():
        if not v["mini_lesson_en"].strip() or not v["mini_lesson_hi"].strip(): e.append("mini-lesson needs both languages")
        if not (0 <= v["retest"]["correct"] < len(v["retest"]["options"])): e.append("re-test correct index invalid")
    return e
def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    tpl = Jinja2Templates(directory=T)
    async def page(request: Request):
        try: return tpl.TemplateResponse(request, "author.html", {})
        except TypeError: return tpl.TemplateResponse("author.html", {"request": request})
    async def create(payload: str = Form(...), p: str = Form("")):
        if p != pin(): raise HTTPException(403, "wrong teacher PIN")
        d = json.loads(payload); c = build(d); errs = validate(c)
        if errs: raise HTTPException(400, "; ".join(errs))
        cid = c["manifest"]["id"]; dest = os.path.join(SG, cid); os.makedirs(dest, exist_ok=True)
        json.dump(c["manifest"], open(os.path.join(dest,"manifest.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
        json.dump({k:v for k,v in c.items() if k!="manifest"}, open(os.path.join(dest,"content.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
        return {"status": "staged", "capsule_id": cid, "next": "/review"}
    for path, fn, meth in [("/author", page, ["GET"]), ("/api/author/create", create, ["POST"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
''')

open(os.path.join(T,"author.html"),"w",encoding="utf-8").write("""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Author a capsule</title><style>
body{font-family:system-ui;max-width:760px;margin:auto;padding:18px;background:#f8fafc;color:#0f172a}
h1{color:#2563eb;font-size:22px}.card{background:#fff;border-radius:12px;padding:16px;margin-bottom:14px;box-shadow:0 2px 8px rgba(0,0,0,.06)}
input,textarea,select{width:100%;padding:10px;border:1px solid #cbd5e1;border-radius:8px;box-sizing:border-box;font-family:inherit;font-size:14px;margin-bottom:8px}
label{font-size:12px;font-weight:700;color:#475569}button{padding:12px 18px;border:none;border-radius:10px;background:#2563eb;color:#fff;font-weight:600;cursor:pointer}
.row{display:flex;gap:10px}.row>div{flex:1}
</style></head><body><h1>✍️ Teacher authoring — no developer needed</h1>
<div class="card"><label>Teacher PIN</label><input id="pin" type="password" value="1234" style="width:140px"></div>
<div class="card"><h3>1. Capsule</h3>
<div class="row"><div><label>Capsule ID</label><input id="capsule_id" value="agri-all-seeds"></div>
<div><label>Subject</label><select id="subject"><option>agriculture</option><option>health</option><option>mathematics</option><option>science</option><option>schemes</option></select></div>
<div><label>Grade (0 = all ages)</label><input id="grade" value="0"></div></div>
<div class="row"><div><label>Title (English)</label><input id="title_en" value="Seed Storage"></div><div><label>Title (Hindi)</label><input id="title_hi" value="बीज भंडारण"></div></div>
<div class="row"><div><label>Concept (English)</label><input id="concept_en" value="Keep seeds dry"></div><div><label>Concept (Hindi)</label><input id="concept_hi" value="बीज सूखे रखें"></div></div>
<label>Lesson English</label><textarea id="text_en" rows="3">Seeds spoil when they take up moisture. Dry seeds in shade, not strong sun. Store in a sealed container off the floor. Damp seed loses germination and grows fungus.</textarea>
<label>Lesson Hindi</label><textarea id="text_hi" rows="3">नमी लेने पर बीज खराब होते हैं। बीज छाया में सुखाएँ, तेज धूप में नहीं। बंद डिब्बे में जमीन से ऊपर रखें। नम बीज की अंकुरण क्षमता घटती है और फफूंद लगती है।</textarea></div>
<div class="card"><h3>2. Quiz (option order matters)</h3>
<div class="row"><div><label>Question English</label><input id="q_en" value="Where should seed be dried?"></div><div><label>Question Hindi</label><input id="q_hi" value="बीज कहाँ सुखाना चाहिए?"></div></div>
<input id="o0" value="In strong direct sun"><input id="o1" value="In shade with airflow"><input id="o2" value="On the wet floor">
<label>Correct option index (0,1,2)</label><input id="correct" value="1" style="width:100px"></div>
<div class="card"><h3>3. The misconception behind the wrong answers</h3>
<div class="row"><div><label>Description English</label><input id="mc_en" value="Thinks hotter sun dries seed better"></div><div><label>Description Hindi</label><input id="mc_hi" value="सोचता है तेज धूप बीज बेहतर सुखाती है"></div></div>
<label>Mini-lesson English</label><textarea id="mini_en" rows="2">Strong sun overheats the seed and kills the germ inside. Shade with airflow dries safely.</textarea>
<label>Mini-lesson Hindi</label><textarea id="mini_hi" rows="2">तेज धूप बीज को गरम कर अंदर का अंकुर मार देती है। छाया और हवा सुरक्षित सुखाते हैं।</textarea>
<div class="row"><div><label>5-min activity English</label><input id="act_en" value="5-min: compare seed dried in sun vs shade; feel the heat."></div><div><label>Activity Hindi</label><input id="act_hi" value="5 मिनट: धूप और छाया में सुखे बीज तुलना करें; गरमी महसूस करें।"></div></div></div>
<div class="card"><h3>4. Re-test item</h3>
<div class="row"><div><label>Re-test English</label><input id="rt_en" value="Best drying place for seed?"></div><div><label>Re-test Hindi</label><input id="rt_hi" value="बीज सुखाने की best जगह?"></div></div>
<input id="r0" value="Direct sun"><input id="r1" value="Shade with airflow"><input id="r2" value="Wet floor">
<label>Correct index</label><input id="rcorrect" value="1" style="width:100px">
<button onclick="go()">Validate + send to review ➡️</button> <span id="msg"></span></div>
<script>
const F=["capsule_id","subject","grade","title_en","title_hi","concept_en","concept_hi","text_en","text_hi","q_en","q_hi","o0","o1","o2","correct","mc_en","mc_hi","mini_en","mini_hi","act_en","act_hi","rt_en","rt_hi","r0","r1","r2","rcorrect"];
async function go(){const d={};F.forEach(k=>d[k]=document.getElementById(k).value);
 const fd=new FormData();fd.append('payload',JSON.stringify(d));fd.append('p',document.getElementById('pin').value);
 const r=await fetch('/api/author/create',{method:'POST',body:fd});const j=await r.json();
 document.getElementById('msg').innerHTML=r.ok?('✅ Staged <b>'+j.capsule_id+'</b> — now open <a href="/review">/review</a> to approve & publish'):('<span style="color:#dc2626">❌ '+(j.detail||'error')+'</span>');}
</script></body></html>""")

QA = [
 ("How is this different from Kolibri or an offline PDF app?",
  "Those deliver content. We diagnose. Every wrong option carries a misconception id, so a wrong answer routes to the exact mini-lesson and then a re-test. The teacher sees a class heatmap of misconceptions with a suggested 5-minute activity, not just scores."),
 ("Why not just run ChatGPT offline on the phone?",
  "A 1B-class model on a 2-3 GB phone is slow and hallucinates. We invert it: verified content lives in signed capsules, the model only rephrases retrieved text and runs on the teacher hub, not the student phone. Tier 0 works with zero LLM."),
 ("What stops the AI from teaching something wrong?",
  "Retrieval-first grounding plus an explicit 'I am not sure' instruction. Off-syllabus questions return a refusal and are logged as content gaps that flow back to the factory. You can demo this live."),
 ("Does it really run on a 6000-rupee phone?",
  "Tier 0 is plain content, quizzes and local storage - no model. We built a device-lab page that measures cold start, fetch time, RAM and battery delta on each handset, so this is measured, not claimed."),
 ("How good is the Hindi?",
  "Content is human-reviewed before it ships; the review tool blocks publishing until a teacher approves each item. We do not ship raw machine output to children."),
 ("How does content reach a village with no internet?",
  "Three ways: local Wi-Fi hotspot from the hub, USB/SD seeding on a mule day, and content-addressed chunk sync that resumes and deduplicates. A fix to one lesson ships as a delta patch of kilobytes."),
 ("What if someone tampers with content on the mule network?",
  "Every capsule manifest is Ed25519 signed and every chunk is hash-verified. Flip one byte and the receiving hub rejects it. We also implemented key revocation, which invalidates every capsule instantly."),
 ("Children's data and the DPDP Act?",
  "Learning data stays on the hub. Export is PIN-protected and emits only concept-level counts - no names, no codes, no phone numbers. Parental consent flow is a pre-launch legal gate, not an afterthought."),
 ("Who pays for this?",
  "Free for students and families forever. Institutions - state education departments, NGOs, CSR - license per village or district. The same engine sells health, agriculture and scheme capsules."),
 ("What is your moat? A competitor can copy the app.",
  "The moat is the teacher-verified signed capsule library, the misconception-tagged format, and a working distribution network. A rival can copy a model in a weekend; they cannot copy a trusted library and a village mule network."),
 ("Why a laptop hub instead of phone-only?",
  "One stronger device per village amortises the cost of the bigger model across 30 students, and gives the teacher a dashboard. Student phones stay cheap and cool. The doc's tier design is exactly this."),
 ("What have you actually measured?",
  "Capsule bytes, delta patch savings, answer events, misconception counts, content gaps, and device benchmarks. The submission page is auto-generated from the live database, not typed by hand."),
 ("What happens if the teacher leaves?",
  "Content is already signed and cached on student phones; lessons, quizzes and re-tests keep working offline. The hub role can be transferred to another phone by re-seeding from USB."),
 ("What is not built yet?",
  "A native Kotlin APK (we ship an installable offline web app today), speech recognition and pre-rendered audio, and a real village pilot. Those are Phase 2-4, and we are honest about it."),
]
md = ["# OfflineShiksha - Judge Q&A"]
for q, a in QA: md += ["## " + q, a]
open(os.path.join(DO,"judge_qa.md"),"w",encoding="utf-8").write("\n".join(md)+"\n")
out = []
for ln in md:
    if ln.startswith("## "): out.append("<h2>"+ln[3:]+"</h2>")
    elif ln.startswith("# "): out.append("<h1>"+ln[2:]+"</h1>")
    else: out.append("<p>"+ln+"</p>")
open(os.path.join(DO,"judge_qa.html"),"w",encoding="utf-8").write("<html><head><meta charset='utf-8'><title>Judge Q&A</title><style>body{font-family:system-ui;max-width:820px;margin:auto;padding:26px;line-height:1.6}h1{color:#2563eb}h2{margin-top:20px;font-size:17px;color:#0f172a}p{color:#334155}@media print{button{display:none}}</style></head><body><button onclick='window.print()' style='padding:10px 16px;border:none;border-radius:8px;background:#2563eb;color:#fff;font-weight:600'>Print / Save PDF</button>"+"".join(out)+"</body></html>")
print("wrote docs/judge_qa.md and docs/judge_qa.html")

mp = os.path.join(S,"main.py"); src = open(mp,encoding="utf-8").read()
if "# OFFLINE_STEP13_V1" not in src:
    open(mp,"a",encoding="utf-8").write("\n# OFFLINE_STEP13_V1\nimport author_extra as _au\n_au.setup(app)\n")
    print("main.py: authoring routes added")
else: print("main.py already has Step13")

dp = os.path.join(T,"dashboard.html")
if os.path.isfile(dp):
    d = open(dp,encoding="utf-8").read()
    if 'href="/author"' not in d:
        d = d.replace('<div class="grid">','<p style="margin-bottom:14px"><a href="/author">✍️ Teacher authoring</a></p><div class="grid">',1)
        open(dp,"w",encoding="utf-8").write(d); print("dashboard nav added")
print("STEP13 COMPLETE")
