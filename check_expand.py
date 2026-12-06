"""Audit an Expand (translate/localize) output against the seed rows.

Gate rule: >= 90% of argument values must survive translation.
A value "survives" when the translated query still carries it so the canonical call is recoverable:
  - literal identifiers (PNR, account no., IFSC, PIN, mobile, consumer IDs, plain numbers) must appear verbatim
    after normalising Indic digits and removing thousands separators;
  - words that the translator is expected to change (city names, dates, "lakh") are not checked here; they are
    the canonicalisation the model has to learn, and the completion we train on is rebuilt from the seed row.
Also reports rows whose completion column was altered by Expand (should be 0; we rebuild it anyway).

  python check_expand.py --seed data/seed_pilot.csv --expanded data/expand_pilot.csv
"""
import argparse, json, re
import pandas as pd

INDIC_DIGITS = {}
for base in (0x0966, 0x09E6, 0x0A66, 0x0AE6, 0x0B66, 0x0BE6, 0x0C66, 0x0CE6, 0x0D66):  # deva, beng, guru, guj, odia, tam, tel, kan, mal
    for i in range(10):
        INDIC_DIGITS[chr(base + i)] = str(i)


def norm(text: str) -> str:
    text = "".join(INDIC_DIGITS.get(ch, ch) for ch in str(text))
    return re.sub(r"(?<=\d)[,\s](?=\d)", "", text).upper()


def literal_values(values, query_en):
    out = []
    for v in values:
        s = str(v)
        if re.fullmatch(r"[A-Z0-9]{4,}", s.upper()) and any(ch.isdigit() for ch in s) and s.upper() in norm(query_en):
            out.append(s)
    return out


def main(a):
    seed = pd.read_csv(a.seed, dtype=str).set_index("row_id")
    exp = pd.read_csv(a.expanded, dtype=str)
    qcol = a.query_col
    if "target_language_code" in exp:
        exp = exp[exp["target_language_code"] != "original"]
    total = kept = changed_completion = 0
    per_lang, misses = {}, []
    for _, r in exp.iterrows():
        sid = r[a.id_col]
        if sid not in seed.index:
            continue
        s = seed.loc[sid]
        lang = r.get("target_language_code", "?")
        vals = literal_values(json.loads(s["values"]), s["query"])
        q = norm(r[qcol])
        for v in vals:
            ok = v.upper() in q
            total += 1
            kept += ok
            pl = per_lang.setdefault(lang, [0, 0])
            pl[0] += ok
            pl[1] += 1
            if not ok:
                misses.append((sid, lang, v, r[qcol]))
        if "completion" in r and isinstance(r["completion"], str) and r["completion"] != s["completion"]:
            changed_completion += 1
    rate = kept / total * 100 if total else float("nan")
    print(f"literal values kept: {kept}/{total} = {rate:.1f}%  (gate >= 90%: {'PASS' if rate >= 90 else 'FAIL'})")
    for lang, (k, n) in sorted(per_lang.items()):
        print(f"  {lang:12s} {k}/{n} = {k/n*100:.1f}%")
    print(f"rows with altered completion: {changed_completion}")
    for m in misses[:15]:
        print("MISS", m)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--seed", required=True)
    p.add_argument("--expanded", required=True)
    p.add_argument("--query-col", default="query")
    p.add_argument("--id-col", default="row_id", help="column carrying the seed row_id through Expand")
    main(p.parse_args())
