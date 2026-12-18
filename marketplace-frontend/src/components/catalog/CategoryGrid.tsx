"use client";
import Link from "next/link";
import { useState } from "react";
import { ErrorAlert } from "@/components/ErrorAlert";
import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { Spinner } from "@/components/ui/Spinner";
import { listProducts } from "@/lib/api/catalog";
import { categoryImage, categorySlug, groupByCategory } from "@/lib/catalog/categories";
import { searchProducts } from "@/lib/catalog/search";
import { useResource } from "@/lib/useResource";
import { ProductImage } from "./ProductImage";
function CategoryCard({
  code,
  label,
  slug,
  count,
}: {
  code: string;
  label: string;
  slug: string;
  count: number;
}) {
  return (
    <li className="product-card">
      {/* Shows the category image when there is one, otherwise the first letter of the label. */}
      <ProductImage reference={categoryImage(code)} name={label} />
      <div className="product-card-body">
        <h2 className="product-card-title">
          <Link href={`/categorias/${slug}`} className="card-link">
            {label}
          </Link>
        </h2>
        <p className="muted">
          {count} {count === 1 ? "producto" : "productos"}
        </p>
      </div>
    </li>
  );
}
/**
 * Level 1 of the catalog: one card per product category. Choosing a category opens its product
 * list. Categories come from the products returned by GET /products, grouped by their `category`.
 */
export function CategoryGrid() {
  const [query, setQuery] = useState("");
  const state = useResource("products", (signal) => listProducts(signal));
  if (state.status === "loading") return <Spinner label="Cargando categorías" />;
  if (state.status === "error") {
    return (
      <div className="stack">
        <ErrorAlert error={state.error} />
        <div>
          <Button variant="secondary" onClick={state.reload}>
            Reintentar
          </Button>
        </div>
      </div>
    );
  }
  if (state.data.length === 0) {
    return (
      <Alert variant="info">
        No hay productos disponibles por ahora. Vuelve a intentarlo más tarde.
      </Alert>
    );
  }
  const groups = groupByCategory(state.data);
  const searching = query.trim() !== "";
  const found = searching ? searchProducts(state.data, query) : [];
  return (
    <div className="stack">
      <div className="catalog-search">
        <label htmlFor="catalog-search-input">Buscar productos</label>
        <input
          id="catalog-search-input"
          type="search"
          value={query}
          placeholder="Ej.: caja de música, mesa, dron"
          onChange={(event) => setQuery(event.target.value)}
        />
      </div>
      {searching ? (
        found.length === 0 ? (
          <Alert variant="info">No hay productos que coincidan con «{query.trim()}».</Alert>
        ) : (
          <ul className="product-list" aria-label="Resultados de la búsqueda">
            {found.map((product) => (
              <li key={product.id} className="product-row">
                <div className="product-row-body">
                  <h2 className="product-row-title">
                    <Link
                      href={`/products/${encodeURIComponent(product.id ?? "")}`}
                      className="card-link"
                    >
                      {product.name}
                    </Link>
                  </h2>
                  {product.description ? <p className="muted">{product.description}</p> : null}
                </div>
              </li>
            ))}
          </ul>
        )
      ) : (
        <ul className="product-grid" aria-label="Categorías">
          {groups.map((group) => (
            <CategoryCard
              key={group.key}
              code={group.key}
              label={group.label}
              slug={categorySlug(group.key)}
              count={group.products.length}
            />
          ))}
        </ul>
      )}
    </div>
  );
}
