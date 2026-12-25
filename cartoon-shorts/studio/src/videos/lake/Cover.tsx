// Cover pictures (staged in shots.ts, one per second from second 100) with a short title inside the 3:4 profile crop.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Captions, FAMILY } from "../../shared/Captions";
import { LakeShort } from "./LakeShort";

const TITLES: { text: string[]; size: number; top: number; plain?: boolean }[] = [
  { text: ["a hole this big", "ate a lake"], size: 134, top: 290 },
  { text: ["10 feet deep?"], size: 140, top: 330 },
  { text: ["uh oh"], size: 230, top: 290 },
  { text: ["LAKE", "GONE"], size: 356, top: 225, plain: true },
];

export const LakeCover: React.FC = () => {
  const title = TITLES[Math.min(3, Math.max(0, Math.floor(useCurrentFrame() / 30) - 100))];
  return (
    <AbsoluteFill>
      <LakeShort captions={false} />
      {/* loads the font */}
      <Captions words={[]} />
      <div
        style={{
          position: "absolute",
          top: title.top,
          width: "100%",
          textAlign: "center",
          fontFamily: FAMILY,
          fontSize: title.size,
          lineHeight: title.plain ? 0.82 : 1,
          letterSpacing: title.plain ? -14 : -5,
          color: "#fff",
          WebkitTextStroke: title.plain ? undefined : "26px #101018",
          paintOrder: "stroke fill",
        }}
      >
        {title.text.map((l) => (
          <div key={l}>{l}</div>
        ))}
      </div>
    </AbsoluteFill>
  );
};
