---
license: apache-2.0
base_model: Qwen/Qwen3.5-4B
library_name: peft
language: [hi, mr, bn, ta, en]
pipeline_tag: text-generation
tags: [function-calling, tool-use, hindi, hinglish, indic, bfcl, lora, adaption]
---

# Qwen3.5-4B-Kaho-Karo

A LoRA adapter for Qwen3.5-4B. It turns Hindi, Hinglish, Marathi, Bengali and Tamil requests into correct function calls for everyday Indian services: train and bus tickets, bill payments, UPI, ration and pension status, reminders and calls. It also says no when none of the offered functions fits.

"Kaho-Karo" means "say it, get it done". Picture Sunita Devi, who runs a kirana shop in Gaya. She types "kal subah Gaya se Patna ki train dekho" or "बिजली का बिल भर दो" in the same chat. She should get the right booking or payment call without switching to English first.

> Every number comes from a run log in the repo (`runs/*.score.json`, the AutoScientist run record). Nothing here is estimated.

## Results

Kaho-Bench: 150 held-out items. BFCL-Hi: the public Hindi function-calling set (2,251 items). Both use the official `bfcl_eval` AST checker in prompt mode with greedy decoding. Qwen models run with thinking off, 4-bit (mlx).

| Model | Kaho-Bench overall | BFCL-Hi overall |
|---|---|---|
| Qwen3.5-4B (base, 4-bit) | 49.33 | 39.39* |
| Gemma-3-4B-it translate-first (4-bit) | 54.00 | 47.06 (441-item stratified sample, re-weighted) |
| Llama-3.2-3B-Instruct (first base we tried) | 42.00 | 31.19 |
| **Qwen3.5-4B-Kaho-Karo** (base 4-bit + this adapter) | **76.67** | **59.79*** |

\* Both Qwen BFCL-Hi numbers use the same 261-item stratified sample (60 per category, seed 0), re-weighted to the full 2,251. Per-language and per-category tables, confidence intervals and an error analysis are in [results.md](results.md).

## Training data

- **Seed:** 3,000 English rows from `gen_data.py` (2,645 distinct queries) over 43 Indian-service functions (travel, payments and banking, bills, government, utilities, finance calculators, shopping). Every row has its own "today" and relative dates ("parso", "next Friday"), and amounts in lakh and crore. 26% of rows need no call (chit-chat, or the needed function withheld), 10% are two parallel calls, and about 25% rename the functions (camelCase, namespace, prefix).
- **Adaption Adaptive Data, Expand:** translates the user query into Hindi, Marathi, Bengali and Tamil. The target call always comes from the English seed, so translation cannot corrupt an answer. `check_expand.py` checks that literal argument values (PNR numbers, IFSC codes, amounts) survive: 2,044 of 2,046 kept (99.9%). The two misses: a PAN number transliterated, and 6687 written in Bengali digits.
- **Romanized copies:** `romanize.py` adds Latin-script copies of about half of the hi, mr and bn rows, the way people type on a phone ("kal gaya se patna ki tren buk karo"). It runs locally with rule-based schwa deletion.
- **Visualize:** run in the Adaption app on the training set (train_lean) on Wed 16 Dec, chat 9968d7d5-e2da-44a9-a8a9-fbe0d1778f23, chart saved under Measure > Custom charts. On its 5,000-row sample: English 2,623, Hindi 996, no-call rows 23.56%. The no-call share is close to the 26% planned in the seed, and English is about half the sample.
- **Final mix:** 7,172 training rows: English 2,863, Hindi 1,265, Hinglish (hi-Latn) 631, Marathi 688, mr-Latn 342, Bengali 665, bn-Latn 330, Tamil 388. Plus 343 dev rows held out by row-ID hash.

The prompt format matches BFCL prompt mode: the BFCL system prompt with the function docs, plus a "Today's date is ..." line. Qwen3.5's chat template is used with thinking off (an empty think block before the answer).

## Training

Adaption AutoScientist, supervised fine-tuning (instruction), LoRA on `Qwen/Qwen3.5-4B`, run `b4510675-be76-4b81-863a-02019261e470`, Tue 15 Dec 11:12 PM to Wed 16 Dec 12:23 AM IST, 0 credits (free-month voucher). It ran 3 of 3 iterations; best judge win rate 0.61 against a 0.70 target, so it stopped on its iteration cap, not on the target. Released adapter (the run's best iteration): LoRA rank 16, alpha 32, dropout 0.05, on q/k/v/o and gate/up/down (the 8 full-attention layers and all 32 MLPs; 256 tensors), 2 epochs, learning rate 5e-5, cosine to 0.1, warmup 0.1, weight decay 0.01, loss on outputs only. We requested 1 epoch at 1e-5; AutoScientist changed it while searching. The win rate is AutoScientist's own judge, not our metric; the numbers above are our AST checker.

## How to use

- Transformers + PEFT: load `Qwen/Qwen3.5-4B`, then `PeftModel.from_pretrained(model, "<this repo>")`. Turn thinking off in the chat template (`enable_thinking=False`).
- Apple Silicon (mlx-lm): `mlx_lm.load("mlx-community/Qwen3.5-4B-MLX-4bit", adapter_path="mlx/")` using the `mlx/` folder in this repo. This is the setup the results above were measured with.

## Held-out evaluation: Kaho-Bench

150 requests about health, agriculture and education, using 13 functions that never appear in training (doctor appointments, mandi prices, PM-KISAN, exam results and others). Languages: romanized Hindi (79), Devanagari Hindi (33), Marathi (17), Bengali (14) and romanized Tamil (7). 40 items need no call. The items were drafted with an LLM in a colloquial style and checked by the author. Files are in `data/kaho_bench/`, built by `kaho_bench.py`.

## Intended use and limits

- **Use:** the function-calling layer of an assistant for Indian services. Your app validates each call and asks the user to confirm before any payment or booking.
- **Not for:** executing payments without confirmation, medical or legal advice, or languages outside the list above.
- **Known limits:** Telugu, Kannada, Malayalam, Gujarati and Punjabi are not in training. Romanized Tamil is in Kaho-Bench but not in training. Training data is synthetic. Kaho-Bench is small (about ±8 points at 95%). Argument values are expected in English or canonical form, as BFCL scores them.

## Licence

Apache-2.0, the same as the base model Qwen/Qwen3.5-4B.

## Reproduce

See the repo README: `gen_data.py` → `expand_pilot.py` (Expand) → `romanize.py` → `build_train.py` → AutoScientist → `release.py` (fetch, convert) → `eval.py run/score`.
