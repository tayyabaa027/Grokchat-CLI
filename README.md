# ⚡ GroqChat CLI

A blazing-fast command-line chatbot powered by **Groq** — the world's fastest AI inference platform. Features sliding-window memory, live cost tracking, mid-chat model switching, and custom personas.

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Add your Groq API key
```bash
cp .env.example .env
# Edit .env:
# GROQ_API_KEY=gsk_your_key_here
```
Get a **free** key at [console.groq.com](https://console.groq.com).

### 3. Run
```bash
./run.sh
# or
python -m chatbot.cli
```

---

## 🧑‍💻 Usage

```bash
# Default model (llama-3.3-70b-versatile)
python -m chatbot.cli

# Pick a model
python -m chatbot.cli --model llama-3.1-8b-instant

# Custom persona
python -m chatbot.cli --persona "You are a sarcastic code reviewer"

# Bigger context window
python -m chatbot.cli --max-tokens 8000
```

### In-chat Commands

| Command | Description |
|---|---|
| `/help` | Show all commands |
| `/models` | List all available models with pricing |
| `/model <name>` | Switch model mid-conversation |
| `/cost` | Show token usage and total spend |
| `/clear` | Wipe history and start fresh |
| `/summary` | Summarize conversation in 3 bullet points |
| `/save [file]` | Save history to JSON (default: conversation.json) |
| `/load [file]` | Load history from JSON |
| `/quit` | Exit |

---

## 💰 Groq Model Pricing (USD per 1M tokens)

| Model | Input | Output |
|---|---|---|
| `llama-3.3-70b-versatile` *(default)* | $0.59 | $0.79 |
| `llama-3.1-8b-instant` | $0.05 | $0.08 |
| `llama3-70b-8192` | $0.59 | $0.79 |
| `gemma2-9b-it` | $0.20 | $0.20 |
| `mixtral-8x7b-32768` | $0.24 | $0.24 |
| `deepseek-r1-distill-llama-70b` | $0.75 | $0.99 |
| `meta-llama/llama-4-scout-17b-16e-instruct` | $0.11 | $0.34 |

> Verify at [groq.com/pricing](https://groq.com/pricing)

---

## 📁 Structure

```
grokchat-cli/
├── chatbot/
│   ├── __init__.py
│   ├── cli.py          # REPL loop & commands
│   ├── providers.py    # Groq API client
│   ├── pricing.py      # Model list & cost calc
│   └── memory.py       # Sliding-window memory
├── .env                # Your GROQ_API_KEY (never commit!)
├── .env.example        # Template
├── .gitignore
├── requirements.txt
├── run.sh              # Easy launcher
└── README.md
```

---

## 🔑 Requirements

- Python 3.10+
- Groq API key — free at [console.groq.com](https://console.groq.com)
- `groq`, `python-dotenv`, `colorama`

---

## 📄 License

MIT
