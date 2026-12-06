# Research notes (step 1)

## Brief
- Two independent problems, both required. 7–9h estimated. Use AI; send untidy prompt history.
- Deliverable: `yourname.zip` with a folder per problem (or repo link).

## Problem A — Reconciler
**Task:** match company rows in `register_a.csv` to `register_b.csv` (~50k rows each). Output `matches.csv`, no header, `a_id,b_id`.
**Hard limits:** <90s, 1 CPU core, no internet, runs on *unseen* data (a second hidden pair of files) → must generalise, no hard-coding to these files. Linux, so `run.sh` + `SETUP.md`.
**Metric:** F1 on pairs (precision × recall); hidden key. Sample key = 2,500 A-rows with answers.

**Data profile (stdlib only; pandas is not installed here):**
- Columns: record_id, name, jurisdiction, city, address_line, incorporated, registry_ref. Null rates (same in A and B): jurisdiction 8%, city 22%, address 55%, incorporated 38%, registry_ref 72%.
- Jurisdictions: 10 countries (JP DE AE SG BR GB US NL IN FR), ~4.5k each.
- Name noise: case, legal-suffix variants (Ltd/Limited/LTD, LLC/L.L.C., PLC/p.l.c., BV/B.V., Pte Ltd/Pte Limited), `&`/`and`, abbreviations (Pharmaceuticals→Pharma, International→Intl.), double spaces.
- City noise: abbreviations (SIN, CHI, MUN), case, blanks. Dates: many formats (DD/MM/YYYY, MM/DD/YYYY, `4 Nov 1959`, ISO, year-only) — DD/MM vs MM/DD is ambiguous.
- registry_ref differs between files, so it is not a join key (maybe weak signal only; unverified).

**Traps found in `sample_key.csv` (this is the "first answer works but isn't good" part):**
1. Only 1,649 of 2,569 sample rows (~64%) have a B match → ~36% of A has **no** counterpart. Matching everything greedily wrecks precision. Needs a threshold / "no match" decision.
2. 69 A-ids appear more than once → **one A can match several B rows** (duplicate/many-to-many), so 1-to-1 assignment (Hungarian/greedy) would lose recall. (2 B-ids repeat too.) Needs a closer look at what these duplicates are.
3. Some key pairs have totally different names (e.g. `RAVITH CHEMICALS LLC` ↔ `Bharan Allied Pigments LLC`, `Kritioss Overseas Electronics BV` ↔ `Lorust Allied Castings B.V.`) with same jurisdiction/city/date → renamed companies. Pure name fuzziness gets a recall ceiling; other fields must carry them.
4. Sample is only A-side and only 2,500 rows: it can't measure false positives on B-rows whose A partner isn't in the sample, and the hidden data is "a second pair", so don't overfit to these IDs/names. Use cross-validation style thinking; report F1 with uncertainty.
5. Shipping constraint: 50k×50k = 2.5B pairs → need blocking (jurisdiction/prefix/token/n-gram index) to fit 90s on one core; pure-Python fuzzy scoring will be too slow without it. Prefer stdlib or tiny dependencies listed in SETUP.md (offline install!).

## Problem B — Verifier
**Task:** 30 geopolitics claims (as of 2026-12-04), each with a stated source. Verdict ∈ supported / contradicted / unverifiable + confidence 0.34–1.0 + primary_source + one-line reasoning.
**Scoring:** Brier over a 3-way distribution (confidence on chosen verdict, remainder split evenly). Honesty is optimal; confident-and-wrong is heavily penalised; correct "unverifiable" gets full marks.
**Rule:** "supported" only if the *primary official document* says so — treaty text, UNTC depositary status, WTO/NATO page; news/press release is not enough.

**First-pass triage of the claims (to be verified in B1/B2, NOT answers yet):**
- *Likely unverifiable by design* (anonymous/confidential/internal sources, no official doc): c-04, c-12, c-18(?), c-23, c-27, c-29.
- *Counts "currently"* (need UNTC/WTO live status as of 2026-12-04; model memory is stale — my training knowledge is not reliable for late-2026 numbers): c-02, c-05, c-17, c-26, c-28.
- *Date/number facts checkable from treaty text/depositary:* c-01, c-03, c-06, c-08, c-09, c-10, c-11, c-13, c-14, c-15, c-19, c-20, c-21, c-22, c-24, c-25, c-30.
- *Suspected plants (internal inconsistencies to check carefully):* c-07 vs c-16 (Tonga, 7 Jul 2026 — "100th party" via ICAN press release vs UNTC) and c-26 (96 parties); c-14 (Sweden joined 2024, not 2023); c-21 (Comoros "166th"? vs c-02 "164"); c-10 (US withdrew from Paris — check count/date, plus later 2025 re-withdrawal); c-05/c-04 (Hungary ICC withdrawal); c-01 (BBNJ in force date). Several claims where the stated source is a press release/news instead of the authority.
- Needs live web access to primary sources (UNTC, WTO, NATO, treaty texts). Plan: use browsing tools, record exact URL + retrieval date in `solvendo-problem-b/research/`.

## Layout decision
Kept the given `solvendo-problem-a/` and `solvendo-problem-b/` folders (data stays in place), added `src/`, `experiments/`, `research/`. The PDF exists at root and inside problem-a (identical).
