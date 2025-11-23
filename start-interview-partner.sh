#!/bin/bash

echo "Starting Interview Practice Partner..."
echo "======================================="
echo ""

# Check if .env exists
if [ ! -f "interview-practice-partner/backend/.env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "Creating .env from template..."
    cp interview-practice-partner/backend/.env.example interview-practice-partner/backend/.env
    echo ""
    echo "⚠️  IMPORTANT: Please edit interview-practice-partner/backend/.env"
    echo "   and add your ANTHROPIC_API_KEY before running again."
    echo ""
    exit 1
fi

# Check if ANTHROPIC_API_KEY is set
if ! grep -q "ANTHROPIC_API_KEY=sk-" interview-practice-partner/backend/.env; then
    echo "⚠️  Warning: ANTHROPIC_API_KEY not properly set in .env file!"
    echo "   Please edit interview-practice-partner/backend/.env"
    echo "   and add your actual API key."
    echo ""
    exit 1
fi

# Navigate to backend directory
cd interview-practice-partner/backend

# Check if dependencies are installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    echo ""
fi

# Load environment variables and start server
echo "✅ Starting Interview Practice Partner API on http://localhost:8001"
echo ""
echo "📱 Frontend: Open interview-practice-partner/frontend/templates/index.html in your browser"
echo ""
echo "Press Ctrl+C to stop the server"
echo "======================================="
echo ""

python main.py
