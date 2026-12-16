# Submission text (draft for HackCulture)

Fill every TBD from a run log, then paste into the form. Exact form fields are [Guess] until the form is checked. No edits after submit.

## Idea description

Hundreds of millions of Indians type to their phones in Hindi, Hinglish or their own language. Sunita Devi runs a kirana shop in Gaya. She writes "kal subah Gaya se Patna ki train dekho" or "बिजली का बिल भर दो". Small open models fail her. On Kaho-Bench, our 150 held-out Indian requests, Qwen3.5-4B scores 49.33. Llama-3.2-3B scores 42.00, and in 57% of its failed calls on BFCL-Hi it writes Hindi script into argument values an API can't use. The usual workaround is to translate to English first and then call. That pipeline (Gemma-3-4B) scores 54.00, but it adds a second model call and loses meaning ("parso" becomes nothing).

Qwen3.5-4B-Kaho-Karo ("say it, get it done") is Qwen3.5-4B fine-tuned with Adaption to go straight from Hindi, Hinglish, Marathi, Bengali and Tamil to correct calls for Indian services. That covers trains, bills, UPI, ration and pension status, reminders, and saying no when no function fits.

- Kaho-Bench, 150 held-out requests about health, farming and education with functions never seen in training: 49.33 → **76.67** (+27.3 points; translate-first 54.00). Saying no when no function fits: 47.5 → 97.5
- BFCL-Hi (public Hindi function-calling set; 261-item stratified sample (60 per category, seed 0), re-weighted to the full 2,251): 39.39 → **59.79** (+20.4 points). Irrelevance 38.3 → 76.7

## How we used Adaption

- **Adaptive Data, Expand:** a 3,000-row English seed over 43 Indian-service functions, translated into Hindi, Marathi, Bengali and Tamil (3,006 translated rows, 34 credits). The target call always comes from the seed, so translation can't break an answer. `check_expand.py` measured 2,044 of 2,046 literal argument values kept (99.9%). Final set: 7,172 rows with romanized copies.
- **Visualize:** run in the Adaption app on the training set (train_lean) on Wed 16 Dec, chat 9968d7d5-e2da-44a9-a8a9-fbe0d1778f23, chart saved under Measure > Custom charts. On its 5,000-row sample: English 2,623, Hindi 996, no-call rows 23.56%. The no-call share is close to the 26% planned in the seed, and English is about half the sample.
- **AutoScientist:** SFT with LoRA on Qwen/Qwen3.5-4B, run b4510675-be76-4b81-863a-02019261e470, 3 of 3 iterations, 0 credits. Its judge's best win rate was 0.61 against a 0.70 target, so it stopped on the iteration cap. It moved our requested 1 epoch at 1e-5 to 2 epochs at 5e-5 (rank 16, alpha 32). We measured the released adapter with our own AST checker, not the win rate.

## Rubric map

| Criterion | Evidence |
|---|---|
| Improvement over baseline | results.md: base vs translate-first vs ours on Kaho-Bench (150) and BFCL-Hi, official checker, CIs |
| Dataset quality and originality | Seed design (relative dates, lakh/crore, 26% no-call, renamed functions), 99.9% value survival, romanized copies, Visualize findings |
| Real-world impact | Sunita persona; one call instead of translate-then-call; held-out health, agri and education services |
| Use of Adaptive Data, AutoScientist, Visualize | Section above: Adaptive Data (Expand, 34 credits), AutoScientist (run b4510675, 0 credits), Visualize (chat 9968d7d5) |
| Open release quality | HF and Kaggle weights, model card, reproducible README, Kaho-Bench released |

## Links

- Open weights (GitHub release v1.0): https://github.com/XSoloLevelerX/kaho-karo/releases/tag/v1.0
- Hugging Face: pending (account not created yet)
- Kaggle: pending (needs an API token to upload the 85 MB adapter)
- Repo: https://github.com/XSoloLevelerX/kaho-karo (public since Wed 16 Dec)
