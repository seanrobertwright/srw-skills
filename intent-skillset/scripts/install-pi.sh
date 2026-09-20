#!/usr/bin/env bash
set -euo pipefail
TARGET="${1:-.}"
mkdir -p "$TARGET/.pi/skills" "$TARGET/.agents/skills"
cp -R "$(dirname "$0")/../pi/.pi/skills/"* "$TARGET/.pi/skills/"
cp -R "$(dirname "$0")/../pi/.agents/skills/"* "$TARGET/.agents/skills/"
cp "$(dirname "$0")/../pi/PI.md" "$TARGET/PI.md"
mkdir -p "$TARGET/docs/intent/feature-intents"
cp "$(dirname "$0")/../shared/templates/intent-log.md" "$TARGET/docs/intent/intent-log.md"
echo "Installed intent skillset for Pi into $TARGET"
