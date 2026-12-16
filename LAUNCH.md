# LAUNCH: Kaho-Karo, from "go" to submit

Written Tue 15 Dec 2026, ~7:30 PM IST. Base model **Qwen/Qwen3.5-4B**, thinking off (Llama-3.2-3B is deprecated on AutoScientist; see NOTES.md, Sat 12 Dec).
Run everything from this folder with the venv: `source .venv/bin/activate`. `ADAPTION_API_KEY` is in `.env` (never commit it).
Every step that spends credits is marked **SPENDS**. Log each one in CREDITS.md (estimate, actual, balance after) before moving on.

## Credit caps (total 1,250; check the balance in the Adaption app first)

| Line | Cap | Free estimate | Stop rule |
|---|---|---|---|
| Expand pilot (hi, 192 rows) | 2 | 2 | stop if < 90% literal values kept or any Devanagari in completions |
| Lean Expand (hi/mr/bn/ta on seed_3k) | <= 70 | 32 (Sat 12 Dec) | stop if an estimate prints more than the table below |
| AutoScientist run 1 (max_iterations 1) | <= 650 | none: no API quote exists, read it on the app's launch screen | do not launch if the app quote is over 650 |
| Visualize | <= 60 | none (app only, not in SDK 0.20/0.21) | stop at 60 |
| Reserve | >= 468 | - | untouched until the trained model is evaluated |

## 0. Local baseline (free, needs a ~2.5 GB download)

```bash
python eval.py run --data kaho_bench --model mlx-community/Qwen3.5-4B-MLX-4bit --tag kb-qwen35-4b-4bit
python eval.py score --data kaho_bench --tag kb-qwen35-4b-4bit
```
[Guess] on the exact repo name; check it on huggingface.co/mlx-community first. eval.py turns thinking off for any model id containing "qwen". Add the number to results.md. BFCL-Hi on the same base: `python eval.py run --model ... --tag qwen35-4b-4bit --per-cat 120` (441-item sample, ~1 h [Guess]).

## 1. Expand pilot (SPENDS 2)

```bash
python expand_pilot.py                 # estimate again, prints credits; must say 2
python expand_pilot.py --go            # translate 192 rows to Hindi, download, run check_expand.py
```
Pass: check_expand.py reports >= 90% literal values kept. Fail: stop and tell Amartya.

## 2. Lean Expand (SPENDS ~32, cap 70)

One run per language, because each has its own sample rate. Each run re-uploads seed_3k (free) and prints its estimate first.

| Lang | Rate | Estimate (Sat 12 Dec) |
|---|---|---|
| hi | 0.5 | 14 credits, 1,323 rows |
| mr | 0.25 | 7, 662 |
| bn | 0.25 | 7, 662 |
| ta | 0.15 | 4, 397 |

```bash
python expand_pilot.py --tag lean_hi --seed data/seed_3k.csv --languages hi --sample-rate 0.5      # estimate only
python expand_pilot.py --tag lean_hi --seed data/seed_3k.csv --languages hi --sample-rate 0.5 --go
python expand_pilot.py --tag lean_mr --seed data/seed_3k.csv --languages mr --sample-rate 0.25 --go
python expand_pilot.py --tag lean_bn --seed data/seed_3k.csv --languages bn --sample-rate 0.25 --go
python expand_pilot.py --tag lean_ta --seed data/seed_3k.csv --languages ta --sample-rate 0.15 --go
```
Run each without `--go` first if the balance or the price may have changed. Output: `data/expand_lean_{hi,mr,bn,ta}.csv`, each checked by check_expand.py.

## 3. Romanize and build the training set (free)

```bash
python romanize.py --expanded data/expand_lean_hi.csv --frac 0.5 --out data/expand_lean_hi_latn.csv
python romanize.py --expanded data/expand_lean_mr.csv --frac 0.5 --out data/expand_lean_mr_latn.csv
python romanize.py --expanded data/expand_lean_bn.csv --frac 0.5 --out data/expand_lean_bn_latn.csv
python build_train.py --seed data/seed_3k.csv --out data/train_lean.jsonl --expanded \
  data/expand_lean_hi.csv data/expand_lean_mr.csv data/expand_lean_bn.csv data/expand_lean_ta.csv \
  data/expand_lean_hi_latn.csv data/expand_lean_mr_latn.csv data/expand_lean_bn_latn.csv
python train_launch.py plan --train data/train_lean.jsonl     # must print "format check: OK"
```
Eyeball 20 romanized rows. Expected size: ~7,000 train rows plus a ~5% dev split [Guess, from the estimates above].
Checked Tue 15 Dec: rows from build_train.py rendered through Qwen3.5's own chat template with thinking off: the generation prompt ends in an empty think block and the training target follows it exactly (500 of 500 rows).

## 4. Upload and launch AutoScientist (SPENDS, cap 650)

```bash
python train_launch.py upload --train data/train_lean.jsonl                 # free; prints dataset_id
python train_launch.py recommend --dataset-id DS                            # free; launches nothing
```
Then open the Adaption app, start the same run (Qwen/Qwen3.5-4B, SFT, LoRA, max_iterations 1, 0 augmentation) up to the launch screen, screenshot the quote into quote_shots/, and **stop**. Over 650: do not launch.
Amartya only, after the quote:
```bash
python train_launch.py launch --dataset-id DS --i-approve-spend
```
`--base llama` gives the old Llama config, which the API now rejects.

## 5. Visualize (SPENDS, cap 60)

App only. Run it on the lean Expand dataset; take screenshots into `docs/`; write each finding with the row ids it points to, and what changed because of it, in SUBMISSION.md. It is a judged criterion.

## 6. Eval the trained model (free, local)

1. Download the LoRA adapter from the run page [Guess on format: likely a PEFT adapter].
2. Merge into Qwen/Qwen3.5-4B and convert for mlx (`mlx_lm.convert --hf-path merged/ --mlx-path runs/qwen-kaho-mlx -q` for 4-bit) [Guess on the exact merge route].
3. ```bash
   python eval.py run --data kaho_bench --model runs/qwen-kaho-mlx --tag kb-qwen-kaho
   python eval.py run --model runs/qwen-kaho-mlx --tag qwen-kaho --per-cat 120
   ```
4. Compare with the base (step 0) and translate-first (54.00 on Kaho-Bench) in results.md. Pick the checkpoint by AST score, not win rate.

## 7. Release (free)

1. Rename everywhere: the Llama-first naming rule no longer applies. Suggested name **Qwen3.5-4B-Kaho-Karo**. Check Qwen3.5's licence on its HF page and copy its terms [Guess: Apache-2.0].
2. Update MODEL_CARD.md, README.md and SUBMISSION.md: replace every Llama reference and every TBD from the run logs.
3. Hugging Face (Amartya logs in: `hf auth login`):
   ```bash
   hf upload <hf-user>/Qwen3.5-4B-Kaho-Karo merged/ .
   hf upload <hf-user>/Qwen3.5-4B-Kaho-Karo MODEL_CARD.md README.md
   ```
4. Kaggle (Amartya puts the API token in `~/.kaggle/kaggle.json`): `kaggle models create` then `kaggle models instances create` from the same `merged/` folder [Guess on exact flags; check `kaggle models -h`].
5. Make the repo public and pick its licence (Apache-2.0 suggested). Submit on HackCulture by Wed 16 Dec 10 PM; hard close Thu 17 Dec 11:59 PM. No edits after submit.
