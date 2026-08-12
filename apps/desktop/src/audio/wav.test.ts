import { describe, expect, it } from "vitest";

import { encodePcm16Wav } from "./wav";

describe("encodePcm16Wav", () => {
  it("creates an independently decodable mono WAV file", async () => {
    const blob = encodePcm16Wav(new Float32Array([-1, 0, 1]), 16_000);
    const view = new DataView(await readBlob(blob));

    expect(blob.type).toBe("audio/wav");
    expect(blob.size).toBe(50);
    expect(readAscii(view, 0, 4)).toBe("RIFF");
    expect(readAscii(view, 8, 4)).toBe("WAVE");
    expect(view.getUint16(22, true)).toBe(1);
    expect(view.getUint32(24, true)).toBe(16_000);
    expect(view.getInt16(44, true)).toBe(-32_768);
    expect(view.getInt16(46, true)).toBe(0);
    expect(view.getInt16(48, true)).toBe(32_767);
  });
});

function readBlob(blob: Blob): Promise<ArrayBuffer> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(reader.error);
    reader.onload = () => resolve(reader.result as ArrayBuffer);
    reader.readAsArrayBuffer(blob);
  });
}

function readAscii(view: DataView, offset: number, length: number): string {
  return String.fromCharCode(...Array.from({ length }, (_, index) => view.getUint8(offset + index)));
}
