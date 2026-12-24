"""Full-year syllabus API, teacher PIN login, chapter requests, and grounded global AI route."""
import os
import json
from datetime import datetime
from fastapi import Form, HTTPException
import database as db
import syllabus_data
import ai_engine

BASE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.join(BASE, "capsules_store")


def pin():
    p = os.path.join(BASE, "hub_pin.txt")
    if not os.path.isfile(p):
        open(p, "w").write("1234")
    return open(p).read().strip()


def verified(cid):
    mp = os.path.join(ST, cid, "manifest.json")
    if not os.path.isfile(mp):
        return False
    try:
        return json.load(open(mp, encoding="utf-8")).get("review_status") == "teacher-verified"
    except Exception:
        return False


def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    c = db.get_conn()
    c.execute("CREATE TABLE IF NOT EXISTS requests(student_code TEXT, grade TEXT, chapter TEXT, title TEXT, ts TEXT)")
    c.commit()
    c.close()

    async def syllabus(grade: str = "7"):
        out = []
        g = syllabus_data.SYLLABUS.get(str(grade), {})
        for subj, rows in g.items():
            for num, cid, te, th, cap in rows:
                ready = bool(cap) and verified(cap)
                ncon = 0
                nq = 0
                if ready:
                    try:
                        d = json.load(open(os.path.join(ST, cap, "content.json"), encoding="utf-8"))
                        ncon = len(d.get("concepts", []))
                        nq = len(d.get("quizzes", []))
                    except Exception:
                        ncon = 1
                out.append({
                    "subject": subj, "num": num, "id": cid,
                    "title_en": te, "title_hi": th,
                    "capsule_id": cap or "", "ready": ready,
                    "concepts": ncon, "questions": nq,
                })
        return out

    async def request_ch(student_code: str = Form(""), grade: str = Form(""), chapter: str = Form(""), title: str = Form("")):
        conn = db.get_conn()
        conn.execute(
            "INSERT INTO requests VALUES(?,?,?,?,?)",
            (student_code, grade, chapter, title, datetime.now().isoformat()),
        )
        conn.commit()
        conn.close()
        return {"status": "requested"}

    async def requests_list():
        conn = db.get_conn()
        r = conn.execute(
            "SELECT chapter, title, grade, COUNT(*) FROM requests GROUP BY chapter, title, grade ORDER BY 4 DESC"
        ).fetchall()
        conn.close()
        return [{"chapter": a, "title": b, "grade": cc, "count": d} for a, b, cc, d in r]

    async def teacher_login(p: str = Form("")):
        if p != pin():
            raise HTTPException(403, "wrong PIN")
        return {"status": "ok"}

    async def ask_global(question: str = Form(...), subject: str = Form(""), grade: str = Form(""), capsule_id: str = Form("")):
        res = ai_engine.ask(question, capsule_id=capsule_id, subject=subject, grade=grade)
        if not res.get("grounded") and res.get("confidence") == "refused":
            conn = db.get_conn()
            try:
                conn.execute(
                    "INSERT INTO requests(student_code,grade,chapter,title,ts) VALUES(?,?,?,?,?)",
                    ("AI-GAP", grade or "?", "ai-gap", question, datetime.now().isoformat()),
                )
                conn.commit()
            except Exception:
                pass
            conn.close()
        return res

    async def ai_status_route():
        return ai_engine.ai_status()

    for path, fn, meth in [
        ("/api/syllabus", syllabus, ["GET"]),
        ("/api/request", request_ch, ["POST"]),
        ("/api/requests", requests_list, ["GET"]),
        ("/api/teacher_login", teacher_login, ["POST"]),
        ("/api/ask_global", ask_global, ["POST"]),
        ("/api/ai/status", ai_status_route, ["GET"]),
    ]:
        if path not in ex:
            app.add_api_route(path, fn, methods=meth)
