import React from "react";
import { Composition } from "remotion";
import { SelfTest } from "./selftest/SelfTest";
import { Marsinah, MARSINAH_DURATION } from "./videos/marsinah/Video";
// VIDEO-REGISTRY: Claude adds one <Composition> per video below (id = slug in PascalCase, duration from timeline.json).
export const Root: React.FC = () => <>
  <Composition id="SelfTest" component={SelfTest} width={1920} height={1080} fps={30} durationInFrames={120} />
  <Composition id="Marsinah" component={Marsinah} width={1920} height={1080} fps={30} durationInFrames={Math.ceil(MARSINAH_DURATION * 30)} />
</>;
