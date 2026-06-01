# 🔬 2 · Eval

**The center of gravity of this repo.** If you only adopt one section, adopt this one. You cannot improve what you cannot measure, and "it looked good in the demo" is not measurement.

**Available**
- [Multi-Agent Trajectory Eval](multi_agent_trajectory_eval) — score final-answer correctness **and** trajectory quality, then gate a deploy on it.

**Planned**
- Single-agent eval harness — outcome + rubric scoring against a golden set.
- Pairwise / A-B eval — compare two agent versions head-to-head with a judge.
- Regression gating — block a deploy when scores drop vs a committed baseline.

**Principles**
- Score the **path**, not just the answer. For agents the two diverge, and the gap predicts how well the agent generalizes.
- Keep a **golden set** in version control. Treat it like tests.
- Every eval emits a **machine-readable scorecard** so the optimize loop (section 5) can read from it.
- Make the **gate** part of CI. A red eval should block a merge the same way a red unit test does.
