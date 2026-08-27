import { Component, type ErrorInfo, type ReactNode } from "react";

export class ErrorBoundary extends Component<{ children: ReactNode }, { error: Error | null }> {
  state = { error: null as Error | null };

  static getDerivedStateFromError(error: Error) {
    return { error };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("LectureAI renderer error", error, info.componentStack);
  }

  render() {
    if (this.state.error) {
      return <main style={{ padding: 32, fontFamily: "system-ui" }}><h1>应用遇到问题</h1><p>录音组件发生异常，请刷新页面后重试。</p><details open><summary>错误详情</summary><pre style={{ whiteSpace: "pre-wrap" }}>{this.state.error.message}\n\n{this.state.error.stack}</pre></details><button type="button" onClick={() => window.location.reload()}>刷新应用</button></main>;
    }
    return this.props.children;
  }
}
