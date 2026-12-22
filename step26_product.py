import os
R = os.path.dirname(os.path.abspath(__file__))
DE = os.path.join(R, "deploy"); DO = os.path.join(R, "docs")
for d in (DE, DO): os.makedirs(d, exist_ok=True)

open(os.path.join(DE, "Dockerfile"), "w").write('''FROM python:3.11-slim
WORKDIR /app
COPY server/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY server/ /app/server/
COPY factory/ /app/factory/
COPY teacher-app/ /app/teacher-app/
EXPOSE 8000
CMD ["python","-m","uvicorn","main:app","--host","0.0.0.0","--port","8000","--app-dir","server"]
''')
open(os.path.join(DE, "offlineshiksha.service"), "w").write('''[Unit]
Description=OfflineShiksha Hub
After=network.target
[Service]
WorkingDirectory=/opt/offlineshiksha/server
ExecStart=/opt/offlineshiksha/venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always
User=offlineshiksha
[Install]
WantedBy=multi-user.target
''')
open(os.path.join(DE, "install_server.sh"), "w").write('''#!/bin/bash
set -e
cd "$(dirname "$0")/.."
python3 -m venv venv 2>/dev/null || true
./venv/bin/pip install -q -r requirements.txt
echo ""
echo "Server ready. Start it with:  ./run.sh"
echo "Or install as a Linux service (needs sudo):"
echo "  sudo cp deploy/offlineshiksha.service /etc/systemd/system/"
echo "  sudo systemctl enable --now offlineshiksha"
''')
os.chmod(os.path.join(DE, "install_server.sh"), 0o755)

open(os.path.join(R, "product.sh"), "w").write('''#!/bin/bash
cd "$(dirname "$0")"
case "$1" in
  server) ./run.sh ;;
  ip) hostname -I | awk '{print $1}' ;;
  urls) IP=$(hostname -I | awk '{print $1}')
        echo "Teacher dashboard : http://$IP:8000/"
        echo "Teacher mobile app: http://$IP:8000/teacher-app/"
        echo "Student app (web) : http://$IP:8000/student"
        echo "Library + search  : http://$IP:8000/learn" ;;
  bundle) python3 scripts/make_bundle.py ;;
  *) echo "usage: ./product.sh [server|ip|urls|bundle]" ;;
esac
''')
os.chmod(os.path.join(R, "product.sh"), 0o755)

open(os.path.join(R, "README.md"), "w", encoding="utf-8").write('''# OfflineShiksha — offline learning network for rural India

One teacher device becomes a village hub. Students learn bilingual
(English + Hindi), misconception-aware capsules on any budget phone over
local Wi-Fi. No internet, no cloud, no data cost.

## Components

| Folder | What it is | Who installs it |
|---|---|---|
| `server/` | Hub: FastAPI backend, capsule library, SQLite, grounded AI, dashboard | Teacher / NGO (laptop, Pi, or cloud) |
| `teacher-app/` | Mobile teacher app (installable PWA): dashboard, broadcast, review, export | Teacher (phone) |
| `student-app/` | Native Android student app (Tier 0 offline + Tier 1 on-device AI path) | Student (phone) |
| `server/templates/student.html` | Student web app / PWA (Tier 0, zero install) | Student (any browser) |
| `deploy/` | Dockerfile, systemd unit, one-click server installer | Ops / NGO |
| `docs/` | Install guides, system map, runbook, judge Q&A | Everyone |

## Quick start (3 commands)

    ./deploy/install_server.sh     # once: creates venv + installs deps
    ./product.sh server            # starts the hub
    ./product.sh urls              # prints every app URL for this machine

## Install paths

- **Server**: `docs/INSTALL_SERVER.md` (laptop, Docker, or systemd service)
- **Teacher app**: `docs/INSTALL_TEACHER.md` (one-tap PWA install on phone)
- **Student app**: `docs/INSTALL_STUDENT.md` (PWA or APK, offline-first)

## Trust and privacy

Every capsule is Ed25519-signed; tampered content is rejected. Unreviewed
content cannot publish. Student data never leaves the hub; exports are
PIN-protected anonymized aggregates only (DPDP-safe by architecture).

## How the APK is built

`.github/workflows/build-apk.yml` builds `student-app/` on GitHub runners
and publishes `OfflineShiksha.apk` to Releases on every `v*` tag.
''')

for name, body in [
 ("INSTALL_SERVER.md", "# Install the hub server\n\n## Laptop (fastest)\n1. `./deploy/install_server.sh`\n2. `./product.sh server`\n3. `./product.sh urls` and share the student/teacher links.\n\n## Docker\n    docker build -t offlineshiksha -f deploy/Dockerfile .\n    docker run -p 8000:8000 -v $(pwd)/server/data:/app/server/data offlineshiksha\n\n## Linux service (always-on)\n    sudo cp deploy/offlineshiksha.service /etc/systemd/system/\n    sudo systemctl enable --now offlineshiksha\n\nChange the teacher PIN in `server/hub_pin.txt`.\n"),
 ("INSTALL_TEACHER.md", "# Install the teacher mobile app\n1. Start the hub and get its IP: `./product.sh urls`\n2. On the teacher phone (same Wi-Fi), open Chrome to `http://<IP>:8000/teacher-app/`\n3. Chrome menu -> Add to Home screen.\n4. Open the icon, enter hub URL + PIN (default 1234).\n\nTabs: Dashboard (heatmap, who-needs-help) / Broadcast (send assignment to a class) / Requests (student content demands) / Export (anonymized aggregates).\n"),
 ("INSTALL_STUDENT.md", "# Install the student app\n\n## Option A - Web app (zero install, recommended first)\n1. On the phone, open `http://<IP>:8000/student`\n2. Chrome menu -> Add to Home screen\n3. Inside: tap Save lessons for offline. Airplane mode then works.\n\n## Option B - Native APK (fully offline from first launch)\n1. Download OfflineShiksha.apk from the GitHub Releases page.\n2. Tap to install (allow unknown sources).\n3. Open app -> Teacher hub card -> enter `http://<IP>:8000` -> Save -> Sync.\n\nStudents see only their class syllabus; teacher controls are PIN-gated separately.\n")] :
    open(os.path.join(DO, name), "w", encoding="utf-8").write(body)
print("STEP26 COMPLETE: deploy/ + product.sh + production README + 3 install guides")
