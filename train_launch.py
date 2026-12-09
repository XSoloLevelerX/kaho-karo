"""AutoScientist SFT run for Kaho-Karo. Nothing here spends credits unless you pass --i-approve-spend.

  python train_launch.py plan                                   # offline: print the config and data stats
  python train_launch.py upload                                 # upload data/train.jsonl in raw mode, print dataset_id
  python train_launch.py recommend --dataset-id DS              # derived hyperparams, launches nothing
  python train_launch.py launch --dataset-id DS --i-approve-spend   # Amartya only, after the app quote

The run config lives in RUN below so the README / model card can quote it exactly.
AutoScientist picks its best iteration by win rate vs the base model; we pick by our own AST score on
data/train_dev.jsonl and BFCL-Hi (see eval.py), not by win rate.
"""
import argparse, json, statistics, sys
from pathlib import Path

ROOT = Path(__file__).parent
TRAIN = ROOT / "data" / "train.jsonl"

RUN = {
    "model": "meta-llama/Llama-3.2-3B-Instruct",
    "training_method": "instruction",          # SFT
    "data_format": "chat",                     # prompt cell is a [system, user] turn array, same as eval.py
    "column_mapping": {"prompt": "prompt", "completion": "completion"},
    "hyperparams": {"training_type": "lora"},  # only override: LoRA keeps the run cheap; rest is AutoScientist's recipe
    "augmentation_domain_rows": 0,
    "augmentation_general_rows": 0,            # [Guess] second quote with 4,000 general rows if credits allow
    "max_iterations": 2,
    "idempotency_key": "kaho-karo-sft-run1",
}


def stats():
    rows = [json.loads(l) for l in open(TRAIN)]
    langs = {}
    for r in rows:
        langs[r["lang"]] = langs.get(r["lang"], 0) + 1
    chars = [len(json.dumps(r["prompt"], ensure_ascii=False)) + len(r["completion"]) for r in rows]
    return len(rows), langs, statistics.mean(chars)


def main(a):
    if a.cmd == "plan":
        n, langs, mc = stats()
        print(json.dumps(RUN, indent=2))
        print(f"{TRAIN}: {n} rows, langs {langs}, mean {mc:.0f} chars/row")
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
    main(p.parse_args())
