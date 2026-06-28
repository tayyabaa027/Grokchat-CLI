"""
Sliding-window conversation memory with token-aware trimming.
Uses character-based approximation (~4 chars/token) — works offline, no downloads.
"""
import json


def _approx_tokens(text: str) -> int:
    return max(1, len(text) // 4)


class ConversationManager:
    def __init__(self, system_prompt: str | None = None, max_tokens: int = 4000):
        self.max_tokens = max_tokens
        self.messages: list[dict] = []
        if system_prompt:
            self.messages.append({"role": "system", "content": system_prompt})

    def _count(self, text: str) -> int:
        return _approx_tokens(text)

    def total_tokens(self) -> int:
        return sum(self._count(m["content"]) for m in self.messages)

    def add(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})
        self._trim()

    def _trim(self) -> None:
        """Drop oldest non-system messages until under token budget."""
        while self.total_tokens() > self.max_tokens and len(self.messages) > 1:
            drop_index = 1 if self.messages[0]["role"] == "system" else 0
            if len(self.messages) <= drop_index + 1:
                break
            del self.messages[drop_index]

    def clear(self, system_prompt: str | None = None) -> None:
        self.messages = []
        if system_prompt:
            self.messages.append({"role": "system", "content": system_prompt})

    def save(self, path: str) -> None:
        with open(path, "w") as f:
            json.dump(self.messages, f, indent=2)

    def load(self, path: str) -> None:
        with open(path) as f:
            self.messages = json.load(f)
