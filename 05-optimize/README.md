# ♻️ 5 · Optimize

The loop most repos pretend doesn't exist: production signal → eval set → a better next version. This is what turns a static agent into one that compounds.

**Planned examples**
- Feedback → eval signal — turn thumbs / edits / escalations into labeled examples that flow back into the section-2 golden set.
- Prompt / policy auto-tuning — use eval signal to propose and test the next version automatically.
- A-B rollout loop — ship v(n+1) only if it beats v(n) on the gate.

**Principles**
- **Close the loop:** observability (3) produces signal; eval (2) turns signal into a score; optimize (5) turns the score into the next version; build (1) ships it.
- **Never ship blind:** a new version must beat the current one on the committed eval baseline before it rolls out.
- **Data-driven, then RL-flavored:** start with simple feedback-to-dataset pipelines; graduate to reward-model / RL-style optimization once you have enough labeled signal.
