# Ontology Modeling Rules

## Class vs instance

Use a **class** for a reusable category and an **instance** for a specific real-world or fictional entity.

- `Equipment` → class
- `Coater #2` → instance
- `EnergySource` → class
- `480 VAC supply on Coater #2` → instance

Do not create a class merely because a noun appears in source text.

## Relationships before hierarchy

Prefer explicit predicates such as:

- `has_energy_source`
- `isolated_by`
- `controlled_by`
- `requires_training`
- `verified_by`
- `satisfies_requirement`

Avoid deep subclass trees unless inheritance is semantically meaningful.

## Canonical IDs and labels

IDs are stable machine identifiers. Labels are human-readable and may change.

Keep synonyms separate from the canonical concept rather than creating duplicate concepts.

## Schema vs data

Keep class and predicate definitions distinct from operational instances and assertions.

## Requirements and documents

A regulation, procedure, or source document is not the same thing as the individual requirement or domain assertion extracted from it. Model these separately when traceability matters.

## Time

For revision-sensitive domains, model `valid_from`, `valid_until`, `supersedes`, `revision_of`, and observation/inspection dates explicitly rather than overwriting history.
