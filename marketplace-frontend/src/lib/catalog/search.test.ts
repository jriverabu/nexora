import { describe, expect, it } from "vitest";
import { normalizeText, searchProducts } from "./search";

const PRODUCTS = [
  { name: "Caja de música", description: "Peine de 18 notas", category: "CAJA_MUSICAL" },
  {
    name: "Mesa exterior",
    description: "Para almorzar al aire libre",
    category: "MUEBLE_EXTERIOR",
  },
  { name: "Escritorio de pasillo", description: null, category: null },
];

describe("searchProducts", () => {
  it("ignores accents and case", () => {
    expect(normalizeText("  Música ")).toBe("musica");
    expect(searchProducts(PRODUCTS, "MUSICA").map((p) => p.name)).toEqual(["Caja de música"]);
  });

  it("requires every word to match, in name or description", () => {
    expect(searchProducts(PRODUCTS, "mesa aire")).toHaveLength(1);
    expect(searchProducts(PRODUCTS, "mesa notas")).toHaveLength(0);
  });

  it("returns everything for an empty query and nothing for an unknown word", () => {
    expect(searchProducts(PRODUCTS, "  ")).toHaveLength(3);
    expect(searchProducts(PRODUCTS, "dron")).toHaveLength(0);
  });
});
