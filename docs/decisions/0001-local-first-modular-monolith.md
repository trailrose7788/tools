# ADR-001: Use a Local-First Modular Monolith

## Status

Accepted

## Date

2026-08-12

## Context

LectureAI captures sensitive classroom audio, performs latency-sensitive transcription, stores personal study records, and integrates several replaceable AI providers. The MVP is a single-user desktop product, but its audio, AI, persistence, and retrieval concerns need clear ownership and independent tests.

## Decision

Build LectureAI as a local-first modular monolith:

- Tauri owns native permissions, application lifecycle, and desktop packaging.
- React owns presentation and local interaction state.
- FastAPI owns application use cases and exposes a versioned local API.
- Domain and application code depend on provider ports, not Whisper, OpenAI, SQLite, or ChromaDB SDKs.
- SQLite is the source of truth; ChromaDB is a rebuildable retrieval index.

## Alternatives Considered

### Microservices

Rejected for the MVP. Separate transcription, translation, and retrieval services would add deployment, networking, authentication, and observability overhead without independent scaling needs on a single desktop.

### All logic in Tauri/Rust

Rejected because the required speech and AI ecosystem is strongest in Python, while a full Rust rewrite would slow model integration and experimentation.

### Browser-only application

Rejected because reliable microphone permissions, local model processes, filesystem exports, and offline storage are core product requirements.

## Consequences

- Local data and audio can remain on the user's machine by default.
- Provider adapters can be replaced and tested using in-memory fakes.
- The application must manage a local FastAPI process during desktop startup and shutdown.
- Native packaging needs both Rust and Python-side distribution work.
- Modules can later be extracted into services only when measurements justify it.
