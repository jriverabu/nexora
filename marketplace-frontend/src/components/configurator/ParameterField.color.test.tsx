import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import type { ProductParameter } from "@/lib/api/types";
import { ParameterField } from "./ParameterField";

const finish = {
  name: "acabado",
  display_name: "Acabado",
  data_type: "ENUM",
  is_required: true,
  options: [
    { value: "roble", label: "Roble" },
    { value: "nogal", label: "Nogal" },
    { value: "blanco", label: "Blanco" },
  ],
} as unknown as ProductParameter;

describe("a finish parameter", () => {
  it("is a group of colour swatches with the current one selected", () => {
    render(
      <ParameterField definition={finish} value="nogal" idPrefix="p" onChange={() => undefined} />,
    );
    expect(screen.getByRole("radiogroup", { name: "Acabado" })).toBeInTheDocument();
    expect(screen.getAllByRole("radio")).toHaveLength(3);
    expect(screen.getByRole("radio", { name: "Nogal" })).toBeChecked();
    expect(screen.getByRole("radio", { name: "Roble" })).not.toBeChecked();
  });

  it("reports the chosen option value", () => {
    const onChange = vi.fn();
    render(<ParameterField definition={finish} value="roble" idPrefix="p" onChange={onChange} />);
    fireEvent.click(screen.getByRole("radio", { name: "Blanco" }));
    expect(onChange).toHaveBeenCalledWith("blanco");
  });

  it("keeps a dropdown for an enum that is not a colour", () => {
    const design = {
      ...finish,
      name: "diseno",
      display_name: "Diseño",
      options: [{ value: "abanico", label: "Abanico" }],
    } as unknown as ProductParameter;
    render(
      <ParameterField
        definition={design}
        value="abanico"
        idPrefix="p"
        onChange={() => undefined}
      />,
    );
    expect(screen.getByRole("combobox", { name: "Diseño" })).toBeInTheDocument();
  });
});
