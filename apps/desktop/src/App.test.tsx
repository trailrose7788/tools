import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { App } from "./App";

describe("LectureAI desktop shell", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("shows the API as connected after a successful health check", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(
        JSON.stringify({ status: "ok", service: "lectureai-api", version: "0.1.0" }),
        { status: 200 },
      ),
    );

    render(<App />);

    expect(await screen.findByText("Connected")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "No active lecture" })).toBeInTheDocument();
  });

  it("shows an offline state when the API cannot be reached", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValue(new Error("offline"));

    render(<App />);

    expect(await screen.findByText("Offline")).toBeInTheDocument();
  });

  it("shows an offline state when the API returns an invalid contract", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      new Response(JSON.stringify({ status: "ok" }), { status: 200 }),
    );

    render(<App />);

    expect(await screen.findByText("Offline")).toBeInTheDocument();
  });
});
