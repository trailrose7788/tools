import { describe, expect, it, vi } from "vitest";

import { generateStudyMaterials } from "./assistant";


describe("generateStudyMaterials", () => {
  it("sends the classroom session with the transcript", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({
          sessionId: "session-1",
          summary: "Summary",
          knowledgePoints: [],
          markdown: "# Notes",
        }),
        { status: 200 },
      ),
    );

    await generateStudyMaterials("session-1", "Routing chooses the next hop.");

    expect(JSON.parse(String(fetchMock.mock.calls[0][1]?.body))).toEqual({
      sessionId: "session-1",
      transcript: "Routing chooses the next hop.",
    });
  });
});
