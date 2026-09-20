# Ontology Output Formats

Use the least formal representation that satisfies the current need.

- **YAML** — preferred working format for human review, examples, fixtures, and early validation.
- **JSON-LD** — useful when JSON tooling and linked-data semantics both matter.
- **RDF/Turtle** — useful for interoperable triples, SPARQL, and semantic-web tooling.
- **OWL** — use when formal class axioms and automated reasoning are justified.
- **SHACL** — use for graph validation and machine-checkable constraints.
- **Property graph** — useful for traversal-heavy applications such as Neo4j.

Do not formalize prematurely. First confirm the conceptual model answers its competency questions and has stable semantics.
