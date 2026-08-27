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
  elapsedMs: number;
  hasAudioInput: boolean;
  audioLevel: number;
}

export function useLiveTranscription(deviceId?: string): LiveTranscription {
  const [recordingState, setRecordingState] = useState<RecordingState>("idle");
  const [segments, setSegments] = useState<LiveTranscriptSegment[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [elapsedMs, setElapsedMs] = useState(0);
  const [hasAudioInput, setHasAudioInput] = useState(false);
  const [audioLevel, setAudioLevel] = useState(0);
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
    setElapsedMs(0);
    setHasAudioInput(false);
    setAudioLevel(0);
    if (!navigator.mediaDevices?.getUserMedia || typeof AudioContext === "undefined") {
      setError("当前浏览器不支持麦克风录音，请使用最新版 Chrome 或桌面应用。");
      updateState("idle");
      return;
    }
    const sessionId = typeof crypto.randomUUID === "function" ? crypto.randomUUID() : `session-${Date.now()}`;
    setSessionId(sessionId);

    const queue = new TranscriptionQueue(
      async (chunk) => {
        setHasAudioInput(true);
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
        if (response.segments.length === 0) {
          setError("已收到音频，但未检测到清晰英文。请靠近麦克风并连续说完整句子。");
          return;
        }
        setError(null);
        setSegments((current) => {
          const incoming = response.segments.map((segment, segmentIndex) => ({
            ...segment,
            chunkSequence: response.chunkSequence,
            segmentIndex,
          }));
          const merged = [...current, ...incoming];
          const unique = new Map(merged.map((segment) => [`${segment.chunkSequence}:${segment.segmentIndex}`, segment]));
          const ordered = [...unique.values()].sort(
            (left, right) => left.startMs - right.startMs || left.chunkSequence - right.chunkSequence,
          );
          return ordered.filter((segment, index) => (
            index === 0 || normalizeTranscriptText(segment.text) !== normalizeTranscriptText(ordered[index - 1].text)
          ));
        });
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
      chunkDurationMs: 6_000,
      deviceId,
      onLevel: setAudioLevel,
      suppressSilence: true,
      onChunk: (chunk) => queue.enqueue(chunk),
    });
    queueRef.current = queue;
    recorderRef.current = recorder;

    try {
      await recorder.start();
      updateState("recording");
      const startedAt = performance.now();
      const timer = window.setInterval(() => setElapsedMs(performance.now() - startedAt), 250);
      recorder.setOnStop(() => window.clearInterval(timer));
    } catch (reason) {
      recorderRef.current = null;
      queueRef.current = null;
      if (mountedRef.current) {
        setError(microphoneErrorMessage(reason));
      }
      updateState("idle");
    }
  }, [deviceId, updateState]);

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
      setAudioLevel(0);
      updateState("idle");
    }
  }, [updateState]);

  return { error, recordingState, segments, startRecording, stopRecording, sessionId, elapsedMs, hasAudioInput, audioLevel };
}

function normalizeTranscriptText(text: string): string {
  return text.toLocaleLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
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
