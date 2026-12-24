"""OfflineShiksha Local LAN Hub - FastAPI Server."""
import os
import json
import socket
from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import database as db
import ai_engine

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
CAPSULE_STORE = os.path.join(BASE, "capsules_store")
TEACHER_APP_DIR = os.path.join(ROOT, "teacher-app", "public")

db.init_db()
app = FastAPI(title="OfflineShiksha Hub", version="2.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
templates = Jinja2Templates(directory=os.path.join(BASE, "templates"))


def _lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    ctx = {
        "students": db.get_students(),
        "heatmap": db.get_heatmap(),
        "help_list": db.who_needs_help(),
    }
    try:
        return templates.TemplateResponse(request, "dashboard.html", ctx)
    except TypeError:
        ctx["request"] = request
        return templates.TemplateResponse("dashboard.html", ctx)


@app.get("/api/health")
async def health():
    caps = 0
    if os.path.isdir(CAPSULE_STORE):
        caps = sum(1 for d in os.listdir(CAPSULE_STORE) if os.path.isfile(os.path.join(CAPSULE_STORE, d, "manifest.json")))
    return {
        "status": "ok",
        "version": "2.0.0",
        "lan_ip": _lan_ip(),
        "capsules": caps,
        "students": len(db.get_students()),
        "ai": ai_engine.ai_status(),
    }


@app.post("/api/register")
async def register(code: str = Form(...), name: str = Form(...), grade: str = Form("7")):
    ok = db.register_student(code, name, grade)
    return {"status": "registered" if ok else "already exists"}


@app.get("/api/capsules")
async def list_capsules():
    items = []
    if os.path.exists(CAPSULE_STORE):
        for d in sorted(os.listdir(CAPSULE_STORE)):
            mpath = os.path.join(CAPSULE_STORE, d, "manifest.json")
            if os.path.isfile(mpath):
                with open(mpath, encoding="utf-8") as f:
                    items.append(json.load(f))
    return items


@app.get("/api/capsules/{capsule_id}/content")
async def capsule_content(capsule_id: str):
    cpath = os.path.join(CAPSULE_STORE, capsule_id, "content.json")
    mpath = os.path.join(CAPSULE_STORE, capsule_id, "manifest.json")
    if not os.path.isfile(cpath):
        raise HTTPException(404, "Capsule not found")
    with open(cpath, encoding="utf-8") as f:
        content = json.load(f)
    with open(mpath, encoding="utf-8") as f:
        manifest = json.load(f)
    return {"manifest": manifest, **content}


@app.post("/api/submit_result")
async def submit_result(
    student_code: str = Form(...), capsule_id: str = Form(...),
    question_id: str = Form(...), concept_id: str = Form(...),
    chosen: int = Form(...), correct: int = Form(...),
    misconception_id: str = Form(""), client_uid: str = Form(""),
):
    saved = db.save_result(
        student_code, capsule_id, question_id, concept_id,
        chosen, bool(correct), misconception_id, client_uid,
    )
    if saved:
        db.update_mastery(student_code, concept_id, bool(correct))
    return {"status": "synced" if saved else "duplicate", "correct": bool(correct)}


@app.get("/api/performance/{student_code}")
async def performance(student_code: str):
    return {
        "student": student_code,
        "mastery": [
            {"concept": c, "p_known": round(p, 3), "pct": round(p * 100), "attempts": a}
            for c, p, a in db.get_mastery_map(student_code)
        ],
    }


@app.get("/api/heatmap")
async def heatmap():
    return [{"misconception": m, "count": c} for m, c in db.get_heatmap()]


@app.get("/api/help")
async def help_list():
    return [
        {"student": s, "concept": c, "p_known": round(p, 3), "pct": round(p * 100), "attempts": a}
        for s, c, p, a in db.who_needs_help()
    ]


@app.get("/student", response_class=HTMLResponse)
async def student_app(request: Request):
    return templates.TemplateResponse(request, "student_v3.html", {})


@app.post("/api/ask")
async def ask_ai(
    question: str = Form(...),
    capsule_id: str = Form(""),
    subject: str = Form(""),
    grade: str = Form(""),
):
    return ai_engine.ask(question, capsule_id=capsule_id, subject=subject, grade=grade)


# Register modular hub extensions
import extras as _extras
import routes_extra as _routes_extra
_extras.init_extra()
_routes_extra.setup(app, _extras)

import sync_extra as _sync_extra
_sync_extra.setup(app)

import pwa_extra as _pwa
_pwa.setup(app)

import catalog_extra as _cat
_cat.setup(app)

import review_extra as _rev
_rev.setup(app)

import delta_extra as _dl
_dl.setup(app)

import author_extra as _au
_au.setup(app)

import assignment_extra as _as
_as.setup(app)

import syllabus_extra as _sx
_sx.setup(app)

if os.path.isdir(TEACHER_APP_DIR):
    app.mount("/teacher-app", StaticFiles(directory=TEACHER_APP_DIR, html=True), name="teacher-app")

    @app.get("/teacher-app/")
    async def teacher_app_root():
        return FileResponse(os.path.join(TEACHER_APP_DIR, "index.html"))

import roster_extra as _rx
_rx.setup(app)

import backup_extra as _bk
_bk.setup(app)

import update_extra as _ux
_ux.setup(app)

import learn_extra as _lx
_lx.setup(app)
