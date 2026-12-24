// Cover: any frame of the film without captions, plus a short title inside the 3:4 area of the profile grid.
import React from "react";
import { AbsoluteFill } from "remotion";
import { Captions, FAMILY } from "../../shared/Captions";
import { LakeShort } from "./LakeShort";

export const LakeCover: React.FC = () => (
  <AbsoluteFill>
    <LakeShort captions={false} />
    {/* loads the font */}
    <Captions words={[]} />
    <div
      style={{
        position: "absolute",
        top: 425,
        width: "100%",
        textAlign: "center",
        fontFamily: FAMILY,
        fontSize: 132,
        lineHeight: 1.02,
        letterSpacing: -5,
        color: "#fff",
        WebkitTextStroke: "24px #101018",
        paintOrder: "stroke fill",
      }}
    >
      this lake
      <br />
      got swallowed
    </div>
  </AbsoluteFill>
);
