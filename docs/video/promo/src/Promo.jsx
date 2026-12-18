// Sales video. Every entrance is timed to the narration (public/voz.mp3).
import React, { useState } from "react";
import {
  AbsoluteFill, Audio, Easing, Img, Sequence, continueRender, delayRender, interpolate, spring,
  staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";

export const FPS = 30;
const LEAD = 0.4; // seconds before the voice starts
export const DURATION = Math.round(47.5 * FPS);
const f = (voiceSeconds) => Math.round((voiceSeconds + LEAD) * FPS);

const C = { cobalt: "#2b2fd9", tape: "#ffc400", ink: "#0e1033", paper: "#f4f5fa", model: "#e9ecf6" };
const FONT = "NexoraArchivo, sans-serif";

if (typeof document !== "undefined") {
  const handle = delayRender("font");
  const face = new FontFace("NexoraArchivo", `url(${staticFile("archivo.woff2")})`, {
    weight: "100 900",
    stretch: "62% 125%",
  });
  face.load().then((loaded) => {
    document.fonts.add(loaded);
    continueRender(handle);
  });
}

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" };
const tween = (frame, a, b, from = 0, to = 1, easing = Easing.out(Easing.cubic)) =>
  interpolate(frame, [a, b], [from, to], { ...clamp, easing });
const useSpring = (at, config = { damping: 14, stiffness: 130 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - at, fps, config });
};

const Display = ({ children, size = 120, color = C.ink, style }) => (
  <div style={{ fontFamily: FONT, fontWeight: 850, fontStretch: "122%", fontSize: size, lineHeight: 1.02,
    letterSpacing: "-0.02em", color, ...style }}>{children}</div>
);

// A word or line that rises out of a mask at frame `at`.
const Rise = ({ at, children, style }) => {
  const p = useSpring(at);
  return (
    <div style={{ overflow: "hidden", paddingBottom: 10, ...style }}>
      <div style={{ transform: `translateY(${(1 - p) * 110}%)` }}>{children}</div>
    </div>
  );
};

const Grid = ({ color = "rgba(255,255,255,.07)", speed = 0.6 }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{
      backgroundImage: `linear-gradient(${color} 2px, transparent 2px), linear-gradient(90deg, ${color} 2px, transparent 2px)`,
      backgroundSize: "80px 80px", backgroundPosition: `${-frame * speed}px ${-frame * speed * 0.5}px`,
    }} />
  );
};

// A measuring line that draws itself, the brand's signature element.
const Dimension = ({ at, x, y, length, label, vertical = false, color = C.tape }) => {
  const frame = useCurrentFrame();
  const p = tween(frame, at, at + 22);
  const size = length * p;
  const tick = { position: "absolute", background: color, ...(vertical ? { width: 34, height: 4, left: -15 } : { width: 4, height: 34, top: -15 }) };
  return (
    <div style={{ position: "absolute", left: x, top: y, opacity: p === 0 ? 0 : 1 }}>
      <div style={{ position: "absolute", background: color, ...(vertical ? { width: 4, height: size } : { height: 4, width: size }) }} />
      <div style={tick} />
      <div style={{ ...tick, ...(vertical ? { top: size - 4 } : { left: size - 4 }) }} />
      <div style={{ position: "absolute", fontFamily: FONT, fontWeight: 700, fontSize: 34, color, whiteSpace: "nowrap",
        ...(vertical ? { left: 34, top: size / 2 - 20 } : { left: size / 2 - 50, top: 22 }) }}>{label}</div>
    </div>
  );
};

// Model footage: stills 0..59 turn the product, 60..89 pull it apart.
const Model = ({ name, index, width, style }) => (
  <Img src={staticFile(`${name}/${String(Math.round(Math.max(0, Math.min(89, index)))).padStart(3, "0")}.png`)}
    style={{ width, display: "block", borderRadius: 28, ...style }} />
);

const Scene = ({ from, to, children }) => (
  <Sequence from={from} durationInFrames={to - from} layout="none">
    <Local from={from}>{children}</Local>
  </Sequence>
);
// Children keep using video-wide frame numbers.
const FrameContext = React.createContext(0);
const Local = ({ from, children }) => <FrameContext.Provider value={from}>{children}</FrameContext.Provider>;
const useAbs = () => useCurrentFrame() + React.useContext(FrameContext);
const rel = (abs, from) => abs - from;

// ---------------------------------------------------------------- 1. the question
const Question = () => {
  const frame = useCurrentFrame();
  const bubbles = [
    { at: f(4.9), text: "Preguntar", x: 180 },
    { at: f(5.98), text: "Esperar", x: 720 },
    { at: f(7.02), text: "Volver a preguntar", x: 1150 },
  ];
  const shift = tween(frame, f(4.1), f(4.7), 0, -170, Easing.inOut(Easing.cubic));
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <Grid />
      <AbsoluteFill style={{ padding: "210px 180px", transform: `translateY(${shift}px)` }}>
        <Rise at={f(0)}><Display color="white" size={150}>¿Cuánto cuesta</Display></Rise>
        <Rise at={f(1.2)}><Display color="white" size={150}>un mueble hecho</Display></Rise>
        <Rise at={f(2.6)}><Display color={C.tape} size={150}>a tu medida?</Display></Rise>
      </AbsoluteFill>
      <Dimension at={f(2.9)} x={180} y={730 + shift} length={1080} label="a tu medida" />
      {bubbles.map((b, i) => <Bubble key={b.text} {...b} tilt={i % 2 ? 3 : -3} />)}
    </AbsoluteFill>
  );
};
const Bubble = ({ at, text, x, tilt }) => {
  const p = useSpring(at, { damping: 11, stiffness: 160 });
  return (
    <div style={{ position: "absolute", left: x, top: 760, transform: `scale(${p}) rotate(${tilt}deg)`,
      background: "white", borderRadius: "40px 40px 40px 8px", padding: "34px 48px", boxShadow: "0 30px 60px rgba(0,0,0,.35)" }}>
      <Display size={52}>{text}…</Display>
    </div>
  );
};

// ---------------------------------------------------------------- 2. the answer
const Answer = () => {
  const frame = useAbs();
  const start = f(9.1);
  const wipe = tween(frame, start, start + 14, 0, 1, Easing.inOut(Easing.cubic));
  const shot = tween(frame, f(10.3), f(11.6));
  return (
    <AbsoluteFill style={{ background: C.tape, clipPath: `circle(${wipe * 150}% at 18% 88%)` }}>
      <AbsoluteFill style={{ padding: "150px 140px" }}>
        <Img src={staticFile("logo-horizontal.svg")} style={{ width: 430, transform: `scale(${useSpringAbs(f(9.55))})`, transformOrigin: "left" }} />
        <div style={{ height: 90 }} />
        <RiseAbs at={f(10.5)}><Display size={118}>Lo sabes</Display></RiseAbs>
        <RiseAbs at={f(11.13)}><Display size={118} color={C.cobalt}>hoy mismo.</Display></RiseAbs>
      </AbsoluteFill>
      <div style={{ position: "absolute", right: -130 - frame * 0.15, top: 190, perspective: 1800, opacity: shot }}>
        <Img src={staticFile("hero.png")} style={{ width: 1130, borderRadius: 24, boxShadow: "0 60px 120px rgba(14,16,51,.45)",
          transform: `translateX(${(1 - shot) * 500}px) rotateY(-20deg) rotateX(6deg)` }} />
      </div>
    </AbsoluteFill>
  );
};
const useSpringAbs = (at, config = { damping: 13, stiffness: 120 }) => {
  const frame = useAbs();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - at, fps, config });
};
const RiseAbs = ({ at, children }) => {
  const p = useSpringAbs(at);
  return (
    <div style={{ overflow: "hidden", paddingBottom: 10 }}>
      <div style={{ transform: `translateY(${(1 - p) * 110}%)` }}>{children}</div>
    </div>
  );
};

// ---------------------------------------------------------------- 3. the catalog
const CARDS = [
  { name: "caja", label: "Cajas musicales", at: f(14.1) },
  { name: "escritorio", label: "Muebles de estudio", at: f(15.65) },
  { name: "mesa", label: "Muebles de exterior", at: f(17.1) },
  { name: "dron", label: "Chasis de dron", at: f(18.4) },
];
const Catalog = () => {
  const frame = useAbs();
  return (
    <AbsoluteFill style={{ background: C.cobalt }}>
      <Grid />
      <div style={{ position: "absolute", left: 100, top: 100 }}>
        <RiseAbs at={f(13.3)}><Display size={140} color="white">Elige.</Display></RiseAbs>
      </div>
      <div style={{ position: "absolute", left: 100, right: 100, top: 360, display: "flex", gap: 32 }}>
        {CARDS.map((card, i) => <Card key={card.name} {...card} frame={frame} odd={i % 2} />)}
      </div>
    </AbsoluteFill>
  );
};
const Card = ({ name, label, at, frame, odd }) => {
  const p = useSpringAbs(at);
  return (
    <div style={{ width: 406, background: "white", borderRadius: 34, overflow: "hidden",
      transform: `translateY(${(1 - p) * 800 + odd * 60}px) rotate(${(1 - p) * (odd ? 12 : -12)}deg)`,
      boxShadow: "0 40px 80px rgba(0,0,0,.3)" }}>
      <div style={{ height: 420, overflow: "hidden", background: C.model, position: "relative" }}>
        <Model name={name} index={(frame - at) * 0.7} width={620} style={{ marginLeft: -107, marginTop: -40, borderRadius: 0 }} />
      </div>
      <div style={{ padding: "30px 32px 38px", height: 150 }}><Display size={38}>{label}</Display></div>
    </div>
  );
};

// ---------------------------------------------------------------- 4. make it yours
const Configure = () => {
  const frame = useAbs();
  const width = tween(frame, f(21.0), f(22.8), 100, 180, Easing.inOut(Easing.cubic));
  const depth = tween(frame, f(21.6), f(23.0), 50, 80, Easing.inOut(Easing.cubic));
  const index = interpolate(frame, [f(20.9), f(23.2), f(25.4), f(27.2)], [0, 45, 59, 82], clamp);
  const zoom = tween(frame, f(20.9), f(27.9), 1, 1.09, Easing.linear);
  return (
    <AbsoluteFill style={{ background: C.model }}>
      <div style={{ position: "absolute", left: 640, top: 40, width: 1280, height: 1000, overflow: "hidden" }}>
        <Model name="escritorio" index={index} width={1420} style={{ marginLeft: -70, transform: `scale(${zoom})`, borderRadius: 0 }} />
      </div>
      <div style={{ position: "absolute", left: 110, top: 130, width: 640 }}>
        <RiseAbs at={f(20.9)}><Display size={100}>Ajústalo a</Display></RiseAbs>
        <RiseAbs at={f(21.6)}><Display size={100} color={C.cobalt}>tu espacio.</Display></RiseAbs>
        <div style={{ height: 70 }} />
        <Slider label="Ancho" value={width} min={80} max={200} at={f(21.2)} />
        <Slider label="Fondo" value={depth} min={40} max={100} at={f(21.5)} />
        <div style={{ height: 60 }} />
        <RiseAbs at={f(23.1)}><Display size={60}>Míralo en 3D</Display></RiseAbs>
        <RiseAbs at={f(24.9)}><Display size={60} color={C.cobalt}>antes de pagar.</Display></RiseAbs>
      </div>
    </AbsoluteFill>
  );
};
const Slider = ({ label, value, min, max, at }) => {
  const p = useSpringAbs(at);
  const t = (value - min) / (max - min);
  return (
    <div style={{ opacity: p, transform: `translateX(${(1 - p) * -80}px)`, background: "white", borderRadius: 24,
      padding: "24px 34px 34px", marginBottom: 24, width: 520, fontFamily: FONT, color: C.ink }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 34, fontWeight: 700 }}>
        <span>{label}</span><span>{Math.round(value)} cm</span>
      </div>
      <div style={{ height: 10, background: "#d5d8e8", borderRadius: 5, marginTop: 24, position: "relative" }}>
        <div style={{ width: `${t * 100}%`, height: 10, background: C.cobalt, borderRadius: 5 }} />
        <div style={{ position: "absolute", left: `calc(${t * 100}% - 18px)`, top: -13, width: 36, height: 36, borderRadius: 18, background: C.tape, border: `5px solid ${C.ink}`, boxSizing: "border-box" }} />
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- 5. the answer in your inbox
const Quote = () => {
  const price = useSpringAbs(f(28.9));
  const date = useSpringAbs(f(30.85));
  const plan = useSpringAbs(f(32.25));
  const mail = useSpringAbs(f(33.5), { damping: 10, stiffness: 160 });
  const drift = (useAbs() - f(27.9)) * 0.12;
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <Grid />
      <div style={{ position: "absolute", left: 100, top: 80 }}>
        <RiseAbs at={f(27.9)}><Display size={100} color="white">En minutos, todo claro.</Display></RiseAbs>
      </div>
      <Img src={staticFile("precio.png")} style={{ position: "absolute", left: 100, top: 290 - drift, width: 860, borderRadius: 26,
        opacity: price, transform: `translateY(${(1 - price) * 500}px) rotate(-2deg)`, boxShadow: "0 50px 90px rgba(0,0,0,.5)" }} />
      <Img src={staticFile("plano.png")} style={{ position: "absolute", left: 880, top: 300 + drift, width: 960, borderRadius: 14,
        opacity: plan, transform: `translateX(${(1 - plan) * 900}px) rotate(${3 + (1 - plan) * 20}deg)`, boxShadow: "0 50px 90px rgba(0,0,0,.55)" }} />
      <div style={{ position: "absolute", left: 620, top: 860, background: C.tape, borderRadius: 22, padding: "26px 40px",
        transform: `scale(${date}) rotate(-3deg)` }}>
        <Display size={46}>Con fecha de entrega</Display>
      </div>
      <div style={{ position: "absolute", right: 90, top: 890, background: C.cobalt, borderRadius: 60, padding: "24px 44px",
        transform: `scale(${mail})` }}>
        <Display size={40} color="white">Directo a tu correo ✉</Display>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 6. one click, then it gets built
const Confirm = () => {
  const frame = useAbs();
  const click = f(37.62);
  const button = useSpringAbs(f(36.6));
  const travel = tween(frame, f(36.7), click, 0, 1, Easing.inOut(Easing.cubic));
  const pressed = frame >= click && frame < click + 6;
  const done = frame >= click + 4;
  const ring = tween(frame, click, click + 24);
  const assemble = tween(frame, f(38.35), f(40.3), 89, 60, Easing.inOut(Easing.cubic));
  const stage = tween(frame, f(38.2), f(38.8), 0, 1, Easing.inOut(Easing.cubic));
  return (
    <AbsoluteFill style={{ background: C.paper }}>
      <div style={{ position: "absolute", inset: 0, opacity: 1 - stage, display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 200 }}>
        <RiseAbs at={f(35.45)}><Display size={150}>¿Te convence?</Display></RiseAbs>
        <div style={{ position: "relative", marginTop: 130, transform: `scale(${button * (pressed ? 0.94 : 1)})` }}>
          <div style={{ position: "absolute", inset: -ring * 90, borderRadius: 80, border: `6px solid ${C.tape}`, opacity: done ? 1 - ring : 0 }} />
          <div style={{ background: done ? "#0b6b48" : C.cobalt, borderRadius: 34, padding: "46px 90px" }}>
            <Display size={70} color="white">{done ? "✓ Pedido confirmado" : "Confirmar pedido"}</Display>
          </div>
        </div>
        <svg width="90" height="90" viewBox="0 0 24 24" style={{ position: "absolute", left: 1500 - travel * 420, top: 1040 - travel * 420, opacity: button }}>
          <path d="M4 2l16 9-7 2-3 7z" fill={C.ink} stroke="white" strokeWidth="1.4" />
        </svg>
      </div>
      <div style={{ position: "absolute", inset: 0, opacity: stage, background: C.model }}>
        <div style={{ position: "absolute", left: 720, top: 30, width: 1200, height: 1050, overflow: "hidden" }}>
          <Model name="caja" index={assemble} width={1340} style={{ marginLeft: -70, borderRadius: 0 }} />
        </div>
        <div style={{ position: "absolute", left: 120, top: 360 }}>
          <RiseAbs at={f(38.4)}><Display size={120}>Y lo</Display></RiseAbs>
          <RiseAbs at={f(38.7)}><Display size={120}>ponemos en</Display></RiseAbs>
          <RiseAbs at={f(39.2)}><Display size={120} color={C.cobalt}>fabricación.</Display></RiseAbs>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 7. signature
const Signature = ({ url }) => {
  const frame = useAbs();
  const wipe = tween(frame, f(40.9), f(41.4), 0, 1, Easing.inOut(Easing.cubic));
  const logo = useSpringAbs(f(41.33));
  const cta = useSpringAbs(f(43.9));
  return (
    <AbsoluteFill style={{ background: C.ink, clipPath: `inset(0 0 0 ${(1 - wipe) * 100}%)` }}>
      <Grid />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ background: "white", borderRadius: 44, padding: "50px 80px", transform: `scale(${logo})` }}>
          <Img src={staticFile("logo-horizontal.svg")} style={{ width: 760, display: "block" }} />
        </div>
        <div style={{ height: 60 }} />
        <RiseAbs at={f(42.8)}><Display size={84} color="white">La medida es la marca.</Display></RiseAbs>
        <div style={{ marginTop: 56, background: C.tape, borderRadius: 24, padding: "30px 60px", transform: `scale(${cta})` }}>
          <Display size={46}>{url ? `Cotiza hoy en ${url}` : "Cotiza hoy tu producto"}</Display>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Promo = ({ url }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <Scene from={0} to={f(9.6)}><Question /></Scene>
      <Scene from={f(9.1)} to={f(13.25)}><Answer /></Scene>
      <Scene from={f(13.25)} to={f(20.8)}><Catalog /></Scene>
      <Scene from={f(20.8)} to={f(27.8)}><Configure /></Scene>
      <Scene from={f(27.8)} to={f(35.35)}><Quote /></Scene>
      <Scene from={f(35.35)} to={f(41.4)}><Confirm /></Scene>
      <Scene from={f(40.9)} to={DURATION}><Signature url={url} /></Scene>
      <Sequence from={Math.round(LEAD * FPS)}><Audio src={staticFile("voz.mp3")} /></Sequence>
      <Audio src={staticFile("musica.wav")} volume={0.22} />
      <AbsoluteFill style={{ background: C.ink, opacity: tween(frame, DURATION - 14, DURATION - 1, 0, 1) }} />
    </AbsoluteFill>
  );
};
