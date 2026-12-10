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

## Mon 7 Dec, ~5:20 AM IST: gate block (in progress, no gate result yet)
- Scoring method check (a). The paper (arXiv 2508.19831 v2, Table 2) gives only one BFCL-Hi number per model (Llama-3.2-3B-Instruct 33.81). It does NOT state the aggregation, prompt vs FC mode, decoding or BFCL commit (Sec 3.5 says only "BFCL V2" + "AST methodology"). Dataset EVAL.md says "follow BFCL v2 methodology".
- BFCL v2-era code (gorilla commit 70d6722, 27 Aug 2024, bfcl/eval_checker/eval_runner_helper.py) computes live overall = item-weighted mean over all 6 live categories incl. relevance + irrelevance. Current bfcl_eval 2026.3.23 uses only the 4 AST categories. Our eval.py `weighted_all` = the v2 formula, so that is the number compared with 33.81. [Guess] NVIDIA used that formula; the paper does not say.
- Interim 27.6 (1203 items) covers only simple + multiple; irrelevance (875 items, 39% of the set) had not run, so it says nothing about the final score.
- (d) Gemma-3-4B translate-first: full 2,251-item run queued to start automatically when the Llama process exits (log runs_gemma_tf.log, tag gemma3-4b-tf). Same model translates, then calls.
- (c) expand_pilot.py written (adaption SDK 0.20.0, signatures checked): uploads the 200 seed queries raw, prints the translate estimate, spends only with --go, maps rows back via translation_join_id, runs check_expand.py. Needs ADAPTION_API_KEY. Audit self-test on the seed = 128/128.
- Limitation of (c): check_expand.py audits only literal values (IDs, PIN, mobile, numbers with >= 4 chars) = 128 of 440 argument values in the seed. Cities, dates, names are not audited (they are the canonicalisation the model learns). Say this openly in the write-up.

## Mon 7 Dec, 8:15 PM IST: Llama full run scored
- 2,251 items, 5.3 s/item, about 3.3 h on the M4. Overall (v2 formula) **31.19**, AST-only 27.79, unweighted 30.77. Paper 33.81. Outside +/- 2 by 0.6, inside the council's +/- 4.
- 526 of 925 AST failures have Devanagari in args. 583 of 875 irrelevance failures are spurious calls.
- The Gemma translate-first run queued at ~5 AM never started (the log stops at the model download). Restarted at 8:05 PM on 120 items per category (441 items) so it finishes before 11 PM.

## Mon 7 Dec, 9:20 PM IST: gate part (d) PASS
- Gemma-3-4B-it 4-bit (mlx-community/gemma-3-4b-it-4bit), translate-first, 441-item stratified sample: re-weighted 47.06 (< 58). bf16 download stalled twice, so 4-bit.
- Bug fixed: Gemma chat template crashed on items whose messages don't alternate (system folded into user + another user turn). eval.py now merges consecutive same-role turns.
- Gate so far: (a) 31.19 vs 33.8 +/- 2 = narrow miss (Amartya to decide; council band was +/- 4). (b) quote and (c) Expand still need Amartya.

## Thu 10 Dec, 4:20 AM IST: gate decision
- Amartya chose GO with Kaho-Karo. Part 1 (31.19 vs 33.8) accepted as reproduced: inside the council's +/- 4 band; paper's aggregation is unstated.
- Part 4 PASS (47.06). Parts 2 (quote) and 3 (Expand pilot) still need the API key and the app screenshot. Fallback to Niyam only if the quote stays over 500 at 12k rows or Expand keeps < 90%.
- Official page rechecked: Visualize use is a judged criterion; we haven't used it yet.

## Thu 10 Dec, ~5:40 AM IST: data block (no API key yet, nothing spent)
- gen_data.py v2 -> data/seed_6k.csv. Choices: 20% no-call rows because BFCL-Hi is 39% irrelevance and Llama fails 583/875 of them by calling anyway; half are hard negatives (real request, function withheld). ~25% renamed functions (camelCase, namespace, prefix) so the model reads docs, not names (Hammer idea from the council notes). Each English query used at most 3 times (duplicate rate is a data-quality stat Adaption looks at).
- Date bug fixed before generating: "next Saturday" was being written for the coming Saturday 4 days away; now "this/on <day>" for the coming one, "next <day>" only for +7.
- Docs (select-columns): a prompt cell may be a chat-turn JSON array, and SDK 0.20.0 `autoscientist.create` has `data_format="chat"` (default for raw). So training prompts keep the BFCL system turn separate, same as eval.py. [Guess] that raw-mode training applies it as system + user; check after `train_launch.py upload`.
- SDK 0.20.0 has `autoscientist.recommend_hyperparams` (no launch) but still no cost estimate for training.
- Kaho-Bench: 13 held-out functions (health, agriculture, education), 150 items, BFCL layout. Provenance: drafted by Claude, to be spot-checked by Amartya; say so in the README. Checker behaviour verified: case-insensitive, rejects Devanagari values and wrong enums.
- Kaho-Bench is ~60% romanized. Expand translate outputs native script only (ISO 639-1 codes), so romanized training rows need a separate step (open item 4 in PROGRESS.md).
