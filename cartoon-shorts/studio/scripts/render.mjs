// usage: node scripts/render.mjs <compositionId> <framesDir> [workers=4] [first-last]
// Renders the missing frames as f00000.jpeg ... Every worker is its own browser: pages of one browser share a single
// software-GL process and would use one core only. Resumable: existing frames are skipped.
import { existsSync, mkdirSync, readdirSync, renameSync, rmSync } from "node:fs";
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { openBrowser, renderFrames, selectComposition } from "@remotion/renderer";

const [id, dir, workers = "4", range] = process.argv.slice(2);
const CHUNK = 24;
mkdirSync(dir, { recursive: true });
const opts = {
  browserExecutable: process.env.CHROME || "/opt/pw-browsers/chromium",
  chromiumOptions: { gl: "swangle" },
  chromeMode: "chrome-for-testing",
  logLevel: "error",
};
const serveUrl = await bundle({
  entryPoint: path.resolve("src/index.tsx"),
  publicDir: path.resolve("public"),
});
const composition = await selectComposition({ serveUrl, ...opts, id });
const [a, b] = range ? range.split("-").map(Number) : [0, composition.durationInFrames - 1];
const file = (f) => path.join(dir, `f${String(f).padStart(5, "0")}.jpeg`);

const chunks = [];
for (let f = a; f <= b; f++) {
  if (existsSync(file(f))) continue;
  const c = chunks[chunks.length - 1];
  if (c && c[1] === f - 1 && c[1] - c[0] + 1 < CHUNK) c[1] = f;
  else chunks.push([f, f]);
}
const total = chunks.reduce((n, [x, y]) => n + y - x + 1, 0);
const t0 = Date.now();
let done = 0;
const work = async (w) => {
  let browser = await openBrowser("chrome", opts);
  for (let c = chunks.shift(); c; c = chunks.shift()) {
    const tmp = path.join(dir, `tmp${w}`);
    for (let tries = 0; ; tries++) {
      rmSync(tmp, { recursive: true, force: true });
      mkdirSync(tmp);
      try {
        await renderFrames({
          serveUrl,
          composition,
          ...opts,
          puppeteerInstance: browser,
          inputProps: {},
          frameRange: c,
          concurrency: 1,
          imageFormat: "jpeg",
          jpegQuality: 95,
          outputDir: tmp,
          muted: true,
          timeoutInMilliseconds: 170000,
          onStart: () => undefined,
          onFrameUpdate: () => undefined,
          onBrowserLog: (l) => l.type === "error" && console.log("[error]", l.text.slice(0, 200)),
        });
        break;
      } catch (e) {
        console.log("chunk failed", c, String(e).slice(0, 300));
        if (tries > 1) throw e;
        await browser.close({ silent: true }).catch(() => undefined);
        browser = await openBrowser("chrome", opts);
      }
    }
    for (const n of readdirSync(tmp))
      renameSync(path.join(tmp, n), file(Number(n.match(/(\d+)\.jpeg$/)[1])));
    rmSync(tmp, { recursive: true, force: true });
    done += c[1] - c[0] + 1;
    const s = (Date.now() - t0) / 1000;
    console.log(
      `${done}/${total} frames, ${s.toFixed(0)} s, ${(s / done).toFixed(2)} s/frame, left ${(((total - done) * s) / done / 60).toFixed(0)} min`,
    );
  }
  await browser.close({ silent: true });
};
await Promise.all(Array.from({ length: Number(workers) }, (_, w) => work(w)));
console.log("ALL DONE");
process.exit(0);
