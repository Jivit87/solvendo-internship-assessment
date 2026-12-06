#!/usr/bin/env python3
"""Ablation: each improvement alone and combined, vs the A2 baseline.   python3 -I experiments/ablate.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, HERE)
from blocking import BIndex              # noqa: E402
from config import CFG                   # noqa: E402
from evaluate import evaluate, load_key  # noqa: E402
from match import attach_weights, load, scored_pairs  # noqa: E402

D = os.path.join(HERE, "..")
sample, truth = load_key(os.path.join(D, "sample_key.csv"))
A_ALL, B = load(os.path.join(D, "register_a.csv")), load(os.path.join(D, "register_b.csv"))
A = [r for r in A_ALL if r["id"] in sample]
bid = {r["id"]: i for i, r in enumerate(B)}
THS = [x / 100 for x in range(50, 126, 5)]  # scores can exceed 1 (additive bonuses)


def run(name, **flags):
    CFG.update(idf=False, typo=False, prefix=False, geo=False, geo_bonus=0.0, city_pen=0.10, date_pen=0.25)
    CFG.update(flags)
    attach_weights(A_ALL, B)
    idx = BIndex(B)
    tot = hit = 0
    for a in A:
        c = idx.candidates(a)
        for t in truth.get(a["id"], ()):
            tot += 1
            hit += bid[t] in c
    pairs = list(scored_pairs(A, B, floor=0.4))
    best = None
    for th in THS:
        pred = {}
        for a, b, s in pairs:
            if s >= th:
                pred.setdefault(a, set()).add(b)
        m = evaluate(pred, sample, truth, boots=0 or 1)
        if best is None or m["f1"] > best[1]["f1"]:
            best = (th, m)
    th, m = best
    print(f"{name:34s} cand_recall={hit/tot:.3f}  best_th={th:.2f}  P={m['precision']:.3f} R={m['recall']:.3f} F1={m['f1']:.3f}")


if __name__ == "__main__":
    base = dict(typo=True, geo=True, geo_bonus=0.4)
    run("A2 baseline")
    run("typo + geo (A3 step 1-3)", **base)
    for cp, dp in [(0.3, 0.25), (0.5, 0.25), (0.3, 0.4), (0.5, 0.5), (0.8, 0.5)]:
        run(f"  + penalties city {cp} date {dp}", **base, city_pen=cp, date_pen=dp)
    run("  + prefix tokens (pen .5/.5)", **base, city_pen=0.5, date_pen=0.5, prefix=True)
    run("  + idf  (pen .5/.5)", **base, city_pen=0.5, date_pen=0.5, idf=True)
