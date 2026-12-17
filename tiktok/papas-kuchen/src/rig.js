// Stylised toy-like characters built from primitives, with a parametric face.
import * as THREE from "../lib/three.module.min.js";
import { lerp, clamp } from "./engine.js";

const mat = (color, rough = 0.6, extra = {}) =>
  new THREE.MeshStandardMaterial(Object.assign({ color, roughness: rough, metalness: 0 }, extra));

function mesh(geo, m, parent, pos, rot, scale) {
  const o = new THREE.Mesh(geo, m);
  o.castShadow = true;
  o.receiveShadow = true;
  if (pos) o.position.set(pos[0], pos[1], pos[2]);
  if (rot) o.rotation.set(rot[0], rot[1], rot[2]);
  if (scale) o.scale.set(scale[0], scale[1], scale[2]);
  if (parent) parent.add(o);
  return o;
}

function group(parent, pos) {
  const g = new THREE.Group();
  if (pos) g.position.set(pos[0], pos[1], pos[2]);
  if (parent) parent.add(g);
  return g;
}

// Bend a flat shape geometry onto a sphere of radius R (face surface).
function wrapToSphere(geo, R, lift) {
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i);
    const y = p.getY(i);
    p.setZ(i, lift - (x * x + y * y) / (2 * R));
  }
  p.needsUpdate = true;
  geo.computeVertexNormals();
}

// ---------------------------------------------------------------- HUMAN
export const HUMAN_DEFAULTS = {
  x: 0,
  y: 0,
  z: 0,
  ry: 0,
  hips: 0.45,
  lean: 0,
  tilt: 0,
  twist: 0,
  sq: 1,
  bob: 0,
  hx: 0,
  hy: 0,
  hz: 0,
  lookX: 0,
  lookY: 0,
  lidU: 0,
  lidL: 0,
  pupil: 1,
  browY: 0,
  browA: 0,
  browL: 0,
  browR: 0,
  mo: 0,
  ms: 0.3,
  mw: 1,
  teeth: 0,
  tongue: 0,
  chew: 0,
  puff: 0,
  blush: 0.25,
  green: 0,
  sweat: 0,
  tear: 0,
  rSx: 0.15,
  rSz: 0.12,
  rEl: -0.2,
  rHand: 0,
  lSx: 0.15,
  lSz: -0.12,
  lEl: -0.2,
  lHand: 0,
  shrug: 0,
  trem: 0,
  laugh: 0,
};

export function makeHuman(o) {
  const R = 0.34;
  const skinMat = mat(o.skin, 0.55);
  const shirtMat = mat(o.shirt, 0.75);
  const hairMat = mat(o.hair, 0.7);
  const darkMat = mat(0x2a1a14, 0.5);
  const lipMat = mat(0x5a1c1c, 0.5);
  const whiteMat = mat(0xffffff, 0.25);
  const tongueMat = mat(0xe8707a, 0.5);
  const eyeWhite = mat(0xfdfbf7, 0.12);
  const irisMat = mat(o.iris || 0x5b3a22, 0.25);
  const pupilMat = mat(0x0a0606, 0.2);
  const shineMat = new THREE.MeshBasicMaterial({ color: 0xffffff });

  const root = group(null);
  root.scale.setScalar(o.scale || 1);
  const hips = group(root);
  const torso = group(hips);

  // legs (seated or standing)
  const legMat = mat(o.pants || 0x34405e, 0.8);
  const shoeMat = mat(0xf4f1ea, 0.5);
  const legs = [];
  for (const s of [-1, 1]) {
    const lg = group(hips, [s * 0.12, 0, 0]);
    const thigh = group(lg);
    mesh(new THREE.CapsuleGeometry(0.1, 0.26, 6, 12), legMat, thigh, [0, -0.17, 0]);
    const knee = group(thigh, [0, -0.34, 0]);
    mesh(new THREE.CapsuleGeometry(0.085, 0.26, 6, 12), legMat, knee, [0, -0.17, 0]);
    mesh(
      new THREE.SphereGeometry(0.1, 16, 12),
      shoeMat,
      knee,
      [0, -0.36, 0.05],
      null,
      [1, 0.7, 1.5],
    );
    legs.push({ thigh, knee });
  }

  // torso
  mesh(
    new THREE.CapsuleGeometry(0.24, 0.2, 8, 20),
    shirtMat,
    torso,
    [0, 0.3, 0],
    null,
    [1.05, 1, 0.85],
  );
  if (o.apron) {
    mesh(
      new THREE.CapsuleGeometry(0.2, 0.18, 6, 16, 1),
      mat(0xf7f4ee, 0.8),
      torso,
      [0, 0.26, 0.07],
      null,
      [1.02, 1, 0.75],
    );
  }

  // head
  const neck = group(torso, [0, 0.6, 0]);
  const head = group(neck, [0, 0.28, 0]);
  const skull = mesh(
    new THREE.SphereGeometry(R, 40, 30),
    skinMat,
    head,
    null,
    null,
    [1, 0.97, 0.96],
  );
  mesh(
    new THREE.SphereGeometry(0.058, 16, 12),
    skinMat,
    head,
    [0, -0.02, R - 0.005],
    null,
    [1, 0.85, 0.9],
  ); // nose
  for (const s of [-1, 1])
    mesh(
      new THREE.SphereGeometry(0.07, 14, 10),
      skinMat,
      head,
      [s * R * 0.97, -0.02, 0],
      null,
      [0.5, 1, 0.8],
    ); // ears

  // cheeks (puff)
  const cheeks = [-1, 1].map((s) =>
    mesh(new THREE.SphereGeometry(0.11, 20, 14), skinMat, head, [s * 0.15, -0.13, 0.2]),
  );
  // blush
  const blushMat = new THREE.MeshBasicMaterial({
    color: 0xff7f8f,
    transparent: true,
    opacity: 0.3,
    depthWrite: false,
  });
  const blushes = [-1, 1].map((s) => {
    const g = new THREE.CircleGeometry(0.055, 24);
    const m = new THREE.Mesh(g, blushMat);
    const gx = s * 0.19;
    const gy = -0.08;
    m.position.set(gx, gy, Math.sqrt(R * R - gx * gx - gy * gy) * 0.96 + 0.012);
    m.lookAt(gx * 3, gy * 3, m.position.z * 3);
    m.scale.set(1.3, 0.8, 1);
    head.add(m);
    return m;
  });

  // eyes
  const eyes = [-1, 1].map((s) => {
    const er = 0.085;
    const g = group(head, [s * 0.12, 0.06, 0.255]);
    mesh(new THREE.SphereGeometry(er, 28, 20), eyeWhite, g);
    const look = group(g);
    const iris = mesh(
      new THREE.SphereGeometry(0.052, 24, 16),
      irisMat,
      look,
      [0, 0, er - 0.03],
      null,
      [1, 1, 0.5],
    );
    const pupil = mesh(
      new THREE.SphereGeometry(0.03, 20, 14),
      pupilMat,
      look,
      [0, 0, er - 0.012],
      null,
      [1, 1, 0.45],
    );
    mesh(new THREE.SphereGeometry(0.012, 10, 8), shineMat, look, [-0.018, 0.02, er + 0.002]);
    const lidU = mesh(
      new THREE.SphereGeometry(er + 0.008, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2),
      skinMat,
      g,
    );
    const lidL = mesh(
      new THREE.SphereGeometry(er + 0.006, 28, 14, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2),
      skinMat,
      g,
    );
    // lash line on the upper lid
    const lash = mesh(
      new THREE.TorusGeometry(er + 0.008, 0.007, 6, 32, Math.PI),
      darkMat,
      lidU,
      null,
      [0, 0, 0],
    );
    lash.rotation.x = 0;
    return { g, look, iris, pupil, lidU, lidL, lash };
  });

  // brows
  const brows = [-1, 1].map((s) => {
    const g = group(head, [s * 0.12, 0.18, 0.29]);
    const b = mesh(
      new THREE.CapsuleGeometry(0.02, 0.09, 4, 10),
      mat(o.brow || o.hair, 0.7),
      g,
      null,
      [0, 0, Math.PI / 2],
    );
    g.rotation.x = -0.35;
    return { g, b, s };
  });

  // mouth (rebuilt every frame from parameters)
  const mouthG = group(head, [0, -0.15, 0]);
  const mouthMesh = new THREE.Mesh(new THREE.BufferGeometry(), lipMat);
  const teethMesh = new THREE.Mesh(new THREE.BufferGeometry(), whiteMat);
  const tongueMesh = new THREE.Mesh(new THREE.BufferGeometry(), tongueMat);
  mouthG.add(mouthMesh, teethMesh, tongueMesh);

  // mustache
  if (o.mustache) {
    for (const s of [-1, 1]) {
      mesh(
        new THREE.CapsuleGeometry(0.035, 0.08, 6, 10),
        hairMat,
        head,
        [s * 0.065, -0.085, R - 0.015],
        [0, s * 0.3, s * 1.2],
      );
    }
  }

  // hair
  if (o.hairStyle === "short" || o.hairStyle === "bun" || o.hairStyle === "messy") {
    mesh(
      new THREE.SphereGeometry(R + 0.02, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.42),
      hairMat,
      head,
      [0, 0.02, -0.02],
      [-0.25, 0, 0],
    );
  }
  if (o.hairStyle === "bun") {
    mesh(new THREE.SphereGeometry(0.15, 24, 18), hairMat, head, [0, 0.3, -0.18]);
    for (const s of [-1, 1])
      mesh(
        new THREE.CapsuleGeometry(0.06, 0.22, 6, 12),
        hairMat,
        head,
        [s * 0.3, -0.04, -0.05],
        [0, 0, s * 0.15],
      );
  }
  if (o.hairStyle === "messy") {
    const spikes = [
      [-0.12, 0.32, 0.05, 0.4],
      [0.02, 0.36, 0.08, -0.1],
      [0.14, 0.31, 0.02, -0.5],
      [-0.02, 0.33, -0.12, 0.2],
      [0.08, 0.27, 0.18, -0.3],
    ];
    for (const [x, y, z, r] of spikes)
      mesh(new THREE.ConeGeometry(0.07, 0.16, 12), hairMat, head, [x, y, z], [0.3, 0, r]);
  }
  if (o.chefHat) {
    const hatMat = mat(0xffffff, 0.85);
    mesh(
      new THREE.CylinderGeometry(0.25, 0.27, 0.2, 32),
      hatMat,
      head,
      [0, 0.33, -0.03],
      [-0.12, 0, 0],
    );
    for (const [x, z] of [
      [-0.13, 0],
      [0.13, 0],
      [0, 0.1],
      [0, -0.12],
      [0, 0],
    ]) {
      mesh(
        new THREE.SphereGeometry(0.17, 24, 16),
        hatMat,
        head,
        [x, 0.5, z - 0.05],
        null,
        [1, 0.85, 1],
      );
    }
  }

  // sweat drop + tear
  const sweatMat = new THREE.MeshStandardMaterial({
    color: 0x9fd8ff,
    roughness: 0.05,
    transparent: true,
    opacity: 0.9,
  });
  const sweat = mesh(
    new THREE.SphereGeometry(0.03, 14, 10),
    sweatMat,
    head,
    [0.27, 0.16, 0.16],
    null,
    [1, 1.4, 1],
  );
  const tears = [-1, 1].map((s) =>
    mesh(
      new THREE.SphereGeometry(0.022, 12, 10),
      sweatMat,
      head,
      [s * 0.12, -0.02, 0.32],
      null,
      [1, 1.3, 1],
    ),
  );

  // arms
  const arms = {};
  for (const [name, s] of [
    ["l", 1],
    ["r", -1],
  ]) {
    const sh = group(torso, [s * 0.29, 0.47, 0]);
    mesh(new THREE.SphereGeometry(0.09, 16, 12), shirtMat, sh);
    mesh(new THREE.CapsuleGeometry(0.075, 0.18, 6, 12), shirtMat, sh, [0, -0.13, 0]);
    const el = group(sh, [0, -0.27, 0]);
    mesh(new THREE.CapsuleGeometry(0.068, 0.17, 6, 12), shirtMat, el, [0, -0.12, 0]);
    const hand = group(el, [0, -0.26, 0]);
    mesh(new THREE.SphereGeometry(0.075, 18, 14), skinMat, hand, null, null, [1, 1.1, 0.85]);
    const thumb = mesh(
      new THREE.CapsuleGeometry(0.025, 0.05, 4, 8),
      skinMat,
      hand,
      [s * -0.06, 0.03, 0.03],
      [0, 0, s * 0.6],
    );
    arms[name] = { sh, el, hand, thumb, s };
  }

  const h = {
    root,
    hips,
    torso,
    neck,
    head,
    skull,
    eyes,
    brows,
    mouthG,
    mouthMesh,
    teethMesh,
    tongueMesh,
    cheeks,
    blushes,
    blushMat,
    sweat,
    tears,
    arms,
    legs,
    skinMat,
    baseSkin: new THREE.Color(o.skin),
    R,
    seated: o.seated !== false,
    o,
  };
  return h;
}

const GREEN = new THREE.Color(0xa6c97a);

function buildMouth(h, p, t) {
  const chewOpen = p.chew * 0.5 * (1 - Math.cos(2 * Math.PI * 2.4 * t));
  const laughOpen = p.laugh * (0.55 + 0.25 * Math.sin(2 * Math.PI * 7 * t));
  const open = clamp(p.mo + chewOpen + laughOpen, 0, 1.2);
  const smile = p.ms + p.laugh * 0.6;
  const w = 0.085 * p.mw * (1 + 0.25 * Math.max(0, smile) - 0.25 * open * 0.5);
  const cy = smile * 0.035;
  const upC = -smile * 0.012 + open * 0.025 + 0.008;
  const loC = -0.008 - open * 0.15 - Math.max(0, smile) * 0.03;
  const shp = new THREE.Shape();
  shp.moveTo(-w, cy);
  shp.quadraticCurveTo(0, upC * 2 - cy * 0.0, w, cy);
  shp.quadraticCurveTo(0, loC * 2, -w, cy);
  const geo = new THREE.ShapeGeometry(shp, 14);
  wrapToSphere(geo, h.R * 0.95, Math.sqrt(h.R * h.R - 0.15 * 0.15) * 0.97 + 0.006);
  h.mouthMesh.geometry.dispose();
  h.mouthMesh.geometry = geo;

  // teeth: strip along the top of the opening
  const tv = clamp(p.teeth + (open > 0.12 ? 0.6 : 0), 0, 1);
  if (tv > 0.01 && (open > 0.05 || p.teeth > 0.01)) {
    const tw = w * 0.85;
    const top = (upC + cy) * 0.75;
    const th = 0.018 + 0.03 * p.teeth;
    const ts = new THREE.Shape();
    ts.moveTo(-tw, cy * 0.9);
    ts.quadraticCurveTo(0, top * 2 - cy * 0.9, tw, cy * 0.9);
    ts.lineTo(tw * 0.9, cy * 0.9 - th);
    ts.quadraticCurveTo(0, top * 2 - cy * 0.9 - th * 2, -tw * 0.9, cy * 0.9 - th);
    ts.closePath();
    const tg = new THREE.ShapeGeometry(ts, 10);
    wrapToSphere(tg, h.R * 0.95, Math.sqrt(h.R * h.R - 0.15 * 0.15) * 0.97 + 0.008);
    h.teethMesh.geometry.dispose();
    h.teethMesh.geometry = tg;
    h.teethMesh.visible = true;
  } else h.teethMesh.visible = false;

  // tongue
  const tg2 = clamp(p.tongue, 0, 1);
  if (open > 0.25 || tg2 > 0.01) {
    const tw = w * 0.55;
    const base = loC * 0.9;
    const stick = tg2 * 0.09;
    const s2 = new THREE.Shape();
    s2.moveTo(-tw, base * 0.55);
    s2.quadraticCurveTo(0, base * 0.35, tw, base * 0.55);
    s2.quadraticCurveTo(tw * 1.1, base - stick, 0, base - stick * 1.1);
    s2.quadraticCurveTo(-tw * 1.1, base - stick, -tw, base * 0.55);
    const g2 = new THREE.ShapeGeometry(s2, 10);
    wrapToSphere(g2, h.R * 0.95, Math.sqrt(h.R * h.R - 0.15 * 0.15) * 0.97 + 0.009 + tg2 * 0.02);
    h.tongueMesh.geometry.dispose();
    h.tongueMesh.geometry = g2;
    h.tongueMesh.visible = true;
  } else h.tongueMesh.visible = false;
}

export function poseHuman(h, p, t) {
  h.root.position.set(p.x, p.y, p.z);
  h.root.rotation.y = p.ry;

  // breathing + laugh shake (smooth, slow)
  const breath = Math.sin(2 * Math.PI * 0.35 * t + p.x * 3);
  const laughBounce = p.laugh * 0.02 * Math.abs(Math.sin(2 * Math.PI * 3.5 * t));
  h.hips.position.y = p.hips + p.bob + laughBounce;
  h.torso.rotation.set(p.lean + breath * 0.008, p.twist, p.tilt);
  h.torso.scale.set(1 / Math.sqrt(p.sq), p.sq * (1 + breath * 0.008), 1 / Math.sqrt(p.sq));

  // legs: seated or standing
  for (const lg of h.legs) {
    if (h.seated) {
      lg.thigh.rotation.x = -1.5;
      lg.knee.rotation.x = 1.5;
    } else {
      lg.thigh.rotation.x = 0;
      lg.knee.rotation.x = 0;
    }
  }

  // head
  const trem = p.trem * 0.025 * Math.sin(2 * Math.PI * 5 * t);
  h.neck.position.y = 0.6 + p.shrug * -0.05;
  h.head.rotation.set(p.hx, p.hy + trem * 0.5, p.hz + trem);

  // eyes
  for (const e of h.eyes) {
    e.look.rotation.set(-p.lookY, p.lookX, 0);
    e.pupil.scale.set(p.pupil, p.pupil, 0.45);
    // upper lid: rotation about x; -0.55 = wide open, 1.55 = closed
    const lu = clamp(p.lidU, 0, 1);
    e.lidU.rotation.x = lerp(-1.25, 1.5, lu);
    e.lidL.rotation.x = lerp(1.15, -0.45, clamp(p.lidL, 0, 1));
  }

  // brows
  for (const b of h.brows) {
    const side = b.s;
    const extra = side < 0 ? p.browR : p.browL;
    b.g.position.y = 0.18 + p.browY * 0.06 + extra * 0.04;
    // browA > 0 = angry (inner ends down), < 0 = sad/worried (inner ends up)
    b.b.rotation.z = Math.PI / 2 + side * p.browA * 0.5;
  }

  // mouth
  buildMouth(h, p, t);

  // cheeks puff
  for (let i = 0; i < 2; i++) {
    const c = h.cheeks[i];
    const pf = clamp(p.puff + p.chew * 0.3 * (0.5 + 0.5 * Math.sin(2 * Math.PI * 2.4 * t)), 0, 1.2);
    c.scale.setScalar(0.45 + pf * 0.5);
    c.position.z = 0.15 + pf * 0.075;
  }
  h.blushMat.opacity = clamp(p.blush, 0, 1) * 0.7;

  // skin tint (green = disgusted, sweat = pale)
  const col = h.baseSkin.clone().lerp(GREEN, clamp(p.green, 0, 1) * 0.75);
  h.skinMat.color.copy(col);

  // sweat drop slides down the temple
  h.sweat.visible = p.sweat > 0.01;
  h.sweat.position.set(0.27, 0.16 - p.sweat * 0.22, 0.17 + p.sweat * 0.02);
  h.sweat.scale.set(1, 1.4, 1).multiplyScalar(Math.min(1, p.sweat * 4));
  for (let i = 0; i < 2; i++) {
    const tr = h.tears[i];
    tr.visible = p.tear > 0.01;
    tr.position.y = -0.02 - p.tear * 0.15;
    tr.scale.setScalar(Math.min(1, p.tear * 5));
  }

  // arms
  const a = h.arms;
  a.r.sh.rotation.set(p.rSx, 0, p.rSz - p.shrug * 0.15);
  a.r.el.rotation.set(p.rEl, 0, 0);
  a.r.hand.rotation.set(p.rHand, 0, 0);
  a.l.sh.rotation.set(p.lSx, 0, p.lSz + p.shrug * 0.15);
  a.l.el.rotation.set(p.lEl, 0, 0);
  a.l.hand.rotation.set(p.lHand, 0, 0);
  a.r.sh.position.y = 0.47 + p.shrug * 0.07;
  a.l.sh.position.y = 0.47 + p.shrug * 0.07;
}

// ---------------------------------------------------------------- DOG
export const DOG_DEFAULTS = {
  x: 0,
  z: 0,
  ry: 0,
  bodyY: 0,
  lean: 0,
  lie: 0,
  hx: 0,
  hy: 0,
  hz: 0,
  earDrop: 0,
  wag: 1,
  wagSpeed: 2.2,
  sniff: 0,
  lidU: 0.1,
  lookX: 0,
  lookY: 0,
  pupil: 1,
  mo: 0,
  pawUp: 0,
  tongue: 0.6,
  run: 0,
};

export function makeDog() {
  const fur = mat(0xd9a066, 0.8);
  const furLight = mat(0xf4dcb6, 0.8);
  const dark = mat(0x1c1410, 0.3);
  const eyeWhite = mat(0xfdfbf7, 0.12);
  const root = group(null);
  root.scale.setScalar(0.8);
  const body = group(root, [0, 0.33, 0]);
  mesh(new THREE.CapsuleGeometry(0.16, 0.3, 8, 16), fur, body, null, [Math.PI / 2, 0, 0]);
  mesh(new THREE.SphereGeometry(0.14, 18, 14), furLight, body, [0, -0.04, 0.17], null, [1, 1, 0.8]);
  const legs = [];
  for (const [x, z] of [
    [-0.09, 0.17],
    [0.09, 0.17],
    [-0.09, -0.17],
    [0.09, -0.17],
  ]) {
    const lg = group(body, [x, -0.05, z]);
    mesh(new THREE.CapsuleGeometry(0.05, 0.2, 6, 10), fur, lg, [0, -0.15, 0]);
    mesh(
      new THREE.SphereGeometry(0.06, 12, 10),
      furLight,
      lg,
      [0, -0.27, 0.02],
      null,
      [1, 0.7, 1.2],
    );
    legs.push(lg);
  }
  const tail = group(body, [0, 0.05, -0.27]);
  mesh(new THREE.CapsuleGeometry(0.035, 0.18, 6, 10), fur, tail, [0, 0.1, -0.03], [-0.4, 0, 0]);

  const neck = group(body, [0, 0.1, 0.25]);
  const head = group(neck, [0, 0.12, 0.04]);
  mesh(new THREE.SphereGeometry(0.17, 28, 22), fur, head);
  const snout = mesh(
    new THREE.SphereGeometry(0.1, 20, 16),
    furLight,
    head,
    [0, -0.05, 0.14],
    null,
    [1, 0.8, 1.1],
  );
  const nose = mesh(
    new THREE.SphereGeometry(0.04, 14, 12),
    dark,
    head,
    [0, -0.02, 0.25],
    null,
    [1.2, 0.9, 1],
  );
  const mouth = mesh(
    new THREE.SphereGeometry(0.05, 14, 10),
    mat(0x6b2222, 0.5),
    head,
    [0, -0.11, 0.17],
    null,
    [1, 0.3, 0.6],
  );
  const tongue = mesh(
    new THREE.CapsuleGeometry(0.03, 0.05, 4, 8),
    mat(0xf07a8a, 0.5),
    head,
    [0, -0.14, 0.18],
    [0.4, 0, 0],
  );
  const eyes = [-1, 1].map((s) => {
    const g = group(head, [s * 0.075, 0.04, 0.13]);
    mesh(new THREE.SphereGeometry(0.045, 18, 14), eyeWhite, g);
    const look = group(g);
    const pupil = mesh(
      new THREE.SphereGeometry(0.03, 14, 10),
      dark,
      look,
      [0, 0, 0.026],
      null,
      [1, 1, 0.5],
    );
    mesh(
      new THREE.SphereGeometry(0.008, 8, 6),
      new THREE.MeshBasicMaterial({ color: 0xffffff }),
      look,
      [-0.01, 0.012, 0.045],
    );
    const lid = mesh(
      new THREE.SphereGeometry(0.05, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2),
      fur,
      g,
    );
    return { look, pupil, lid };
  });
  const ears = [-1, 1].map((s) => {
    const g = group(head, [s * 0.13, 0.1, -0.02]);
    mesh(
      new THREE.SphereGeometry(0.1, 16, 12),
      mat(0xa8713f, 0.8),
      g,
      [s * 0.03, -0.09, 0],
      null,
      [0.35, 1, 0.7],
    );
    return { g, s };
  });
  return { root, body, legs, tail, neck, head, snout, nose, mouth, tongue, eyes, ears };
}

export function poseDog(d, p, t, earSpring) {
  d.root.position.set(p.x, 0, p.z);
  d.root.rotation.y = p.ry;
  const runBob = p.run * 0.05 * Math.abs(Math.sin(2 * Math.PI * 4 * t));
  d.body.position.y = 0.33 + p.bodyY - p.lie * 0.16 + runBob;
  d.body.rotation.x = p.lean;
  for (let i = 0; i < 4; i++) {
    const lg = d.legs[i];
    const front = i < 2;
    let r =
      p.run *
      0.7 *
      Math.sin(2 * Math.PI * 4 * t + (i % 2 ? Math.PI : 0) + (front ? 0 : Math.PI / 2));
    if (front) r += p.lie * -1.3;
    else r += p.lie * 1.2;
    if (front && i === 1) r += -p.pawUp * 1.6;
    lg.rotation.x = r;
  }
  d.tail.rotation.set(
    0.2 - p.earDrop * 0.6,
    p.wag * 0.6 * Math.sin(2 * Math.PI * p.wagSpeed * t),
    0,
  );
  d.neck.rotation.x = p.hx;
  d.head.rotation.set(0, p.hy, p.hz);
  const sn = 1 + p.sniff * 0.12 * Math.max(0, Math.sin(2 * Math.PI * 6 * t));
  d.nose.scale.set(1.2 * sn, 0.9 * sn, 1);
  d.tongue.visible = p.tongue > 0.05;
  d.tongue.scale.setScalar(Math.max(0.01, p.tongue));
  d.mouth.scale.set(1, 0.3 + p.mo * 0.6, 0.6);
  for (const e of d.eyes) {
    e.look.rotation.set(-p.lookY, p.lookX, 0);
    e.pupil.scale.set(p.pupil, p.pupil, 0.5);
    e.lid.rotation.x = lerp(-0.8, 1.45, clamp(p.lidU, 0, 1));
  }
  for (const ear of d.ears) {
    ear.g.rotation.set(earSpring * 0.6, 0, ear.s * (0.35 + p.earDrop * 0.9 + earSpring * 0.3));
  }
}
