# Provenance and Uncertainty

Important assertions should carry provenance and epistemic state.

Recommended fields include:

```yaml
source_id: SRC-001
assertion_method: human_asserted
verification_state: verified
confidence: 1.0
```

Useful verification states:

- `verified`
- `not_verified`
- `unknown`
- `not_applicable`
- `conflicting`
- `invalidated`

**Missing evidence is not the same as false or noncompliant.**

When extracting from documents, distinguish:

```text
Document statement -> candidate/extracted assertion -> verified domain assertion -> inference -> finding
```

Never silently resolve credible source conflicts. Preserve the competing claims and identify the required resolution authority.

For high-impact EH&S or compliance conclusions, preserve the controlling source, locator, version/revision, and date whenever practical.
