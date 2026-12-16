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

## Sat 12 Dec, ~2:05 AM IST: Expand credit estimates (estimate only, 0 credits spent)
- Raw CSV upload is free (docs_cache: only document extraction costs credits); `translate(..., estimate=True)` is free. Neither run used `--go`.
- Pilot: `python expand_pilot.py` -> 200 seed rows, 192 distinct queries, hi only, sample 1.0: **2 credits for 192 new rows**. Source dataset `b528f91f-7385-4a5d-bac1-f39615c25aaa`.
- Full: `--tag full --seed data/seed_6k.csv --sample-rate 0.25 --languages hi bn ta te mr gu kn ml pa` -> 6000 seed rows, 5357 distinct queries: **121 credits for 12,054 new rows**. Source dataset `a2994113-bf91-42e6-a0d1-dc802cf08827`.
- Rate is ~1 credit per 100 new rows. Translation is far under the 500-credit gate line; training cost is still unquoted (SDK has no training estimate).
- Credit balance: SDK 0.20.0 has no balance/credits endpoint; check the app.
- No errors.

## Sat 12 Dec, ~2:10 AM IST: AutoScientist model list + training price check (read-only, 0 credits spent)
- Calls made: `client.autoscientist.list_models()` (GET /autoscientist/models), deprecated alias `client.training_models.list()`, `client.datasets.list()`, and `client.autoscientist.recommend_hyperparams(...)` on the pilot dataset `b528f91f-...` (documented "Nothing is launched"). No create, no upload, no `--go`.
- **Llama-3.2-3B-Instruct is NOT allowed.** Not in the list, and recommend returns 400: `Model "meta-llama/Llama-3.2-3B-Instruct" is deprecated and can no longer be used for finetuning.` So `train_launch.py launch` as written (RUN["model"]) would fail. The GO plan and its 33.8 BFCL-Hi baseline are built on a model we cannot train.
- API models (17): google/gemma-3-4b-pt (sft only), google/gemma-4-31B-it, google/gemma-4-31B-it-VLM, openai/gpt-oss-120b, openai/gpt-oss-20b, meta-llama/Llama-3.3-70B-Instruct-Reference, meta-llama/Llama-4-Scout-17B-16E-Instruct, mistralai/Mixtral-8x7B-Instruct-v0.1, nvidia/Nemotron-3-Nano-Omni-30B-A3B-Reasoning-BF16, nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-BF16, Qwen/Qwen3-4B-Base, Qwen/Qwen3.5-122B-A10B, Qwen/Qwen3.5-2B, Qwen/Qwen3.5-4B, Qwen/Qwen3.5-9B, Qwen/Qwen3.6-27B, Qwen/Qwen3.6-35B-A3B. Small ones (<=4B, lora+full): Gemma 3 4B PT, Qwen3 4B Base, Qwen3.5 2B, Qwen3.5 4B — the same four the app's Tiny AutoScientist shows. Smallest instruct-ish option with reasoning traces: Qwen3.5-2B / 4B.
- Default pick when `model` is omitted (192-row pilot): **Qwen/Qwen3.5-2B**. Recommended hyperparams for Qwen3.5-4B and 2B are identical: LoRA r16/alpha32, 1 epoch, lr 5e-5, batch max, linear schedule, warmup 0.03, train_on_inputs false.
- **No training price path.** SDK 0.20.0 and 0.21.0 (downloaded to scratch, venv not upgraded) have no estimate/dry_run/quote on autoscientist; AutoscientistRun has no credit/cost field; only `voucher` on create. 0.21.0 only adds `alignment_dpo_fraction` and changes default target_win_rate (0.7 small, 0.8 larger Gemma, 0.9 other larger). Training quote must come from the app.
- Implication [Guess]: switch the base to Qwen3.5-4B or Qwen3.5-2B, re-run the BFCL-Hi baseline (eval.py) on that base so before/after compares like with like, and update RUN["model"], MODEL_CARD.md, README, SUBMISSION.md. Needs Amartya's call.

## Sat 12 Dec, ~3:10 AM IST: free prep for the council plan (0 credits spent, nothing launched, no model download)
- PLAN.md saved from the relay. Still waiting on Amartya's own "go" for the bf16 download and any credits.
- Completions: seed_6k 6,000/6,000 ASCII; train.jsonl 5,712 and train_dev.jsonl 288 rows all ASCII and byte-equal to the seed completion for their row_id (0 mismatches, 0 missing ids).
- Prompt parity: build_train.messages() == eval.messages_for() for simple, multiple, parallel and irrelevance items (same BFCL system prompt + date line + user turn).
- Qwen3.5 thinking: its chat template opens `<think>\n` after the generation prompt unless `enable_thinking=False`, which prefills `<think>\n\n</think>\n\n`. A final assistant turn with no reasoning is rendered with that same empty block, so SFT targets and eval line up when eval runs with thinking off. eval.py now passes `enable_thinking=False` for any model id containing "qwen" (call step and translate-first step). build_train.py has `--empty-think` (off by default) to write the block into completions explicitly; it's a no-op under this template. [Guess] that AutoScientist trains with the model's own chat template; check the first iteration's samples.
- gen_data.py: new `--irrelevance-frac` and `--parallel-frac` flags (defaults unchanged, so seed_6k reproduces). The repeat cap makes the realised no-call share lower than the nominal one (6k: 0.20 nominal gave 17%), so seed_3k uses 0.28: `python gen_data.py --rows 3000 --out data/seed_3k.csv --irrelevance-frac 0.28 --parallel-frac 0.10` gives 789 no-call (26.3%: 344 chit-chat + 445 hard negatives), 304 parallel (10.1%), 2,645 distinct queries. Validator (parse, offered function, required args, enums, types, ASCII): 0 problems on seed_3k and seed_6k. BFCL-Hi has only 40 parallel-type items of 2,251 (1.8%).
- contam.py: 0 shared 13-grams (queries or function docs) between either seed and BFCL-Hi or Kaho-Bench. 2 function names shared with BFCL-Hi: `set_alarm` (13 BFCL-Hi item lines) and `get_weather_forecast` (4), generic names with no shared doc text. Table appended to results.md.
- Lean Expand estimate (free): seed_3k uploaded raw as `d69dd7ae-7ab0-45fe-abd9-74638763baf8` (2,645 rows). hi 0.5 = 14 credits / 1,323 rows; mr 0.25 = 7 / 662; bn 0.25 = 7 / 662; ta 0.15 = 4 / 397. **Total 32 credits for 3,044 new rows** (cap 70). Logged in CREDITS.md with the budget.
- Balance: `get_preprocessing_credits` has `available_credits`, but returns 400 for CSV datasets. Read the balance in the app.
- Qwen/Qwen3.5-4B is accepted by recommend_hyperparams (checked 2:10 AM).

## Tue 15 Dec, ~7:35 PM IST: zero-credit launch prep (project thread; 0 credits, no download, nothing committed)
- train_launch.py: `--base qwen` (default, Qwen/Qwen3.5-4B) or `--base llama`; max_iterations 1; idempotency key includes the base; `--train` path; `plan` prints a format check. data/train.jsonl 5,712 OK, train_dev 288 OK.
- Qwen3.5 chat template (cached chat_template.jinja, rendered with jinja2, enable_thinking=False) on 500 train rows: the generation prompt ends in `<think>\n\n</think>\n\n` and the rendered assistant turn starts with the exact completion. So prompts and targets line up without `--empty-think`.
- Quotes: latest adaption SDK on PyPI is 0.21.0; still no AutoScientist estimate; Visualize is not in the SDK. Lean Expand estimate stays 32 credits (Sat 12 Dec). Nothing re-uploaded.
- mlx-lm 0.32.2 in the venv has qwen3_5 support. Baseline not run: model weights are not downloaded (only tokenizer config and chat template in the HF cache); waiting on Amartya's OK.
- LAUNCH.md written. Note: expand_pilot.py takes one sample rate per run, so the lean Expand is four runs (one per language).

- Tue 15 Dec 11:20 PM IST: AutoScientist run `b4510675-be76-4b81-863a-02019261e470` (Qwen/Qwen3.5-4B, instruction) status running, 0/3 iterations, target win rate 0.7, created 17:42 UTC. The app set **max_iterations 3**, not the 1 we planned; cost 0 (voucher). Read-only check: `python release.py status`. Artifact format unknown until download_available; release.py to-mlx assumes a PEFT adapter (adapter_config.json + adapter_model.safetensors) and check-mlx verifies every tensor by name and shape on mlx-community/Qwen3.5-4B-MLX-4bit (tested on a mock adapter: 176/176 mapped, prefix language_model.model, q_proj out 8192).
