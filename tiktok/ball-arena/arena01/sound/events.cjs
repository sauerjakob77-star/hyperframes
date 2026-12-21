// Runs the same simulation as the picture and writes the sound cue list (sound/events.json).
// Usage: node sound/events.js 35
const fs = require("fs");
const path = require("path");
const { createArena } = require("./sim.cjs");
const dur = Number(process.argv[2] || 35);
const A = createArena();
const frames = Math.round(dur * A.FPS);
const counts = [];
for (let f = 0; f < frames; f++) {
  A.stepFrame();
  let n = 0;
  for (let i = 0; i < A.S.n; i++) if (A.S.a[i]) n++;
  counts.push(n);
}
fs.writeFileSync(
  path.join(__dirname, "events.json"),
  JSON.stringify({
    fps: A.FPS,
    counts,
    ev: A.ev.map((e) => e.map((v) => (typeof v === "number" ? Math.round(v * 1000) / 1000 : v))),
  }),
);
const kinds = {};
for (const e of A.ev) kinds[e[1]] = (kinds[e[1]] || 0) + 1;
console.log("frames", frames, "max balls", Math.max(...counts), "cues", JSON.stringify(kinds));
const booms = A.ev
  .filter((e) => e[1] === "boom" || e[1] === "empty")
  .map((e) => `${e[0].toFixed(2)}:${e[2]}->${e[3] || 0}`);
console.log(booms.join("  "));
