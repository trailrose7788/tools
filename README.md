# LectureAI

LectureAI is a local-first desktop app that helps students follow English lectures with real-time transcription, Chinese-English subtitles, AI study notes, a course knowledge base and RAG-based Q&A. It is built with Tauri, React, TypeScript, FastAPI and Faster Whisper.

## Why I am building it

As an MSc Computer Science student studying in English, I often need to review lectures across languages. LectureAI turns live lecture audio into searchable bilingual notes, so students can revisit concepts, ask questions against course material and export study records.

## Roadmap

- Improve AI note generation and course Q&A quality
- Evaluate LLM providers for summarisation and retrieval
- Add provider integrations behind a clean architecture boundary
- Publish setup guides and demo recordings for student users

---

# LectureAI

LectureAI 是一款本地优先的 Tauri 桌面应用，面向需要听懂英文课程的学生，提供实时录音、英文语音识别、中英文字幕、AI 学习笔记、课程知识库和课程问答功能。

## 默认语言

系统界面、错误提示、README 和项目文档默认使用简体中文。课堂英文原文、课程资料原文以及 API 字段名保持原样，不做界面语言翻译。

## 当前状态

项目已完成实时语音识别、中英文翻译、课堂记录、AI 学习笔记、课程知识库、RAG 问答、导出和中文桌面界面。默认使用本地 Faster Whisper 与 Mock AI Service，不需要外部 AI 密钥即可运行测试。

## 项目结构

```text
apps/desktop/       Tauri + React + TypeScript + Tailwind 桌面端
services/api/       遵循 Clean Architecture 的 FastAPI 后端
packages/contracts/ 前后端接口和协议说明
docs/               架构文档和 ADR
tasks/              开发路线和任务清单
```

## 环境要求

- Node.js 20+
- Python 3.11+
- `uv` 0.4+
- Rust stable and Tauri system dependencies for native builds

`uv` 会根据项目约束使用隔离的 Python 环境，不会修改系统 Python。

## 快速开始

```bash
cp services/api/.env.example services/api/.env
make install
make dev
```

后端地址为 `http://127.0.0.1:8000`，Vite 桌面前端地址为 `http://127.0.0.1:1420`。

打开浏览器访问 `http://127.0.0.1:1420` 即可使用中文界面。

## 验证命令

```bash
make test-backend
make test-frontend
make check
```

默认测试不需要外部 AI 密钥，也不会调用外部 AI 服务。

## 工程规则

- 保持领域代码独立于 FastAPI、Tauri、数据库和 AI Provider。
- 修改跨边界行为前，先新增或更新接口契约。
- 测试使用确定性的 Fake；Provider 集成测试必须显式开启。
- 不要提交 `.env` 文件、API Key、录音文件或生成的数据库。
- 使用 Conventional Commit，例如 `feat(api): add lecture session contract`。

当前设计请参阅 [SPEC.md](SPEC.md)、[docs/architecture.md](docs/architecture.md) 和 [tasks/plan.md](tasks/plan.md)。
