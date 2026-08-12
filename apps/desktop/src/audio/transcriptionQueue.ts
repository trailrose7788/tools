import type { AudioChunk } from "./microphoneRecorder";

type ProcessChunk = (chunk: AudioChunk) => Promise<void>;
type ReportFailure = (chunk: AudioChunk, error: unknown) => void;

export class TranscriptionQueue {
  private readonly pending: AudioChunk[] = [];
  private processing: Promise<void> | null = null;

  constructor(
    private readonly processChunk: ProcessChunk,
    private readonly reportFailure?: ReportFailure,
    private readonly maxPending = 3,
  ) {}

  enqueue(chunk: AudioChunk): void {
    if (this.pending.length >= this.maxPending) {
      this.reportFailure?.(
        chunk,
        new Error(`Transcription queue is full. Audio chunk ${chunk.sequence} was skipped.`),
      );
      return;
    }
    this.pending.push(chunk);
    if (!this.processing) {
      this.processing = this.processPending();
    }
  }

  async drain(): Promise<void> {
    while (this.processing) {
      await this.processing;
    }
  }

  private async processPending(): Promise<void> {
    try {
      while (this.pending.length > 0) {
        const chunk = this.pending.shift();
        if (!chunk) {
          continue;
        }

        try {
          await this.processChunk(chunk);
        } catch (error) {
          this.reportFailure?.(chunk, error);
        }
      }
    } finally {
      this.processing = null;
      if (this.pending.length > 0) {
        this.processing = this.processPending();
      }
    }
  }
}
