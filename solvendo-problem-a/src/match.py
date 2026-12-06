#!/usr/bin/env python3
"""Baseline matcher.   python3 -I src/match.py register_a.csv register_b.csv matches.csv [threshold]"""
import csv
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocking import BIndex                                    # noqa: E402
from config import CFG                                         # noqa: E402
from normalize import city_norm, name_tokens, parse_date, trigrams  # noqa: E402
from scoring import score                                      # noqa: E402

THRESHOLD = 0.875


def load(path):
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            toks = name_tokens(r["name"])
            ref = r["registry_ref"].strip()
            rows.append({
                "id": r["record_id"], "tokens": toks, "grams": trigrams(" ".join(toks)),
                "jur": r["jurisdiction"].strip().upper(), "city": city_norm(r["city"], r["address_line"]),
                "date": parse_date(r["incorporated"]), "ref": ref[1:] if ref else "",
            })
    return rows


def attach_weights(*row_sets):
    """Per-token weight = log(1 + N/df) over both files if CFG['idf'], else 1."""
    df, n = {}, 0
    for rows in row_sets:
        for r in rows:
            n += 1
            for t in set(r["tokens"]):
                df[t] = df.get(t, 0) + 1
    for rows in row_sets:
        for r in rows:
            r["w"] = {t: (math.log(1 + n / df[t]) if CFG["idf"] else 1.0) for t in dict.fromkeys(r["tokens"])}


def scored_pairs(a_rows, b_rows, floor=0.3):
    """Yield (a_id, b_id, score) for every candidate scoring >= floor."""
    idx = BIndex(b_rows)
    for a in a_rows:
        for j in idx.candidates(a):
            s = score(a, b_rows[j])
            if s is not None and s >= floor:
                yield a["id"], b_rows[j]["id"], s


def main(path_a, path_b, out, threshold=THRESHOLD):
    a_rows, b_rows = load(path_a), load(path_b)
    attach_weights(a_rows, b_rows)
    n = 0
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for a_id, b_id, s in scored_pairs(a_rows, b_rows, floor=threshold):
            w.writerow([a_id, b_id])
            n += 1
    print(f"wrote {n:,} pairs to {out}")


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    main(*sys.argv[1:4], *(float(x) for x in sys.argv[4:]))
