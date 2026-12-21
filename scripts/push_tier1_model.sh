#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; M="$ROOT/models/qwen2.5-0.5b-q4_k_m.gguf"
mkdir -p "$ROOT/models"
if [ ! -f "$M" ]; then
  echo "downloading Qwen2.5-0.5B Q4_K_M (~440 MB, once)..."
  python3 -c "import urllib.request;urllib.request.urlretrieve('https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf','$M')"
fi
ADB="$ROOT/android-sdk/platform-tools/adb"
"$ADB" devices
"$ADB" push "$M" /sdcard/Download/qwen2.5-0.5b-q4_k_m.gguf
echo "Model on phone. The app auto-detects it in /sdcard/Download/."
