import {
  PIECE_A,
  PIECE_B,
  PIECE_B_OFFSET,
  WORDMARK_PATH,
  WORDMARK_WIDTH,
} from "@/components/ui/logo-paths";

// The mark is a joint: two pieces that together read as an N. CSS pulls them apart on hover.
const SYMBOL_SIDE = 50;

interface LogoSymbolProps {
  className?: string;
  /** Rendered side in px; CSS may override it. */
  size?: number;
}

interface LogoHorizontalProps {
  className?: string;
  /** Rendered height in px; width keeps the viewBox aspect ratio. */
  height?: number;
}

function SymbolShapes() {
  return (
    <>
      <path className="nx-a" d={PIECE_A} />
      <g className="nx-b">
        <path d={PIECE_B} transform={`translate(0 ${PIECE_B_OFFSET})`} />
      </g>
    </>
  );
}

export function LogoSymbol({ className, size = 40 }: LogoSymbolProps) {
  return (
    <svg
      className={["nx-logo", className].filter(Boolean).join(" ")}
      viewBox={`0 0 48 ${SYMBOL_SIDE}`}
      width={size}
      height={size}
      aria-hidden="true"
      focusable="false"
    >
      <SymbolShapes />
    </svg>
  );
}

export function LogoHorizontal({ className, height = 32 }: LogoHorizontalProps) {
  return (
    <svg
      className={["nx-logo", className].filter(Boolean).join(" ")}
      viewBox={`0 0 ${WORDMARK_WIDTH} ${SYMBOL_SIDE}`}
      width={(height * WORDMARK_WIDTH) / SYMBOL_SIDE}
      height={height}
      aria-hidden="true"
      focusable="false"
    >
      <SymbolShapes />
      <path className="nx-word" d={WORDMARK_PATH} />
    </svg>
  );
}
