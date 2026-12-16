"""BFCL-Hi eval harness (prompt mode, BFCL v2 live categories).

Reuses the official bfcl_eval pieces so scores are comparable:
  system prompt  -> bfcl_eval.model_handler.utils.system_prompt_pre_processing_chat_model
  output decode  -> bfcl_eval.model_handler.utils.default_decode_ast_prompting
  AST scoring    -> bfcl_eval.eval_checker.ast_eval.ast_checker
  (ir)relevance  -> same rule as bfcl_eval eval_runner: a decodable non-empty call == "called"
Inference runs locally with mlx-lm (greedy). Results are cached per item in a JSONL file, so reruns resume.

  python eval.py run   --model mlx-community/Llama-3.2-3B-Instruct --tag llama32-3b
  python eval.py run   --model mlx-community/gemma-3-4b-it-bf16 --tag gemma3-4b-tf --translate-first --per-cat 120
  python eval.py score --tag llama32-3b
  python eval.py run   --data kaho_bench --model ... --tag kb-llama32-3b   # Kaho-Bench (same layout, per-language report)
"""
import argparse, copy, json, random, time
from pathlib import Path

from bfcl_eval.constants.enums import Language, ReturnFormat
from bfcl_eval.eval_checker.ast_eval.ast_checker import ast_checker
from bfcl_eval.model_handler.utils import default_decode_ast_prompting, system_prompt_pre_processing_chat_model
from bfcl_eval.utils import _func_doc_language_specific_pre_processing, is_empty_output, is_function_calling_format_output

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "bfcl_hi"
RUNS = ROOT / "runs"
CATS = ["simple", "multiple", "parallel", "parallel_multiple", "relevance", "irrelevance"]
AST_CATS = CATS[:4]
# ast_checker looks the model name up in BFCL's registry (only for the "." -> "_" rule); Llama keeps dots.
REGISTRY_NAME = "meta-llama_Llama-3.2-3B-Instruct-FC"


def load(cat):
    if not (DATA / f"BFCL_v2_live_{cat}.json").exists():  # Kaho-Bench has no relevance file
        return []
    items = [json.loads(l) for l in open(DATA / f"BFCL_v2_live_{cat}.json")]
    ans_file = DATA / "possible_answer" / f"BFCL_v2_live_{cat}.json"
    answers = {}
    if ans_file.exists():
        answers = {a["id"]: a["ground_truth"] for a in map(json.loads, open(ans_file))}
    for it in items:
        it["category"] = cat
        it["ground_truth"] = answers.get(it["id"])
    return items


def messages_for(item):
    """BFCL prompt mode: function docs + format rules go into the system prompt."""
    functions = _func_doc_language_specific_pre_processing(copy.deepcopy(item["function"]), "live_" + item["category"])
    q = copy.deepcopy(item["question"])
    if q and isinstance(q[0], list):  # v3+ format nests turns; v2 is a flat message list
        q = q[0]
    msgs = system_prompt_pre_processing_chat_model(q, functions, item["id"])
    if item.get("today"):  # Kaho-Bench items carry an anchor date (same line build_train.py adds)
        msgs[0]["content"] = msgs[0]["content"].rstrip() + f"\n\nToday's date is {item['today']}."
    return msgs


def llama3_prompt(messages):
    """Same string BFCL's LlamaHandler builds for Llama 3.x."""
    s = "<|begin_of_text|>"
    for m in messages:
        s += f"<|start_header_id|>{m['role']}<|end_header_id|>\n\n{m['content'].strip()}<|eot_id|>"
    return s + "<|start_header_id|>assistant<|end_header_id|>\n\n"


def build_prompt(tokenizer, messages, model_id):
    if "llama-3" in model_id.lower():
        return llama3_prompt(messages)
    if "gemma" in model_id.lower():  # Gemma has no system role: BFCL's Gemma handler folds it into the first user turn
        msgs = copy.deepcopy(messages)
        if msgs[0]["role"] == "system":
            sys_msg = msgs.pop(0)["content"]
            msgs[0]["content"] = sys_msg + "\n\n" + msgs[0]["content"]
        merged = []  # Gemma's template needs strict user/assistant alternation: join consecutive same-role turns
        for m in msgs:
            if merged and merged[-1]["role"] == m["role"]:
                merged[-1]["content"] += "\n\n" + m["content"]
            else:
                merged.append(dict(m))
        msgs = merged
        return tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    # Qwen3.5 opens a <think> block by default; BFCL prompt mode wants the call directly, and the SFT target is
    # rendered after an empty think block, so eval with thinking off: "<think>\n\n</think>\n\n" prefilled.
    return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, **chat_kwargs(model_id))


def chat_kwargs(model_id):
    return {"enable_thinking": False} if "qwen" in model_id.lower() else {}


TRANSLATE_PROMPT = ("Translate the following text to English. Keep names, numbers, codes and IDs exactly as they are. "
                    "Output only the translation.\n\n")


def pick_items(cats, per_cat, seed):
    out = []
    for c in cats:
        items = load(c)
        if per_cat:
            random.Random(seed).shuffle(items)
            items = items[:per_cat]
        out += items
    return out


def cmd_run(a):
    from mlx_lm import load as mlx_load, generate

    model, tok = mlx_load(a.model, adapter_path=a.adapter)
    out = RUNS / f"{a.tag}.jsonl"
    out.parent.mkdir(exist_ok=True)
    done = {json.loads(l)["id"] for l in open(out)} if out.exists() else set()
    items = [i for i in pick_items(a.cats, a.per_cat, a.seed) if i["id"] not in done]
    print(f"{len(done)} cached, {len(items)} to run -> {out}")
    t0 = time.time()
    with open(out, "a") as f:
        for n, it in enumerate(items, 1):
            translation = None
            if a.translate_first:  # baseline: translate the user turn(s) to English with the same model, then call
                it = copy.deepcopy(it)
                q = it["question"][0] if it["question"] and isinstance(it["question"][0], list) else it["question"]
                for m in q:
                    if m["role"] == "user":
                        tp = tok.apply_chat_template([{"role": "user", "content": TRANSLATE_PROMPT + m["content"]}],
                                                     tokenize=False, add_generation_prompt=True, **chat_kwargs(a.model))
                        m["content"] = translation = generate(model, tok, prompt=tok.encode(tp, add_special_tokens=False),
                                                              max_tokens=400, verbose=False).strip()
            prompt = build_prompt(tok, messages_for(it), a.model)
            ids = tok.encode(prompt, add_special_tokens=False)
            t = time.time()
            text = generate(model, tok, prompt=ids, max_tokens=a.max_tokens, verbose=False)
            f.write(json.dumps({"id": it["id"], "category": it["category"], "output": text,
                                "prompt_tokens": len(ids), "translation": translation, "secs": round(time.time() - t, 2)}, ensure_ascii=False) + "\n")
            f.flush()
            if n % 25 == 0:
                el = time.time() - t0
                print(f"{n}/{len(items)}  {el/n:.1f}s/item  eta {el/n*(len(items)-n)/60:.0f} min", flush=True)


def score_item(it, output):
    cat = it["category"]
    try:
        decoded = default_decode_ast_prompting(output, ReturnFormat.PYTHON, False)
    except Exception:
        decoded = None
    if cat in ("relevance", "irrelevance"):
        called = decoded is not None and not is_empty_output(decoded)
        return (not called) if cat == "irrelevance" else called
    if decoded is None or not is_function_calling_format_output(decoded):
        return False
    return ast_checker(it["function"], decoded, it["ground_truth"], Language.PYTHON, cat, REGISTRY_NAME)["valid"]


def cmd_score(a):
    items = {i["id"]: i for c in CATS for i in load(c)}
    rows = [json.loads(l) for l in open(RUNS / f"{a.tag}.jsonl")]
    by = {c: [] for c in CATS}
    for r in rows:
        by[r["category"]].append(score_item(items[r["id"]], r["output"]))
    res = {c: (sum(v) / len(v) * 100, len(v)) for c, v in by.items() if v}
    for c, (acc, n) in res.items():
        print(f"{c:18s} {acc:6.2f}  (n={n})")

    def weighted(cs):
        v = [x for c in cs for x in by[c]]
        return sum(v) / len(v) * 100 if v else float("nan")

    present = [c for c in CATS if by[c]]
    summary = {
        "per_category": {c: round(acc, 2) for c, (acc, _) in res.items()},
        "weighted_all": round(weighted(present), 2),
        "weighted_ast_only": round(weighted([c for c in AST_CATS if by[c]]), 2),
        "unweighted_mean_categories": round(sum(acc for acc, _ in res.values()) / len(res), 2),
        # for subset runs: per-category accuracy re-weighted by the full category sizes (equals weighted_all on full runs)
        "reweighted_to_full_set": round(
            sum(acc * sum(1 for i in items.values() if i["category"] == c) for c, (acc, _) in res.items())
            / sum(1 for i in items.values() if i["category"] in res), 2),
        "n": len(rows),
        "mean_secs_per_item": round(sum(r["secs"] for r in rows) / len(rows), 2),
    }
    langs = {}
    for r in rows:
        if "lang" in items[r["id"]]:
            langs.setdefault(items[r["id"]]["lang"], []).append(score_item(items[r["id"]], r["output"]))
    if langs:
        summary["per_language"] = {l: [round(sum(v) / len(v) * 100, 2), len(v)] for l, v in sorted(langs.items())}
    print(json.dumps(summary, indent=2))
    (RUNS / f"{a.tag}.score.json").write_text(json.dumps(summary, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--tag", required=True)
    r.add_argument("--adapter", default=None, help="mlx LoRA adapter dir (release.py to-mlx)")
    r.add_argument("--cats", nargs="+", default=CATS)
    r.add_argument("--per-cat", type=int, default=0, help="random subset per category (0 = all)")
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--max-tokens", type=int, default=512)
    r.add_argument("--translate-first", action="store_true", help="translate-then-call baseline")
    s = sub.add_parser("score")
    s.add_argument("--tag", required=True)
    for sp in (r, s):
        sp.add_argument("--data", default="bfcl_hi", help="folder under data/ in BFCL layout (bfcl_hi or kaho_bench)")
    a = p.parse_args()
    DATA = ROOT / "data" / a.data
    cmd_run(a) if a.cmd == "run" else cmd_score(a)
