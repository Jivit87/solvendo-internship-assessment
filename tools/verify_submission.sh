#!/usr/bin/env bash
# Clean-room verification of a submission zip.   usage: tools/verify_submission.sh X.zip DATA_DIR
# DATA_DIR holds Solvendo's register_a.csv, register_b.csv, sample_key.csv (they are NOT inside the zip).
set -uo pipefail
ZIP="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; DATA="$(cd "$2" && pwd)"
W="$(mktemp -d)"; PASS=0; FAIL=0
ok()  { echo "  PASS  $*"; PASS=$((PASS+1)); }
bad() { echo "  FAIL  $*"; FAIL=$((FAIL+1)); }
chk() { if eval "$2" >/dev/null 2>&1; then ok "$1"; else bad "$1"; fi; }
mkdir "$W/pkg" "$W/run" && (cd "$W/pkg" && unzip -q "$ZIP")
P="$W/pkg"; A="$P/solvendo-problem-a"; B="$P/solvendo-problem-b"
echo "== structure vs brief"
for f in solvendo-problem-a/matches.csv solvendo-problem-a/run.sh solvendo-problem-a/SETUP.md solvendo-problem-a/claims.json \
         solvendo-problem-a/src/match.py solvendo-problem-b/answers.json solvendo-problem-b/claims_check.json \
         prompt_history_raw/PROMPT_HISTORY_RAW.md PROMPT_HISTORY.md PROMPT_HISTORY.pdf README.md SUBMISSION_CHECKLIST.md; do
    chk "present: $f" "test -s '$P/$f'"; done
chk "run.sh is executable" "test -x '$A/run.sh'"
chk "no Solvendo material / junk in zip" "! unzip -Z1 '$ZIP' | grep -Eiq 'Two Problems|mail_info|register_[ab]\.csv|sample_key|\.DS_Store|__pycache__|\.git/|\.pyc'"
chk "no tools/ or zip inside zip" "! unzip -Z1 '$ZIP' | grep -Eq '^tools/|\.zip$'"
echo "== format checkers (run from the unzipped copy)"
chk "A: check_format.py matches.csv" "python3 -I '$A/check_format.py' '$A/matches.csv'"
chk "B: check_format.py answers.json claims.json" "python3 -I '$B/check_format.py' '$B/answers.json' '$B/claims.json'"
chk "A claims.json has the 4 required keys" "python3 -I -c \"import json;d=json.load(open('$A/claims.json'));assert {'expected_precision','expected_recall','expected_f1','how_you_measured'}<=set(d) and all(isinstance(d[k],(int,float)) for k in ('expected_precision','expected_recall','expected_f1'))\""
chk "B claims_check.json has the 3 required keys" "python3 -I -c \"import json;d=json.load(open('$B/claims_check.json'));assert {'expected_correct','expected_brier','how_measured'}<=set(d) and d['how_measured'].strip()\""
chk "matches.csv has no header row" "! head -1 '$A/matches.csv' | grep -qi record_id"
chk "python sources compile" "python3 -I -c \"import sys;[compile(open(f).read(),f,'exec') for f in sys.argv[1:]]\" $A/src/*.py $A/experiments/*.py $B/research/build_answers.py"
echo "== Problem A: clean-room run (stripped env, network denied, read-only code, other cwd)"
cp "$DATA/register_a.csv" "$DATA/register_b.csv" "$W/run/"; chmod -R a-w "$A"
START=$(date +%s)
( cd "$W/run" && sandbox-exec -p '(version 1)(allow default)(deny network*)' env -i PATH=/usr/bin:/bin "$A/run.sh" register_a.csv register_b.csv out.csv ) >"$W/run.log" 2>&1
RC=$?; SECS=$(( $(date +%s) - START ))
chk "run.sh exit 0" "test $RC -eq 0"; chk "runtime ${SECS}s < 90s" "test $SECS -lt 90"
chk "output identical to shipped matches.csv" "test \"\$(sort '$W/run/out.csv' | md5)\" = \"\$(sort '$A/matches.csv' | md5)\""
chk "A: check_format.py on fresh output" "python3 -I '$A/check_format.py' '$W/run/out.csv'"
echo "  score vs sample key: $(python3 -I "$A/experiments/evaluate.py" "$W/run/out.csv" "$DATA/sample_key.csv")"
echo "  runtime: ${SECS}s ($(sed -n 's/wrote //p' "$W/run.log"))"
echo "== hygiene"
# Optional: PRIVATE_RE='word1|word2' (kept out of the repo) fails the run if any such string appears in the zip text.
chk "no e-mail addresses in zip text except public ones" "! (cd '$P' && grep -rEoh '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}' . | grep -Evx 'hr@solvendo\.io|[A-Za-z0-9-]+@users\.noreply\.github\.com|noreply@anthropic\.com' | grep -q .)"
if [ -n "${PRIVATE_RE:-}" ]; then chk "no private strings (PRIVATE_RE) in zip text" "! (cd '$P' && grep -rEil \"\$PRIVATE_RE\" . )"; else echo "  skip  private-string check (set PRIVATE_RE to enable)"; fi
chk "no real tokens/keys in zip text" "! (cd '$P' && grep -rEl 'gh[opsu]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}' . )"
chmod -R u+w "$W"; rm -rf "$W"
echo "== $PASS passed, $FAIL failed"; test $FAIL -eq 0
