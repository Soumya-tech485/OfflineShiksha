import os, sqlite3, shutil, tempfile
from fastapi import Form, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "data", "sarthi.db")
def _pin():
    p = os.path.join(BASE, "hub_pin.txt")
    if not os.path.isfile(p): open(p, "w").write("1234")
    return open(p).read().strip()
def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    async def backup(p: str = ""):
        if p != _pin(): raise HTTPException(403, "wrong PIN")
        tmp = tempfile.mktemp(suffix=".db")
        a = sqlite3.connect(DB); b = sqlite3.connect(tmp); a.backup(b); b.close(); a.close()
        return FileResponse(tmp, filename="offlineshiksha-backup.db", media_type="application/octet-stream")
    async def restore(p: str = Form(""), file: UploadFile = File(...)):
        if p != _pin(): raise HTTPException(403, "wrong PIN")
        tmp = tempfile.mktemp(suffix=".db")
        with open(tmp, "wb") as f: shutil.copyfileobj(file.file, f)
        try:
            c = sqlite3.connect(tmp); c.execute("SELECT COUNT(*) FROM students"); c.close()
        except Exception:
            os.remove(tmp); raise HTTPException(400, "not a valid OfflineShiksha backup")
        shutil.copy2(DB, DB + ".bak")
        a = sqlite3.connect(tmp); b = sqlite3.connect(DB); a.backup(b); b.close(); a.close()
        os.remove(tmp)
        return {"status": "restored"}
    for path, fn, meth in [("/api/backup", backup, ["GET"]), ("/api/restore", restore, ["POST"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
