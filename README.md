# OfflineShiksha — offline learning network for rural India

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
