# Claude Code Project Instructions: Intent-First Workflow

Before doing substantial work, check whether the user's intent is clear enough to proceed.

## Intent rules

1. If a request is vague, broad, risky, or likely to create the wrong output, use the `intent-clarifier` skill.
2. If the repository has existing intent files under `docs/intent/`, use the `intent-maintainer` skill before changing implementation, architecture, major documents, or feature direction.
3. Treat intent files as durable source-of-truth artifacts across sessions.
4. Do not ask unnecessary questions for simple, low-risk tasks. State assumptions and proceed when reasonable.
5. For high-risk work involving safety, compliance, legal, financial, security, privacy, architecture, or destructive operations, clarify intent before acting.

## Expected intent files

```text
docs/intent/project-intent.md
docs/intent/product-intent.md
docs/intent/feature-intents/
docs/intent/intent-log.md
```

## Final check

Before finishing substantial work, verify that the output satisfies the controlling intent.
