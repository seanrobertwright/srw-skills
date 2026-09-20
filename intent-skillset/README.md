# Intent Skillset for Claude Code, Codex, and Pi

This package contains a portable intent-engineering skillset for coding agents.

It gives agents two reusable capabilities:

1. **Intent Clarifier** — evaluates whether a prompt has enough intent to proceed and asks minimal clarification questions when needed.
2. **Intent Maintainer** — preserves intent across sessions by comparing new requests against stored intent files and detecting intent drift.

## Why this exists

AI coding agents often jump directly from prompt to implementation. That works for small requests, but it fails when the user prompt is broad, ambiguous, risky, or likely to trigger scope creep.

This skillset inserts an intent layer before execution:

```text
Prompt -> Intent Check -> Clarification -> Intent Brief -> Execution -> Review Against Intent
```

## Directory layout

```text
intent-skillset/
  README.md
  shared/
    intent-method.md
    templates/
      intent-brief.md
      intent-log.md
  claude-code/
    CLAUDE.md
    .claude/skills/
      intent-clarifier/SKILL.md
      intent-maintainer/SKILL.md
  codex/
    AGENTS.md
    .agents/skills/
      intent-clarifier/SKILL.md
      intent-maintainer/SKILL.md
  pi/
    PI.md
    .pi/skills/
      intent-clarifier/SKILL.md
      intent-maintainer/SKILL.md
    .agents/skills/
      intent-clarifier/SKILL.md
      intent-maintainer/SKILL.md
  scripts/
    install-claude-code.sh
    install-codex.sh
    install-pi.sh
    install-windows.ps1
```

## Recommended project structure

Inside any real project using these skills, create:

```text
docs/intent/
  project-intent.md
  product-intent.md
  feature-intents/
  intent-log.md
```

Copy `shared/templates/intent-brief.md` into `docs/intent/feature-intents/` whenever a new feature needs a durable intent brief.

Copy `shared/templates/intent-log.md` into `docs/intent/intent-log.md`.

## Claude Code setup

Copy:

```text
claude-code/CLAUDE.md -> your-project/CLAUDE.md
claude-code/.claude/skills/* -> your-project/.claude/skills/
```

Then start Claude Code in the project.

Suggested invocation:

```text
Use the intent-clarifier skill before planning this feature.
```

## Codex setup

Copy:

```text
codex/AGENTS.md -> your-project/AGENTS.md
codex/.agents/skills/* -> your-project/.agents/skills/
```

Then start Codex in the project.

Suggested invocation:

```text
Use the intent-maintainer skill before changing this feature.
```

## Pi setup

Copy either or both:

```text
pi/.pi/skills/* -> your-project/.pi/skills/
pi/.agents/skills/* -> your-project/.agents/skills/
```

Also copy:

```text
pi/PI.md -> your-project/PI.md
```

Pi can load Agent Skills-style packages, and this package includes both `.pi/skills` and `.agents/skills` versions for compatibility.

## Skill behavior

### Intent Clarifier

Use when the prompt is vague or risky:

```text
Build a dashboard.
Refactor this.
Review this policy.
Create an app.
Make this better.
```

It will classify intent as:

- Strong
- Moderate
- Weak
- Missing
- Conflicting

Then it will either proceed, state assumptions, ask 1–3 questions, or stop and clarify first.

### Intent Maintainer

Use when the project already has intent files.

It compares the new request to the controlling intent and classifies alignment as:

- Aligned
- Extension
- Drift
- Conflict
- Unknown

Then it recommends whether to proceed, update the intent, split scope, treat it as a future phase, or clarify.

## Best practice

Make intent files boring, durable, and explicit. They are not brainstorming notes. They are the project’s controlling purpose.

