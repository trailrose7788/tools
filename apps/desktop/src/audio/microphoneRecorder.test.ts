import { afterEach, describe, expect, it, vi } from "vitest";

import { MicrophoneRecorder } from "./microphoneRecorder";

interface FakeTrack {
  stop: ReturnType<typeof vi.fn>;
}

function createAudioEnvironment() {
  const track: FakeTrack = { stop: vi.fn() };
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

  vi.stubGlobal("AudioContext", vi.fn(() => audioContext));
  vi.stubGlobal("AudioWorkletNode", vi.fn(() => worklet));
  vi.stubGlobal("navigator", {
    mediaDevices: { getUserMedia: vi.fn().mockResolvedValue(stream) },
  });

  return { audioContext, mutedOutput, source, stream, track, worklet };
}

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("MicrophoneRecorder", () => {
  it("releases the microphone when audio setup fails", async () => {
    const environment = createAudioEnvironment();
    environment.audioContext.audioWorklet.addModule.mockRejectedValue(new Error("worklet failed"));
    const recorder = new MicrophoneRecorder({ onChunk: vi.fn() });

    await expect(recorder.start()).rejects.toThrow("worklet failed");
    expect(environment.track.stop).toHaveBeenCalledOnce();
    expect(environment.audioContext.close).toHaveBeenCalledOnce();
  });

  it("stops tracks, disconnects nodes, and closes the audio context", async () => {
    const environment = createAudioEnvironment();
    const recorder = new MicrophoneRecorder({ onChunk: vi.fn() });

    await recorder.start();
    await recorder.stop();

    expect(environment.track.stop).toHaveBeenCalledOnce();
    expect(environment.source.disconnect).toHaveBeenCalledOnce();
    expect(environment.worklet.disconnect).toHaveBeenCalledOnce();
    expect(environment.mutedOutput.disconnect).toHaveBeenCalledOnce();
    expect(environment.audioContext.close).toHaveBeenCalledOnce();
  });

  it("resets chunk sequence and elapsed time when recording restarts", async () => {
    const environment = createAudioEnvironment();
    const chunks: Array<{ sequence: number; startMs: number }> = [];
    const recorder = new MicrophoneRecorder({
      chunkDurationMs: 1,
      onChunk: (chunk) => chunks.push({ sequence: chunk.sequence, startMs: chunk.startMs }),
    });

    await recorder.start();
    const firstWorklet = environment.worklet.port.onmessage;
    firstWorklet?.({ data: new Float32Array(16) } as MessageEvent<Float32Array>);
    await recorder.stop();

    await recorder.start();
    const secondWorklet = environment.worklet.port.onmessage;
    secondWorklet?.({ data: new Float32Array(16) } as MessageEvent<Float32Array>);
    await recorder.stop();

    expect(chunks).toEqual([
      { sequence: 0, startMs: 0 },
      { sequence: 0, startMs: 0 },
    ]);
  });

  it("emits complete chunks and flushes the partial tail on stop", async () => {
    const environment = createAudioEnvironment();
    const chunks: Array<{ sequence: number; startMs: number; size: number }> = [];
    const recorder = new MicrophoneRecorder({
      chunkDurationMs: 1,
      onChunk: async (chunk) => chunks.push({
        sequence: chunk.sequence,
        startMs: chunk.startMs,
        size: chunk.audio.size,
      }),
    });

    await recorder.start();
    environment.worklet.port.onmessage?.({ data: new Float32Array(40) } as MessageEvent<Float32Array>);
    await recorder.stop();

    expect(chunks).toEqual([
      { sequence: 0, startMs: 0, size: 76 },
      { sequence: 1, startMs: 1, size: 76 },
      { sequence: 2, startMs: 2, size: 60 },
    ]);
  });

  it("does not upload silent chunks when silence suppression is enabled", async () => {
    const environment = createAudioEnvironment();
    const chunks: number[] = [];
    const recorder = new MicrophoneRecorder({
      chunkDurationMs: 1,
      suppressSilence: true,
      onChunk: (chunk) => chunks.push(chunk.sequence),
    });

    await recorder.start();
    environment.worklet.port.onmessage?.({ data: new Float32Array(16) } as MessageEvent<Float32Array>);
    environment.worklet.port.onmessage?.({ data: new Float32Array(16).fill(0.02) } as MessageEvent<Float32Array>);
    await recorder.stop();

    expect(chunks).toEqual([1]);
  });
});
