import { render, screen } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";
import { API, server } from "@/test/api-mock";
import { SellerProducts } from "./SellerProducts";

describe("SellerProducts", () => {
  it("lists my products and marks the unreviewed ones as pending", async () => {
    server.use(
      http.get(`${API}/seller/products`, () =>
        HttpResponse.json([
          { id: "p1", code: "MESA", name: "Mesa propia", is_active: false },
          { id: "p2", code: "SILLA", name: "Silla propia", is_active: true },
        ]),
      ),
    );
    render(<SellerProducts />);
    expect(await screen.findByRole("cell", { name: "Mesa propia" })).toBeInTheDocument();
    expect(screen.getByText("Pendiente de revisión")).toBeInTheDocument();
    expect(screen.getByText("Publicado")).toBeInTheDocument();
  });
});
