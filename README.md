# Solvendo Internship 2026 — submission

Deadline: Sun 6 Dec 2026, 23:59 IST. Send `yourname.zip` (one folder per problem) to hr@solvendo.io.

```
solvendo-internship-assessment/
├── README.md                  this file: plan + status
├── PROMPT_HISTORY.md          every prompt, verbatim, with outcome notes (deliverable)
├── RESEARCH.md                findings from reading the brief and data
├── mail_info.md               original email
├── Solvendo Internship 2026 - Two Problems.pdf
├── solvendo-problem-a/        The Reconciler (build)
│   ├── register_a.csv, register_b.csv, sample_key.csv, check_format.py   (given)
│   ├── src/                   matcher code
│   ├── experiments/           eval scripts + EXPERIMENTS.md log
│   ├── run.sh                 ./run.sh register_a.csv register_b.csv matches.csv   (to build)
│   ├── SETUP.md               offline install steps                                (to build)
│   ├── matches.csv            answer, no header                                    (to build)
│   └── claims.json            expected precision/recall/F1 + how measured         (to build)
└── solvendo-problem-b/        The Verifier (research)
    ├── claims.json, check_format.py                                                (given)
    ├── research/              per-claim notes + primary-source citations
    ├── answers.json           verdict, confidence, primary_source, reasoning       (to build)
    └── claims_check.json      expected_correct, expected_brier, how_measured       (to build)
```

## Plan (one step at a time; advance only when told)

1. [x] Research + folder structure + prompt tracking
2. [x] A1: Data deep-dive and evaluation harness (own F1 scorer against sample_key, caveats of the sample)
3. [x] A2: Baseline matcher (normalise names/legal suffixes, blocking, fuzzy score)
4. [x] A3: Improve using other fields (jurisdiction, city, date, address), 1-to-many handling, thresholding; stay under 90s, 1 core, offline
5. [ ] A4: run.sh, SETUP.md, matches.csv, claims.json, format check
6. [ ] B1: Source and verify claims 1–15 against primary documents
7. [ ] B2: Source and verify claims 16–30
8. [ ] B3: Calibrate confidences, answers.json, claims_check.json, format check
9. [ ] Final: package `yourname.zip`, export raw prompt history, checklist
