"""
Multi-agent trajectory eval runner.

    python eval.py                 # run with mock agent + mock judge (no key)
    LLM_PROVIDER=anthropic python eval.py
    python eval.py --gate 0.7      # fail the process if mean correctness < 0.7

Outputs a human scorecard to stdout and a machine-readable scorecard.json
you can wire into CI.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

from agent import MultiAgentTeam
from judge import judge
from llm_client import LLMClient

HERE = Path(__file__).parent


def load_dataset(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def trajectory_to_text(traj) -> str:
    return " | ".join(f"{s.role}:{s.action}->{s.output[:60]}" for s in traj)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", type=float, default=0.6,
                    help="min mean correctness required to pass the run")
    ap.add_argument("--dataset", default=str(HERE / "dataset.jsonl"))
    args = ap.parse_args()

    client = LLMClient()
    team = MultiAgentTeam(client)
    dataset = load_dataset(Path(args.dataset))

    results = []
    for row in dataset:
        out = team.run(row["task"])
        scores = judge(
            client,
            task=row["task"],
            answer=out.final_answer,
            expected=row["expected"],
            rubric=row["rubric"],
            trajectory_text=trajectory_to_text(out.trajectory),
        )
        results.append({"id": row["id"], "task": row["task"], **scores,
                        "steps": len(out.trajectory)})

    n = len(results)
    mean_corr = sum(r["correctness"] for r in results) / max(1, n)
    mean_traj = sum(r["trajectory"] for r in results) / max(1, n)
    n_pass = sum(1 for r in results if r["passed"])

    # ---- human scorecard ----
    print(f"\n  Agent Lifecycle · Trajectory Eval   provider={client.provider}  model={client.model}")
    print("  " + "-" * 72)
    print(f"  {'id':<5}{'correct':>9}{'traj':>8}{'pass':>7}{'steps':>7}  reason")
    for r in results:
        print(f"  {r['id']:<5}{r['correctness']:>9.2f}{r['trajectory']:>8.2f}"
              f"{('Y' if r['passed'] else 'N'):>7}{r['steps']:>7}  {r['reason'][:40]}")
    print("  " + "-" * 72)
    print(f"  mean correctness {mean_corr:.2f}   mean trajectory {mean_traj:.2f}   "
          f"passed {n_pass}/{n}")

    gate_ok = mean_corr >= args.gate
    print(f"  GATE  need mean correctness >= {args.gate:.2f}  ->  "
          f"{'PASS ✅' if gate_ok else 'FAIL ❌'}\n")

    # ---- machine scorecard for CI ----
    scorecard = {
        "provider": client.provider, "model": client.model,
        "mean_correctness": round(mean_corr, 4),
        "mean_trajectory": round(mean_traj, 4),
        "passed": n_pass, "total": n, "gate": args.gate, "gate_passed": gate_ok,
        "results": results,
    }
    (HERE / "scorecard.json").write_text(json.dumps(scorecard, indent=2))

    return 0 if gate_ok else 1


if __name__ == "__main__":
    sys.exit(main())
