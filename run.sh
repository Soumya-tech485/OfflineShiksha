#!/bin/bash
cd "$(dirname "$0")"; ROOT="$(pwd)"
PY=""
for c in "$ROOT/venv/bin/python3" "$ROOT/venv/bin/python"; do
  [ -x "$c" ] && PY="$c" && break
done
if [ -z "$PY" ]; then
  echo "No venv found - creating..."
  python3 -m venv "$ROOT/venv" || { echo "Run: sudo apt install python3-venv"; exit 1; }
  PY="$ROOT/venv/bin/python3"
fi
echo "Using Python: $PY"
"$PY" -c "import uvicorn" 2>/dev/null || "$PY" -m pip install fastapi "uvicorn[standard]" jinja2 requests python-multipart
if command -v fuser >/dev/null 2>&1; then fuser -k 8000/tcp 2>/dev/null; else pkill -f "uvicorn main:app" 2>/dev/null; fi
sleep 1
# OLLAMA_AUTOSTART
if command -v ollama >/dev/null 2>&1; then
  if ! "$PY" -c "import urllib.request;urllib.request.urlopen('http://localhost:11434/api/tags',timeout=2)" 2>/dev/null; then
    echo "starting Ollama (AI tutor)..."
    nohup ollama serve > "$ROOT/ollama.log" 2>&1 &
    sleep 2
  fi
fi
cd "$ROOT/server"
nohup "$PY" -m uvicorn main:app --host 0.0.0.0 --port 8000 > "$ROOT/server.log" 2>&1 &
sleep 4
tail -n 6 "$ROOT/server.log"
