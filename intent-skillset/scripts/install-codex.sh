#!/usr/bin/env bash
set -euo pipefail
TARGET="${1:-.}"
mkdir -p "$TARGET/.agents/skills"
cp -R "$(dirname "$0")/../codex/.agents/skills/"* "$TARGET/.agents/skills/"
cp "$(dirname "$0")/../codex/AGENTS.md" "$TARGET/AGENTS.md"
mkdir -p "$TARGET/docs/intent/feature-intents"
cp "$(dirname "$0")/../shared/templates/intent-log.md" "$TARGET/docs/intent/intent-log.md"
echo "Installed intent skillset for Codex into $TARGET"
