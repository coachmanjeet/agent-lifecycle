<h1 align="center">🔁 Agent Lifecycle</h1>

<p align="center"><b>An open-source library of practical, world-class working examples for building, evaluating, observing, securing, and self-optimizing AI agents in production.</b></p>
<p align="center"><sub>Enterprise-grade reference implementations — AI agents · evals · observability · multi-agent · agent ops · self-optimization. Also known as ADLC — the Agent Delivery Lifecycle.</sub></p>

<p align="center">Build · <b>Eval</b> · <b>Observe</b> · <b>Secure</b> · <b>Optimize</b></p>

<p align="center">
  Works with Claude · GPT · Gemini · Llama · Qwen — swap providers with a config change.<br/>
  Every example is self-contained, runs in a few commands, and ships with no required API key to try.
</p>

---

## 💡 Why this exists

There are already great repos for *building* an agent. Getting an agent to run is the easy 20%.

The hard 80% — the part that decides whether an agent survives contact with real users — is everything after the first working loop: **knowing whether it's actually good (evals), seeing what it's doing (observability), keeping it safe (trust & security), and making it better over time (continual optimization).** That's where teams get stuck, and it's where almost no runnable, opinionated reference code exists.

**Agent Lifecycle is an open-source library of practical, enterprise-grade working examples** — reference implementations you can study, run, and adapt across the full operational arc: AI agents, evals, observability, multi-agent systems, agent ops, and self-optimization. It's deliberately light on "here's another agent demo" and heavy on the layers that turn a working agent into a system you can put in front of a Fortune 500.

- 🧪 **Runs in 3 commands** — no broken deps, no "figure out the backend yourself." Every example falls back to a deterministic mock so it runs *before* you add API keys.
- 🔬 **Eval-first, not build-first** — golden datasets, LLM-as-judge, trajectory scoring, regression gating. The thing everyone skips, made copy-pasteable.
- 🔭 **Observability that's vendor-neutral** — OpenTelemetry traces, a session/span schema you can reuse, cost & latency you can actually see.
- 🛡️ **Trust & security as first-class** — prompt-injection harnesses, PII guardrails, red-teaming, policy gating.
- ♻️ **Closes the loop** — feedback → eval signal → policy update. The continual-optimization loop most repos pretend doesn't exist.
- 🌐 **Provider-agnostic** — one thin model client; switch Claude/GPT/Gemini/local with an env var.
- 💸 **Apache-2.0** — fork it, ship it, sell it.

> ⭐ If this saves you time, star the repo — that's how the next team building agents in production finds it.

---

## 🚀 Quick Start

Run a multi-agent evaluation in under a minute (no API key needed for the first run):

```bash
git clone https://github.com/coachmanjeet/agent-lifecycle.git
cd agent-lifecycle/02-eval/multi_agent_trajectory_eval
pip install -r requirements.txt
python eval.py            # runs against a built-in mock agent + deterministic judge
```

You'll get a scorecard with per-task pass/fail, trajectory scores, and a CI-style gate. Then set `LLM_PROVIDER` and a key to run it for real.

---

## 🗺️ The lifecycle this repo is organized around

```
   ┌─────────┐   ┌────────┐   ┌──────────┐   ┌──────────────┐   ┌──────────┐
   │  BUILD  │ → │  EVAL  │ → │ OBSERVE  │ → │ TRUST/SECURE │ → │ OPTIMIZE │
   └─────────┘   └────────┘   └──────────┘   └──────────────┘   └────┬─────┘
        ▲                                                            │
        └──────────────── continual learning loop ──────────────────┘
```

You build an agent, prove it's good with evals, instrument it so you can see it in prod, gate it for safety, then feed production signal back into the next version. The folders mirror the loop.

---

## 📂 Examples

### 1 · 🧱 Build — *just enough to have something to instrument*

Minimal, honest reference agents. We don't compete on breadth here — these exist so the ops layers have a subject.

| Example | What it is | Stack |
| --- | --- | --- |
| _Single-agent starter_ | One tool-using agent, one file | _(planned)_ |
| _Multi-agent team_ | Planner → workers → critic | _(planned)_ |
| _MCP tool agent_ | Agent that calls external tools over MCP | _(planned)_ |

### 2 · 🔬 Eval — *the differentiated weight of this repo*

| Example | What it is | Stack |
| --- | --- | --- |
| [**Multi-Agent Trajectory Eval**](02-eval/multi_agent_trajectory_eval) | Golden dataset → run agent → score final answer **and** the trajectory with an LLM judge → CI gate | LLM-as-judge + trajectory scoring |
| _Single-agent eval harness_ | Outcome + rubric scoring with a golden set | _(planned)_ |
| _Pairwise / A-B eval_ | Compare two agent versions head-to-head | _(planned)_ |
| _Eval regression gating_ | Block a deploy when scores drop vs baseline | _(planned)_ |

### 3 · 🔭 Observe — *vendor-neutral tracing*

| Example | What it is | Stack |
| --- | --- | --- |
| [**Agent OTel Tracing**](03-observe/agent_otel_tracing) | An agent instrumented end-to-end with OpenTelemetry — spans for plan / tool / model, a reusable session schema, cost & latency on every span | OpenTelemetry |
| _Session telemetry schema_ | A reusable span/trace data model for agent runs | _(planned)_ |
| _Failure-mode taxonomy_ | Classify and dashboard why runs fail | _(planned)_ |

### 4 · 🛡️ Trust & Security

| Example | What it is | Stack |
| --- | --- | --- |
| _Prompt-injection red-team harness_ | Attack suite + scoring for injection resistance | _(planned)_ |
| _PII masking guardrail_ | Detect & mask PII in/out of the agent | _(planned)_ |
| _Policy gating_ | Allow/deny actions against a policy | _(planned)_ |

### 5 · ♻️ Optimize — *close the loop*

| Example | What it is | Stack |
| --- | --- | --- |
| _Feedback → eval signal_ | Turn thumbs/edits into a labeled eval set | _(planned)_ |
| _Prompt/policy auto-tuning_ | Use eval signal to propose the next version | _(planned)_ |
| _A-B rollout loop_ | Ship v(n+1) only if it beats v(n) on evals | _(planned)_ |

### 📚 Reference

- [`reference/lifecycle.md`](reference/lifecycle.md) — the full lifecycle, what each stage owns, and the metrics that matter at each one. Written so a PM or AI leader can read it standalone.

---

## 🧭 Who this is for

- **Builders (primary):** you have an agent that works in a notebook and now have to make it trustworthy in production. Start at `02-eval`.
- **PMs & AI leaders (secondary):** you need the mental model and the metrics for each lifecycle stage without reading all the code. Start at [`reference/lifecycle.md`](reference/lifecycle.md), then skim each section README.

---

## 🤝 Contributing

New examples are welcome — especially in eval, observe, trust, and optimize, where the field is thinnest. Every example must: run in ≤3 commands, work with a no-key mock fallback, be provider-agnostic, and live in the right lifecycle folder. See [CONTRIBUTING.md](CONTRIBUTING.md).

## 📜 License

Apache-2.0 — fork it, ship it, sell it.
