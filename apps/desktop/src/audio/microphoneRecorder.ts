import { encodePcm16Wav } from "./wav";

export interface AudioChunk {
  sequence: number;
  startMs: number;
  audio: Blob;
}

export interface MicrophoneRecorderOptions {
  chunkDurationMs?: number;
  onChunk: (chunk: AudioChunk) => void;
}

const DEFAULT_CHUNK_DURATION_MS = 4_000;

export class MicrophoneRecorder {
  private readonly chunkDurationMs: number;
  private readonly onChunk: (chunk: AudioChunk) => void;
  private stream: MediaStream | null = null;
  private audioContext: AudioContext | null = null;
  private source: MediaStreamAudioSourceNode | null = null;
  private worklet: AudioWorkletNode | null = null;
  private mutedOutput: GainNode | null = null;
  private buffers: Float32Array[] = [];
  private bufferedSamples = 0;
  private emittedSamples = 0;
  private sequence = 0;

  constructor(options: MicrophoneRecorderOptions) {
    this.chunkDurationMs = options.chunkDurationMs ?? DEFAULT_CHUNK_DURATION_MS;
    this.onChunk = options.onChunk;
  }

  async start(): Promise<void> {
    if (this.stream) {
      return;
    }

    this.buffers = [];
    this.bufferedSamples = 0;
    this.emittedSamples = 0;
    this.sequence = 0;

    const stream = await navigator.mediaDevices.getUserMedia({
      audio: {
        channelCount: 1,
        echoCancellation: true,
        noiseSuppression: true,
        autoGainControl: true,
      },
      video: false,
    });

    let audioContext: AudioContext | null = null;
    try {
      audioContext = new AudioContext();
      await audioContext.audioWorklet.addModule("/audio-capture-worklet.js");
      await audioContext.resume();

      const source = audioContext.createMediaStreamSource(stream);
      const worklet = new AudioWorkletNode(audioContext, "lecture-audio-capture");
      const mutedOutput = audioContext.createGain();
      mutedOutput.gain.value = 0;
      worklet.port.onmessage = (event: MessageEvent<Float32Array>) => {
        this.acceptSamples(event.data);
      };
      source.connect(worklet).connect(mutedOutput).connect(audioContext.destination);

      this.stream = stream;
      this.audioContext = audioContext;
      this.source = source;
      this.worklet = worklet;
      this.mutedOutput = mutedOutput;
    } catch (error) {
      stream.getTracks().forEach((track) => track.stop());
      await audioContext?.close().catch(() => undefined);
      throw error;
    }
  }

  async stop(): Promise<void> {
    if (!this.stream || !this.audioContext) {
      return;
    }

    this.flush(true);
    this.worklet?.disconnect();
    this.source?.disconnect();
    this.mutedOutput?.disconnect();
    this.stream.getTracks().forEach((track) => track.stop());
    await this.audioContext.close();

    this.stream = null;
    this.audioContext = null;
    this.source = null;
    this.worklet = null;
    this.mutedOutput = null;
  }

  private acceptSamples(samples: Float32Array): void {
    if (!this.audioContext || samples.length === 0) {
      return;
    }
    this.buffers.push(new Float32Array(samples));
    this.bufferedSamples += samples.length;
    this.flush(false);
  }

  private flush(includePartial: boolean): void {
    if (!this.audioContext) {
      return;
    }
    const targetSamples = Math.round((this.audioContext.sampleRate * this.chunkDurationMs) / 1000);

    while (this.bufferedSamples >= targetSamples || (includePartial && this.bufferedSamples > 0)) {
      const length = Math.min(targetSamples, this.bufferedSamples);
      const samples = this.takeSamples(length);
      const startMs = Math.round((this.emittedSamples / this.audioContext.sampleRate) * 1000);
      this.onChunk({
        sequence: this.sequence,
        startMs,
        audio: encodePcm16Wav(samples, this.audioContext.sampleRate),
      });
      this.sequence += 1;
      this.emittedSamples += samples.length;
    }
  }

  private takeSamples(length: number): Float32Array {
    const output = new Float32Array(length);
    let offset = 0;

    while (offset < length) {
      const current = this.buffers[0];
      const take = Math.min(current.length, length - offset);
      output.set(current.subarray(0, take), offset);
      offset += take;
      this.bufferedSamples -= take;

      if (take === current.length) {
        this.buffers.shift();
      } else {
        this.buffers[0] = current.slice(take);
      }
    }

    return output;
  }
}
