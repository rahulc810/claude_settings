#!/usr/bin/env bash
# Package each skills/<name>/ into dist/skills/<name>.zip for upload to
# claude.ai -> Settings -> Capabilities -> Skills (manual drag-drop; no API).
# Usage: scripts/package-skills.sh [skill-name ...]   (no args = all)
#        scripts/package-skills.sh --chat            (chat-safe subset only)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/skills"
OUT="$ROOT/dist/skills"

# Skills that work in claude.ai chat: no dependency on a local git repo or the
# user's filesystem tree. MCP-only skills qualify (chat has the MCP servers).
# Everything omitted needs a checked-out repo — see docs at the bottom of this file.
CHAT_SAFE=(
  distill grill postmortem teachme tldr
  handoff resume
)

mkdir -p "$OUT"

names=("$@")
if [ "${1:-}" = "--chat" ]; then
  names=("${CHAT_SAFE[@]}")
elif [ ${#names[@]} -eq 0 ]; then
  names=()
  for d in "$SRC"/*/; do names+=("$(basename "$d")"); done
fi

for n in "${names[@]}"; do
  d="$SRC/$n"
  if [ ! -f "$d/SKILL.md" ]; then
    echo "skip $n (no SKILL.md)" >&2
    continue
  fi
  rm -f "$OUT/$n.zip"
  # -X drops extra file attrs; zip from skills/ so the archive root is <name>/
  (cd "$SRC" && zip -qrX "$OUT/$n.zip" "$n" \
      -x '*/.git/*' '*/.DS_Store' '*/__pycache__/*' '*.pyc' '*/node_modules/*')
  printf '%-22s %s\n' "$n" "$(du -h "$OUT/$n.zip" | cut -f1)"
done

echo
echo "zips in: $OUT"

# --- Excluded from --chat, and why -------------------------------------------
# Need a checked-out repo / local worktree:
#   bug-echo code-review crawl designit devkit-api-change diagnose finalize
#   forge implement improve land-feature notice observer plan-doc prototype
#   prune resolve-review
# Local-only resources:
#   query-db   (sqlite files under ~/databases)
#   schematic  (local serve.py + Playwright browser)
