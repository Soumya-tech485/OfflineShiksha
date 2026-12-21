import sys, os, json, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import mule
BASE = "http://localhost:8000"; bdir = os.path.join(ROOT, "usb_sim")
os.makedirs(os.path.join(bdir, "chunks"), exist_ok=True)
man = json.load(urllib.request.urlopen(BASE + "/api/sync/manifest", timeout=10))
json.dump(man, open(os.path.join(bdir,"bundle_manifest.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
for src, dst in [("/api/sync/manifest.sig","bundle_manifest.json.sig"), ("/api/sync/pubkey","trusted_pubkey.pem")]:
    open(os.path.join(bdir,dst),"wb").write(urllib.request.urlopen(BASE+src, timeout=10).read())
pulled = 0
for f in man["files"]:
    for h in f["chunks"]:
        cp = os.path.join(bdir,"chunks",h)
        if os.path.isfile(cp) and mule.sha(open(cp,"rb").read()) == h: continue  # resume/dedup
        open(cp,"wb").write(urllib.request.urlopen(BASE+"/api/sync/chunk/"+h, timeout=20).read()); pulled += 1
print("pulled", pulled, "new chunk(s); skipped existing (resumable)")
ok, msg = mule.unpack(bdir, os.path.join(ROOT, "village2_store"))
print(("INSTALL OK: " if ok else "INSTALL REJECTED: ") + msg)
