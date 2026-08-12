# LectureAI 开发进度

## 2026-08-12

- 创建 `/Users/dominic/LectureAI` 并初始化 `main` Git 仓库。
- 增加 Phase 1 规范、架构文档、开发路线、任务清单和发现记录。
- 增加 README、忽略规则、Make 命令、环境模板和健康检查契约。
- 增加 FastAPI Clean Architecture 骨架及 `/api/v1/health` 契约测试。
- 记录本地优先模块化单体架构决策 ADR-001。
- 初次后端测试因依赖未安装而未能收集，随后已完成依赖安装。
- 增加 React/Tailwind 工作台和最小 Tauri 2 原生壳。
- 锁定 Python 和 npm 依赖，npm 安装和审计未发现漏洞。
- 验证通过：后端测试、Ruff、前端测试、TypeScript 和 Vite 生产构建。
- 完成 Rust stable 安装，并通过离线 `cargo check`。
- 增加可复现桌面图标，并使用 Playwright 验证桌面和移动布局。
- 修复打包 Tauri CORS 和运行时健康响应问题。
- 审查暂存差异和凭据模式，未发现问题。
- 创建初始 Conventional Commit：`eced939 chore: initialize LectureAI foundation`。
- Phase 1 基础建设完成，产品决策记录在 `SPEC.md` 中。

## Version 0.1 - 2026-08-12

- 在 `feature/v0.1-live-transcription` 分支开始麦克风到 Faster Whisper 的纵向切片。
- 范围限定为英文识别、四秒 WAV 音频块，不包含持久化、翻译和总结。
- 增加识别领域端口、时间偏移用例、multipart API 契约和 Fake Provider 测试。
- 测试收集发现需要 `python-multipart`，已显式加入依赖。
- 增加延迟加载 Faster Whisper 配置，默认使用 `tiny.en`、CPU 和 int8，并增加 Provider 隔离测试。
- 完成 Version 0.1 实时识别：单声道 AudioWorklet、独立 PCM WAV、串行有界上传、按序字幕、权限/错误恢复和临时服务端音频处理。
- 增加上传进行中队列排空和尾部音频刷新的回归测试。
- 验证通过：后端 9 个测试、前端 17 个测试、Ruff、TypeScript 和 Vite 生产构建。
- 真实设备麦克风测试仍需在目标系统执行；自动化环境已覆盖权限拒绝、资源清理、WAV 分块、队列和识别错误恢复。

## Version 0.2 - 2026-08-12

- 在 Version 0.1 工作树上开始双语字幕和课堂记录持久化。
- 采用增量识别响应字段、尽力翻译、显式保存和不保留原始音频的 SQLite JSON 持久化。
- 增加 Version 0.2 翻译端口/适配器、双语实时字幕、SQLite 课堂记录 API 和保存操作。
- 验证通过：后端 12 个测试、Ruff、前端 18 个测试、TypeScript 和 Vite 生产构建。
- 受限沙盒无法绑定 1420/8000 端口（`EPERM`），未发现应用本身错误。

## Version 0.3 - 2026-08-12

- 开始 AI 课堂助手，并确定标准化 SQLite 设计和 Mock AI Service 边界。
- 增加总结、知识点、Markdown 笔记、课程索引和带引用 RAG 问答 API。
- 增加课堂、Session、字幕、课程、文档、Chunk、AI 笔记、知识点、问答消息和引用表，同时保留 Version 0.2 JSON 兼容表。
- Phase 1：完成幂等 SQLite 迁移、课堂历史和 Session API；后端 20 个测试通过。
- Phase 2：完成有界识别重试，保持串行队列和永久失败报告；后端 20 个测试通过。
- Phase 3：完成 pending/completed/failed 翻译状态；后端 21 个测试通过。
- Phase 4：按课堂 Session 持久化 Mock 总结、Markdown 和知识点；后端 23 个测试通过。
- Phase 5：完成 PDF/PPT/PPTX 限制、Mock 解析、内容哈希、分块和知识库索引；后端 26 个测试通过。
- Phase 6：完成 Embedder、VectorStore、确定性 Mock、内存余弦检索、Embedding 元数据和课程隔离；后端 29 个测试通过。
- Phase 7：完成课程范围混合检索、Mock RAG、问答引用持久化和无证据行为；后端 30 个测试通过。
- Phase 8：完成 Markdown/PDF 导出适配器和课堂记录下载接口；后端 33 个测试通过。PDF 视觉渲染仍需在有 reportlab 和 Poppler 的环境验证。
- Phase 9：增加显式启用的 OpenAI-compatible AIService Provider，并保持默认 Mock；后端 36 个测试通过。
- Phase 9 可观测性：增加 request ID 和脱敏结构化 HTTP 日志；后端 37 个测试通过。
- Phase 9 完成：增加 OpenAI-compatible Embedding、Provider 配置、桌面历史/导出流程和发布隐私性能清单；后端 40 个测试通过。
