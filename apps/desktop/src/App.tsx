import {
  BookOpen,
  CircleAlert,
  FileAudio,
  LoaderCircle,
  Mic,
  Radio,
  Download,
  History,
  Save,
  Sparkles,
  Square,
  Wifi,
  WifiOff,
} from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import { getHealth } from "./api/health";
import {
  addCourseDocument,
  askAssistant,
  createCourse,
  generateStudyMaterials,
  listClassroomSessions,
  type ClassroomSession,
  type AssistantAnswer,
  type StudyMaterials,
} from "./api/assistant";
import { exportClassroomRecord, saveClassroomRecord } from "./api/transcription";
import { useLiveTranscription } from "./audio/useLiveTranscription";

type ApiState = "checking" | "connected" | "offline";

const recordingLabels = {
  idle: "准备就绪",
  requesting: "请求麦克风权限",
  recording: "正在录音",
  stopping: "正在完成识别",
} as const;

export function App() {
  const [apiState, setApiState] = useState<ApiState>("checking");
  const [microphones, setMicrophones] = useState<MediaDeviceInfo[]>([]);
  const [selectedMicrophone, setSelectedMicrophone] = useState("");
  const { error, recordingState, segments, startRecording, stopRecording, sessionId, elapsedMs, hasAudioInput, audioLevel } =
    useLiveTranscription(selectedMicrophone || undefined);
  const [recordTitle, setRecordTitle] = useState("未命名课程");
  const [saveState, setSaveState] = useState<"idle" | "saving" | "saved">("idle");
  const [saveError, setSaveError] = useState<string | null>(null);
  const [exportBusy, setExportBusy] = useState<"markdown" | "pdf" | null>(null);
  const [historyQuery, setHistoryQuery] = useState("");
  const [history, setHistory] = useState<ClassroomSession[]>([]);
  const [historyError, setHistoryError] = useState<string | null>(null);
  const [materials, setMaterials] = useState<StudyMaterials | null>(null);
  const [assistantBusy, setAssistantBusy] = useState(false);
  const [assistantError, setAssistantError] = useState<string | null>(null);
  const [courseId, setCourseId] = useState("default-course");
  const [courseTitle, setCourseTitle] = useState("我的课程");
  const [documentText, setDocumentText] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<AssistantAnswer | null>(null);

  useEffect(() => {
    const controller = new AbortController();

    getHealth(controller.signal)
      .then(() => setApiState("connected"))
      .catch(() => setApiState("offline"));

    const timer = window.setInterval(() => {
      getHealth().then(() => setApiState("connected")).catch(() => setApiState("offline"));
    }, 15_000);

    return () => { controller.abort(); window.clearInterval(timer); };
  }, []);

  useEffect(() => {
    let cancelled = false;
    const refreshMicrophones = async () => {
      if (!navigator.mediaDevices?.enumerateDevices) return;
      try {
        const devices = (await navigator.mediaDevices.enumerateDevices()).filter(
          (device) => device.kind === "audioinput",
        );
        if (cancelled) return;
        setMicrophones(devices);
        setSelectedMicrophone((current) =>
          current && devices.some((device) => device.deviceId === current) ? current : "",
        );
      } catch {
        // Device enumeration can be unavailable until microphone permission is granted.
      }
    };

    void refreshMicrophones();
    navigator.mediaDevices?.addEventListener?.("devicechange", refreshMicrophones);
    return () => {
      cancelled = true;
      navigator.mediaDevices?.removeEventListener?.("devicechange", refreshMicrophones);
    };
  }, [recordingState]);

  const transcriptDuration = useMemo(
    () => Math.max(0, ...segments.map((segment) => segment.endMs)),
    [segments],
  );
  const isBusy = recordingState === "requesting" || recordingState === "stopping";
  const canStart = apiState === "connected" && recordingState === "idle";

  async function saveRecord() {
    if (!sessionId || segments.length === 0) return;
    setSaveState("saving");
    setSaveError(null);
    try {
      await saveClassroomRecord(
        sessionId,
        recordTitle.trim() || "未命名课程",
        segments.map((segment) => ({
          startMs: segment.startMs,
          endMs: segment.endMs,
          english: segment.text,
          chinese: segment.translation ?? null,
        })),
        courseId,
      );
      setSaveState("saved");
    } catch (reason) {
      setSaveState("idle");
      setSaveError(reason instanceof Error ? reason.message : "课堂记录保存失败。");
    }
  }

  async function downloadExport(format: "markdown" | "pdf") {
    if (!sessionId) return;
    setExportBusy(format);
    setSaveError(null);
    try {
      const blob = await exportClassroomRecord(sessionId, format);
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `lecture-${sessionId}.${format === "markdown" ? "md" : "pdf"}`;
      link.click();
      URL.revokeObjectURL(url);
    } catch (reason) {
      setSaveError(reason instanceof Error ? reason.message : "课堂记录导出失败。");
    } finally {
      setExportBusy(null);
    }
  }

  async function loadHistory() {
    setHistoryError(null);
    try {
      setHistory(await listClassroomSessions(historyQuery));
    } catch (reason) {
      setHistoryError(reason instanceof Error ? reason.message : "课堂历史加载失败。");
    }
  }

  async function generateMaterials() {
    if (segments.length === 0) return;
    setAssistantBusy(true);
    setAssistantError(null);
    try {
      setMaterials(
        await generateStudyMaterials(
          sessionId ?? "adhoc",
          segments.map((segment) => segment.text).join(" "),
        ),
      );
    } catch (reason) {
      setAssistantError(reason instanceof Error ? reason.message : "学习资料生成失败。");
    } finally {
      setAssistantBusy(false);
    }
  }

  async function indexCourse() {
    if (!documentText.trim()) return;
    setAssistantBusy(true);
    setAssistantError(null);
    try {
      await createCourse(courseId, courseTitle);
      await addCourseDocument(courseId, `${courseId}-document`, courseTitle, documentText);
      setDocumentText("");
    } catch (reason) {
      setAssistantError(reason instanceof Error ? reason.message : "课程资料添加失败。");
    } finally {
      setAssistantBusy(false);
    }
  }

  async function askQuestion() {
    if (!question.trim()) return;
    setAssistantBusy(true);
    setAssistantError(null);
    try {
      setAnswer(await askAssistant(question, courseId));
    } catch (reason) {
      setAssistantError(reason instanceof Error ? reason.message : "问题回答失败。");
    } finally {
      setAssistantBusy(false);
    }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark" aria-hidden="true">
            <BookOpen size={18} />
          </div>
          <div>
            <strong>LectureAI</strong>
            <span>LOCAL STUDIO</span>
          </div>
        </div>

        <nav aria-label="主导航">
          <a className="nav-item active" href="#transcript">
            <FileAudio size={17} />
            实时字幕
          </a>
          <a className="nav-item" href="#history">
            <History size={17} />
            课堂历史
          </a>
        </nav>

        <div className="sidebar-status">
          <span>语音识别</span>
          <strong>英文</strong>
          <small>Faster Whisper · 本地服务</small>
        </div>
      </aside>

      <main className="workspace">
        <header className="topbar">
          <div>
            <span className="eyebrow">Lecture workspace</span>
            <h1>实时翻译工作台</h1>
          </div>
          <ApiStatus state={apiState} />
        </header>

        <section className={`recorder-band ${recordingState}`} aria-labelledby="recorder-title">
          <div className="recorder-status">
            <div className="recording-indicator" aria-hidden="true">
              {isBusy ? <LoaderCircle size={24} /> : <Radio size={24} />}
            </div>
            <div>
              <span className="section-label">{recordingLabels[recordingState]}</span>
              <h2 id="recorder-title">{sessionTitle(recordingState, segments.length)}</h2>
              <p>{recordingState === "recording" ? `${sessionStatus(recordingState, segments.length)} · ${formatTimestamp(elapsedMs)}${hasAudioInput ? " · 已收到音频" : " · 等待音频输入"}` : sessionStatus(recordingState, segments.length)}</p>
            </div>
          </div>

          <div className="recording-actions">
            <div className="input-device-control">
              <label htmlFor="microphone-device">
                <Mic size={14} />
                输入设备
              </label>
              <select
                id="microphone-device"
                value={selectedMicrophone}
                onChange={(event) => setSelectedMicrophone(event.target.value)}
                disabled={recordingState !== "idle"}
              >
                <option value="">系统默认麦克风</option>
                {microphones.map((microphone, index) => (
                  <option key={microphone.deviceId} value={microphone.deviceId}>
                    {microphone.label || `麦克风 ${index + 1}`}
                  </option>
                ))}
              </select>
              <div className="audio-level-row">
                <span>输入电平</span>
                <div
                  className="audio-level-meter"
                  role="meter"
                  aria-label="麦克风输入电平"
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-valuenow={Math.round(audioLevel * 100)}
                >
                  <i style={{ width: `${Math.round(audioLevel * 100)}%` }} />
                </div>
                <strong>{Math.round(audioLevel * 100)}%</strong>
              </div>
            </div>
            {recordingState === "recording" ? (
              <button className="stop-command" type="button" onClick={stopRecording}>
                <Square size={16} fill="currentColor" />
                停止录音
              </button>
            ) : (
              <button
                className="primary-command"
                type="button"
                onClick={startRecording}
                disabled={!canStart}
              >
                {isBusy ? <LoaderCircle className="spin" size={18} /> : <Mic size={18} />}
                {recordingState === "requesting" ? "正在打开麦克风" : "开始录音"}
              </button>
            )}
          </div>
        </section>

        {apiState === "offline" && (
          <div className="notice error-notice" role="alert">
            <CircleAlert size={18} />
            <span>本地服务未连接，请先启动后端服务。</span>
          </div>
        )}
        {error && (
          <div className="notice error-notice" role="alert">
            <CircleAlert size={18} />
            <span>{error}</span>
          </div>
        )}

        <section id="transcript" className="transcript-pane" aria-labelledby="transcript-title">
          <div className="pane-header">
            <div>
              <span className="section-label">英文 · 带时间戳</span>
              <h2 id="transcript-title">实时字幕</h2>
            </div>
            <div className="transcript-stats" aria-label="字幕统计">
              <span>{segments.length} 段</span>
              <span>{formatTimestamp(transcriptDuration)}</span>
            </div>
          </div>

          {segments.length > 0 && recordingState === "idle" && (
            <div className="record-save-bar">
              <label htmlFor="record-title">课程名称</label>
              <input
                id="record-title"
                value={recordTitle}
                onChange={(event) => {
                  setRecordTitle(event.target.value);
                  setSaveState("idle");
                }}
                maxLength={200}
              />
              <button className="save-command" type="button" onClick={saveRecord} disabled={saveState === "saving"}>
                <Save size={16} />
                {saveState === "saving" ? "保存中" : saveState === "saved" ? "已保存" : "保存记录"}
              </button>
              {saveState === "saved" && (
                <div className="export-actions" aria-label="导出课堂记录">
                  <button type="button" title="下载 Markdown" onClick={() => downloadExport("markdown")} disabled={exportBusy !== null}>
                    <Download size={15} />
                    {exportBusy === "markdown" ? "准备中" : "Markdown"}
                  </button>
                  <button type="button" title="下载 PDF" onClick={() => downloadExport("pdf")} disabled={exportBusy !== null}>
                    <Download size={15} />
                    {exportBusy === "pdf" ? "准备中" : "PDF"}
                  </button>
                </div>
              )}
            </div>
          )}
          {saveError && <div className="notice error-notice" role="alert">{saveError}</div>}

          {segments.length === 0 ? (
            <div className="transcript-empty">
              <FileAudio size={24} />
              <p>暂无字幕。</p>
            </div>
          ) : (
            <ol className="transcript-list" aria-live="polite">
              {segments.map((segment) => (
                <li key={`${segment.chunkSequence}-${segment.segmentIndex}`}>
                  <time dateTime={`PT${segment.startMs / 1000}S`}>
                    {formatTimestamp(segment.startMs)}
                  </time>
                  <div className="bilingual-copy">
                    <p>{segment.text}</p>
                    <p className={`translation-copy ${segment.translationStatus ?? "pending"}`}>
                      {segment.translationStatus === "failed"
                        ? "翻译暂不可用"
                        : segment.translation || "翻译中..."}
                    </p>
                  </div>
                </li>
              ))}
            </ol>
          )}
        </section>

        <section className="assistant-pane" aria-labelledby="assistant-title">
          <div className="pane-header">
            <div>
              <span className="section-label">Mock AI 服务</span>
              <h2 id="assistant-title">AI 课堂助手</h2>
            </div>
            <button className="assistant-command" type="button" onClick={generateMaterials} disabled={assistantBusy || segments.length === 0}>
              <Sparkles size={16} />
              {assistantBusy ? "处理中" : "生成学习笔记"}
            </button>
          </div>
          {assistantError && <div className="notice error-notice" role="alert">{assistantError}</div>}
          {materials && (
            <div className="assistant-grid">
              <div>
                <h3>课堂总结</h3>
                <p>{materials.summary}</p>
                <h3>知识点</h3>
                <ul className="knowledge-points">
                  {materials.knowledgePoints.map((point) => <li key={point.title}><strong>{point.title}</strong>{point.explanation}</li>)}
                </ul>
              </div>
              <pre className="markdown-preview">{materials.markdown}</pre>
            </div>
          )}
          <div className="knowledge-tools">
            <div className="tool-block">
              <h3>课程知识库</h3>
              <div className="inline-fields">
                <input aria-label="课程 ID" value={courseId} onChange={(event) => setCourseId(event.target.value)} placeholder="课程 ID" />
                <input aria-label="课程名称" value={courseTitle} onChange={(event) => setCourseTitle(event.target.value)} placeholder="课程名称" />
              </div>
              <textarea aria-label="课程资料" value={documentText} onChange={(event) => setDocumentText(event.target.value)} placeholder="粘贴课程资料" />
              <button className="secondary-command" type="button" onClick={indexCourse} disabled={assistantBusy || !documentText.trim()}>添加资料</button>
            </div>
            <div className="tool-block">
              <h3>课程问答</h3>
              <textarea aria-label="问题" value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="输入你的问题" />
              <button className="secondary-command" type="button" onClick={askQuestion} disabled={assistantBusy || !question.trim()}>提问</button>
              {answer && <div className="answer-box"><p>{answer.answer}</p><small>来源：{answer.sources.map((source) => source.documentTitle).join(", ") || "无"}</small></div>}
            </div>
          </div>
        </section>

        <section id="history" className="history-pane" aria-labelledby="history-title">
          <div className="pane-header">
            <div>
              <span className="section-label">本地保存</span>
              <h2 id="history-title">课堂历史</h2>
            </div>
            <button className="secondary-command" type="button" onClick={loadHistory}>
              <History size={15} />
              加载历史
            </button>
          </div>
          <div className="history-tools">
            <input aria-label="搜索课堂历史" value={historyQuery} onChange={(event) => setHistoryQuery(event.target.value)} placeholder="搜索课程名称或课程 ID" />
          </div>
          {historyError && <div className="notice error-notice" role="alert">{historyError}</div>}
          {history.length > 0 ? (
            <ul className="history-list">
              {history.map((item) => (
                <li key={item.sessionId}>
                  <div><strong>{item.title}</strong><span>{item.courseId || "未关联课程"}</span></div>
                  <time dateTime={item.createdAt}>{new Date(item.createdAt).toLocaleString()}</time>
                </li>
              ))}
            </ul>
          ) : <p className="history-empty">暂无已加载的课堂记录。</p>}
        </section>
      </main>
    </div>
  );
}

function ApiStatus({ state }: { state: ApiState }) {
  const label = state === "connected" ? "已连接" : state === "offline" ? "未连接" : "检查中";
  return (
    <div className={`api-status ${state}`} aria-live="polite">
      {state === "offline" ? <WifiOff size={14} /> : <Wifi size={14} />}
      {label}
    </div>
  );
}

function sessionTitle(state: ReturnType<typeof useLiveTranscription>["recordingState"], count: number) {
  if (state === "recording") return "正在录制课堂";
  if (state === "requesting") return "正在打开麦克风";
  if (state === "stopping") return "正在处理最后一段音频";
  return count > 0 ? "录音完成" : "准备开始录音";
}

function sessionStatus(state: ReturnType<typeof useLiveTranscription>["recordingState"], count: number) {
  if (state === "recording") return "正在监听英文讲话";
  if (state === "requesting") return "等待麦克风权限";
  if (state === "stopping") return "等待最后一段音频完成识别";
  return count > 0 ? "字幕已生成，可以复核" : "麦克风未启动";
}

function formatTimestamp(milliseconds: number): string {
  const totalSeconds = Math.floor(milliseconds / 1000);
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
}
