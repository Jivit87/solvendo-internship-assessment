# Solvendo Internship 2026 — Problem A (Reconciler) and Problem B (Verifier)

Both problems are solved and checked against the brief. Status, scores and known gaps are below;
the line-by-line check against the brief is in [`SUBMISSION_CHECKLIST.md`](SUBMISSION_CHECKLIST.md).

| | Problem A — The Reconciler | Problem B — The Verifier |
|---|---|---|
| Task | match companies across two noisy 50,000-row registers | judge 30 geopolitics claims against official documents, with calibrated confidence |
| Answer | `solvendo-problem-a/matches.csv` (29,542 pairs) | `solvendo-problem-b/answers.json` (30 verdicts) |
| Expected score | P 0.98 · R 0.90 · F1 **0.94** (`claims.json`) | ≈28/30 correct, Brier **0.114** (`claims_check.json`) |
| Measured | sample key: P 0.991 · R 0.913 · F1 **0.951** (95% CI 0.943–0.958) | no key exists; self-assessed from verbatim official text |
| Constraints | ~8 s, 1 core, offline, Python 3 standard library only | primary sources only (UNTC, WTO, NATO) |

## Quick start

**Problem A** — put Solvendo's `register_a.csv` and `register_b.csv` next to `run.sh` (they are not in this repo):

```bash
cd solvendo-problem-a
./run.sh register_a.csv register_b.csv matches.csv             # nothing to install, see SETUP.md
python3 check_format.py matches.csv                             # format check
python3 -I experiments/evaluate.py matches.csv sample_key.csv   # own F1 scorer (needs the sample key)
```

**Problem B**

```bash
cd solvendo-problem-b
python3 research/build_answers.py                               # regenerates answers.json + claims_check.json
python3 check_format.py answers.json claims.json                # format check
```

## Problem A — how it works
Pipeline in `solvendo-problem-a/src/`: **normalise → block → score → threshold**.
- `normalize.py`: names lower-cased and ASCII-folded, dotted forms joined (`S.A.` → `sa`), abbreviations expanded, legal forms dropped; city with fallback to the end of `address_line`; dates parsed with DD/MM and MM/DD both kept.
- `blocking.py`: index B on 6-character token prefixes (plus `registry_ref` and a city+date key), so 2.5 billion pairs become a few hundred candidates per row.
- `scoring.py`: trigram + token similarity, tolerant of typos and truncation; city/date agreement adds, conflicts subtract; a jurisdiction conflict rejects; a matching `registry_ref` accepts.
- `match.py`: one threshold (0.875). All matches are output, so duplicate B records are kept (1-to-many).

What moved the score (sample F1; each step was ablated on its own, details in `experiments/EXPERIMENTS.md`):

| step | candidate recall | F1 |
|---|---|---|
| baseline with 4-character blocking | 0.63 | 0.684 |
| fix blocking (6-character keys) | 0.93 | 0.922 |
| + typo tolerance, city+date block, conflict penalties, truncated tokens | 0.95 | **0.951** |
| IDF token weighting | — | worse, dropped |

Robustness (`experiments/perturb_test.py`, rebuilt data run end to end through `run.sh`): new ids and shuffled rows
F1 0.951, half-size files 0.950, so no dependence on ids, order or size. With much heavier synthetic noise F1 falls to
about 0.90 while precision stays at 0.98 or above. Output is deterministic and identical across Python hash seeds.

## Problem B — how it works
Each claim was read against the official document (UN Treaty Collection status pages, WTO and NATO pages), not news.
Result: **13 supported · 11 contradicted · 6 unverifiable**. The recurring traps:
- signatories confused with parties (c-05, c-07, c-17, c-26, c-28);
- off-by-one ordinals and dates (c-14, c-21);
- a stale fact (c-10: the US has left the Paris Agreement twice);
- claims whose only source is anonymous or confidential, which are `unverifiable` by design.

Confidences run 0.70–0.98, never 1.0 or 0.34, and are set from how directly a verbatim official line settles the claim;
the least certain are c-09 (0.70) and c-18 (0.78). Evidence is in `research/B1_*.md` and `B2_*.md`; the method and the
expected Brier are in `research/B3_calibration.md`.

## Repository layout
```
.
├── README.md  SUBMISSION_CHECKLIST.md  RESEARCH.md  PROMPT_HISTORY.md  PROMPT_HISTORY.pdf
├── solvendo-problem-a/    run.sh  SETUP.md  matches.csv  claims.json  check_format.py (given)
│   ├── src/               the matcher
│   └── experiments/       own scorer, tuning, ablation, perturbation test, EXPERIMENTS.md
├── solvendo-problem-b/    answers.json  claims_check.json  claims.json (given)  check_format.py (given)
│   └── research/          evidence notes B1–B3 and build_answers.py
└── tools/                 make_submission.sh, verify_submission.sh
```
Not in the repo by design: Solvendo's brief, e-mail and data files, and the full raw conversation transcript
(it ships in the submission zip as `prompt_history_raw/`). `PROMPT_HISTORY.md` (also as `PROMPT_HISTORY.pdf`, made by `tools/make_prompt_pdf.py`) is the readable prompt log.

## Verification
`tools/make_submission.sh NAME RAW_HISTORY.md` builds the zip. `tools/verify_submission.sh NAME.zip DATA_DIR` unpacks it into an
empty folder and checks structure, both format checkers, and a Problem A run with the network denied, a stripped environment
and read-only code. All 27 checks passed at the last run (macOS only, see limits below).

## How the work went
One step at a time, each announced before and summarised after: research and layout → A1 data deep-dive and own scorer →
A2 baseline → A3 improvements → A4 deliverables and robustness tests → B1 claims 1–15 → B2 claims 16–30 →
B3 calibration → final packaging.

## Known limits
- Tested on macOS (Python 3.9.6 and 3.15), not on Linux; the code is standard-library Python and plain bash.
- Expected scores are self-assessed: Problem A's thresholds were tuned on the 2,500-row sample, and Problem B has no answer key.
- Problem A recall is capped near 0.95 by renamed or empty-name companies that carry no usable city or date.
- Some official pages (icc-cpi.int, un.org/bbnj, docs.un.org) returned 403; no Problem B verdict depends on them.
