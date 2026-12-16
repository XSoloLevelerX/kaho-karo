# PROGRESS: Adaption (Kaho-Karo)

Updated Tue 15 Dec, ~7:35 PM IST from the project thread: zero-credit launch prep for Qwen/Qwen3.5-4B (LAUNCH.md). Still 0 credits spent, nothing launched, nothing committed. Previous update Sat 12 Dec, 3:10 AM. Times are IST. Update this file after every work block.
Sessions seen: Cursor/Claude Code sessions in this folder (they write NOTES.md and the folder CLAUDE.md), plus the project thread.

## Decision

- Thu 10 Dec, 4:20 AM: Amartya chose GO with Kaho-Karo. Gate part 1 counts as passed (31.19 vs 33.8; inside the council's +/- 4 band, 95% CI +/- 1.9). Niyam only if the quote is over 500 credits even at 12k rows, or Expand keeps under 90% of values.

## Done

- eval.py on the official BFCL checker; BFCL-Hi is public (2,251 items); scorer sanity check done
- Mon 7 Dec 8:15 PM: Llama-3.2-3B full BFCL-Hi run 31.19 (gate part 1, accepted Thu 10 Dec)
- Mon 7 Dec 9:20 PM: Gemma-3-4B 4-bit translate-first 47.06 on a 441-item sample (gate part 4: PASS, under 58)
- results.md with the gate table and error analysis (57% of AST failures put Hindi in args; 583/875 irrelevance failures are spurious calls)
- Fri 11 Dec night: ADAPTION_API_KEY in .env (gitignored). Sat 12 Dec 2:30 AM: free Expand estimates (pilot 2, full 121 credits)
- Expand audit script (check_expand.py), QUOTE.md, private repo XSoloLevelerX/kaho-karo, rules rechecked Thu 10 Dec
- Thu 10 Dec 5:30 AM: **6,000 English seed rows** `data/seed_6k.csv` (gen_data.py v2): 43 functions over travel, payments, bills, govt, utilities, finance, shopping; 3-4 phrasings each; lakh/crore/₹/IFSC/PIN/vehicle-number values; per-row "today"; 1,018 no-call rows (449 chit-chat + 569 hard negatives = function not offered); 489 parallel rows; ~25% rows with renamed functions; 5,357 distinct queries (max 3 repeats). Validator: 0 problems (every call parses, offered function, required args, enums, types, ASCII values). Pilot re-cut to the same distribution (`data/seed_pilot.csv`, 200 rows)
- `expand_pilot.py --tag`: same script does the pilot and the full Expand; uploads each distinct query once
- `build_train.py`: seed + Expand output -> `data/train.jsonl` (prompt = [system BFCL tool prompt + today's date, user], completion from the seed, never from Expand) + fixed dev split `data/train_dev.jsonl` (288 seed rows + their translations) for picking checkpoints by our own AST score. English-only: 5,712 train rows, mean 639 tokens (p95 894, max 1,031, Llama tokenizer)
- `train_launch.py`: `plan` / `upload` / `recommend` (derived hyperparams, no launch) / `launch` (refuses without `--i-approve-spend`). Config: Llama-3.2-3B-Instruct, SFT, chat format, LoRA, 0 augmentation, max_iterations 2. SDK 0.20.0 has no AutoScientist cost estimate, so the quote still comes from the app
- **Kaho-Bench** `data/kaho_bench/` (kaho_bench.py): 150 items on 13 held-out functions (health, agriculture, education; asserted no overlap with training functions): 100 single-call (24 simple, 76 multiple), 10 parallel, 40 no-call (20 chit-chat, 20 hard negatives). Langs: hi-Latn 79, hi-Deva 33, mr 17, bn 14, ta-Latn 7. Today fixed at Mon 14 Dec 2026. Self-check: all ground truths pass the official checker; Hindi-script values and wrong enums fail it. eval.py `--data kaho_bench` with per-language scores; BFCL-Hi re-score unchanged (31.19)
- Thu 10 Dec 5:50 AM: Kaho-Bench baselines (all 150): Llama-3.2-3B **42.00**, Gemma-3-4B 4-bit translate-first **54.00** (results.md). Translate-first drops relative-date words in romanized Hindi; Llama puts Indic script in args
- Thu 10 Dec 6:30 PM: **`romanize.py`** (item 4 decided: local, free). Latin copies of hi/mr/bn Expand rows ("kal gaya se patna ki tren buk karo"): final and medial schwa deletion, anusvara n/m/ng, candra o, Bengali b; only Indic words change, so Latin values (BSNL, Dolo 650) stay as typed. Tamil skipped (library output unusable). Tested end to end on a fake Expand file through build_train.py (hi-Latn/mr-Latn/bn-Latn rows, completions from seed)
- Thu 10 Dec 6:30 PM: release drafts with TBD only where a run log is missing: `MODEL_CARD.md` (HF frontmatter, name **Llama-3.2-3B-Kaho-Karo**: Llama 3.2 licence 1.b.i requires "Llama" first in the name, "Built with Llama" and a licence copy, checked on the HF LICENSE.txt), `README.md` (results table, mermaid pipeline diagram, full reproduce commands checked against each script's --help, file table), `SUBMISSION.md` (idea description, Adaption usage, rubric map, links)

- Tue 15 Dec, 7:35 PM: **base switched to Qwen/Qwen3.5-4B** in train_launch.py (default `--base qwen`; `--base llama` keeps the old, now-rejected Llama config), max_iterations 1 per PLAN.md, idempotency key per base, `--train` picks the JSONL. `plan` now runs a format check ([system, user] prompt with date line, ASCII completion, call list parses): data/train.jsonl 5,712 rows OK, train_dev 288 OK. 500 rows rendered through Qwen3.5's cached chat template with thinking off: generation prompt ends in the empty think block and the target follows exactly. build_train.py needed no change (model-agnostic; thinking-off handled in eval.py and the template)
- Tue 15 Dec: free quotes. Lean Expand: 32 credits (from Sat 12 Dec; not re-run, it would only re-upload the same data). AutoScientist: still no estimate endpoint (latest SDK on PyPI is 0.21.0, checked Tue 15 Dec), so the quote must come from the app. Visualize: not in the SDK, app only
- Tue 15 Dec: **LAUNCH.md**: exact commands from baseline to HF/Kaggle upload, with credit caps and stop rules

## In progress

- AutoScientist run 1 training (launched Tue 15 Dec ~11:12 PM IST). Run id/status: see NOTES.md

- Tue 15 Dec 7:10-9:35 PM: **Qwen3.5-4B 4-bit Kaho-Bench baseline 49.33** (results.md). Expand pilot 2 credits (107/107 kept). Lean Expand hi 14, mr 7, bn 7, ta 4 credits (99.9 / 100 / 99.8 / 100% literal values kept); two 429 rate-limit waits (~2 launches/hour [Guess]). romanize.py danda fix. **data/train_lean.jsonl 7,172 rows** (en 2,863, hi 1,265, hi-Latn 631, mr 688, mr-Latn 342, bn 665, bn-Latn 330, ta 388) + 343 dev, format check OK, uploaded free as **dataset ee5b3ea3-34eb-44a9-b2fc-64601364193e**. recommend: LoRA r16/alpha32, lr 1e-5, 1 epoch, cosine. **34 credits spent in all** (CREDITS.md)
## Remaining, in order (commands in LAUNCH.md)

1-4. Done Tue 15 Dec (see Done)
5. Done: AutoScientist LAUNCHED Tue 15 Dec ~11:12 PM in the app on dataset ee5b3ea3-34eb-44a9-b2fc-64601364193e (Qwen/Qwen3.5-4B, SFT, LoRA r16/a32 all-linear, 1 epoch, lr 1e-5 cosine, 0 aug). 0 credits (free-month voucher); balance 1,216
6. Visualize in the app (cap 60), findings linked to rows in SUBMISSION.md
7. Eval the trained model vs base and translate-first; update results.md
8. Rename to Qwen3.5-4B-Kaho-Karo in MODEL_CARD/README/SUBMISSION (they still say Llama), HF + Kaggle upload, repo public
9. Submit on HackCulture by Wed 16 Dec, 10 PM; hard close Thu 17 Dec, 11:59 PM. No edits after submit

Timing risk: training run length on AutoScientist is unknown [Guess]. If it isn't launched by Wed 16 Dec morning, a trained model plus eval before Thu 17 Dec 11:59 PM is unlikely.

## Rules (official page, checked Thu 10 Dec)

- Window Thu 10 Dec 6 PM to Thu 17 Dec 11:59 PM IST. Solutions cannot be modified once submitted.
- Submit: idea description, Kaggle and Hugging Face links (open weights on both), repo, model card, documentation, reproducible results.
- Judged on: improvement over baseline; quality and originality of the adapted dataset; real-world impact; use of Adaptive Data, AutoScientist AND Visualize; open release quality.
- Credits: 1,000 + 250, no more given. Judging 18-19 Dec, top 10 on 19 Dec, winners 21 Dec.
- Source: https://hackculture.io/hackathons/adaptive-intelligence-challenge

## Risks

- Gate parts 2 and 3 are a day late. If training doesn't launch by Fri 11 Dec 9 PM, it can't finish before Mon 14 Dec, leaving one day for eval (BFCL-Hi alone is ~3.3 h) before the Tue 15 Dec freeze [Guess].
- Demo-ready Fri 11 Dec has slipped: no trained model yet.
- Visualize not used yet; it is a judged criterion.
- Page says "aimed at working professionals" (open globally). Students not excluded [Guess].

## Needs Amartya

- **Now, Tue 15 Dec:** type "go" for (a) the Qwen3.5-4B 4-bit MLX download for the baseline, (b) Expand pilot 2 credits + lean Expand ~32 credits. Check the credit balance in the app
- **Before launch:** screenshot the AutoScientist quote in the app (Qwen/Qwen3.5-4B, SFT, LoRA, max_iterations 1, ~7k rows). Do not launch if over 650. Then run `python train_launch.py launch --dataset-id DS --i-approve-spend` yourself. Aim Wed 16 Dec, 10 AM
- Kaho-Bench spot-check of ~20 items (still open from Fri 11 Dec)
- Logins for release: HF write token (`.venv/bin/hf auth login`, or sign in at huggingface.co in Chrome); Kaggle API token saved as ~/.kaggle/kaggle.json (kaggle.com > Settings > Create New Token). By Wed 16 Dec, 6 PM
- Pick the code licence (Apache-2.0 suggested) and make the repo public before submit. By Wed 16 Dec, 9 PM
- Commit the uncommitted work after review (build_train.py, eval.py, gen_data.py, train_launch.py, LAUNCH.md, CREDITS.md, PLAN.md, contam.py, notes)
