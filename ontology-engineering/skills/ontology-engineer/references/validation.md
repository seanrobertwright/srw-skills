# Ontology Validation

Validation should test both the model and its usefulness.

## Structural checks

- Unique IDs
- Resolvable references
- Defined classes and predicates
- Valid domain/range use
- Allowed controlled-vocabulary values
- Required definitions

## Semantic checks

- No unintended cycles in taxonomies
- No contradictory mutually exclusive states without an explicit conflict model
- Temporal states respect valid intervals
- Superseded revisions are not silently treated as current

## Competency-question coverage

For every competency question, identify the ontology path and mark coverage as:

- `pass`
- `partial`
- `fail`
- `external_dependency`

## Rule outputs

Keep these categories separate:

- model integrity errors
- warnings
- missing evidence / unknowns
- domain findings
- recommendations

## Test fixtures

Include at least one conforming case, one failing case, and one missing-evidence case. Add a conflicting-source fixture where source reconciliation matters.
