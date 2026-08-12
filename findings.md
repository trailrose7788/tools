# LectureAI 调研与发现

## 初始决策

- 需求中的技术栈适合本地优先的模块化单体。Tauri 管理原生能力，FastAPI 管理应用流程。
- Clean Architecture 适合本项目，因为 Whisper、OpenAI、向量数据库和 SQLite 都属于可替换的基础设施。
- SQLite 是系统事实来源。向量索引可以从课程 Chunk 和元数据删除后重新构建。
- 第一阶段先证明进程边界和接口契约，不用 Fake 端到端功能掩盖未完成的 AI 行为。

## 待解决约束

- 目标操作系统和分发方式仍需确定。
- OpenAI-compatible Provider 的具体 Endpoint 和模型仍需确定。
- 音频保留、云端处理同意和用户删除要求需要产品决策。

## 本地工具链

- 已安装 Node.js 24 和 npm 11。
- 已安装 uv 0.11，并提供受管理的 Python 3.12 环境。
- 系统 `python3` 指向 Python 3.9，因此项目命令使用 `uv run`。
- 项目开始时未安装 Rust，Phase 1 验证期间已安装最小 stable 工具链。
- Tauri 原生发布前需要继续通过官方脚手架和官方文档核对配置。

## 验证发现

- Tauri 2 使用 `src-tauri` Cargo 项目，以及 Vite 的 `devUrl`/`frontendDist` 配置。
- Rust stable 已安装，`cargo check --offline` 通过。
- npm 依赖审计无漏洞，项目策略禁用生命周期脚本。
- 桌面和 390 x 844 移动视口检查未发现重叠或裁切；后端启动后无控制台错误。

## Version 0.1 决策

- 独立 PCM WAV 音频块比任意 MediaRecorder 切片更可靠，因为每次上传都有完整头部，可以独立解码和重试。
- Version 0.1 使用串行上传，限制本地内存和 Faster Whisper 的 CPU 压力。
- `tiny.en` 是默认 CPU 模型，以降低首次处理延迟；用户可以通过环境配置选择更大的模型。
- Tauri macOS 包需要在 `Info.plist` 中配置 `NSMicrophoneUsageDescription`。

## Version 0.2 决策

- 保持 `POST /transcriptions` 请求字段不变，只增加可选的 `translation` 响应字段。
- 翻译按音频块尽力处理；LLM 失败时保留英文片段并显示可恢复提示。
- 课堂记录在录音停止后由用户明确保存，SQLite 保存结构化片段，不保存原始音频。
- OpenAI-compatible 翻译由配置选择；没有 API Key 时使用确定性的本地开发翻译，保证演示和测试离线可用。

## Version 0.3 决策

- SQLite 将课程、课堂、字幕、课程文档、文档 Chunk、学习笔记、知识点、问答消息和问答引用分开保存，避免把整节课存成不可查询的 JSON。
- AI 行为通过 `AIService` 端口隔离。Version 0.3 提供确定性的 Mock AI Service，不需要 OpenAI 或网络调用。
- RAG 使用 SQLite FTS 和向量检索混合策略，并保留参数化关键词回退路径。
- 用户课程文本有大小限制，以纯文本存储；桌面端不会把 Markdown 解释为 HTML。
