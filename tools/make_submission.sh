#!/usr/bin/env bash
# Build the submission zip from the working tree (tracked + untracked-but-not-ignored files), without tools/.
# usage: tools/make_submission.sh NAME RAW_HISTORY.md   -> ./NAME.zip
set -euo pipefail
cd "$(dirname "$0")/.."
NAME="$1"; RAW="$2"
STAGE="$(mktemp -d)"; trap 'rm -rf "$STAGE"' EXIT
git ls-files -co --exclude-standard | grep -v '^tools/' | while read -r f; do
    mkdir -p "$STAGE/$(dirname "$f")"; cp -p "$f" "$STAGE/$f"
done
mkdir -p "$STAGE/prompt_history_raw"; cp "$RAW" "$STAGE/prompt_history_raw/PROMPT_HISTORY_RAW.md"
rm -f "$NAME.zip"; (cd "$STAGE" && zip -qr -X "$OLDPWD/$NAME.zip" .)
unzip -l "$NAME.zip" | tail -1
