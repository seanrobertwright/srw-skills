#!/usr/bin/env bash
set -euo pipefail
TARGET="${1:-.}"
mkdir -p "$TARGET/.claude/skills"
cp -R "$(dirname "$0")/../claude-code/.claude/skills/"* "$TARGET/.claude/skills/"
cp "$(dirname "$0")/../claude-code/CLAUDE.md" "$TARGET/CLAUDE.md"
mkdir -p "$TARGET/docs/intent/feature-intents"
cp "$(dirname "$0")/../shared/templates/intent-log.md" "$TARGET/docs/intent/intent-log.md"
echo "Installed intent skillset for Claude Code into $TARGET"
