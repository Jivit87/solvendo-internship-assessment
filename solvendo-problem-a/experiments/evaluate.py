#!/usr/bin/env python3
"""Our own scorer for Problem A (Solvendo's scorer is hidden).

    python3 -I experiments/evaluate.py matches.csv [sample_key.csv]

Only the 2,500 A-ids in sample_key.csv have known answers, so we score ONLY on those:
  * predictions whose A-id is outside the sample are ignored (we can't judge them)
  * predictions for a sample A-id that has NO true match count as false positives
  * precision = correct / predicted-in-sample ; recall = correct / true pairs in sample
Also prints a bootstrap (over sample A-ids) 95% interval, because 2,500 rows is a noisy ruler.

Caveat: the sample is A-side only, so precision here is a fair estimate for the A rows
but says nothing about how B-side duplicates beyond the sample behave. The hidden set is a
different pair of files, so treat the number as an estimate, not a promise.
"""
import csv
import random
import sys
from collections import defaultdict


def load_key(path):
    truth, sample = defaultdict(set), set()
    for row in csv.reader(open(path, newline="", encoding="utf-8")):
        if not row or row[0] == "a_record_id":
            continue
        sample.add(row[0])
        if len(row) > 1 and row[1].strip():
            truth[row[0]].add(row[1].strip())
    return sample, truth


def load_pred(path):
    pred = defaultdict(set)
    for row in csv.reader(open(path, newline="", encoding="utf-8")):
        if len(row) >= 2 and row[0].strip():
            pred[row[0].strip()].add(row[1].strip())
    return pred


def counts(ids, pred, truth):
    tp = fp = fn = 0
    for a in ids:
        p, t = pred.get(a, set()), truth.get(a, set())
        tp += len(p & t)
        fp += len(p - t)
        fn += len(t - p)
    return tp, fp, fn


def prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    return p, r, (2 * p * r / (p + r) if p + r else 0.0)


def evaluate(pred, sample, truth, boots=300, seed=0):
    ids = sorted(sample)
    tp, fp, fn = counts(ids, pred, truth)
    p, r, f = prf(tp, fp, fn)
    rng, fs = random.Random(seed), []
    for _ in range(boots):
        s = [ids[rng.randrange(len(ids))] for _ in ids]
        fs.append(prf(*counts(s, pred, truth))[2])
    fs.sort()
    return dict(precision=p, recall=r, f1=f, f1_lo=fs[int(.025 * boots)], f1_hi=fs[int(.975 * boots)],
                tp=tp, fp=fp, fn=fn)


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    sample, truth = load_key(sys.argv[2] if len(sys.argv) == 3 else "sample_key.csv")
    m = evaluate(load_pred(sys.argv[1]), sample, truth)
    print(f"P={m['precision']:.4f} R={m['recall']:.4f} F1={m['f1']:.4f} "
          f"(95% CI {m['f1_lo']:.3f}-{m['f1_hi']:.3f})  tp={m['tp']} fp={m['fp']} fn={m['fn']}")
