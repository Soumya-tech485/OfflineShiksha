"""Cryptographic capsule verification (Ed25519 + content SHA-256), content gaps, and student flags."""
import os
import json
import hashlib
import subprocess
from datetime import datetime
import database as db

BASE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(BASE, "trusted_pubkey.pem")


def init_extra():
    conn = db.get_conn()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS gaps(id INTEGER PRIMARY KEY AUTOINCREMENT, question TEXT, capsule_id TEXT, ts TEXT);
    CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY AUTOINCREMENT, student_code TEXT, capsule_id TEXT, item_id TEXT, note TEXT, ts TEXT);
    """)
    conn.commit()
    conn.close()


def log_gap(q, cid):
    conn = db.get_conn()
    conn.execute("INSERT INTO gaps(question,capsule_id,ts) VALUES(?,?,?)", (q, cid, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_gaps():
    conn = db.get_conn()
    r = conn.execute("SELECT question, COUNT(*) c FROM gaps GROUP BY question ORDER BY c DESC LIMIT 15").fetchall()
    conn.close()
    return r


def add_feedback(sc, cid, item, note):
    conn = db.get_conn()
    conn.execute(
        "INSERT INTO feedback(student_code,capsule_id,item_id,note,ts) VALUES(?,?,?,?,?)",
        (sc, cid, item, note, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_feedback():
    conn = db.get_conn()
    r = conn.execute("SELECT student_code,item_id,note FROM feedback ORDER BY id DESC LIMIT 20").fetchall()
    conn.close()
    return r


def _sha256_file(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def verify_capsule(cid):
    cdir = os.path.join(BASE, "capsules_store", cid)
    mp = os.path.join(cdir, "manifest.json")
    cp = os.path.join(cdir, "content.json")
    sp = os.path.join(cdir, "signature.sig")
    if not (os.path.isfile(mp) and os.path.isfile(sp) and os.path.isfile(PUB)):
        return {"signed": False, "valid": False, "reason": "missing manifest/signature/key"}
    r = subprocess.run(
        ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", PUB, "-rawin", "-in", mp, "-sigfile", sp],
        capture_output=True,
    )
    sig_ok = r.returncode == 0
    if not sig_ok:
        return {"signed": True, "valid": False, "reason": "manifest signature invalid"}
    try:
        man = json.load(open(mp, encoding="utf-8"))
        expected_hash = man.get("content_sha256", "")
        if expected_hash:
            if not os.path.isfile(cp):
                return {"signed": True, "valid": False, "reason": "content.json missing"}
            actual_hash = _sha256_file(cp)
            if actual_hash != expected_hash:
                return {"signed": True, "valid": False, "tampered": True, "reason": "content.json hash mismatch"}
    except Exception as e:
        return {"signed": True, "valid": False, "reason": str(e)}
    try:
        import revocation
        if revocation.is_revoked(PUB):
            return {"signed": True, "valid": False, "revoked": True, "reason": "signing key revoked"}
    except Exception:
        pass
    return {"signed": True, "valid": True, "content_verified": True}
