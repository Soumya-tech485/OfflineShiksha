import os, json, sqlite3
from datetime import datetime
from fastapi import Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import database as db
BASE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(BASE)
STATIC = os.path.join(BASE, "static"); TEMPL = os.path.join(BASE, "templates")
def init_bench():
    c = db.get_conn(); c.executescript("""CREATE TABLE IF NOT EXISTS bench(
      id INTEGER PRIMARY KEY AUTOINCREMENT, brand TEXT, model TEXT, ram TEXT, cores TEXT,
      cold_ms INTEGER, fetch_ms INTEGER, offline INTEGER, battery_before TEXT, battery_after TEXT,
      notes TEXT, ts TEXT);"""); c.commit(); c.close()
def setup(app):
    init_bench(); ex = {getattr(r, "path", "") for r in app.routes}
    if "/static" not in ex: app.mount("/static", StaticFiles(directory=STATIC), name="static")
    tpl = Jinja2Templates(directory=TEMPL)
    def page(req, name):
        try: return tpl.TemplateResponse(req, name, {})
        except TypeError: return tpl.TemplateResponse(name, {"request": req})
    async def sw(): return FileResponse(os.path.join(STATIC, "sw.js"), media_type="application/javascript",
                                        headers={"Service-Worker-Allowed": "/", "Cache-Control": "no-cache"})
    async def mani(): return FileResponse(os.path.join(STATIC, "manifest.webmanifest"), media_type="application/manifest+json")
    async def bench_page(request: Request): return page(request, "bench.html")
    async def bench_save(brand: str = Form(""), model: str = Form(""), ram: str = Form(""), cores: str = Form(""),
                         cold_ms: int = Form(0), fetch_ms: int = Form(0), offline: int = Form(0),
                         battery_before: str = Form(""), battery_after: str = Form(""), notes: str = Form("")):
        c = db.get_conn(); c.execute("INSERT INTO bench(brand,model,ram,cores,cold_ms,fetch_ms,offline,battery_before,battery_after,notes,ts) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (brand, model, ram, cores, cold_ms, fetch_ms, offline, battery_before, battery_after, notes, datetime.now().isoformat())); c.commit(); c.close()
        return {"status": "saved"}
    async def bench_list():
        c = db.get_conn(); r = c.execute("SELECT brand,model,ram,cores,cold_ms,fetch_ms,offline,battery_before,battery_after,ts FROM bench ORDER BY id DESC LIMIT 30").fetchall(); c.close()
        return [dict(zip(["brand","model","ram","cores","cold_ms","fetch_ms","offline","battery_before","battery_after","ts"], x)) for x in r]
    async def proposal():
        p = os.path.join(ROOT, "docs", "pilot_proposal.md")
        md = open(p, encoding="utf-8").read() if os.path.isfile(p) else "Run: python3 scripts/make_proposal.py"
        out = []
        for ln in md.split("\n"):
            if ln.startswith("## "): out.append("<h2>" + ln[3:] + "</h2>")
            elif ln.startswith("# "): out.append("<h1>" + ln[2:] + "</h1>")
            elif ln.startswith("- "): out.append("<li>" + ln[2:] + "</li>")
            elif ln.strip(): out.append("<p>" + ln + "</p>")
        return HTMLResponse("<html><head><meta charset='utf-8'><title>Pilot Proposal</title><style>body{font-family:system-ui;max-width:800px;margin:auto;padding:24px;line-height:1.6;color:#0f172a}h1{color:#2563eb}h2{margin-top:22px;border-bottom:2px solid #e2e8f0;padding-bottom:6px}li{margin-left:18px}@media print{button{display:none}}</style></head><body><button onclick='window.print()' style='padding:10px 16px;border:none;border-radius:8px;background:#2563eb;color:#fff;font-weight:600;cursor:pointer'>🖨️ Print / Save PDF</button>" + "".join(out) + "</body></html>")
    for path, fn, meth in [("/sw.js", sw, ["GET"]), ("/manifest.webmanifest", mani, ["GET"]),
                           ("/bench", bench_page, ["GET"]), ("/api/bench", bench_save, ["POST"]),
                           ("/api/bench/list", bench_list, ["GET"]), ("/proposal", proposal, ["GET"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
