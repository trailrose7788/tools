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
  idle: "Ready",
  requesting: "Requesting microphone",
  recording: "Recording",
  stopping: "Finishing transcript",
} as const;

export function App() {
  const [apiState, setApiState] = useState<ApiState>("checking");
  const { error, recordingState, segments, startRecording, stopRecording, sessionId } =
    useLiveTranscription();
  const [recordTitle, setRecordTitle] = useState("Untitled class");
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
  const [courseTitle, setCourseTitle] = useState("My course");
  const [documentText, setDocumentText] = useState("");
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<AssistantAnswer | null>(null);

  useEffect(() => {
    const controller = new AbortController();

    getHealth(controller.signal)
      .then(() => setApiState("connected"))
      .catch(() => setApiState("offline"));

    return () => controller.abort();
  }, []);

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
        recordTitle.trim() || "Untitled class",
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
      setSaveError(reason instanceof Error ? reason.message : "Classroom record could not be saved.");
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
      setSaveError(reason instanceof Error ? reason.message : "Classroom export could not be downloaded.");
    } finally {
      setExportBusy(null);
    }
  }

  async function loadHistory() {
    setHistoryError(null);
    try {
      setHistory(await listClassroomSessions(historyQuery));
    } catch (reason) {
      setHistoryError(reason instanceof Error ? reason.message : "Classroom history could not be loaded.");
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
      setAssistantError(reason instanceof Error ? reason.message : "Could not generate study materials.");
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
      setAssistantError(reason instanceof Error ? reason.message : "Could not add course material.");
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
      setAssistantError(reason instanceof Error ? reason.message : "Could not answer the question.");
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
            <span>Version 0.3</span>
          </div>
        </div>

        <nav aria-label="Primary navigation">
          <a className="nav-item active" href="#transcript">
            <FileAudio size={17} />
            Live transcript
          </a>
          <a className="nav-item" href="#history">
            <History size={17} />
            Classroom history
          </a>
        </nav>

        <div className="sidebar-status">
          <span>Transcription</span>
          <strong>English</strong>
          <small>Faster Whisper · Local API</small>
        </div>
      </aside>

      <main className="workspace">
        <header className="topbar">
          <div>
            <span className="eyebrow">Classroom workspace</span>
            <h1>Live transcription</h1>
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
              <p>{sessionStatus(recordingState, segments.length)}</p>
            </div>
          </div>

          <div className="recording-actions">
            {recordingState === "recording" ? (
              <button className="stop-command" type="button" onClick={stopRecording}>
                <Square size={16} fill="currentColor" />
                Stop recording
              </button>
            ) : (
              <button
                className="primary-command"
                type="button"
                onClick={startRecording}
                disabled={!canStart}
              >
                {isBusy ? <LoaderCircle className="spin" size={18} /> : <Mic size={18} />}
                {recordingState === "requesting" ? "Opening microphone" : "Start recording"}
              </button>
            )}
          </div>
        </section>

        {apiState === "offline" && (
          <div className="notice error-notice" role="alert">
            <CircleAlert size={18} />
            <span>The local API is offline. Start the backend before recording.</span>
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
              <span className="section-label">English · Timestamped</span>
              <h2 id="transcript-title">Live transcript</h2>
            </div>
            <div className="transcript-stats" aria-label="Transcript statistics">
              <span>{segments.length} segments</span>
              <span>{formatTimestamp(transcriptDuration)}</span>
            </div>
          </div>

          {segments.length > 0 && recordingState === "idle" && (
            <div className="record-save-bar">
              <label htmlFor="record-title">Class title</label>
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
                {saveState === "saving" ? "Saving" : saveState === "saved" ? "Saved" : "Save record"}
              </button>
              {saveState === "saved" && (
                <div className="export-actions" aria-label="Export classroom record">
                  <button type="button" title="Download Markdown" onClick={() => downloadExport("markdown")} disabled={exportBusy !== null}>
                    <Download size={15} />
                    {exportBusy === "markdown" ? "Preparing" : "Markdown"}
                  </button>
                  <button type="button" title="Download PDF" onClick={() => downloadExport("pdf")} disabled={exportBusy !== null}>
                    <Download size={15} />
                    {exportBusy === "pdf" ? "Preparing" : "PDF"}
                  </button>
                </div>
              )}
            </div>
          )}
          {saveError && <div className="notice error-notice" role="alert">{saveError}</div>}

          {segments.length === 0 ? (
            <div className="transcript-empty">
              <FileAudio size={24} />
              <p>No transcript yet.</p>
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
                        ? "Translation unavailable"
                        : segment.translation || "Translating..."}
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
              <span className="section-label">Mock AI Service</span>
              <h2 id="assistant-title">AI classroom assistant</h2>
            </div>
            <button className="assistant-command" type="button" onClick={generateMaterials} disabled={assistantBusy || segments.length === 0}>
              <Sparkles size={16} />
              {assistantBusy ? "Working" : "Generate notes"}
            </button>
          </div>
          {assistantError && <div className="notice error-notice" role="alert">{assistantError}</div>}
          {materials && (
            <div className="assistant-grid">
              <div>
                <h3>Summary</h3>
                <p>{materials.summary}</p>
                <h3>Knowledge points</h3>
                <ul className="knowledge-points">
                  {materials.knowledgePoints.map((point) => <li key={point.title}><strong>{point.title}</strong>{point.explanation}</li>)}
                </ul>
              </div>
              <pre className="markdown-preview">{materials.markdown}</pre>
            </div>
          )}
          <div className="knowledge-tools">
            <div className="tool-block">
              <h3>Course knowledge base</h3>
              <div className="inline-fields">
                <input aria-label="Course ID" value={courseId} onChange={(event) => setCourseId(event.target.value)} placeholder="Course ID" />
                <input aria-label="Course title" value={courseTitle} onChange={(event) => setCourseTitle(event.target.value)} placeholder="Course title" />
              </div>
              <textarea aria-label="Course material" value={documentText} onChange={(event) => setDocumentText(event.target.value)} placeholder="Paste course material" />
              <button className="secondary-command" type="button" onClick={indexCourse} disabled={assistantBusy || !documentText.trim()}>Add material</button>
            </div>
            <div className="tool-block">
              <h3>Ask the course</h3>
              <textarea aria-label="Question" value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Ask a question" />
              <button className="secondary-command" type="button" onClick={askQuestion} disabled={assistantBusy || !question.trim()}>Ask</button>
              {answer && <div className="answer-box"><p>{answer.answer}</p><small>Sources: {answer.sources.map((source) => source.documentTitle).join(", ") || "None"}</small></div>}
            </div>
          </div>
        </section>

        <section id="history" className="history-pane" aria-labelledby="history-title">
          <div className="pane-header">
            <div>
              <span className="section-label">Saved locally</span>
              <h2 id="history-title">Classroom history</h2>
            </div>
            <button className="secondary-command" type="button" onClick={loadHistory}>
              <History size={15} />
              Load history
            </button>
          </div>
          <div className="history-tools">
            <input aria-label="Search classroom history" value={historyQuery} onChange={(event) => setHistoryQuery(event.target.value)} placeholder="Search title or course" />
          </div>
          {historyError && <div className="notice error-notice" role="alert">{historyError}</div>}
          {history.length > 0 ? (
            <ul className="history-list">
              {history.map((item) => (
                <li key={item.sessionId}>
                  <div><strong>{item.title}</strong><span>{item.courseId || "No course"}</span></div>
                  <time dateTime={item.createdAt}>{new Date(item.createdAt).toLocaleString()}</time>
                </li>
              ))}
            </ul>
          ) : <p className="history-empty">No saved classroom records loaded.</p>}
        </section>
      </main>
    </div>
  );
}

function ApiStatus({ state }: { state: ApiState }) {
  const label = state === "connected" ? "Connected" : state === "offline" ? "Offline" : "Checking";
  return (
    <div className={`api-status ${state}`} aria-live="polite">
      {state === "offline" ? <WifiOff size={14} /> : <Wifi size={14} />}
      {label}
    </div>
  );
}

function sessionTitle(state: ReturnType<typeof useLiveTranscription>["recordingState"], count: number) {
  if (state === "recording") return "Recording lecture";
  if (state === "requesting") return "Opening microphone";
  if (state === "stopping") return "Processing final audio";
  return count > 0 ? "Recording complete" : "Ready to record";
}

function sessionStatus(state: ReturnType<typeof useLiveTranscription>["recordingState"], count: number) {
  if (state === "recording") return "Listening for English speech";
  if (state === "requesting") return "Waiting for microphone permission";
  if (state === "stopping") return "Waiting for the final audio chunk";
  return count > 0 ? "Transcript is ready for review" : "Microphone is inactive";
}

function formatTimestamp(milliseconds: number): string {
  const totalSeconds = Math.floor(milliseconds / 1000);
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
}
