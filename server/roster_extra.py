import os
from fastapi import Form, HTTPException
import database as db
BASE = os.path.dirname(os.path.abspath(__file__))
def _cols(t):
    c = db.get_conn(); r = {x[1] for x in c.execute("PRAGMA table_info(%s)" % t)}; c.close(); return r
def _pin():
    p = os.path.join(BASE, "hub_pin.txt")
    if not os.path.isfile(p): open(p, "w").write("1234")
    return open(p).read().strip()
def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    async def students():
        c = db.get_conn(); cs = _cols("students")
        code = "code" if "code" in cs else "student_code"
        name = "name" if "name" in cs else code
        gexp = "grade" if "grade" in cs else "''"
        rows = c.execute("SELECT %s, %s, %s FROM students ORDER BY 1" % (code, name, gexp)).fetchall(); c.close()
        return [{"code": a, "name": b, "grade": cc} for a, b, cc in rows]
    async def add_student(name: str = Form(...), grade: str = Form("7"), p: str = Form("")):
        if p != _pin(): raise HTTPException(403, "wrong PIN")
        c = db.get_conn(); n = c.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        code = "STU%03d" % (n + 1)
        while c.execute("SELECT 1 FROM students WHERE code=?", (code,)).fetchone():
            n += 1; code = "STU%03d" % (n + 1)
        c.execute("INSERT INTO students(code,name,grade) VALUES(?,?,?)", (code, name, grade)); c.commit(); c.close()
        return {"code": code}
    async def heatmap():
        c = db.get_conn(); cs = _cols("results")
        mc = "misconception_id" if "misconception_id" in cs else None
        if not mc: c.close(); return {}
        rows = c.execute("SELECT %s, COUNT(*) FROM results WHERE %s IS NOT NULL AND %s != '' GROUP BY 1 ORDER BY 2 DESC" % (mc, mc, mc)).fetchall(); c.close()
        return {a: b for a, b in rows}
    async def help_list():
        c = db.get_conn(); cs = _cols("mastery")
        s = "student_code" if "student_code" in cs else ("student" if "student" in cs else "code")
        conc = "concept_id" if "concept_id" in cs else "concept"
        p = "p" if "p" in cs else ("p_known" if "p_known" in cs else "mastery")
        at = "attempts" if "attempts" in cs else "n"
        rows = c.execute("SELECT %s,%s,%s,%s FROM mastery WHERE %s<0.5 AND %s>=3 ORDER BY %s" % (s, conc, p, at, p, at, p)).fetchall(); c.close()
        return [{"student": a, "concept": b, "pct": round(pp * 100), "attempts": d} for a, b, pp, d in rows]
    for path, fn, meth in [("/api/students", students, ["GET"]), ("/api/students", add_student, ["POST"]),
                           ("/api/heatmap", heatmap, ["GET"]), ("/api/help", help_list, ["GET"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
