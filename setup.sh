#!/bin/bash

echo "=========================================="
echo "Conversational AI Agents - Setup Script"
echo "=========================================="
echo ""

# Check Python version
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "✅ Python version: $python_version"
echo ""

# Setup Company Research Assistant
echo "📦 Setting up Company Research Assistant..."
cd company-research-assistant/backend
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "   Created .env file from template"
fi
pip install -q -r requirements.txt
echo "   ✅ Dependencies installed"
cd ../..
echo ""

# Setup Interview Practice Partner
echo "📦 Setting up Interview Practice Partner..."
cd interview-practice-partner/backend
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "   Created .env file from template"
fi
pip install -q -r requirements.txt
echo "   ✅ Dependencies installed"
cd ../..
echo ""

echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "⚠️  IMPORTANT: Add your Anthropic API Key"
echo ""
echo "1. Get API key from: https://console.anthropic.com/"
echo ""
echo "2. Add it to these files:"
echo "   - company-research-assistant/backend/.env"
echo "   - interview-practice-partner/backend/.env"
echo ""
echo "3. Run the applications:"
echo "   ./start-research-assistant.sh"
echo "   ./start-interview-partner.sh"
echo ""
echo "=========================================="
