/* eslint-disable no-unused-vars -- fragment: inlined into each arena composition, which calls these */
// the fill gauge in the middle: how full the arena is, 100 % = packed
let aliveNow = 0;
function countAlive() {
  const S = A.S;
  let c = 0;
  for (let i = 0; i < S.n; i++) if (S.a[i] === 1) c++;
  aliveNow = c;
}
function drawPct(t, x, y, r0) {
  if (t > TB + 0.12) return;
  const q = Math.min(1, aliveNow / A.FULL),
    r = r0 * (1 + 0.25 * q),
    col = "#ffc94a";
  g.save();
  const gr = g.createRadialGradient(x, y, r * 0.3, x, y, r * 2.2);
  gr.addColorStop(0, col);
  gr.addColorStop(1, "rgba(0,0,0,0)");
  g.globalAlpha = 0.2 + 0.5 * q;
  g.fillStyle = gr;
  g.fillRect(x - r * 2.2, y - r * 2.2, r * 4.4, r * 4.4);
  g.globalAlpha = 1;
  g.beginPath();
  g.arc(x, y, r, 0, 7);
  g.fillStyle = metal(x - r, y - r, x + r, y + r);
  g.shadowColor = "rgba(0,0,0,0.8)";
  g.shadowBlur = 10;
  g.fill();
  g.shadowBlur = 0;
  g.beginPath();
  g.arc(x, y, r - 5, 0, 7);
  const gc = g.createRadialGradient(x - r * 0.3, y - r * 0.3, 0, x, y, r);
  gc.addColorStop(0, "#fff3c4");
  gc.addColorStop(0.4, col);
  gc.addColorStop(1, "#5a4210");
  g.fillStyle = gc;
  g.fill();
  g.lineWidth = 5;
  g.strokeStyle = "#ffffff";
  g.lineCap = "round";
  if (q > 0.005) {
    g.beginPath();
    g.arc(x, y, r + 6, -Math.PI / 2, -Math.PI / 2 + q * Math.PI * 2);
    g.stroke();
  }
  g.font = "800 " + Math.round(r * 0.62) + "px Inter, sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillStyle = "#111";
  g.fillText(Math.floor(q * 100) + "%", x, y + 1);
  g.restore();
}
