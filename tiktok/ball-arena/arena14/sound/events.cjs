// Runs the same simulation as the picture and writes the sound cue list (sound/events.json) and
// the timing (sound/timing.json). First run: find when the arena is packed; second run: break there.
// This sim is chaotic, and Node's maths differ from the browser's in the last bits, so it runs inside
// Chromium (Playwright), the same engine that renders the picture.
// Usage: node sound/events.cjs
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");
const SRC = fs.readFileSync(path.join(__dirname, "sim.cjs"), "utf8").replace(/\nif \(typeof module.*\n?$/, "\n");
const RUN = `(function (opts, maxT) {
  const A = createArena(opts), counts = [];
  const frames = Math.round(maxT * A.FPS);
  for (let f = 0; f < frames; f++) {
    A.stepFrame();
    let n = 0;
    for (let i = 0; i < A.S.n; i++) if (A.S.a[i]) n++;
    counts.push(n);
    if (!opts.TB && A.S.finalT > 0) break;
  }
  return { counts, ev: A.ev, finalT: A.S.finalT, FPS: A.FPS };
})`;
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const run = (opts, maxT) => page.evaluate(`${SRC}\n;${RUN}(${JSON.stringify(opts)}, ${maxT})`);
  const first = await run({}, 60);
  const TB = Math.round((first.finalT + 2.6) * 30) / 30; // packed: a short hold at 100 %, then the arena gives
  const DUR = Math.round((TB + 3.6) * 30) / 30;
  const FULL = first.ev.find((x) => x[1] === "final")[2];
  const R = await run({ TB, FULL }, DUR);
  await browser.close();
  fs.writeFileSync(path.join(__dirname, "timing.json"), JSON.stringify({ TB, DUR, FULL }));
  fs.writeFileSync(
    path.join(__dirname, "events.json"),
    JSON.stringify({
      fps: R.FPS,
      TB,
      DUR,
      FULL,
      counts: R.counts,
      ev: R.ev.map((e) => e.map((v) => (typeof v === "number" ? Math.round(v * 1000) / 1000 : v))),
    }),
  );
  const kinds = {};
  for (const e of R.ev) kinds[e[1]] = (kinds[e[1]] || 0) + 1;
  console.log("FULL", FULL, "TB", TB, "DUR", DUR, "max balls", Math.max(...R.counts), JSON.stringify(kinds));
  console.log(R.ev.filter((e) => e[1] === "final").map((e) => e[0].toFixed(2) + " final").join("  "));
})();
