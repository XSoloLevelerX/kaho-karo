# Kaho-Karo

A 3B open model that turns Hindi, Hinglish and Indic-language requests into correct function calls for Indian services.
Work in progress for the Adaption Adaptive Intelligence Challenge.

## Reproduce the BFCL-Hi baseline (Apple Silicon, mlx-lm)

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install bfcl-eval mlx-lm soundfile
./fetch_data.sh
python eval.py run --model mlx-community/Llama-3.2-3B-Instruct --tag llama32-3b
python eval.py score --tag llama32-3b
```

`eval.py` uses the official `bfcl_eval` system prompt, decoder and AST checker (prompt mode, greedy decoding).

## Data

```bash
python gen_data.py --rows 200 --out data/seed_pilot.csv          # English seed rows
python check_expand.py --seed data/seed_pilot.csv --expanded <Expand output.csv>
```
