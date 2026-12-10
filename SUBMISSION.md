# Submission text (draft for HackCulture)

Fill every TBD from a run log, then paste into the form. Exact form fields are [Guess] until the form is checked. No edits after submit.

## Idea description

Hundreds of millions of Indians type to their phones in Hindi, Hinglish or their own language. Sunita Devi runs a kirana shop in Gaya. She writes "kal subah Gaya se Patna ki train dekho" or "बिजली का बिल भर दो". Small open models fail her. On BFCL-Hi, the Hindi function-calling benchmark, Llama-3.2-3B scores 31.19. In 57% of its failed simple and multiple calls it writes Hindi script into argument values the API can't use, and it calls a function when it should decline. The usual workaround is to translate to English first and then call. That pipeline (Gemma-3-4B) scores 47.06, but it doubles latency and loses meaning ("parso" becomes nothing).

Kaho-Karo ("say it, get it done") is Llama-3.2-3B fine-tuned with Adaption to go straight from Hindi, Hinglish and 8 other Indian languages to correct calls for Indian services. That covers trains, bills, UPI, ration and pension status, reminders, and saying no when no function fits.

- BFCL-Hi: 31.19 → TBD (translate-first 47.06)
- Kaho-Bench, 150 held-out requests about health, farming and education with functions never seen in training: 42.00 → TBD (translate-first 54.00)

## How we used Adaption

- **Adaptive Data, Expand:** 6,000 English seed rows over 43 Indian-service functions were translated into 9 languages (TBD rows). The target call always comes from the seed, so translation can't break an answer. `check_expand.py` measured TBD% of argument values kept.
- **Visualize:** TBD. Findings, each linked to rows, and what we changed because of them.
- **AutoScientist:** SFT with LoRA on Llama-3.2-3B-Instruct, TBD iterations. The checkpoint was chosen by our own AST score on a held-out dev split and BFCL-Hi, not by win rate.

## Rubric map

| Criterion | Evidence |
|---|---|
| Improvement over baseline | results.md: base vs translate-first vs ours on BFCL-Hi (2,251 items) and Kaho-Bench (150), official checker, CIs |
| Dataset quality and originality | Seed design (relative dates, lakh/crore, 20% no-call, renamed functions), value-survival check, romanized copies, Visualize findings |
| Real-world impact | Sunita persona; one call instead of translate-then-call; held-out health, agri and education services |
| Use of Adaptive Data, AutoScientist, Visualize | Section above, with screenshots in `docs/` (TBD) |
| Open release quality | HF and Kaggle weights, model card, reproducible README, Kaho-Bench released |

## Links

- Hugging Face: TBD
- Kaggle: TBD
- Repo: TBD (must be public before submit)
