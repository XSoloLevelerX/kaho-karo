# PROGRESS: Adaption (Kaho-Karo)

Updated Thu 10 Dec, 6:30 PM IST (key-free block: romanizer, model card, README, submission draft). API key still missing at 5:48 PM. Times are IST. Update this file after every work block.
Sessions seen: Cursor/Claude Code sessions in this folder (they write NOTES.md and the folder CLAUDE.md), plus the project thread.

## Decision

- Thu 10 Dec, 4:20 AM: Amartya chose GO with Kaho-Karo. Gate part 1 counts as passed (31.19 vs 33.8; inside the council's +/- 4 band, 95% CI +/- 1.9). Niyam only if the quote is over 500 credits even at 12k rows, or Expand keeps under 90% of values.

## Done

- eval.py on the official BFCL checker; BFCL-Hi is public (2,251 items); scorer sanity check done
- Mon 7 Dec 8:15 PM: Llama-3.2-3B full BFCL-Hi run 31.19 (gate part 1, accepted Thu 10 Dec)
- Mon 7 Dec 9:20 PM: Gemma-3-4B 4-bit translate-first 47.06 on a 441-item sample (gate part 4: PASS, under 58)
- results.md with the gate table and error analysis (57% of AST failures put Hindi in args; 583/875 irrelevance failures are spurious calls)
- Expand audit script (check_expand.py), QUOTE.md, private repo XSoloLevelerX/kaho-karo, rules rechecked Thu 10 Dec
- Thu 10 Dec 5:30 AM: **6,000 English seed rows** `data/seed_6k.csv` (gen_data.py v2): 43 functions over travel, payments, bills, govt, utilities, finance, shopping; 3-4 phrasings each; lakh/crore/₹/IFSC/PIN/vehicle-number values; per-row "today"; 1,018 no-call rows (449 chit-chat + 569 hard negatives = function not offered); 489 parallel rows; ~25% rows with renamed functions; 5,357 distinct queries (max 3 repeats). Validator: 0 problems (every call parses, offered function, required args, enums, types, ASCII values). Pilot re-cut to the same distribution (`data/seed_pilot.csv`, 200 rows)
- `expand_pilot.py --tag`: same script does the pilot and the full Expand; uploads each distinct query once
- `build_train.py`: seed + Expand output -> `data/train.jsonl` (prompt = [system BFCL tool prompt + today's date, user], completion from the seed, never from Expand) + fixed dev split `data/train_dev.jsonl` (288 seed rows + their translations) for picking checkpoints by our own AST score. English-only: 5,712 train rows, mean 639 tokens (p95 894, max 1,031, Llama tokenizer)
- `train_launch.py`: `plan` / `upload` / `recommend` (derived hyperparams, no launch) / `launch` (refuses without `--i-approve-spend`). Config: Llama-3.2-3B-Instruct, SFT, chat format, LoRA, 0 augmentation, max_iterations 2. SDK 0.20.0 has no AutoScientist cost estimate, so the quote still comes from the app
- **Kaho-Bench** `data/kaho_bench/` (kaho_bench.py): 150 items on 13 held-out functions (health, agriculture, education; asserted no overlap with training functions): 100 single-call (24 simple, 76 multiple), 10 parallel, 40 no-call (20 chit-chat, 20 hard negatives). Langs: hi-Latn 79, hi-Deva 33, mr 17, bn 14, ta-Latn 7. Today fixed at Mon 14 Dec 2026. Self-check: all ground truths pass the official checker; Hindi-script values and wrong enums fail it. eval.py `--data kaho_bench` with per-language scores; BFCL-Hi re-score unchanged (31.19)
- Thu 10 Dec 5:50 AM: Kaho-Bench baselines (all 150): Llama-3.2-3B **42.00**, Gemma-3-4B 4-bit translate-first **54.00** (results.md). Translate-first drops relative-date words in romanized Hindi; Llama puts Indic script in args
- Thu 10 Dec 6:30 PM: **`romanize.py`** (item 4 decided: local, free). Latin copies of hi/mr/bn Expand rows ("kal gaya se patna ki tren buk karo"): final and medial schwa deletion, anusvara n/m/ng, candra o, Bengali b; only Indic words change, so Latin values (BSNL, Dolo 650) stay as typed. Tamil skipped (library output unusable). Tested end to end on a fake Expand file through build_train.py (hi-Latn/mr-Latn/bn-Latn rows, completions from seed)
- Thu 10 Dec 6:30 PM: release drafts with TBD only where a run log is missing: `MODEL_CARD.md` (HF frontmatter, name **Llama-3.2-3B-Kaho-Karo**: Llama 3.2 licence 1.b.i requires "Llama" first in the name, "Built with Llama" and a licence copy, checked on the HF LICENSE.txt), `README.md` (results table, mermaid pipeline diagram, full reproduce commands checked against each script's --help, file table), `SUBMISSION.md` (idea description, Adaption usage, rubric map, links)

## In progress

- (none)

## Remaining, in order

1. Gate part 3: Expand pilot. `python expand_pilot.py` (estimate), then `--go` (~2 credits [Guess]). Keeps >= 90% literal values. Needs API key. Thu 10 Dec, 4 PM
2. Gate part 2: training quote <= 500 credits (app launch screen, numbers in QUOTE.md; rows now ~19.5k, mean ~640 tokens English). Thu 10 Dec, 4 PM. Over 500: cut to 12k rows and re-quote
3. Full Expand: `python expand_pilot.py --tag full --seed data/seed_6k.csv --sample-rate 0.25 --languages hi bn ta te mr gu kn ml pa` (estimate first; ~135 credits [Guess] is over the 10-credit ask line, so it needs Amartya's OK), then `check_expand.py`, then first Visualize findings linked to rows. Thu 10 Dec, 11 PM
4. Romanized rows (code done): after the full Expand, `python romanize.py --expanded data/expand_full.csv --frac 0.5 --out data/expand_full_latn.csv`, eyeball 20 rows. Thu 10 Dec, 11 PM
5. `python build_train.py --expanded data/expand_full.csv data/expand_full_latn.csv`, `python train_launch.py upload`, `recommend`, inspect that the prompt arrays parsed as chat turns. Then STOP: Amartya approves the launch. Fri 11 Dec, 10 AM
6. Amartya spot-checks Kaho-Bench (20 random items, esp. mr/bn/ta). Fri 11 Dec, 11 PM
7. Sat 12 and Sun 13 Dec: HackerRank only. Adaption pauses
8. Download LoRA, merge, eval on BFCL-Hi (~3.3 h on the M4) and Kaho-Bench vs base and translate-first; pick the checkpoint by our AST score on train_dev + BFCL-Hi, not win rate. Mon 14 Dec
9. Freeze. Fill every TBD in MODEL_CARD.md, README.md, SUBMISSION.md from run logs; HF + Kaggle open weights (ship the Llama 3.2 LICENSE with them); Visualize screenshots in docs/; repo public. Tue 15 Dec (clashes with QNX submit 8 PM)
10. Final rubric check, submission text to Amartya by Wed 16 Dec 6 PM; Amartya submits on HackCulture by Wed 16 Dec, 10 PM. No edits after submit. Hard close Thu 17 Dec, 11:59 PM

## Rules (official page, checked Thu 10 Dec)

- Window Thu 10 Dec 6 PM to Thu 17 Dec 11:59 PM IST. Solutions cannot be modified once submitted.
- Submit: idea description, Kaggle and Hugging Face links (open weights on both), repo, model card, documentation, reproducible results.
- Judged on: improvement over baseline; quality and originality of the adapted dataset; real-world impact; use of Adaptive Data, AutoScientist AND Visualize; open release quality.
- Credits: 1,000 + 250, no more given. Judging 18-19 Dec, top 10 on 19 Dec, winners 21 Dec.
- Source: https://hackculture.io/hackathons/adaptive-intelligence-challenge

## Risks

- Demo-ready Fri 11 Dec will likely slip [Guess]. If training doesn't launch by Fri morning, the next window is Mon 14 Dec.
- Visualize not used yet; it is a judged criterion.
- Page says "aimed at working professionals" (open globally). Students not excluded [Guess].

## Needs Amartya

- Adaption API key in `.env` as `ADAPTION_API_KEY` (hackathon credits only, no top-ups). Then run `set -a; . ./.env; set +a; python expand_pilot.py` and paste the estimate. By Thu 10 Dec, 12 PM
- Screenshot the AutoScientist launch-screen quote with the QUOTE.md numbers (Llama-3.2-3B-Instruct, SFT, LoRA, ~19.5k rows, ~650 tokens/row, 2 iterations, 0 augmentation). Do NOT launch. By Thu 10 Dec, 12 PM
- OK to spend ~135 credits [Guess; exact number comes from the estimate] on the full Expand (9 languages, sample_rate 0.25). By Thu 10 Dec, 6 PM
- Kaho-Bench provenance: items were drafted by Claude in a colloquial style, not collected from people. Spot-check ~20 items (fix any unnatural phrasing) so the README can say "drafted with an LLM, checked by the author". By Fri 11 Dec, 11 PM
- Approve the training launch (`python train_launch.py launch --dataset-id ... --i-approve-spend`) after the quote. By Fri 11 Dec, 10 AM
- Pick the code licence for the repo (suggest Apache-2.0; weights stay Llama 3.2 licence) and make the repo public before submit. By Tue 15 Dec, 9 PM
- Hugging Face and Kaggle logins (`huggingface-cli login`, Kaggle API token in ~/.kaggle/kaggle.json) for the weight upload. By Mon 14 Dec, 9 PM
