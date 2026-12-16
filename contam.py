"""Contamination check: training seeds vs the two eval sets (BFCL-Hi, Kaho-Bench).

Counts (1) word 13-grams shared between seed queries and eval user turns, (2) 13-grams shared between
seed function docs and eval function docs, (3) function names shared (exact, and after stripping our
rename prefixes/namespaces, case-insensitive). Any non-zero count is listed so it can be inspected.

  python contam.py --seeds data/seed_6k.csv data/seed_3k.csv
"""
import argparse, json, re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
N = 13


def grams(text, n=N):
    w = re.findall(r"\w+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def base(name):
    name = name.split(".")[-1]
    name = re.sub(r"^(get_|do_|run_)", "", name)
    name = re.sub(r"_v2$", "", name)
    name = re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()  # camelCase -> snake_case
    return name


def eval_set(folder):
    qs, docs, names = set(), set(), set()
    for f in sorted((ROOT / "data" / folder).glob("BFCL_v2_live_*.json")):
        for line in open(f):
            it = json.loads(line)
            turns = it["question"][0] if it["question"] and isinstance(it["question"][0], list) else it["question"]
            for m in turns:
                if m["role"] == "user":
                    qs |= grams(m["content"])
            for fn in it["function"]:
                docs |= grams(json.dumps(fn, ensure_ascii=False))
                names.add(fn["name"])
    return qs, docs, names


def main(a):
    lines = [f"## Contamination check ({N}-gram, function names)", "",
             "| Seed | Eval set | Query 13-grams shared | Doc 13-grams shared | Function names shared (exact) | Shared after normalising |",
             "|---|---|---|---|---|---|"]
    for folder in ("bfcl_hi", "kaho_bench"):
        eq, ed, en = eval_set(folder)
        for seed in a.seeds:
            d = pd.read_csv(seed, dtype=str)
            sq = set().union(*(grams(q) for q in d["query"]))
            sd, sn = set(), set()
            for fs in d["functions"]:
                for fn in json.loads(fs):
                    sd |= grams(json.dumps(fn, ensure_ascii=False))
                    sn.add(fn["name"])
            exact = sn & en
            norm = {base(x) for x in sn} & {base(x) for x in en}
            lines.append(f"| {Path(seed).name} | {folder} | {len(sq & eq)} | {len(sd & ed)} | {len(exact)} | {len(norm)} |")
            for label, s in (("query", sq & eq), ("doc", sd & ed), ("name", exact), ("normalised name", norm)):
                if s:
                    print(f"{Path(seed).name} vs {folder} shared {label}: {sorted(s)[:10]}")
    print("\n".join(lines))
    if a.write:
        with open(ROOT / "results.md", "a") as f:
            f.write("\n" + "\n".join(lines) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--seeds", nargs="+", default=["data/seed_6k.csv", "data/seed_3k.csv"])
    p.add_argument("--write", action="store_true", help="append the table to results.md")
    main(p.parse_args())
