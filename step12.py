import os, sys
R = os.path.dirname(os.path.abspath(__file__)); SC = os.path.join(R, "scripts"); DO = os.path.join(R, "docs")
for d in (SC, DO): os.makedirs(d, exist_ok=True)

open(os.path.join(R, "verify_all.py"), "w", encoding="utf-8").write('''import os, sys, json, time, subprocess, urllib.request, urllib.parse, urllib.error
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
print("\\n=== OFFLINE SHIKSHA : FULL SYSTEM VERIFICATION ===\\nCapsules:", [c["id"] for c in caps], "\\n")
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
print("\\n--- SCORECARD ---")
print("CORE    : " + str(p) + "/" + str(len(core)) + " passed")
print("OPTIONAL: " + str(sum(1 for _, ok, _ in opt if ok)) + "/" + str(len(opt)) + " passed")
bad = [n for n, ok, o in res if not ok and not o]
print("VERDICT : " + ("READY TO DEMO" if not bad else "FIX NEEDED -> " + ", ".join(bad)))
''')

open(os.path.join(R, "demo.py"), "w", encoding="utf-8").write('''import os, sys, json, socket, subprocess, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.abspath(__file__)); B = "http://localhost:8000"
def up():
    try: urllib.request.urlopen(B + "/api/capsules", timeout=3); return True
    except Exception: return False
if not up(): subprocess.run(["bash", os.path.join(ROOT, "run.sh")], check=False)
def post(p, d): urllib.request.urlopen(urllib.request.Request(B + p, data=urllib.parse.urlencode(d).encode()), timeout=30)
caps = json.load(urllib.request.urlopen(B + "/api/capsules")); cid = caps[0]["id"]
content = json.load(urllib.request.urlopen(B + "/api/capsules/" + cid + "/content"))
q = content["quizzes"][0]; con = q["concept_id"]
wrong = next((i for i, o in enumerate(q["options"]) if o.get("misconception_id")), None)
DEMO = [("STU001","Aarav"),("STU002","Diya"),("STU003","Kabir"),("STU004","Meera"),
        ("STU005","Raju"),("STU006","Ananya"),("STU007","Vikas"),("STU008","Pooja")]
for c, n in DEMO:
    post("/api/register", {"code": c, "name": n, "grade": "7"})
for c, n in DEMO[:4]:
    for k in range(3):
        post("/api/submit_result", {"student_code":c,"capsule_id":cid,"question_id":q["id"],"concept_id":con,
             "chosen":wrong if wrong is not None else 0,"correct":0,"misconception_id":q["options"][wrong]["misconception_id"] if wrong is not None else ""})
for s in ["scripts/mule_demo.py", "scripts/delta_demo.py"]:
    p = os.path.join(ROOT, s)
    if os.path.isfile(p):
        print("\\n--- running " + s + " ---")
        subprocess.run([sys.executable, p], check=False)
try:
    sk = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); sk.connect(("8.8.8.8", 80)); ip = sk.getsockname()[0]; sk.close()
except Exception:
    ip = socket.gethostbyname(socket.gethostname())
print("\\n================ LIVE DEMO URLS ================")
print("Teacher dashboard : http://localhost:8000")
print("Capsule library   : http://localhost:8000/learn")
print("Teacher review    : http://localhost:8000/review   (PIN 1234)")
print("Student progress  : http://localhost:8000/me")
print("Delta + key trust : http://localhost:8000/delta")
print("Anonymized export : http://localhost:8000/export   (PIN 1234)")
print("PHONE (same Wi-Fi): http://" + ip + ":8000/student")
print("\\n90-second script:")
print(" 1 Dashboard: heatmap + who-needs-help. Say: one laptop, zero internet.")
print(" 2 /learn -> open a capsule on the phone, switch to Hindi.")
print(" 3 Pick the tagged wrong answer -> red misconception hint -> re-test -> fixed.")
print(" 4 Flag the item -> appears on dashboard.")
print(" 5 Ask AI something off-syllabus -> 'I am not sure' -> Content Gaps card.")
print(" 6 /review -> Publish blocked until every item approved -> approve -> publish + sign.")
print(" 7 /delta -> a one-sentence fix ships as kilobytes, not megabytes.")
print(" 8 /export -> wrong PIN 403, right PIN anonymized aggregates only.")
print(" 9 Close: signed capsules + misconception format + village distribution = the moat.")
''')

open(os.path.join(SC, "make_submission.py"), "w", encoding="utf-8").write('''import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "server"))
import database as db
ST = os.path.join(ROOT, "server", "capsules_store")
caps = [d for d in sorted(os.listdir(ST)) if os.path.isfile(os.path.join(ST, d, "manifest.json"))] if os.path.isdir(ST) else []
size = 0
for c in caps:
    for f in os.listdir(os.path.join(ST, c)):
        p = os.path.join(ST, c, f)
        if os.path.isfile(p): size += os.path.getsize(p)
c = db.get_conn()
n_stu = c.execute("SELECT COUNT(*) FROM students").fetchone()[0]
n_res = c.execute("SELECT COUNT(*) FROM results").fetchone()[0]
mc = c.execute("SELECT misconception_id, COUNT(*) FROM results WHERE misconception_id!='' GROUP BY misconception_id ORDER BY 2 DESC").fetchall()
try: gaps = c.execute("SELECT COUNT(*) FROM gaps").fetchone()[0]
except Exception: gaps = 0
try: bench = c.execute("SELECT COUNT(*) FROM bench").fetchone()[0]
except Exception: bench = 0
c.close()
sav = 0; pb = 0; fb = 0
pd = os.path.join(ROOT, "server", "deltas", "patches")
if os.path.isdir(pd):
    for n in os.listdir(pd):
        f = os.path.join(pd, n, "patch.json")
        if os.path.isfile(f):
            j = json.load(open(f)); pb += j.get("patch_bytes", 0); fb += j.get("full_bytes", 0)
if fb: sav = round(100 * (1 - pb / fb), 1)
L = []
A = L.append
A("# OfflineShiksha - Offline Learning Network for Rural India")
A("## One-line")
A("A village-scale offline learning network: one teacher laptop becomes the hub, students learn bilingual, misconception-aware capsules on any budget phone over local Wi-Fi, and content spreads on signed chunks without internet.")
A("## Problem")
A("Rural Class 6-10 students have no subject teacher for every topic and no reliable connectivity. Cloud AI tutors need internet and cost data. Existing offline platforms are libraries, not tutors - they show content but do not diagnose why a child is wrong.")
A("## Solution")
A("- Teacher Hub: one laptop serves lessons, practice, results and a dashboard over a local hotspot. No internet.")
A("- Learning Capsules: bilingual (English + Hindi), teacher-verified, Ed25519 signed, versioned.")
A("- Misconception routing: every wrong option carries a misconception id, triggering a targeted mini-lesson and a re-test.")
A("- Grounded AI tutor: answers only from verified capsule text, says 'I am not sure' otherwise, and logs every gap back to the content factory.")
A("- Teacher review gate: unreviewed content cannot be published. Publish signs the capsule.")
A("- Distribution: content-addressed chunks, USB/SD seeding, resumable sync, tampered chunks rejected, delta patches ship kilobytes.")
A("- Privacy: student data stays on the hub; only anonymized concept-level aggregates export, behind a teacher PIN.")
A("## Technical approach")
A("Python FastAPI hub, SQLite with FTS5 search, Bayesian Knowledge Tracing for mastery, OpenSSL Ed25519 signing, content-addressed chunk store, mobile web student app with offline queue and append-only progress logs, optional grounded LLM (Qwen2.5-1.5B, 4-bit) on the hub only.")
A("## Novelty")
A("- Misconception-tagged capsule format with a re-test loop, not just quiz scoring.")
A("- A review-and-sign pipeline: trust is enforced by software, not policy.")
A("- Village distribution with delta patches and key revocation, designed for weeks without signal.")
A("- Tier-0 design: fully useful with zero LLM on the weakest phone; AI is an upgrade, never a dependency.")
A("## Measured evidence from this build")
A("- Capsules built and signed: " + str(len(caps)) + (" (" + ", ".join(caps) + ")" if caps else ""))
A("- Library size on disk: " + str(round(size/1024, 1)) + " KB")
A("- Students enrolled: " + str(n_stu) + " | Answer events recorded: " + str(n_res))
A("- Distinct misconceptions detected: " + str(len(mc)) + (" | top: " + ", ".join(m + " (" + str(n) + ")" for m, n in mc[:3]) if mc else ""))
A("- Content gaps auto-logged from 'not sure': " + str(gaps))
A("- Delta patch saving measured: " + (str(sav) + "% fewer bytes than shipping the full capsule" if fb else "run scripts/delta_demo.py to measure"))
A("- Device-lab benchmark runs: " + str(bench))
A("## Feasibility")
A("Runs on hardware a village already has: one laptop and ₹6-10k Android phones. No cloud bill at runtime. No always-on background sync, so Android battery killers do not break it. Every capability degrades gracefully offline.")
A("## Impact")
A("Free for students and families. Institutions (state education departments, NGOs, CSR) license per village or district. Same engine serves health, agriculture and scheme literacy by swapping the capsule.")
A("## Pilot plan and gates")
A("2-3 villages, 150-300 students, 8 weeks, comparison group, pre/mid/post tests. Gates: cold start under 3 s on budget phones; 30 students using it unaided for 2 weeks; a new capsule reaching 20 phones without internet in under a day; hallucination rate below threshold on a teacher-graded set.")
A("## Risks and mitigations")
A("Language quality -> teacher review and pre-generated content. Weak phones -> Tier 0 has no LLM. Tampered content -> signed manifests, chunk hashes, key revocation. Children's data -> on-hub storage, anonymized aggregates, parental consent before launch (DPDP Act 2023).")
md = "\\n".join(L) + "\\n"
open(os.path.join(ROOT, "docs", "submission.md"), "w", encoding="utf-8").write(md)
out = []
for ln in L:
    if ln.startswith("## "): out.append("<h2>" + ln[3:] + "</h2>")
    elif ln.startswith("# "): out.append("<h1>" + ln[2:] + "</h1>")
    elif ln.startswith("- "): out.append("<li>" + ln[2:] + "</li>")
    else: out.append("<p>" + ln + "</p>")
html = "<html><head><meta charset='utf-8'><title>OfflineShiksha Submission</title><style>body{font-family:system-ui;max-width:820px;margin:auto;padding:26px;line-height:1.65;color:#0f172a}h1{color:#2563eb}h2{margin-top:22px;border-bottom:2px solid #e2e8f0;padding-bottom:6px}li{margin-left:18px}@media print{button{display:none}}</style></head><body><button onclick='window.print()' style='padding:10px 16px;border:none;border-radius:8px;background:#2563eb;color:#fff;font-weight:600;cursor:pointer'>Print / Save PDF</button>" + "".join(out) + "</body></html>"
open(os.path.join(ROOT, "docs", "submission.html"), "w", encoding="utf-8").write(html)
print("wrote docs/submission.md and docs/submission.html")
print("capsules:", len(caps), "| students:", n_stu, "| answer events:", n_res, "| delta saving:", str(sav) + "%")
''')
print("STEP12 COMPLETE")
