"""Expand pilot for gate check (c): translate the 200 seed queries to Hindi with Adaption, then audit.

Only the query is uploaded as `prompt` (with the call as `completion`), so Expand translates the user request;
training rows are rebuilt locally from the seed, as planned.

  export ADAPTION_API_KEY=...            # never commit it
  python expand_pilot.py                 # price only (estimate=True), spends nothing
  python expand_pilot.py --go            # upload, translate, download, run check_expand.py
  # full run (estimate first, then --go):
  python expand_pilot.py --tag full --seed data/seed_6k.csv --sample-rate 0.25 --languages hi bn ta te mr gu kn ml pa
Each distinct English query is uploaded once (no credits spent translating duplicates).
"""
import argparse, subprocess, sys
from pathlib import Path

import pandas as pd
from adaption import Adaption

ROOT = Path(__file__).parent


def main(a):
    client = Adaption()
    seed = pd.read_csv(a.seed, dtype=str)
    up = ROOT / "data" / f"expand_{a.tag}_upload.csv"
    uniq = seed.drop_duplicates("query")
    print(f"{len(seed)} seed rows, {len(uniq)} distinct queries uploaded")
    uniq[["query", "completion"]].rename(columns={"query": "prompt"}).to_csv(up, index=False)

    ds = client.datasets.upload_file(str(up), processing_mode="raw",
                                     column_mapping={"prompt": "prompt", "completion": "completion"})
    client.datasets.wait_for_completion(ds.dataset_id)
    est = client.datasets.translate(ds.dataset_id, sample_rate=a.sample_rate, languages=a.languages, estimate=True)
    print(f"source dataset {ds.dataset_id}: estimate {est.estimated_credits_consumed} credits "
          f"for {est.estimated_new_rows} new rows")
    if not a.go:
        print("estimate only; rerun with --go to spend credits")
        return
    if a.max_credits is not None and est.estimated_credits_consumed > a.max_credits:
        sys.exit(f"Refusing: estimate {est.estimated_credits_consumed} > --max-credits {a.max_credits}")

    run = client.datasets.translate(ds.dataset_id, sample_rate=a.sample_rate, languages=a.languages,
                                    idempotency_key=f"kaho-karo-{a.tag}-{'-'.join(a.languages)}-{a.sample_rate}")
    final = client.datasets.wait_for_completion(run.dataset_id)
    print("expanded", run.dataset_id, final.status, final.row_count)
    raw = ROOT / "data" / f"expand_{a.tag}_raw.csv"
    client.datasets.download(run.dataset_id, file_format="csv").write_to_file(str(raw))

    exp = pd.read_csv(raw, dtype=str)
    print("downloaded columns:", list(exp.columns))
    qcol = next(c for c in ("original_prompt", "prompt") if c in exp.columns)
    # map join id -> seed row_id through the untranslated source rows
    by_query = dict(zip(uniq["query"], uniq["row_id"]))  # first seed row with that query
    src = exp[exp["target_language_code"] == "original"]
    join_to_row = {j: by_query.get(q) for j, q in zip(src["translation_join_id"], src[qcol])}
    exp["row_id"] = exp["translation_join_id"].map(join_to_row)
    unmatched = exp["row_id"].isna().sum()
    print(f"rows not mapped to a seed row: {unmatched}")
    out = ROOT / "data" / f"expand_{a.tag}.csv"
    ccol = next((c for c in ("original_completion", "completion") if c in exp.columns), None)
    keep = {"row_id": "row_id", "target_language_code": "target_language_code", qcol: "query"}
    if ccol:
        keep[ccol] = "completion"
    exp[list(keep)].rename(columns=keep).to_csv(out, index=False)
    subprocess.run([sys.executable, str(ROOT / "check_expand.py"), "--seed", a.seed, "--expanded", str(out)], check=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--seed", default=str(ROOT / "data" / "seed_pilot.csv"))
    p.add_argument("--languages", nargs="+", default=["hi"])
    p.add_argument("--sample-rate", type=float, default=1.0)
    p.add_argument("--tag", default="pilot", help="names the output files and the idempotency key")
    p.add_argument("--go", action="store_true", help="actually run the translation (spends credits)")
    p.add_argument("--max-credits", type=float, help="with --go: stop before spending if the estimate is higher")
    main(p.parse_args())
