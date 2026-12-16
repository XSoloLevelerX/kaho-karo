# Adaption credit ledger (Kaho-Karo)

One row per call that could cost credits, newest last. Estimates are free (`estimate=True`); only "Actual" is spent.
Starting balance 1,250 is as reported in the project thread, not read from the API (SDK has no balance endpoint): confirm in the app.

| When (IST) | Call | Dataset/run id | Estimated | Actual | Balance after |
|---|---|---|---|---|---|
| Sat 12 Dec 2 AM | start | - | - | 0 | 1,250 |
| Sat 12 Dec ~2:05 AM | Expand pilot estimate (`translate`, estimate=True; hi, 192 rows) | b528f91f-7385-4a5d-bac1-f39615c25aaa | 2 | 0 | 1,250 |
| Sat 12 Dec ~2:05 AM | Expand full estimate (`translate`, estimate=True; 9 langs, 12,054 rows) | a2994113-bf91-42e6-a0d1-dc802cf08827 | 121 | 0 | 1,250 |
| Sat 12 Dec ~3:05 AM | Lean Expand estimate (`translate`, estimate=True; seed_3k, 2,645 distinct queries): hi 0.5 = 14 (1,323 rows), mr 0.25 = 7 (662), bn 0.25 = 7 (662), ta 0.15 = 4 (397) | d69dd7ae-7ab0-45fe-abd9-74638763baf8 | 32 | 0 | 1,250 |
| Tue 15 Dec 7:32 PM | Expand pilot `--go` (`translate` hi, 192 rows; check_expand: 107/107 literal values kept, PASS) | source 209ef72d-a2ab-41e9-b540-8d8eae504cd7 -> expanded c534578d-4994-4f0c-857c-23a9a40a7d83 | 2 | 2 [estimate; SDK has no balance call, read it in the app] | 1,248 [Guess: 1,250 - 2] |

| Tue 15 Dec 7:38 PM | Lean Expand hi `--go` (seed_3k, sample 0.5, cap 16; check_expand 878/879 = 99.9% literal values kept; 1 miss: PAN transliterated in seed_02108) | source 6d4b0b6e-4572-47ba-ba7b-bd91ec7da929 -> expanded a76f0dc2-295a-485f-afd0-24b30a750d4a | 14 | 14 [estimate; no balance API] | 1,234 [Guess] |
| Tue 15 Dec 7:38 PM | Lean Expand mr: refused by API, 429 "Rate limit exceeded for launch requests. Retry after 3062 seconds". Nothing run | - | 7 | 0 | 1,234 [Guess] |
| Tue 15 Dec 8:32 PM | Lean Expand mr `--go` (seed_3k, sample 0.25, cap 9; 462/462 = 100% literal values kept) | source 7db575fa-9965-4d00-aa74-f2c1faf617a7 -> expanded b33b53e3-4e14-4dd0-9c02-ba901949b6fb | 7 | 7 [estimate; no balance API] | 1,227 [Guess] |
| Tue 15 Dec 8:36 PM | Lean Expand bn `--go` (seed_3k, sample 0.25, cap 9; 454/455 = 99.8% kept; 1 miss: 6687 written in Bengali digits in seed_02040) | source c48a490b-92b5-4b95-b167-fbd7814bc772 -> expanded 6e7a8a28-ce3c-4f83-849d-601485d654f0 | 7 | 7 [estimate; no balance API] | 1,220 [Guess] |
| Tue 15 Dec 8:39 PM | Lean Expand ta: refused by API, 429 "Retry after 2997 seconds". Nothing run; requeued for ~9:30 PM | - | 6 | 0 | 1,220 [Guess] |
| Tue 15 Dec 9:32 PM | Lean Expand ta `--go` (seed_3k, sample 0.15, cap 6; 250/250 = 100% kept) | source b829f590-9b24-4cbd-87f2-88a48e5d3bb8 -> expanded 9c245647-df6f-4372-a519-b277d1db17e8 | 4 | 4 [estimate; no balance API] | 1,216 [Guess] |
| Tue 15 Dec 9:35 PM | Training set upload (train_lean.jsonl, 7,172 rows), free | dataset ee5b3ea3-34eb-44a9-b2fc-64601364193e | 0 | 0 | 1,216 [Guess] |
| Tue 15 Dec ~11:12 PM | AutoScientist run 1 LAUNCHED in the app (Qwen/Qwen3.5-4B, SFT, LoRA r16/alpha32 all-linear, 1 epoch, lr 1e-5 cosine, 0 augmentation). Free-month AutoScientist voucher active; app showed balance 1,216 (as reported in the project thread) | dataset ee5b3ea3-34eb-44a9-b2fc-64601364193e; run id below once found | 0 (voucher) | 0 | 1,216 |
Raw CSV uploads cost nothing (docs: only document extraction is billed). `get_preprocessing_credits` would show available credits but returns 400 for CSV datasets ("only applicable to document datasets"), so the balance still has to be read in the app.

## Budget (council plan, Sat 12 Dec)

| Line | Cap | Estimate so far | Spent |
|---|---|---|---|
| Expand pilot (hi, 192 rows) | 2 | 2 | 2 |
| Lean Expand (hi/mr/bn/ta on seed_3k) | <= 70 | 32 | 32 |
| AutoScientist run 1 (max_iterations 1) | <= 650 | 0 (free-month voucher, app) | 0 |
| Visualize | <= 60 | not quoted | 0 |
| Reserve, untouched until the Monday eval | >= 468 | - | 0 |
| **Total** | **1,250** | | **34** |
