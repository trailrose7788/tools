# ADR-006: Optional External AI Provider

## Status

Accepted

## Context

LectureAI must remain usable and testable without network access, while allowing a later OpenAI-compatible deployment for summaries and RAG answers.

## Decision

The assistant selects its implementation through `build_ai_service`. `ai_provider=mock` is the default. `ai_provider=openai` requires an API key and uses the existing OpenAI-compatible endpoint settings. Provider failures are normalized to `RuntimeError` with redacted messages; API credentials are never included in exceptions or persisted data.

## Consequences

- Existing Mock behavior and offline tests remain stable.
- Real provider integration is opt-in and can be tested with a fake `urlopen` transport.
- Embeddings remain behind the separate `Embedder` port and currently use the deterministic Mock adapter.
- Production rollout still needs provider metrics, retry policy, secret-management guidance, and desktop configuration UX.
