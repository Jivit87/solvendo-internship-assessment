# Solvendo Internship 2026 — submission

Two problems, both solved. Deadline: Sun 6 Dec 2026, 23:59 IST → hr@solvendo.io.

| | Problem A — The Reconciler | Problem B — The Verifier |
|---|---|---|
| Task | match companies across two 50k-row registers | verify 30 geopolitics claims, with calibrated confidence |
| Answer | `solvendo-problem-a/matches.csv` | `solvendo-problem-b/answers.json` |
| Run / how | `./run.sh register_a.csv register_b.csv matches.csv` (stdlib Python 3, offline, ~8 s, 1 core) | `python3 research/build_answers.py` regenerates both JSON files from the evidence table |
| Expected score | P 0.98 · R 0.90 · F1 0.94 (`claims.json`; sample F1 0.951) | 28/30 correct, Brier 0.114 (`claims_check.json`) |
| Notes | `experiments/EXPERIMENTS.md` | `research/B1…B3_*.md` |

```
.
├── README.md                    this file
├── SUBMISSION_CHECKLIST.md      final checks against the brief
├── RESEARCH.md                  first-pass reading of the brief and data
├── PROMPT_HISTORY.md            my prompts, verbatim, with outcome notes
├── prompt_history_raw/          full exported conversation transcript (in the zip)
├── solvendo-problem-a/
│   ├── run.sh  SETUP.md  matches.csv  claims.json      (required deliverables)
│   ├── src/                     normalize, blocking, scoring, match, config
│   ├── experiments/             evaluate.py (own F1 scorer), tune, ablate, perturb_test, EXPERIMENTS.md
│   └── check_format.py          (given)
└── solvendo-problem-b/
    ├── answers.json  claims_check.json                 (required deliverables)
    ├── research/                B1, B2 (evidence), B3 (calibration), build_answers.py
    └── claims.json  check_format.py                    (given)
```

Solvendo's own files (the brief PDF, the e-mail, `register_a/b.csv`, `sample_key.csv`) are not republished here;
put the two registers next to `run.sh` (or pass their paths) to run Problem A.

## How the work went (one step at a time)
1. Research, folder layout, prompt tracking · 2. A1 data deep-dive + own F1 scorer · 3. A2 baseline (F1 0.922)
4. A3 improvements, each ablated (F1 0.951) · 5. A4 run.sh/SETUP/claims + clean-room and perturbation tests
6. B1 claims 1–15 · 7. B2 claims 16–30 · 8. B3 calibration + answers · 9. final packaging and checklist.
