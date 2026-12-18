"use client";

import { useState } from "react";

// Illustration for the home page: a study table drawn in isometric view that redraws with its
// dimension lines when the visitor moves the measures. It does not call the API.

const COS = Math.cos(Math.PI / 6);
const SIN = 0.5;
const TOP = 7;
const LEG = 8;
const HEIGHT = 76;

type Point = [number, number, number];

function project([x, y, z]: Point): string {
  return `${((x - y) * COS).toFixed(1)},${((x + y) * SIN - z).toFixed(1)}`;
}

function Block({ at, size, tone }: { at: Point; size: Point; tone: "top" | "wood" | "steel" }) {
  const [x, y, z] = at;
  const [dx, dy, dz] = size;
  const face = (points: Point[], side: string) => (
    <polygon className={`bench-face bench-${tone}-${side}`} points={points.map(project).join(" ")} />
  );
  return (
    <g>
      {face(
        [
          [x + dx, y, z],
          [x + dx, y + dy, z],
          [x + dx, y + dy, z + dz],
          [x + dx, y, z + dz],
        ],
        "side",
      )}
      {face(
        [
          [x, y + dy, z],
          [x + dx, y + dy, z],
          [x + dx, y + dy, z + dz],
          [x, y + dy, z + dz],
        ],
        "front",
      )}
      {face(
        [
          [x, y, z + dz],
          [x + dx, y, z + dz],
          [x + dx, y + dy, z + dz],
          [x, y + dy, z + dz],
        ],
        "up",
      )}
    </g>
  );
}

/** Dimension line with end ticks and its value, as on a technical drawing. */
function Cota({
  from,
  to,
  tick,
  label,
  anchor = "middle",
}: {
  from: Point;
  to: Point;
  tick: Point;
  label: string;
  anchor?: "start" | "middle" | "end";
}) {
  const end = (point: Point, sign: number): Point => [
    point[0] + tick[0] * sign,
    point[1] + tick[1] * sign,
    point[2] + tick[2] * sign,
  ];
  const [a, b] = [project(from), project(to)];
  const [ax, ay] = a.split(",").map(Number);
  const [bx, by] = b.split(",").map(Number);
  const textX = (ax! + bx!) / 2 + (anchor === "end" ? -8 : anchor === "start" ? 8 : 0);
  const textY = (ay! + by!) / 2 + (anchor === "middle" ? 17 : 4);
  return (
    <g className="bench-cota">
      <polyline points={`${a} ${b}`} />
      <polyline points={`${project(end(from, -1))} ${project(end(from, 1))}`} />
      <polyline points={`${project(end(to, -1))} ${project(end(to, 1))}`} />
      <text x={textX} y={textY} textAnchor={anchor}>
        {label}
      </text>
    </g>
  );
}

function Measure({
  label,
  value,
  min,
  max,
  unit,
  onChange,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  unit: string;
  onChange: (value: number) => void;
}) {
  return (
    <label className="bench-measure">
      <span className="bench-measure-name">{label}</span>
      <input
        type="range"
        min={min}
        max={max}
        value={value}
        onChange={(event) => onChange(Number(event.target.value))}
      />
      <span className="bench-measure-value">
        {value} {unit}
      </span>
    </label>
  );
}

export function ParametricBench() {
  const [length, setLength] = useState(160);
  const [width, setWidth] = useState(80);
  const [spread, setSpread] = useState(0);
  const lift = spread * 0.55;
  const out = spread * 0.3;
  const legs: Point[] = [
    [6, 6, 0],
    [length - LEG - 6, 6, 0],
    [6, width - LEG - 6, 0],
    [length - LEG - 6, width - LEG - 6, 0],
  ];
  return (
    <figure className="bench">
      <svg
        viewBox="-165 -170 360 285"
        role="img"
        aria-label={`Dibujo de una mesa de ${length} por ${width} centímetros`}
      >
        {legs.map(([x, y, z], index) => (
          <Block
            key={index}
            tone="steel"
            at={[x + (index % 2 ? out : -out) - length / 2, y + (index > 1 ? out : -out) - width / 2, z]}
            size={[LEG, LEG, HEIGHT - TOP]}
          />
        ))}
        <Block
          tone="wood"
          at={[14 - length / 2, width / 2 - 16 - width / 2, 22 + lift * 0.4]}
          size={[length - 28, 6, 14]}
        />
        <Block tone="top" at={[-length / 2, -width / 2, HEIGHT - TOP + lift]} size={[length, width, TOP]} />
        <Cota
          from={[-length / 2, width / 2 + 26 + out, 0]}
          to={[length / 2, width / 2 + 26 + out, 0]}
          tick={[0, 7, 0]}
          label={`${length} cm`}
          anchor="end"
        />
        <Cota
          from={[length / 2 + 26 + out, -width / 2, 0]}
          to={[length / 2 + 26 + out, width / 2, 0]}
          tick={[7, 0, 0]}
          label={`${width} cm`}
          anchor="start"
        />
      </svg>
      <figcaption className="bench-controls">
        <p>Mueve las medidas: el plano se redibuja contigo.</p>
        <Measure label="Largo" unit="cm" min={120} max={220} value={length} onChange={setLength} />
        <Measure label="Ancho" unit="cm" min={60} max={120} value={width} onChange={setWidth} />
        <Measure label="Despiece" unit="%" min={0} max={100} value={spread} onChange={setSpread} />
      </figcaption>
    </figure>
  );
}
