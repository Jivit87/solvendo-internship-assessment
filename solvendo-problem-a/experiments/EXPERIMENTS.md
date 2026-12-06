# Experiments log (Problem A)

## A1 — data deep-dive + harness (2026-12-06)
Harness: `experiments/evaluate.py` (own F1 vs sample_key, scored only on the 2,500 sample A-ids, bootstrap CI).
Sanity: key-as-prediction → F1 1.00; always-wrong → 0.00; exact normalised-name over all A → P 0.20 R 0.61 F1 0.305.

Findings (sample = 2,569 key rows, 2,500 distinct A-ids, 1,649 true pairs, 920 A-ids with no match):
- ~36% of A rows have no B partner → need a reject threshold.
- 66 A-ids map to 2–3 B-ids; B (and A) contain duplicate records of the same company → output ALL matching B rows, no 1-to-1 assignment.
- registry_ref: equals the counterpart's once the leading A/B letter is dropped, 142/142 times when both present (~9% of pairs). Perfect-precision rule when available.
- jurisdiction agrees 100% when both present (1,405 pairs) → hard blocking key, but 8% blank on each side so blank must not block.
- city agrees only 82.6% raw (abbrevs SIN/CHI/MUN, case) → needs normalisation, soft signal.
- date: same year 98.9% but identical string only 19.9% → parse to (y, m, d) with DD/MM vs MM/DD ambiguity, year-only; ~38% blank.
- name: first token equal in 92.6%; most "different" names are abbreviations (Bros/Brothers, O/S/Overseas, Tech/Technologies, Pvt/Private, KK/Kabushiki Kaisha, AG/Aktiengesellschaft). ~1-in-9 true pairs have low token overlap and a few are genuinely different names with the same city+date (possible renames) → ceiling on recall from name alone.
- Exact-name baseline precision is poor because of empty/punctuation names colliding (checked below) and name collisions across jurisdictions.
- CONFIRMED: ~0.6% of names are empty (313 in A, 327 in B). Empty==empty explains most exact-name false positives. 5 of 12 empty-name sample rows still have a true match → rely on other fields (registry_ref, city, date, address) for them, never on name equality.

## A2 — baseline matcher (2026-12-06)
Code (stdlib only, ~150 lines): `src/normalize.py` (names/city/date) · `src/blocking.py` (candidate index) · `src/scoring.py` (pair score) · `src/match.py` (CLI + loader).
Tuning script: `experiments/tune.py` (threshold sweep + blocking-recall diagnosis).

Design
- Name: lower/ASCII, remove dots first (so `S.A.`→`sa`, `L.L.C.`→`llc`), `&`→and, `o/s`→overseas, expand abbreviations seen in A1 (bros, intl, pharma, tech, infra…), drop legal-form words → "core" tokens.
- Blocking: index B by 6-char prefix of each core token (skip keys with >300 rows) + registry_ref (prefix letter stripped). Output ALL candidates above threshold (no 1-to-1), so B duplicates are kept.
- Score: 0.5·token Jaccard + 0.5·trigram Dice on cores; +0.10 city match / −0.10 conflict (prefix rule, city falls back to last part of address_line); date: +0.15 full compatible, +0.05 same year, −0.25 conflict (DD/MM vs MM/DD both accepted); jurisdiction conflict → reject; registry_ref equal → accept.
- Single threshold 0.75.

Results (sample key, 2,500 A rows, 1,649 true pairs):
| version | blocking recall | P | R | F1 (95% CI) | full-run time |
|---|---|---|---|---|---|
| prefix-4 blocking, th 0.62 | 0.628 | 0.762 | 0.620 | 0.684 | 5s |
| prefix-5, th 0.75 | 0.844 | 0.949 | 0.812 | 0.875 | – |
| **prefix-6, th 0.75 (baseline)** | **0.934** | **0.949** | **0.896** | **0.922 (0.912–0.933)** | **~6s, 1 core** |

- Lesson: first version looked "scoring-limited" but blocking recall (0.63) was the cap; 4-char prefixes are too generic (krit-iavi/-iwan/-ioss share a stem) so posting lists exceeded the cap and were dropped. Always measure candidate recall separately.
- Threshold curve is flat from 0.70–0.80 (F1 0.90–0.92); split-half check: 0.920 / 0.923. Caveat: threshold was picked on this same sample, so expect a small optimistic bias; hidden-set score likely ~0.90–0.92 if its noise matches.
- Format check passes (30,509 pairs). Runtime is ~6s vs 90s budget → lots of headroom for A3.

Remaining errors (fp 79, fn 172) and A3 ideas
- ~109 true pairs never become candidates: ~71 have genuinely different names (same city + date → likely renames), ~9 empty name on one side. Idea: second block on (jurisdiction, city, year/date) for these, accepted only with strong non-name evidence.
- ~60 more are candidates scored below 0.75 (heavy abbreviation/typo/missing fields). Idea: learn token weights (brand token rarer than "group"/"holdings"), typo-tolerant token match (Levenshtein≤1), use address_line.
- 79 false positives: probably same-brand/different-business or duplicate-ish names; inspect with a stricter rule on generic tokens.

## A3 — improvements, tested one at a time (2026-12-06)
Every improvement is a flag in `src/config.py`; `experiments/ablate.py` re-runs the table. "cand recall" = share of true pairs that reach the scorer (ceiling for R). F1 is at each row's best threshold (so slightly optimistic; the final number below uses a fixed threshold).

| variant | cand recall | P | R | F1 | Δ F1 vs A2 |
|---|---|---|---|---|---|
| A2 baseline (th 0.75) | 0.934 | 0.949 | 0.896 | 0.922 | – |
| + IDF token weights only | 0.934 | 0.994 | 0.840 | 0.910 | −0.012 |
| + typo-tolerant tokens only (edit dist ≤1) | 0.934 | 0.976 | 0.905 | 0.939 | +0.017 |
| + geo block only (city+full date, bonus 0.4) | 0.947 | 0.993 | 0.867 | 0.926 | +0.004 |
| typo + geo | 0.947 | 0.993 | 0.899 | 0.944 | +0.022 |
| typo + geo + city/date conflict penalties (0.3/0.4) | 0.947 | 0.991 | 0.909 | 0.948 | +0.026 |
| **+ truncated-token (prefix) match** | **0.947** | **0.990** | **0.914** | **0.950** | **+0.028** |
| same + IDF | 0.947 | 0.992 | 0.903 | 0.945 | worse → dropped |

What each did
- **Typo tolerance (+0.017)**: biggest single win; fixes `overesas`/`overseas`, `ilmited`, etc. Cand recall unchanged (blocking already finds them via other tokens) — it lifts *scores*.
- **Geo block (+0.004 alone, cand recall 0.934→0.947)**: recovers ~21 renamed/empty-name pairs. Small because most such pairs lack a city or a full date on one side — no signal exists for them. Needs the bonus to cross the threshold.
- **Conflict penalties (+0.004)**: from data, among near-identical names a city conflict is true in 5 pairs vs false in 44; a date conflict 2 vs 22. These are same-name homonyms in different cities. Penalties raised 0.10→0.30 (city) and 0.25→0.40 (date).
- **Prefix tokens (+0.002)**: `unit`→`united`, `bea`→`bearings` truncations. Marginal; kept (cheap).
- **IDF (−0.012 alone, −0.005 on top)**: rarity weighting hurt: brand tokens already dominate via trigram term; generic words ("exports","overseas") are useful tie-breakers. Dropped (flag stays, off).

### Final A3 (th 0.875 = middle of the 0.85–0.90 plateau, config in src/config.py)
Runtime: ~8s full run, 1 core (budget 90s).
**P 0.991 · R 0.913 · F1 0.951 (95% CI 0.943–0.958)** on the sample; split-halves F1 0.950 / 0.952. A2 was 0.922 → **+0.029**. Format check OK (29,542 pairs; 1,244 A's have 2 B partners, 29 have 3 → duplicate handling works). Candidate recall 0.934 → 0.947.
Threshold curve (F1): 0.70 .911 · 0.75 .943 · 0.80 .945 · 0.85 .950 · 0.90 .950 · 0.95 .946 — flat, so not knife-edge.

Remaining loss (fp 13, fn 143)
- ~88 true pairs never reach the scorer: different names (renames) with missing city and/or full date on a side, or empty name. No usable evidence in the row; ceiling ≈ 0.947 recall unless other signals exist.
- ~55 are candidates scored low (heavy corruptions like `bors` for `brothers`, `insd`, partial tokens).
- Caveats: thresholds/penalties were tuned on this sample (≈2.5k rows), so expect a small optimism gap on the hidden set; precision is now near-ceiling, so most remaining headroom is recall on hard pairs.

## A4 — deliverables + robustness (2026-12-06)
Deliverables in `solvendo-problem-a/`: `run.sh`, `SETUP.md`, `matches.csv` (29,542 pairs, format check OK), `claims.json`.

Clean-environment test (Docker daemon unavailable, so a stand-in): deliverable files copied to an empty dir, code dir read-only, `env -i PATH=/usr/bin:/bin` (picked up macOS system Python **3.9.6**), network denied via `sandbox-exec` (verified sockets fail), different cwd + relative paths → exit 0, byte-identical output (md5 9fff28c4…), ~13s. Bad args → usage message, exit 2. Output also identical across 5 PYTHONHASHSEED values (deterministic). Peak RAM 378 MB, ~8s normal.

Perturbation test (`experiments/perturb_test.py`, runs run.sh end-to-end on rebuilt files, truth mapped from the sample key):
| scenario | rows A/B | P | R | F1 |
|---|---|---|---|---|
| S1 shuffled rows + new ids | 50000/50000 | 0.991 | 0.913 | 0.951 |
| S2 +30% B-name typos, +15% city/date blanked | 50000/50000 | 0.993 | 0.834 | 0.906 |
| S3 half-size files | ~25000/25000 | 0.992 | 0.912 | 0.950 |
| S4 noise + half-size | ~25000/25000 | 0.984 | 0.821 | 0.895 |
Reading: no dependence on ids/order/size (S1, S3 = original). Heavier noise costs recall (typos in the first 6 chars of the brand token defeat blocking), precision stays ≥0.98. Possible future gain: typo-tolerant blocking (e.g. deletion-neighbourhood keys) — not done, since the given noise level doesn't need it.
Expected score filed in claims.json: P 0.98 / R 0.90 / F1 0.94 (sample 0.951 shaded ~1pt for tuning on the sample).
