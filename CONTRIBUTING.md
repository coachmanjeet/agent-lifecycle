# Contributing

New examples are welcome — most of all in **eval, observe, trust, and optimize**, where good runnable references barely exist.

## The bar every example must clear
1. **Runs in ≤3 commands** — clone, install, run. No hidden setup.
2. **No-key mock fallback** — it must run and produce visible output *before* the user adds any API key. Use a deterministic mock provider (see `02-eval/.../llm_client.py`).
3. **Provider-agnostic** — Claude / GPT / Gemini / local should be a config change, not a rewrite.
4. **Right lifecycle folder** — put it under the stage it serves (`01-build` … `05-optimize`).
5. **Self-contained** — original work with full source in its own folder, plus a short README: what it is, how to run it, how to make it yours.

## Adding a example
1. Create `0X-stage/your_example_name/`.
2. Include `README.md`, `requirements.txt`, a `.env.example`, and runnable code.
3. Verify the no-key run works, then verify a real-provider run.
4. Link it from the stage README and the root README table.

## Style
Small, readable, honest. A example that does one thing clearly beats one that does five things you have to reverse-engineer.
