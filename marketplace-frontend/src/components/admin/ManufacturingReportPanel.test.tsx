import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { ManufacturingReport } from "@/lib/api/types";
import { ManufacturingReportView } from "./ManufacturingReportPanel";

const REPORT: ManufacturingReport = {
  quotation_id: "00000000-0000-0000-0000-000000000001",
  product_name: "Mesa",
  configuration: {},
  currency: "USD",
  materials: [
    {
      material_code: "WOOD",
      material_name: "Madera de roble",
      unit: "m2",
      required_quantity: "3.5",
      unit_price: "20",
      subtotal: "70",
      supplier_name: "Maderas del Norte",
      supplier_phone: "+57 601 555 0100",
      supplier_address: null,
      supplier_url: "https://proveedor.example/roble",
    },
    {
      material_code: "BAD",
      material_name: "Tornillos",
      unit: "unit",
      required_quantity: "10",
      unit_price: "0.1",
      subtotal: "1",
      supplier_name: null,
      supplier_phone: null,
      supplier_address: null,
      supplier_url: "javascript:alert(1)",
    },
  ],
  materials_total: "71",
  time_sheet: [
    {
      operation: "Corte",
      stage: "FABRICATION",
      duration_days: "2",
      start_day: "0",
      end_day: "2",
      on_critical_path: true,
    },
  ],
  total_days: "5",
  delivery_date: "2026-12-30",
  price_breakdown: [{ label: "Materiales", amount: "71.00" }],
  total_price: { amount: "120.00", currency: "USD" },
};

describe("ManufacturingReportView", () => {
  it("shows the cost matrix with the supplier link, the time sheet and the final price", () => {
    render(<ManufacturingReportView report={REPORT} />);
    const link = screen.getByRole("link", { name: "Ver proveedor" });
    expect(link).toHaveAttribute("href", "https://proveedor.example/roble");
    expect(link).toHaveAttribute("rel", "noopener noreferrer");
    expect(screen.getByText("Maderas del Norte")).toBeInTheDocument();
    expect(screen.getByText("Corte")).toBeInTheDocument();
    expect(screen.getByText("Sí")).toBeInTheDocument();
    expect(screen.getByText(/Precio final:/)).toBeInTheDocument();
  });

  it("never renders a non-http supplier link", () => {
    render(<ManufacturingReportView report={REPORT} />);
    const row = screen.getByText("Tornillos").closest("tr") as HTMLElement;
    expect(within(row).queryByRole("link")).toBeNull();
  });
});
