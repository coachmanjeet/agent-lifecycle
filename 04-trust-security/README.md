# 🛡️ 4 · Trust & Security

An agent that takes actions on behalf of users is an attack surface. This section treats safety as testable engineering, not a disclaimer.

**Planned examples**
- Prompt-injection red-team harness — a suite of attacks (instruction override, tool-result poisoning, exfiltration attempts) plus a score for how well the agent resists them.
- PII masking guardrail — detect and mask sensitive data on the way in and out of the agent.
- Policy gating — allow/deny agent actions against an explicit policy, with an audit trail.

**Principles**
- **Untrusted-by-default:** tool results, retrieved docs, and user content are data, not instructions.
- **Test it like evals:** injection resistance gets a golden set and a score, same as quality.
- **Fail closed:** when a guardrail is unsure, block and log rather than allow.
- **Auditable:** every gated decision should leave a trace (see section 3).
