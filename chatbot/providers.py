"""
Groq API provider — ultra-fast LLM inference via groq.com.
Key is read from GROQ_API_KEY in your .env file (starts with gsk_).
"""
import os
from groq import Groq

_client: Groq | None = None


def _get_client() -> Groq:
    """Lazy-init so dotenv has loaded before we read the env var."""
    global _client
    if _client is None:
        api_key = os.environ.get("GROQ_API_KEY", "").strip()
        if not api_key or "xxxx" in api_key:
            raise EnvironmentError(
                "\n❌  GROQ_API_KEY not set!\n"
                "   1. Open .env\n"
                "   2. Paste your key (starts with gsk_)\n"
                "   3. Get a free key at: https://console.groq.com\n"
            )
        _client = Groq(api_key=api_key)
    return _client


def call_model(model: str, messages: list[dict]) -> tuple[str, dict]:
    """
    Call the Groq API.
    messages: list of {"role": "system"|"user"|"assistant", "content": str}
    Returns (reply_text, {"input_tokens": int, "output_tokens": int})
    """
    client = _get_client()
    resp = client.chat.completions.create(
        model=model,
        messages=messages,
    )
    text = resp.choices[0].message.content
    usage = {
        "input_tokens":  resp.usage.prompt_tokens,
        "output_tokens": resp.usage.completion_tokens,
    }
    return text, usage
