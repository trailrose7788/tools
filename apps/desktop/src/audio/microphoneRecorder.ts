import { encodePcm16Wav } from "./wav";

export interface AudioChunk {
  sequence: number;
  startMs: number;
  audio: Blob;
}

export interface MicrophoneRecorderOptions {
  chunkDurationMs?: number;
  deviceId?: string;
  onLevel?: (level: number) => void;
  suppressSilence?: boolean;
  onChunk: (chunk: AudioChunk) => void;
}

const DEFAULT_CHUNK_DURATION_MS = 4_000;
const SILENCE_RMS_THRESHOLD = 0.003;

export class MicrophoneRecorder {
  private readonly chunkDurationMs: number;
  private readonly onChunk: (chunk: AudioChunk) => void;
  private readonly suppressSilence: boolean;
  private readonly deviceId?: string;
  private readonly onLevel?: (level: number) => void;
  private stream: MediaStream | null = null;
  private audioContext: AudioContext | null = null;
  private source: MediaStreamAudioSourceNode | null = null;
  private worklet: AudioWorkletNode | null = null;
  private mutedOutput: GainNode | null = null;
  private buffers: Float32Array[] = [];
  private bufferedSamples = 0;
  private emittedSamples = 0;
  private sequence = 0;
  private active = false;
  private lastLevelUpdate = 0;
  private onStopped: (() => void) | null = null;

  constructor(options: MicrophoneRecorderOptions) {
    this.chunkDurationMs = options.chunkDurationMs ?? DEFAULT_CHUNK_DURATION_MS;
    this.suppressSilence = options.suppressSilence ?? false;
    this.deviceId = options.deviceId;
    this.onLevel = options.onLevel;
    this.onChunk = options.onChunk;
  }

  setOnStop(callback: () => void): void {
    this.onStopped = callback;
  }

  async start(): Promise<void> {
    if (this.stream) {
      return;
    }

    this.buffers = [];
    this.bufferedSamples = 0;
    this.emittedSamples = 0;
    this.sequence = 0;
    this.active = true;
    this.lastLevelUpdate = 0;

    const permission = await navigator.permissions?.query?.({ name: "microphone" as PermissionName }).catch(() => null);
    if (permission?.state === "denied") {
      throw new DOMException("麦克风权限已被浏览器拒绝，请点击地址栏左侧图标并将麦克风改为允许。", "NotAllowedError");
    }
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: {
        ...(this.deviceId ? { deviceId: { exact: this.deviceId } } : {}),
        channelCount: 1,
        echoCancellation: true,
        noiseSuppression: true,
        autoGainControl: true,
      },
      video: false,
    });

    let audioContext: AudioContext | null = null;
    try {
      const AudioContextCtor = window.AudioContext ?? (window as Window & { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
      if (!AudioContextCtor) throw new Error("当前浏览器不支持 Web Audio API，请使用最新版 Chrome 或桌面应用。");
      audioContext = new AudioContextCtor();
      if (!audioContext.audioWorklet) throw new Error("当前浏览器不支持 AudioWorklet，请更新浏览器后重试。");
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
      const track = stream.getAudioTracks?.()[0];
      if (track && !track.enabled) track.enabled = true;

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

    this.active = false;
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
    this.onLevel?.(0);
    this.onStopped?.();
    this.onStopped = null;
  }

  private acceptSamples(samples: Float32Array): void {
    if (!this.active || !this.audioContext || samples.length === 0) {
      return;
    }
    const now = performance.now();
    if (this.onLevel && now - this.lastLevelUpdate >= 100) {
      let energy = 0;
      for (const sample of samples) energy += sample * sample;
      this.onLevel(Math.min(1, Math.sqrt(energy / samples.length) * 12));
      this.lastLevelUpdate = now;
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
      const rawSamples = this.takeSamples(length);
      const startMs = Math.round((this.emittedSamples / this.audioContext.sampleRate) * 1000);
      const silent = this.suppressSilence && rootMeanSquare(rawSamples) < SILENCE_RMS_THRESHOLD;
      const samples = silent ? rawSamples : normalizeSpeech(rawSamples);
      if (!silent) this.onChunk({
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

function rootMeanSquare(samples: Float32Array): number {
  if (samples.length === 0) return 0;
  let energy = 0;
  for (const sample of samples) energy += sample * sample;
  return Math.sqrt(energy / samples.length);
}

function normalizeSpeech(samples: Float32Array): Float32Array {
  if (samples.length === 0) return samples;
  const rms = rootMeanSquare(samples);
  if (rms < 0.0001 || rms >= 0.08) return samples;
  const gain = Math.min(20, 0.1 / rms);
  const normalized = new Float32Array(samples.length);
  for (let index = 0; index < samples.length; index += 1) {
    normalized[index] = Math.max(-1, Math.min(1, samples[index] * gain));
  }
  return normalized;
}
