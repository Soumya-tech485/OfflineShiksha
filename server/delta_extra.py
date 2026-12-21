import os
from fastapi import Form, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import delta, revocation
BASE = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(BASE, "templates"); PUB = os.path.join(BASE, "trusted_pubkey.pem")
def pin():
    p = os.path.join(BASE, "hub_pin.txt")
    if not os.path.isfile(p): open(p, "w").write("1234")
    return open(p).read().strip()
def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    tpl = Jinja2Templates(directory=T)
    async def page(request: Request):
        try: return tpl.TemplateResponse(request, "delta.html", {})
        except TypeError: return tpl.TemplateResponse("delta.html", {"request": request})
    async def plist(): return delta.list_patches()
    async def base(capsule_id: str = Form(...), p: str = Form("")):
        if p != pin(): raise HTTPException(403, "wrong PIN")
        delta.baseline(capsule_id); return {"status": "baseline saved"}
    async def make(capsule_id: str = Form(...), p: str = Form("")):
        if p != pin(): raise HTTPException(403, "wrong PIN")
        return delta.make_patch(capsule_id)
    async def key(): return {"fingerprint": revocation.fingerprint(PUB), "revoked": revocation.is_revoked(PUB), "list": revocation.listing()}
    async def rev(p: str = Form("")):
        if p != pin(): raise HTTPException(403, "wrong PIN")
        return revocation.revoke(revocation.fingerprint(PUB))
    async def res(p: str = Form("")):
        if p != pin(): raise HTTPException(403, "wrong PIN")
        return revocation.restore(revocation.fingerprint(PUB))
    for path, fn, meth in [("/delta", page, ["GET"]), ("/api/delta/list", plist, ["GET"]),
                           ("/api/delta/baseline", base, ["POST"]), ("/api/delta/make", make, ["POST"]),
                           ("/api/trust/key", key, ["GET"]), ("/api/trust/revoke", rev, ["POST"]),
                           ("/api/trust/restore", res, ["POST"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
