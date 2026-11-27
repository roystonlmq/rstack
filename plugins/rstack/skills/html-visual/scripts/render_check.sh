#!/bin/bash
set -euo pipefail
PAGE="$1"
if [ -n "${2:-}" ]; then
  WORK="$2"
elif [ -d "${CLAUDE_JOB_DIR:-}" ]; then
  WORK="$CLAUDE_JOB_DIR/tmp"
else
  WORK="$(mktemp -d)"
fi
PW="${HTML_VISUAL_PW_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/html-visual/pw}"
mkdir -p "$WORK" "$PW"
for dir in "$WORK" "$PW"; do
  if [ ! -O "$dir" ] || [ -n "$(find "$dir" -maxdepth 0 \( -perm -g+w -o -perm -o+w \))" ]; then
    echo "refusing $dir: not owned by you or writable by others" >&2
    exit 2
  fi
done
export PATH="$(ls -d ~/.nvm/versions/node/*/bin 2>/dev/null | tail -1):$PATH"
if [ ! -d "$PW/node_modules/playwright-core" ]; then
  (cd "$PW" && npm init -y >/dev/null && npm i playwright-core --silent >/dev/null)
fi
NODE_PATH="$PW/node_modules" node "$(dirname "$0")/render_check.js" "$PAGE" "$WORK"
echo "screenshots: $WORK/check-top.png $WORK/check-full.png $WORK/check-390.png $WORK/check-dark-os-top.png"
