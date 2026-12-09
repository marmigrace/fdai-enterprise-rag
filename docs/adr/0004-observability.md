# ADR 0004: Observability

- Status: Proposed
- Decision: Instrument through OpenTelemetry and structured logs; record trace/request IDs, retrieval scores, outcome metadata, latency and token usage.
- Consequences: Do not capture prompts or document content by default. Redact credentials, personal information and authorization headers; define metric names and retention before deployment.