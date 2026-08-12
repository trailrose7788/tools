# LectureAI Tasks

- [x] T1: Initialize Git repository and baseline project layout
  - Acceptance: `main` repository exists with specification and architecture documents.
  - Verify: `git status`.
  - Files: root configuration and documentation.

- [x] T2: Add FastAPI health/readiness skeleton
  - Acceptance: `GET /api/v1/health` returns a typed response without external services.
  - Verify: `make test-backend`.
  - Files: `services/api/app`, `services/api/tests`.

- [x] T3: Add React desktop shell and typed API client
  - Acceptance: frontend renders an operational dashboard shell and has a typed health client.
  - Verify: `make test-frontend` and frontend build.
  - Files: `apps/desktop/src`, frontend manifests.

- [ ] T4: Review Phase 1 open questions and approve contracts
  - Acceptance: product decisions recorded in an ADR or updated spec.
  - Verify: architecture review.
  - Files: `SPEC.md`, `docs/adr`.

- [ ] T5: Implement lecture session domain and SQLite repository
  - Acceptance: create/list/end session use cases pass unit and API tests.
  - Verify: `make test-backend`.
  - Files: domain, application, persistence adapter, migrations.

- [ ] T6: Implement audio capture vertical slice
  - Acceptance: permission-aware capture produces ordered bounded chunks.
  - Verify: native integration tests and manual recording check.
  - Files: Tauri capabilities, capture adapter, frontend recording state.

- [ ] T7: Integrate transcription and translation providers
  - Acceptance: finalized segments and translations stream to the UI with retries.
  - Verify: provider fakes plus opt-in integration test.
  - Files: AI ports/adapters, event transport, transcript UI.

- [x] V0.1-T1: Add audio transcription API contract
  - Acceptance: valid WAV upload returns ordered timestamped English segments; invalid uploads are rejected.
  - Verify: backend unit and API tests with a fake transcriber.
  - Files: backend domain/application/http modules and tests.

- [x] V0.1-T2: Add local Faster Whisper adapter
  - Acceptance: model loads lazily and transcribes a temporary WAV file without retaining audio.
  - Verify: adapter unit tests with a fake model plus opt-in real-model smoke test.
  - Files: backend transcription adapter and configuration.

- [x] V0.1-T3: Add microphone capture and WAV chunks
  - Acceptance: start/stop controls tracks and produces valid mono PCM WAV chunks every four seconds.
  - Verify: frontend unit tests using fake media/audio primitives.
  - Files: frontend audio modules and worklet.

- [x] V0.1-T4: Add live transcript workflow
  - Acceptance: chunks upload serially, completed text renders in sequence, and recoverable errors remain visible.
  - Verify: frontend component tests and manual desktop microphone smoke test.
  - Files: frontend API client, hook/state, and workspace UI.

- [x] V0.2-T1: Add best-effort LLM translation and bilingual subtitle contract
  - Acceptance: transcription responses optionally include Chinese translations; translation failure preserves English.
  - Verify: backend translation and API tests, frontend response validation.
  - Files: translation port/adapter, transcription contract, bilingual UI.

- [x] V0.2-T2: Save classroom records
  - Acceptance: completed bilingual segments can be explicitly saved to SQLite without raw audio.
  - Verify: repository/API tests and frontend save-flow test.
  - Files: records domain, SQLite adapter, save API, workspace action.

- [x] V1-T1: Add SQLite migrations and normalized classroom history
  - Acceptance: migrations are idempotent; classroom sessions and transcript segments can be queried independently.
  - Verify: migration, repository, and API tests.
  - Files: persistence migration runner, session domain/repository, history HTTP adapter.

- [x] V2-T1: Harden bounded transcription queue
  - Acceptance: transient chunk failures retry within a bounded attempt count; permanent failures remain recoverable and later chunks continue.
  - Verify: queue unit tests and full frontend regression suite.
  - Files: frontend transcription queue and live transcription hook.

- [x] V3-T1: Add resilient translation status contract
  - Acceptance: translation state is explicit; failed translation does not hide or delay English subtitles.
  - Verify: API/client/component tests and full regression suite.
  - Files: transcription response contract, translation adapter response, bilingual subtitle UI.

- [x] V4-T1: Persist Mock AI study materials
  - Acceptance: generated summary, knowledge points, and Markdown notes are stored by classroom session and can be retrieved.
  - Verify: use-case, repository, API, and desktop tests.
  - Files: AI persistence adapter, study-material API, assistant workflow.

- [x] V5-T1: Add secure course document ingestion
  - Acceptance: bounded PDF/PPT/PPTX uploads are hashed, parsed through adapters, chunked, and searchable without exposing raw files.
  - Verify: parser, duplicate, invalid-file, and API tests.
  - Files: document domain, upload adapter, parser ports, knowledge persistence.

- [x] V6-T1: Add embedding and vector retrieval ports
  - Acceptance: Mock embedding/vector adapters work offline and retrieval preserves course-scoped citations.
  - Verify: embedder, vector store, hybrid retrieval, and RAG tests.
  - Files: AI/vector ports, mock adapters, retrieval use case.

- [x] V7-T1: Connect hybrid retrieval to citation-grounded RAG
  - Acceptance: course-scoped answers cite indexed chunks and return a clear no-evidence result.
  - Verify: RAG use-case, API, persistence, and isolation tests.
  - Files: retrieval wiring, assistant application service, Q&A repository/API.

- [x] V8-T1: Add classroom and study-material exports
  - Acceptance: saved records export to Markdown and PDF without exposing raw audio.
  - Verify: export adapter, API, file-content, and desktop workflow tests.
  - Files: export ports/adapters, history API, desktop actions.

- [x] V9-T1: Harden external provider adapters and release workflow
  - Acceptance: external AI remains opt-in, bounded, redacted, and replaceable by Mock adapters.
  - Verify: provider contract, timeout, configuration, and release checks.
  - Files: AI adapters, settings, observability, packaging docs.

- [ ] V3-T1: Add resilient translation status contract
  - Acceptance: translation state is explicit; failed translation does not hide or delay English subtitles.
  - Verify: API/client/component tests and full regression suite.
  - Files: transcription response contract, translation adapter response, bilingual subtitle UI.
