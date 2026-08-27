import type { AudioChunk } from "../audio/microphoneRecorder";

export interface TranscriptSegment {
  startMs: number;
  endMs: number;
  text: string;
  language: string;
  confidence: number | null;
  translation?: string | null;
  translationStatus?: "pending" | "completed" | "failed";
}

export interface TranscriptionResponse {
  sessionId: string;
  chunkSequence: number;
  segments: TranscriptSegment[];
}

export interface TranscriptionRequest extends AudioChunk {
  sessionId: string;
}

export class TranscriptionApiError extends Error {
  readonly code: string;
  readonly status: number;

  constructor(code: string, message: string, status: number) {
    super(message);
    this.name = "TranscriptionApiError";
    this.code = code;
    this.status = status;
  }
}

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000/api/v1";
const REQUEST_TIMEOUT_MS = 30_000;

export async function transcribeAudioChunk(
  request: TranscriptionRequest,
): Promise<TranscriptionResponse> {
  const form = new FormData();
  form.set("sessionId", request.sessionId);
  form.set("chunkSequence", String(request.sequence));
  form.set("chunkStartMs", String(request.startMs));
  form.set("audio", request.audio, `chunk-${request.sequence}.wav`);

  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/transcriptions`, { method: "POST", body: form, signal: controller.signal });
  } finally {
    window.clearTimeout(timeout);
  }
  const payload: unknown = await response.json().catch(() => null);

  if (!response.ok) {
    const error = parseApiError(payload);
    throw new TranscriptionApiError(
      error?.code ?? "TRANSCRIPTION_REQUEST_FAILED",
      error?.message ?? `Transcription request failed with status ${response.status}`,
      response.status,
    );
  }
  if (!isTranscriptionResponse(payload)) {
    throw new Error("Transcription API returned an invalid response");
  }

  return payload;
}

function isTranscriptionResponse(value: unknown): value is TranscriptionResponse {
  if (!isRecord(value)) {
    return false;
  }

  return (
    typeof value.sessionId === "string" &&
    Number.isInteger(value.chunkSequence) &&
    (value.chunkSequence as number) >= 0 &&
    Array.isArray(value.segments) &&
    value.segments.every(isTranscriptSegment)
  );
}

function isTranscriptSegment(value: unknown): value is TranscriptSegment {
  if (!isRecord(value)) {
    return false;
  }

  return (
    Number.isInteger(value.startMs) &&
    (value.startMs as number) >= 0 &&
    Number.isInteger(value.endMs) &&
    (value.endMs as number) >= (value.startMs as number) &&
    typeof value.text === "string" &&
    typeof value.language === "string" &&
    (value.confidence === null || typeof value.confidence === "number")
    && (value.translation === undefined || value.translation === null || typeof value.translation === "string")
    && (value.translationStatus === undefined || value.translationStatus === "pending" || value.translationStatus === "completed" || value.translationStatus === "failed")
  );
}

export interface SaveRecordSegment {
  startMs: number;
  endMs: number;
  english: string;
  chinese?: string | null;
}

export async function saveClassroomRecord(
  sessionId: string,
  title: string,
  segments: SaveRecordSegment[],
  courseId?: string,
): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/records`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sessionId, title, segments, courseId }),
  });
  if (!response.ok) {
    const payload: unknown = await response.json().catch(() => null);
    const error = parseApiError(payload);
    throw new Error(error?.message ?? "Classroom record could not be saved.");
  }
}

export async function exportClassroomRecord(sessionId: string, format: "markdown" | "pdf"): Promise<Blob> {
  const response = await fetch(`${API_BASE_URL}/records/${encodeURIComponent(sessionId)}/export?format=${format}`);
  if (!response.ok) {
    throw new Error("Classroom export could not be downloaded.");
  }
  return response.blob();
}

function parseApiError(value: unknown): { code: string; message: string } | null {
  if (!isRecord(value) || !isRecord(value.error)) {
    return null;
  }
  if (typeof value.error.code !== "string" || typeof value.error.message !== "string") {
    return null;
  }
  return { code: value.error.code, message: value.error.message };
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}
