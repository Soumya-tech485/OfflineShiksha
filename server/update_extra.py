import os, json
BASE = os.path.dirname(os.path.abspath(__file__))
META = os.path.join(BASE, "app_meta.json")
def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    async def app_meta():
        d = {"version": "1.1", "apk": "https://github.com/Soumya-tech485/OfflineShiksha/releases/latest/download/OfflineShiksha.apk"}
        if os.path.isfile(META):
            try: d.update(json.load(open(META, encoding="utf-8")))
            except Exception: pass
        return d
    if "/api/app_meta" not in ex: app.add_api_route("/api/app_meta", app_meta, methods=["GET"])
