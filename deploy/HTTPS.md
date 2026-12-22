# HTTPS deployment (cloud or LAN)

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
