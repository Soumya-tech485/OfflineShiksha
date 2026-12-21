import os, json, hashlib, subprocess, shutil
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
