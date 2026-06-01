# The Agent Production Lifecycle

A standalone read for PMs and AI leaders — the mental model behind this repo, and the metric that matters at each stage. No code required.

## The loop

```
BUILD → EVAL → OBSERVE → TRUST/SECURE → OPTIMIZE → (back to BUILD)
```

Most teams over-invest in BUILD and under-invest in everything after it. The repo is weighted the opposite way on purpose, because the post-build stages are where production agents actually live or die.

## Stage by stage

**1 · Build.** Get a working agent loop. *Owns:* capability. *Trap:* mistaking a working demo for a working product. *Metric:* does it complete the task at all?

**2 · Eval.** Prove it's good, repeatably. *Owns:* quality you can defend. *Trap:* scoring only the final answer and ignoring the path. *Metrics:* outcome correctness; **trajectory quality**; pass rate against a versioned golden set; score drift vs baseline.

**3 · Observe.** See what it does in the wild. *Owns:* visibility. *Trap:* logging text blobs instead of structured, queryable traces. *Metrics:* per-session latency, cost per task, step-level failure rate, tool-call success rate.

**4 · Trust & Security.** Keep it safe under adversarial conditions. *Owns:* the right to deploy. *Trap:* treating safety as a one-time review rather than a continuous, scored property. *Metrics:* injection-resistance score, PII leak rate, policy-violation rate, time-to-detect.

**5 · Optimize.** Make the next version better than this one, from real signal. *Owns:* compounding improvement. *Trap:* shipping changes on vibes instead of on eval deltas. *Metrics:* win rate of v(n+1) vs v(n) on the gate; labeled-feedback volume; eval-set growth rate.

## Why "trajectory quality" keeps coming up

For a single LLM call, the answer is the product. For an agent, the *path* is the product — the sequence of decisions, tool calls, and self-corrections. Two agents can return the same answer; the one with the cleaner trajectory is the one that will still work when the task shifts slightly. Scoring trajectory separately from outcome is the single highest-leverage practice this repo argues for.

## How the stages connect

Observe (3) generates signal. Eval (2) converts signal into a score. Optimize (5) converts the score into a candidate next version. Trust (4) gates whether that version is allowed out. Build (1) ships it. Then it repeats. A team that has all five wired together has an agent that gets better every week without heroics — that's the whole goal.
