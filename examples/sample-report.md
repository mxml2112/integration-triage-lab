# Integration report: DEMO-001

**Severity:** high

Findings are observations and investigative next steps, not verified root causes. No external requests were made.

## F001 — MISSING_SKU (high)

Observation: SKU DEMO-102 is absent from the observed catalog.

Next step: Check mapping, filters, pagination and ingestion completeness.

## F002 — UNEXPECTED_SKU (medium)

Observation: SKU DEMO-103 is absent from the expected catalog.

Next step: Check stale records and feed deletion or update behavior.

## F003 — FIELD_MISMATCH (high)

Observation: SKU DEMO-101: price differs between expected and observed records.

Next step: Compare source-to-target field mapping and transformation rules.

## F004 — FIELD_MISMATCH (high)

Observation: SKU DEMO-101: in_stock differs between expected and observed records.

Next step: Compare source-to-target field mapping and transformation rules.

