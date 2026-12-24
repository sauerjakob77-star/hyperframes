import React from "react";
import { Composition, registerRoot } from "remotion";
import { LakeShort, LAKE_FRAMES } from "./videos/lake/LakeShort";

const Root: React.FC = () => (
  <Composition
    id="LakeShort"
    component={LakeShort}
    durationInFrames={LAKE_FRAMES}
    fps={30}
    width={1080}
    height={1920}
  />
);
registerRoot(Root);
