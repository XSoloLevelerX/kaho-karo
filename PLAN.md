# Kaho-Karo plan (council-reviewed, Sat 12 Dec 2026)

Saved from the project assistant's relay at ~3 AM IST, Sat 12 Dec. Not yet confirmed by Amartya in his own words. Base model: Qwen/Qwen3.5-4B (Llama-3.2-3B is deprecated on AutoScientist; see NOTES.md).

## Free steps (0 credits) — done Sat 12 Dec, see NOTES.md
1. Every completion in data/train.jsonl and seed_6k.csv is ASCII-only and byte-for-byte from the seed.
2. Training prompt (system + user turn) matches what eval.py sends; thinking off for Qwen is explicit (eval.py `enable_thinking=False`; build_train.py `--empty-think`).
3. gen_data.py: no-call ~25%, ~10% parallel rows; 3,000-row English seed data/seed_3k.csv for the lean set; validator re-run.
4. contam.py: 13-gram and function-name overlap of seeds vs BFCL-Hi and Kaho-Bench; counts in results.md.
5. Free API calls: recommend_hyperparams for Qwen/Qwen3.5-4B; free translate estimate for the LEAN Expand (hi 0.5, mr 0.25, bn 0.25, ta 0.15 on seed_3k). Logged in CREDITS.md.
6. Budget in CREDITS.md: pilot 2, lean Expand <= 70, AutoScientist run 1 <= 650 at max_iterations 1, Visualize <= 60, reserve >= 468 untouched until the Monday eval.

## After Amartya types "go" in the thread (in order)
1. Download mlx-community/Qwen3.5-4B-MLX-bf16; smoke test (thinking off); Kaho-Bench baseline; BFCL-Hi 441-item sample; then full BFCL-Hi overnight.
2. Expand pilot `--go` (2 credits). Stop if < 90% literal values kept or any Devanagari in completions.
3. Lean Expand `--go`.
4. romanize; build_train; upload; recommend.
5. Do NOT launch training. Stop and report the train set size and config.

Blackout: Sat 12 Dec 6 PM to Sun 13 Dec 7 PM IST is HackerRank only.
