#!/usr/bin/env python3
"""Generalisation check: rebuild the data with new ids / extra noise / fewer rows, keep the ground truth
by mapping the sample key, run ./run.sh end-to-end and score.
    python3 -I experiments/perturb_test.py WORKDIR
The hidden test files are a different pair, so this checks the pipeline does not depend on ids, row order,
exact noise levels or file size. (Ground truth exists only for the 2,500 sample A-ids.)"""
import csv
import os
import random
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
from evaluate import evaluate, load_key, load_pred  # noqa: E402


def read(p):
    with open(p, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def typo(s, rng):
    if len(s) < 4:
        return s
    i = rng.randrange(1, len(s) - 1)
    k = rng.randrange(3)
    return s[:i] + s[i + 1:] if k == 0 else s[:i] + s[i + 1] + s[i] + s[i + 2:] if k == 1 else s[:i] + rng.choice("aeiourstn") + s[i + 1:]


def build(scn, rng, wd):
    fa, A = read(os.path.join(D, "register_a.csv"))
    fb, B = read(os.path.join(D, "register_b.csv"))
    sample, truth = load_key(os.path.join(D, "sample_key.csv"))
    if scn["noise"]:
        for r in B:
            if rng.random() < 0.30:
                r["name"] = typo(r["name"], rng)
            if rng.random() < 0.15:
                r["city"] = ""
            if rng.random() < 0.15:
                r["incorporated"] = ""
    if scn["keep"] < 1:       # keep a random subset of each file (always keep sample A rows' own row)
        A = [r for r in A if rng.random() < scn["keep"]]
        B = [r for r in B if rng.random() < scn["keep"]]
    rng.shuffle(A), rng.shuffle(B)
    ida = {r["record_id"]: f"A{n:06d}" for n, r in enumerate(A, 7)}
    idb = {r["record_id"]: f"B{n:06d}" for n, r in enumerate(B, 7)}
    for r in A:
        r["record_id"] = ida[r["record_id"]]
    for r in B:
        r["record_id"] = idb[r["record_id"]]
    sample2 = {ida[a] for a in sample if a in ida}
    truth2 = {ida[a]: {idb[b] for b in bs if b in idb} for a, bs in truth.items() if a in ida}
    for name, f, rows in (("register_a.csv", fa, A), ("register_b.csv", fb, B)):
        with open(os.path.join(wd, name), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=f)
            w.writeheader()
            w.writerows(rows)
    return sample2, truth2, len(A), len(B)


SCENARIOS = [
    ("S1 reshuffled + new ids", dict(noise=False, keep=1.0)),
    ("S2 extra noise (30% B typos, +15% city/date blanked)", dict(noise=True, keep=1.0)),
    ("S3 half-size files", dict(noise=False, keep=0.5)),
    ("S4 extra noise + half-size", dict(noise=True, keep=0.5)),
]

if __name__ == "__main__":
    base = sys.argv[1]
    for i, (label, scn) in enumerate(SCENARIOS, 1):
        wd = os.path.join(base, f"s{i}")
        os.makedirs(wd, exist_ok=True)
        sample, truth, na, nb = build(scn, random.Random(100 + i), wd)
        out = os.path.join(wd, "matches.csv")
        t = time.time()
        subprocess.run([os.path.join(D, "run.sh"), os.path.join(wd, "register_a.csv"),
                        os.path.join(wd, "register_b.csv"), out], check=True, stdout=subprocess.DEVNULL)
        dt = time.time() - t
        m = evaluate(load_pred(out), sample, truth, boots=100)
        print(f"{label:55s} rows {na}/{nb}  {dt:4.1f}s  P={m['precision']:.3f} R={m['recall']:.3f} "
              f"F1={m['f1']:.3f} (CI {m['f1_lo']:.3f}-{m['f1_hi']:.3f})")
