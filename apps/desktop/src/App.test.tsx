import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { App } from "./App";

function healthResponse(): Response {
  return new Response(
    JSON.stringify({ status: "ok", service: "lectureai-api", version: "0.1.0" }),
    { status: 200 },
  );
}

function transcriptionResponse(sequence: number, text: string): Response {
  return new Response(
    JSON.stringify({
      sessionId: "test-session",
      chunkSequence: sequence,
      segments: [
        {
          startMs: sequence * 4000,
          endMs: sequence * 4000 + 900,
          text,
          language: "en",
          confidence: -0.2,
        },
      ],
    }),
    { status: 200 },
  );
}

function installAudioEnvironment(getUserMediaError?: Error) {
  const track = { stop: vi.fn() };
  const stream = { getTracks: () => [track] } as unknown as MediaStream;
  const source = { connect: vi.fn(), disconnect: vi.fn() };
  const worklet = {
    port: { onmessage: null as ((event: MessageEvent<Float32Array>) => void) | null },
    connect: vi.fn(),
    disconnect: vi.fn(),
  };
  const mutedOutput = { gain: { value: 1 }, connect: vi.fn(), disconnect: vi.fn() };
  const destination = {};
  source.connect.mockReturnValue(worklet);
  worklet.connect.mockReturnValue(mutedOutput);
  mutedOutput.connect.mockReturnValue(destination);
  const audioContext = {
    sampleRate: 16_000,
    destination,
    audioWorklet: { addModule: vi.fn().mockResolvedValue(undefined) },
    resume: vi.fn().mockResolvedValue(undefined),
    createMediaStreamSource: vi.fn(() => source),
    createGain: vi.fn(() => mutedOutput),
    close: vi.fn().mockResolvedValue(undefined),
  };
  const getUserMedia = getUserMediaError
    ? vi.fn().mockRejectedValue(getUserMediaError)
    : vi.fn().mockResolvedValue(stream);

  vi.stubGlobal("AudioContext", vi.fn(() => audioContext));
  vi.stubGlobal("AudioWorkletNode", vi.fn(() => worklet));
  vi.stubGlobal("navigator", { mediaDevices: { getUserMedia } });
  vi.stubGlobal("crypto", { randomUUID: () => "test-session" });

  return { track, worklet };
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("LectureAI live transcription", () => {
  it("shows API connectivity and the recording workspace", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(healthResponse());

    render(<App />);

    expect(await screen.findByText("Connected")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Start recording" })).toBeEnabled();
    expect(screen.getByRole("heading", { name: "Live transcript" })).toBeInTheDocument();
  });

  it("disables recording and explains when the local API is offline", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValue(new Error("offline"));

    render(<App />);

    expect(await screen.findByText("The local API is offline. Start the backend before recording."))
      .toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Start recording" })).toBeDisabled();
  });

  it("records an audio chunk and renders the returned transcript", async () => {
    const audio = installAudioEnvironment();
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(healthResponse())
      .mockResolvedValueOnce(transcriptionResponse(0, "Distributed systems coordinate nodes."));
    render(<App />);

    fireEvent.click(await screen.findByRole("button", { name: "Start recording" }));
    expect(await screen.findByRole("button", { name: "Stop recording" })).toBeEnabled();

    audio.worklet.port.onmessage?.({
      data: new Float32Array(64_000),
    } as MessageEvent<Float32Array>);

    expect(await screen.findByText("Distributed systems coordinate nodes.")).toBeInTheDocument();
    expect(screen.getByText("00:00", { selector: "time" })).toBeInTheDocument();
  });

  it("returns to idle with an actionable message when microphone access is denied", async () => {
    installAudioEnvironment(new DOMException("Permission denied", "NotAllowedError"));
    vi.spyOn(globalThis, "fetch").mockResolvedValue(healthResponse());
    render(<App />);

    fireEvent.click(await screen.findByRole("button", { name: "Start recording" }));

    expect(await screen.findByText(/Microphone access was denied/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Start recording" })).toBeEnabled();
  });

  it("flushes partial audio on stop and releases the microphone", async () => {
    const audio = installAudioEnvironment();
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(healthResponse())
      .mockResolvedValueOnce(transcriptionResponse(0, "Final partial sentence."));
    render(<App />);

    fireEvent.click(await screen.findByRole("button", { name: "Start recording" }));
    await screen.findByRole("button", { name: "Stop recording" });
    audio.worklet.port.onmessage?.({
      data: new Float32Array(1_600),
    } as MessageEvent<Float32Array>);
    fireEvent.click(screen.getByRole("button", { name: "Stop recording" }));

    expect(await screen.findByText("Final partial sentence.")).toBeInTheDocument();
    expect(await screen.findByRole("button", { name: "Start recording" })).toBeEnabled();
    expect(audio.track.stop).toHaveBeenCalledOnce();
  });

  it("keeps completed text when a later chunk fails", async () => {
    const audio = installAudioEnvironment();
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(healthResponse())
      .mockResolvedValueOnce(transcriptionResponse(0, "First successful segment."))
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            error: { code: "TRANSCRIPTION_FAILED", message: "Audio transcription failed." },
          }),
          { status: 502 },
        ),
      )
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            error: { code: "TRANSCRIPTION_FAILED", message: "Audio transcription failed." },
          }),
          { status: 502 },
        ),
      )
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            error: { code: "TRANSCRIPTION_FAILED", message: "Audio transcription failed." },
          }),
          { status: 502 },
        ),
      );
    render(<App />);

    fireEvent.click(await screen.findByRole("button", { name: "Start recording" }));
    await screen.findByRole("button", { name: "Stop recording" });
    audio.worklet.port.onmessage?.({
      data: new Float32Array(128_000),
    } as MessageEvent<Float32Array>);

    expect(await screen.findByText("First successful segment.")).toBeInTheDocument();
    expect(await screen.findByText("Audio transcription failed.")).toBeInTheDocument();
    await waitFor(() => expect(globalThis.fetch).toHaveBeenCalledTimes(5));
  });

  it("shows translated text and saves a completed classroom record", async () => {
    const audio = installAudioEnvironment();
    vi.spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(healthResponse())
      .mockResolvedValueOnce(
        new Response(JSON.stringify({
          sessionId: "test-session",
          chunkSequence: 0,
          segments: [{ startMs: 0, endMs: 900, text: "Packets move.", language: "en", confidence: null, translation: "数据包在移动。" }],
        }), { status: 200 }),
      )
      .mockResolvedValueOnce(new Response(JSON.stringify({ sessionId: "test-session", saved: true }), { status: 200 }));
    render(<App />);
    fireEvent.click(await screen.findByRole("button", { name: "Start recording" }));
    await screen.findByRole("button", { name: "Stop recording" });
    audio.worklet.port.onmessage?.({ data: new Float32Array(64_000) } as MessageEvent<Float32Array>);
    expect(await screen.findByText("数据包在移动。")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Stop recording" }));
    expect(await screen.findByRole("button", { name: "Save record" })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Save record" }));
    expect(await screen.findByRole("button", { name: "Saved" })).toBeInTheDocument();
    expect(globalThis.fetch).toHaveBeenLastCalledWith(
      "http://127.0.0.1:8000/api/v1/records",
      expect.objectContaining({ method: "POST" }),
    );
  });
});
