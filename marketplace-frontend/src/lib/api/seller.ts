import { apiFetch } from "./client";
import type { components } from "./schema";

export type SellerProduct = components["schemas"]["AdminProductResponse"];
export type SellerProductDetail = components["schemas"]["AdminProductDetail"];
export type SellerProductCreate = components["schemas"]["ProductCreate"];
export type SellerParameterCreate = components["schemas"]["ParameterCreate"];

export function listMyProducts(signal?: AbortSignal): Promise<SellerProduct[]> {
  return apiFetch<SellerProduct[]>("/seller/products", { signal });
}

export function publishProduct(body: SellerProductCreate): Promise<SellerProductDetail> {
  return apiFetch<SellerProductDetail>("/seller/products", { method: "POST", body });
}

export function getMyProduct(id: string, signal?: AbortSignal): Promise<SellerProductDetail> {
  return apiFetch<SellerProductDetail>(`/seller/products/${encodeURIComponent(id)}`, { signal });
}

export function addMyParameter(id: string, body: SellerParameterCreate) {
  return apiFetch<components["schemas"]["AdminParameterResponse"]>(
    `/seller/products/${encodeURIComponent(id)}/parameters`,
    { method: "POST", body },
  );
}
