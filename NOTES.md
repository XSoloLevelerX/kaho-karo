# NOTES: Adaption (Kaho-Karo)

## Mon 7 Dec, ~3 AM IST: gate work
- BFCL-Hi is public (no gating, CC-BY-4.0). Real counts: irrelevance 875, multiple 1037, simple 258, relevance 41, parallel 16, parallel_multiple 24 = 2,251. (Council notes said 882/1053/18; the totals match, the split does not.)
- Hardware: M4, 16 GB. Llama-3.2-3B-Instruct bf16 via mlx-lm runs at ~3 s/item on simple, more on long multi-function prompts. Full run ~2 to 4 h. No hosted inference needed.
- No HF token needed: mlx-community mirrors are ungated.
- eval.py reuses bfcl_eval 2026.3.23 (system prompt, decoder, ast_checker). Scorer sanity check: feeding ground truth back scores 92 to 100% per category (misses are my crude GT-to-call converter, not the checker); "[]" passes all irrelevance, a fake call passes all relevance.
- Deviation from BFCL: max_tokens 512 (BFCL allows up to 4096). Only matters for rambling outputs.
- Smoke test outputs show the known failure: Hindi values copied into args (content='रात 9 बजे सो जाओ').
- Adaption docs: AutoScientist has NO public estimate flag; only datasets.* (adapt, translate, localize, augment) take estimate=True. Training quote must come from the app launch screen.
- Supported: meta-llama/Llama-3.2-3B-Instruct and google/gemma-3-4b-it, SFT/DPO, lora/full, min 1,000 rows, 20k recommended.
