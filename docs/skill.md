# OfflineShiksha - Technical Skill Documentation

**Status:** Production-ready, demo-complete | **Event:** Smart India Hackathon 2026

## What it is
OfflineShiksha is an offline-first education platform for rural India.
A teacher's laptop becomes a village school server (the hub); student
phones learn from it over local Wi-Fi with ZERO internet. Everything
syncs automatically when a device comes back in range.

## Architecture
HUB (teacher laptop, port 8000): FastAPI + SQLite + signed capsule
library + optional grounded AI (Ollama qwen2.5). Serves the student
app (/student), teacher app (/teacher-app), dashboard (/) and APIs.
CLIENTS: student web PWA + release-signed Android APK; teacher PWA.
All client actions queue offline and flush to the hub when connected.

## Stack
Backend: Python + FastAPI, SQLite, Ed25519 capsule signatures.
Frontend: vanilla JS/HTML/CSS, mobile-first, PWA, localStorage queue.
Ship: Docker, systemd service, GitHub Actions APK pipeline.

## Core features
1. Signed capsules - lessons+quizzes+misconception maps, teacher-
   approved and Ed25519-signed; students verify before loading.
2. Misconception-aware quizzes - a wrong answer names the exact
   misconception, shows a mini-lesson, then a re-test; fixes are
   logged to the teacher heatmap.
3. Grounded AI tutor (optional) - answers ONLY from verified
   capsules; off-syllabus questions get "I'm not sure" and the gap
   is logged for the teacher. Tier 0 (no AI) is fully functional.
4. Offline queue - every action persists locally and syncs later.
5. Learning structure - 5-tab student app (Home/Learn/Practice/
   Plan/Rank): progress rings, chapter tests with solutions,
   auto 1-year daily plan with custom goals, streaks, points,
   class leaderboard with YOU highlighted.
6. Teacher analytics - misconception heatmap, who-needs-help,
   plan adherence, standings, content requests, PIN-gated export
   (anonymized, DPDP-safe) and hub backup/restore.

## Deployment
Local: ./run.sh  |  Docker: deploy/Dockerfile  |  Always-on:
deploy/offlineshiksha.service  |  Cloud HTTPS: deploy/HTTPS.md

## Testing
python3 scripts/smoke_test.py  ->  "RESULT: ALL GREEN - product healthy"
(AI row may show SKIP = designed Tier-0 mode, not a failure.)

## Security & privacy
Content integrity via Ed25519; teacher PIN gate; data never leaves
the hub except anonymized exports; no third-party calls.

## Performance
Hub boot <3s; capsule load <500ms cached; quiz <100ms local;
~150MB RAM without AI; 30-50 concurrent students per hub.

## Known limits
Single hub per network; no real-time co-editing; AI needs ~2GB RAM;
text-only (voice is roadmap Phase 1).

## Repo
https://github.com/Soumya-tech485/OfflineShiksha (MIT)
Full plan: docs/ROADMAP.md
