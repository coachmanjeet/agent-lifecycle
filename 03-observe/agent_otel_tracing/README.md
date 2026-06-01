# 🔭 Agent OTel Tracing

Instrument an agent so every run is a **session** and every step is a **span** — with a small, consistent attribute schema you can actually build dashboards on. Vendor-neutral: prints to the console by default, ships to any OTLP backend (Jaeger, Tempo, Honeycomb, Datadog, your own collector) with one env var.

## Run it

```bash
pip install -r requirements.txt
python traced_agent.py                      # spans to the console, no backend
OTEL_EXPORTER=otlp python traced_agent.py   # ship to OTEL_EXPORTER_OTLP_ENDPOINT
```

## The actual deliverable: the span schema

The agent is a toy. The reusable part is the `agent.*` attribute set on every span:

| Attribute | Why it's on every span |
| --- | --- |
| `agent.session_id` | Stitch all steps of one run into a session view |
| `agent.step` | `plan` / `tool` / `model` / `critic` — slice latency & cost by step type |
| `agent.role` | Which sub-agent did it (planner/worker/critic/tool) |
| `agent.model` | Attribute cost & quality to a specific model |
| `agent.tokens.input` / `.output` | Token accounting per step |
| `agent.cost_usd` | Cost per step → cost per session → cost per task |
| `agent.ok` | Step-level success, for failure-rate dashboards |

Standardize these across every agent in your org and your traces become comparable — that uniformity is what makes a real observability practice possible.

## Make it yours

- Wrap your real steps in `TracedStep(...)` and call `record_tokens(...)` from your model responses.
- Replace `COST_PER_1K` with your provider's real pricing.
- Point `OTEL_EXPORTER_OTLP_ENDPOINT` at your collector to get distributed traces, not just console output.
