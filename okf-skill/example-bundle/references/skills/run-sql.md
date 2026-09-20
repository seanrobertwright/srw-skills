---
type: Skill
title: Run an Attested Computation on the warehouse (postgres)
description: Executor instructions for Attested Computation concepts with runtime postgres; binds declared parameters, runs the query, and returns a receipt for the attester.
tags:
- skill
- executor
- postgres
generated: { by: claude-code/claude-fable-5-1, at: 2026-09-20T20:45:00Z }
---

# When to use

An `Attested Computation` whose `executor.resource` points here and whose
`runtime` is `postgres`.

# Steps

1. **Load the computation.** Read the single fenced block under `# Computation`
   in the concept body (or the file named by `computation:` when set). It
   contains `:name` bind variables, one per declared parameter.
2. **Bind parameters.** Pass caller-supplied values as server-side bind
   parameters. Do not string-interpolate: the attester rejects a receipt whose
   `executed_sql` shows literal substitution.
3. **Run the query** and record the statement text the server executed.
4. **Assemble the receipt** with exactly the fields the concept's
   `executor.receipt` declares:

   ```json
   {
     "query_id": "<server-side statement or log id>",
     "executed_sql": "<statement as executed, bind variables shown as :name>",
     "result": ["<first result row's cell values, in select order>"]
   }
   ```

5. **Never modify the computation.** If a required parameter is missing or of the
   wrong type, refuse and return an error receipt (`result: null`, `error: ...`).

# Post-conditions

Hand the receipt to the concept's `attester.resource`. Do not display the value
until the attester returns `ok: true`.
