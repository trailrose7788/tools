# LectureAI Specification

## Objective

LectureAI is a local-first desktop assistant for international students attending English-language classes. It captures microphone audio, turns speech into timestamped English transcripts, translates transcript segments into Chinese, produces structured study notes, and answers questions over course materials.

### Phase 1 scope

- Establish the Tauri + React + TypeScript frontend shell.
- Establish the FastAPI + Python backend shell with health and session contracts.
- Define boundaries for audio, transcription, translation, summarization, export, and retrieval.
- Add SQLite and ChromaDB configuration placeholders without connecting production adapters yet.
- Provide runnable development commands, environment templates, tests, and documentation.

### Out of scope for Phase 1

- Real microphone capture, Whisper inference, LLM calls, embedding generation, PDF/PPT ingestion, authentication, sync, and production packaging.

## Version 0.1: Live English Transcription

### Scope

- The user can start and stop microphone recording from the desktop workspace.
- The client captures mono PCM audio and emits an independently decodable WAV chunk every four seconds.
- Chunks are uploaded serially to `POST /api/v1/transcriptions` with a session ID and sequence number.
- Faster Whisper transcribes each chunk as English and returns finalized timestamped segments.
- The client orders successful responses by sequence and appends source text in the live transcript pane.
- Audio chunks are temporary and are not persisted after transcription.

### Out of scope

- Translation, summarization, note generation, RAG, accounts, synchronization, lecture history, and database persistence.

## Version 0.2: Bilingual classroom records

- Each finalized English transcript segment receives an optional Simplified Chinese translation through a configurable Translator port.
- The existing transcription request remains compatible; the response adds optional `translation` fields.
- The desktop workspace renders English and Chinese side by side as segments arrive.
- After recording stops, the user can save the bilingual segment list and title to SQLite. Raw audio is never persisted.
- LLM translation is best effort. Provider errors preserve the English transcript and leave the record save action available.
- True token-level streaming. Version 0.1 provides near-real-time chunked transcription.

### Acceptance criteria

- Microphone permission denial produces an actionable UI error without leaving the app in a recording state.
- Start/stop is idempotent and always releases media tracks and the audio context.
- Empty, unsupported, or oversized uploads are rejected before Faster Whisper runs.
- Transcription errors do not discard already completed transcript segments.
- Default automated tests use fakes and require neither a microphone nor a downloaded model.
- A manual smoke test can record English speech and display it after a chunk is processed.

## Tech Stack

- Desktop shell: Tauri 2.x
- Frontend: React 19, TypeScript, Vite, Tailwind CSS
- Backend: Python 3.11+, FastAPI, Pydantic Settings
- Persistence: SQLite (metadata and notes), ChromaDB (vector index)
- AI adapters: Faster Whisper, OpenAI API, OpenAI-compatible embeddings
- Testing: Vitest/React Testing Library, pytest/httpx

## Commands

```bash
# Install all dependencies
make install

# Start frontend and backend development servers
make dev

# Run backend unit and API tests
make test-backend

# Run frontend tests and type checks
make test-frontend

# Run all checks
make check
```

## Project Structure

```text
apps/desktop/                 Tauri + React desktop client
  src/                         UI, API client, state, and presentation models
  src-tauri/                   Native shell and OS capabilities
services/api/                  FastAPI application
  app/domain/                  Framework-free entities and ports
  app/application/             Use cases and orchestration
  app/adapters/                HTTP, SQLite, AI, audio, and vector adapters
  tests/                        Backend unit and integration tests
packages/contracts/            Versioned cross-boundary API schemas
docs/                          Architecture, ADRs, API and operations docs
tasks/                         Phase plan and executable task list
```

## Code Style

Python uses typed functions, `snake_case`, immutable domain value objects where practical, and dependency injection at the application boundary. TypeScript uses strict mode, `camelCase` variables, `PascalCase` components/types, and explicit API response types.

```python
class SessionRepository(Protocol):
    async def save(self, session: LectureSession) -> LectureSession: ...

async def create_session(
    command: CreateSessionCommand,
    repository: SessionRepository,
) -> LectureSession:
    session = LectureSession.start(title=command.title, course_id=command.course_id)
    return await repository.save(session)
```

## Testing Strategy

- Unit tests cover domain rules, transcript normalization, and use cases using in-memory ports.
- API integration tests cover request validation, response envelopes, and health/readiness behavior.
- Frontend component tests cover recording state, transcript rendering, and API error states.
- Tauri end-to-end tests are reserved for critical native permission and export flows.
- External AI providers are never required for the default test suite; use deterministic fakes.

## Boundaries

- Always: validate external input, keep domain code framework-free, use typed contracts, run `make check` before commits, and keep secrets out of Git.
- Ask first: schema migrations, new paid/external services, native permission changes, CI changes, and breaking API changes.
- Never: commit API keys, send microphone audio anywhere without an explicit user action, bypass failing tests, or couple domain code directly to FastAPI/ORM/provider SDKs.

## Success Criteria

- A fresh checkout can install dependencies and start the frontend and backend shells with documented commands.
- `GET /api/v1/health` returns a typed response and the frontend can display backend connectivity.
- The repository contains a documented, testable boundary for each core capability.
- Default tests and static checks pass without network access or external API credentials.
- Every Phase 1 decision and deferred risk is visible in the architecture and plan documents.

## Open Questions

- Which operating systems are required for the first release (macOS only, or macOS/Windows/Linux)?
- Should audio default to local Faster Whisper, or support an opt-in cloud transcription fallback?
- Is the product single-user local-only for the MVP, or should accounts/sync be designed now?
- Which OpenAI-compatible endpoint and model policy will be used in production?
- What retention and deletion controls are required for recordings and derived transcripts?
