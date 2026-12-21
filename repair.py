"""OfflineShiksha self-healing repair. Idempotent: run anytime after ANY error."""
import os, json, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(ROOT, "server")
CAP = os.path.join(SERVER, "capsules_store", "math-g7-fractions")
os.makedirs(os.path.join(SERVER, "templates"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "scripts"), exist_ok=True)
def put(path, text):
    open(path, "w", encoding="utf-8").write(text)
    print("wrote", os.path.relpath(path, ROOT))

put(os.path.join(SERVER, "extras.py"), r'''import os, subprocess
from datetime import datetime
import database as db
BASE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(BASE, "trusted_pubkey.pem")

def init_extra():
    conn = db.get_conn()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS gaps(id INTEGER PRIMARY KEY AUTOINCREMENT, question TEXT, capsule_id TEXT, ts TEXT);
    CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY AUTOINCREMENT, student_code TEXT, capsule_id TEXT, item_id TEXT, note TEXT, ts TEXT);
    """)
    conn.commit(); conn.close()

def log_gap(q, cid):
    conn = db.get_conn(); conn.execute("INSERT INTO gaps(question,capsule_id,ts) VALUES(?,?,?)", (q, cid, datetime.now().isoformat())); conn.commit(); conn.close()

def get_gaps():
    conn = db.get_conn(); r = conn.execute("SELECT question, COUNT(*) c FROM gaps GROUP BY question ORDER BY c DESC LIMIT 10").fetchall(); conn.close(); return r

def add_feedback(sc, cid, item, note):
    conn = db.get_conn(); conn.execute("INSERT INTO feedback(student_code,capsule_id,item_id,note,ts) VALUES(?,?,?,?,?)", (sc, cid, item, note, datetime.now().isoformat())); conn.commit(); conn.close()

def get_feedback():
    conn = db.get_conn(); r = conn.execute("SELECT student_code,item_id,note FROM feedback ORDER BY id DESC LIMIT 20").fetchall(); conn.close(); return r

def verify_capsule(cid):
    cdir = os.path.join(BASE, "capsules_store", cid)
    mp, sp = os.path.join(cdir, "manifest.json"), os.path.join(cdir, "signature.sig")
    if not (os.path.isfile(mp) and os.path.isfile(sp) and os.path.isfile(PUB)):
        return {"signed": False, "valid": False}
    r = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", PUB,
                        "-rawin", "-in", mp, "-sigfile", sp], capture_output=True)
    return {"signed": True, "valid": r.returncode == 0}
''')

put(os.path.join(SERVER, "routes_extra.py"), r'''from fastapi import Form

def setup(app, extras):
    existing = {getattr(r, "path", "") for r in app.routes}
    async def gaps():
        return [{"question": q, "count": c} for q, c in extras.get_gaps()]
    async def flag(student_code: str = Form(...), capsule_id: str = Form(...), item_id: str = Form(...), note: str = Form("")):
        extras.add_feedback(student_code, capsule_id, item_id, note)
        return {"status": "flagged"}
    async def feedback():
        return [{"student": s, "item": i, "note": n} for s, i, n in extras.get_feedback()]
    async def verify(capsule_id: str):
        return extras.verify_capsule(capsule_id)
    if "/api/gaps" not in existing: app.add_api_route("/api/gaps", gaps, methods=["GET"])
    if "/api/flag" not in existing: app.add_api_route("/api/flag", flag, methods=["POST"])
    if "/api/feedback" not in existing: app.add_api_route("/api/feedback", feedback, methods=["GET"])
    if "/api/verify/{capsule_id}" not in existing: app.add_api_route("/api/verify/{capsule_id}", verify, methods=["GET"])
''')

put(os.path.join(SERVER, "ai_engine.py"), r'''import requests, json, os, re
import extras
OLLAMA = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:1.5b"
CAPSULE_STORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capsules_store")
SUBJECT_EXPERTS = {
 "mathematics": "You are an expert Mathematics teacher for rural Indian students. Use local examples (roti, farms, markets). ONLY answer using the provided lesson text. If NOT in text, say exactly: 'I am not sure, please ask your teacher (मुझे पक्का पता नहीं है)'. Answer in the question's language.",
 "default": "You are a helpful teacher. ONLY use provided text. Say 'not sure' if missing."}
def tokenize(t): return re.findall(r'\w+', t.lower())
def retrieve(q, cid):
    p = os.path.join(CAPSULE_STORE, cid, "content.json")
    if not os.path.isfile(p): return []
    content = json.load(open(p, encoding="utf-8")); qt = set(tokenize(q)); scored = []
    for l in content.get("lessons", []):
        text = l.get("text_en","") + " " + l.get("text_hi",""); pt = set(tokenize(text))
        if pt:
            s = len(qt & pt) / (len(qt) + 1)
            if s > 0: scored.append((s, text))
    scored.sort(key=lambda x: -x[0]); return [t for s, t in scored[:2]]
def ask(question, capsule_id, subject="mathematics"):
    passages = retrieve(question, capsule_id)
    if not passages:
        extras.log_gap(question, capsule_id)
        return {"answer": "I couldn't find this in the lesson. Please ask your teacher. (मुझे इस विषय पर जानकारी नहीं मिली।)", "sources": []}
    prompt = "Lesson content:\n" + "\n".join(passages) + "\n\nStudent question: " + question + "\n\nGrounded answer:"
    try:
        r = requests.post(OLLAMA, json={"model": MODEL, "prompt": prompt, "system": SUBJECT_EXPERTS.get(subject.lower(), SUBJECT_EXPERTS["default"]), "stream": False, "options": {"temperature": 0.1, "num_ctx": 2048, "num_predict": 256}}, timeout=120)
        ans = r.json().get("response", "Error")
        if "not sure" in ans.lower() or "पक्का पता नहीं" in ans: extras.log_gap(question, capsule_id)
        return {"answer": ans, "sources": ["capsule_text"]}
    except requests.exceptions.ConnectionError:
        return {"answer": "AI Brain is offline. Ask your teacher to start Ollama.", "sources": []}
''')

put(os.path.join(ROOT, "scripts", "sign_capsule.py"), r'''import os, subprocess
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = os.path.join(BASE, "factory", "signing_key.pem")
PUB = os.path.join(BASE, "server", "trusted_pubkey.pem")
CAP = os.path.join(BASE, "server", "capsules_store", "math-g7-fractions")
os.makedirs(os.path.dirname(KEY), exist_ok=True)
if not os.path.isfile(KEY):
    subprocess.run(["openssl", "genpkey", "-algorithm", "ED25519", "-out", KEY], check=True)
subprocess.run(["openssl", "pkey", "-in", KEY, "-pubout", "-out", PUB], check=True)
subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", KEY, "-rawin",
                "-in", os.path.join(CAP, "manifest.json"),
                "-out", os.path.join(CAP, "signature.sig")], check=True)
print("capsule signed (Ed25519 via OpenSSL)")
''')

# --- patch capsule: retest + activities (only if missing) ---
cp = os.path.join(CAP, "content.json")
c = json.load(open(cp, encoding="utf-8"))
if "retest" not in next(iter(c["misconceptions"].values())):
    ADD = {
     "MC-ADD-DEN": {"retest": {"question_en":"1/4 + 1/4 = ?", "question_hi":"1/4 + 1/4 = ?", "options":["2/8","2/4","1/8"], "correct":1},
       "activity_en":"5-min: pairs add 1/3+1/6 using paper strips folded into sixths.", "activity_hi":"5 मिनट: जोड़ियों में कागज़ की पट्टियों से 1/3+1/6 जोड़ें।"},
     "MC-INVERT": {"retest": {"question_en":"2 eaten of 5 parts = ?", "question_hi":"5 में से 2 खाए = ?", "options":["5/2","2/5","2/3"], "correct":1},
       "activity_en":"5-min: shade 2 of 5 circles; write top=shaded, bottom=total.", "activity_hi":"5 मिनट: 5 में से 2 गोले रंगें; ऊपर=रंगे, नीचे=कुल लिखें।"},
     "MC-COUNT-WRONG": {"retest": {"question_en":"Roti in 4 equal parts: denominator = ?", "question_hi":"रोटी 4 बराबर हिस्सों में: हर = ?", "options":["1","4","3"], "correct":1},
       "activity_en":"5-min: count total equal parts in 3 drawn shapes aloud.", "activity_hi":"5 मिनट: 3 आकृतियों के कुल बराबर हिस्से ज़ोर से गिनें।"},
     "MC-REMAINING": {"retest": {"question_en":"Eat 2 of 5. Eaten = ?", "question_hi":"5 में से 2 खाए। खाया = ?", "options":["3/5","2/5","5/2"], "correct":1},
       "activity_en":"5-min: 'ate vs left' sorting cards with fraction labels.", "activity_hi":"5 मिनट: 'खाया बनाम बचा' कार्ड छाँटें।"},
     "MC-NO-LCM": {"retest": {"question_en":"1/3 + 1/6 = ?", "question_hi":"1/3 + 1/6 = ?", "options":["2/9","3/6","1/9"], "correct":1},
       "activity_en":"5-min: LCM hop game on a number line (2s and 3s meet at 6).", "activity_hi":"5 मिनट: संख्या रेखा पर LCM कूद खेल (2 और 3, 6 पर मिलें)।"},
    }
    for mid, m in c["misconceptions"].items():
        if mid in ADD: m.update(ADD[mid])
    json.dump(c, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("capsule upgraded: retest + activities")
else:
    print("capsule already upgraded")

# --- sign if needed ---
if not (os.path.isfile(os.path.join(CAP, "signature.sig")) and os.path.isfile(os.path.join(SERVER, "trusted_pubkey.pem"))):
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "sign_capsule.py")], check=True)
else:
    print("signature already present")

# --- bootstrap main.py ONCE (marker prevents duplicates) ---
mp = os.path.join(SERVER, "main.py")
src = open(mp, encoding="utf-8").read()
if "# OFFLINE_REPAIR_V1" not in src:
    open(mp, "a", encoding="utf-8").write("\n# OFFLINE_REPAIR_V1\nimport extras as _extras\nimport routes_extra as _routes_extra\n_extras.init_extra()\n_routes_extra.setup(app, _extras)\n")
    print("main.py bootstrapped with new routes")
else:
    print("main.py already bootstrapped")
print("REPAIR COMPLETE")
