import React from "react";
import { Composition, registerRoot } from "remotion";
import { LakeCover } from "./videos/lake/Cover";
import { COVER_FRAMES } from "./videos/lake/shots";
import { LakeShort, LAKE_FRAMES } from "./videos/lake/LakeShort";

const video = { durationInFrames: LAKE_FRAMES, fps: 30, width: 1080, height: 1920 };
const Root: React.FC = () => (
  <>
    <Composition id="LakeShort" component={LakeShort} {...video} />
    <Composition id="LakeCover" component={LakeCover} {...video} durationInFrames={COVER_FRAMES} />
  </>
);
registerRoot(Root);
