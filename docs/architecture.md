# LectureAI Architecture

## Architectural Style

LectureAI uses a local-first modular monolith with Clean Architecture and hexagonal ports/adapters. The desktop UI and API service are separate deployable processes in development, but the system remains simple to package as one desktop application later.

Dependencies point inward:

```text
Tauri/React UI  --->  HTTP contract  --->  FastAPI adapters
                                             |
                                             v
                                      Application use cases
                                             |
                                             v
                                      Domain entities/ports
                                             ^
                                             |
                    SQLite / Whisper / OpenAI / ChromaDB adapters
```

The domain does not import React, FastAPI, SQLAlchemy, Whisper, OpenAI, or ChromaDB. Provider-specific behavior is isolated behind ports so local fakes can be used in tests and providers can be changed without rewriting use cases.

## Bounded Contexts

1. **Lecture capture**: microphone lifecycle, audio chunks, recording state, and permission errors.
2. **Transcript**: timestamped source segments, normalization, and stable segment identity.
3. **Language assistance**: translation, terminology, summaries, and exam-focus extraction.
4. **Knowledge base**: course documents, chunking, embeddings, vector search, and grounded answers.
5. **Study records**: courses, lecture sessions, notes, exports, and retention/deletion.

The contexts communicate through IDs and explicit DTOs rather than sharing persistence models.

## Runtime Components

- **Desktop shell**: owns microphone permission, local filesystem dialogs, application lifecycle, and secure communication with the React view.
- **React client**: renders recording controls, transcript/translation panes, study notes, and knowledge-base chat. It never calls provider SDKs directly.
- **FastAPI service**: validates HTTP requests, invokes use cases, and streams progress events.
- **SQLite adapter**: stores courses, lecture sessions, transcript segments, translations, summaries, and export metadata.
- **Audio pipeline**: receives short PCM/WAV chunks, assigns sequence numbers, and applies backpressure. It must not block the UI thread.
- **Transcription adapter**: Faster Whisper by default; returns immutable segments with `start_ms`, `end_ms`, language, and confidence.
- **LLM adapters**: translation, summarization, and Q&A use separate ports. Streaming responses are represented as events.
- **Embedding/vector adapters**: deterministic chunk IDs and ChromaDB collection per course. Source document and chunk metadata remain in SQLite.

## Event Flow: Live Lecture

1. User starts a lecture session in the desktop UI.
2. Tauri requests microphone permission and opens a capture stream.
3. The client sends bounded audio chunks to the API or local worker, each with session ID and sequence number.
4. Transcription emits timestamped English segments.
5. Translation consumes finalized segments and emits Chinese counterparts while preserving source IDs.
6. The UI updates incrementally; SQLite persists finalized segments and translations.
7. The summarization use case consumes a finalized transcript snapshot when requested or when the lecture ends.

The pipeline is at-least-once. Segment IDs and chunk sequence numbers make retries idempotent. Partial transcripts are ephemeral until finalized.

## Data Model (Phase 1 Contract)

- `Course`: `id`, `name`, `code`, `createdAt`, `archivedAt`.
- `LectureSession`: `id`, `courseId`, `title`, `status`, `startedAt`, `endedAt`.
- `TranscriptSegment`: `id`, `sessionId`, `sequence`, `startMs`, `endMs`, `sourceText`, `language`, `isFinal`.
- `Translation`: `segmentId`, `targetLanguage`, `text`, `provider`, `createdAt`.
- `StudyNote`: `sessionId`, `summaryMarkdown`, `keyPoints`, `terminology`, `examFocus`, `updatedAt`.
- `SourceDocument`: `id`, `courseId`, `filename`, `mimeType`, `checksum`, `ingestionStatus`.
- `DocumentChunk`: `id`, `documentId`, `chunkIndex`, `text`, `page`, `embeddingRef`.

SQLite is the source of truth for metadata. ChromaDB is a rebuildable index and must never be the only copy of document text or ownership metadata.

## API Principles

- Base path: `/api/v1`.
- JSON fields use `camelCase`; Python internals use `snake_case`.
- Every error uses `{ "error": { "code", "message", "details" } }`.
- List endpoints are paginated from their first version.
- Long-running work exposes job IDs and progress events rather than holding an HTTP request open indefinitely.
- Server-sent events or WebSockets are reserved for live transcript/progress streams; command endpoints remain ordinary REST.

## Security and Privacy

- Audio stays local by default. Cloud AI is an explicit configuration and UI choice.
- API keys are read from environment variables and never sent to the frontend or stored in SQLite.
- File uploads are validated by MIME type, extension, size, and content parser before indexing.
- Prompt-injection content in uploaded documents is treated as untrusted data; Q&A answers must cite source chunks and distinguish evidence from inference.
- Recordings and transcripts expose explicit delete/export controls.

## ADR Candidates

- ADR-001: local-first desktop and modular-monolith deployment.
- ADR-002: event-driven live transcript pipeline with idempotent segment processing.
- ADR-003: SQLite source of truth plus rebuildable ChromaDB index.
- ADR-004: provider ports for local Whisper and cloud LLM fallback.
