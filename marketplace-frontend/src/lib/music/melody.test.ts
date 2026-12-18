import { describe, expect, it } from "vitest";
import {
  COMB_NOTES,
  DEFAULT_CYLINDER,
  EXAMPLE_MELODIES,
  designCylinder,
  parseMelody,
  pinsToCsv,
} from "./melody";

describe("parseMelody", () => {
  it("reads letters, Spanish names, durations and rests", () => {
    const { notes, errors } = parseMelody("C4 Sol4:2 - E5:3");
    expect(errors).toEqual([]);
    expect(notes.map((n) => [n.name, n.startStep, n.steps])).toEqual([
      ["C4", 0, 4],
      ["G4", 4, 2],
      ["silencio", 6, 4],
      ["E5", 10, 3],
    ]);
    expect(notes[0]?.tooth).toBe(0);
    expect(notes[3]?.tooth).toBe(9);
  });

  it("explains what is wrong", () => {
    expect(parseMelody("").errors[0]).toMatch(/al menos una nota/);
    expect(parseMelody("C4 H4").errors[0]).toMatch(/no es una nota válida/);
    expect(parseMelody("C#4").errors[0]).toMatch(/no está en el peine/);
    expect(parseMelody("C7").errors[0]).toMatch(/no está en el peine/);
    expect(parseMelody("C4:0").errors[0]).toMatch(/duración/);
  });
});

describe("designCylinder", () => {
  it("places each pin by tooth (axial) and by time (angle)", () => {
    const d = designCylinder("C4 E4 G4 -", 120);
    expect(d.errors).toEqual([]);
    expect(d.totalSteps).toBe(16);
    expect(d.pins).toHaveLength(3);
    expect(d.pins.map((p) => p.angleDeg)).toEqual([0, 90, 180]);
    const pitch = (DEFAULT_CYLINDER.lengthMm - 2 * DEFAULT_CYLINDER.marginMm) / (COMB_NOTES.length - 1);
    expect(d.pins[0]?.axialMm).toBeCloseTo(DEFAULT_CYLINDER.marginMm);
    expect(d.pins[1]?.axialMm).toBeCloseTo(DEFAULT_CYLINDER.marginMm + 2 * pitch);
    expect(d.pins[1]?.arcMm).toBeCloseTo((Math.PI * DEFAULT_CYLINDER.diameterMm) / 4);
  });

  it("computes the revolution time from the tempo", () => {
    // 16 steps at 120 beats per minute: a step lasts 60 / (120 * 4) s.
    expect(designCylinder("C4 E4 G4 -", 120).revolutionSeconds).toBeCloseTo(2);
  });

  it("warns when two pins of the same tooth would touch", () => {
    const dense = designCylinder("C4:1 C4:1 D4:60", 120, { ...DEFAULT_CYLINDER, diameterMm: 4 });
    expect(dense.warnings.length).toBeGreaterThan(0);
    expect(designCylinder(EXAMPLE_MELODIES["Estrellita"] ?? "", 100).warnings).toEqual([]);
  });

  it("exports a CSV with a header and one row per pin", () => {
    const d = designCylinder("C4 D4", 100);
    const lines = pinsToCsv(d.pins).trim().split("\n");
    expect(lines).toHaveLength(3);
    expect(lines[0]).toContain("angulo_grados");
    expect(lines[1]?.startsWith("1,C4,1,0,0.00")).toBe(true);
  });

  it("every example melody fits the comb", () => {
    for (const text of Object.values(EXAMPLE_MELODIES)) {
      expect(designCylinder(text, 100).errors).toEqual([]);
    }
  });
});
