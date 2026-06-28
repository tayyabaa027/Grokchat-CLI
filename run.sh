#!/usr/bin/env bash
# GroqChat CLI launcher
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check .env exists
if [ ! -f .env ]; then
    cp .env.example .env
    echo "⚠  Created .env — paste your Groq API key (gsk_...) then run again."
    echo "   Get a free key at: https://console.groq.com"
    exit 1
fi

# Check key is not placeholder
if grep -q "xxxx" .env 2>/dev/null; then
    echo "❌  Please add your real GROQ_API_KEY to .env"
    echo "   Get a free key at: https://console.groq.com"
    exit 1
fi

# Install deps if missing
if ! python -c "import groq, dotenv, colorama" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt --quiet
fi

python -m chatbot.cli "$@"
