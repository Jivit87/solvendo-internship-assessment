# Final submission checklist (checked 2026-12-06, ~19:30 IST; deadline 23:59 IST same day)

Verified by `tools/verify_submission.sh jivit.zip <data dir>`: the zip is unpacked into an empty folder and everything below is
run from that copy (not from the working tree).

## Requirements from the brief
| # | Requirement (brief) | Status | Evidence |
|---|---|---|---|
| 1 | One archive `yourname.zip` with a folder for each problem | ✅ | `jivit.zip` → `solvendo-problem-a/`, `solvendo-problem-b/` (+ README, checklist, prompt history at root) |
| **A** | `matches.csv`, two columns, **no header** | ✅ | `solvendo-problem-a/matches.csv`, 29,542 pairs; first row is data |
| A | `run.sh` — `./run.sh register_a.csv register_b.csv matches.csv` | ✅ | executable bit preserved in the zip; works from any cwd |
| A | Works on clean Linux, no internet; `SETUP.md` with install steps | ✅ (see gap 3) | stdlib-only Python 3, nothing to install; `SETUP.md` says so |
| A | < 90 s, one CPU core, unseen data | ✅ | 8 s normal / 13 s in the sandbox; single-threaded; no id/name hard-coding (perturbation tests F1 0.95 on re-id'd/half-size data) |
| A | Your code | ✅ | `src/` + `experiments/` |
| A | `claims.json` with expected precision/recall/F1 + `how_you_measured` | ✅ | P 0.98 · R 0.90 · F1 0.94; exact key names from the brief |
| A | Format checker passes | ✅ | `check_format.py matches.csv` → OK (also on a freshly generated output) |
| **B** | `answers.json`, one entry per statement (claim_id, verdict, confidence, primary_source, reasoning) | ✅ | 30 entries; confidence 0.70–0.98 (inside 0.34–1.0) |
| B | `claims_check.json` with expected_correct, expected_brier, how_measured | ✅ | 28 · 0.114 · one paragraph |
| B | Format checker passes | ✅ | `check_format.py answers.json claims.json` → OK, 30 answers |
| B | primary_source is an official document, not news | ✅ | UNTC / WTO / NATO pages; unverifiable answers state what was searched |
| **Both** | Prompt history, untidy | ✅ | `PROMPT_HISTORY.md` / `.pdf` (prompts verbatim + outcomes) and `prompt_history_raw/PROMPT_HISTORY_RAW.md` (full 3-session transcript export) |
| Both | Score you expect, for both problems | ✅ | `claims.json` (A), `claims_check.json` (B) |
| Both | Not included on purpose | ✅ | brief PDF, e-mail text, `register_a/b.csv`, `sample_key.csv` (Solvendo's own files); `.git`, caches, `.DS_Store` |

## Results of the final run (from the unpacked zip)
- Problem A, offline (network denied via sandbox), stripped environment, read-only code, different working directory: exit 0, output **byte-identical** to the shipped `matches.csv`; vs the sample key **P 0.991 · R 0.913 · F1 0.951** (CI 0.943–0.958).
- Problem B: format checker OK.
- Hygiene: no personal strings or real tokens in any file of the zip; all Python sources compile.

## Missing, uncertain or worth knowing (please read)
1. **Zip name.** I used `jivit.zip` (the brief says `yourname.zip`). Rename it to your full name if you prefer.
2. **Sending is yours to do.** Nothing has been e-mailed. Send to hr@solvendo.io before 23:59 IST today.
3. **Not tested on Linux.** Everything was tested on macOS (Python 3.9.6 and 3.15). The code is standard-library only and `run.sh` is plain bash, but I had no Linux machine and Docker was not running, so the "clean Linux" test is a stand-in (empty directory, `env -i`, network denied, read-only code).
4. **Expected scores are self-assessed.** There is no answer key. A's 0.94 shades the 0.951 sample score down because thresholds were tuned on that sample; B's 0.114 assumes my confidences are calibrated. Weakest answers: c-09 (0.70), c-18 (0.78), c-07/c-10/c-16 (0.88–0.92).
5. **Sources I could not read.** icc-cpi.int, un.org/bbnj, docs.un.org and icanw.org returned 403; two UN depositary-notification PDFs were unreadable. No verdict depends on them (the UNTC status pages, which I did read, carry the facts); noted per claim in `research/B1`/`B2`.
6. **Raw prompt history is an export, not a verbatim file dump.** Model "thinking" blocks and harness `<system-reminder>` blocks are left out (they held personal notes unrelated to this task); e-mail addresses, my home path and unrelated names are redacted; long tool outputs are truncated. It covers 3 sessions including 2 interrupted first attempts, and ends at the moment of export (final packaging), so the last replies are not in it.
7. **GitHub.** Work after commit `8a7f517` (README rewrite, checklist, tools/, prompt-history fix) is not pushed yet. An earlier pushed version of `PROMPT_HISTORY.md` names an unrelated third-party repo in one line (fixed locally); removing it from GitHub history would need another history rewrite and a force-push, which I have not done without your say-so.
8. **Browser tool.** The Chrome extension did not respond, so all web research used search plus page fetches.
