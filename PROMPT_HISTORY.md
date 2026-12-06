# Prompt history (untidy, as-is)

Solvendo asks for the raw history. This file logs every prompt I send, verbatim, with a short note on what
happened and what I changed course on. The full raw Claude Code transcript (JSONL) is exported at the end into
`prompt_history_raw/`.

Format: `[#] prompt` → `outcome / what I corrected`

---

## [1] 2026-12-06 — kickoff

> I have provided you with data and info required to start the project, go through them and do research on the task to be done, beak the task into few todo steps and lets do them one by one, before moving to each you tell me waht we are going to do and once done you tell me what we have done, and do not move to next step until told. Lets start with resaeach and required folder structure and file, within the folder there will be both problem statemetn in diff folders, and will also keep track of the prompt.

→ Outcome: read PDF/mail/data, profiled Problem A, read all 30 Problem B claims, created folder structure + this log.
  Working agreement: step-by-step, announce before / summarise after, do not advance until told.

## [2] 2026-12-06 — start Problem A

> Lets start with plan A

→ Outcome: step 2 (A1) data deep-dive + evaluation harness.

## [3] 2026-12-06 — A2 baseline

> Let's move to A2. Build a simple baseline matcher using the A1 findings, with name normalization, candidate blocking and similarity scoring. Test it against the sample key, check precision, recall, F1 and runtime, and document the results. Keep the code modular and don't overcomplicate things. Once done, summarize what we achieved and wait for my approval before moving ahead.

→ Outcome: src/ package (normalize/blocking/scoring/match), results in experiments/EXPERIMENTS.md.

## [4] 2026-12-06 — A3 improvements

> A3 looks good lets move with it, test each improvement, compare F1 and candidate recall with A2

→ Outcome: IDF weights, typo-tolerant tokens, geo/date second block, each as a flag; ablation table in EXPERIMENTS.md.

## [5] 2026-12-06 — A3 approved, push to GitHub

> Everything looks good, lets push things in github https://github.com/Jivit87/solvendo-internship-assessment.git, beofore pushing follow checks, and do not push mail_info.md, Solvendo Internship 2026 - Two Problems.pdf and other files that should not be pushed.

→ Outcome: found the folder was inside ~/Desktop's unrelated repo (its remote pointed at an unrelated project); created a standalone repo here, .gitignore for brief/mail/data/pycache.

## [6] 2026-12-06 — A4 deliverables

> Next is A4, the deliverables for Problem A, Write run.sh, SETUP.md (stdlib only, so nothing to install), matches.csv and claims.json. Test on a clean environment, including a run on perturbed data to check it generalises.

→ Outcome: run.sh, SETUP.md, matches.csv, claims.json, perturbation tests (experiments/perturb_test.py).

## [7] 2026-12-06 — push A4, no Claude attribution

> push in github and do not show claude in contributer

→ Outcome: removed the Co-Authored-By trailer from the earlier commit (amend + force-with-lease), committed A4 without any trailer.

## [8] 2026-12-06 — start Problem B

> Lets solve Problem B based on the resarach we have done

→ Outcome: step B1 (claims c-01..c-15) primary-source verification; notes in solvendo-problem-b/research/.

## [9] 2026-12-06 — push B1

> lets push it

→ Outcome: committed B1 research notes and pushed (no attribution trailer).

## [10] 2026-12-06 — B2

> B1 looks good. Let's move to B2 and investigate claims c-16 to c-30 using primary official sources. Verify each claim against its as-of date, record the exact source and supporting evidence, and flag anything unverifiable or uncertain. Save the findings in a separate research file, then summarize the results and wait for my approval before proceeding.

→ Outcome: research/B2_claims_c16-c30.md (separate file); verbatim re-check of NATO pages; searches for official records behind the anonymous/confidential claims.

## [11] 2026-12-06 — push B2

> Let's push it in github

→ Outcome: committed B2 research notes and pushed (no attribution trailer).

## [12] 2026-12-06 — B3

> Great, let's move to B3. Review all 30 claims together, calibrate confidence based on the actual evidence strength and prepare answers.json and claims_check.json. Make sure every verdict, source and confidence is defensible. Run the format checker, document the expected Brier

→ Outcome: research/build_answers.py (verdict table + Brier self-test) -> answers.json, claims_check.json; B3 notes.

## [13] 2026-12-06 — push B3

> Let's push it in github

→ Outcome: committed answers.json, claims_check.json, calibration notes and the generator script; pushed (no attribution trailer).

## [14] 2026-12-06 — final packaging

> Great lets do the final packaging. prepare the submission zip with both problems, all required deliverables, documentation and raw prompt history. Run every format checker, verify the folder structure and filenames against the original brief, and test Problem A one final time. Create a final submission checklist and report anything missing.

→ Outcome: jivit.zip assembled from tracked files + redacted raw transcript export; verified from an unzipped clean copy; SUBMISSION_CHECKLIST.md.

## [15] 2026-12-06 — push final packaging

> push in github

→ Outcome: found my verifier script spelled out private strings in its grep pattern; moved the pattern to an env var before committing. Pushed README, checklist, tools/ (no attribution trailer).

## [16] 2026-12-06 — README update

> Update the readme file

→ Outcome: README rewritten (quick start, how each problem works, results, layout, verification, known limits). Not committed or pushed.

## [17] 2026-12-06 — check how to send (zip vs link)

> check if we have to send zip or github link wiht prompt history

→ Outcome: brief allows zip or repo link, prompt history required either way; repo is public and has no raw transcript, so recommended sending the zip (with the repo link in the email as an extra).

## [18] 2026-12-06 — rebuild, re-verify, PDF of the prompt log

> rebuild and rerun the verifier, and also make pdf for prompt and push it in github

→ Outcome: PROMPT_HISTORY.pdf generated from this log (not the raw transcript, which stays out of the public repo), raw history re-exported, zip rebuilt and re-verified, committed and pushed.
