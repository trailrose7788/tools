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
