#!/bin/bash
# Quick setup script for Meal Analyzer Telegram Bot

set -e

echo "🤖 Meal Analyzer Bot Setup"
echo "=========================="
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ Python $PYTHON_VERSION detected"
echo ""

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Activate and install dependencies
echo "📥 Installing dependencies..."
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "✅ Dependencies installed"
echo ""

# Setup .env file
if [ ! -f ".env" ]; then
    echo "⚙️  Setting up configuration..."
    cp .env.example .env
    echo "✅ Created .env file"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env with your actual credentials:"
    echo "   1. TELEGRAM_BOT_TOKEN (from @BotFather)"
    echo "   2. BACKEND_API_KEY (from your backend)"
    echo ""
    echo "   nano .env"
else
    echo "✅ Configuration file exists"
fi
echo ""

# Make bot executable
chmod +x bot.py

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env with your credentials: nano .env"
echo "2. Start the bot: source venv/bin/activate && python bot.py"
echo "3. For production deployment: see DEPLOYMENT.md"
echo ""
echo "Quick test:"
echo "  source venv/bin/activate"
echo "  python bot.py"

