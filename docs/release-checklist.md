# LectureAI Release Checklist

## Runtime

- Run `make check` on the target machine.
- Run `npm run tauri build` from `apps/desktop` after installing the platform toolchain.
- Confirm the API binds only to `127.0.0.1` for the desktop distribution.
- Confirm the SQLite database directory is writable and excluded from backups if recordings are sensitive.

## Permissions and privacy

- Confirm macOS microphone consent text describes local lecture transcription.
- Keep microphone capture stopped until the user presses Start recording.
- Do not persist raw audio; inspect the database and temporary directory after a recording.
- Keep `LECTUREAI_AI_PROVIDER=mock` and `LECTUREAI_EMBEDDING_PROVIDER=mock` unless cloud processing is explicitly enabled.
- Never commit `.env`, API keys, classroom recordings, or generated databases.
- When cloud AI is enabled, document provider retention and obtain user consent before recording.

## Provider and performance

- Set explicit provider timeouts and verify failures retain English subtitles.
- Measure Faster Whisper CPU/GPU load with the selected model on the target OS.
- Check bounded transcription queue behavior under slow API responses.
- Check document upload limits and SQLite database growth after a long course.
- Verify request logs contain request IDs but no audio, transcript, question, token, or API key.

## Manual acceptance

- Record a real microphone session and confirm partial-tail flushing.
- Confirm bilingual subtitles update while recording.
- Save a record, reload history, and export both Markdown and PDF.
- Index a course document and verify RAG citations never cross course boundaries.
- Test microphone denial, API offline, provider timeout, and invalid document states.
