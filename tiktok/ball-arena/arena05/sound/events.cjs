// Runs the same simulation as the picture and writes the sound cue list (sound/events.json) and
// the timing (sound/timing.json). First run: find when the gold swarm hits a jaw; second run: break there.
// Usage: node sound/events.cjs
const fs = require("fs");
const path = require("path");
const { createArena } = require("./sim.cjs");
function run(opts, maxT) {
  const A = createArena(opts),
    counts = [];
  const frames = Math.round(maxT * A.FPS);
  for (let f = 0; f < frames; f++) {
    A.stepFrame();
    let n = 0;
    for (let i = 0; i < A.S.n; i++) if (A.S.a[i]) n++;
    counts.push(n);
    if (!opts.TB && A.S.finalT > 0) break;
  }
  return { A, counts };
}
const first = run({}, 60);
const TB = Math.round((first.A.S.finalT + 0.25) * 30) / 30; // the core swallows the gold wave, then the arena gives
const DUR = Math.round((TB + 3.6) * 30) / 30;
const { A, counts } = run({ TB }, DUR);
fs.writeFileSync(path.join(__dirname, "timing.json"), JSON.stringify({ TB, DUR }));
fs.writeFileSync(
  path.join(__dirname, "events.json"),
  JSON.stringify({
    fps: A.FPS,
    TB,
    DUR,
    counts,
    ev: A.ev.map((e) => e.map((v) => (typeof v === "number" ? Math.round(v * 1000) / 1000 : v))),
  }),
);
const kinds = {};
for (const e of A.ev) kinds[e[1]] = (kinds[e[1]] || 0) + 1;
console.log("TB", TB, "DUR", DUR, "max balls", Math.max(...counts), JSON.stringify(kinds));
console.log(
  A.ev
    .filter((e) => e[1] === "boom" || e[1] === "spawn")
    .map((e) => e[0].toFixed(2) + (e[1] === "boom" ? " BOOM" + e[2] : " +" + e[3]))
    .join("  "),
);
