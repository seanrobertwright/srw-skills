---
name: plan-feature
description: "Create comprehensive feature plan with deep codebase analysis and research Triggers: /lril:plan-feature, /plan-feature, /lril-plan-feature."
---

# Plan a new task

## Feature: $ARGUMENTS

## Mission

Transform a feature request into a **comprehensive implementation plan** through systematic codebase analysis, external research, and strategic planning.

**Core Principle**: We do NOT write code in this phase. Our goal is to create a context-rich implementation plan that enables one-pass implementation success for ai agents.

**Key Philosophy**: Context is King. The plan must contain ALL information needed for implementation - patterns, mandatory reading, documentation, validation commands - so the execution agent succeeds on the first attempt.

## Planning Process

### Phase 0: Branch Setup (do this FIRST, before any analysis)

Planning produces a tracked artifact (the plan file) that will be committed, so the work must NOT
land on the default branch. Before gathering any context:

- Check the current branch (`git rev-parse --abbrev-ref HEAD`). If you are on the repo's default
  branch (`main`/`master`), create and switch to a descriptive feature branch now
  (`git checkout -b <kebab-feature-name>`), e.g. `m10-slice3a-exports`.
- Respect any project-specific branching convention in CLAUDE.md / SUMMARY.md / memory (e.g. "feature
  work goes on its own branch; only M1/M2 stay on main"). When in doubt, branch.
- If the user has already created/checked out a feature branch, stay on it — don't create a second.

Do this without being asked; forgetting to branch is a recurring failure mode.

### Phase 1: Feature Understanding

**Deep Feature Analysis:**

- Extract the core problem being solved
- Identify user value and business impact
- Determine feature type: New Capability/Enhancement/Refactor/Bug Fix
- Assess complexity: Low/Medium/High
- Map affected systems and components

**Create User Story Format Or Refine If Story Was Provided By The User:**

```
As a <type of user>
I want to <action/goal>
So that <benefit/value>
```

### Phase 2: Codebase Intelligence Gathering

**Use specialized agents and parallel analysis:**

**1. Project Structure Analysis**

- Detect primary language(s), frameworks, and runtime versions
- Map directory structure and architectural patterns
- Identify service/component boundaries and integration points
- Locate configuration files (pyproject.toml, package.json, etc.)
- Find environment setup and build processes

**2. Pattern Recognition** (Use specialized subagents when beneficial)

- Search for similar implementations in codebase
- Identify coding conventions:
  - Naming patterns (CamelCase, snake_case, kebab-case)
  - File organization and module structure
  - Error handling approaches
  - Logging patterns and standards
- Extract common patterns for the feature's domain
- Document anti-patterns to avoid
- Read CLAUDE.md (and any SUMMARY/CONTEXT docs) for project-specific rules and conventions.
  **Link to it as the source of truth — do not re-paste the convention block into the plan**
  (duplicated conventions drift across plans).

**3. Dependency Analysis**

- Catalog external libraries relevant to feature
- Understand how libraries are integrated (check imports, configs)
- Find relevant documentation in docs/, ai_docs/, .agents/reference or ai-wiki if available
- Note library versions and compatibility requirements

**4. Testing Patterns**

- Identify test framework and structure (pytest, jest, etc.)
- Find similar test examples for reference
- Understand test organization (unit vs integration)
- Note coverage requirements and testing standards

**5. Integration Points**

- Identify existing files that need updates
- Determine new files that need creation and their locations
- Map router/API registration patterns
- Understand database/model patterns if applicable
- Identify authentication/authorization patterns if relevant

**Clarify Ambiguities:**

- If requirements are unclear at this point, ask the user to clarify before you continue
- Get specific implementation preferences (libraries, approaches, patterns)
- Resolve architectural decisions before proceeding

### Phase 3: External Research & Documentation

**Use specialized subagents when beneficial for external research:**

**Documentation Gathering:**

- Research latest library versions and best practices
- Find official documentation with specific section anchors
- Locate implementation examples and tutorials
- Identify common gotchas and known issues
- Check for breaking changes and migration guides

**Technology Trends:**

- Research current best practices for the technology stack
- Find relevant blog posts, guides, or case studies
- Identify performance optimization patterns
- Document security considerations

**Compile Research References:**

```markdown
## Relevant Documentation

- [Library Official Docs](https://example.com/docs#section)
  - Specific feature implementation guide
  - Why: Needed for X functionality
- [Framework Guide](https://example.com/guide#integration)
  - Integration patterns section
  - Why: Shows how to connect components
```

### Phase 4: Deep Strategic Thinking

**Think Harder About:**

- How does this feature fit into the existing architecture?
- What are the critical dependencies and order of operations?
- What could go wrong? (Edge cases, race conditions, errors)
- How will this be tested comprehensively?
- What performance implications exist?
- Are there security considerations?
- How maintainable is this approach?

**Design Decisions:**

- Choose between alternative approaches with clear rationale
- Design for extensibility and future modifications
- Plan for backward compatibility if needed
- Consider scalability implications

**Resolve conflicting guidance up front (do NOT ship two mutually exclusive instructions):**

- When two referenced patterns could conflict — e.g. "mirror route X exactly" AND "scope every query
  by userId"; or a suggested join AND an edge-case contract that join would violate — state explicitly
  **which wins and why**. The executor should not have to reconcile contradictory instructions by
  guesswork at implementation time.
- For any feature that touches a database or other external infra, the validation/acceptance section
  MUST require the integration layer to actually run (not self-skip): e.g. "ran the gate with the test
  DB up; the `*.int.test.ts` layer executed (N tests, 0 skipped)." A green suite with infra tests
  skipped is not evidence the layer works.
- **A PRE-FLIGHT spike must verify PACKAGE/TOOLING PRESENCE for anything its snippets import or invoke,
  not just the pattern.** Proving a *pattern* works is not proving the *package resolves here*: an M9
  plan snippet imported `server-only` (not installed) and assumed `npx shadcn init` runs
  non-interactively (it mutates configs / can prompt). If a snippet imports a package, the spike must
  confirm it installs/resolves OR the plan must add it to the dependency list; if it shells out to a CLI,
  the plan must state the exact non-interactive invocation that was verified.
- **Illustrative aggregate/DB code in the plan must itself obey the documented DB gotchas** (don't paste
  code that violates a gotcha you reference). Concretely for this repo: ISO-normalize aggregate
  timestamps (`min/max(ts)`/`date_trunc` over a `mode:"string"` column return Postgres text, not ISO),
  `Number(...)` a `numeric`, and inline closed-set SQL keywords via `sql.raw`. This exact mismatch
  shipped in M5 (`lastActivity`) and recurred in M9 (`activeSessions`) because the plan's snippet said
  "already ISO — do not re-coerce."

### Phase 4.5: Confidence Floor — HARD GATE (target ≥ 9.3 / 10)

**The plan does not ship below 9.3/10 one-pass confidence.** A confidence score is not a disclaimer you
attach at the end — it is a *gate you must clear by doing more work*. If your honest estimate is below
9.3, you are **not done planning**: drive it up before writing the final plan, don't just report a low
number.

**What "confidence" means here:** the probability a competent execution agent completes the feature in
one pass with **no additional research and no clarification**, and the gate (typecheck + tests +
`repo-health`/equivalent) passes. Every unverified assumption, guessed signature, "should work" snippet,
or unconfirmed package/tooling fact is a deduction.

**How to raise confidence — in priority order (do, don't defer):**

1. **RUN spikes during planning, don't just specify them.** The single biggest lever. A pre-flight spike
   that the *executor* runs proves nothing about *this* plan's confidence. So execute it **now**: write a
   throwaway test/script/query, run it, read the result, then fold the proven fact back into the plan
   (turn *"Spike: confirm X"* into *"Confirmed by spike (output below): X"*) and **delete the throwaway**.
   Examples: run `redact()` over a real sample to prove a PII path is masked; run a one-row Drizzle select
   to prove a `mode:"string"` column round-trips ISO; `npm ls <pkg>` to prove a dependency resolves;
   invoke a CLI with `--help` to prove the non-interactive flag exists.
2. **Verify, don't assume, every referenced symbol.** Confirm each imported function/type name, its exact
   signature, and its source file by reading it (not from memory). A plan that says `import { foo }` from
   the wrong module fails on contact.
3. **Confirm the test/seed harness exists.** If the plan tells the executor to "mirror the existing int
   tests" or "use the seed helpers," open them and cite the exact helper names + file:line. If they don't
   exist, the plan must spell out the seeding inline — an executor inventing fixtures is a one-pass killer.
4. **Resolve every conflicting instruction** (per Phase 4) and **make every snippet obey the repo's
   documented gotchas**. An internal contradiction or a gotcha-violating snippet caps confidence well
   below the floor no matter how complete the prose is.
5. **Shrink the blast radius.** Prefer additive new files/functions over editing load-bearing shared
   signatures; fewer touch points on existing code = higher confidence.

**Scoring discipline (be honest, then act on it):**

- **≥ 9.3** — ship. State the score and the *specific* evidence that earns it (spikes run + their output,
  symbols verified, harness confirmed).
- **8.0–9.2** — NOT good enough. Identify each remaining deduction, do the work in the list above to
  retire it (usually: run one more spike, read one more file), and re-score. Iterate.
- **< 8.0 after genuine effort** — there is a real blocker you cannot retire by reading/spiking (e.g. an
  external API whose behavior you can't observe, or a genuine product-scope ambiguity). **Stop and surface
  it**: name each blocking unknown and the exact spike/decision that would resolve it, and ask the user —
  rather than shipping a confident-looking plan over a hidden assumption.

Record, in the plan's NOTES, **which spikes you actually ran and their results** — that evidence is what
distinguishes a real 9.3 from a hopeful one.

### Phase 5: Plan Structure Generation

**Create comprehensive plan with the following structure:**

Whats below here is a template for you to fill for th4e implementation agent:

```markdown
# Feature: <feature-name>

The following plan should be complete, but its important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils types and models. Import from the right files etc.

## Feature Description

<Detailed description of the feature, its purpose, and value to users>

## User Story

As a <type of user>
I want to <action/goal>
So that <benefit/value>

## Problem Statement

<Clearly define the specific problem or opportunity this feature addresses>

## Solution Statement

<Describe the proposed solution approach and how it solves the problem>

## Feature Metadata

**Feature Type**: [New Capability/Enhancement/Refactor/Bug Fix]
**Estimated Complexity**: [Low/Medium/High]
**Primary Systems Affected**: [List of main components/services]
**Dependencies**: [External libraries or services required]

---

## CONTEXT REFERENCES

### Relevant Codebase Files IMPORTANT: YOU MUST READ THESE FILES BEFORE IMPLEMENTING!

<List files with line numbers and relevance>

- `path/to/file.py` (lines 15-45) - Why: Contains pattern for X that we'll mirror
- `path/to/model.py` (lines 100-120) - Why: Database model structure to follow
- `path/to/test.py` - Why: Test pattern example

### New Files to Create

- `path/to/new_service.py` - Service implementation for X functionality
- `path/to/new_model.py` - Data model for Y resource
- `tests/path/to/test_new_service.py` - Unit tests for new service

### Relevant Documentation YOU SHOULD READ THESE BEFORE IMPLEMENTING!

- [Documentation Link 1](https://example.com/doc1#section)
  - Specific section: Authentication setup
  - Why: Required for implementing secure endpoints
- [Documentation Link 2](https://example.com/doc2#integration)
  - Specific section: Database integration
  - Why: Shows proper async database patterns

### Patterns to Follow

<Specific patterns extracted from codebase - include actual code examples from the project>

**Naming Conventions:** (for example)

**Error Handling:** (for example)

**Logging Pattern:** (for example)

**Other Relevant Patterns:** (for example)

> **Spike-snippet fidelity:** if a code snippet here encodes behavior proven by a PRE-FLIGHT spike,
> it MUST agree with that spike's stated assertions. Put the assertions next to the snippet so the
> executor can detect drift — a transcribed snippet that contradicts its own spike is worse than no
> snippet.

---

## IMPLEMENTATION PLAN

### Phase 1: Foundation

<Describe foundational work needed before main implementation>

**Tasks:**

- Set up base structures (schemas, types, interfaces)
- Configure necessary dependencies
- Create foundational utilities or helpers

### Phase 2: Core Implementation

<Describe the main implementation work>

**Tasks:**

- Implement core business logic
- Create service layer components
- Add API endpoints or interfaces
- Implement data models

### Phase 3: Integration

<Describe how feature integrates with existing functionality>

**Tasks:**

- Connect to existing routers/handlers
- Register new components
- Update configuration files
- Add middleware or interceptors if needed

### Phase 4: Testing & Validation

<Describe testing approach>

**Tasks:**

- Implement unit tests for each component
- Create integration tests for feature workflow
- Add edge case tests
- Validate against acceptance criteria

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### Task Format Guidelines

Use information-dense keywords for clarity:

- **CREATE**: New files or components
- **UPDATE**: Modify existing files
- **ADD**: Insert new functionality into existing code
- **REMOVE**: Delete deprecated code
- **REFACTOR**: Restructure without changing behavior
- **MIRROR**: Copy pattern from elsewhere in codebase

### {ACTION} {target_file}

- **IMPLEMENT**: {Specific implementation detail}
- **PATTERN**: {Reference to existing pattern - file:line}
- **IMPORTS**: {Required imports and dependencies}
- **GOTCHA**: {Known issues or constraints to avoid}
- **VALIDATE**: `{executable validation command}`

<Continue with all tasks in dependency order...>

---

## TESTING STRATEGY

<Define testing approach based on project's test framework and patterns discovered in during research>

### Unit Tests

<Scope and requirements based on project standards>

Design unit tests with fixtures and assertions following existing testing approaches

### Integration Tests

<Scope and requirements based on project standards>

### Edge Cases

<List specific edge cases that must be tested for this feature>

---

## VALIDATION COMMANDS

<Define validation commands based on project's tools discovered in Phase 2>

Execute every command to ensure zero regressions and 100% feature correctness.

**Validation commands are GATES.** Every Level-1/2/3 command must be runnable from the repo root
and the plan must state its expected pass signal (e.g. "exit 0", "N tests pass"). Level 1 must be
the **repo-root** typecheck/build, not a per-workspace build — only the root build catches
cross-project and test-only imports. If the project has a single health gate (e.g. `repo-health`),
reference it.

### Level 1: Syntax & Style

<Project-specific linting and formatting commands>

### Level 2: Unit Tests

<Project-specific unit test commands>

### Level 3: Integration Tests

<Project-specific integration test commands>

### Level 4: Manual Validation

<Feature-specific manual testing steps - API calls, UI testing, etc.>

### Level 5: Additional Validation (Optional)

<MCP servers or additional CLI tools if available>

---

## ACCEPTANCE CRITERIA

<List specific, measurable criteria that must be met for completion>

- [ ] Feature implements all specified functionality
- [ ] All validation commands pass with zero errors
- [ ] Unit test coverage meets requirements (80%+)
- [ ] Integration tests verify end-to-end workflows
- [ ] Code follows project conventions and patterns
- [ ] No regressions in existing functionality
- [ ] Documentation is updated (if applicable)
- [ ] Performance meets requirements (if applicable)
- [ ] Security considerations addressed (if applicable)

---

## COMPLETION CHECKLIST

- [ ] All tasks completed in order
- [ ] Each task validation passed immediately
- [ ] All validation commands executed successfully
- [ ] Full test suite passes (unit + integration)
- [ ] No linting or type checking errors
- [ ] Manual testing confirms feature works
- [ ] Acceptance criteria all met
- [ ] Code reviewed for quality and maintainability

---

## NOTES

<Additional context, design decisions, trade-offs>
```

## Output Format

**Filename**: `.agents/plans/{kebab-case-descriptive-name}.md`

- Replace `{kebab-case-descriptive-name}` with short, descriptive feature name
- Examples: `add-user-authentication.md`, `implement-search-api.md`, `refactor-database-layer.md`

**Directory**: Create `.agents/plans/` if it doesn't exist

## Quality Criteria

### Context Completeness ✓

- [ ] All necessary patterns identified and documented
- [ ] External library usage documented with links
- [ ] Integration points clearly mapped
- [ ] Gotchas and anti-patterns captured
- [ ] Every task has executable validation command

### Implementation Ready ���

- [ ] Another developer could execute without additional context
- [ ] Tasks ordered by dependency (can execute top-to-bottom)
- [ ] Each task is atomic and independently testable
- [ ] Pattern references include specific file:line numbers

### Pattern Consistency ���

- [ ] Tasks follow existing codebase conventions
- [ ] New patterns justified with clear rationale
- [ ] No reinvention of existing patterns or utils
- [ ] Testing approach matches project standards
- [ ] Illustrative DB/aggregate code in the plan obeys the documented DB gotchas (ISO-normalize
      aggregate timestamps, `Number()` a `numeric`, raw-literal closed-set SQL keywords) — no pasted
      snippet contradicts a gotcha it cites
- [ ] Every package a snippet imports / CLI it invokes is verified present (spike) or listed as a
      dependency / exact non-interactive invocation

### Information Density ✓

- [ ] No generic references (all specific and actionable)
- [ ] URLs include section anchors when applicable
- [ ] Task descriptions use codebase keywords
- [ ] Validation commands are non interactive executable

## Success Metrics

**One-Pass Implementation**: Execution agent can complete feature without additional research or clarification

**Validation Complete**: Every task has at least one working validation command

**Context Rich**: The Plan passes "No Prior Knowledge Test" - someone unfamiliar with codebase can implement using only Plan content

**Confidence Score**: must be **≥ 9.3/10** (the Phase 4.5 HARD GATE). If your honest score is lower, you
have not finished — run more spikes / verify more symbols / confirm the harness until it clears, or
surface the specific blocker to the user. Do not ship a sub-9.3 plan silently.

### Confidence Floor (HARD GATE) ✓

- [ ] One-pass confidence is **≥ 9.3/10**, justified by *evidence*, not optimism
- [ ] Every pre-flight spike that gates the design was **actually run during planning** (not just
      specified for the executor), its **output folded back into the plan**, and the throwaway deleted
- [ ] Every imported symbol/signature was verified by reading its source (no from-memory imports)
- [ ] The referenced test/seed harness was confirmed to exist (exact helper names + file:line) or the
      seeding is spelled out inline
- [ ] Any residual deduction below the floor is named explicitly with the spike/decision that would
      close it

## Report

After creating the Plan, provide:

- Summary of feature and approach
- Full path to created Plan file
- Complexity assessment
- Key implementation risks or considerations
- **Confidence score (must be ≥ 9.3/10)** for one-pass success, plus the concrete evidence backing it:
  the spikes you ran and their results, the symbols/harness you verified. If it could not reach 9.3,
  state why and what remains.