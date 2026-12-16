# Kaho-Karo

A LoRA fine-tune of Qwen3.5-4B that turns Hindi, Hinglish, Marathi, Bengali and Tamil requests into correct function calls for Indian services. Built for the Adaption Adaptive Intelligence Challenge.

- Model: Qwen3.5-4B-Kaho-Karo. Open weights (PEFT adapter + mlx adapter, Apache-2.0): https://github.com/XSoloLevelerX/kaho-karo/releases/tag/v1.0. Hugging Face and Kaggle uploads pending. Model card: [MODEL_CARD.md](MODEL_CARD.md)
- Results and error analysis: [results.md](results.md)

## Results

Kaho-Bench has 150 held-out items. BFCL-Hi is the 2,251-item public set; the Qwen rows use a 261-item stratified sample (60 per category, seed 0), re-weighted to the full 2,251. Qwen runs are 4-bit mlx with thinking off. Scoring uses the official `bfcl_eval` AST checker in prompt mode with greedy decoding.

| Model | Kaho-Bench | BFCL-Hi |
|---|---|---|
| Qwen3.5-4B (base, 4-bit) | 49.33 | 39.39* |
| Gemma-3-4B-it translate-first (4-bit) | 54.00 | 47.06* |
| Llama-3.2-3B-Instruct (first base tried) | 42.00 | 31.19 |
| **Qwen3.5-4B-Kaho-Karo** | **76.67** | **59.79*** |

\* BFCL-Hi sample runs: translate-first 441 items, both Qwen rows the same 261-item stratified sample (60 per category, seed 0), re-weighted to the full 2,251. Llama is the full set. Every number comes from `runs/*.score.json`.

## Use of Adaption

- Adaptive Data, Expand: hi, mr, bn, ta translations of the 3,000-row seed, 34 credits.
- AutoScientist: run b4510675-be76-4b81-863a-02019261e470, 3 iterations, 0 credits (free voucher).
- Visualize: run in the Adaption app on the training set (train_lean) on Wed 16 Dec, chat 9968d7d5-e2da-44a9-a8a9-fbe0d1778f23, chart saved under Measure > Custom charts. On its 5,000-row sample: English 2,623, Hindi 996, no-call rows 23.56%. The no-call share is close to the 26% planned in the seed, and English is about half the sample.

## How it is built

```mermaid
flowchart LR
  A[gen_data.py<br>3,000 English seed rows<br>43 Indian-service functions] --> B[Adaption Expand<br>hi, mr, bn, ta]
  B --> C[check_expand.py<br>argument values kept?]
  B --> D[romanize.py<br>Latin-script copies hi/mr/bn]
  A --> E[build_train.py<br>BFCL prompt format<br>target always from seed]
  C --> E
  D --> E
  B -.-> V[Adaption Visualize<br>coverage and gaps]
  E --> F[Adaption AutoScientist<br>SFT, LoRA, Qwen3.5-4B]
  F --> R[release.py<br>PEFT adapter to mlx]
  R --> G[eval.py<br>BFCL-Hi + Kaho-Bench<br>pick checkpoint by AST score]
```

## Reproduce (Apple Silicon, mlx-lm)

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install bfcl-eval mlx-lm soundfile adaption indic-transliteration
./fetch_data.sh                                   # BFCL-Hi

# Baseline (Qwen3.5-4B 4-bit, thinking off)
python kaho_bench.py                              # writes data/kaho_bench/
python eval.py run --data kaho_bench --model mlx-community/Qwen3.5-4B-MLX-4bit --tag kb-qwen35-4b-4bit
python eval.py score --data kaho_bench --tag kb-qwen35-4b-4bit

# Data (needs ADAPTION_API_KEY in .env; estimates are free, --go spends credits)
python gen_data.py --rows 3000 --out data/seed_3k.csv --irrelevance-frac 0.28 --parallel-frac 0.10
python expand_pilot.py --tag lean_hi --seed data/seed_3k.csv --languages hi --sample-rate 0.5 --go
python expand_pilot.py --tag lean_mr --seed data/seed_3k.csv --languages mr --sample-rate 0.25 --go
python expand_pilot.py --tag lean_bn --seed data/seed_3k.csv --languages bn --sample-rate 0.25 --go
python expand_pilot.py --tag lean_ta --seed data/seed_3k.csv --languages ta --sample-rate 0.15 --go
for l in hi mr bn; do python romanize.py --expanded data/expand_lean_$l.csv --frac 0.5 --out data/expand_lean_${l}_latn.csv; done
python build_train.py --seed data/seed_3k.csv --out data/train_lean.jsonl --expanded \
  data/expand_lean_{hi,mr,bn,ta}.csv data/expand_lean_{hi,mr,bn}_latn.csv

# Training (Adaption AutoScientist: Qwen/Qwen3.5-4B, SFT, LoRA)
python train_launch.py upload --train data/train_lean.jsonl
python train_launch.py recommend --dataset-id <id>

# Trained model: fetch, convert, eval
python release.py status
python release.py fetch && python release.py to-mlx && python release.py check-mlx
python eval.py run --data kaho_bench --model mlx-community/Qwen3.5-4B-MLX-4bit --adapter runs/kaho-adapter-mlx --tag kb-qwen-kaho
python eval.py score --data kaho_bench --tag kb-qwen-kaho
```

`eval.py` uses the official `bfcl_eval` system prompt, decoder and AST checker. `--data kaho_bench` adds the item's "today" date to the system prompt.

## Files

| File | What it does |
|---|---|
| `gen_data.py` | English seed: 43 functions, relative dates, lakh/crore amounts, 20% no-call, 7% parallel, renamed functions. Health, agriculture and education are held out |
| `expand_pilot.py` | Uploads the seed to Adaption and runs Expand (estimate first, `--go` to spend) |
| `check_expand.py` | Share of literal argument values that survive translation |
| `romanize.py` | Colloquial Latin-script copies of Devanagari and Bengali rows |
| `build_train.py` | Chat-format training rows in BFCL prompt mode, plus a dev split by row-ID hash |
| `train_launch.py` | AutoScientist upload, recommend and launch (refuses to launch without `--i-approve-spend`) |
| `release.py` | Run status, adapter download, PEFT-to-mlx conversion with a name check, HF and Kaggle upload |
| `kaho_bench.py` | Builds Kaho-Bench: 150 items, 13 unseen functions, hi/mr/bn/ta, romanized and native |
| `eval.py` | Runs and scores BFCL-Hi or Kaho-Bench with the official checker |

## Licence

The code is under the licence in `LICENSE`. The adapter weights are Apache-2.0, like the base model Qwen/Qwen3.5-4B.
