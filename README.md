# Kaho-Karo

A 3B open model that turns Hindi, Hinglish and Indic-language requests into correct function calls for Indian services. Built for the Adaption Adaptive Intelligence Challenge. Built with Llama.

- Model: Llama-3.2-3B-Kaho-Karo. Hugging Face link TBD, Kaggle link TBD. Model card: [MODEL_CARD.md](MODEL_CARD.md)
- Results and error analysis: [results.md](results.md)

## Results

BFCL-Hi covers all 2,251 items. Kaho-Bench has 150 held-out items. Scoring uses the official `bfcl_eval` AST checker in prompt mode with greedy decoding.

| Model | BFCL-Hi | Kaho-Bench |
|---|---|---|
| Llama-3.2-3B-Instruct (base) | 31.19 | 42.00 |
| Gemma-3-4B-it translate-first (4-bit) | 47.06* | 54.00 |
| **Llama-3.2-3B-Kaho-Karo** | TBD | TBD |

\* BFCL-Hi translate-first is a 441-item stratified sample, re-weighted to the full set. Every number comes from `runs/*.score.json`.

## How it is built

```mermaid
flowchart LR
  A[gen_data.py<br>6,000 English seed rows<br>43 Indian-service functions] --> B[Adaption Expand<br>9 Indian languages]
  B --> C[check_expand.py<br>argument values kept?]
  B --> D[romanize.py<br>Latin-script copies hi/mr/bn]
  A --> E[build_train.py<br>BFCL prompt format<br>target always from seed]
  C --> E
  D --> E
  B -.-> V[Adaption Visualize<br>coverage and gaps]
  E --> F[Adaption AutoScientist<br>SFT, LoRA, Llama-3.2-3B]
  F --> G[eval.py<br>BFCL-Hi + Kaho-Bench<br>pick checkpoint by AST score]
```

## Reproduce (Apple Silicon, mlx-lm)

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install bfcl-eval mlx-lm soundfile adaption indic-transliteration
./fetch_data.sh                                   # BFCL-Hi

# Baselines
python eval.py run --model mlx-community/Llama-3.2-3B-Instruct --tag llama32-3b
python eval.py score --tag llama32-3b
python kaho_bench.py                              # writes data/kaho_bench/
python eval.py run --data kaho_bench --model mlx-community/Llama-3.2-3B-Instruct --tag kb-llama32-3b
python eval.py score --data kaho_bench --tag kb-llama32-3b

# Data (needs ADAPTION_API_KEY in .env; estimates are free, --go spends credits)
python gen_data.py --rows 6000 --out data/seed_6k.csv
python expand_pilot.py --tag full --seed data/seed_6k.csv --sample-rate 0.25 --languages hi bn ta te mr gu kn ml pa --go
python check_expand.py --seed data/seed_6k.csv --expanded data/expand_full.csv
python romanize.py --expanded data/expand_full.csv --frac 0.5 --out data/expand_full_latn.csv
python build_train.py --expanded data/expand_full.csv data/expand_full_latn.csv

# Training (Adaption AutoScientist)
python train_launch.py upload
python train_launch.py launch --dataset-id <id> --i-approve-spend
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
| `kaho_bench.py` | Builds Kaho-Bench: 150 items, 13 unseen functions, hi/mr/bn/ta, romanized and native |
| `eval.py` | Runs and scores BFCL-Hi or Kaho-Bench with the official checker |

## Licence

The code is under the licence in `LICENSE`. The model weights are under the Llama 3.2 Community License.
