# LectureAI 开发路线

## Phase 1：基础建设（已完成）

- [x] Define product scope, assumptions, boundaries, and success criteria.
- [x] Choose modular-monolith + Clean Architecture boundaries.
- [x] Create repository, manifests, environment templates, and documentation.
- [x] Create frontend and backend health-check skeletons.

## Phase 2 前的决策门槛

- Confirm target operating systems and MVP distribution priority.
- Confirm local-only versus opt-in cloud transcription behavior.
- Confirm retention/deletion policy and production OpenAI-compatible endpoint.

## Version 0.1：实时英文语音识别（已完成）

- [x] Define the audio upload/transcription contract and initial tests.
- [x] Implement the Faster Whisper adapter behind a `Transcriber` port.
- [x] Implement microphone PCM capture and independent WAV chunk encoding.
- [x] Add a bounded serial upload queue and recording state machine.
- [x] Render ordered transcript segments and recoverable error states.
- [x] Verify API, frontend, native build, and automated microphone flow.
- [ ] Run a real desktop microphone smoke test on the target OS.

## Version 0.2：中英双语课堂记录（已完成）

- [x] Add an optional translation port and OpenAI-compatible adapter.
- [x] Extend transcription responses with non-breaking Chinese translations.
- [x] Persist completed classroom records in SQLite behind a repository port.
- [x] Render live English and Chinese columns with translation failure recovery.
- [x] Add an explicit save-record action and regression coverage.
- [x] Verify backend, frontend, type checks, and production build.

## Version 0.3：AI 课堂助手（已完成）

- [x] Define Mock AI Service contracts for notes, knowledge points, Markdown, and RAG answers.
- [x] Normalize SQLite classroom, course, document, note, and Q&A schemas.
- [x] Add course knowledge-base ingestion and citation-aware keyword retrieval.
- [x] Add assistant APIs and desktop workflow without changing live transcription.
- [x] Verify default offline tests, type checks, and production build.

## Phase 2：契约与持久化

- Define shared session/transcript/event schemas.
- Add SQLite migrations and repositories behind ports.
- Add API integration tests with a temporary database.

## Phase 1：数据库迁移与课堂历史（已完成）

- [x] Add an idempotent SQLite migration runner and schema version table.
- [x] Normalize classroom sessions and transcript segments while preserving Version 0.2 records.
- [x] Add create, end, list, and search classroom session APIs.
- [x] Add repository and API tests for migration and history behavior.
- [x] Verify existing transcription, translation, AI, and knowledge-base behavior.

## Phase 2：音频与识别可靠性（已完成）

- [x] Add bounded retry behavior for transient transcription failures.
- [x] Preserve serial processing and final error reporting semantics.
- [x] Add retry/backpressure regression tests without changing the API contract.
- [x] Verify existing microphone, transcription, translation, and session behavior.

## Phase 3：翻译可靠性与字幕状态（已完成）

- [x] Add a backward-compatible translation status field.
- [x] Distinguish completed, pending, and failed translation states in the UI.
- [x] Preserve English subtitle availability when translation fails.
- [x] Add API, client, and component regression tests.
- [x] Verify full backend/frontend regression suite.

## Phase 4：Mock AI 学习资料持久化（已完成）

- [x] Add a study-material generation use case with explicit result status.
- [x] Persist summaries, Markdown notes, and knowledge points by classroom session.
- [x] Add retrieve/regenerate API behavior and tests.
- [x] Add desktop actions for generating and viewing persisted materials.
- [x] Verify full regression suite.

## Phase 5：课程资料导入（已完成）

- [x] Add secure PDF/PPT/PPTX upload contracts and document metadata.
- [x] Add parser ports with deterministic Mock parser fixtures.
- [x] Persist parser status, content hash, page/slide metadata, and chunks.
- [x] Add upload, duplicate, invalid-file, and chunking tests.
- [x] Keep raw course files local and outside HTTP response payloads.

## Phase 6：Embedding 与向量检索端口（已完成）

- [x] Define Embedder and VectorStore ports.
- [x] Add deterministic Mock Embedder and in-memory vector store.
- [x] Add embedding version/dimension metadata to indexed chunks.
- [x] Add hybrid retrieval contract with FTS fallback.
- [x] Verify vector retrieval course isolation and deduplication behavior.

## Phase 7：带引用的 RAG 问答（已完成）

- [x] Build course-scoped vector index from persisted knowledge chunks.
- [x] Wire hybrid retrieval into the assistant answer use case.
- [x] Return persisted Q&A messages with source citations.
- [x] Define no-evidence behavior and prompt-injection-safe context boundaries.
- [x] Verify API, persistence, course isolation, and frontend regression behavior.

## Phase 8：导出与学习工作流（已完成）

- [x] Add Markdown export for saved classroom sessions and AI notes.
- [x] Add deterministic PDF export adapter and download endpoint.
- [x] Add export endpoint with stable filenames and format validation.
- [x] Verify export content, file safety, and frontend regression behavior.

## Phase 9：Provider 适配器与发布加固（进行中）

- [x] 在现有 `AIService` 端口后增加显式的 OpenAI-compatible LLM 适配器。
- [x] 增加 Provider 超时、配置和脱敏测试。
- [x] 增加 API request ID、结构化请求日志和脱敏遥测测试。
- [x] 增加打包、权限、性能和隐私发布检查清单。

真实 Embedding Provider 和发布加固仍属于本阶段；应用默认路径继续使用 Mock Adapter。

## 风险与缓解措施

| 风险 | 缓解措施 |
| --- | --- |
| 本地 Whisper 的 CPU/GPU 负载 | 支持可配置模型大小和工作进程，先测量再优化。 |
| Provider 延迟造成音频丢失 | 使用有界队列、序号、可重试任务和已完成片段持久化。 |
| 总结或回答产生幻觉 | 要求字幕/文档引用，并在界面展示证据来源。 |
| 大文档耗尽内存 | 流式解析和分块，并限制上传大小及集合规模。 |
| 原生权限差异 | 将采集封装在 Tauri 能力适配器后，并按操作系统测试。 |

## 已遇到的问题

| 问题 | 处理方式 |
| --- | --- |
| 仓库初始化命令无法在不存在的工作目录启动 | 先创建目录，再初始化 Git。 |
| 最初的长文档补丁包含错误的新增文件格式 | 拆分为多个较小的原子修改。 |
