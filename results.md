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
| Llama-3.2-3B-Instruct (paper: 33.81) | 31.19 | 27.79 | 21.71 | 30.28 | 0.00 | 4.17 | 95.12 | 33.37 | not built |
| Gemma-3-4B-it 4-bit, translate-first (441-item sample) | 47.06 (re-weighted) | 24.64 | 33.33 | 20.83 | 0.00 | 16.67 | 58.54 | 83.33 | not built |
| Kaho-Karo (ours) | after training | | | | | | | | |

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
