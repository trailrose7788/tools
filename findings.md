# LectureAI Findings

## Initial Decisions

- The requested stack is compatible with a local-first modular monolith. Tauri owns native capabilities; FastAPI owns application orchestration.
- Clean Architecture is appropriate because Whisper, OpenAI, ChromaDB, and SQLite are replaceable infrastructure concerns.
- SQLite remains the system of record. ChromaDB can be deleted and rebuilt from document chunks and metadata.
- Phase 1 should prove the process boundaries and contracts, not hide unfinished AI behavior behind fake end-to-end features.

## Constraints to Resolve

- Target OS and distribution method are not yet specified.
- The exact provider/model endpoint for OpenAI-compatible calls is not yet specified.
- Audio retention, cloud processing consent, and user deletion requirements need product decisions.

## Local Toolchain

- Node.js 24 and npm 11 are installed.
- `uv` 0.11 is installed and has a managed Python 3.12 interpreter available.
- The system `python3` points to Python 3.9, so project commands must use `uv run`.
- Rust was not installed at project start; a minimal stable toolchain was added during Phase 1 verification.
- Context7 returned no Tauri result in the first lookup attempt, so configuration must be verified through a second lookup or official scaffold output before native release work.

## Verification Findings

- The current Tauri 2 documentation confirms the `src-tauri` Cargo project and Vite `devUrl`/`frontendDist` structure used here.
- Rust stable 1.97.1 was installed with the minimal rustup profile; `cargo check --offline` passes.
- The npm dependency audit reports zero vulnerabilities; lifecycle scripts are disabled by project policy.
- Browser checks at desktop and 390 x 844 viewports show no overlap or clipping, a connected API state, and zero console errors after the backend is running.
