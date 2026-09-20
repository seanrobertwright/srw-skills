---
name: commit
description: "Commit all uncommitted changes with an atomic, conventionally-tagged message Triggers: /ship:commit, /commit, /ship-commit."
---

<!-- VENDORED from the `lril` command set — see VENDORED.md. Re-sync rather than hand-edit:
     project-specific values belong in the profile (.claude/post-execute.json), not in this file. -->

# Ship: Commit

Create a new commit for all of our uncommitted changes
run git status && git diff HEAD && git status --porcelain to see what files are uncommitted
add the untracked and changed files

Add an atomic commit message with an appropriate message

add a tag such as "feat", "fix", "docs", etc. that reflects our work
