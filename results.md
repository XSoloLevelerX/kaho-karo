# Kaho-Karo results

**Go/no-go (Mon 7 Dec, 9:20 PM IST): PENDING.** Part 1 is a narrow miss: 31.2 against 33.8 (+/- 2). Part 2 passes: translate-first scores about 47, well under 58. Parts 3 and 4 need Amartya's Adaption key and the app quote.

| Gate part | Pass means | Result |
|---|---|---|
| 1. Baseline reproduces | Llama-3.2-3B 33.8 +/- 2 on BFCL-Hi | **31.19** (2,251 items). Misses the band by 0.6. The council plan allowed +/- 4, which this would pass |
| 2. Translate-first is beatable | Gemma-3-4B translate-first under 58 | **PASS: 47.06** (re-weighted to the full set; 441-item stratified sample, 4-bit) |
| 3. Expand keeps values | at least 90% of literal values survive | needs ADAPTION_API_KEY (`python expand_pilot.py`) |
| 4. Affordable | 20k-row run quoted at 500 credits or less | needs the app launch screen (QUOTE.md) |

## BFCL-Hi (all 2,251 items, local mlx-lm bf16, greedy, BFCL prompt mode, official bfcl_eval checker)

| Model | Overall (v2, item-weighted, 6 cats) | AST only (4 cats) | simple | multiple | parallel | parallel_multiple | relevance | irrelevance | Kaho-Bench |
|---|---|---|---|---|---|---|---|---|---|
| Llama-3.2-3B-Instruct (paper: 33.81) | 31.19 | 27.79 | 21.71 | 30.28 | 0.00 | 4.17 | 95.12 | 33.37 | 42.00 |
| Gemma-3-4B-it 4-bit, translate-first (441-item sample) | 47.06 (re-weighted) | 24.64 | 33.33 | 20.83 | 0.00 | 16.67 | 58.54 | 83.33 | 54.00 (4-bit, full 150) |
| Qwen3.5-4B 4-bit, thinking off (new base; 261-item sample, re-weighted) | 39.39 | 35.62* | 28.33 | 41.67 | 25.00 | 45.83 | 75.61 | 38.33 | 49.33 (4-bit, full 150) |
| **Qwen3.5-4B-Kaho-Karo** (base 4-bit + adapter; same 261-item sample, re-weighted) | **59.79** | 46.25* | 41.67 | 50.00 | 50.00 | 45.83 | 73.17 | 76.67 | **76.67** (4-bit, full 150) |

*AST-only on the sample, not re-weighted. Both Qwen rows use the same 261 items (60 per category, seed 0; parallel 16, parallel_multiple 24 and relevance 41 are all their items), so the comparison is paired. Raw sample accuracy: 42.53 to 57.47. Sources: runs/bh60-qwen-base.score.json, runs/bh60-qwen-kaho.score.json.

95% CI on the Llama overall: about +/- 1.9 points (binomial, n=2,251).

## Why the 2.6-point gap [Guess]
- The paper does not say which aggregation, mode, decoding or BFCL commit it used (NOTES.md). We use the BFCL v2-era formula.
- We cap output at 512 tokens (BFCL allows 4,096), and we run mlx on Apple Silicon instead of vLLM.
- None of these changes the thesis. The baseline sits in the low 30s either way.

## What the errors look like (supports the idea)
- 526 of 925 failed simple and multiple items (57%) put Hindi script into argument values, for example `content='रात 9 बजे सो जाओ'`. The ground truth wants English or canonical values. Canonical values are exactly what Kaho-Karo trains for.
- 583 of 875 irrelevance items fail because the model calls something anyway (often `requests.get(...)`). We need about 10% "no call" rows in training.

## Translate-first notes
- The same Gemma model translates the user turn to English, then makes the call in BFCL prompt mode. Sample: 120 items each from simple, multiple and irrelevance, plus all of parallel (16), parallel_multiple (24) and relevance (41). Per-category accuracy is re-weighted by the full category sizes.
- We used the 4-bit build because the bf16 download stalled on the Mac. 4-bit may cost a point or two [Guess]. Even +5 points of sampling error and quantisation keeps it under 58.
- Translation fixes the Hindi-value problem on simple calls (33 vs Llama 22), but multi-function selection stays weak (21). Irrelevance is strong (83), so Kaho-Karo has to keep its "no call" behaviour high.

## Kaho-Bench baselines (Thu 10 Dec, 5:50 AM IST; 150 items, all run; runs/kb-*.score.json)

Held-out health, agriculture and education functions, never in training. Items drafted by Claude in a colloquial style, pending the author's spot-check. Today fixed at 2026-12-14. Same harness and checker as BFCL-Hi; the date line is added to the system prompt.

| Model | Overall | simple (24) | multiple (76) | parallel (4) | parallel_multiple (6) | irrelevance (40) | hi-Latn (79) | hi-Deva (33) | mr (17) | bn (14) | ta-Latn (7) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Llama-3.2-3B-Instruct | 42.00 | 33.33 | 32.89 | 25.0 | 50.0 | 65.0 | 46.84 | 30.30 | 29.4 | 57.1 | 42.86 |
| Gemma-3-4B-it 4-bit, translate-first | 54.00 | 50.00 | 40.79 | 0.0 | 16.67 | 92.5 | 55.70 | 57.58 | 41.2 | 50.0 | 57.14 |
| Qwen3.5-4B 4-bit (mlx-community/Qwen3.5-4B-MLX-4bit), thinking off; new base, Tue 15 Dec | 49.33 | 50.00 | 50.00 | 25.0 | 66.67 | 47.5 | 53.16 | 42.42 | 47.1 | 57.1 | 28.57 |
| **Qwen3.5-4B-Kaho-Karo** (same 4-bit base + LoRA adapter, run b4510675) | **76.67** | 62.50 | 69.74 | 100.0 | 66.67 | 97.5 | 81.01 | 72.73 | 70.6 | 78.6 | 57.14 |

mr and bn are pooled across scripts (mr: 13 Latin + 4 Devanagari; bn: 12 Latin + 2 Bengali). 95% CI on an overall score at n=150 is about +/- 8 points (binomial), and per-language cells are small, so read them as direction only.

Kaho-Karo vs its own base (same 4-bit weights, same prompts, same checker): **49.33 to 76.67, +27.3 points** on 150 held-out items, above the +/- 8 point noise band. The biggest gain is irrelevance (saying no when no function fits): 47.5 to 97.5. Kaho-Bench functions never appear in training: contam.py finds 0 shared 13-grams and 0 shared function names between the training seed and Kaho-Bench. Source: runs/kb-qwen-kaho.score.json (Wed 16 Dec).

What fails:
- Llama: 73 of 100 call items fail; 17 of those put Indic script into args (e.g. `department='बच्चे के डॉक्टर'`). 14 of 40 no-call items get a call anyway.
- Translate-first: 66 of 100 call items fail, only 1 with Indic script. The translation step drops or blurs details, e.g. "parso" (day after tomorrow) vanishes from "mummy ke liye PMCH me aankh ka checkup chahiye parso" so the date comes out as today. Strong on no-call (92.5).
- Translate-first needs two generations per request; `mean_secs_per_item` (about 3 s) counts only the call step, so its real latency is higher. Not measured yet.

## Contamination check (13-gram, function names)

| Seed | Eval set | Query 13-grams shared | Doc 13-grams shared | Function names shared (exact) | Shared after normalising |
|---|---|---|---|---|---|
| seed_6k.csv | bfcl_hi | 0 | 0 | 2 | 2 |
| seed_3k.csv | bfcl_hi | 0 | 0 | 2 | 2 |
| seed_6k.csv | kaho_bench | 0 | 0 | 0 | 0 |
| seed_3k.csv | kaho_bench | 0 | 0 | 0 | 0 |
Shared names: `set_alarm` and `get_weather_forecast` (generic names, 0 shared doc or query 13-grams), so overlap is name-only. Seed queries are English and BFCL-Hi user turns are Hindi, so the query 13-gram check mainly guards the romanized/Expand rows once added; rerun it on the built train set.
