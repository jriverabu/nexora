import React from "react";
import { Composition, registerRoot } from "remotion";
import { Promo, FPS, DURATION } from "./Promo.jsx";

registerRoot(() => (
  <Composition
    id="Promo"
    component={Promo}
    fps={FPS}
    width={1920}
    height={1080}
    durationInFrames={DURATION}
    // Pass --props='{"url":"..."}' once the public address exists.
    defaultProps={{ url: "nexora-five-vert.vercel.app" }}
  />
));
