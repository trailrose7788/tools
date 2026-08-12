# ADR-006：可选的外部 AI Provider

## 状态

已接受

## 背景

LectureAI 必须在无网络环境中可用，同时允许未来接入 OpenAI-compatible 服务处理总结和 RAG 问答。

## 决策

通过 `build_ai_service` 选择实现。默认 `ai_provider=mock`。只有配置 `ai_provider=openai` 和 API Key 时才启用 OpenAI-compatible Adapter。Provider 错误统一转换为脱敏异常，凭据不会进入日志或持久化数据。

## 影响

- 现有 Mock 行为和离线测试保持稳定。
- 真实 Provider 可以使用 fake `urlopen` transport 测试。
- Embedding 保持独立的 `Embedder` 端口，目前默认使用确定性的 Mock Adapter。
- 生产发布仍需补充 Provider 指标、重试策略、密钥管理和桌面配置界面。
