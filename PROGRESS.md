# PROGRESS: Adaption (Kaho-Karo)

Audited Mon 7 Dec, 5:10 AM IST from files, git log and NOTES.md. Times are IST. Update this file after every work block.
Sessions seen: Cursor/Claude Code sessions in this folder (they write NOTES.md and the folder CLAUDE.md). Root audit by the project thread.

## Done

- eval.py on the official BFCL checker; BFCL-Hi is public (2,251 items); scorer sanity check done
- 200-row seed data generator, Expand audit script (check_expand.py, self-test 128/128), expand_pilot.py written
- QUOTE.md with the numbers for the training quote (20k rows, LoRA SFT on Llama-3.2-3B)
- Private repo XSoloLevelerX/kaho-karo (Mon 7 Dec 2:53 AM)

## In progress

- Full Llama-3.2-3B BFCL-Hi run on the Mac via mlx: 1,300 of 2,251 items at ~5 AM, ~6 s/item, done ~6:40 AM. Interim score 27.6 on simple+multiple only (irrelevance not yet run, so not comparable to 33.8 yet)
- Gemma-3-4B translate-first run queued to start automatically after Llama finishes (~2 to 4 h more)
- Uncommitted: NOTES.md, runs/llama32-3b.jsonl, expand_pilot.py, runs/*.score.json

## Remaining (to the final submission checklist)

- Gate part 1: Llama-3.2-3B reproduces 33.8 (+/- 2). Mon 7 Dec 11 PM
- Gate part 2: translate-first Gemma under 58. Mon 7 Dec 11 PM
- Gate part 3: Expand pilot keeps 90% or more of literal values. Needs the API key. Mon 7 Dec 11 PM
- Gate part 4: training quote 500 credits or less, from the app's launch screen. Mon 7 Dec 11 PM
- If the gate fails: switch to Niyam (IndicIFEval) and say so
- Kaho-Bench (150 human-style requests): by Fri 11 Dec (demo-ready)
- Training run on Adaption credits, eval, freeze: Tue 15 Dec
- Final checklist: HF + Kaggle model links, repo, model card, results.md, Adaption tools evidence. Submit Wed 16 Dec (window closes Thu 17 Dec 11:59 PM; no edits after)

## Needs Amartya

- Get the Adaption API key (hackathon credits only, 1,000 + 250, no top-ups) and put it in .env as ADAPTION_API_KEY. By Mon 7 Dec 6 PM
- Open the AutoScientist launch screen with the QUOTE.md numbers and screenshot the credit quote. Do NOT launch. By Mon 7 Dec 10 PM
- Keep the Mac awake and plugged in until the eval runs finish (~10 AM)

