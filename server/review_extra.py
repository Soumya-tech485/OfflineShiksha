import os, json, subprocess
from datetime import datetime, date, timedelta
from fastapi import Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import database as db
BASE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(BASE)
T = os.path.join(BASE, "templates"); ST = os.path.join(BASE, "capsules_store")
SG = os.path.join(ROOT, "factory", "staging"); KEY = os.path.join(ROOT, "factory", "signing_key.pem")
def pin():
    p = os.path.join(BASE, "hub_pin.txt")
    if not os.path.isfile(p): open(p, "w").write("1234")
    return open(p).read().strip()
def items(d):
    out = []
    for l in d.get("lessons", []): out.append(("lesson:"+l["concept_id"], "lesson", l.get("text_en",""), l.get("text_hi","")))
    for q in d.get("quizzes", []): out.append(("quiz:"+q["id"], "quiz", q.get("question_en",""), q.get("question_hi","")))
    for k, v in d.get("misconceptions", {}).items(): out.append(("mc:"+k, "misconception", v.get("mini_lesson_en",""), v.get("mini_lesson_hi","")))
    return out
def decisions(cid):
    c = db.get_conn(); r = c.execute("SELECT item_id,decision,note FROM review WHERE capsule_id=?", (cid,)).fetchall(); c.close()
    return {a: {"decision": b, "note": n} for a, b, n in r}
def reindex():
    c = db.get_conn(); c.execute("DELETE FROM capsule_fts")
    for cid in sorted(os.listdir(ST)):
        p = os.path.join(ST, cid, "content.json")
        if not os.path.isfile(p): continue
        d = json.load(open(p, encoding="utf-8"))
        ti = {x["id"]: x.get("title_en","") for x in d.get("concepts",[])}
        for l in d.get("lessons", []):
            c.execute("INSERT INTO capsule_fts VALUES(?,?,?,?)", (cid, l["concept_id"], ti.get(l["concept_id"],""), l.get("text_en","")+" "+l.get("text_hi","")))
    c.commit(); c.close()
def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    tpl = Jinja2Templates(directory=T)
    def page(req, name):
        try: return tpl.TemplateResponse(req, name, {})
        except TypeError: return tpl.TemplateResponse(name, {"request": req})
    async def review_page(request: Request): return page(request, "review.html")
    async def me_page(request: Request): return page(request, "me.html")
    async def learn_page(request: Request): return page(request, "learn.html")
    async def queue(p: str = ""):
        if p != pin(): raise HTTPException(403, "wrong teacher PIN")
        out = []
        if os.path.isdir(SG):
            for cid in sorted(os.listdir(SG)):
                f = os.path.join(SG, cid, "content.json")
                if not os.path.isfile(f): continue
                d = json.load(open(f, encoding="utf-8")); dec = decisions(cid)
                its = [{"id": i, "kind": k, "en": e, "hi": h, "decision": dec.get(i, {}).get("decision", ""), "note": dec.get(i, {}).get("note", "")} for i, k, e, h in items(d)]
                done = sum(1 for x in its if x["decision"] in ("approve", "edit"))
                out.append({"capsule_id": cid, "title": d.get("quizzes", [{}])[0].get("concept_id", cid), "items": its, "ready": done == len(its) and len(its) > 0})
        return out
    async def decide(capsule_id: str = Form(...), item_id: str = Form(...), decision: str = Form(...),
                     note: str = Form(""), edit_en: str = Form(""), edit_hi: str = Form(""), p: str = Form("")):
        if p != pin(): raise HTTPException(403, "wrong teacher PIN")
        c = db.get_conn()
        c.execute("INSERT INTO review VALUES(?,?,?,?,?,?,?) ON CONFLICT(capsule_id,item_id) DO UPDATE SET decision=?,note=?,edit_en=?,edit_hi=?,ts=?",
                  (capsule_id, item_id, decision, note, edit_en, edit_hi, datetime.now().isoformat(), decision, note, edit_en, edit_hi, datetime.now().isoformat()))
        c.commit(); c.close(); return {"status": "saved"}
    async def metrics():
        c = db.get_conn(); r = c.execute("SELECT decision, COUNT(*) FROM review GROUP BY decision").fetchall(); c.close()
        m = dict(r); tot = sum(m.values())
        return {"decisions": m, "total": tot, "edit_rate": round(m.get("edit", 0)/tot, 3) if tot else 0, "approval_rate": round((m.get("approve",0)+m.get("edit",0))/tot, 3) if tot else 0}
    async def publish(capsule_id: str = Form(...), p: str = Form("")):
        if p != pin(): raise HTTPException(403, "wrong teacher PIN")
        src = os.path.join(SG, capsule_id); f = os.path.join(src, "content.json")
        if not os.path.isfile(f): raise HTTPException(404, "not in staging")
        d = json.load(open(f, encoding="utf-8")); man = json.load(open(os.path.join(src, "manifest.json"), encoding="utf-8"))
        dec = decisions(capsule_id); its = items(d)
        missing = [i for i, k, e, h in its if dec.get(i, {}).get("decision") not in ("approve", "edit")]
        if missing: raise HTTPException(400, "unreviewed items remain: " + ", ".join(missing))
        c = db.get_conn(); ed = c.execute("SELECT item_id,edit_en,edit_hi FROM review WHERE capsule_id=? AND decision='edit'", (capsule_id,)).fetchall(); c.close()
        emap = {a: (b, cc) for a, b, cc in ed}
        for l in d.get("lessons", []):
            k = "lesson:" + l["concept_id"]
            if k in emap:
                if emap[k][0]: l["text_en"] = emap[k][0]
                if emap[k][1]: l["text_hi"] = emap[k][1]
        man["review_status"] = "teacher-verified"; man["reviewed_at"] = datetime.now().isoformat()
        dst = os.path.join(ST, capsule_id); os.makedirs(dst, exist_ok=True)
        cfile = os.path.join(dst, "content.json")
        json.dump(d, open(cfile, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        import hashlib
        man["content_sha256"] = hashlib.sha256(open(cfile, "rb").read()).hexdigest()
        json.dump(man, open(os.path.join(dst, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        if os.path.isfile(KEY):
            subprocess.run(["openssl","pkeyutl","-sign","-inkey",KEY,"-rawin","-in",os.path.join(dst,"manifest.json"),"-out",os.path.join(dst,"signature.sig")], check=True)
        reindex()
        try:
            import mule; mule.build_bundle()
        except Exception: pass
        return {"status": "published", "capsule_id": capsule_id, "signed": os.path.isfile(KEY)}
    async def search(q: str = ""):
        q = q.strip()
        if not q: return []
        c = db.get_conn(); rows = []
        try:
            m = " OR ".join(t + "*" for t in q.split() if len(t) > 1) or q
            rows = c.execute("SELECT capsule_id,concept_id,title,substr(body,1,220) FROM capsule_fts WHERE capsule_fts MATCH ? LIMIT 8", (m,)).fetchall()
        except Exception:
            rows = c.execute("SELECT capsule_id,concept_id,title,substr(body,1,220) FROM capsule_fts WHERE body LIKE ? LIMIT 8", ("%" + q + "%",)).fetchall()
        c.close()
        return [{"capsule_id": a, "concept_id": b, "title": cc, "snippet": d} for a, b, cc, d in rows]
    async def progress(code: str):
        c = db.get_conn()
        ms = c.execute("SELECT concept_id,p_known,attempts FROM mastery WHERE student_code=? ORDER BY p_known DESC", (code,)).fetchall()
        ts = c.execute("SELECT ts FROM results WHERE student_code=?", (code,)).fetchall(); c.close()
        days = sorted({(x[0] or "")[:10] for x in ts if x[0]})
        streak = 0; cur = date.today()
        if days and days[-1] == str(cur - timedelta(days=1)): cur = cur - timedelta(days=1)
        while str(cur) in days: streak += 1; cur = cur - timedelta(days=1)
        return {"student": code, "streak_days": streak, "active_days": len(days),
                "mastered": sum(1 for _, p, _ in ms if p >= 0.8),
                "mastery": [{"concept": a, "pct": round(p*100), "attempts": n} for a, p, n in ms]}
    for path, fn, meth in [("/review", review_page, ["GET"]), ("/me", me_page, ["GET"]), ("/learn", learn_page, ["GET"]),
                           ("/api/review/queue", queue, ["GET"]), ("/api/review/decide", decide, ["POST"]),
                           ("/api/review/metrics", metrics, ["GET"]), ("/api/review/publish", publish, ["POST"]),
                           ("/api/search", search, ["GET"]), ("/api/progress/{code}", progress, ["GET"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
