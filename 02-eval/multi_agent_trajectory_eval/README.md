# 🔬 Multi-Agent Trajectory Eval

Score an agent on **what it answered** *and* **how it got there** — then gate a deploy on it.

Most agent "evals" only check the final string. For multi-agent systems that's not enough: an agent can land the right answer through a broken path that won't survive the next task. This harness scores **correctness** and **trajectory quality** as separate signals, because in practice they diverge — and the gap between them is your early warning.

## Run it

```bash
pip install -r requirements.txt   # no required deps — stdlib only for the mock
python eval.py                    # mock agent + mock judge, no API key
```

You'll get a scorecard like:

```
  id     correct    traj   pass  steps  reason
  t1        0.73    0.82      Y      3   ...
  t4        0.54    0.64      N      3   ...
  mean correctness 0.70   mean trajectory 0.77   passed 3/4
  GATE  need mean correctness >= 0.60  ->  PASS ✅
```

Then run it for real:

```bash
export LLM_PROVIDER=anthropic        # or openai
export ANTHROPIC_API_KEY=sk-ant-...
pip install anthropic
python eval.py --gate 0.75
```

## How it fits together

| File | Role |
| --- | --- |
| `dataset.jsonl` | Golden tasks: `task`, `expected`, `rubric`. Your test set. |
| `agent.py` | The system under test (planner → worker → critic). **Swap in your own** — just return an `AgentResult`. |
| `judge.py` | LLM-as-judge scoring correctness + trajectory separately. |
| `eval.py` | Runs each task, judges, aggregates, applies the gate, writes `scorecard.json`. |
| `llm_client.py` | Provider-agnostic client (mock / anthropic / openai). |

## Wire it into CI

`eval.py` exits non-zero when the gate fails, so a regression blocks the merge:

```yaml
# .github/workflows/agent-eval.yml
- run: python 02-eval/multi_agent_trajectory_eval/eval.py --gate 0.75
```

Commit `scorecard.json` (or upload it as an artifact) to track score drift across versions — that baseline is what the `05-optimize` loop reads from.

## Make it yours

- Replace `dataset.jsonl` with your real golden set (keep `expected` + `rubric`).
- Point `agent.py` at your actual agent.
- Tighten `--gate` as your agent matures.
- For pairwise/A-B and regression-vs-baseline variants, see the parent [`02-eval`](../) README.
