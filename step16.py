import os, json, zipfile, subprocess, datetime
R = os.path.dirname(os.path.abspath(__file__)); DO = os.path.join(R, "docs"); SC = os.path.join(R, "scripts")
os.makedirs(DO, exist_ok=True)

MAP = [
 ("§1 Offline knowledge layer; swap the capsule", "Multi-capsule engine; maths + science + health + agriculture on one engine", "/learn"),
 ("§4 Component 1 Capsule Factory", "Authoring tool + automatic checks + staging + review gate + sign-on-publish", "/author, /review"),
 ("§4 Component 2 Student App", "Bilingual web app, installable PWA, and native APK project with bundled capsules", "/student, android_app/"),
 ("§4 Component 3 Hub Mode", "FastAPI teacher hub: content server, sync point, PIN-protected", "run.sh, /"),
 ("§4 Component 4 Sync Layer", "Content-addressed chunks, resumable pull, dedup, signed-only, USB/SD seeding", "/api/sync/*, scripts/mule_*.py"),
 ("§4 Component 5 Teacher Dashboard", "Mastery map, misconception heatmap + 5-min activity, who-needs-help, feedback", "/"),
 ("§5 Device tiers", "Tier 0 = full app with zero LLM; Tier 2 = hub-only Qwen2.5-1.5B; APK bundles Tier 0", "/student, /api/ask"),
 ("§6 Capsule format", "manifest + concepts + lessons + quizzes(tagged) + misconceptions(retest) + Ed25519 signature", "server/capsules_store/"),
 ("§6 Delta patches", "One-lesson fix ships as kilobytes; measured savings shown", "/delta"),
 ("§7 Factory checks + review", "Answer verification, reading level, tag integrity; unreviewed never ships", "step15.py, /review"),
 ("§7 Factory metrics", "Teacher edit rate + approval rate", "/api/review/metrics"),
 ("§8.1.15 Misconception routing + re-test", "Wrong option -> exact mini-lesson -> re-test", "/student"),
 ("§8.1.16 Streaks + mastery map, no leaderboards", "Per-student progress, private", "/me"),
 ("§8.1.17 Search", "SQLite FTS5 keyword search across all capsules", "/learn search box"),
 ("§8.2 Grounded Q&A + 'not sure'", "Retrieval-first; refusal logged as a content gap back to the factory", "/api/ask, Content Gaps card"),
 ("§8.4 Resource rules measured", "Device lab: cold start, fetch, RAM, battery delta per handset", "/bench"),
 ("§9 Misconception engine (BKT)", "Bayesian knowledge tracing mastery, on-hub, private", "server/database.py"),
 ("§10 Hub PIN + dashboard v1", "All four dashboard features, fully offline", "/"),
 ("§11.43 User-triggered sync", "Explicit Sync button + offline queue; never always-on background", "student app Sync"),
 ("§11.46-48 Chunks, signed-only, append-only logs", "Tampered chunk rejected; queue merges without conflicts", "scripts/mule_demo.py"),
 ("§11 Fallbacks USB/SD + mule day", "usb_sim seeding demo; resumable", "scripts/mule_demo.py"),
 ("§12 Privacy + DPDP", "On-hub storage; anonymized concept-level export behind teacher PIN", "/export"),
 ("§12 Signed updates + revocation", "Ed25519 verify; one-click key revocation invalidates every capsule", "/delta"),
 ("§15-16 Gates + pilot metrics", "Benchmarks + auto-filled pilot proposal with real numbers", "/proposal, /bench"),
 ("NOT BUILT (deliberate)", "Voice/ASR + capsule audio (deferred by decision), camera OCR (infeasible on Tier 0), Nearby star (used documented hotspot fallback), LoRA adapters + embeddings (Phase 2-3), Keystore encryption + parental consent (pre-launch legal)", "docs/runbook.html"),
]
rows = "".join("<tr><td><b>" + a + "</b></td><td>" + b + "</td><td><code>" + c + "</code></td></tr>" for a, b, c in MAP)
open(os.path.join(DO, "system_map.html"), "w", encoding="utf-8").write(
 "<html><head><meta charset='utf-8'><title>OfflineShiksha System Map</title><style>body{font-family:system-ui;max-width:900px;margin:auto;padding:24px;line-height:1.5}h1{color:#2563eb}table{width:100%;border-collapse:collapse;font-size:13px}td{padding:8px;border-bottom:1px solid #e2e8f0;vertical-align:top}code{background:#eef2ff;padding:1px 6px;border-radius:6px}@media print{button{display:none}}</style></head><body><button onclick='window.print()' style='padding:10px 16px;border:none;border-radius:8px;background:#2563eb;color:#fff;font-weight:600'>Print</button><h1>OfflineShiksha — Sutra coverage map</h1><table><tr><th style='text-align:left'>Sutra doc</th><th style='text-align:left'>What we built</th><th style='text-align:left'>See it</th></tr>" + rows + "</table></body></html>")
open(os.path.join(DO, "system_map.md"), "w", encoding="utf-8").write(
 "# OfflineShiksha - Sutra coverage map\n" + "".join("\n- **" + a + "** -> " + b + "  _see: " + c + "_" for a, b, c in MAP) + "\n")
print("wrote docs/system_map.md / system_map.html")

PITCH30 = ("Every year, millions of rural Indian children study with no subject teacher and no internet. "
 "OfflineShiksha turns one teacher's laptop into a village knowledge hub. Students learn bilingual lessons on any "
 "budget phone over local Wi-Fi - no internet, no cloud, no data cost. When a child answers wrong, the system knows why: "
 "every wrong option is tagged with a misconception, so it teaches the exact fix and re-tests. A grounded AI answers only "
 "from teacher-verified content and says 'I am not sure' otherwise. Content spreads village-to-village on signed chunks; "
 "a one-line fix ships as kilobytes. Free for families forever; institutions pay per village.")
PITCH60 = PITCH30 + (" Today it runs as a signed, reviewed capsule library across maths, science, health and agriculture, "
 "with a teacher dashboard that shows a misconception heatmap and who needs help, a device lab that proves it runs on 7000-rupee "
 "phones, and a distribution network that rejects tampered content and revokes a compromised key instantly. Our moat is not the "
 "model - it is the teacher-verified library, the misconception-tagged format, and the village network. We are asking for a device "
 "lab, teacher reviewers, and one 8-week village pilot.")
open(os.path.join(DO, "elevator_pitch.md"), "w", encoding="utf-8").write(
 "# 30-second pitch\n" + PITCH30 + "\n\n# 60-second pitch\n" + PITCH60 + "\n")
print("wrote docs/elevator_pitch.md")

open(os.path.join(SC, "make_bundle.py"), "w", encoding="utf-8").write('''import os, zipfile, subprocess, datetime
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {"venv","android-sdk",".tools","__pycache__",".git","node_modules","build",".gradle","delta_demo","usb_sim","village2_store","village3_store"}
EXT_SKIP = (".pyc",".log",".db")
out = os.path.join(R, "dist", "submission_bundle.zip"); os.makedirs(os.path.join(R,"dist"), exist_ok=True)
try: rev = subprocess.run(["git","rev-parse","--short","HEAD"],cwd=R,capture_output=True,text=True).stdout.strip() or "no-git"
except Exception: rev = "no-git"
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for root, dirs, files in os.walk(R):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in files:
            if f.endswith(EXT_SKIP): continue
            p = os.path.join(root, f); rel = os.path.relpath(p, R)
            if os.path.getsize(p) > 40_000_000: continue
            z.write(p, rel); n += 1
    z.writestr("BUNDLE_MANIFEST.txt", "OfflineShiksha submission bundle\\ngit: " + rev + "\\ndate: " + datetime.date.today().isoformat() + "\\nfiles: " + str(n) + "\\n")
print("bundle:", out, "| files:", n, "| size MB:", round(os.path.getsize(out)/1e6, 2))
''')
subprocess.run(["python3", os.path.join(SC, "make_bundle.py")], check=True)
print("STEP16 COMPLETE")
