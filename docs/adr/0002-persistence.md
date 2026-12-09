# ADR 0002: Persistence and retrieval

- Status: Proposed
- Decision: PostgreSQL 16+ is the local relational store; pgvector is the local retrieval alternative. Deployed hybrid retrieval uses Azure AI Search; original files use Blob Storage. Use SQLAlchemy 2 and Alembic when relational schema is implemented.
- Consequences: Retrieval adapter contracts must be backend-neutral. ACL and document-version filters are mandatory at query time; no stale version may be returned.