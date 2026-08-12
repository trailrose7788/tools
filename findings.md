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

## Version 0.1 Decisions

- Independent PCM WAV chunks are more robust than arbitrary MediaRecorder slices because each upload has a complete header and can be decoded/retried alone.
- Version 0.1 uses serial chunk uploads to bound memory and CPU pressure while Faster Whisper runs locally.
- `tiny.en` is the default CPU model for first-run latency; users can select a larger model through environment configuration.
- Tauri macOS bundles require `NSMicrophoneUsageDescription` in `Info.plist`; the WebView then uses standard `getUserMedia`.

## Version 0.2 Decisions

- Keep `POST /transcriptions` request fields unchanged and add `translation` as an optional response field.
- Translation is best-effort per audio chunk: an LLM failure preserves the English segment and exposes a recoverable UI message.
- Classroom records are saved explicitly after recording stops; SQLite stores the structured segment JSON and does not retain raw audio.
- The OpenAI-compatible adapter is selected by configuration, while the default no-key setup uses a deterministic development translator so the local app remains demonstrable and tests stay offline.

## Version 0.3 Decisions

- The normalized SQLite model separates courses, classroom sessions, transcript segments, knowledge documents, document chunks, generated notes, knowledge points, QA messages, and QA citations. This avoids storing an entire classroom as opaque JSON and supports future retrieval, updates, and citations.
- AI behavior is behind an `AIService` port. Version 0.3 ships a deterministic Mock AI Service; no OpenAI dependency or network call is required.
- RAG retrieval starts with SQLite FTS5 when available, with a parameterized keyword fallback. A future embedding adapter can replace retrieval without changing the QA contract.
- User-provided course text is bounded and stored as plain text; rendered Markdown is generated from validated internal data and is not interpreted as HTML in the desktop client.
