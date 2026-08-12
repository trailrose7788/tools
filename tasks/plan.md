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

## Version 0.1: Live English Transcription (implementation complete)

- [x] Define the audio upload/transcription contract and initial tests.
- [x] Implement the Faster Whisper adapter behind a `Transcriber` port.
- [x] Implement microphone PCM capture and independent WAV chunk encoding.
- [x] Add a bounded serial upload queue and recording state machine.
- [x] Render ordered transcript segments and recoverable error states.
- [x] Verify API, frontend, native build, and automated microphone flow.
- [ ] Run a real desktop microphone smoke test on the target OS.

## Version 0.2: Bilingual classroom records (complete)

- [x] Add an optional translation port and OpenAI-compatible adapter.
- [x] Extend transcription responses with non-breaking Chinese translations.
- [x] Persist completed classroom records in SQLite behind a repository port.
- [x] Render live English and Chinese columns with translation failure recovery.
- [x] Add an explicit save-record action and regression coverage.
- [x] Verify backend, frontend, type checks, and production build.

## Version 0.3: AI classroom assistant (complete)

- [x] Define Mock AI Service contracts for notes, knowledge points, Markdown, and RAG answers.
- [x] Normalize SQLite classroom, course, document, note, and Q&A schemas.
- [x] Add course knowledge-base ingestion and citation-aware keyword retrieval.
- [x] Add assistant APIs and desktop workflow without changing live transcription.
- [x] Verify default offline tests, type checks, and production build.

## Phase 2: Contracts and persistence

- Define shared session/transcript/event schemas.
- Add SQLite migrations and repositories behind ports.
- Add API integration tests with a temporary database.

## Phase 1: Database migrations and classroom history (complete)

- [x] Add an idempotent SQLite migration runner and schema version table.
- [x] Normalize classroom sessions and transcript segments while preserving Version 0.2 records.
- [x] Add create, end, list, and search classroom session APIs.
- [x] Add repository and API tests for migration and history behavior.
- [x] Verify existing transcription, translation, AI, and knowledge-base behavior.

## Phase 2: Audio and transcription reliability (complete)

- [x] Add bounded retry behavior for transient transcription failures.
- [x] Preserve serial processing and final error reporting semantics.
- [x] Add retry/backpressure regression tests without changing the API contract.
- [x] Verify existing microphone, transcription, translation, and session behavior.

## Phase 3: Translation reliability and subtitle states (complete)

- [x] Add a backward-compatible translation status field.
- [x] Distinguish completed, pending, and failed translation states in the UI.
- [x] Preserve English subtitle availability when translation fails.
- [x] Add API, client, and component regression tests.
- [x] Verify full backend/frontend regression suite.

## Phase 4: Persistent Mock AI study materials (complete)

- [x] Add a study-material generation use case with explicit result status.
- [x] Persist summaries, Markdown notes, and knowledge points by classroom session.
- [x] Add retrieve/regenerate API behavior and tests.
- [x] Add desktop actions for generating and viewing persisted materials.
- [x] Verify full regression suite.

## Phase 5: Course document ingestion (complete)

- [x] Add secure PDF/PPT/PPTX upload contracts and document metadata.
- [x] Add parser ports with deterministic Mock parser fixtures.
- [x] Persist parser status, content hash, page/slide metadata, and chunks.
- [x] Add upload, duplicate, invalid-file, and chunking tests.
- [x] Keep raw course files local and outside HTTP response payloads.

## Phase 6: Embedding and vector retrieval ports (complete)

- [x] Define Embedder and VectorStore ports.
- [x] Add deterministic Mock Embedder and in-memory vector store.
- [x] Add embedding version/dimension metadata to indexed chunks.
- [x] Add hybrid retrieval contract with FTS fallback.
- [x] Verify vector retrieval course isolation and deduplication behavior.

## Phase 7: Citation-grounded RAG answers (complete)

- [x] Build course-scoped vector index from persisted knowledge chunks.
- [x] Wire hybrid retrieval into the assistant answer use case.
- [x] Return persisted Q&A messages with source citations.
- [x] Define no-evidence behavior and prompt-injection-safe context boundaries.
- [x] Verify API, persistence, course isolation, and frontend regression behavior.

## Phase 8: Export and study workflow (complete)

- [x] Add Markdown export for saved classroom sessions and AI notes.
- [x] Add deterministic PDF export adapter and download endpoint.
- [x] Add export endpoint with stable filenames and format validation.
- [x] Verify export content, file safety, and frontend regression behavior.

## Phase 9: Provider adapters and release hardening (in progress)

- [x] Add explicit OpenAI-compatible LLM adapter behind the existing AIService port.
- [x] Add provider timeout, configuration, and redaction tests.
- [x] Add API request IDs, structured request logs, and redacted telemetry tests.
- [x] Add release checklist for packaging, permissions, performance, and privacy checks.

The real embedding provider and release hardening remain in this phase; the default application path continues to use Mock adapters.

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
