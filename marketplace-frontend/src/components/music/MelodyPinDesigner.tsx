"use client";
import dynamic from "next/dynamic";
import { useMemo, useState } from "react";
import { Button } from "@/components/ui/Button";
import {
  COMB_NOTES,
  DEFAULT_CYLINDER,
  EXAMPLE_MELODIES,
  type CylinderSpec,
  designCylinder,
  pinsToCsv,
} from "@/lib/music/melody";

// Loaded on demand: Three.js must stay out of the initial JavaScript of the product page.
const CylinderView = dynamic(() => import("./CylinderView").then((module) => module.CylinderView), {
  ssr: false,
});

const EXAMPLE_NAMES = Object.keys(EXAMPLE_MELODIES);

/** Web algorithm of the music box: a melody typed by the customer becomes the pins of the 3D cylinder. */
export function MelodyPinDesigner() {
  const [text, setText] = useState(Object.values(EXAMPLE_MELODIES)[0] ?? "C4 D4 E4");
  const [bpm, setBpm] = useState(100);
  const [diameter, setDiameter] = useState(DEFAULT_CYLINDER.diameterMm);
  const cylinder: CylinderSpec = useMemo(
    () => ({ ...DEFAULT_CYLINDER, diameterMm: diameter }),
    [diameter],
  );
  const design = useMemo(() => designCylinder(text, bpm, cylinder), [text, bpm, cylinder]);

  const download = () => {
    const blob = new Blob([pinsToCsv(design.pins)], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "pines-cilindro.csv";
    link.click();
    URL.revokeObjectURL(url);
  };

  const width = 520;
  const rowHeight = 12;
  const height = COMB_NOTES.length * rowHeight + 16;
  return (
    <section className="melody-designer stack" aria-labelledby="melody-title">
      <h2 id="melody-title">Tu melodía en el cilindro</h2>
      <p className="muted">
        Escribe las notas separadas por espacios (C4, Re4, Sol4…). <code>:2</code> alarga la nota en pasos
        y <code>-</code> es un silencio. El peine tiene {COMB_NOTES.length} láminas en Do mayor (de C4 a
        F6). La posición de cada pin sale de la lámina (a lo largo del cilindro) y del instante de la nota
        (el ángulo).
      </p>
      <label className="melody-field">
        <span>Melodía</span>
        <textarea
          value={text}
          rows={3}
          onChange={(e) => setText(e.target.value)}
          aria-label="Melodía"
        />
      </label>
      <div className="melody-controls">
        <label>
          Ejemplos{" "}
          <select
            aria-label="Melodías de ejemplo"
            value=""
            onChange={(e) => setText(EXAMPLE_MELODIES[e.target.value] ?? text)}
          >
            <option value="">Elegir…</option>
            {EXAMPLE_NAMES.map((name) => (
              <option key={name} value={name}>
                {name}
              </option>
            ))}
          </select>
        </label>
        <label>
          Tempo (pulsos/min){" "}
          <input
            type="number"
            min={20}
            max={240}
            value={bpm}
            onChange={(e) => setBpm(Number(e.target.value) || 100)}
          />
        </label>
        <label>
          Diámetro del cilindro (mm){" "}
          <input
            type="number"
            min={15}
            max={60}
            value={diameter}
            onChange={(e) => setDiameter(Math.max(15, Math.min(60, Number(e.target.value) || 26)))}
          />
        </label>
      </div>
      {design.errors.length > 0 ? (
        <ul className="melody-errors" role="alert">
          {design.errors.map((m) => (
            <li key={m}>{m}</li>
          ))}
        </ul>
      ) : null}
      {design.warnings.length > 0 ? (
        <ul className="melody-warnings">
          {design.warnings.map((m) => (
            <li key={m}>{m}</li>
          ))}
        </ul>
      ) : null}
      {design.pins.length > 0 ? (
        <>
          <p>
            <strong>{design.pins.length} pines</strong> en {design.totalSteps} pasos; el cilindro da una
            vuelta cada {design.revolutionSeconds.toFixed(1)} s.
          </p>
          <CylinderView pins={design.pins} cylinder={cylinder} />
          <svg
            className="melody-roll"
            viewBox={`0 0 ${width} ${height}`}
            role="img"
            aria-label="Cilindro desenrollado: una fila por lámina y el tiempo de izquierda a derecha"
          >
            {COMB_NOTES.map((note, i) => (
              <g key={note}>
                <line x1={36} x2={width - 4} y1={8 + i * rowHeight} y2={8 + i * rowHeight} stroke="currentColor" opacity={0.15} />
                <text x={2} y={12 + i * rowHeight} fontSize={8} fill="currentColor">
                  {note}
                </text>
              </g>
            ))}
            {design.pins.map((p, i) => (
              <circle
                key={`${p.step}-${i}`}
                cx={36 + (p.angleDeg / 360) * (width - 44)}
                cy={8 + p.tooth * rowHeight}
                r={3}
                fill="var(--color-primary, #b7791f)"
              />
            ))}
          </svg>
          <div>
            <Button variant="secondary" onClick={download}>
              Descargar tabla de pines (CSV)
            </Button>
          </div>
          <details>
            <summary>Ver posiciones de los pines</summary>
            <table className="melody-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Nota</th>
                  <th>Lámina</th>
                  <th>Ángulo (°)</th>
                  <th>Posición axial (mm)</th>
                  <th>Arco (mm)</th>
                </tr>
              </thead>
              <tbody>
                {design.pins.map((p, i) => (
                  <tr key={`${p.step}-${i}`}>
                    <td>{i + 1}</td>
                    <td>{p.note}</td>
                    <td>{p.tooth + 1}</td>
                    <td>{p.angleDeg.toFixed(1)}</td>
                    <td>{p.axialMm.toFixed(2)}</td>
                    <td>{p.arcMm.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </details>
        </>
      ) : null}
    </section>
  );
}
