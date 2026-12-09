# ADR 0003: Deployment

- Status: Proposed
- Decision: Docker/Compose for reproducible local development; Azure infrastructure in Bicep; containerized API and ingestion worker. Kubernetes/Helm is not required until a deployment need is demonstrated.
- Consequences: Keep local dependencies replaceable and deployment independently buildable. Use managed identity in Azure and Key Vault for secrets.