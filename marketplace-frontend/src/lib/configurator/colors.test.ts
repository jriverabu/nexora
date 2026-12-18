import { describe, expect, it } from "vitest";
import type { ProductParameter } from "@/lib/api/types";
import { isColorParameter, swatchColor } from "./colors";

const base = {
  name: "acabado",
  data_type: "ENUM",
  options: [
    { value: "roble", label: "Roble" },
    { value: "nogal", label: "Nogal" },
  ],
} as unknown as ProductParameter;

describe("colour parameters", () => {
  it("knows the finish colours", () => {
    expect(swatchColor("Nogal")).toBe("#6b4a33");
    expect(swatchColor("fucsia")).toBeNull();
  });
  it("shows a finish parameter whose options all have colours as swatches", () => {
    expect(isColorParameter(base)).toBe(true);
  });
  it("keeps the dropdown for other parameters or unknown colours", () => {
    expect(isColorParameter({ ...base, name: "diseno" } as ProductParameter)).toBe(false);
    expect(
      isColorParameter({
        ...base,
        options: [{ value: "fucsia", label: "Fucsia" }],
      } as ProductParameter),
    ).toBe(false);
    expect(isColorParameter({ ...base, data_type: "NUMBER" } as ProductParameter)).toBe(false);
  });
});
