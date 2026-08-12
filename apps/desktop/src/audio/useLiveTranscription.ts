import { useCallback, useEffect, useRef, useState } from "react";

import {
  TranscriptionApiError,
  transcribeAudioChunk,
  type TranscriptSegment,
} from "../api/transcription";
import { MicrophoneRecorder } from "./microphoneRecorder";
import { TranscriptionQueue } from "./transcriptionQueue";

export type RecordingState = "idle" | "requesting" | "recording" | "stopping";

export interface LiveTranscriptSegment extends TranscriptSegment {
  chunkSequence: number;
  segmentIndex: number;
}

export interface LiveTranscription {
  error: string | null;
  recordingState: RecordingState;
  segments: LiveTranscriptSegment[];
  startRecording: () => Promise<void>;
  stopRecording: () => Promise<void>;
  sessionId: string | null;
}

export function useLiveTranscription(): LiveTranscription {
  const [recordingState, setRecordingState] = useState<RecordingState>("idle");
  const [segments, setSegments] = useState<LiveTranscriptSegment[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const phaseRef = useRef<RecordingState>("idle");
  const recorderRef = useRef<MicrophoneRecorder | null>(null);
  const queueRef = useRef<TranscriptionQueue | null>(null);
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
      void recorderRef.current?.stop();
      recorderRef.current = null;
    };
  }, []);

  const updateState = useCallback((state: RecordingState) => {
    phaseRef.current = state;
    if (mountedRef.current) {
      setRecordingState(state);
    }
  }, []);

  const startRecording = useCallback(async () => {
    if (phaseRef.current !== "idle") {
      return;
    }

    updateState("requesting");
    setError(null);
    setSegments([]);
    const sessionId = crypto.randomUUID();
    setSessionId(sessionId);

    const queue = new TranscriptionQueue(
      async (chunk) => {
        const response = await transcribeAudioChunk({ ...chunk, sessionId });
        if (
          response.sessionId !== sessionId ||
          response.chunkSequence !== chunk.sequence
        ) {
          throw new Error("Transcription response did not match the audio chunk.");
        }
        if (!mountedRef.current) {
          return;
        }
        setSegments((current) => [
          ...current,
          ...response.segments.map((segment, segmentIndex) => ({
            ...segment,
            chunkSequence: response.chunkSequence,
            segmentIndex,
          })),
        ]);
      },
      (_chunk, reason) => {
        if (mountedRef.current) {
          setError(errorMessage(reason));
        }
      },
      3,
      2,
      isRetryableTranscriptionError,
    );
    const recorder = new MicrophoneRecorder({
      onChunk: (chunk) => queue.enqueue(chunk),
    });
    queueRef.current = queue;
    recorderRef.current = recorder;

    try {
      await recorder.start();
      updateState("recording");
    } catch (reason) {
      recorderRef.current = null;
      queueRef.current = null;
      if (mountedRef.current) {
        setError(microphoneErrorMessage(reason));
      }
      updateState("idle");
    }
  }, [updateState]);

  const stopRecording = useCallback(async () => {
    if (phaseRef.current !== "recording") {
      return;
    }

    updateState("stopping");
    const recorder = recorderRef.current;
    const queue = queueRef.current;
    try {
      await recorder?.stop();
      await queue?.drain();
    } catch (reason) {
      if (mountedRef.current) {
        setError(errorMessage(reason));
      }
    } finally {
      recorderRef.current = null;
      queueRef.current = null;
      updateState("idle");
    }
  }, [updateState]);

  return { error, recordingState, segments, startRecording, stopRecording, sessionId };
}

function microphoneErrorMessage(reason: unknown): string {
  if (reason instanceof DOMException && reason.name === "NotAllowedError") {
    return "麦克风权限被拒绝，请在系统设置中允许麦克风访问后重试。";
  }
  if (reason instanceof DOMException && reason.name === "NotFoundError") {
    return "未找到麦克风，请连接输入设备后重试。";
  }
  return "麦克风启动失败，请检查音频设置后重试。";
}

function errorMessage(reason: unknown): string {
  if (reason instanceof TranscriptionApiError) {
    return "音频识别失败，请稍后重试。";
  }
  return reason instanceof Error ? reason.message : "音频识别失败。";
}

function isRetryableTranscriptionError(reason: unknown): boolean {
  if (reason instanceof TranscriptionApiError) {
    return reason.status === 408 || reason.status === 429 || reason.status >= 500;
  }
  return reason instanceof TypeError;
}
