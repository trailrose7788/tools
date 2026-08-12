import {
  BookOpen,
  ChevronRight,
  FileText,
  Library,
  Mic,
  MoreHorizontal,
  Search,
  Settings,
  Sparkles,
  Upload,
} from "lucide-react";
import { useEffect, useState } from "react";

import { getHealth } from "./api/health";

type ApiState = "checking" | "connected" | "offline";

const courses = [
  { code: "CS 601", name: "Distributed Systems", count: 8 },
  { code: "ECON 410", name: "Behavioral Economics", count: 5 },
  { code: "BIO 230", name: "Molecular Biology", count: 11 },
];

const pipeline = [
  ["Capture", "Microphone and audio chunking"],
  ["Transcript", "Timestamped English speech"],
  ["Translate", "Aligned Chinese translation"],
  ["Study", "Summary and knowledge review"],
];

export function App() {
  const [apiState, setApiState] = useState<ApiState>("checking");

  useEffect(() => {
    const controller = new AbortController();

    getHealth(controller.signal)
      .then(() => setApiState("connected"))
      .catch(() => setApiState("offline"));

    return () => controller.abort();
  }, []);

  const apiLabel =
    apiState === "connected" ? "Connected" : apiState === "offline" ? "Offline" : "Checking";

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark" aria-hidden="true">
            <BookOpen size={18} />
          </div>
          <div>
            <strong>LectureAI</strong>
            <span>Study workspace</span>
          </div>
        </div>

        <button className="new-lecture" type="button" disabled title="Audio capture arrives in Phase 3">
          <Mic size={17} />
          New lecture
        </button>

        <nav aria-label="Primary navigation">
          <a className="nav-item active" href="#workspace">
            <Sparkles size={17} />
            Live workspace
          </a>
          <a className="nav-item" href="#library">
            <Library size={17} />
            Knowledge base
          </a>
          <a className="nav-item" href="#materials">
            <FileText size={17} />
            Course materials
          </a>
        </nav>

        <div className="course-header">
          <span>Courses</span>
          <button className="icon-button" type="button" aria-label="Search courses" title="Search courses">
            <Search size={15} />
          </button>
        </div>
        <div className="course-list">
          {courses.map((course) => (
            <button className="course-row" type="button" key={course.code}>
              <span className="course-code">{course.code}</span>
              <span>
                <strong>{course.name}</strong>
                <small>{course.count} lectures</small>
              </span>
              <ChevronRight size={15} />
            </button>
          ))}
        </div>

        <div className="sidebar-footer">
          <button className="nav-item" type="button">
            <Settings size={17} />
            Settings
          </button>
        </div>
      </aside>

      <main id="workspace" className="workspace">
        <header className="topbar">
          <div>
            <span className="eyebrow">Live classroom</span>
            <h1>Lecture workspace</h1>
          </div>
          <div className="topbar-actions">
            <div className={`api-status ${apiState}`} aria-live="polite">
              <span aria-hidden="true" />
              {apiLabel}
            </div>
            <button className="icon-button" type="button" aria-label="More actions" title="More actions">
              <MoreHorizontal size={19} />
            </button>
          </div>
        </header>

        <section className="empty-session" aria-labelledby="empty-title">
          <div className="session-copy">
            <span className="section-label">Ready for class</span>
            <h2 id="empty-title">No active lecture</h2>
            <p>Select a course and begin a recording to build a timestamped bilingual transcript.</p>
            <div className="session-actions">
              <button className="primary-command" type="button" disabled title="Audio capture arrives in Phase 3">
                <Mic size={18} />
                Start recording
              </button>
              <button className="secondary-command" type="button" disabled title="Document ingestion arrives in Phase 6">
                <Upload size={18} />
                Add material
              </button>
            </div>
          </div>

          <div className="pipeline" aria-label="Lecture processing pipeline">
            {pipeline.map(([name, description], index) => (
              <div className="pipeline-step" key={name}>
                <span>{index + 1}</span>
                <div>
                  <strong>{name}</strong>
                  <small>{description}</small>
                </div>
              </div>
            ))}
          </div>
        </section>

        <section className="content-grid">
          <div className="transcript-pane">
            <div className="pane-header">
              <div>
                <span className="section-label">Source and translation</span>
                <h2>Live transcript</h2>
              </div>
              <span className="language-pair">EN / ZH</span>
            </div>
            <div className="transcript-placeholder">
              <div className="timeline" />
              <p>Transcript segments will appear here with timestamps and aligned translations.</p>
            </div>
          </div>

          <aside className="notes-pane">
            <div className="pane-header">
              <div>
                <span className="section-label">Generated after class</span>
                <h2>AI study notes</h2>
              </div>
              <Sparkles size={18} />
            </div>
            <div className="note-sections">
              {[
                "Course summary",
                "Core knowledge points",
                "Terminology",
                "Possible exam focus",
              ].map((title) => (
                <div className="note-row" key={title}>
                  <span />
                  <p>{title}</p>
                </div>
              ))}
            </div>
          </aside>
        </section>
      </main>
    </div>
  );
}
