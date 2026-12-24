// usage: node scripts/stills.mjs <compositionId> <outDir> <second,second,...> [scale] [workers]
import { mkdirSync } from "node:fs";
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";

const [id, dir, times, scale = "0.5", workers = "3"] = process.argv.slice(2);
mkdirSync(dir, { recursive: true });
const browserExecutable = process.env.CHROME || "/opt/pw-browsers/chromium";
const opts = {
  browserExecutable,
  chromiumOptions: { gl: "swangle" },
  chromeMode: "chrome-for-testing",
  logLevel: "error",
};
const serveUrl = await bundle({
  entryPoint: path.resolve("src/index.tsx"),
  publicDir: path.resolve("public"),
});
const common = { serveUrl, ...opts, timeoutInMilliseconds: 170000 };
const composition = await selectComposition({ ...common, id });
const todo = times.split(",").map(Number);
const seen = new Set();
const onBrowserLog = (l) => {
  if (l.type !== "error" || seen.has(l.text)) return;
  seen.add(l.text);
  console.log("[error]", l.text.slice(0, 600));
};
await Promise.all(
  Array.from({ length: Number(workers) }, async () => {
    const puppeteerInstance = await openBrowser("chrome", opts);
    for (let t = todo.shift(); t !== undefined; t = todo.shift()) {
      const output = path.join(dir, `${t.toFixed(2).padStart(5, "0")}.jpg`);
      try {
        await renderStill({
          ...common,
          puppeteerInstance,
          composition,
          frame: Math.round(t * composition.fps),
          output,
          imageFormat: "jpeg",
          jpegQuality: 88,
          scale: Number(scale),
          onBrowserLog,
        });
      } catch (e) {
        console.log("FAILED", t, String(e).slice(0, 700));
      }
    }
    await puppeteerInstance.close({ silent: true });
  }),
);
process.exit(0);
