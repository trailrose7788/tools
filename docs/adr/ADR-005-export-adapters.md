# ADR-005: Classroom Export Adapters

## Status

Accepted

## Context

Saved classroom records and AI notes need portable study artifacts without coupling the HTTP layer to a document-generation library.

## Decision

Export is represented by `ExportDocument` and separate Markdown/PDF adapter protocols. The HTTP endpoint accepts only `markdown` or `pdf`, returns stable attachment names, and never includes raw audio. Markdown is the canonical readable representation. The current PDF adapter is deterministic and dependency-free for the local development path; a typography/font-capable implementation can replace it without changing the endpoint contract.

## Consequences

- Existing saved bilingual records can be exported without changing persistence schemas.
- Optional persisted AI notes are included when available.
- PDF visual QA requires a local PDF renderer and suitable font dependencies before release packaging.
