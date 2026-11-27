#!/bin/bash
set -euo pipefail
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$(mktemp -d)}"
PW="${REVIEW_BOARD_PW_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/review-board/pw}"
mkdir -p "$OUT" "$PW"
for dir in "$OUT" "$PW"; do
  if [ ! -O "$dir" ] || [ -n "$(find "$dir" -maxdepth 0 \( -perm -g+w -o -perm -o+w \))" ]; then
    echo "refusing $dir: not owned by you or writable by others" >&2
    exit 2
  fi
done
rm -rf "$OUT/export-decisions" "$OUT/export-labels"
export PATH="$(ls -d ~/.nvm/versions/node/*/bin 2>/dev/null | tail -1):$PATH"
if [ ! -d "$PW/node_modules/playwright-core" ]; then
  (cd "$PW" && npm init -y >/dev/null && npm i playwright-core --silent >/dev/null)
fi
python3 -I -m unittest discover -s "$SKILL/tests" -q
python3 -I "$SKILL/scripts/review_board.py" "$SKILL/examples/decisions.json" "$OUT/decisions.html"
python3 -I "$SKILL/scripts/review_board.py" "$SKILL/examples/labels.json" "$OUT/labels.html"
python3 -I "$SKILL/tests/build_hostile.py" "$SKILL/examples/decisions.json" "$OUT/hostile.html"
NODE_PATH="$PW/node_modules" node "$SKILL/scripts/render_check.js" "$OUT/decisions.html" "$OUT/labels.html" "$OUT" "$OUT/hostile.html"
python3 -I "$SKILL/scripts/read_answers.py" "$OUT/export-decisions" > "$OUT/read-decisions.txt"
python3 -I "$SKILL/scripts/read_answers.py" "$OUT/export-labels" > "$OUT/read-labels.txt"
grep -q "^Round sent at .* by u_test\.$" "$OUT/read-decisions.txt"
grep -q "1 yes\. 2 change: wait until 27/11\. No answer yet: 3, 4\." "$OUT/read-decisions.txt"
grep -q "^- 2 (change): wait until 27/11$" "$OUT/read-decisions.txt"
grep -q "^Round not sent yet" "$OUT/read-labels.txt"
grep -q "not the draft: p1 q1 Yes to Other" "$OUT/read-labels.txt"
grep -q "^- p1 q1 (Other): same intent, title only$" "$OUT/read-labels.txt"
echo "PASS  round trip: page writes -> store export -> read_answers.py"
