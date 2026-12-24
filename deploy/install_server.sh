#!/bin/bash
set -e
cd "$(dirname "$0")/.."
python3 -m venv venv 2>/dev/null || true
./venv/bin/pip install -q --resume-retries 8 --retries 8 --timeout 120 -r requirements.txt
echo ""
echo "Server ready. Start it with:  ./run.sh"
echo "Or install as a Linux service (needs sudo):"
echo "  sudo cp deploy/offlineshiksha.service /etc/systemd/system/"
echo "  sudo systemctl enable --now offlineshiksha"
