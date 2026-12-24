#!/bin/bash
echo "=== OFFLINESHIKSHA STATUS CHECK ==="
echo ""
echo "1. Checking if server is running..."
if pgrep -f uvicorn > /dev/null; then
    echo "   ✓ Server is running (PID: $(pgrep -f uvicorn))"
else
    echo "   ✗ Server is NOT running"
fi

echo ""
echo "2. Testing API endpoints..."
ENDPOINTS=("/api/health" "/api/capsules" "/api/chapter_progress?student_code=STU011&grade=7")
for endpoint in "${ENDPOINTS[@]}"; do
    if curl -s -f "http://localhost:8000${endpoint}" > /dev/null 2>&1; then
        echo "   ✓ ${endpoint} - OK"
    else
        echo "   ✗ ${endpoint} - FAILED"
    fi
done

echo ""
echo "3. Checking project files..."
[ -f "run.sh" ] && echo "   ✓ run.sh exists" || echo "   ✗ run.sh missing"
[ -f "server/main.py" ] && echo "   ✓ server/main.py exists" || echo "   ✗ server/main.py missing"
[ -d "server/templates" ] && echo "   ✓ server/templates/ exists" || echo "   ✗ server/templates/ missing"

echo ""
echo "4. Checking Ollama status..."
if pgrep -f "ollama serve" > /dev/null; then
    echo "   ✓ Ollama is running"
    if curl -s http://localhost:11434/api/tags | grep -q "qwen2.5"; then
        echo "   ✓ Model qwen2.5 is loaded"
    else
        echo "   ✗ Model qwen2.5 not loaded"
    fi
else
    echo "   ✗ Ollama is NOT running (this is OK for demo)"
fi

echo ""
echo "5. Network configuration..."
echo "   Hub IP: $(hostname -I | awk '{print $1}')"
echo "   Listening on: $(ss -tlnp | grep 8000 | awk '{print $4}' || echo 'not found')"

echo ""
echo "=== END STATUS CHECK ==="
