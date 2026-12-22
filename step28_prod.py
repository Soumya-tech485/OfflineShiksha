import os
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server")
DE = os.path.join(R, "deploy"); TA = os.path.join(R, "teacher-app", "public")

open(os.path.join(S, "backup_extra.py"), "w", encoding="utf-8").write('''import os, sqlite3, shutil, tempfile
from fastapi import Form, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "data", "sarthi.db")
def _pin():
    p = os.path.join(BASE, "hub_pin.txt")
    if not os.path.isfile(p): open(p, "w").write("1234")
    return open(p).read().strip()
def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    async def backup(p: str = ""):
        if p != _pin(): raise HTTPException(403, "wrong PIN")
        tmp = tempfile.mktemp(suffix=".db")
        a = sqlite3.connect(DB); b = sqlite3.connect(tmp); a.backup(b); b.close(); a.close()
        return FileResponse(tmp, filename="offlineshiksha-backup.db", media_type="application/octet-stream")
    async def restore(p: str = Form(""), file: UploadFile = File(...)):
        if p != _pin(): raise HTTPException(403, "wrong PIN")
        tmp = tempfile.mktemp(suffix=".db")
        with open(tmp, "wb") as f: shutil.copyfileobj(file.file, f)
        try:
            c = sqlite3.connect(tmp); c.execute("SELECT COUNT(*) FROM students"); c.close()
        except Exception:
            os.remove(tmp); raise HTTPException(400, "not a valid OfflineShiksha backup")
        shutil.copy2(DB, DB + ".bak")
        a = sqlite3.connect(tmp); b = sqlite3.connect(DB); a.backup(b); b.close(); a.close()
        os.remove(tmp)
        return {"status": "restored"}
    for path, fn, meth in [("/api/backup", backup, ["GET"]), ("/api/restore", restore, ["POST"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
''')
mp = os.path.join(S, "main.py"); src = open(mp, encoding="utf-8").read()
if "# OFFLINE_STEP28_V1" not in src:
    open(mp, "a", encoding="utf-8").write("\n# OFFLINE_STEP28_V1\nimport backup_extra as _bk\n_bk.setup(app)\n")
    print("main.py: backup/restore routes added")

idx = os.path.join(TA, "index.html"); h = open(idx, encoding="utf-8").read()
if "doBackup" not in h:
    h = h.replace('<button class="btn" onclick="exportData()">Generate export</button>',
      '<button class="btn" onclick="exportData()">Generate export</button>'
      '<button class="btn ghost" onclick="doBackup()">Download hub backup</button>'
      '<label style="margin-top:10px">Restore from backup file</label><input type="file" id="rst-file">'
      '<button class="btn warn" onclick="doRestore()">Restore hub</button>'
      '<p id="bk-out" style="margin-top:10px;font-weight:800;color:var(--ok)"></p>')
    h = h.replace("</script>", '''function doBackup(){location.href=HUB+'/api/backup?p='+encodeURIComponent(document.getElementById('pin').value);}
async function doRestore(){var f=document.getElementById('rst-file').files[0];if(!f){alert('Choose a backup file first');return;}
 var fd=new FormData();fd.append('p',document.getElementById('pin').value);fd.append('file',f);
 var r=await fetch(HUB+'/api/restore',{method:'POST',body:fd});
 document.getElementById('bk-out').textContent=r.ok?'Restored. Reload the app to see data.':'Restore failed (wrong PIN or bad file)';load();}
</script>''', 1)
    open(idx, "w", encoding="utf-8").write(h); print("teacher-app: backup/restore buttons added")

open(os.path.join(DE, "nginx.conf"), "w").write('''# OfflineShiksha hub behind nginx + TLS. Replace hub.example.org with your domain.
server {
    listen 443 ssl;
    server_name hub.example.org;
    ssl_certificate     /etc/letsencrypt/live/hub.example.org/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/hub.example.org/privkey.pem;
    client_max_body_size 50m;
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto https;
        proxy_read_timeout 300s;
    }
}
server {
    listen 80;
    server_name hub.example.org;
    return 301 https://$host$request_uri;
}
''')
open(os.path.join(DE, "HTTPS.md"), "w", encoding="utf-8").write('''# HTTPS deployment (cloud or LAN)

## Why
PWA install prompts and camera/mic features require HTTPS outside localhost.
Village LANs can use the bundled self-signed certs; internet-facing hubs use Let's Encrypt.

## A. Cloud hub (recommended for NGOs with a server)
1. Provision an Ubuntu VPS and point a domain (e.g. hub.example.org) at it.
2. Copy this repo to /opt/offlineshiksha and run ./deploy/install_server.sh
3. Install the service: sudo cp deploy/offlineshiksha.service /etc/systemd/system/ && sudo systemctl enable --now offlineshiksha
4. Install nginx + certbot: sudo apt install -y nginx certbot python3-certbot-nginx
5. Copy deploy/nginx.conf to /etc/nginx/sites-available/offlineshiksha (edit the domain), symlink into sites-enabled, sudo nginx -t && sudo systemctl reload nginx
6. sudo certbot --nginx -d hub.example.org
7. Teacher and student apps now use https://hub.example.org (port 443, no :8000).

## B. Village LAN without internet domain
1. python3 scripts/make_certs.py
2. Start the TLS hub: cd server && python3 -m uvicorn main:app --host 0.0.0.0 --port 8443 --ssl-keyfile ../certs/server.key --ssl-certfile ../certs/server.crt
3. Install certs/ca.crt on each phone once (Settings > Security > Install certificate).
4. Apps then open https://<HUB_IP>:8443/... and PWAs install + cache offline.

## Backups
Teacher app > Export tab > Download hub backup. Store the .db file on a USB stick weekly. Restore from the same tab after replacing hardware.
''')
print("STEP28 COMPLETE")
