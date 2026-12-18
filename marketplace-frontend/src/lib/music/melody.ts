/**
 * Melody -> pin positions of the music box cylinder.
 *
 * The comb has 18 teeth tuned to the C major scale (C4 to F6). The cylinder turns once per melody: a pin
 * at (tooth, angle) plucks that tooth when the cylinder reaches that angle. The axial position of a pin
 * follows its tooth and its angle follows the start time of the note inside one revolution.
 */

export const COMB_NOTES = [
  "C4", "D4", "E4", "F4", "G4", "A4", "B4",
  "C5", "D5", "E5", "F5", "G5", "A5", "B5",
  "C6", "D6", "E6", "F6",
] as const;

/** Spanish solfege names accepted next to the letter names. */
const SOLFEGE: Record<string, string> = { DO: "C", RE: "D", MI: "E", FA: "F", SOL: "G", LA: "A", SI: "B" };

/** Default length of a note, in steps (a step is a quarter of a beat): one beat. */
export const DEFAULT_STEPS = 4;

export interface CylinderSpec {
  diameterMm: number;
  lengthMm: number;
  /** Free length at each end of the cylinder (mm). */
  marginMm: number;
  pinDiameterMm: number;
}

export const DEFAULT_CYLINDER: CylinderSpec = {
  diameterMm: 26,
  lengthMm: 60,
  marginMm: 4,
  pinDiameterMm: 1,
};

export interface ParsedNote {
  /** Index of the comb tooth, or null for a rest. */
  tooth: number | null;
  name: string;
  startStep: number;
  steps: number;
}

export interface Pin {
  note: string;
  tooth: number;
  step: number;
  angleDeg: number;
  /** Position along the cylinder axis, from its first end (mm). */
  axialMm: number;
  /** Arc length from the origin mark, along the surface (mm). */
  arcMm: number;
}

export interface MelodyDesign {
  notes: ParsedNote[];
  pins: Pin[];
  totalSteps: number;
  /** Seconds the cylinder takes for one revolution at the given tempo. */
  revolutionSeconds: number;
  errors: string[];
  warnings: string[];
}

export function toothOf(name: string): number {
  return COMB_NOTES.indexOf(name as (typeof COMB_NOTES)[number]);
}

/** "do4", "DO 4", "c4" -> "C4"; null when it is not a note name. */
function normalizeName(token: string): string | null {
  const m = /^(do|re|mi|fa|sol|la|si|[a-g])([#b]?)(\d)$/i.exec(token);
  if (!m) return null;
  const letter = (m[1] ?? "").toUpperCase();
  const base = SOLFEGE[letter] ?? letter;
  return `${base}${m[2] ?? ""}${m[3] ?? ""}`;
}

/**
 * Text -> notes. Tokens are separated by spaces or commas: `C4` (one beat), `C4:2` (2 steps), `-` or `-:4`
 * (rest). Notes can use letters (C D E F G A B) or Spanish names (Do Re Mi Fa Sol La Si) plus the octave.
 */
export function parseMelody(text: string): { notes: ParsedNote[]; errors: string[] } {
  const notes: ParsedNote[] = [];
  const errors: string[] = [];
  let cursor = 0;
  const tokens = text.split(/[\s,;]+/).filter(Boolean);
  for (const token of tokens) {
    const [rawName = "", rawSteps] = token.split(":");
    let steps = DEFAULT_STEPS;
    if (rawSteps !== undefined) {
      steps = Number(rawSteps);
      if (!Number.isInteger(steps) || steps < 1 || steps > 64) {
        errors.push(`La duración de «${token}» debe ser un entero entre 1 y 64 pasos.`);
        continue;
      }
    }
    if (rawName === "-" || rawName === "_" || rawName === ".") {
      notes.push({ tooth: null, name: "silencio", startStep: cursor, steps });
      cursor += steps;
      continue;
    }
    const name = normalizeName(rawName);
    if (name === null) {
      errors.push(`«${token}» no es una nota válida (ejemplo: C4, Sol4, C4:2 o - para un silencio).`);
      continue;
    }
    const tooth = toothOf(name);
    if (tooth < 0) {
      errors.push(
        `La nota ${name} no está en el peine: tiene 18 láminas en Do mayor, de C4 a F6, sin sostenidos ni bemoles.`,
      );
      continue;
    }
    notes.push({ tooth, name, startStep: cursor, steps });
    cursor += steps;
  }
  if (tokens.length === 0) errors.push("Escribe al menos una nota.");
  return { notes, errors };
}

/** Pins of the cylinder for the parsed notes. */
export function designCylinder(
  text: string,
  bpm: number,
  cylinder: CylinderSpec = DEFAULT_CYLINDER,
): MelodyDesign {
  const { notes, errors } = parseMelody(text);
  const warnings: string[] = [];
  const totalSteps = notes.reduce((sum, n) => sum + n.steps, 0);
  const secondsPerStep = 60 / (Math.max(20, Math.min(240, bpm)) * 4);
  const pins: Pin[] = [];
  if (totalSteps > 0) {
    const pitch = (cylinder.lengthMm - 2 * cylinder.marginMm) / (COMB_NOTES.length - 1);
    const circumference = Math.PI * cylinder.diameterMm;
    for (const n of notes) {
      if (n.tooth === null) continue;
      const angleDeg = (360 * n.startStep) / totalSteps;
      pins.push({
        note: n.name,
        tooth: n.tooth,
        step: n.startStep,
        angleDeg,
        axialMm: cylinder.marginMm + n.tooth * pitch,
        arcMm: (angleDeg / 360) * circumference,
      });
    }
    // Two pins of the same tooth closer than two pin diameters would touch each other.
    const minArc = 2 * cylinder.pinDiameterMm;
    const byTooth = new Map<number, Pin[]>();
    for (const p of pins) byTooth.set(p.tooth, [...(byTooth.get(p.tooth) ?? []), p]);
    for (const [tooth, list] of byTooth) {
      const sorted = [...list].sort((a, b) => a.arcMm - b.arcMm);
      for (let i = 0; i < sorted.length; i++) {
        const current = sorted[i];
        const next = sorted[(i + 1) % sorted.length];
        if (sorted.length < 2 || !current || !next) break;
        const gap = (next.arcMm - current.arcMm + circumference) % circumference;
        if (gap < minArc) {
          warnings.push(
            `Dos pines de ${COMB_NOTES[tooth]} quedan a ${gap.toFixed(1)} mm: alarga la melodía o usa un cilindro más grande.`,
          );
          break;
        }
      }
    }
  }
  return {
    notes,
    pins,
    totalSteps,
    revolutionSeconds: totalSteps * secondsPerStep,
    errors,
    warnings,
  };
}

/** CSV with one row per pin, ready for the micro-machining sheet. */
export function pinsToCsv(pins: readonly Pin[]): string {
  const rows = pins.map((p, i) =>
    [i + 1, p.note, p.tooth + 1, p.step, p.angleDeg.toFixed(2), p.axialMm.toFixed(2), p.arcMm.toFixed(2)].join(","),
  );
  return ["pin,nota,lamina,paso,angulo_grados,posicion_axial_mm,arco_mm", ...rows].join("\n") + "\n";
}

/** Public-domain demo tunes. */
export const EXAMPLE_MELODIES: Record<string, string> = {
  "Himno a la alegría": "E4 E4 F4 G4 G4 F4 E4 D4 C4 C4 D4 E4 E4:6 D4:2 D4:8",
  "Estrellita": "C4 C4 G4 G4 A4 A4 G4:8 F4 F4 E4 E4 D4 D4 C4:8",
  "Para Elisa": "E5:2 D5:2 E5:2 D5:2 E5:2 B4:2 D5:2 C5:2 A4:6",
};
