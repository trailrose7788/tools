# LectureAI Delivery Plan

## Phase 1: Foundation (complete)

- [x] Define product scope, assumptions, boundaries, and success criteria.
- [x] Choose modular-monolith + Clean Architecture boundaries.
- [x] Create repository, manifests, environment templates, and documentation.
- [x] Create frontend and backend health-check skeletons.

## Decision gates before Phase 2

- Confirm target operating systems and MVP distribution priority.
- Confirm local-only versus opt-in cloud transcription behavior.
- Confirm retention/deletion policy and production OpenAI-compatible endpoint.

## Phase 2: Contracts and persistence

- Define shared session/transcript/event schemas.
- Add SQLite migrations and repositories behind ports.
- Add API integration tests with a temporary database.

## Phase 3: Desktop capture vertical slice

- Implement Tauri microphone permission and bounded audio chunking.
- Add recording state machine in the React client.
- Add local transport to the API and retry/backpressure behavior.

## Phase 4: Transcription and translation

- Integrate Faster Whisper behind `Transcriber` port.
- Persist finalized timestamped segments.
- Add streaming translation behind `Translator` port.

## Phase 5: Notes and exports

- Implement summary/key-point/terminology/exam-focus jobs.
- Add Markdown export, then PDF export with deterministic fixtures.

## Phase 6: Knowledge base

- Implement PDF/PPT ingestion, parsing, chunking, checksum deduplication.
- Add embeddings and ChromaDB adapter.
- Add grounded Q&A with citations and prompt-injection defenses.

## Phase 7: Hardening and release

- Add native permission UX, crash recovery, observability, packaging, and CI.
- Run performance, privacy, and end-to-end acceptance checks on target operating systems.

## Risks and Mitigations

| Risk | Mitigation |
| --- | --- |
| CPU/GPU load from local Whisper | Start with configurable model size and worker process; measure before optimizing. |
| Audio loss during provider latency | Bounded local queue, sequence IDs, retryable jobs, and persisted finalized chunks. |
| Hallucinated summaries or answers | Require transcript/document citations and expose source evidence in the UI. |
| Large documents exhaust memory | Stream parsing and chunking; enforce upload and collection limits. |
| Native permission differences | Keep capture behind a Tauri capability adapter and test per OS. |

## Errors Encountered

| Error | Resolution |
| --- | --- |
| Repository init command could not start in a missing working directory | Created the directory first, then initialized Git. |
| Initial long documentation patch had malformed add-file lines | Split the patch into smaller atomic edits. |
