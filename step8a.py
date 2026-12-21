import os, sys, socket
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "server"))
import database as db
db.init_db()
conn = db.get_conn()
have = {r[0] for r in conn.execute("SELECT code FROM students").fetchall()}
added = 0
for c, n in [("STU001","Aarav"),("STU002","Diya"),("STU003","Kabir"),("STU004","Meera"),
             ("STU005","Raju"),("STU006","Ananya"),("STU007","Vikas"),("STU008","Pooja")]:
    if c not in have:
        conn.execute("INSERT INTO students(code,name,grade,created) VALUES(?,?,?,datetime('now'))", (c, n, "7")); added += 1
conn.commit(); conn.close()
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("8.8.8.8", 80)); ip = s.getsockname()[0]; s.close()
except Exception:
    ip = socket.gethostbyname(socket.gethostname())
demo = f"""OFFLINE SHIKSHA - 90-SECOND JUDGE DEMO
Hub (this laptop):  http://localhost:8000
Phone (same Wi-Fi): http://{ip}:8000/student   (or https://{ip}:8443/student if HTTPS is on)

1.  Open Teacher Dashboard http://localhost:8000 -> show Misconception Heatmap + Who Needs Help (Diya, Vikas).
2.  Say: "The hub is one laptop. No internet. Everything runs on this room's Wi-Fi."
3.  Open /student as STU011. Switch to Hindi. Read the fractions lesson.
4.  Start Quiz. Deliberately pick 2/5 (the classic add-denominators mistake).
5.  Show the red Teacher Hint (MC-ADD-DEN) + instant re-test. Answer 2/4 -> "Misconception fixed."
6.  Click Flag confusing item -> it appears on the dashboard Feedback card.
7.  Ask AI: "Why do we need LCM?" -> grounded answer citing the capsule.
8.  Ask AI: "Who is the Prime Minister?" -> "I am not sure, please ask your teacher." Point at Content Gaps: it was logged.
9.  Refresh Dashboard: heatmap counts up live; Trust card shows Ed25519 signature VALID.
10. Run scripts/mule_demo.py live: USB bundle installs to a 2nd village hub; flip one byte -> REJECTED (signed-only).
11. Open /export: wrong PIN -> 403; right PIN -> anonymized aggregates only (no names). Say: DPDP-safe by design.
12. Close: "Content spreads village-to-village on signed chunks; the AI cannot hallucinate; the teacher stays in the loop; Tier-0 phones work with zero LLM."
"""
open(os.path.join(ROOT, "docs", "demo_script.txt"), "w", encoding="utf-8").write(demo)
pitch = """# OfflineShiksha - 60-second pitch
Rural Class 6-10 students have no subject teacher and no reliable internet. Cloud AI tutors fail without signal and cost data.
OfflineShiksha is an offline knowledge layer: one teacher laptop becomes the village hub; students learn bilingual capsules on any phone over local Wi-Fi.
Every wrong quiz answer maps to a known misconception, triggers a targeted mini-lesson, then a re-test - so we fix the *reason* a child is wrong, not just mark it wrong.
The AI tutor answers only from teacher-verified capsule text and says "I am not sure" otherwise - it cannot hallucinate.
Content spreads village-to-village on signed, content-addressed chunks over USB or hotspot; tampered bytes are rejected.
Student data never leaves the hub; only anonymized aggregates export, behind a teacher PIN.
Free for families forever; institutions pay per village.
# Why we win
- Not a PDF library: misconception-tagged adaptive tutoring.
- Not cloud AI: grounded, offline, zero API cost.
- Not single-device: a village distribution network with signed updates.
- Teacher in the loop: heatmap + 5-min activities + who-needs-help.
"""
open(os.path.join(ROOT, "docs", "pitch.md"), "w", encoding="utf-8").write(pitch)
slides = """# Slide outline (8)
1. Hook: a village with 0 bars of signal and 0 maths teachers.
2. Problem: no teacher, no internet, wrong language; cloud AI unusable.
3. Solution: offline knowledge layer - hub + capsules + student app.
4. Demo slide: misconception routing + re-test (screenshot).
5. Trust: grounded AI, "not sure", Ed25519 signed capsules.
6. Distribution: mule network, USB seeding, tamper rejection.
7. Evidence: device-lab numbers, pilot gates, metrics.
8. Ask: device lab + teacher reviewers + pilot; free for families.
"""
open(os.path.join(ROOT, "docs", "slides.md"), "w", encoding="utf-8").write(slides)
print("demo students added:", added)
print(demo)
print("wrote docs/demo_script.txt, docs/pitch.md, docs/slides.md")
