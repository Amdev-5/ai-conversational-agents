#!/bin/bash

echo "=========================================="
echo "Starting Both AI Agents (All-in-One Mode)"
echo "=========================================="
echo ""
echo "This will start both applications with integrated frontends"
echo ""

# Check if both .env files exist
missing_env=0

if [ ! -f "company-research-assistant/backend/.env" ]; then
    echo "⚠️  Missing: company-research-assistant/backend/.env"
    missing_env=1
fi

if [ ! -f "interview-practice-partner/backend/.env" ]; then
    echo "⚠️  Missing: interview-practice-partner/backend/.env"
    missing_env=1
fi

if [ $missing_env -eq 1 ]; then
    echo ""
    echo "Please run ./setup.sh first and add your ANTHROPIC_API_KEY"
    exit 1
fi

# Check API keys
if ! grep -q "ANTHROPIC_API_KEY=sk-" company-research-assistant/backend/.env; then
    echo "⚠️  Please add your ANTHROPIC_API_KEY to company-research-assistant/backend/.env"
    exit 1
fi

if ! grep -q "ANTHROPIC_API_KEY=sk-" interview-practice-partner/backend/.env; then
    echo "⚠️  Please add your ANTHROPIC_API_KEY to interview-practice-partner/backend/.env"
    exit 1
fi

echo "✅ Environment configured correctly"
echo ""
echo "Starting applications..."
echo ""
echo "📱 Company Research Assistant: http://localhost:8000"
echo "📱 Interview Practice Partner: http://localhost:8001"
echo ""
echo "Opening in separate terminal windows..."
echo ""

# Detect OS and open terminal accordingly
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS
    osascript -e 'tell app "Terminal" to do script "cd '"$(pwd)"'/company-research-assistant/backend && python serve_frontend.py"'
    osascript -e 'tell app "Terminal" to do script "cd '"$(pwd)"'/interview-practice-partner/backend && python serve_frontend.py"'

    # Wait a bit for servers to start
    sleep 3

    # Open browsers
    open http://localhost:8000
    open http://localhost:8001

elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    gnome-terminal -- bash -c "cd company-research-assistant/backend && python serve_frontend.py; exec bash"
    gnome-terminal -- bash -c "cd interview-practice-partner/backend && python serve_frontend.py; exec bash"

    sleep 3
    xdg-open http://localhost:8000
    xdg-open http://localhost:8001
else
    echo "Please manually run these commands in separate terminals:"
    echo ""
    echo "Terminal 1:"
    echo "cd company-research-assistant/backend && python serve_frontend.py"
    echo ""
    echo "Terminal 2:"
    echo "cd interview-practice-partner/backend && python serve_frontend.py"
    echo ""
    echo "Then visit:"
    echo "http://localhost:8000"
    echo "http://localhost:8001"
fi

echo ""
echo "=========================================="
echo "✅ Applications starting!"
echo "=========================================="
