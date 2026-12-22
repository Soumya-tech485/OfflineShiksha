#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"; AND="$ROOT/android-sdk"; TOOLS="$ROOT/.tools"
mkdir -p "$TOOLS" "$AND"
if ! command -v java >/dev/null 2>&1; then
  echo "Installing JDK 17 (sudo required)..."
  sudo apt-get update && sudo apt-get install -y openjdk-17-jdk
fi
export JAVA_HOME="$(dirname "$(dirname "$(readlink -f "$(which java)")")")"
echo "JAVA_HOME=$JAVA_HOME"
SDKM="$AND/cmdline-tools/latest/bin/sdkmanager"
if [ -d "$AND/cmdline-tools/latest/bin" ]; then chmod +x "$AND/cmdline-tools/latest/bin/"* 2>/dev/null || true; fi
if [ ! -x "$SDKM" ]; then
  if [ ! -d "$TOOLS/cmdline/cmdline-tools" ]; then
    rm -rf "$TOOLS/cmdline"
    python3 "$ROOT/scripts/fetch.py" https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip "$TOOLS/cmdline"
  fi
  if [ ! -d "$TOOLS/cmdline/cmdline-tools" ]; then
    echo "ERROR: cmdline-tools folder missing. Contents of .tools/cmdline:"; ls -la "$TOOLS/cmdline" || true; exit 1
  fi
  mkdir -p "$AND/cmdline-tools"
  rm -rf "$AND/cmdline-tools/latest"
  mv "$TOOLS/cmdline/cmdline-tools" "$AND/cmdline-tools/latest"
  chmod +x "$AND/cmdline-tools/latest/bin/"* 2>/dev/null || true
fi
export ANDROID_HOME="$AND"; export ANDROID_SDK_ROOT="$AND"
yes | "$SDKM" --licenses >/dev/null 2>&1 || true
"$SDKM" "platform-tools" "platforms;android-34" "build-tools;34.0.0"
if [ ! -x "$TOOLS/gradle/gradle-8.7/bin/gradle" ]; then
  rm -rf "$TOOLS/gradle"
  python3 "$ROOT/scripts/fetch.py" https://services.gradle.org/distributions/gradle-8.7-bin.zip "$TOOLS/gradle"
fi
GRADLE="$TOOLS/gradle/gradle-8.7/bin/gradle"
echo "sdk.dir=$AND" > "$ROOT/student-app/local.properties"
cd "$ROOT/student-app"
"$GRADLE" assembleDebug --no-daemon
mkdir -p "$ROOT/dist"
cp app/build/outputs/apk/debug/app-debug.apk "$ROOT/dist/OfflineShiksha.apk"
echo ""
echo "APK READY: $ROOT/dist/OfflineShiksha.apk"
ls -lh "$ROOT/dist/OfflineShiksha.apk"
