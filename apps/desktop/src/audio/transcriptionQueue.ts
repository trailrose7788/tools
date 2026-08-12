import type { AudioChunk } from "./microphoneRecorder";

type ProcessChunk = (chunk: AudioChunk) => Promise<void>;
type ReportFailure = (chunk: AudioChunk, error: unknown) => void;
type ShouldRetry = (error: unknown) => boolean;

export class TranscriptionQueue {
  private readonly pending: AudioChunk[] = [];
  private processing: Promise<void> | null = null;

  constructor(
    private readonly processChunk: ProcessChunk,
    private readonly reportFailure?: ReportFailure,
    private readonly maxPending = 3,
    private readonly maxRetries = 0,
    private readonly shouldRetry: ShouldRetry = () => false,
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

        let attempt = 0;
        while (true) {
          try {
            await this.processChunk(chunk);
            break;
          } catch (error) {
            if (attempt >= this.maxRetries || !this.shouldRetry(error)) {
              this.reportFailure?.(chunk, error);
              break;
            }
            attempt += 1;
          }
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
