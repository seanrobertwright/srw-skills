# Intent Engineering Method

Intent engineering converts a vague request into a durable, reviewable artifact that guides AI work across sessions.

## Core principle

Before doing substantial work, determine whether the user has provided enough intent to define what “good” means.

## Intent strength scale

- **Strong**: audience, outcome, constraints, and success criteria are clear enough to proceed.
- **Moderate**: some assumptions are needed, but they are low-risk and can be stated.
- **Weak**: important information is missing and likely changes the output.
- **Missing**: the prompt names an activity but not a purpose.
- **Conflicting**: the prompt contains incompatible goals, audiences, constraints, or success criteria.

## Intent dimensions

Evaluate the prompt for:

1. Apparent task
2. Intended user / beneficiary
3. Problem being solved
4. Desired outcome
5. Decision supported
6. Scope
7. Constraints
8. Required context
9. Success criteria
10. Risks / failure modes
11. Verification method
12. Escalation rules

## Clarification policy

Do not interrogate the user. Ask the fewest questions needed to avoid doing the wrong work.

- Low-risk weak intent: state assumptions and proceed.
- Medium-risk weak intent: ask 1–3 focused questions.
- High-risk weak intent: stop and clarify before acting.

High-risk areas include safety, legal, compliance, finance, security, privacy, architecture changes, destructive operations, major rewrites, and expensive implementation paths.

## Drift policy

Before changing an existing project, compare the request to the stored intent files.

If the request changes the audience, outcome, scope, constraints, or success criteria, identify it as possible intent drift and recommend one of:

1. Treat as a revision to the current intent.
2. Treat as a future phase.
3. Treat as a separate feature intent.
4. Reject because it conflicts with the controlling intent.

## Output policy

When intent is clarified, create or update an Intent Brief in `docs/intent/`.

Recommended structure:

```text
/docs/intent/
  project-intent.md
  product-intent.md
  feature-intents/
    001-feature-name.md
  intent-log.md
```
