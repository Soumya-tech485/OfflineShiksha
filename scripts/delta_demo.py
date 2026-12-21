import os, sys, json, shutil, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import delta
cid = "math-g7-fractions"
src = os.path.join(delta.STORE, cid)
work = os.path.join(ROOT, "delta_demo", "source"); vill = os.path.join(ROOT, "delta_demo", "village")
for d in (work, vill):
    if os.path.isdir(d): shutil.rmtree(d)
    os.makedirs(d, exist_ok=True); shutil.copytree(src, os.path.join(d, cid))
bf = os.path.join(delta.DELTA, cid + ".base.json")
if os.path.isfile(bf): os.remove(bf)
delta.baseline(cid, work)
cp = os.path.join(work, cid, "content.json"); c = json.load(open(cp, encoding="utf-8"))
c["lessons"][0]["text_en"] += " Remember: the bottom number never tells how many you ate."
c["lessons"][0]["text_hi"] += " याद रखें: नीचे की संख्या यह नहीं बताती कि आपने कितने खाए।"
json.dump(c, open(cp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
mp = os.path.join(work, cid, "manifest.json"); m = json.load(open(mp, encoding="utf-8"))
m["version"] = "1.0.1"; json.dump(m, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
if os.path.isfile(delta.KEY):
    subprocess.run(["openssl","pkeyutl","-sign","-inkey",delta.KEY,"-rawin","-in",mp,
                    "-out",os.path.join(work, cid, "signature.sig")], check=True)
info = delta.make_patch(cid, work)
print("full capsule :", info["full_bytes"], "bytes")
print("delta patch  :", info["patch_bytes"], "bytes in", info["new_chunks"], "chunk(s)")
print("SAVED        :", str(info["savings_pct"]) + "%")
ok, msg = delta.apply_patch(info["path"], vill)
print("apply to village:", "OK" if ok else "FAIL", "-", msg)
a = open(os.path.join(work, cid, "content.json"), "rb").read()
b = open(os.path.join(vill, cid, "content.json"), "rb").read()
print("village content identical to source:", a == b)
