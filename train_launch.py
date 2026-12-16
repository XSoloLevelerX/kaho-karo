"""AutoScientist SFT run for Kaho-Karo. Nothing here spends credits unless you pass --i-approve-spend.

  python train_launch.py plan                                   # offline: print the config, data stats, format check
  python train_launch.py upload                                 # upload data/train.jsonl in raw mode, print dataset_id
  python train_launch.py recommend --dataset-id DS              # derived hyperparams, launches nothing
  python train_launch.py launch --dataset-id DS --i-approve-spend   # Amartya only, after the app quote

Base model: Qwen/Qwen3.5-4B by default (thinking off; see build_train.py). --base llama keeps the old
meta-llama/Llama-3.2-3B-Instruct config, which AutoScientist now rejects as deprecated (NOTES.md, Sat 12 Dec).
--train picks the JSONL (default data/train.jsonl).

The run config lives in RUN below so the README / model card can quote it exactly.
AutoScientist picks its best iteration by win rate vs the base model; we pick by our own AST score on
data/train_dev.jsonl and BFCL-Hi (see eval.py), not by win rate.
"""
import argparse, ast, json, statistics, sys
from collections import Counter
from pathlib import Path

EMPTY_THINK = "<think>\n\n</think>\n\n"  # same string as build_train.py --empty-think

ROOT = Path(__file__).parent
TRAIN = ROOT / "data" / "train.jsonl"

BASES = {"qwen": "Qwen/Qwen3.5-4B", "llama": "meta-llama/Llama-3.2-3B-Instruct"}

RUN = {
    "model": BASES["qwen"],
    "training_method": "instruction",          # SFT
    "data_format": "chat",                     # prompt cell is a [system, user] turn array, same as eval.py
    "column_mapping": {"prompt": "prompt", "completion": "completion"},
    "hyperparams": {"training_type": "lora"},  # only override: LoRA keeps the run cheap; rest is AutoScientist's recipe
    "augmentation_domain_rows": 0,
    "augmentation_general_rows": 0,            # [Guess] second quote with 4,000 general rows if credits allow
    "max_iterations": 1,                       # PLAN.md budget: run 1 capped at 650 credits
    "idempotency_key": "kaho-karo-sft-run1",   # main() appends the base, so qwen and llama never collide
}


def validate(rows):
    """Offline format check: [system, user] prompt, ASCII completion that is a call list or the refusal."""
    bad = Counter()
    for r in rows:
        p = r.get("prompt")
        if not (isinstance(p, list) and [m.get("role") for m in p] == ["system", "user"] and all(m.get("content") for m in p)):
            bad["prompt not [system, user]"] += 1
        if "Today's date is" not in p[0]["content"]:
            bad["no date line"] += 1
        c = r.get("completion", "")
        c = c[len(EMPTY_THINK):] if c.startswith(EMPTY_THINK) else c
        if not c or not c.isascii():
            bad["completion empty or non-ASCII"] += 1
        elif c.startswith("["):
            try:
                ast.parse(c)
            except SyntaxError:
                bad["call list does not parse"] += 1
        for k in ("row_id", "lang"):
            if not r.get(k):
                bad[f"missing {k}"] += 1
    return bad


def stats():
    rows = [json.loads(l) for l in open(TRAIN)]
    langs = {}
    for r in rows:
        langs[r["lang"]] = langs.get(r["lang"], 0) + 1
    chars = [len(json.dumps(r["prompt"], ensure_ascii=False)) + len(r["completion"]) for r in rows]
    return len(rows), langs, statistics.mean(chars), validate(rows)


def main(a):
    global TRAIN
    RUN["model"] = BASES[a.base]
    RUN["idempotency_key"] = f"kaho-karo-sft-run1-{a.base}"
    TRAIN = Path(a.train)
    if a.cmd == "plan":
        n, langs, mc, bad = stats()
        print(json.dumps(RUN, indent=2))
        print(f"{TRAIN}: {n} rows, langs {langs}, mean {mc:.0f} chars/row")
        print("format check:", "OK" if not bad else dict(bad))
        return
    if a.cmd == "launch" and not a.i_approve_spend:
        sys.exit("Refusing: launching spends credits. Get the app quote first, then pass --i-approve-spend.")
    from adaption import Adaption
    client = Adaption()
    if a.cmd == "upload":
        ds = client.datasets.upload_file(str(TRAIN), processing_mode="raw", column_mapping=RUN["column_mapping"])
        final = client.datasets.wait_for_completion(ds.dataset_id)
        print("dataset_id", ds.dataset_id, final.status, final.row_count)
        return
    if a.cmd == "recommend":
        rec = client.autoscientist.recommend_hyperparams(dataset_id=a.dataset_id, model=RUN["model"],
                                                         augmentation_domain_rows=RUN["augmentation_domain_rows"],
                                                         augmentation_general_rows=RUN["augmentation_general_rows"])
        print(rec.model_dump_json(indent=2))
        return
    if a.cmd == "launch":
        run = client.autoscientist.create(dataset_id=a.dataset_id, **RUN)
        print("run", run.id, run.status, "model", getattr(run, "model", None), "method", run.training_method)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["plan", "upload", "recommend", "launch"])
    p.add_argument("--dataset-id")
    p.add_argument("--i-approve-spend", action="store_true")
    p.add_argument("--base", choices=list(BASES), default="qwen", help="qwen (default) or the deprecated llama config")
    p.add_argument("--train", default=str(TRAIN), help="training JSONL to plan/upload")
    main(p.parse_args())
