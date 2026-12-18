/** Overall size of a model in millimetres: X length, Y depth, Z height. */
export interface ModelDimensions {
  x: number;
  y: number;
  z: number;
}

function centimetres(mm: number): string {
  const cm = Math.round((mm / 10) * 10) / 10;
  return new Intl.NumberFormat("es-CO", { maximumFractionDigits: 1 }).format(cm);
}

/** "175 × 60 × 74,5 cm" (length × depth × height), or null when the size is unknown or invalid. */
export function formatDimensions(size: ModelDimensions | null | undefined): string | null {
  if (!size) return null;
  const values = [size.x, size.y, size.z];
  if (!values.every((value) => Number.isFinite(value) && value > 0)) return null;
  return `${values.map(centimetres).join(" × ")} cm`;
}

/** The file name offered for a downloaded drawing: plano-<first 8 characters of the id>.pdf */
export function drawingFileName(quotationId: string): string {
  return `plano-${quotationId.slice(0, 8)}.pdf`;
}
