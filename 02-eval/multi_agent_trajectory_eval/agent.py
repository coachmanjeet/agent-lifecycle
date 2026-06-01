"""
A deliberately small multi-agent team: planner -> worker -> critic.

The point isn't the agent — it's that it returns a *trajectory* (the ordered
list of steps it took) alongside the final answer, so the eval harness can
score *how* it got there, not just the final string.

Swap this file out for your own agent. As long as run() returns an
AgentResult, the eval harness doesn't care what's inside.
"""
from __future__ import annotations
from dataclasses import dataclass, field

from llm_client import LLMClient, Message


@dataclass
class Step:
    role: str          # planner | worker | critic | tool
    action: str        # short label
    output: str        # what this step produced


@dataclass
class AgentResult:
    final_answer: str
    trajectory: list[Step] = field(default_factory=list)


class MultiAgentTeam:
    def __init__(self, client: LLMClient | None = None):
        self.client = client or LLMClient()

    def run(self, task: str) -> AgentResult:
        traj: list[Step] = []

        plan = self.client.complete(
            system="You are a PLANNER. Produce a 1-line plan.",
            messages=[Message("user", f"Task: {task}")],
        )
        traj.append(Step("planner", "make_plan", plan))

        work = self.client.complete(
            system="You are a WORKER. Execute the plan and answer the task.",
            messages=[Message("user", f"Task: {task}\nPlan: {plan}")],
        )
        traj.append(Step("worker", "execute", work))

        critique = self.client.complete(
            system="You are a CRITIC. Improve the answer if needed; else repeat it.",
            messages=[Message("user", f"Task: {task}\nDraft: {work}")],
        )
        traj.append(Step("critic", "review", critique))

        return AgentResult(final_answer=critique, trajectory=traj)
