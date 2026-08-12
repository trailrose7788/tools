# LectureAI

LectureAI is a local-first Tauri desktop app for live English lecture capture, English-to-Chinese translation, AI study notes, and course-material Q&A.

## Phase 1

This repository currently contains the architecture, contracts, and runnable application shells. Live audio, Whisper, LLM, export, and RAG adapters are intentionally deferred to later vertical slices.

## Repository Layout

```text
apps/desktop/       Tauri + React + TypeScript + Tailwind client
services/api/       FastAPI service with Clean Architecture boundaries
packages/contracts/ Cross-boundary JSON schema and protocol notes
docs/               Architecture and ADRs
tasks/              Delivery plan and task checklist
```

## Prerequisites

- Node.js 20+
- Python 3.11+
- `uv` 0.4+
- Rust stable and Tauri system dependencies for native builds

`uv` selects an isolated Python interpreter from the project constraint, so the system Python is not modified.

## Quick Start

```bash
cp services/api/.env.example services/api/.env
make install
make dev
```

The API listens on `http://127.0.0.1:8000` and the Vite desktop frontend on `http://127.0.0.1:1420`.

## Verification

```bash
make test-backend
make test-frontend
make check
```

No external AI credentials or network calls are required by the default test suite.

## Engineering Rules

- Keep domain code independent of FastAPI, Tauri, databases, and AI providers.
- Add or update a contract before changing a cross-boundary behavior.
- Use deterministic fakes for tests; provider integration tests are opt-in.
- Never commit `.env` files, API keys, recordings, or generated databases.
- Use conventional commit messages, for example `feat(api): add lecture session contract`.

See [SPEC.md](SPEC.md), [docs/architecture.md](docs/architecture.md), and [tasks/plan.md](tasks/plan.md) for the current design.
