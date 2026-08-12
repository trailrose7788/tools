# ADR-004: Citation-Grounded RAG Boundary

## Status

Accepted

## Context

The classroom assistant needs course-aware answers while remaining usable offline during development. Keyword search alone is useful but brittle, while a vector provider must remain replaceable when a real embedding service is introduced.

## Decision

The assistant uses a hybrid retriever behind `Embedder` and `VectorStore` ports. Persisted knowledge chunks are indexed per course using the deterministic Mock Embedder and queried together with SQLite FTS results. Results are deduplicated by chunk ID and converted into explicit answer sources.

Answers are persisted as `qa_messages` with `qa_citations`. A course-scoped question with no matching evidence returns the existing explicit no-support answer and an empty citation list. Client-supplied sources remain supported for backward compatibility and controlled tests.

## Consequences

- The default development path has no network or API key dependency.
- Course IDs are applied at both keyword and vector retrieval boundaries; raw retrieved text is only passed to the selected AI adapter as source context.
- The Mock Embedder is intentionally replaceable; its lexical behavior is not a production quality claim.
- Future providers can implement the ports without changing HTTP contracts or the assistant UI.
