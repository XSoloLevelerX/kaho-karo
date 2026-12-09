# PROGRESS: Adaption (Kaho-Karo)

Updated Thu 10 Dec, 5:25 AM IST by the project thread (audit of files, git log, official page). Times are IST. Update this file after every work block.
Sessions seen: Cursor/Claude Code sessions in this folder (they write NOTES.md and the folder CLAUDE.md), plus the project thread.

## Decision

- Thu 10 Dec, 4:20 AM: Amartya chose GO with Kaho-Karo. Gate part 1 counts as passed (31.19 vs 33.8; inside the council's +/- 4 band, 95% CI +/- 1.9). Niyam only if the quote is over 500 credits even at 12k rows, or Expand keeps under 90% of values.

## Done

- eval.py on the official BFCL checker; BFCL-Hi is public (2,251 items); scorer sanity check done
- Mon 7 Dec 8:15 PM: Llama-3.2-3B full BFCL-Hi run 31.19 (gate part 1, accepted Thu 10 Dec)
- Mon 7 Dec 9:20 PM: Gemma-3-4B 4-bit translate-first 47.06 on a 441-item sample (gate part 4: PASS, under 58)
- results.md with the gate table and error analysis (57% of AST failures put Hindi in args; 583/875 irrelevance failures are spurious calls)
- 200-row seed data generator, Expand audit script (check_expand.py, self-test 128/128), expand_pilot.py written
- QUOTE.md with the numbers for the training quote (20k rows, LoRA SFT on Llama-3.2-3B)
- Private repo XSoloLevelerX/kaho-karo (last commit Mon 7 Dec 9:14 PM)
- Thu 10 Dec: official rules rechecked on hackculture.io (see "Rules" below)

## Remaining, in order

1. Gate part 3: Expand pilot (`python expand_pilot.py`, then `--go`, ~2 credits) keeps 90% or more of literal values. Needs the API key. Thu 10 Dec, 4 PM
2. Gate part 2: training quote 500 credits or less (app launch screen). Thu 10 Dec, 4 PM. Over 500: cut to 12k rows and re-quote
3. Generate 6,000 English seed rows (only 200 exist), run the full Expand (~13.5k rows, ~135 credits [Guess]), first Visualize findings linked to rows. Thu 10 Dec, 11 PM
4. Launch AutoScientist training run 1 (runs for hours, fine during HackerRank prep). Fri 11 Dec, 10 AM
5. Kaho-Bench: 150 human-style requests (romanized, code-mixed, unseen services). Fri 11 Dec, 11 PM
6. Sat 12 and Sun 13 Dec: HackerRank only. Adaption pauses
7. Download LoRA, merge, eval on BFCL-Hi (~3.3 h on the M4) and Kaho-Bench vs base and translate-first. Mon 14 Dec
8. Freeze. HF + Kaggle open weights, model card, README, results.md, Visualize evidence. Tue 15 Dec (clashes with QNX submit 8 PM)
9. Attend AMA 2 (Wed 16 Dec 6 PM), then submit on HackCulture by Wed 16 Dec, 10 PM. No edits after submit. Hard close Thu 17 Dec, 11:59 PM

## Rules (official page, checked Thu 10 Dec)

- Window Thu 10 Dec 6 PM to Thu 17 Dec 11:59 PM IST. Solutions cannot be modified once submitted.
- Submit: idea description, Kaggle and Hugging Face links (open weights on both), repo, model card, documentation, reproducible results.
- Judged on: improvement over baseline; quality and originality of the adapted dataset; real-world impact; use of Adaptive Data, AutoScientist AND Visualize; open release quality.
- Credits: 1,000 + 250, no more given. Judging 18-19 Dec, top 10 on 19 Dec, winners 21 Dec.
- Source: https://hackculture.io/hackathons/adaptive-intelligence-challenge

## Risks

- Demo-ready Fri 11 Dec will likely slip [Guess]. If training doesn't launch by Fri morning, the next window is Mon 14 Dec.
- Visualize not used yet; it is a judged criterion.
- Page says "aimed at working professionals" (open globally). Students not excluded [Guess].

## Needs Amartya

- Adaption API key in .env as ADAPTION_API_KEY (hackathon credits only, no top-ups). By Thu 10 Dec, 12 PM
- Screenshot the AutoScientist launch-screen quote with the QUOTE.md numbers. Do NOT launch. By Thu 10 Dec, 12 PM
