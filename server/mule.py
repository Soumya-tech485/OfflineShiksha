import os, json, hashlib, subprocess, shutil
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
