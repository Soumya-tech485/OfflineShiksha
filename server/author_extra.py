import os, json
from datetime import date
from fastapi import Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
BASE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(BASE)
T = os.path.join(BASE, "templates"); SG = os.path.join(ROOT, "factory", "staging")
def pin():
    p = os.path.join(BASE, "hub_pin.txt")
    if not os.path.isfile(p): open(p, "w").write("1234")
    return open(p).read().strip()
def build(d):
    cid = d["capsule_id"].strip()
    mc = "MC-" + cid.upper().replace("-", "")[:10] + "-1"
    opts = [{"text": d["o0"], "misconception_id": mc}, {"text": d["o1"], "misconception_id": ""}, {"text": d["o2"], "misconception_id": mc}]
    correct = int(d["correct"])
    opts[correct]["misconception_id"] = ""
    for i, o in enumerate(opts):
        if i != correct: o["misconception_id"] = mc
    con = d["capsule_id"] + "-c1"
    return {"manifest": {"id": cid, "version": "1.0.0", "subject": d["subject"], "grade": int(d["grade"]),
              "board": "custom", "languages": ["en","hi"], "title_en": d["title_en"], "title_hi": d["title_hi"],
              "created": str(date.today()), "review_status": "unreviewed"},
            "concepts": [{"id": con, "title_en": d["concept_en"], "title_hi": d["concept_hi"], "prereq": []}],
            "lessons": [{"concept_id": con, "text_en": d["text_en"], "text_hi": d["text_hi"],
                         "examples": [], "summary_en": d["concept_en"], "summary_hi": d["concept_hi"]}],
            "quizzes": [{"id": "a1", "concept_id": con, "question_en": d["q_en"], "question_hi": d["q_hi"],
                         "options": opts, "correct": correct}],
            "misconceptions": {mc: {"desc_en": d["mc_en"], "desc_hi": d["mc_hi"],
              "mini_lesson_en": d["mini_en"], "mini_lesson_hi": d["mini_hi"],
              "activity_en": d["act_en"], "activity_hi": d["act_hi"],
              "retest": {"question_en": d["rt_en"], "question_hi": d["rt_hi"],
                         "options": [d["r0"], d["r1"], d["r2"]], "correct": int(d["rcorrect"])}}}}
def validate(c):
    e = []
    if not c["manifest"]["id"]: e.append("capsule id empty")
    for l in c["lessons"]:
        if not l["text_en"].strip() or not l["text_hi"].strip(): e.append("lesson needs both languages")
        avg = sum(len(s.split()) for s in l["text_en"].split(".")) / max(1, len(l["text_en"].split(".")))
        if avg > 25: e.append("reading level too high (avg words/sentence " + str(round(avg)) + ")")
    for q in c["quizzes"]:
        if not (0 <= q["correct"] < len(q["options"])): e.append("correct index out of range")
        if any(not o["text"].strip() for o in q["options"]): e.append("empty option")
        if q["options"][q["correct"]]["misconception_id"]: e.append("correct option must not be tagged")
        for i, o in enumerate(q["options"]):
            if i != q["correct"] and o["misconception_id"] not in c["misconceptions"]: e.append("distractor tag unresolved")
    for k, v in c["misconceptions"].items():
        if not v["mini_lesson_en"].strip() or not v["mini_lesson_hi"].strip(): e.append("mini-lesson needs both languages")
        if not (0 <= v["retest"]["correct"] < len(v["retest"]["options"])): e.append("re-test correct index invalid")
    return e
def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    tpl = Jinja2Templates(directory=T)
    async def page(request: Request):
        try: return tpl.TemplateResponse(request, "author.html", {})
        except TypeError: return tpl.TemplateResponse("author.html", {"request": request})
    async def create(payload: str = Form(...), p: str = Form("")):
        if p != pin(): raise HTTPException(403, "wrong teacher PIN")
        d = json.loads(payload); c = build(d); errs = validate(c)
        if errs: raise HTTPException(400, "; ".join(errs))
        cid = c["manifest"]["id"]; dest = os.path.join(SG, cid); os.makedirs(dest, exist_ok=True)
        json.dump(c["manifest"], open(os.path.join(dest,"manifest.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
        json.dump({k:v for k,v in c.items() if k!="manifest"}, open(os.path.join(dest,"content.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
        return {"status": "staged", "capsule_id": cid, "next": "/review"}
    for path, fn, meth in [("/author", page, ["GET"]), ("/api/author/create", create, ["POST"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
