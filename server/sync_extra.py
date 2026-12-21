import os, json
from fastapi import HTTPException
from fastapi.responses import HTMLResponse, FileResponse
import mule
BASE = os.path.dirname(os.path.abspath(__file__)); PIN_FILE = os.path.join(BASE, "hub_pin.txt")
def _pin():
    if not os.path.isfile(PIN_FILE): open(PIN_FILE,"w").write("1234")
    return open(PIN_FILE).read().strip()
EXPORT_HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Export</title>
<style>body{font-family:system-ui;max-width:700px;margin:auto;padding:20px;background:#f8fafc}card{display:block}.card{background:#fff;border-radius:12px;padding:20px;box-shadow:0 2px 8px rgba(0,0,0,.06)}input{padding:10px;border-radius:8px;border:1px solid #cbd5e1;width:120px}button{padding:10px 16px;border:none;border-radius:8px;background:#2563eb;color:#fff;font-weight:600;cursor:pointer}pre{background:#0f172a;color:#e2e8f0;padding:14px;border-radius:8px;overflow:auto;font-size:12px}</style></head><body>
<div class="card"><h2>📤 Export anonymized aggregates</h2><p>Teacher PIN required. Only concept-level counts leave the hub — no names, no codes, no phone numbers (DPDP-safe).</p>
<input id="pin" type="password" placeholder="PIN"> <button onclick="go()">Export</button> <button onclick="dl()">Download JSON</button>
<pre id="out">Enter PIN (default 1234) and press Export.</pre></div>
<script>let last=null;
async function go(){const r=await fetch('/api/export_aggregates?pin='+document.getElementById('pin').value);
 if(r.status===403){document.getElementById('out').textContent='❌ Wrong teacher PIN';return;}
 last=await r.json();document.getElementById('out').textContent=JSON.stringify(last,null,2);}
function dl(){if(!last)return;const b=new Blob([JSON.stringify(last,null,2)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='aggregates.json';a.click();}
</script></body></html>"""
def setup(app):
    ex = {getattr(r,"path","") for r in app.routes}
    async def sync_manifest():
        if not os.path.isfile(os.path.join(mule.BUNDLE,"bundle_manifest.json")): mule.build_bundle()
        return json.load(open(os.path.join(mule.BUNDLE,"bundle_manifest.json"),encoding="utf-8"))
    async def sync_sig(): return FileResponse(os.path.join(mule.BUNDLE,"bundle_manifest.json.sig"))
    async def sync_pub(): return FileResponse(os.path.join(mule.BUNDLE,"trusted_pubkey.pem"))
    async def sync_chunk(sha256: str):
        p = os.path.join(mule.BUNDLE,"chunks",sha256)
        if not os.path.isfile(p): raise HTTPException(404,"chunk not found")
        return FileResponse(p)
    async def export_aggregates(pin: str = ""):
        if pin != _pin(): raise HTTPException(403,"wrong teacher PIN")
        return mule.aggregates()
    async def export_page(): return HTMLResponse(EXPORT_HTML)
    for path, fn, meth in [("/api/sync/manifest",sync_manifest,["GET"]),("/api/sync/manifest.sig",sync_sig,["GET"]),
                           ("/api/sync/pubkey",sync_pub,["GET"]),("/api/sync/chunk/{sha256}",sync_chunk,["GET"]),
                           ("/api/export_aggregates",export_aggregates,["GET"]),("/export",export_page,["GET"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
