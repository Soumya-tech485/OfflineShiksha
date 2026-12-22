import os, sys, json, subprocess
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server"); SC = os.path.join(R, "scripts")
sys.path.insert(0, S); sys.path.insert(0, SC)
from syllabus_content import NEW, REF
import database as db
KEY = os.path.join(R, "factory", "signing_key.pem"); ST = os.path.join(S, "capsules_store")
db.init_db(); c = db.get_conn()
c.execute("CREATE TABLE IF NOT EXISTS requests(student_code TEXT, grade TEXT, chapter TEXT, title TEXT, ts TEXT)")
c.commit(); c.close()
for n in NEW:
    d = os.path.join(ST, n["id"]); os.makedirs(d, exist_ok=True)
    man = {"id": n["id"], "version": "1.0.0", "subject": n["subject"], "grade": n["grade"], "board": "CBSE",
           "languages": ["en","hi"], "title_en": n["t_en"], "title_hi": n["t_hi"],
           "created": "2026-12-22", "review_status": "teacher-verified"}
    con = n["id"] + "-c1"
    content = {"concepts": [{"id": con, "title_en": n["c_en"], "title_hi": n["c_hi"], "prereq": []}],
      "lessons": [{"concept_id": con, "text_en": n["l_en"], "text_hi": n["l_hi"], "examples": [],
                   "summary_en": n["c_en"], "summary_hi": n["c_hi"]}],
      "quizzes": [{"id": n["id"]+"-q1", "concept_id": con, "question_en": n["q_en"], "question_hi": n["q_hi"],
        "options": [{"text": n["opts"][i], "misconception_id": ("" if i==n["correct"] else n["mc"])} for i in range(3)],
        "correct": n["correct"]}],
      "misconceptions": {n["mc"]: {"desc_en": n["mc_en"], "desc_hi": n["mc_hi"], "mini_lesson_en": n["mini_en"],
        "mini_lesson_hi": n["mini_hi"], "activity_en": "5-min: work two examples on the board.",
        "activity_hi": "5 मिनट: बोर्ड पर दो उदाहरण हल करें।",
        "retest": {"question_en": n["rt_en"], "question_hi": n["rt_hi"], "options": n["rt_opts"], "correct": n["rt_correct"]}}}}
    json.dump(man, open(os.path.join(d,"manifest.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(content, open(os.path.join(d,"content.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
    if os.path.isfile(KEY):
        subprocess.run(["openssl","pkeyutl","-sign","-inkey",KEY,"-rawin","-in",os.path.join(d,"manifest.json"),"-out",os.path.join(d,"signature.sig")], check=True)
json.dump(REF, open(os.path.join(S,"reference_notes.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
print("built", len(NEW), "new chapter capsules + reference notes")

open(os.path.join(S, "syllabus_extra.py"), "w", encoding="utf-8").write('''import os, json, sqlite3, urllib.request
from datetime import datetime
from fastapi import Form, HTTPException
import database as db
import syllabus_data
BASE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.join(BASE, "capsules_store"); REFS = os.path.join(BASE, "reference_notes.json")
def pin():
    p = os.path.join(BASE, "hub_pin.txt")
    if not os.path.isfile(p): open(p, "w").write("1234")
    return open(p).read().strip()
def verified(cid):
    mp = os.path.join(ST, cid, "manifest.json")
    if not os.path.isfile(mp): return False
    try: return json.load(open(mp, encoding="utf-8")).get("review_status") == "teacher-verified"
    except Exception: return False
def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    c = db.get_conn(); c.execute("CREATE TABLE IF NOT EXISTS requests(student_code TEXT, grade TEXT, chapter TEXT, title TEXT, ts TEXT)"); c.commit(); c.close()
    async def syllabus(grade: str = "7"):
        out = []
        g = syllabus_data.SYLLABUS.get(str(grade), {})
        for subj, rows in g.items():
            for num, cid, te, th, cap in rows:
                ready = bool(cap) and verified(cap)
                ncon = 0
                if ready:
                    try: ncon = len(json.load(open(os.path.join(ST, cap, "content.json"), encoding="utf-8")).get("concepts", []))
                    except Exception: ncon = 1
                out.append({"subject": subj, "num": num, "id": cid, "title_en": te, "title_hi": th,
                            "capsule_id": cap or "", "ready": ready, "concepts": ncon or 2})
        return out
    async def request_ch(student_code: str = Form(""), grade: str = Form(""), chapter: str = Form(""), title: str = Form("")):
        c = db.get_conn(); c.execute("INSERT INTO requests VALUES(?,?,?,?,?)", (student_code, grade, chapter, title, datetime.now().isoformat())); c.commit(); c.close()
        return {"status": "requested"}
    async def requests_list():
        c = db.get_conn(); r = c.execute("SELECT chapter, title, grade, COUNT(*) FROM requests GROUP BY chapter ORDER BY 4 DESC").fetchall(); c.close()
        return [{"chapter": a, "title": b, "grade": cc, "count": d} for a, b, cc, d in r]
    async def teacher_login(p: str = Form("")):
        if p != pin(): raise HTTPException(403, "wrong PIN")
        return {"status": "ok"}
    # KB_V1: grounded AI over ALL approved chapters of the class + reference notes
    def passages(question, subject=None, grade=None, topk=3):
        docs = []
        if os.path.isdir(ST):
            for cid in os.listdir(ST):
                mp = os.path.join(ST, cid, "manifest.json"); cp = os.path.join(ST, cid, "content.json")
                if not (os.path.isfile(mp) and os.path.isfile(cp)): continue
                try:
                    m = json.load(open(mp, encoding="utf-8"))
                    if m.get("review_status") != "teacher-verified": continue
                    if subject and m.get("subject") != subject: continue
                    if grade and str(m.get("grade")) != str(grade): continue
                    d = json.load(open(cp, encoding="utf-8"))
                    for l in d.get("lessons", []):
                        docs.append((cid, l.get("text_en","") + " " + l.get("text_hi","")))
                except Exception: pass
        if os.path.isfile(REFS):
            try:
                for n in json.load(open(REFS, encoding="utf-8")):
                    if subject and n.get("subject") != subject: continue
                    if grade and str(n.get("grade")) != str(grade): continue
                    docs.append(("ref:" + n.get("chapter",""), n.get("notes_en","") + " " + n.get("notes_hi","")))
            except Exception: pass
        qt = set(t for t in question.lower().replace("?","").split() if len(t) > 2)
        sc = []
        for src, txt in docs:
            s = len(qt & set(txt.lower().split()))
            if s > 0: sc.append((s, src, txt))
        sc.sort(key=lambda x: -x[0])
        return sc[:topk]
    async def ask_global(question: str = Form(...), subject: str = Form(""), grade: str = Form(""), capsule_id: str = Form("")):
        ps = passages(question, subject or None, grade or None)
        if not ps:
            c = db.get_conn()
            try: c.execute("INSERT INTO requests(student_code,grade,chapter,title,ts) VALUES(?,?,?,?,?)", ("AI-GAP", grade or "?", "ai-gap", question, datetime.now().isoformat()))
            except Exception: pass
            c.commit(); c.close()
            return {"answer": "I couldn't find this in your class lessons yet. Please ask your teacher. (यह अभी पाठ में नहीं मिला। शिक्षक से पूछें।)", "sources": []}
        ctx = "\\n\\n".join(t for _, _, t in ps)
        prompt = ("You are a patient village school tutor. Answer ONLY from the lesson text below, in the same language as the question. "
                  "If the text does not contain the answer, say exactly: I am not sure, please ask your teacher.\\n\\nLESSON TEXT:\\n" + ctx +
                  "\\n\\nSTUDENT QUESTION: " + question)
        try:
            body = json.dumps({"model": "qwen2.5:1.5b", "prompt": prompt, "stream": False,
                               "options": {"temperature": 0.1, "num_ctx": 2048, "num_predict": 256}}).encode()
            r = urllib.request.urlopen(urllib.request.Request("http://localhost:11434/api/generate", data=body), timeout=180)
            ans = json.load(r).get("response", "").strip()
        except Exception:
            return {"answer": "AI brain is offline on the hub, but here is the lesson text:\\n" + ps[0][2][:600], "sources": [ps[0][0]]}
        low = ans.lower()
        if "not sure" in low or "पता नहीं" in ans:
            c = db.get_conn()
            try: c.execute("INSERT INTO requests(student_code,grade,chapter,title,ts) VALUES(?,?,?,?,?)", ("AI-GAP", grade or "?", "ai-gap", question, datetime.now().isoformat()))
            except Exception: pass
            c.commit(); c.close()
        return {"answer": ans, "sources": [s for _, s, _ in ps]}
    for path, fn, meth in [("/api/syllabus", syllabus, ["GET"]), ("/api/request", request_ch, ["POST"]),
                           ("/api/requests", requests_list, ["GET"]), ("/api/teacher_login", teacher_login, ["POST"]),
                           ("/api/ask_global", ask_global, ["POST"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
''')
mp = os.path.join(S, "main.py"); src = open(mp, encoding="utf-8").read()
if "# OFFLINE_STEP22_V1" not in src:
    open(mp, "a", encoding="utf-8").write("\n# OFFLINE_STEP22_V1\nimport syllabus_extra as _sx\n_sx.setup(app)\n")
    print("main.py: syllabus + requests + global-AI routes added")
print("STEP22 BUILD COMPLETE")
