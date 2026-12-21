import os, subprocess
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = os.path.join(BASE, "factory", "signing_key.pem")
PUB = os.path.join(BASE, "server", "trusted_pubkey.pem")
CAP = os.path.join(BASE, "server", "capsules_store", "math-g7-fractions")
os.makedirs(os.path.dirname(KEY), exist_ok=True)
if not os.path.isfile(KEY):
    subprocess.run(["openssl", "genpkey", "-algorithm", "ED25519", "-out", KEY], check=True)
subprocess.run(["openssl", "pkey", "-in", KEY, "-pubout", "-out", PUB], check=True)
subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", KEY, "-rawin",
                "-in", os.path.join(CAP, "manifest.json"),
                "-out", os.path.join(CAP, "signature.sig")], check=True)
print("capsule signed (Ed25519 via OpenSSL)")
