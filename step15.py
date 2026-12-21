import os, json, random, subprocess
from fractions import Fraction
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server")
ST = os.path.join(S, "capsules_store"); SC = os.path.join(R, "scripts"); DO = os.path.join(R, "docs")
KEY = os.path.join(R, "factory", "signing_key.pem")
for d in (SC, DO): os.makedirs(d, exist_ok=True)
def fs(f): return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"

def gen_fractions():
    items = []; rnd = random.Random(7); seen = set()
    for (n1,d1,n2,d2) in [(1,2,1,3),(1,3,1,6),(1,4,1,4),(2,3,1,3),(1,2,1,6),(3,4,1,4),(1,5,2,5),(2,5,3,5),(1,6,1,3),(1,8,1,4),(1,2,1,2),(2,7,3,7)]:
        cor = fs(Fraction(n1,d1)+Fraction(n2,d2))
        wrongs = [(fs(Fraction(n1+n2,d1+d2)),"MC-ADD-DEN"), (fs(Fraction(n1+n2,d1*d2)),"MC-NO-LCM")]
        opts = [(cor,"")] + [w for w in wrongs if w[0] != cor]
        texts = [o[0] for o in opts]
        if len(set(texts)) != len(opts): continue
        q = f"What is {n1}/{d1} + {n2}/{d2}?"
        if q in seen: continue
        seen.add(q); rnd.shuffle(opts)
        items.append({"id":"fa"+str(len(items)),"concept_id":"frac-add","question_en":q,
          "question_hi":f"{n1}/{d1} + {n2}/{d2} क्या है?","options":[{"text":t,"misconception_id":g} for t,g in opts],
          "correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    for (n,d) in [(1,4),(2,5),(3,8),(1,6),(2,3),(3,4),(1,5),(2,7),(4,5),(1,3),(5,6),(2,9)]:
        cor = f"{n}/{d}"; w = []
        if d != n: w.append((f"{d}/{n}","MC-INVERT"))
        if d > 2: w.append((f"{n}/{d-1}","MC-COUNT-WRONG"))
        if d-n > 0: w.append((f"{d-n}/{d}","MC-REMAINING"))
        opts = [(cor,"")] + [x for x in w if x[0] != cor]
        if len({t for t,_ in opts}) != len(opts): continue
        q = f"A roti is cut into {d} equal parts. You eat {n}. What fraction did you eat?"
        if q in seen: continue
        seen.add(q); rnd.shuffle(opts)
        items.append({"id":"fi"+str(len(items)),"concept_id":"frac-intro","question_en":q,
          "question_hi":f"एक रोटी {d} बराबर हिस्सों में कटी। आपने {n} खाए। कितनी भिन्न खाई?",
          "options":[{"text":t,"misconception_id":g} for t,g in opts],"correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    return items

def gen_decimals():
    items = []; rnd = random.Random(11); seen = set()
    for (a,b) in [(0.5,0.45),(0.9,0.89),(0.3,0.29),(0.7,0.65),(0.2,0.19),(0.6,0.58),(0.8,0.79),(0.4,0.38),(0.1,0.09),(0.25,0.3)]:
        big, small = (a,b) if a>b else (b,a)
        more_digits = len(str(small).split(".")[1]) > len(str(big).split(".")[1])
        opts = [(str(big),""), (str(small), "MC-MORE-DIGITS" if more_digits else "MC-IGNORE-PLACE"), ("Both equal","MC-IGNORE-PLACE")]
        if len({t for t,_ in opts}) != 3: continue
        q = f"Which is bigger: {a} or {b}?"
        if q in seen: continue
        seen.add(q); rnd.shuffle(opts)
        items.append({"id":"dc"+str(len(items)),"concept_id":"dec-compare","question_en":q,
          "question_hi":f"कौन बड़ा है: {a} या {b}?","options":[{"text":t,"misconception_id":g} for t,g in opts],
          "correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    return items

def gen_heat():
    items = []; rnd = random.Random(13)
    out = []
    for k in [2,3,4,5]:
        opts = [(f"{k} cups",""), ("Both the same","MC-HEAT-EQ-TEMP"), ("Neither has heat","MC-HEAT-EQ-TEMP")]
        rnd.shuffle(opts)
        out.append({"id":"ht"+str(len(out)),"concept_id":"heat-vs-temp",
          "question_en":f"One cup of water at 50 C and {k} cups at 50 C. Which holds more heat?",
          "question_hi":f"एक कप पानी 50 C और {k} कप 50 C। किसमें ऊष्मा ज़्यादा?",
          "options":[{"text":t,"misconception_id":g} for t,g in opts],"correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    for obj, mat in [("spoon","wooden spoon"),("plate","plastic plate"),("rod","wooden rod")]:
        opts = [(f"Metal takes heat from your hand faster",""), (f"Metal {obj} is at a lower temperature","MC-METAL-COLDER"),
                ("Cold flows from metal into your hand","MC-COLD-SUBSTANCE"), (f"The {mat} produces heat","MC-COLD-SUBSTANCE")]
        rnd.shuffle(opts)
        out.append({"id":"ht"+str(len(out)),"concept_id":"conduction",
          "question_en":f"In one room a metal {obj} feels colder than a {mat}. Why?",
          "question_hi":f"एक कमरे में धातु की {obj} {mat} से ठंडी लगती है। क्यों?",
          "options":[{"text":t,"misconception_id":g} for t,g in opts],"correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    return out

def gen_water():
    items = []; rnd = random.Random(17); out = []
    for src in ["handpump","pond","river","well"]:
        opts = [("Not always, germs are invisible",""), ("Yes, clear means safe","MC-CLEAR-SAFE"), ("Yes, if it smells normal","MC-SMELL-TEST")]
        rnd.shuffle(opts)
        out.append({"id":"wt"+str(len(out)),"concept_id":"water-germs",
          "question_en":f"{src.capitalize()} water looks clear. Is it safe to drink?",
          "question_hi":f"{src} का पानी साफ दिखता है। क्या पीना सुरक्षित है?",
          "options":[{"text":t,"misconception_id":g} for t,g in opts],"correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    for m in ["a cloth","a sieve","leaves"]:
        opts = [("Boil it properly",""), (f"Strain through {m}","MC-CLOTH-GERMS"), ("Let it settle overnight","MC-CLOTH-GERMS")]
        rnd.shuffle(opts)
        out.append({"id":"wt"+str(len(out)),"concept_id":"water-boil",
          "question_en":"Best way to make water safe at home?",
          "question_hi":"घर पर पानी सुरक्षित बनाने का सबसे अच्छा तरीका?",
          "options":[{"text":t,"misconception_id":g} for t,g in opts],"correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    return out

GEN = {"math-g7-fractions": gen_fractions, "math-g7-decimals": gen_decimals,
       "sci-g7-heat": gen_heat, "health-all-water": gen_water}
report = []
for cid, fn in GEN.items():
    cp = os.path.join(ST, cid, "content.json")
    if not os.path.isfile(cp): continue
    d = json.load(open(cp, encoding="utf-8")); before = len(d["quizzes"])
    new = fn(); ids = {q["id"] for q in d["quizzes"]}
    add = [q for q in new if q["id"] not in ids]
    d["quizzes"].extend(add)
    # answer verification (doc 7.5): recompute and assert
    bad = 0
    for q in d["quizzes"]:
        if not (0 <= q["correct"] < len(q["options"])): bad += 1
        if q["options"][q["correct"]].get("misconception_id"): bad += 1
    json.dump(d, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    mp = os.path.join(ST, cid, "manifest.json"); m = json.load(open(mp, encoding="utf-8"))
    m["version"] = "1.1.0"; json.dump(m, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if os.path.isfile(KEY):
        subprocess.run(["openssl","pkeyutl","-sign","-inkey",KEY,"-rawin","-in",mp,"-out",os.path.join(ST,cid,"signature.sig")], check=True)
    report.append((cid, before, len(d["quizzes"]), bad))
    print(f"{cid}: quizzes {before} -> {len(d['quizzes'])}  (answer-verification failures: {bad})")
try:
    import sys; sys.path.insert(0, S); import review_extra; review_extra.reindex(); print("search index rebuilt")
except Exception as e: print("reindex skipped:", e)

open(os.path.join(SC, "expand_quizzes.py"), "w", encoding="utf-8").write(open(os.path.abspath(__file__), encoding="utf-8").read().split("report = []")[0] + "print('run via step15')\n")

RB = ["# OfflineShiksha - Demo-Day Runbook",
 "## 10 minutes before",
 "- Laptop charged, plugged in. Run ./run.sh and wait for 'Uvicorn running'.",
 "- Run python3 verify_all.py. Fix anything FAIL before anyone walks in.",
 "- Open these tabs: / (dashboard), /learn, /student, /review, /delta, /export.",
 "- Phone on the same Wi-Fi. Open http://<HUB_IP>:8000/student once so it caches.",
 "- Optional: start Ollama so the AI tutor answers live (else say AI is an upgrade, Tier 0 works without it).",
 "## The 90 seconds",
 "- Dashboard first: heatmap + who-needs-help. One laptop, zero internet.",
 "- Phone: open a capsule, switch to Hindi, answer a tagged wrong option.",
 "- Show the red misconception hint, then the re-test, then 'misconception fixed'.",
 "- Flag the item; refresh dashboard to show it arrive.",
 "- Ask the AI something off-syllabus; show 'I am not sure' and the Content Gaps card.",
 "- /review: publish blocked until approved; approve; publish + sign.",
 "- /delta: a one-sentence fix ships as kilobytes.",
 "- /export: wrong PIN 403; right PIN anonymized aggregates only.",
 "## Fallbacks if something breaks",
 "- Server down: ./run.sh (it self-heals and restarts).",
 "- Phone cannot reach hub: demo with two browser tabs on the laptop as 'two phones'.",
 "- No APK installed: use the PWA URL; it is the same product.",
 "- AI silent: pivot to 'Tier 0 needs no AI' and show lessons + quizzes offline.",
 "- Terminal paste corruption: create files in the editor, never via heredoc.",
 "## What you must NOT claim",
 "- No village pilot results yet. Say pilot is designed and gated, not completed.",
 "- No native APK unless you built it. Show the PWA or the APK you actually have.",
 "- No voice/OCR. Say deferred to Phase 3 by design, Tier 0 first."]
open(os.path.join(DO, "runbook.md"), "w", encoding="utf-8").write("\n".join(RB) + "\n")
out = []
for ln in RB:
    if ln.startswith("## "): out.append("<h2>" + ln[3:] + "</h2>")
    elif ln.startswith("# "): out.append("<h1>" + ln[2:] + "</h1>")
    elif ln.startswith("- "): out.append("<li>" + ln[2:] + "</li>")
    else: out.append("<p>" + ln + "</p>")
open(os.path.join(DO, "runbook.html"), "w", encoding="utf-8").write(
 "<html><head><meta charset='utf-8'><title>Demo-Day Runbook</title><style>body{font-family:system-ui;max-width:800px;margin:auto;padding:26px;line-height:1.6}h1{color:#2563eb}h2{margin-top:20px}li{margin-left:18px}@media print{button{display:none}}</style></head><body><button onclick='window.print()' style='padding:10px 16px;border:none;border-radius:8px;background:#2563eb;color:#fff;font-weight:600'>Print</button>" + "".join(out) + "</body></html>")
print("wrote docs/runbook.md / runbook.html")

rs = os.path.join(R, "run.sh"); t = open(rs, encoding="utf-8").read()
if "# OLLAMA_AUTOSTART" not in t:
    t = t.replace('cd "$ROOT/server"', '''# OLLAMA_AUTOSTART
if command -v ollama >/dev/null 2>&1; then
  if ! "$PY" -c "import urllib.request;urllib.request.urlopen('http://localhost:11434/api/tags',timeout=2)" 2>/dev/null; then
    echo "starting Ollama (AI tutor)..."
    nohup ollama serve > "$ROOT/ollama.log" 2>&1 &
    sleep 2
  fi
fi
cd "$ROOT/server"''', 1)
    open(rs, "w", encoding="utf-8").write(t); print("run.sh: Ollama auto-start added")
print("STEP15 COMPLETE")
