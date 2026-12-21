#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; AND="$ROOT/android-sdk"; TOOLS="$ROOT/.tools"
SDKM="$AND/cmdline-tools/latest/bin/sdkmanager"
[ -x "$SDKM" ] || { echo "Run ./build_apk.sh first (installs SDK)."; exit 1; }
"$SDKM" "ndk;26.1.10909125" "cmake;3.22.1" >/dev/null
NDK="$(ls -d "$AND"/ndk/* | head -1)"; CM="$(ls "$AND"/cmake/*/bin/cmake | head -1)"
SRC="$TOOLS/llama.cpp"
if [ ! -d "$SRC" ]; then
  python3 - "$TOOLS" "$SRC" <<'PY'
import sys, urllib.request, zipfile, os, glob
tools, src = sys.argv[1], sys.argv[2]
z = os.path.join(tools, "llama.zip")
print("downloading llama.cpp source...")
urllib.request.urlretrieve("https://github.com/ggml-org/llama.cpp/archive/refs/heads/master.zip", z)
with zipfile.ZipFile(z) as f: f.extractall(tools)
os.rename(glob.glob(os.path.join(tools, "llama.cpp-*"))[0], src)
PY
fi
echo "cross-compiling llama-server for arm64 (5-15 min)..."
"$CM" -B "$SRC/build-android" -S "$SRC" \
  -DCMAKE_TOOLCHAIN_FILE="$NDK/build/cmake/android.toolchain.cmake" \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-28 -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_SHARED_LIBS=OFF -DLLAMA_BUILD_SERVER=ON -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_TESTS=OFF
"$CM" --build "$SRC/build-android" --target llama-server -j"$(nproc)"
BIN="$(find "$SRC/build-android" -name 'llama-server' -type f | head -1)"
mkdir -p "$ROOT/android_app/app/src/main/assets"
cp "$BIN" "$ROOT/android_app/app/src/main/assets/llama-server-arm64"
ls -lh "$ROOT/android_app/app/src/main/assets/llama-server-arm64"
echo "Tier-1 binary packaged into APK assets."
