import { describe, expect, it } from "vitest";

import type { AudioChunk } from "./microphoneRecorder";
import { TranscriptionQueue } from "./transcriptionQueue";

function chunk(sequence: number): AudioChunk {
  return { sequence, startMs: sequence * 4000, audio: new Blob([String(sequence)]) };
}

describe("TranscriptionQueue", () => {
  it("processes chunks serially in sequence order", async () => {
    const started: number[] = [];
    const completed: number[] = [];
    let active = 0;
    let maxActive = 0;
    const queue = new TranscriptionQueue(async (item) => {
      active += 1;
      maxActive = Math.max(maxActive, active);
      started.push(item.sequence);
      await Promise.resolve();
      active -= 1;
      completed.push(item.sequence);
    });

    queue.enqueue(chunk(0));
    queue.enqueue(chunk(1));
    queue.enqueue(chunk(2));
    await queue.drain();

    expect(started).toEqual([0, 1, 2]);
    expect(completed).toEqual([0, 1, 2]);
    expect(maxActive).toBe(1);
  });

  it("reports a failed chunk and continues processing", async () => {
    const completed: number[] = [];
    const failed: number[] = [];
    const queue = new TranscriptionQueue(
      async (item) => {
        if (item.sequence === 0) {
          throw new Error("failed");
        }
        completed.push(item.sequence);
      },
      (item) => failed.push(item.sequence),
    );

    queue.enqueue(chunk(0));
    queue.enqueue(chunk(1));
    await queue.drain();

    expect(failed).toEqual([0]);
    expect(completed).toEqual([1]);
  });

  it("rejects new chunks when the bounded pending queue is full", async () => {
    let releaseFirst: (() => void) | undefined;
    const firstIsBlocked = new Promise<void>((resolve) => {
      releaseFirst = resolve;
    });
    const completed: number[] = [];
    const failed: Array<{ sequence: number; message: string }> = [];
    const queue = new TranscriptionQueue(
      async (item) => {
        if (item.sequence === 0) {
          await firstIsBlocked;
        }
        completed.push(item.sequence);
      },
      (item, error) => {
        failed.push({
          sequence: item.sequence,
          message: error instanceof Error ? error.message : "unknown",
        });
      },
      1,
    );

    queue.enqueue(chunk(0));
    queue.enqueue(chunk(1));
    queue.enqueue(chunk(2));
    releaseFirst?.();
    await queue.drain();

    expect(completed).toEqual([0, 1]);
    expect(failed).toEqual([
      { sequence: 2, message: "Transcription queue is full. Audio chunk 2 was skipped." },
    ]);
  });

  it("drains chunks enqueued while the current request is finishing", async () => {
    let releaseFirst: (() => void) | undefined;
    const firstIsBlocked = new Promise<void>((resolve) => {
      releaseFirst = resolve;
    });
    const completed: number[] = [];
    const queue = new TranscriptionQueue(async (item) => {
      completed.push(item.sequence);
      if (item.sequence === 0) {
        queue.enqueue(chunk(1));
        await firstIsBlocked;
      }
    });

    queue.enqueue(chunk(0));
    releaseFirst?.();
    await queue.drain();

    expect(completed).toEqual([0, 1]);
  });
});
