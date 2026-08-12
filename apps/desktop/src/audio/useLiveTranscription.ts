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
    return "Microphone access was denied. Allow microphone access in system settings and try again.";
  }
  if (reason instanceof DOMException && reason.name === "NotFoundError") {
    return "No microphone was found. Connect an input device and try again.";
  }
  return "The microphone could not start. Check your audio settings and try again.";
}

function errorMessage(reason: unknown): string {
  return reason instanceof Error ? reason.message : "Audio transcription failed.";
}

function isRetryableTranscriptionError(reason: unknown): boolean {
  if (reason instanceof TranscriptionApiError) {
    return reason.status === 408 || reason.status === 429 || reason.status >= 500;
  }
  return reason instanceof TypeError;
}
