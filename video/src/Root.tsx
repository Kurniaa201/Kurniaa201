import React from "react";
import { Composition } from "remotion";
import { StoicVideo } from "./StoicVideo";
import { Thumbnail } from "./Thumbnail";
import timeline from "./timeline.json";

export const Root: React.FC = () => (
  <>
    <Composition id="StoicVideo" component={StoicVideo} width={1920} height={1080} fps={30}
      durationInFrames={(timeline as any).durationInFrames} />
    <Composition id="Thumbnail" component={Thumbnail as any} width={1920} height={1080} fps={30}
      durationInFrames={1} defaultProps={{ variant: "bb1" }} />
  </>
);
