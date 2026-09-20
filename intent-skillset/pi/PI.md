# Pi Project Instructions: Intent-First Workflow

Pi supports Agent Skills-style capability packages and can load skills from `.pi/skills/` or `.agents/skills/` depending on how the project is configured.

Use this workflow:

1. Load `intent-clarifier` when the user's request is vague, broad, risky, or likely to produce the wrong output.
2. Load `intent-maintainer` before changing existing project direction, architecture, feature scope, or major documents.
3. Keep durable intent files in `docs/intent/`.
4. Treat intent files as the source of truth across sessions.
5. Before finishing substantial work, compare the output against the controlling intent.

Recommended prompt to force the skill:

```text
Use the intent-clarifier skill before answering. If the intent is weak, ask the fewest clarification questions needed. If it is clear enough, create/update an Intent Brief and proceed.
```
