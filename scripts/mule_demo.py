import sys, os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import mule
mule.build_bundle()
usb = os.path.join(ROOT, "usb_sim"); v2 = os.path.join(ROOT, "village2_store")
shutil.copytree(mule.BUNDLE, usb, dirs_exist_ok=True)
ok, msg = mule.unpack(usb, v2); print("1) USB/SD install:", "OK" if ok else "FAIL", "-", msg)
first = sorted(os.listdir(os.path.join(usb,"chunks")))[0]
p = os.path.join(usb,"chunks",first); b = bytearray(open(p,"rb").read()); b[0] ^= 0xFF; open(p,"wb").write(bytes(b))
ok2, msg2 = mule.unpack(usb, v2); print("2) Tamper test:", "REJECTED (good)" if not ok2 else "ACCEPTED (BAD!)", "-", msg2)
shutil.copytree(mule.BUNDLE, usb, dirs_exist_ok=True)
ok3, msg3 = mule.unpack(usb, v2); print("3) Healed re-seed:", "OK" if ok3 else "FAIL", "-", msg3)
