# OfflineShiksha - Demo-Day Runbook
## 10 minutes before
- Laptop charged, plugged in. Run ./run.sh and wait for 'Uvicorn running'.
- Run python3 verify_all.py. Fix anything FAIL before anyone walks in.
- Open these tabs: / (dashboard), /learn, /student, /review, /delta, /export.
- Phone on the same Wi-Fi. Open http://<HUB_IP>:8000/student once so it caches.
- Optional: start Ollama so the AI tutor answers live (else say AI is an upgrade, Tier 0 works without it).
## The 90 seconds
- Dashboard first: heatmap + who-needs-help. One laptop, zero internet.
- Phone: open a capsule, switch to Hindi, answer a tagged wrong option.
- Show the red misconception hint, then the re-test, then 'misconception fixed'.
- Flag the item; refresh dashboard to show it arrive.
- Ask the AI something off-syllabus; show 'I am not sure' and the Content Gaps card.
- /review: publish blocked until approved; approve; publish + sign.
- /delta: a one-sentence fix ships as kilobytes.
- /export: wrong PIN 403; right PIN anonymized aggregates only.
## Fallbacks if something breaks
- Server down: ./run.sh (it self-heals and restarts).
- Phone cannot reach hub: demo with two browser tabs on the laptop as 'two phones'.
- No APK installed: use the PWA URL; it is the same product.
- AI silent: pivot to 'Tier 0 needs no AI' and show lessons + quizzes offline.
- Terminal paste corruption: create files in the editor, never via heredoc.
## What you must NOT claim
- No village pilot results yet. Say pilot is designed and gated, not completed.
- No native APK unless you built it. Show the PWA or the APK you actually have.
- No voice/OCR. Say deferred to Phase 3 by design, Tier 0 first.
