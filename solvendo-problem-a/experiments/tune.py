#!/usr/bin/env python3
"""Threshold sweep + blocking-recall diagnosis on the sample A rows.   python3 -I experiments/tune.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, HERE)
from blocking import BIndex            # noqa: E402
from evaluate import evaluate, load_key  # noqa: E402
from match import load, scored_pairs    # noqa: E402
from scoring import score               # noqa: E402

D = os.path.join(HERE, "..")
sample, truth = load_key(os.path.join(D, "sample_key.csv"))
a_rows = [r for r in load(os.path.join(D, "register_a.csv")) if r["id"] in sample]
b_rows = load(os.path.join(D, "register_b.csv"))
bid = {r["id"]: i for i, r in enumerate(b_rows)}

idx = BIndex(b_rows)
tot = hit = 0
missed = []
for a in a_rows:
    cands = idx.candidates(a)
    for t in truth.get(a["id"], ()):
        tot += 1
        if bid[t] in cands:
            hit += 1
        else:
            missed.append((a, b_rows[bid[t]]))
print(f"blocking recall: {hit}/{tot} = {hit/tot:.3f}")

pairs = list(scored_pairs(a_rows, b_rows, floor=0.3))
print("threshold sweep")
for th in [0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8]:
    pred = {}
    for a, b, s in pairs:
        if s >= th:
            pred.setdefault(a, set()).add(b)
    m = evaluate(pred, sample, truth, boots=100)
    print(f"  th={th:.2f} P={m['precision']:.3f} R={m['recall']:.3f} F1={m['f1']:.3f}")
