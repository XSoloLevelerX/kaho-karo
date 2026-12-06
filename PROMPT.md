## 4. Adaption: Kaho-Karo

**End goal (gate by Mon 7 Dec, 11 PM IST):** reproduce the baseline 33.8 on BFCL-Hi, get a training-run quote under 500 credits. Then demo-ready Fri 11 Dec, submit Wed 16 Dec.

```
You are helping me build "Kaho-Karo" for the Adaption Adaptive Intelligence Challenge (submit between Thu 10 Dec 6 PM and Thu 17 Dec 11:59 PM IST; I aim for Wed 16 Dec; no edits after submit).

Idea: a 3B open model (Llama-3.2-3B, fine-tuned with Adaption's AutoScientist SFT) that turns Hindi, Hinglish and 8 Indic-language requests into correct tool/function calls for Indian services. Persona: Sunita Devi, kirana owner in Gaya.

Plan doc: https://claude.ai/artifact/UPnhLqTbxui94taiDAHFcp. Council notes: adaption/council-context.md. Read both.

Gate tasks for tonight (Mon 7 Dec 11 PM IST):
1. Eval harness: load NVIDIA's BFCL-Hi (search for the current dataset location), run Llama-3.2-3B-Instruct, score with AST match. Target: reproduce 33.8 (+/- 2). Also score Nemotron-Hindi-4B if feasible (published 52.8).
2. Baseline to beat: a translate-first pipeline (translate to English, then call) using Gemma 4B. It must score below 58, else our idea is weak; tell me.
3. Data: build a 200-row sample of training data in the Adaption Expand format and check Expand keeps at least 90% of argument values intact.
4. Write the quote request numbers: rows (20k), epochs, base model, so I can get a credit quote under 500.

Then (by Fri 11 Dec): "Kaho-Bench", 150 human-style romanized/code-mixed requests over services not in training. Lead the scorecard with call accuracy; report irrelevance separately. Pick checkpoints by our own AST score, not win rate.

Fallback if the gate fails: "Niyam" on IndicIFEval. Tell me clearly if we should switch.

Done means: eval.py reproducing the baseline, results.md with a table (model, BFCL-Hi, Kaho-Bench, irrelevance), and a go/no-go line at the top.
```

---

Rule: do not use or reference any of my earlier projects (GlyphGuard, Hermes, Reliance work). Fresh code only.

How to use: open Claude Code in this folder and paste the prompt inside the code block above. Files the prompt mentions are in this folder.

---

## Final submission checklist: Adaption (Kaho-Karo)

HackCulture. Window Thu 10 Dec 6 PM to Thu 17 Dec 11:59 PM IST, aim Wed 16 Dec. No edits after submit. Source: council-context.md (official page checked 6 Dec).

- [ ] Idea description (Sunita Devi, Gaya; one set of numbers everywhere)
- [ ] Hugging Face link: open model weights (fine-tuned Llama-3.2-3B) with a model card
- [ ] Kaggle link: the same model published on Kaggle
- [ ] Public repo: eval harness (`eval.py`), data pipeline, training config, how to reproduce
- [ ] Model card: base model, data (Adaptive Data / Expand), training (AutoScientist), intended use, limits, licence
- [ ] Docs and reproducible results: `results.md` table (model, BFCL-Hi, Kaho-Bench, irrelevance), baselines incl. translate-first, CIs if possible
- [ ] Evidence of using Adaptive Data, AutoScientist and Visualize (screenshots or linked rows) for criterion 4
- [ ] Kaho-Bench dataset (150 human-written requests) released, with a data-quality sheet
- [ ] Exact form fields and size limits on HackCulture [Guess] until the form opens on 10 Dec

Anything marked [Guess] is not confirmed on the official page. Verify it there before submitting.
