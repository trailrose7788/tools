const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000/api/v1";

export interface KnowledgePoint {
  title: string;
  explanation: string;
}

export interface StudyMaterials {
  summary: string;
  knowledgePoints: KnowledgePoint[];
  markdown: string;
}

export interface AssistantSource {
  chunkId: string;
  documentTitle: string;
  content?: string;
}

export interface AssistantAnswer {
  answer: string;
  sources: AssistantSource[];
}

export interface ClassroomSession {
  sessionId: string;
  courseId: string | null;
  title: string;
  createdAt: string;
  endedAt: string | null;
  status: "active" | "ended";
}

export async function generateStudyMaterials(
  sessionId: string,
  transcript: string,
): Promise<StudyMaterials> {
  const response = await postJson("/assistant/materials", { sessionId, transcript });
  return response as StudyMaterials;
}

export async function createCourse(courseId: string, title: string): Promise<void> {
  await postJson("/knowledge/courses", { courseId, title });
}

export async function addCourseDocument(
  courseId: string,
  documentId: string,
  title: string,
  content: string,
): Promise<void> {
  await postJson("/knowledge/documents", { courseId, documentId, title, content });
}

export async function askAssistant(question: string, courseId?: string): Promise<AssistantAnswer> {
  const response = await postJson("/assistant/ask", { question, courseId });
  return response as AssistantAnswer;
}

export async function listClassroomSessions(query?: string): Promise<ClassroomSession[]> {
  const suffix = query ? `?query=${encodeURIComponent(query)}` : "";
  const response = await fetch(`${API_BASE_URL}/sessions${suffix}`);
  const payload = await response.json().catch(() => null);
  if (!response.ok || !isRecord(payload) || !Array.isArray(payload.items)) {
    throw new Error("Classroom history could not be loaded.");
  }
  return payload.items as ClassroomSession[];
}

async function postJson(path: string, body: unknown): Promise<unknown> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const payload: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const message = isRecord(payload) && isRecord(payload.error) && typeof payload.error.message === "string"
      ? payload.error.message
      : "AI assistant request failed.";
    throw new Error(message);
  }
  return payload;
}

function isRecord(value: unknown): value is Record<string, any> {
  return typeof value === "object" && value !== null;
}
