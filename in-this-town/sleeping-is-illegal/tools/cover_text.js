const { chromium } = require("playwright"),
  fs = require("fs");
const [, , bg, font, out] = process.argv;
const b = (f, m) => `data:${m};base64,${fs.readFileSync(f).toString("base64")}`;
(async () => {
  const br = await chromium.launch();
  const p = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(`<style>@font-face{font-family:L;src:url(${b(font, "font/woff2")})}*{margin:0}body{width:1080px;height:1920px;background:url(${b(bg, "image/jpeg")}) center/cover;font-family:L;text-align:center;position:relative;overflow:hidden}div{position:absolute;left:0;width:1080px;color:#fff;line-height:1;paint-order:stroke fill;-webkit-text-stroke:22px #150a3c}</style>
<div style="top:318px;font-size:208px;color:#ffd21f">SLEEPING</div><div style="top:528px;font-size:138px">IS ILLEGAL</div><div style="left:800px;top:930px;width:auto;font-size:120px;-webkit-text-stroke-width:18px">z</div><div style="left:868px;top:838px;width:auto;font-size:92px;-webkit-text-stroke-width:16px">z</div><div style="left:924px;top:768px;width:auto;font-size:66px;-webkit-text-stroke-width:14px">z</div>`);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  await p.screenshot({ path: out, type: "jpeg", quality: 94 });
  await br.close();
})();
