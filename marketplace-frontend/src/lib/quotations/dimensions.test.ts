import { describe, expect, it } from "vitest";
import { drawingFileName, formatDimensions } from "./dimensions";

describe("formatDimensions", () => {
  it("shows length x depth x height in centimetres", () => {
    expect(formatDimensions({ x: 1750, y: 600, z: 745 })).toBe("175 × 60 × 74,5 cm");
  });
  it("gives nothing for an unknown or invalid size", () => {
    expect(formatDimensions(null)).toBeNull();
    expect(formatDimensions(undefined)).toBeNull();
    expect(formatDimensions({ x: 0, y: 600, z: 745 })).toBeNull();
    expect(formatDimensions({ x: Number.NaN, y: 1, z: 1 })).toBeNull();
  });
});

describe("drawingFileName", () => {
  it("uses the first 8 characters of the id", () => {
    expect(drawingFileName("178bf8a6-1111-2222-3333-444455556666")).toBe("plano-178bf8a6.pdf");
  });
});
