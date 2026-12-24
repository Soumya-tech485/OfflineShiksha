# OfflineShiksha — Production System Map

- **Teacher LAN Hub** -> FastAPI + SQLite (`server/main.py`, port `8000`) serving both browser PWAs and Android APKs over local Wi-Fi with zero internet.
- **Browser Student App (zero install)** -> `/student` (`server/templates/student_v3.html`): full-year syllabus, 365-day routine, chapter tests, instant explanations, adaptive doubt-fixer drill (2-in-a-row mastery), grounded AI doubt tutor, points & leaderboard.
- **Android Student App** -> `student-app/`: Kotlin WebView wrapper bundling all 14 verified capsules offline + `SharedPreferences` sync queue + Tier-1 on-device `llama.cpp` fallback.
- **Browser Teacher App (zero install)** -> `/teacher-app/` (`teacher-app/public/index.html`) + Desktop Dashboard `/` (`server/templates/dashboard.html`).
- **Android Teacher App** -> `teacher-app-android/`: Kotlin WebView wrapper for class overview, ranks, strengths & weaknesses, misconception heatmap, AI gaps, roster, broadcast & PIN-gated backup/export.
- **Automatic Sync** -> Idempotent `/api/sync/push` batch endpoint (`client_uid` deduplication) + `/api/sync/bundle` offline cache snapshot + 15s auto-sync & online reconnect trigger.
- **Grounded Local AI (Anti-Hallucination)** -> `server/ai_engine.py` (auto-detects installed Ollama `qwen2.5:1.5b` / `0.5b`): 3-gate retrieval coverage check, strict system prompt, post-generation overlap guard, source citations, Tier-0 verified-excerpt fallback, and gap logging back to teachers.
- **Trust & Security** -> OpenSSL Ed25519 manifest signature + `content_sha256` hash verification (`server/extras.py`), key revocation (`server/revocation.py`), delta patching (`server/delta.py`), USB mule chunk sync (`server/mule.py`), and PIN-protected anonymized DPDP exports.
- **Adaptive Mastery (BKT)** -> Bayesian Knowledge Tracing (`server/database.py`) computing `p_known` per student/concept + `doubts_solved` tracking.
- **Deployment** -> `run.sh`, `product.sh`, `deploy/Dockerfile`, `deploy/offlineshiksha.service`, `deploy/nginx.conf`, and `.github/workflows/build-apk.yml` (builds both APKs).
