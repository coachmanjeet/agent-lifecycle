"""
LLM-as-judge.

Scores two things, separately, because for agents they diverge constantly:
  1. correctness  — is the FINAL ANSWER right vs the expected outcome / rubric?
  2. trajectory   — was the PATH sane (right steps, no thrash, no skipped checks)?

A high correctness score with a low trajectory score is the classic "got lucky"
agent — it lands the answer but the path doesn't generalize. Tracking both is
the whole point.
"""
from __future__ import annotations
import json

from llm_client import LLMClient, Message


JUDGE_SYSTEM = (
    "You are a strict JUDGE for AI agent outputs. "
    "Return ONLY a JSON object with keys: "
    "correctness (0-1 float), trajectory (0-1 float), passed (bool), reason (string). "
    "correctness = is the final answer right vs EXPECTED and RUBRIC. "
    "trajectory = was the sequence of steps sound and efficient. "
    "No prose outside the JSON."
)


def judge(client: LLMClient, task: str, answer: str, expected: str,
          rubric: str, trajectory_text: str) -> dict:
    prompt = (
        f"TASK: {task}\n"
        f"ANSWER: {answer}\n"
        f"EXPECTED: {expected}\n"
        f"RUBRIC: {rubric}\n"
        f"TRAJECTORY: {trajectory_text}\n"
    )
    raw = client.complete(JUDGE_SYSTEM, [Message("user", prompt)])
    return _safe_parse(raw)


def _safe_parse(raw: str) -> dict:
    raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        data = json.loads(raw)
    except Exception:
        # never let a malformed judge response crash the run; fail closed
        return {"correctness": 0.0, "trajectory": 0.0, "passed": False,
                "reason": f"unparseable judge output: {raw[:80]}"}
    data.setdefault("correctness", 0.0)
    data.setdefault("trajectory", 0.0)
    data.setdefault("passed", bool(data["correctness"] >= 0.6))
    data.setdefault("reason", "")
    return data
