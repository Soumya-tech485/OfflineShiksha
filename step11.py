import os, json, sys
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server")
T = os.path.join(S, "templates"); SC = os.path.join(R, "scripts")
for d in (T, SC, os.path.join(S, "deltas")): os.makedirs(d, exist_ok=True)

open(os.path.join(S, "delta.py"), "w", encoding="utf-8").write('''import os, json, hashlib, subprocess, shutil
from datetime import datetime
BASE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(BASE)
STORE = os.path.join(BASE, "capsules_store"); DELTA = os.path.join(BASE, "deltas")
KEY = os.path.join(ROOT, "factory", "signing_key.pem"); PUB = os.path.join(BASE, "trusted_pubkey.pem")
CHUNK = 1024
def sha(b): return hashlib.sha256(b).hexdigest()
def chunks_of(d): return [d[i:i+CHUNK] for i in range(0, len(d), CHUNK)] or [b""]
def snapshot(cid, store=STORE):
    d = os.path.join(store, cid); out = {}
    for n in sorted(os.listdir(d)):
        p = os.path.join(d, n)
        if os.path.isfile(p):
            data = open(p, "rb").read()
            out[n] = {"sha256": sha(data), "size": len(data), "chunks": [sha(c) for c in chunks_of(data)]}
    return {"capsule_id": cid, "files": out, "ts": datetime.now().isoformat()}
def baseline(cid, store=STORE):
    os.makedirs(DELTA, exist_ok=True)
    s = snapshot(cid, store); json.dump(s, open(os.path.join(DELTA, cid + ".base.json"), "w"), indent=2); return s
def make_patch(cid, store=STORE):
    bp = os.path.join(DELTA, cid + ".base.json"); cur = snapshot(cid, store); pool = {}
    d = os.path.join(store, cid)
    for n in cur["files"]:
        for c in chunks_of(open(os.path.join(d, n), "rb").read()): pool[sha(c)] = c
    full = sum(f["size"] for f in cur["files"].values())
    if not os.path.isfile(bp):
        json.dump(cur, open(bp, "w"), indent=2)
        return {"status": "baseline created", "capsule_id": cid, "patch_bytes": 0, "full_bytes": full, "savings_pct": 0}
    base = json.load(open(bp)); old = set()
    for f in base["files"].values(): old.update(f["chunks"])
    new = []
    for f in cur["files"].values():
        for h in f["chunks"]:
            if h not in old and h not in new: new.append(h)
    ts = datetime.now().strftime("%Y%m%d-%H%M%S"); pd = os.path.join(DELTA, "patches", cid + "-" + ts)
    os.makedirs(os.path.join(pd, "chunks"), exist_ok=True); pb = 0
    for h in new:
        open(os.path.join(pd, "chunks", h), "wb").write(pool[h]); pb += len(pool[h])
    mp = os.path.join(pd, "manifest.json"); json.dump(cur, open(mp, "w"), indent=2)
    if os.path.isfile(KEY):
        subprocess.run(["openssl","pkeyutl","-sign","-inkey",KEY,"-rawin","-in",mp,"-out",mp+".sig"], check=True)
    if os.path.isfile(PUB): shutil.copyfile(PUB, os.path.join(pd, "trusted_pubkey.pem"))
    info = {"capsule_id": cid, "created": ts, "path": pd, "new_chunks": len(new), "patch_bytes": pb,
            "full_bytes": full, "savings_pct": round(100*(1-pb/full), 1) if full else 0}
    json.dump(info, open(os.path.join(pd, "patch.json"), "w"), indent=2)
    json.dump(cur, open(bp, "w"), indent=2); return info
def list_patches():
    root = os.path.join(DELTA, "patches"); out = []
    if os.path.isdir(root):
        for n in sorted(os.listdir(root), reverse=True):
            f = os.path.join(root, n, "patch.json")
            if os.path.isfile(f): out.append(json.load(open(f)))
    return out
def apply_patch(pd, target_store):
    mp = os.path.join(pd, "manifest.json"); sp = mp + ".sig"; pub = os.path.join(pd, "trusted_pubkey.pem")
    if not all(os.path.isfile(x) for x in (mp, sp, pub)): return False, "missing patch signature"
    r = subprocess.run(["openssl","pkeyutl","-verify","-pubin","-inkey",pub,"-rawin","-in",mp,"-sigfile",sp], capture_output=True)
    if r.returncode != 0: return False, "BAD patch signature - rejected"
    cur = json.load(open(mp)); cid = cur["capsule_id"]; td = os.path.join(target_store, cid); pool = {}
    if os.path.isdir(td):
        for n in os.listdir(td):
            p = os.path.join(td, n)
            if os.path.isfile(p):
                for c in chunks_of(open(p, "rb").read()): pool[sha(c)] = c
    pcd = os.path.join(pd, "chunks")
    for h in os.listdir(pcd):
        b = open(os.path.join(pcd, h), "rb").read()
        if sha(b) != h: return False, "TAMPERED patch chunk " + h[:12]
        pool[h] = b
    os.makedirs(td, exist_ok=True)
    for n, info in cur["files"].items():
        try: data = b"".join(pool[h] for h in info["chunks"])
        except KeyError: return False, "missing base chunk for " + n
        if sha(data) != info["sha256"]: return False, "hash mismatch " + n
        open(os.path.join(td, n), "wb").write(data)
    return True, "applied to " + td
''')

open(os.path.join(S, "revocation.py"), "w", encoding="utf-8").write('''import os, json, hashlib
BASE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(BASE, "revoked.json")
def _load():
    if not os.path.isfile(F): return {"revoked": []}
    try: return json.load(open(F))
    except Exception: return {"revoked": []}
def fingerprint(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16] if os.path.isfile(p) else ""
def is_revoked(p): return fingerprint(p) in _load()["revoked"]
def revoke(fp):
    d = _load()
    if fp and fp not in d["revoked"]: d["revoked"].append(fp)
    json.dump(d, open(F, "w"), indent=2); return d
def restore(fp):
    d = _load(); d["revoked"] = [x for x in d["revoked"] if x != fp]
    json.dump(d, open(F, "w"), indent=2); return d
def listing(): return _load()["revoked"]
''')

ep = os.path.join(S, "extras.py")
if os.path.isfile(ep):
    s = open(ep, encoding="utf-8").read()
    if "revocation" not in s:
        s = s.replace('    return {"signed": True, "valid": r.returncode == 0}',
'''    ok = r.returncode == 0
    try:
        import revocation
        if ok and revocation.is_revoked(PUB): return {"signed": True, "valid": False, "revoked": True}
    except Exception: pass
    return {"signed": True, "valid": ok}''')
        open(ep, "w", encoding="utf-8").write(s); print("extras.py: revocation check added")
    else: print("extras.py: revocation already wired")

open(os.path.join(S, "delta_extra.py"), "w", encoding="utf-8").write('''import os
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
''')

open(os.path.join(T, "delta.html"), "w", encoding="utf-8").write("""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Delta & Trust</title><style>
body{font-family:system-ui;max-width:800px;margin:auto;padding:18px;background:#f8fafc;color:#0f172a}
h1{color:#2563eb;font-size:22px}.card{background:#fff;border-radius:12px;padding:16px;margin-bottom:14px;box-shadow:0 2px 8px rgba(0,0,0,.06)}
table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:7px;border-bottom:1px solid #e2e8f0;text-align:left}
input,select{padding:9px;border:1px solid #cbd5e1;border-radius:8px}button{padding:9px 14px;border:none;border-radius:8px;background:#2563eb;color:#fff;font-weight:600;cursor:pointer;margin-right:6px}
.warn{background:#dc2626}.big{font-size:26px;font-weight:800;color:#16a34a}
</style></head><body><h1>🧬 Delta patches & key trust</h1>
<div class="card">PIN <input id="pin" type="password" value="1234" style="width:100px">
<select id="cid"></select>
<button onclick="mk(true)">Set baseline</button><button onclick="mk(false)">Create patch</button>
<p style="font-size:13px;color:#64748b">Baseline = what the village already has. Edit a lesson, then Create patch: only changed chunks ship.</p></div>
<div class="card"><h3>Patches</h3><table id="t"></table></div>
<div class="card"><h3>🔑 Signing key</h3><div id="k"></div>
<button class="warn" onclick="rv()">Revoke key (demo)</button><button onclick="rs()">Restore key</button></div>
<script>
const P=()=>document.getElementById('pin').value;
async function load(){
 const cs=await (await fetch('/api/capsules')).json();
 document.getElementById('cid').innerHTML=cs.map(c=>'<option>'+c.id+'</option>').join('');
 const ps=await (await fetch('/api/delta/list')).json();
 document.getElementById('t').innerHTML='<tr><th>Capsule</th><th>Created</th><th>Full</th><th>Patch</th><th>Saved</th></tr>'+
  (ps.map(p=>'<tr><td>'+p.capsule_id+'</td><td>'+p.created+'</td><td>'+p.full_bytes+' B</td><td>'+p.patch_bytes+' B</td><td class="big">'+p.savings_pct+'%</td></tr>').join('')||'<tr><td colspan=5>No patches yet</td></tr>');
 const k=await (await fetch('/api/trust/key')).json();
 document.getElementById('k').innerHTML='fingerprint <b>'+k.fingerprint+'</b> — '+(k.revoked?'<span style="color:#dc2626;font-weight:700">REVOKED: all capsules rejected</span>':'<span style="color:#166534;font-weight:700">active</span>');
}
async function mk(b){const fd=new FormData();fd.append('capsule_id',document.getElementById('cid').value);fd.append('p',P());
 const r=await fetch(b?'/api/delta/baseline':'/api/delta/make',{method:'POST',body:fd});const j=await r.json();
 alert(r.ok?JSON.stringify(j):('Error: '+(j.detail||'')));load();}
async function rv(){if(!confirm('Revoke the signing key? Every capsule will fail verification until restored.'))return;
 const fd=new FormData();fd.append('p',P());await fetch('/api/trust/revoke',{method:'POST',body:fd});load();}
async function rs(){const fd=new FormData();fd.append('p',P());await fetch('/api/trust/restore',{method:'POST',body:fd});load();}
load();
</script></body></html>""")

open(os.path.join(SC, "delta_demo.py"), "w", encoding="utf-8").write('''import os, sys, json, shutil, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import delta
cid = "math-g7-fractions"
src = os.path.join(delta.STORE, cid)
work = os.path.join(ROOT, "delta_demo", "source"); vill = os.path.join(ROOT, "delta_demo", "village")
for d in (work, vill):
    if os.path.isdir(d): shutil.rmtree(d)
    os.makedirs(d, exist_ok=True); shutil.copytree(src, os.path.join(d, cid))
bf = os.path.join(delta.DELTA, cid + ".base.json")
if os.path.isfile(bf): os.remove(bf)
delta.baseline(cid, work)
cp = os.path.join(work, cid, "content.json"); c = json.load(open(cp, encoding="utf-8"))
c["lessons"][0]["text_en"] += " Remember: the bottom number never tells how many you ate."
c["lessons"][0]["text_hi"] += " याद रखें: नीचे की संख्या यह नहीं बताती कि आपने कितने खाए।"
json.dump(c, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
mp = os.path.join(work, cid, "manifest.json"); m = json.load(open(mp, encoding="utf-8"))
m["version"] = "1.0.1"; json.dump(m, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
if os.path.isfile(delta.KEY):
    subprocess.run(["openssl","pkeyutl","-sign","-inkey",delta.KEY,"-rawin","-in",mp,
                    "-out",os.path.join(work, cid, "signature.sig")], check=True)
info = delta.make_patch(cid, work)
print("full capsule :", info["full_bytes"], "bytes")
print("delta patch  :", info["patch_bytes"], "bytes in", info["new_chunks"], "chunk(s)")
print("SAVED        :", str(info["savings_pct"]) + "%")
ok, msg = delta.apply_patch(info["path"], vill)
print("apply to village:", "OK" if ok else "FAIL", "-", msg)
a = open(os.path.join(work, cid, "content.json"), "rb").read()
b = open(os.path.join(vill, cid, "content.json"), "rb").read()
print("village content identical to source:", a == b)
''')

mp = os.path.join(S, "main.py"); src = open(mp, encoding="utf-8").read()
if "# OFFLINE_STEP11_V1" not in src:
    open(mp, "a", encoding="utf-8").write("\n# OFFLINE_STEP11_V1\nimport delta_extra as _dl\n_dl.setup(app)\n")
    print("main.py: delta + trust routes added")
else: print("main.py already has Step11")

dp = os.path.join(T, "dashboard.html")
if os.path.isfile(dp):
    d = open(dp, encoding="utf-8").read()
    if 'href="/delta"' not in d:
        d = d.replace('<div class="grid">', '<p style="margin-bottom:14px"><a href="/delta">🧬 Delta patches & key trust</a></p><div class="grid">', 1)
        open(dp, "w", encoding="utf-8").write(d); print("dashboard nav added")
print("STEP11 COMPLETE")
