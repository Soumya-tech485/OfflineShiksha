"""OfflineShiksha Central Teacher Server - FastAPI."""
from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from fastapi.middleware.cors import CORSMiddleware
import database as db
import os, json

db.init_db()
app = FastAPI(title="OfflineShiksha Teacher Server")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates"))
CAPSULE_STORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capsules_store")

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    ctx = {
        "students": db.get_students(),
        "heatmap": db.get_heatmap(),
        "help_list": db.who_needs_help()
    }
    try:
        return templates.TemplateResponse(request, "dashboard.html", ctx)
    except TypeError:
        ctx["request"] = request
        return templates.TemplateResponse("dashboard.html", ctx)

@app.post("/api/register")
async def register(code: str = Form(...), name: str = Form(...), grade: str = Form("7")):
    ok = db.register_student(code, name, grade)
    return {"status": "registered" if ok else "already exists"}

@app.get("/api/capsules")
async def list_capsules():
    items = []
    if os.path.exists(CAPSULE_STORE):
        for d in os.listdir(CAPSULE_STORE):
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
    chosen: int = Form(...), correct: int = Form(...), misconception_id: str = Form("")
):
    db.save_result(student_code, capsule_id, question_id, concept_id, chosen, bool(correct), misconception_id)
    db.update_mastery(student_code, concept_id, bool(correct))
    return {"status": "synced", "correct": bool(correct)}

@app.get("/api/performance/{student_code}")
async def performance(student_code: str):
    return {
        "student": student_code,
        "mastery": [{"concept": c, "p_known": round(p, 3), "attempts": a}
                    for c, p, a in db.get_mastery_map(student_code)]
    }

@app.get("/api/heatmap")
async def heatmap():
    return [{"misconception": m, "count": c} for m, c in db.get_heatmap()]

@app.get("/api/help")
async def help_list():
    return [{"student": s, "concept": c, "p_known": round(p, 3), "attempts": a}
            for s, c, p, a in db.who_needs_help()]

@app.get("/student", response_class=HTMLResponse)
async def student_app(request: Request):
    return templates.TemplateResponse(request, "student.html", {})

import ai_engine

@app.post("/api/ask")
async def ask_ai(
    question: str = Form(...),
    capsule_id: str = Form(...),
    subject: str = Form("mathematics")
):
    return ai_engine.ask(question, capsule_id, subject)

# OFFLINE_REPAIR_V1
import extras as _extras
import routes_extra as _routes_extra
_extras.init_extra()
_routes_extra.setup(app, _extras)

# OFFLINE_STEP6_V1
import sync_extra as _sync_extra
_sync_extra.setup(app)

# OFFLINE_STEP7_V1
import pwa_extra as _pwa
_pwa.setup(app)

# OFFLINE_STEP9_V1
import catalog_extra as _cat
_cat.setup(app)

# OFFLINE_STEP10_V1
import review_extra as _rev
_rev.setup(app)

# OFFLINE_STEP11_V1
import delta_extra as _dl
_dl.setup(app)

# OFFLINE_STEP13_V1
import author_extra as _au
_au.setup(app)

# OFFLINE_STEP19_V1
import assignment_extra as _as
_as.setup(app)

# OFFLINE_STEP22_V1
import syllabus_extra as _sx
_sx.setup(app)

# OFFLINE_STEP25_V1
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
app.mount("/teacher-app", StaticFiles(directory="../teacher-app/public", html=True), name="teacher-app")
@app.get("/teacher-app/")
async def teacher_app_root():
    return FileResponse("../teacher-app/public/index.html")

# OFFLINE_STEP27_V1
import roster_extra as _rx
_rx.setup(app)

# OFFLINE_STEP28_V1
import backup_extra as _bk
_bk.setup(app)

# OFFLINE_STEP30_V1
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
import update_extra as _ux
_ux.setup(app)
