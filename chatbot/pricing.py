"""
Groq model pricing — USD per 1M tokens.
Verify latest at: https://groq.com/pricing
"""

PRICING: dict[str, dict[str, float]] = {
    # Llama 4
    "meta-llama/llama-4-scout-17b-16e-instruct": {"input": 0.11, "output": 0.34},
    "meta-llama/llama-4-maverick-17b-128e-instruct": {"input": 0.20, "output": 0.60},
    # Llama 3.3
    "llama-3.3-70b-versatile":   {"input": 0.59, "output": 0.79},
    # Llama 3.1
    "llama-3.1-8b-instant":      {"input": 0.05, "output": 0.08},
    # Llama 3
    "llama3-70b-8192":           {"input": 0.59, "output": 0.79},
    "llama3-8b-8192":            {"input": 0.05, "output": 0.08},
    # Gemma
    "gemma2-9b-it":              {"input": 0.20, "output": 0.20},
    # Mixtral
    "mixtral-8x7b-32768":        {"input": 0.24, "output": 0.24},
    # DeepSeek
    "deepseek-r1-distill-llama-70b": {"input": 0.75, "output": 0.99},
}

DEFAULT_MODEL = "llama-3.3-70b-versatile"
AVAILABLE_MODELS = list(PRICING.keys())


def compute_cost(model: str, usage: dict) -> float:
    """Return USD cost for a single API call."""
    rates = PRICING.get(model)
    if rates is None:
        return 0.0
    input_cost  = (usage["input_tokens"]  / 1_000_000) * rates["input"]
    output_cost = (usage["output_tokens"] / 1_000_000) * rates["output"]
    return round(input_cost + output_cost, 8)
