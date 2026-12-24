# Integration Triage Lab

**Evidence-first troubleshooting for commerce APIs and catalog integrations.**

A small, independent portfolio demonstration of the workflow that a customer-facing technical engineer uses to investigate a broken integration: distinguish transport errors from data drift, isolate observations, recommend safe next steps, and review any AI-generated triage decision before it becomes an escalation.

This is a synthetic lab, not a commercial product, a production incident management system, or an implementation for any employer. It uses fictional catalog records and requires no API keys or proprietary datasets.

## Why this exists

An HTTP 200 response does not prove that a catalog integration is correct. A feed can return successfully while its prices, availability, product IDs, or other fields are out of sync. Conversely, an HTTP 429 is not evidence that the catalog itself is malformed. Separating those signals helps engineers avoid premature root-cause conclusions.

| Capability | What the lab demonstrates |
| --- | --- |
| API diagnostics | Classifies authentication, authorization, rate limit, resource, server, and timeout responses; recommends investigation rather than claiming a cause. |
| Data reconciliation | Identifies missing, unexpected and duplicate SKUs, schema errors and field discrepancies; compares prices as decimals. |
| Support engineering | Generates evidence-linked incident reports with triage severity and investigation steps. |
| AI engineering | Exports a structured, evidence-bound handoff and validates a proposed selection of findings. Unknown evidence, invented fields and omitted high-severity items are rejected. |
| Engineering practice | Python standard library, reproducible fixtures, automated tests, CI workflow and a non-root container definition. |

## Quick start

Requires Python 3.11+; no third-party dependencies or external services.

```bash
python -m triage analyze examples/catalog-drift.json --format markdown
python -m triage analyze examples/rate-limit.json
python -m unittest discover -s tests -v
```

[View a generated sample report](examples/sample-report.md).

For the first command, the synthetic feed returns HTTP 200, but the observed catalog contains a missing product, an unexpected product, one price mismatch and one availability mismatch. The CLI reports them as individual findings and recommends targeted checks.

## Architecture

```mermaid
flowchart LR
    A[Synthetic case JSON] --> B[Validate & normalize]
    B --> C[HTTP classification]
    B --> D[Catalog reconciliation]
    C --> E[Evidence registry]
    D --> E
    E --> F[JSON or Markdown incident report]
    E --> G[Structured AI handoff]
    G --> H[Optional external model or analyst draft]
    H --> I[Deterministic validation gate]
    E --> I
    I --> J[Human review]
```

The program does not contact a model or make HTTP requests. The optional AI handoff is deliberately an explicit boundary: a model may suggest which findings belong in an escalation, but only the deterministic diagnostic layer supplies facts and recommended investigation steps.

## AI handoff and evaluation

Create a structured handoff for the synthetic case:

```bash
python -m triage handoff examples/catalog-drift.json
```

The response contract is intentionally small:

```json
{
  "case_id": "DEMO-001",
  "selected_finding_ids": ["F001", "F002", "F003", "F004"],
  "requires_human_review": true
}
```

Validate an analyst or model output locally:

```bash
python -m triage validate examples/catalog-drift.json examples/draft-valid.json
python -m triage validate examples/catalog-drift.json examples/draft-invalid.json
```

The first command exits successfully. The second exits with status 1 and identifies invalid evidence references, unrecognized fields, omitted high-severity findings, and the missing human-review requirement. No model-generated claim is treated as evidence. The validator is a narrow structural and evidence-reference guard, not a general factuality verifier.

## Case format

```json
{
  "case_id": "DEMO-004",
  "http": {"status": 200},
  "expected": [
    {"sku": "DEMO-1", "title": "Notebook", "currency": "USD", "price": "9.50", "in_stock": true}
  ],
  "observed": [
    {"sku": "DEMO-1", "title": "Notebook", "currency": "USD", "price": "10.00", "in_stock": true}
  ]
}
```

Use an HTTP observation, a pair of catalog arrays, or both. Half-supplied catalog data is rejected instead of being interpreted as an empty feed. Missing/invalid fields and duplicate SKUs are reported. Currency and stock are compared independently. The first occurrence of a duplicate SKU is kept for investigation; production remediation is deliberately outside scope.

## Tests and deployment

Numeric JSON prices read by the CLI are parsed as exact decimals, so `0.10000000000000001` and `0.1` are reported as different. A Python `float` passed directly to `analyze()` has already lost any digits beyond float precision; pass prices as strings or `Decimal` there.

The tests cover HTTP response semantics, decimal equivalence and precision, malformed input, duplicate identifiers, catalog discrepancies, and successful and rejected structured AI drafts. The GitHub Actions configuration runs unit tests and CLI smoke checks on pushes and pull requests.

Optional container usage:

```bash
docker build -t integration-triage-lab .
docker run --rm integration-triage-lab
```

The container definition is provided for reproducibility; Docker execution is not necessary for the local test suite.

## Security and limitations

- All examples are fictional. Do not include real customer catalog records, credentials, internal URLs, or PII in fixtures.
- The diagnostic engine does not persist raw request payloads or process arbitrary HTTP headers. Identifiers such as case IDs and SKUs are included in evidence, so use only synthetic or pre-sanitized identifiers before sharing reports or handoffs.
- No model provider, live API, customer system, or external network call is integrated. The included draft files simulate valid and invalid responses.
- Findings are observations, not root-cause determinations. Severity is a lab heuristic, not a production SLA policy.
- The gate constrains structured references and flags; it cannot guarantee that a model is safe or that an escalation is complete. Human review remains required when findings exist.
- Read-only investigation is recommended. The tool never mutates an external catalog, retries a request, submits a ticket, or sends a message.

## Repository layout

```text
triage/             Diagnostic engine and command line interface
examples/           Synthetic inputs, AI draft examples and sample report
tests/              Deterministic regression suite
.github/workflows/  CI configuration
Dockerfile          Optional non-root container
```

## Next steps

Potential next iterations include a paginated mock API, schema contracts, tenant-safe correlation IDs, and a separately evaluated model adapter with explicit token and cost limits. Those capabilities are not represented as already implemented.
