import os, sqlite3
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
