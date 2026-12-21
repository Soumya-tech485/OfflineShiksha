import os, subprocess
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
    conn.commit(); conn.close()

def log_gap(q, cid):
    conn = db.get_conn(); conn.execute("INSERT INTO gaps(question,capsule_id,ts) VALUES(?,?,?)", (q, cid, datetime.now().isoformat())); conn.commit(); conn.close()

def get_gaps():
    conn = db.get_conn(); r = conn.execute("SELECT question, COUNT(*) c FROM gaps GROUP BY question ORDER BY c DESC LIMIT 10").fetchall(); conn.close(); return r

def add_feedback(sc, cid, item, note):
    conn = db.get_conn(); conn.execute("INSERT INTO feedback(student_code,capsule_id,item_id,note,ts) VALUES(?,?,?,?,?)", (sc, cid, item, note, datetime.now().isoformat())); conn.commit(); conn.close()

def get_feedback():
    conn = db.get_conn(); r = conn.execute("SELECT student_code,item_id,note FROM feedback ORDER BY id DESC LIMIT 20").fetchall(); conn.close(); return r

def verify_capsule(cid):
    cdir = os.path.join(BASE, "capsules_store", cid)
    mp, sp = os.path.join(cdir, "manifest.json"), os.path.join(cdir, "signature.sig")
    if not (os.path.isfile(mp) and os.path.isfile(sp) and os.path.isfile(PUB)):
        return {"signed": False, "valid": False}
    r = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", PUB,
                        "-rawin", "-in", mp, "-sigfile", sp], capture_output=True)
    ok = r.returncode == 0
    try:
        import revocation
        if ok and revocation.is_revoked(PUB): return {"signed": True, "valid": False, "revoked": True}
    except Exception: pass
    return {"signed": True, "valid": ok}
