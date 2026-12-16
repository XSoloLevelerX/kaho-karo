"""Rebuild training rows from the seed + Expand output, in BFCL prompt mode (same messages eval.py sends).

Each output row: prompt = chat-turn array [system (BFCL tool prompt + today's date), user (query)],
completion = canonical call list (or the refusal sentence). The completion always comes from the seed,
never from Expand, so translation can't corrupt a target.

A fixed dev split (by row_id hash, ~300 seed rows and all their translations) is held out for picking
checkpoints by our own AST score.

  python build_train.py --seed data/seed_6k.csv --expanded data/expand_full.csv --out data/train.jsonl
"""
import argparse, copy, hashlib, json
from collections import Counter
from pathlib import Path

import pandas as pd
from bfcl_eval.model_handler.utils import system_prompt_pre_processing_chat_model
from bfcl_eval.utils import _func_doc_language_specific_pre_processing


# Qwen3.5's chat template renders a final assistant turn as "<think>\n\n</think>\n\n" + content, the same prefix
# eval.py gets with enable_thinking=False. --empty-think writes it into the completion explicitly: a no-op under that
# template (it re-parses the empty block), and a safeguard if the trainer concatenates raw text instead.
EMPTY_THINK = "<think>\n\n</think>\n\n"


def is_dev(row_id, dev_frac):
    return int(hashlib.sha1(row_id.encode()).hexdigest(), 16) % 10_000 < dev_frac * 10_000


def messages(query, functions, today, row_id):
    funcs = _func_doc_language_specific_pre_processing(copy.deepcopy(functions), "live_simple")
    msgs = system_prompt_pre_processing_chat_model([{"role": "user", "content": query}], funcs, row_id)
    assert msgs[0]["role"] == "system"
    msgs[0]["content"] = msgs[0]["content"].rstrip() + f"\n\nToday's date is {today}."
    return msgs


def main(a):
    seed = pd.read_csv(a.seed, dtype=str).set_index("row_id")
    pairs = [(rid, "en", r["query"]) for rid, r in seed.iterrows()]
    for path in a.expanded or []:
        exp = pd.read_csv(path, dtype=str)
        exp = exp[exp["target_language_code"] != "original"].dropna(subset=["row_id", "query"])
        pairs += [(r.row_id, r.target_language_code, r.query) for r in exp.itertuples()]
    out, dev = Path(a.out), Path(a.out).with_name(Path(a.out).stem + "_dev.jsonl")
    n = Counter()
    with open(out, "w") as ft, open(dev, "w") as fd:
        for rid, lang, q in pairs:
            s = seed.loc[rid]
            row = {"row_id": rid, "lang": lang, "service": s["service"],
                   "prompt": messages(q, json.loads(s["functions"]), s["today"], rid),
                   "completion": (EMPTY_THINK if a.empty_think else "") + s["completion"]}
            split = "dev" if is_dev(rid, a.dev_frac) else "train"
            (fd if split == "dev" else ft).write(json.dumps(row, ensure_ascii=False) + "\n")
            n[(split, lang)] += 1
    for split in ("train", "dev"):
        by = {l: c for (s_, l), c in sorted(n.items()) if s_ == split}
        print(f"{split}: {sum(by.values())} rows {by}")
    print("->", out, dev)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--seed", default="data/seed_6k.csv")
    p.add_argument("--expanded", nargs="*", help="check_expand-format CSVs (row_id, target_language_code, query)")
    p.add_argument("--dev-frac", type=float, default=0.05)
    p.add_argument("--out", default="data/train.jsonl")
    p.add_argument("--empty-think", action="store_true", help="prefix completions with an empty Qwen think block")
    main(p.parse_args())
