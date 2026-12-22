#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
[ -f release_credentials.txt ] || { echo "Run step29_sign.py first."; exit 1; }
PW=$(grep '^password=' release_credentials.txt | cut -d= -f2)
printf 'storeFile=../release.keystore\nstorePassword=%s\nkeyAlias=offlineshiksha\nkeyPassword=%s\n' "$PW" "$PW" > student-app/keystore.properties
GRADLE="$ROOT/.tools/gradle/gradle-8.7/bin/gradle"
[ -x "$GRADLE" ] || { echo "Local Gradle missing (your network blocked it). Use CI instead: push a v* tag."; exit 1; }
cd student-app && "$GRADLE" assembleRelease --no-daemon
cp app/build/outputs/apk/release/app-release.apk "$ROOT/dist/OfflineShiksha-signed.apk"
echo "SIGNED APK: $ROOT/dist/OfflineShiksha-signed.apk"
