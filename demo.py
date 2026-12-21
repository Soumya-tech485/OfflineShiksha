import os, sys, json, socket, subprocess, urllib.request, urllib.parse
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
        print("\n--- running " + s + " ---")
        subprocess.run([sys.executable, p], check=False)
try:
    sk = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); sk.connect(("8.8.8.8", 80)); ip = sk.getsockname()[0]; sk.close()
except Exception:
    ip = socket.gethostbyname(socket.gethostname())
print("\n================ LIVE DEMO URLS ================")
print("Teacher dashboard : http://localhost:8000")
print("Capsule library   : http://localhost:8000/learn")
print("Teacher review    : http://localhost:8000/review   (PIN 1234)")
print("Student progress  : http://localhost:8000/me")
print("Delta + key trust : http://localhost:8000/delta")
print("Anonymized export : http://localhost:8000/export   (PIN 1234)")
print("PHONE (same Wi-Fi): http://" + ip + ":8000/student")
print("\n90-second script:")
print(" 1 Dashboard: heatmap + who-needs-help. Say: one laptop, zero internet.")
print(" 2 /learn -> open a capsule on the phone, switch to Hindi.")
print(" 3 Pick the tagged wrong answer -> red misconception hint -> re-test -> fixed.")
print(" 4 Flag the item -> appears on dashboard.")
print(" 5 Ask AI something off-syllabus -> 'I am not sure' -> Content Gaps card.")
print(" 6 /review -> Publish blocked until every item approved -> approve -> publish + sign.")
print(" 7 /delta -> a one-sentence fix ships as kilobytes, not megabytes.")
print(" 8 /export -> wrong PIN 403, right PIN anonymized aggregates only.")
print(" 9 Close: signed capsules + misconception format + village distribution = the moat.")
