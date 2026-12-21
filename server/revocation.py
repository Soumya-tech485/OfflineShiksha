import os, json, hashlib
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
