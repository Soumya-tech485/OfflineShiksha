import os, zipfile, subprocess, datetime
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
    z.writestr("BUNDLE_MANIFEST.txt", "OfflineShiksha submission bundle\ngit: " + rev + "\ndate: " + datetime.date.today().isoformat() + "\nfiles: " + str(n) + "\n")
print("bundle:", out, "| files:", n, "| size MB:", round(os.path.getsize(out)/1e6, 2))
