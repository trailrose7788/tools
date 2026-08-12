# LectureAI 产品与技术规范

## 默认语言

LectureAI 的系统界面、错误提示和项目文档默认使用简体中文。英文课堂原文、课程资料原文、代码标识和 API 字段保持原样。

## 产品目标

LectureAI 是面向国际学生的本地优先桌面课堂助手。它采集课堂音频，将英文讲话转换为带时间戳的字幕，生成中文翻译，制作学习笔记，并支持基于课程资料的问答。

## Version 0.1：实时英文语音识别

### 范围

- 用户可以在桌面工作台开始和停止麦克风录音。
- 客户端采集单声道 PCM 音频，每四秒生成一个可独立解码的 WAV 音频块。
- 音频块按顺序上传到 `POST /api/v1/transcriptions`，携带 Session ID 和序号。
- Faster Whisper 将每个音频块识别为英文，并返回带时间戳的最终片段。
- 客户端按序追加识别结果到实时字幕区域。
- 音频块只临时存在，识别完成后不保存原始音频。

### 不在范围内

翻译、总结、笔记、RAG、账号、同步、课堂历史和数据库持久化。

## Version 0.2：中英双语课堂记录

- 每个英文字幕片段通过可配置的 Translator 端口生成简体中文翻译。
- 保持原有识别请求兼容，只增加可选的 `translation` 字段。
- 桌面工作台实时并排展示英文和中文。
- 录音停止后，用户可以将双语片段和标题保存到 SQLite，不保存原始音频。
- LLM 翻译采用尽力而为策略；Provider 失败时保留英文字幕，并允许继续保存记录。
- 当前采用按音频块的近实时处理，不承诺 Token 级实时流式翻译。

## Version 0.3：AI 课堂助手

- 自动生成课堂总结。
- 提取核心知识点。
- 生成 Markdown 学习笔记。
- 创建课程知识库并导入课程资料。
- 使用关键词与向量混合检索实现带引用的 RAG 问答。
- 默认使用 Mock AI Service，真实 Provider 必须显式配置。

## 验收标准

- 麦克风权限被拒绝时显示可操作的中文提示，应用不能卡在录音状态。
- 开始和停止录音具备幂等性，并释放媒体轨道和音频上下文。
- 空文件、不支持的文件和超大上传在运行 Whisper 前被拒绝。
- 识别错误不会丢失已完成的字幕片段。
- 默认自动化测试不需要真实麦克风、外部 AI 密钥或已下载的模型。
- 手动验收可以录制英文讲话，并在音频块处理后看到字幕。

## 技术栈

- 桌面壳：Tauri 2.x
- 前端：React 19、TypeScript、Vite、Tailwind CSS
- 后端：Python 3.11+、FastAPI、Pydantic Settings
- 持久化：SQLite
- AI 适配器：Faster Whisper、OpenAI-compatible LLM、OpenAI-compatible Embedding
- 测试：Vitest、React Testing Library、pytest、httpx

## 常用命令

```bash
make install
make dev
make test-backend
make test-frontend
make check
```

## 项目结构

```text
apps/desktop/                 Tauri + React 桌面客户端
  src/                         UI、API 客户端、状态和展示模型
  src-tauri/                   原生桌面壳和系统权限
services/api/                  FastAPI 后端
  app/domain/                  与框架无关的实体和端口
  app/application/             用例和流程编排
  app/adapters/                HTTP、SQLite、AI、音频和向量适配器
  tests/                        后端单元测试和集成测试
packages/contracts/            版本化的跨边界接口契约
docs/                          架构、ADR、API 和运维文档
tasks/                         阶段计划和任务清单
```

## 编码规范

Python 使用类型标注、`snake_case`、尽可能不可变的领域值对象，以及在应用边界进行依赖注入。TypeScript 使用严格模式、`camelCase`、`PascalCase` 组件/类型和明确的 API 响应类型。

## 测试策略

- 使用内存端口测试领域规则、字幕标准化和用例。
- 使用 API 集成测试覆盖请求校验、响应封装和健康检查。
- 使用前端组件测试覆盖录音状态、字幕展示和错误状态。
- Tauri 端到端测试只覆盖关键的原生权限和导出流程。
- 默认测试不依赖外部 AI Provider，统一使用确定性 Fake。

## 安全边界

- 始终校验外部输入，保持领域代码与框架解耦，使用类型化契约，并在提交前运行 `make check`。
- 数据库迁移、付费外部服务、原生权限、CI 和破坏性 API 变更需要先记录决策。
- 禁止提交 API Key；未经用户明确操作不得发送麦克风音频；不得绕过失败测试；领域代码不得直接依赖 FastAPI、ORM 或 Provider SDK。

## 成功标准

- 新 checkout 可以按文档安装依赖并启动前后端。
- `GET /api/v1/health` 返回类型化响应，前端可以展示后端连接状态。
- 每个核心能力都有清晰、可测试的边界。
- 默认测试和静态检查无需外部网络或 AI 凭据即可通过。
- 每个阶段的决策和延期风险都记录在架构和计划文档中。

## 待决问题

- 首个正式版本需要支持哪些操作系统？
- 是否支持可选的云端语音识别？
- MVP 是否保持单用户本地模式？
- 生产环境使用哪个 OpenAI-compatible Endpoint 和模型？
- 录音及派生字幕需要提供哪些保留和删除控制？
