# OfflineShiksha — Offline-First School Learning System

One teacher device becomes a local Wi-Fi / LAN hub. Students learn bilingual (English + Hindi) full-year syllabus content, follow a **365-day daily completion routine**, take chapter-wise tests with instant detailed explanations, fix doubts via **adaptive same-type practice until solved**, ask extra doubts to a **grounded local LLM** that refuses to hallucinate, and climb the **class leaderboard** — with zero internet required.

Both **Students** and **Teachers** can use **zero-install browser apps** over Wi-Fi OR the **two native Android APKs** (`student-app/` and `teacher-app-android/`). All progress syncs automatically and idempotently whenever devices reconnect to the hub.

## Project Structure

| Folder | What it is | Who uses it |
|---|---|---|
| `server/` | FastAPI LAN hub, SQLite DB, BKT mastery engine, idempotent sync (`/api/sync/*`), grounded local LLM (`ai_engine.py`), 14 Ed25519-signed capsules | Teacher / School Server |
| `student-app/` | Native Android Student APK (bundles all 14 capsules + full Student UI + offline queue + Tier-1 on-device AI fallback) | Student (Android phone) |
| `teacher-app-android/` | Native Android Teacher APK (ranks, strengths/weaknesses, misconception heatmap, doubts, roster, broadcast, export) | Teacher (Android phone) |
| `teacher-app/` | Browser-based Teacher PWA served at `/teacher-app/` | Teacher (any browser) |
| `server/templates/student_v3.html` | Browser-based Student PWA served at `/student` | Student (any browser) |
| `deploy/` | Dockerfile, systemd service, nginx config, one-click installer | Ops / Deployment |
| `scripts/` | Verification (`smoke_test.py`), capsule signing (`sign_capsule.py`), class simulator (`simulate_class.py`), TLS certs | Maintainers |
| `docs/` | Install guides, system map, roadmap, judge Q&A | Everyone |

## Quick Start (3 Commands)

```bash
./deploy/install_server.sh     # once: creates venv + installs deps
./product.sh server            # starts the LAN hub on port 8000 (auto-starts Ollama if installed)
./product.sh urls              # prints Wi-Fi URLs for Student App, Teacher App & Dashboard
```

## Key Capabilities

1. **Full-Year Bilingual Syllabus**: Classes 6–8 (Math & Science) with 14 verified, Ed25519-signed capsules (each with ≥5 misconception-tagged quiz questions & detailed EN/HI explanations).
2. **365-Day Daily Routine**: Learn → Practice → Revise cycle with year completion progress bar, daily check-offs (`+5 pts`), and custom goals.
3. **Instant Explanations & Adaptive Doubt Loop**: Every wrong answer detects the exact misconception, shows a mini-lesson + explanation, and drills same-type questions **until 2 consecutive correct answers** (`+15 pts` bonus).
4. **Anti-Hallucination Local AI**: 3-gate retrieval-first grounding (coverage gate → strict low-temp Ollama prompt → post-generation grounding check) with source citations, Tier-0 verified-excerpt fallback when Ollama is offline, and automatic content-gap logging.
5. **Teacher Intelligence**: Ranks, accuracy, plan adherence, **strongest & weakest concepts per student**, misconception heatmap with 5-minute fixes, AI refusal gaps, chapter requests, PIN-gated DPDP anonymized export, and backup/restore.
6. **Automatic Bidirectional Sync**: Idempotent `client_uid` batch queue (`/api/sync/push`) and full offline snapshot (`/api/sync/bundle`).
7. **Cryptographic Content Trust**: OpenSSL Ed25519 signature + `content_sha256` hash binding verified on every capsule, plus key revocation and chunked delta/USB updates.

## Verify Everything

```bash
./venv/bin/python3 verify_all.py
./venv/bin/python3 scripts/smoke_test.py
```

## Android APKs

`.github/workflows/build-apk.yml` builds **both** `OfflineShiksha-Student.apk` and `OfflineShiksha-Teacher.apk` on push/tag.
