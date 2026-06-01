"""
Thin, provider-agnostic LLM client.

Set LLM_PROVIDER to one of: mock (default), anthropic, openai.
The mock provider is fully deterministic so every template in this repo
runs *before* you add an API key. Swap to a real provider with one env var.
"""
from __future__ import annotations
import hashlib
import os
from dataclasses import dataclass


@dataclass
class Message:
    role: str
    content: str


class LLMClient:
    def __init__(self, provider: str | None = None, model: str | None = None):
        self.provider = (provider or os.getenv("LLM_PROVIDER") or "mock").lower()
        self.model = model or os.getenv("LLM_MODEL") or self._default_model()

    def _default_model(self) -> str:
        return {
            "anthropic": "claude-sonnet-4-5",
            "openai": "gpt-4o",
            "mock": "mock-deterministic-1",
        }.get(self.provider, "mock-deterministic-1")

    def complete(self, system: str, messages: list[Message]) -> str:
        if self.provider == "anthropic":
            return self._anthropic(system, messages)
        if self.provider == "openai":
            return self._openai(system, messages)
        return self._mock(system, messages)

    # --- real providers (lazy imports so mock has zero deps) ---
    def _anthropic(self, system: str, messages: list[Message]) -> str:
        from anthropic import Anthropic  # pip install anthropic

        client = Anthropic()
        resp = client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=system,
            messages=[{"role": m.role, "content": m.content} for m in messages],
        )
        return "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")

    def _openai(self, system: str, messages: list[Message]) -> str:
        from openai import OpenAI  # pip install openai

        client = OpenAI()
        resp = client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": system}]
            + [{"role": m.role, "content": m.content} for m in messages],
        )
        return resp.choices[0].message.content or ""

    # --- deterministic mock ---
    def _mock(self, system: str, messages: list[Message]) -> str:
        """
        Deterministic, content-aware mock. It is NOT smart — it just produces
        stable, inspectable output keyed off the input so evals are reproducible.
        Judge calls (system contains 'JUDGE') return a JSON-ish score block.
        """
        joined = " ".join(m.content for m in messages)
        if "JUDGE" in system.upper():
            # crude lexical overlap as a stand-in for a real judge score
            return self._mock_judge(joined)
        seed = hashlib.sha256(joined.encode()).hexdigest()[:6]
        return f"[mock:{seed}] {joined[:160]}"

    def _mock_judge(self, joined: str) -> str:
        # The mock agent can't actually reason, so a lexical judge would just
        # return ~0 for everything and make the demo useless. Instead we derive a
        # STABLE pseudo-score from the task text, mapped into a believable range,
        # so the out-of-the-box run shows a realistic spread and the CI gate
        # visibly does its job. This is a fixture, not a real judgment — plug in
        # a real LLM_PROVIDER to get meaningful scores.
        task = _extract(joined, "TASK:")
        h = int(hashlib.sha256(task.encode()).hexdigest(), 16)
        correctness = round(0.45 + (h % 41) / 100, 2)        # 0.45 .. 0.85
        trajectory = round(min(1.0, correctness + ((h >> 8) % 11) / 100), 2)
        passed = "true" if correctness >= 0.6 else "false"
        return (
            f'{{"correctness": {correctness}, "trajectory": {trajectory}, '
            f'"passed": {passed}, "reason": "mock fixture (set LLM_PROVIDER for a real judge)"}}'
        )


def _extract(text: str, marker: str) -> str:
    if marker not in text:
        return ""
    rest = text.split(marker, 1)[1]
    for stop in ("ANSWER:", "EXPECTED:", "RUBRIC:", "TRAJECTORY:"):
        if stop in rest and stop != marker:
            rest = rest.split(stop, 1)[0]
    return rest.strip()
