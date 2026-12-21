import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import mule
bdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "usb_sim")
target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "village2_store")
ok, msg = mule.unpack(bdir, target)
print(("INSTALL OK: " if ok else "INSTALL REJECTED: ") + msg)
sys.exit(0 if ok else 1)
