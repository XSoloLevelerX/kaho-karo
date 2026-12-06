# Credit quote request: Kaho-Karo (gate: training quote <= 500 credits)

Budget: 1,000 + 250 credits, no top-ups. Gate wants ONE training run quoted at <= 500.

## What to ask for (paste into the app's AutoScientist launch screen or Discord)

| Field | Value |
|---|---|
| Base model | `meta-llama/Llama-3.2-3B-Instruct` (listed on Supported models) |
| Method | SFT (`training_method="instruction"`), `training_type="lora"` |
| Dataset | raw mode (`processing_mode="raw"`), prompt/completion columns |
| Rows | 20,000 total = 6,000 English seed rows + ~13,500 Expand translations (hi, bn, ta, te, mr, gu, kn, ml, pa at sample_rate 0.25) + ~500 hand-checked romanized Hindi |
| Augmentation | `augmentation_domain_rows=0`, `augmentation_general_rows=0` for the quote (ask a second quote with 4,000 general rows) |
| Tokens per row | mean 611, p95 846, max 919 on the English pilot (Llama tokenizer, BFCL prompt-mode system prompt). Budget ~700 after translation |
| Tokens per epoch | ~14M |
| Epochs | let AutoScientist pick; if it asks, 2 |
| Iterations | `max_iterations=2` (allowed 1 to 5) |
| Column mapping | `{"prompt": "prompt", "completion": "completion"}` set explicitly |

## Expand cost (API gives this exactly with `estimate=True`)
- `datasets.translate(dataset_id, sample_rate=0.25, languages=["hi","bn","ta","te","mr","gu","kn","ml","pa"], estimate=True)`
- Expected output rows: 6,000 x 0.25 x 9 = 13,500. [Guess] ~0.01 credit per row (council note from the doc example: 5 credits per 500 rows) -> ~135 credits.
- Pilot first: the 200-row `data/seed_pilot.csv`, languages `["hi"]`, `sample_rate=1.0` -> 200 rows, [Guess] ~2 credits.

## Credit plan [Guess]
| Item | Credits |
|---|---|
| Expand pilot (200 rows, hi) | ~2 |
| Expand full (13.5k rows) | ~135 |
| Training run 1 | quote needed, must be <= 500 |
| Training run 2 (fix run) | same as run 1, only if run 1 <= ~400 |
| Reserve | rest |

If run 1 quotes above 500: cut to 12k rows and LoRA first, re-quote. If still above 500, the gate fails -> Niyam fallback.

Not confirmed: AutoScientist has no `estimate` flag in the public docs (only `datasets.*` methods do). The run price must come from the app's launch screen or from the Adaption team. Source: https://docs.adaptionlabs.ai/autoscientist/running-autoscientist/index.md , https://docs.adaptionlabs.ai/adaptive-data/expand-data/index.md
