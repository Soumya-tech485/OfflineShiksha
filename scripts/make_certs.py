import os, subprocess, socket
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, "certs"); os.makedirs(D, exist_ok=True)
try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("8.8.8.8", 80)); ip = s.getsockname()[0]; s.close()
except Exception:
    ip = socket.gethostbyname(socket.gethostname())
ca_key, ca_crt = os.path.join(D, "ca.key"), os.path.join(D, "ca.crt")
srv_key, srv_crt = os.path.join(D, "server.key"), os.path.join(D, "server.crt")
if not os.path.isfile(ca_crt):
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", ca_key, "-out", ca_crt,
                    "-days", "3650", "-subj", "/CN=OfflineShiksha Local CA"], check=True)
if not os.path.isfile(srv_crt):
    csr = os.path.join(D, "server.csr"); ext = os.path.join(D, "san.ext")
    subprocess.run(["openssl", "req", "-newkey", "rsa:2048", "-nodes", "-keyout", srv_key, "-out", csr,
                    "-subj", "/CN=offlineshiksha.local"], check=True)
    open(ext, "w").write("subjectAltName=DNS:offlineshiksha.local,DNS:localhost,IP:" + ip + ",IP:127.0.0.1\n")
    subprocess.run(["openssl", "x509", "-req", "-in", csr, "-CA", ca_crt, "-CAkey", ca_key, "-CAcreateserial",
                    "-out", srv_crt, "-days", "825", "-extfile", ext], check=True)
print("HUB_IP=" + ip)
print("CA to install on phones: " + ca_crt)
