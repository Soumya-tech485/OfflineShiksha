import os, sys, json, time, subprocess, urllib.request, urllib.parse, urllib.error
ROOT = os.path.dirname(os.path.abspath(__file__)); B = "http://localhost:8000"
def up():
    try: urllib.request.urlopen(B + "/api/capsules", timeout=3); return True
    except Exception: return False
if not up():
    print("server down - starting via run.sh ...")
    subprocess.run(["bash", os.path.join(ROOT, "run.sh")], check=False)
    for i in range(20):
        if up(): break
        time.sleep(1)
def get(p): return urllib.request.urlopen(B + p, timeout=20)
def jget(p): return json.load(get(p))
def post(p, d):
    return urllib.request.urlopen(urllib.request.Request(B + p, data=urllib.parse.urlencode(d).encode()), timeout=60)
def status(p):
    try: return get(p).status
    except urllib.error.HTTPError as e: return e.code
res = []
def chk(name, fn, optional=False):
    try: ok, det = fn()
    except Exception as e: ok, det = False, str(e)[:70]
    res.append((name, bool(ok), optional))
    print(("PASS  " if ok else ("WARN  " if optional else "FAIL  ")) + name + ("   " + str(det) if det else ""))
caps = jget("/api/capsules"); cid = caps[0]["id"] if caps else "math-g7-fractions"
print("\n=== OFFLINE SHIKSHA : FULL SYSTEM VERIFICATION ===\nCapsules:", [c["id"] for c in caps], "\n")
chk("Teacher dashboard", lambda: (status("/") == 200, ""))
chk("Capsule library", lambda: (len(caps) >= 1, str(len(caps)) + " capsules"))
def signed():
    v = [jget("/api/verify/" + c["id"]) for c in caps]
    return all(x.get("valid") for x in v), str(sum(1 for x in v if x.get("valid"))) + "/" + str(len(v)) + " valid"
chk("Ed25519 signatures", signed)
chk("Student app", lambda: (status("/student") == 200, ""))
def content():
    d = jget("/api/capsules/" + cid + "/content")
    mc = d.get("misconceptions", {})
    return (len(mc) > 0 and all("retest" in m for m in mc.values())), str(len(mc)) + " misconceptions, all with re-test"
chk("Misconception routing + re-test data", content)
def mastery():
    post("/api/submit_result", {"student_code":"VERIFY_BOT","capsule_id":cid,"question_id":"v1",
         "concept_id":jget("/api/capsules/"+cid+"/content")["concepts"][0]["id"],"chosen":0,"correct":1,"misconception_id":""})
    m = jget("/api/performance/VERIFY_BOT")["mastery"]
    return len(m) > 0, "mastery rows: " + str(len(m))
chk("Result sync + BKT mastery", mastery)
chk("Misconception heatmap", lambda: (status("/api/heatmap") == 200, str(len(jget("/api/heatmap"))) + " rows"))
chk("Who-needs-help", lambda: (status("/api/help") == 200, ""))
def gap():
    before = sum(x["count"] for x in jget("/api/gaps"))
    post("/api/ask", {"question":"cricket football hockey tournament","capsule_id":cid,"subject":"mathematics"})
    after = sum(x["count"] for x in jget("/api/gaps"))
    return after > before, "gaps " + str(before) + " -> " + str(after)
chk("Off-syllabus -> content gap logged", gap)
def flag():
    post("/api/flag", {"student_code":"VERIFY_BOT","capsule_id":cid,"item_id":"v1","note":"verification flag"})
    return len(jget("/api/feedback")) > 0, "feedback stored"
chk("Student flag -> teacher", flag)
chk("Review queue PIN-protected", lambda: (status("/api/review/queue") == 403 and status("/api/review/queue?p=1234") == 200, "403 without PIN, 200 with"))
chk("Factory metrics", lambda: (status("/api/review/metrics") == 200, ""))
chk("FTS search", lambda: (len(jget("/api/search?q=fraction")) >= 0 and status("/api/search?q=heat") == 200, ""))
chk("Student mastery map + streak", lambda: ("streak_days" in jget("/api/progress/VERIFY_BOT"), ""))
def export():
    a = status("/api/export_aggregates")
    payload = json.dumps(jget("/api/export_aggregates?pin=1234"))
    return (a == 403 and "STU0" not in payload and "VERIFY_BOT" not in payload), "403 without PIN; no student identifiers in export"
chk("Anonymized export (DPDP)", export)
def sync():
    m = jget("/api/sync/manifest"); h = m["files"][0]["chunks"][0]
    return get("/api/sync/chunk/" + h).status == 200, str(len(m["files"])) + " files, chunk OK"
chk("Mule chunk sync", sync, optional=True)
chk("Delta patch API", lambda: (status("/api/delta/list") == 200, str(len(jget("/api/delta/list"))) + " patches"), optional=True)
def revoke():
    try:
        post("/api/trust/revoke", {"p":"1234"}); bad = jget("/api/verify/" + cid)
    finally:
        post("/api/trust/restore", {"p":"1234"})
    good = jget("/api/verify/" + cid)
    return (not bad.get("valid")) and good.get("valid"), "revoke rejects, restore accepts"
chk("Key revocation round-trip", revoke, optional=True)
chk("PWA service worker", lambda: (status("/sw.js") == 200, ""), optional=True)
chk("Device lab bench", lambda: (status("/api/bench/list") == 200, ""), optional=True)
core = [r for r in res if not r[2]]; opt = [r for r in res if r[2]]
p = sum(1 for _, ok, _ in core if ok)
print("\n--- SCORECARD ---")
print("CORE    : " + str(p) + "/" + str(len(core)) + " passed")
print("OPTIONAL: " + str(sum(1 for _, ok, _ in opt if ok)) + "/" + str(len(opt)) + " passed")
bad = [n for n, ok, o in res if not ok and not o]
print("VERDICT : " + ("READY TO DEMO" if not bad else "FIX NEEDED -> " + ", ".join(bad)))
