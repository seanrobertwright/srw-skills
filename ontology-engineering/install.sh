#!/usr/bin/env bash
set -euo pipefail
PROJECT_ROOT="${1:-$PWD}"
TARGET="${2:-both}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE="$SCRIPT_DIR/skills/ontology-engineer"

install_skill() {
  local dest="$1"
  rm -rf "$dest"
  mkdir -p "$(dirname "$dest")"
  cp -R "$SOURCE" "$dest"
  echo "Installed ontology-engineer -> $dest"
}

case "${TARGET,,}" in
  both)
    install_skill "$PROJECT_ROOT/.claude/skills/ontology-engineer"
    install_skill "$PROJECT_ROOT/.agents/skills/ontology-engineer"
    ;;
  claude) install_skill "$PROJECT_ROOT/.claude/skills/ontology-engineer" ;;
  codex) install_skill "$PROJECT_ROOT/.agents/skills/ontology-engineer" ;;
  *) echo "Target must be: both, claude, or codex" >&2; exit 2 ;;
esac
