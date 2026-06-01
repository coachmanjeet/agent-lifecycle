"""
An agent instrumented end-to-end with OpenTelemetry.

Every run is a session; every step (plan / tool / model / critic) is a span with
a consistent set of attributes — so the same trace works whether you export to
the console (default, no backend) or to any OTLP collector (Jaeger, Grafana
Tempo, Honeycomb, Datadog, Salesforce, ...).

    pip install -r requirements.txt
    python traced_agent.py                 # prints spans to the console
    OTEL_EXPORTER=otlp python traced_agent.py   # ships to OTEL_EXPORTER_OTLP_ENDPOINT

The point of this template is the SCHEMA, not the agent: a small, stable set of
`agent.*` attributes you can put on every span and actually build dashboards on.
"""
from __future__ import annotations
import os
import time
import uuid

# ---- OpenTelemetry setup (graceful fallback if the SDK isn't installed) ----
try:
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import (
        BatchSpanProcessor,
        ConsoleSpanExporter,
    )
    from opentelemetry.sdk.resources import Resource

    _HAVE_OTEL = True
except Exception:  # pragma: no cover
    _HAVE_OTEL = False


# A reusable span schema. Put these on every agent span so dashboards are uniform.
class AgentAttr:
    SESSION_ID = "agent.session_id"
    STEP = "agent.step"            # plan | tool | model | critic
    ROLE = "agent.role"            # planner | worker | critic | tool
    MODEL = "agent.model"
    INPUT_TOKENS = "agent.tokens.input"
    OUTPUT_TOKENS = "agent.tokens.output"
    COST_USD = "agent.cost_usd"
    OK = "agent.ok"


def _make_tracer():
    if not _HAVE_OTEL:
        return None
    resource = Resource.create({"service.name": "agent-lifecycle.traced_agent"})
    provider = TracerProvider(resource=resource)
    if os.getenv("OTEL_EXPORTER", "console").lower() == "otlp":
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
            OTLPSpanExporter,
        )
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
    else:
        provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))
    trace.set_tracer_provider(provider)
    return trace.get_tracer("agent-lifecycle")


TRACER = _make_tracer()


# crude per-model cost table ($ / 1K tokens) — replace with your real numbers
COST_PER_1K = {"mock-model": (0.0, 0.0), "claude-sonnet-4-5": (0.003, 0.015)}


def _cost(model: str, in_tok: int, out_tok: int) -> float:
    ci, co = COST_PER_1K.get(model, (0.0, 0.0))
    return round(ci * in_tok / 1000 + co * out_tok / 1000, 6)


class TracedStep:
    """Context manager that wraps a step in a span with the agent schema."""

    def __init__(self, session_id, step, role, model="mock-model"):
        self.session_id, self.step, self.role, self.model = session_id, step, role, model
        self.in_tok = self.out_tok = 0
        self._span = self._cm = None

    def __enter__(self):
        if TRACER:
            self._cm = TRACER.start_as_current_span(f"agent.{self.step}")
            self._span = self._cm.__enter__()
            self._span.set_attribute(AgentAttr.SESSION_ID, self.session_id)
            self._span.set_attribute(AgentAttr.STEP, self.step)
            self._span.set_attribute(AgentAttr.ROLE, self.role)
            self._span.set_attribute(AgentAttr.MODEL, self.model)
        return self

    def record_tokens(self, in_tok, out_tok):
        self.in_tok, self.out_tok = in_tok, out_tok

    def __exit__(self, exc_type, exc, tb):
        if self._span:
            self._span.set_attribute(AgentAttr.INPUT_TOKENS, self.in_tok)
            self._span.set_attribute(AgentAttr.OUTPUT_TOKENS, self.out_tok)
            self._span.set_attribute(AgentAttr.COST_USD,
                                     _cost(self.model, self.in_tok, self.out_tok))
            self._span.set_attribute(AgentAttr.OK, exc is None)
        if self._cm:
            self._cm.__exit__(exc_type, exc, tb)
        return False


def run_traced_agent(task: str) -> str:
    """A toy planner→worker→critic loop, fully traced as one session."""
    session_id = str(uuid.uuid4())[:8]

    with TracedStep(session_id, "plan", "planner") as s:
        plan = f"plan for: {task}"
        s.record_tokens(len(task.split()), 8)
        time.sleep(0.01)

    with TracedStep(session_id, "tool", "tool") as s:
        tool_out = f"retrieved context for: {task}"
        s.record_tokens(12, 20)
        time.sleep(0.01)

    with TracedStep(session_id, "model", "worker") as s:
        draft = f"answer using [{plan}] + [{tool_out}]"
        s.record_tokens(40, 60)
        time.sleep(0.01)

    with TracedStep(session_id, "critic", "critic") as s:
        final = f"final: {draft}"
        s.record_tokens(60, 24)
        time.sleep(0.01)

    return final


if __name__ == "__main__":
    if not _HAVE_OTEL:
        print("OpenTelemetry not installed — run `pip install -r requirements.txt`.")
        print("Running the agent untraced so you can still see it work:\n")
        print(run_traced_agent("Explain what a session-level agent trace is."))
    else:
        print("Running traced agent — spans below (one session, four child spans):\n")
        out = run_traced_agent("Explain what a session-level agent trace is.")
        # give the BatchSpanProcessor time to flush console output
        trace.get_tracer_provider().force_flush()
        print("\nFinal answer:", out)
