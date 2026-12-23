const { chromium } = require("playwright"),
  fs = require("fs");
const [, , bg, font, out] = process.argv;
const b = (f, m) => `data:${m};base64,${fs.readFileSync(f).toString("base64")}`;
(async () => {
  const br = await chromium.launch();
  const p = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(`<style>@font-face{font-family:L;src:url(${b(font, "font/woff2")})}*{margin:0}body{width:1080px;height:1920px;background:url(${b(bg, "image/jpeg")}) center bottom/103%;font-family:L;text-align:center;position:relative;overflow:hidden}div{position:absolute;left:0;width:1080px;color:#fff;line-height:1;paint-order:stroke fill;-webkit-text-stroke:22px #1b1030}</style>
<div style="top:270px;font-size:206px;color:#ffd21f">SNEEZING</div><div style="top:475px;font-size:112px">SWAPS YOUR HEAD</div>`);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  await p.screenshot({ path: out, type: "jpeg", quality: 94 });
  await br.close();
})();
