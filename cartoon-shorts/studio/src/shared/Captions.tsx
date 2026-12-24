// One word at a time, hard swaps, white with a thin black outline, centred at 70.6 % of the frame height
// (measured from the reference shorts). Sizes are for a 1080x1920 composition.
import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  continueRender,
  delayRender,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export type Word = { word: string; start: number; end: number };

export const FAMILY = "CaptionInter";
const PROPER = new Set(["Louisiana"]);
const HOLD = 0.35; // s a word stays up when a pause follows it

const useCaptionFont = () => {
  const [handle] = useState(() => delayRender("caption font"));
  useEffect(() => {
    const face = new FontFace(FAMILY, `url(${staticFile("fonts/Inter-ExtraBold.otf")})`);
    face.load().then((loaded) => {
      document.fonts.add(loaded);
      continueRender(handle);
    });
  }, [handle]);
};

/** the word on screen at time t: from its start until the next word starts, or HOLD s past its own end */
export const wordAt = (words: Word[], t: number): string | null => {
  const i = words.findLastIndex((w) => w.start <= t);
  if (i < 0 || t >= words[i].end + HOLD) return null;
  const word = words[i].word.replace(/[.,!?:;"]/g, "");
  return PROPER.has(word) ? word : word.toLowerCase();
};

export const Captions: React.FC<{ words: Word[] }> = ({ words }) => {
  useCaptionFont();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const word = wordAt(words, frame / fps);
  if (!word) return null;
  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute",
          top: "70.6%",
          width: "100%",
          transform: "translateY(-50%)",
          textAlign: "center",
          fontFamily: FAMILY,
          fontSize: 72,
          lineHeight: 1,
          letterSpacing: "-0.02em",
          color: "#fff",
          WebkitTextStroke: "11px #000",
          paintOrder: "stroke fill",
        }}
      >
        {word}
      </div>
    </AbsoluteFill>
  );
};
