import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

vi.mock("./CylinderView", () => ({ CylinderView: () => <div data-testid="cylinder" /> }));

import { MelodyPinDesigner } from "./MelodyPinDesigner";

describe("MelodyPinDesigner", () => {
  it("shows the pins of the default melody and the CSV button", async () => {
    render(<MelodyPinDesigner />);
    expect(screen.getByText(/pines/, { selector: "strong" })).toBeInTheDocument();
    expect(await screen.findByTestId("cylinder")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Descargar tabla de pines/ })).toBeInTheDocument();
  });

  it("reports a note that the comb does not have", async () => {
    render(<MelodyPinDesigner />);
    const box = screen.getByLabelText("Melodía");
    await userEvent.clear(box);
    await userEvent.type(box, "C4 C#4");
    expect(await screen.findByRole("alert")).toHaveTextContent("no está en el peine");
  });
});
