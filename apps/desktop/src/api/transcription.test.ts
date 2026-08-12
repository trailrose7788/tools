import { describe, expect, it, vi } from "vitest";

import { transcribeAudioChunk } from "./transcription";

describe("transcribeAudioChunk", () => {
  it("uploads a WAV chunk using the stable multipart contract", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({
          sessionId: "session-1",
          chunkSequence: 2,
          segments: [
            {
              startMs: 8000,
              endMs: 9000,
              text: "Distributed consensus.",
              language: "en",
              confidence: -0.2,
            },
          ],
        }),
        { status: 200 },
      ),
    );

    const result = await transcribeAudioChunk({
      sessionId: "session-1",
      sequence: 2,
      startMs: 8000,
      audio: new Blob(["wav"], { type: "audio/wav" }),
    });

    expect(result.segments[0].text).toBe("Distributed consensus.");
    const request = fetchMock.mock.calls[0];
    expect(request[0]).toBe("http://127.0.0.1:8000/api/v1/transcriptions");
    expect((request[1]?.body as FormData).get("chunkSequence")).toBe("2");
  });

  it("rejects a malformed response", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ chunkSequence: 1, segments: "invalid" }), { status: 200 }),
    );

    await expect(
      transcribeAudioChunk({
        sessionId: "session-1",
        sequence: 1,
        startMs: 4000,
        audio: new Blob(["wav"], { type: "audio/wav" }),
      }),
    ).rejects.toThrow("invalid response");
  });
});
