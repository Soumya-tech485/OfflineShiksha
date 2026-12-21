from fastapi import Form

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
