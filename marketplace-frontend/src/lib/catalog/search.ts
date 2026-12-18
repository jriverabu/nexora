import { categoryLabel } from "./categories";

/** Lower case and without accents, so "Música" matches "musica". */
export function normalizeText(value: string): string {
  return value.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();
}

interface Searchable {
  name?: string | null;
  description?: string | null;
  category?: string | null;
}

/** Products whose name, description or category label contain every word of `query`. */
export function searchProducts<T extends Searchable>(products: readonly T[], query: string): T[] {
  const words = normalizeText(query).split(/\s+/).filter(Boolean);
  if (words.length === 0) return [...products];
  return products.filter((product) => {
    const haystack = normalizeText(
      [product.name, product.description, product.category ? categoryLabel(product.category) : ""]
        .filter(Boolean)
        .join(" "),
    );
    return words.every((word) => haystack.includes(word));
  });
}
