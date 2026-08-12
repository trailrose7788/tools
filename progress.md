# LectureAI Progress

## 2026-08-12

- Created `/Users/dominic/LectureAI` and initialized a `main` Git repository.
- Added the Phase 1 specification, architecture document, delivery plan, task list, and findings log.
- Added README, ignore rules, Make targets, environment templates, and the health contract.
- Added the FastAPI Clean Architecture skeleton and a contract test for `/api/v1/health`.
- Recorded ADR-001 for the local-first modular-monolith decision.
- Initial backend test invocation failed before collection because dependencies were not installed; dependency installation remains pending.
- Added the React/Tailwind operational workspace and minimal Tauri 2 native shell.
- Locked Python and npm dependencies; the npm installation and audit reported zero vulnerabilities.
- Verification passed: one backend API test, Ruff, two frontend tests, TypeScript, and Vite production build.
- Tauri environment inspection found Rust/Cargo and full Xcode are not installed; Xcode Command Line Tools are available.
- Installed Rust stable with the minimal profile and verified the native shell using offline `cargo check`.
- Added reproducible desktop icons and verified desktop/mobile layouts with Playwright screenshots.
- Fixed review findings for packaged-Tauri CORS and runtime health-response validation.
- Reviewed the final staged diff and credential patterns; no issues found.
- Created the initial Conventional Commit: `eced939 chore: initialize LectureAI foundation`.
- Phase 1 foundation is complete. Product decisions listed in `SPEC.md` gate Phase 2 behavior.

## Version 0.1 - 2026-08-12

- Started `feature/v0.1-live-transcription` for the microphone-to-Faster-Whisper vertical slice.
- Scoped the release to English source transcription with four-second WAV chunks and no persistence, translation, or summary features.
- Added the transcription domain port, timestamp-offset use case, multipart API contract, and fake-provider tests.
- Test collection identified the required `python-multipart` runtime dependency; added it explicitly.
- Added lazy Faster Whisper configuration (`tiny.en`/CPU/int8 by default) and provider-isolation tests.
- Completed the Version 0.1 live transcription slice: mono AudioWorklet capture, independent PCM WAV chunks, bounded serial uploads, ordered transcript rendering, permission/error recovery, and temporary server-side audio handling.
- Added regression coverage for queue draining during an in-flight request and partial-tail WAV flushing.
- Verification passed: backend 9 tests, frontend 17 tests, Ruff, TypeScript, and Vite production build.
- Real-device microphone smoke testing remains pending; the automated capture environment covers permission denial, cleanup, WAV chunking, queueing, and transcript recovery.

## Version 0.2 - 2026-08-12

- Started the bilingual subtitles and classroom-record persistence slice on the existing Version 0.1 working tree.
- Chose additive transcription response fields, best-effort translation, explicit record saving, and SQLite JSON persistence without raw audio retention.
- Added the Version 0.2 translation port/adapter, bilingual live subtitle rendering, SQLite classroom-record API, and explicit save action.
- Verification passed: backend 12 tests and Ruff; frontend 18 tests, TypeScript, and Vite production build.
- Local dev servers could not bind ports 1420/8000 in the managed sandbox (`EPERM`); no application error was observed.

## Version 0.3 - 2026-08-12

- Started the AI classroom assistant slice with a normalized SQLite design and Mock AI Service boundary.
- Added Mock AI Service APIs for summaries, knowledge points, Markdown notes, course indexing, and citation-aware RAG answers.
- Added normalized classroom/session/transcript, course/document/chunk, AI note, knowledge point, QA message, and citation tables while retaining the Version 0.2 JSON record compatibility table.
- Phase 1 complete: added idempotent SQLite migrations, normalized classroom session history, create/end/list/search session APIs, and migration/session regression tests.
- Verification passed: backend 20 tests and Ruff; frontend 18 tests, TypeScript, and Vite production build.
- Phase 2 complete: added bounded retry support for transient transcription failures while preserving serial queue processing and permanent-failure reporting.
- Verification passed: backend 20 tests and Ruff; frontend 20 tests, TypeScript, and Vite production build.
- Phase 3 complete: added explicit pending/completed/failed translation status while keeping English subtitles available on provider failure.
- Verification passed: backend 21 tests and Ruff; frontend 20 tests, TypeScript, and Vite production build.
- Phase 4 complete: persisted Mock AI summaries, Markdown notes, and knowledge points by classroom session with retrieve/regenerate behavior.
- Verification passed: backend 23 tests and Ruff; frontend 21 tests, TypeScript, and Vite production build.
- Phase 5 complete: added bounded PDF/PPT/PPTX upload validation, Mock Parser Adapter, content hashing, source-aware sections, and knowledge-base indexing without raw-file persistence.
- Verification passed: backend 26 tests and Ruff; frontend 21 tests, TypeScript, and Vite production build.
- Phase 6 complete: added Embedder and VectorStore ports, deterministic Mock Embedder, in-memory cosine retrieval, embedding metadata schema, and hybrid keyword/vector retrieval with course isolation.
- Verification passed: backend 29 tests and Ruff.
- Phase 7 complete: connected course-scoped hybrid retrieval to Mock RAG answers, persisted Q&A messages and citations, and defined no-evidence behavior for unrelated questions.
- Verification passed: backend 30 tests and Ruff; frontend 21 tests, TypeScript, and Vite production build.
- Phase 8 complete: added Markdown and PDF export ports/adapters and a validated classroom-record download endpoint that includes optional AI notes.
- Verification passed: backend 33 tests and Ruff; frontend 21 tests, TypeScript, and Vite production build. PDF visual rendering remains pending because reportlab and Poppler are unavailable in this environment.
- Phase 9 partial: added an explicit opt-in OpenAI-compatible AIService adapter and provider factory while preserving the default offline Mock AI Service.
- Verification passed: backend 36 tests and Ruff; frontend 21 tests, TypeScript, and Vite production build.
- Phase 9 observability increment: added request correlation IDs and redacted structured HTTP request logs.
- Verification passed: backend 37 tests and Ruff; frontend 21 tests, TypeScript, and Vite production build.
- Phase 9 complete: added opt-in OpenAI-compatible embeddings, provider configuration examples, desktop history/export workflow, and release privacy/performance checklist.
- Verification passed: backend 40 tests and Ruff; frontend 21 tests, TypeScript, and Vite production build.
