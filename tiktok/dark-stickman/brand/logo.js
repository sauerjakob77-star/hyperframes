// QUICK WHY logo, drawn on a 2D canvas. v: 1 = stick-figure Y, 2 = WHY? with gold ?, 3 = round badge, 4 = badge without the name (profile picture)
function drawLogo(g, v, cx, cy, sc, a) {
  const F = "'JetBrains Mono', monospace",
    W = "#f4f4f2",
    GOLD = "#ffc94a";
  g.save();
  g.translate(cx, cy);
  g.scale(sc, sc);
  g.globalAlpha = a;
  g.textBaseline = "middle";
  g.textAlign = "center";
  const stickY = (x, y, h, col) => {
    // a Y that is a stick figure cheering: arms up, one leg, round head
    g.save();
    g.strokeStyle = col;
    g.fillStyle = col;
    g.lineCap = "round";
    g.lineJoin = "round";
    g.lineWidth = h * 0.16;
    g.shadowColor = "rgba(255,255,255,0.6)";
    g.shadowBlur = 20;
    const mid = y + h * 0.1;
    g.beginPath();
    g.moveTo(x - h * 0.3, y - h * 0.42);
    g.lineTo(x, mid);
    g.lineTo(x + h * 0.3, y - h * 0.42);
    g.moveTo(x, mid);
    g.lineTo(x, y + h * 0.48);
    g.stroke();
    g.beginPath();
    g.arc(x, y - h * 0.31, h * 0.105, 0, 7);
    g.fill();
    g.restore();
  };
  if (v === 1) {
    g.font = "800 120px " + F;
    g.letterSpacing = "6px";
    g.fillStyle = W;
    g.shadowColor = "rgba(255,255,255,0.45)";
    g.shadowBlur = 18;
    g.textAlign = "right";
    g.fillText("WH", 10, 8);
    g.shadowBlur = 0;
    stickY(62, 6, 118, W);
    g.font = "800 30px " + F;
    g.letterSpacing = "18px";
    g.textAlign = "center";
    g.fillStyle = "#9aa0aa";
    g.fillText("QUICK", 8, -88);
  } else if (v === 2) {
    g.font = "800 128px " + F;
    g.letterSpacing = "4px";
    g.fillStyle = W;
    g.shadowColor = "rgba(255,255,255,0.45)";
    g.shadowBlur = 18;
    g.textAlign = "right";
    g.fillText("WHY", 46, 8);
    g.fillStyle = GOLD;
    g.shadowColor = GOLD;
    g.shadowBlur = 30;
    g.textAlign = "left";
    g.fillText("?", 50, 8);
    g.shadowBlur = 0;
    g.font = "800 30px " + F;
    g.letterSpacing = "18px";
    g.textAlign = "center";
    g.fillStyle = "#9aa0aa";
    g.fillText("QUICK", 0, -92);
  } else {
    g.strokeStyle = "rgba(255,255,255,0.85)";
    g.lineWidth = 7;
    g.shadowColor = "rgba(255,255,255,0.5)";
    g.shadowBlur = 18;
    g.beginPath();
    g.arc(0, -10, 95, 0, 7);
    g.stroke();
    g.shadowBlur = 0;
    stickY(0, -6, 120, W);
    if (v === 3) {
      g.font = "800 34px " + F;
      g.letterSpacing = "10px";
      g.fillStyle = W;
      g.fillText("QUICK WHY", 6, 132);
    }
  }
  g.restore();
}

globalThis.drawLogo = drawLogo; // the compositions inline this file and call drawLogo
