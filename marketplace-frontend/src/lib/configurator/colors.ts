import type { ProductParameter } from "@/lib/api/types";

/** Display colour of each finish value the catalog uses. Estimates for the preview, not a production spec. */
const FINISH_COLORS: Record<string, string> = {
  roble: "#c8a46e",
  nogal: "#6b4a33",
  blanco: "#f4f2ec",
  madera: "#b98a55",
  acero: "#9ba3ab",
};

const COLOR_PARAMETER_NAMES = new Set(["acabado", "color", "finish", "wood_finish"]);

/** Hex colour for an option value, or null when the value has no known colour. */
export function swatchColor(value: string): string | null {
  return FINISH_COLORS[value.toLowerCase()] ?? null;
}

/** An ENUM parameter that selects a colour or finish and is shown as swatches. */
export function isColorParameter(def: ProductParameter): boolean {
  if (def.data_type !== "ENUM") return false;
  if (!COLOR_PARAMETER_NAMES.has(def.name)) return false;
  const options = def.options ?? [];
  return options.length > 0 && options.every((option) => swatchColor(option.value) !== null);
}
