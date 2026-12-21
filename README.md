# OfflineShiksha

One teacher laptop becomes a village hub. Students learn bilingual
(English + Hindi), misconception-aware capsules on any budget phone over
local Wi-Fi. No internet, no cloud, no data cost. Content spreads
village-to-village on signed, content-addressed chunks.

## Run the hub (laptop)

    ./run.sh
    hostname -I | awk '{print $1}'

Open http://localhost:8000 (teacher dashboard) and
http://HUB_IP:8000/student (phone, same Wi-Fi).

## Install the student app on a phone

Web app, no build: open http://HUB_IP:8000/student, then Chrome menu,
Add to Home screen, then tap Save lessons for offline. Works in
airplane mode.

Native APK: download OfflineShiksha.apk from the latest GitHub Release,
tap to install.

## Download the APK

Built automatically by GitHub Actions on every push and published on
every v* tag. Stable link (replace OWNER/REPO):

    https://github.com/OWNER/REPO/releases/latest/download/OfflineShiksha.apk

## What is inside

- Teacher hub + dashboard: misconception heatmap with 5-min activities,
  who-needs-help, BKT mastery, content gaps, feedback, Ed25519 trust.
- Capsule factory: authoring, automatic checks, staging, teacher review
  gate, publish + sign.
- Student app: bilingual lessons, tagged quizzes, misconception routing
  + re-test, offline queue, grounded AI tutor.
- Distribution: signed chunks, USB/SD seeding, tamper rejection,
  resumable sync, delta patches, key revocation.
- Privacy: on-hub data, PIN-protected anonymized-aggregates-only export.

## How the APK gets built

.github/workflows/build-apk.yml installs JDK 17 + Android SDK + Gradle
8.7 on a GitHub runner, runs gradle assembleDebug, and attaches
OfflineShiksha.apk to the Release. Private signing keys are gitignored
and never leave the hub.
