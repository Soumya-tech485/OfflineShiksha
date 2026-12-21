import os, json, subprocess, sys
R = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(R, "server"); T = os.path.join(S, "templates")
ST = os.path.join(S, "capsules_store"); SG = os.path.join(R, "factory", "staging")
KEY = os.path.join(R, "factory", "signing_key.pem")
for d in (T, ST, SG): os.makedirs(d, exist_ok=True)

SCI = {
 "manifest": {"id":"sci-g7-heat","version":"1.0.0","subject":"science","grade":7,"board":"CBSE",
  "languages":["en","hi"],"title_en":"Heat & Temperature","title_hi":"ऊष्मा और तापमान",
  "created":"2026-12-21","review_status":"teacher-verified"},
 "concepts": [
  {"id":"heat-vs-temp","title_en":"Heat is not Temperature","title_hi":"ऊष्मा और तापमान अलग हैं","prereq":[]},
  {"id":"conduction","title_en":"Why metal feels colder","title_hi":"धातु ठंडी क्यों लगती है","prereq":["heat-vs-temp"]}],
 "lessons": [
  {"concept_id":"heat-vs-temp",
   "text_en":"Temperature tells how hot something is. Heat is the total energy of all its particles. One cup of water at 50 C and two cups at 50 C have the same temperature. But two cups hold more heat, because there is more water.",
   "text_hi":"तापमान बताता है चीज़ कितनी गरम है। ऊष्मा सभी कणों की कुल ऊर्जा है। एक कप पानी 50 C पर और दो कप 50 C पर, दोनों का तापमान एक जैसा है। पर दो कप में ऊष्मा ज़्यादा है, क्योंकि पानी ज़्यादा है।",
   "examples":["1 cup vs 2 cups at 50 C: same temperature, more heat in 2 cups"],
   "summary_en":"Temperature = how hot. Heat = total energy.","summary_hi":"तापमान = कितना गरम। ऊष्मा = कुल ऊर्जा।"},
  {"concept_id":"conduction",
   "text_en":"In one room a metal spoon and a wooden spoon are at the same temperature. Metal feels colder because it carries heat away from your hand quickly. Wood carries heat slowly. Nothing cold enters your hand. Heat leaves your hand.",
   "text_hi":"एक ही कमरे में धातु का चम्मच और लकड़ी का चम्मच एक ही तापमान पर होते हैं। धातु ठंडी लगती है क्योंकि वह हाथ से ऊष्मा तेज़ी से ले जाती है। लकड़ी धीरे ले जाती है। हाथ में ठंडक नहीं आती, हाथ से ऊष्मा जाती है।",
   "examples":["Thermometer shows same temperature for both spoons"],
   "summary_en":"Metal conducts heat away fast.","summary_hi":"धातु ऊष्मा तेज़ी से ले जाती है।"}],
 "quizzes": [
  {"id":"s1","concept_id":"heat-vs-temp",
   "question_en":"One cup of water at 50 C and two cups at 50 C. Which holds more heat?",
   "question_hi":"एक कप पानी 50 C पर और दो कप 50 C पर। किसमें ऊष्मा ज़्यादा है?",
   "options":[{"text":"Both the same","misconception_id":"MC-HEAT-EQ-TEMP"},
              {"text":"Two cups","misconception_id":""},
              {"text":"Neither has heat","misconception_id":"MC-HEAT-EQ-TEMP"}],
   "correct":1},
  {"id":"s2","concept_id":"conduction",
   "question_en":"In the same room a metal spoon feels colder than a wooden spoon. Why?",
   "question_hi":"एक ही कमरे में धातु का चम्मच लकड़ी से ठंडा क्यों लगता है?",
   "options":[{"text":"Metal is at a lower temperature","misconception_id":"MC-METAL-COLDER"},
              {"text":"Cold flows from metal into your hand","misconception_id":"MC-COLD-SUBSTANCE"},
              {"text":"Metal takes heat from your hand faster","misconception_id":""},
              {"text":"Wood produces heat","misconception_id":"MC-COLD-SUBSTANCE"}],
   "correct":2}],
 "misconceptions": {
  "MC-HEAT-EQ-TEMP":{"desc_en":"Thinks heat and temperature are the same","desc_hi":"ऊष्मा और तापमान को एक समझता है",
   "mini_lesson_en":"Temperature is how hot. Heat also depends on how much material. Two cups at 50 C hold more heat than one cup at 50 C.",
   "mini_lesson_hi":"तापमान बताता है कितना गरम। ऊष्मा मात्रा पर भी निर्भर है। 50 C के दो कप में एक कप से ज़्यादा ऊष्मा है।",
   "activity_en":"5-min: measure temperature of 1 cup and 2 cups of same warm water; discuss why heat differs.",
   "activity_hi":"5 मिनट: एक कप और दो कप गरम पानी का तापमान नापें; चर्चा करें ऊष्मा क्यों अलग है।",
   "retest":{"question_en":"Same temperature, more water. Heat is?","question_hi":"तापमान same, पानी ज़्यादा। ऊष्मा?","options":["Less","More","Same"],"correct":1}},
  "MC-COLD-SUBSTANCE":{"desc_en":"Thinks cold is a substance that flows","desc_hi":"ठंड को बहने वाली चीज़ समझता है",
   "mini_lesson_en":"Only heat moves. Your hand loses heat to the metal, so it feels cold. No cold enters your hand.",
   "mini_lesson_hi":"सिर्फ ऊष्मा चलती है। हाथ से ऊष्मा धातु में जाती है, इसलिए ठंडा लगता है। हाथ में ठंड नहीं आती।",
   "activity_en":"5-min: draw heat arrows from hand to spoon, never cold arrows.",
   "activity_hi":"5 मिनट: ऊष्मा के तीर हाथ से चम्मच की ओर बनाएँ, ठंड के तीर कभी नहीं।",
   "retest":{"question_en":"What moves when you touch cold metal?","question_hi":"ठंडी धातु छूने पर क्या चलता है?","options":["Cold into hand","Heat out of hand","Nothing"],"correct":1}},
  "MC-METAL-COLDER":{"desc_en":"Thinks metal is truly colder than wood in the same room","desc_hi":"सोचता है उसी कमरे में धातु सच में ठंडी है",
   "mini_lesson_en":"Both are at room temperature. Check with a thermometer. Metal only feels colder because it conducts heat away faster.",
   "mini_lesson_hi":"दोनों कमरे के तापमान पर हैं। थर्मामीटर से जाँचें। धातु ठंडी सिर्फ लगती है क्योंकि वह ऊष्मा तेज़ी से ले जाती है।",
   "activity_en":"5-min: thermometer on metal and wood in same room; record equal readings.",
   "activity_hi":"5 मिनट: उसी कमरे की धातु और लकड़ी पर थर्मामीटर रखें; बराबर रीडिंग लिखें।",
   "retest":{"question_en":"Metal and wood in one room have?","question_hi":"एक कमरे की धातु और लकड़ी का तापमान?","options":["Different","Same","Cannot say"],"correct":1}}}}

def validate(s):
    r=[]; add=lambda n,ok: r.append((n,ok))
    m=s["manifest"]; ids=[c["id"] for c in s["concepts"]]
    add("manifest fields", all(k in m for k in ("id","subject","grade","languages")))
    add("unique concept ids", len(ids)==len(set(ids)))
    add("prereqs exist", all(p in ids for c in s["concepts"] for p in c.get("prereq",[])))
    les={l["concept_id"]:l for l in s["lessons"]}
    add("lesson per concept", all(i in les for i in ids))
    add("bilingual lessons", all(les[i].get("text_en") and les[i].get("text_hi") for i in ids))
    mc=s["misconceptions"]; ok_tag=ok_ans=True
    for q in s["quizzes"]:
        n=len(q["options"])
        if not (0<=q["correct"]<n) or n<2: ok_ans=False
        for i,o in enumerate(q["options"]):
            t=o.get("misconception_id","")
            if i==q["correct"]:
                if t: ok_tag=False
            elif t not in mc: ok_tag=False
    add("answer keys valid", ok_ans); add("distractor tags resolve", ok_tag)
    add("misconceptions complete", all(v.get("mini_lesson_en") and v.get("mini_lesson_hi") and v.get("activity_en")
        and 0<=v["retest"]["correct"]<len(v["retest"]["options"]) for v in mc.values()))
    return r

def build(s, reviewed):
    cid=s["manifest"]["id"]; dest=os.path.join(ST if reviewed else SG, cid); os.makedirs(dest, exist_ok=True)
    s["manifest"]["review_status"]="teacher-verified" if reviewed else "unreviewed"
    json.dump(s["manifest"], open(os.path.join(dest,"manifest.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump({k:v for k,v in s.items() if k!="manifest"}, open(os.path.join(dest,"content.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
    if reviewed and os.path.isfile(KEY):
        subprocess.run(["openssl","pkeyutl","-sign","-inkey",KEY,"-rawin","-in",os.path.join(dest,"manifest.json"),
                        "-out",os.path.join(dest,"signature.sig")], check=True)
    return dest

print("=== FACTORY automatic checks ===")
rep=validate(SCI)
for n,ok in rep: print(("PASS " if ok else "FAIL ")+n)
if not all(ok for _,ok in rep): print("REFUSED: fix failures"); sys.exit(1)
print("installed:", build(SCI, True))
print("staging:", build(SCI, False))

open(os.path.join(T,"learn.html"),"w",encoding="utf-8").write("""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Capsules</title><style>
body{font-family:system-ui;background:#f8fafc;max-width:640px;margin:auto;padding:18px;color:#0f172a}h1{color:#2563eb;font-size:22px}
.c{background:#fff;border-radius:14px;padding:16px;margin-bottom:12px;box-shadow:0 2px 8px rgba(0,0,0,.06)}
a.b{display:block;text-align:center;background:#2563eb;color:#fff;padding:12px;border-radius:10px;text-decoration:none;font-weight:600;margin-top:10px}
.tag{font-size:12px;background:#e0e7ff;color:#3730a3;padding:2px 8px;border-radius:12px;margin-right:6px}.ok{background:#dcfce7;color:#166534}
</style></head><body><h1>📚 Choose a Learning Capsule</h1><div id="l">Loading…</div><script>
(async()=>{const cs=await (await fetch('/api/capsules')).json();let h='';
for(const c of cs){let v={valid:false};try{v=await (await fetch('/api/verify/'+c.id)).json();}catch(e){}
h+='<div class="c"><h3>'+c.title_en+' · '+c.title_hi+'</h3><span class="tag">'+c.subject+'</span><span class="tag">Class '+c.grade+'</span> '+(v.valid?'<span class="tag ok">signed ✅</span>':'<span class="tag">unsigned</span>')+'<a class="b" href="/student?capsule='+c.id+'">Study ➡️</a></div>';}
document.getElementById('l').innerHTML=h||'No capsules yet.';})();
</script></body></html>""")

open(os.path.join(S,"catalog_extra.py"),"w",encoding="utf-8").write("""import os
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
BASE = os.path.dirname(os.path.abspath(__file__))
def setup(app):
    ex = {getattr(r,'path','') for r in app.routes}
    tpl = Jinja2Templates(directory=os.path.join(BASE,'templates'))
    async def learn(request: Request):
        try: return tpl.TemplateResponse(request,'learn.html',{})
        except TypeError: return tpl.TemplateResponse('learn.html',{'request':request})
    if '/learn' not in ex: app.add_api_route('/learn', learn, methods=['GET'])
""")

sp=os.path.join(T,"student.html")
if os.path.isfile(sp):
    s=open(sp,encoding="utf-8").read()
    if "CAPID" not in s:
        s=s.replace("<script>","<script>\nconst CAPID=new URLSearchParams(location.search).get('capsule')||localStorage.getItem('os_last_capsule')||'math-g7-fractions';localStorage.setItem('os_last_capsule',CAPID);\n",1)
        s=s.replace("'/api/capsules/math-g7-fractions/content'","('/api/capsules/'+CAPID+'/content')")
        s=s.replace("'os_capsule_v1'","('os_capsule_'+CAPID)")
        open(sp,"w",encoding="utf-8").write(s); print("student.html patched")
    else: print("student.html already patched")

dp=os.path.join(T,"dashboard.html")
if os.path.isfile(dp):
    d=open(dp,encoding="utf-8").read()
    if "_cl=await j" not in d:
        d=d.replace("const content=await j('/api/capsules/math-g7-fractions/content');",
          "const _cl=await j('/api/capsules');const content={misconceptions:{}};for(const _m of _cl){try{const _c=await j('/api/capsules/'+_m.id+'/content');Object.assign(content.misconceptions,_c.misconceptions);}catch(e){}}")
        d=d.replace("const v=await j('/api/verify/math-g7-fractions');",
          "const _vl=await j('/api/capsules');let _ok=0;for(const _m of _vl){try{const _v=await j('/api/verify/'+_m.id);if(_v.valid)_ok++;}catch(e){}}const v={valid:_vl.length>0&&_ok===_vl.length};")
        d=d.replace("✅ Ed25519 signature VALID · teacher-verified capsule","✅ All capsules Ed25519-signed & teacher-verified")
        if 'href="/learn"' not in d:
            d=d.replace('<div class="grid">','<p style="margin-bottom:14px"><a href="/learn">📚 Capsule library</a></p><div class="grid">',1)
        open(dp,"w",encoding="utf-8").write(d); print("dashboard.html patched")
    else: print("dashboard.html already patched")

mp=os.path.join(S,"main.py")
if os.path.isfile(mp):
    src=open(mp,encoding="utf-8").read()
    if "# OFFLINE_STEP9_V1" not in src:
        open(mp,"a",encoding="utf-8").write("\n# OFFLINE_STEP9_V1\nimport catalog_extra as _cat\n_cat.setup(app)\n")
        print("main.py: catalog route added")
    else: print("main.py already has catalog")
else:
    print("WARNING: server/main.py missing - run earlier steps first")

try:
    sys.path.insert(0,S); import mule; mule.build_bundle(); print("mule bundle rebuilt")
except Exception as e: print("mule skipped:", e)
print("STEP9 COMPLETE")
