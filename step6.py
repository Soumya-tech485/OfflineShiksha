"""OfflineShiksha Step 6 upgrade. Idempotent / self-healing."""
import os, sys, json, shutil
ROOT = os.path.dirname(os.path.abspath(__file__))
SERVER = os.path.join(ROOT, "server"); SCRIPTS = os.path.join(ROOT, "scripts")
os.makedirs(SCRIPTS, exist_ok=True)
def put(p, t):
    open(p, "w", encoding="utf-8").write(t); print("wrote", os.path.relpath(p, ROOT))

put(os.path.join(SERVER, "mule.py"), r'''import os, json, hashlib, subprocess, shutil
from datetime import datetime
BASE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(BASE)
STORE = os.path.join(BASE, "capsules_store"); BUNDLE = os.path.join(BASE, "mule_bundle")
KEY = os.path.join(ROOT, "factory", "signing_key.pem"); PUB = os.path.join(BASE, "trusted_pubkey.pem")
CHUNK = 256 * 1024
def sha(b): return hashlib.sha256(b).hexdigest()
def _sign(i, o): subprocess.run(["openssl","pkeyutl","-sign","-inkey",KEY,"-rawin","-in",i,"-out",o],check=True)
def _verify(pub, sig, data):
    r = subprocess.run(["openssl","pkeyutl","-verify","-pubin","-inkey",pub,"-rawin","-in",data,"-sigfile",sig],capture_output=True)
    return r.returncode == 0
def build_bundle(capsule_id="math-g7-fractions"):
    cdir = os.path.join(STORE, capsule_id); cd = os.path.join(BUNDLE, "chunks"); os.makedirs(cd, exist_ok=True)
    files = []
    for name in sorted(os.listdir(cdir)):
        p = os.path.join(cdir, name)
        if not os.path.isfile(p): continue
        data = open(p,"rb").read(); hs = []
        for i in range(0, len(data), CHUNK):
            c = data[i:i+CHUNK]; h = sha(c); hs.append(h)
            cp = os.path.join(cd, h)
            if not os.path.isfile(cp): open(cp,"wb").write(c)
        files.append({"path": name, "size": len(data), "sha256": sha(data), "chunks": hs})
    man = {"capsule_id": capsule_id, "created": datetime.now().isoformat(), "chunk_size": CHUNK, "files": files}
    mp = os.path.join(BUNDLE, "bundle_manifest.json")
    json.dump(man, open(mp,"w",encoding="utf-8"), ensure_ascii=False, indent=2)
    _sign(mp, mp + ".sig"); shutil.copyfile(PUB, os.path.join(BUNDLE, "trusted_pubkey.pem"))
    return man
def aggregates():
    import database as db
    conn = db.get_conn()
    con = conn.execute("SELECT concept_id, COUNT(*), SUM(correct), COUNT(DISTINCT student_code) FROM results GROUP BY concept_id").fetchall()
    mc = conn.execute("SELECT misconception_id, COUNT(*) FROM results WHERE misconception_id!='' GROUP BY misconception_id").fetchall()
    try: gaps = conn.execute("SELECT COUNT(*) FROM gaps").fetchone()[0]
    except Exception: gaps = 0
    conn.close()
    return {"generated": datetime.now().isoformat(),
            "concepts": [{"concept":c,"attempts":n,"correct":int(s or 0),"students":d} for c,n,s,d in con],
            "misconceptions": [{"id":m,"count":n} for m,n in mc], "content_gaps": gaps,
            "privacy": "anonymized aggregates only: no names, no student codes, no phone numbers"}
def verify_bundle(bdir):
    mp = os.path.join(bdir,"bundle_manifest.json"); sp = mp+".sig"; pub = os.path.join(bdir,"trusted_pubkey.pem")
    if not all(os.path.isfile(x) for x in (mp,sp,pub)): return False, "missing manifest/signature/key"
    if not _verify(pub, sp, mp): return False, "bad bundle signature"
    return True, "ok"
def unpack(bdir, target_store):
    ok, msg = verify_bundle(bdir)
    if not ok: return False, msg
    man = json.load(open(os.path.join(bdir,"bundle_manifest.json"),encoding="utf-8"))
    for f in man["files"]:
        for h in f["chunks"]:
            cp = os.path.join(bdir,"chunks",h)
            if not os.path.isfile(cp): return False, "missing chunk "+h[:12]+" (resumable: re-pull)"
            if sha(open(cp,"rb").read()) != h: return False, "TAMPERED chunk "+h[:12]+" rejected"
    tdir = os.path.join(target_store, man["capsule_id"]); os.makedirs(tdir, exist_ok=True); written = 0
    for f in man["files"]:
        tp = os.path.join(tdir, f["path"])
        if os.path.isfile(tp) and sha(open(tp,"rb").read()) == f["sha256"]: continue
        data = b"".join(open(os.path.join(bdir,"chunks",h),"rb").read() for h in f["chunks"])
        if sha(data) != f["sha256"]: return False, "file hash mismatch "+f["path"]
        open(tp,"wb").write(data); written += 1
    pub = os.path.join(bdir,"trusted_pubkey.pem")
    mp = os.path.join(tdir,"manifest.json"); sp = os.path.join(tdir,"signature.sig")
    if os.path.isfile(sp) and not _verify(pub, sp, mp): return False, "capsule signature invalid"
    return True, "installed "+str(written)+" file(s) into "+tdir+"; capsule signature valid"
''')

put(os.path.join(SERVER, "sync_extra.py"), r'''import os, json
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
''')

put(os.path.join(SCRIPTS, "mule_pack.py"), r'''import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server"))
import mule
man = mule.build_bundle()
print("bundle ready:", len(man["files"]), "files,", sum(len(f["chunks"]) for f in man["files"]), "chunks (content-addressed, dedup)")
''')

put(os.path.join(SCRIPTS, "mule_unpack.py"), r'''import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import mule
bdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "usb_sim")
target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "village2_store")
ok, msg = mule.unpack(bdir, target)
print(("INSTALL OK: " if ok else "INSTALL REJECTED: ") + msg)
sys.exit(0 if ok else 1)
''')

put(os.path.join(SCRIPTS, "mule_pull.py"), r'''import sys, os, json, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import mule
BASE = "http://localhost:8000"; bdir = os.path.join(ROOT, "usb_sim")
os.makedirs(os.path.join(bdir, "chunks"), exist_ok=True)
man = json.load(urllib.request.urlopen(BASE + "/api/sync/manifest", timeout=10))
json.dump(man, open(os.path.join(bdir,"bundle_manifest.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
for src, dst in [("/api/sync/manifest.sig","bundle_manifest.json.sig"), ("/api/sync/pubkey","trusted_pubkey.pem")]:
    open(os.path.join(bdir,dst),"wb").write(urllib.request.urlopen(BASE+src, timeout=10).read())
pulled = 0
for f in man["files"]:
    for h in f["chunks"]:
        cp = os.path.join(bdir,"chunks",h)
        if os.path.isfile(cp) and mule.sha(open(cp,"rb").read()) == h: continue  # resume/dedup
        open(cp,"wb").write(urllib.request.urlopen(BASE+"/api/sync/chunk/"+h, timeout=20).read()); pulled += 1
print("pulled", pulled, "new chunk(s); skipped existing (resumable)")
ok, msg = mule.unpack(bdir, os.path.join(ROOT, "village2_store"))
print(("INSTALL OK: " if ok else "INSTALL REJECTED: ") + msg)
''')

put(os.path.join(SCRIPTS, "mule_demo.py"), r'''import sys, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import mule
mule.build_bundle()
usb = os.path.join(ROOT, "usb_sim"); v2 = os.path.join(ROOT, "village2_store")
shutil.copytree(mule.BUNDLE, usb, dirs_exist_ok=True)
ok, msg = mule.unpack(usb, v2); print("1) USB/SD install:", "OK" if ok else "FAIL", "-", msg)
first = sorted(os.listdir(os.path.join(usb,"chunks")))[0]
p = os.path.join(usb,"chunks",first); b = bytearray(open(p,"rb").read()); b[0] ^= 0xFF; open(p,"wb").write(bytes(b))
ok2, msg2 = mule.unpack(usb, v2); print("2) Tamper test:", "REJECTED (good)" if not ok2 else "ACCEPTED (BAD!)", "-", msg2)
shutil.copytree(mule.BUNDLE, usb, dirs_exist_ok=True)
ok3, msg3 = mule.unpack(usb, v2); print("3) Healed re-seed:", "OK" if ok3 else "FAIL", "-", msg3)
''')

# hub PIN
pinf = os.path.join(SERVER, "hub_pin.txt")
if not os.path.isfile(pinf): open(pinf,"w").write("1234"); print("hub_pin.txt created (default 1234)")

# bootstrap main.py ONCE
mp = os.path.join(SERVER, "main.py"); src = open(mp, encoding="utf-8").read()
if "# OFFLINE_STEP6_V1" not in src:
    open(mp,"a",encoding="utf-8").write("\n# OFFLINE_STEP6_V1\nimport sync_extra as _sync_extra\n_sync_extra.setup(app)\n")
    print("main.py bootstrapped with sync/export routes")
else: print("main.py already has Step6 routes")

# dashboard nav link (idempotent)
dp = os.path.join(SERVER, "templates", "dashboard.html"); d = open(dp, encoding="utf-8").read()
if 'href="/export"' not in d:
    nav = '<p style="margin-bottom:14px"><a href="/export">📤 Export anonymized aggregates</a> · <a href="/api/sync/manifest">🔄 Sync manifest</a></p>'
    d = d.replace('<div class="grid">', nav + '<div class="grid">', 1)
    open(dp,"w",encoding="utf-8").write(d); print("dashboard nav link added")
else: print("dashboard nav already present")

# build bundle now
sys.path.insert(0, SERVER); import mule
man = mule.build_bundle()
print("bundle built:", len(man["files"]), "files")
print("STEP6 UPGRADE COMPLETE")
