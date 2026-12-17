// Kitchen set, table, cake, smoke and props.
import * as THREE from "../lib/three.module.min.js";

const mat = (color, rough = 0.7, extra = {}) =>
  new THREE.MeshStandardMaterial(Object.assign({ color, roughness: rough, metalness: 0 }, extra));

function mesh(geo, m, parent, pos, rot, scale, shadow = true) {
  const o = new THREE.Mesh(geo, m);
  o.castShadow = shadow;
  o.receiveShadow = true;
  if (pos) o.position.set(pos[0], pos[1], pos[2]);
  if (rot) o.rotation.set(rot[0], rot[1], rot[2]);
  if (scale) o.scale.set(scale[0], scale[1], scale[2]);
  if (parent) parent.add(o);
  return o;
}

function tileTexture() {
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 256;
  const g = c.getContext("2d");
  g.fillStyle = "#e9e2d3";
  g.fillRect(0, 0, 256, 256);
  g.fillStyle = "#cfc5b2";
  for (let i = 0; i <= 4; i++) {
    g.fillRect(i * 64 - 2, 0, 4, 256);
    g.fillRect(0, i * 64 - 2, 256, 4);
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function woodTexture() {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 512;
  const g = c.getContext("2d");
  g.fillStyle = "#a8714a";
  g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 8; i++) {
    g.fillStyle = i % 2 ? "#9c6843" : "#b07a51";
    g.fillRect(0, i * 64, 512, 62);
    g.fillStyle = "#7d5133";
    g.fillRect(0, i * 64 + 62, 512, 2);
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(3, 3);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function checkTexture() {
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 256;
  const g = c.getContext("2d");
  g.fillStyle = "#fbf6ee";
  g.fillRect(0, 0, 256, 256);
  g.fillStyle = "rgba(214, 80, 70, 0.55)";
  for (let i = 0; i < 8; i += 2) {
    g.fillRect(i * 32, 0, 32, 256);
    g.fillRect(0, i * 32, 256, 32);
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(4, 2);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export function smokeTexture() {
  const c = document.createElement("canvas");
  c.width = 128;
  c.height = 128;
  const g = c.getContext("2d");
  const grd = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  grd.addColorStop(0, "rgba(255,255,255,0.85)");
  grd.addColorStop(0.5, "rgba(255,255,255,0.35)");
  grd.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = grd;
  g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export function makeSet(scene) {
  // floor
  mesh(
    new THREE.PlaneGeometry(14, 14),
    mat(0xffffff, 0.8, { map: woodTexture() }),
    scene,
    [0, 0, 0],
    [-Math.PI / 2, 0, 0],
    null,
    false,
  );
  // back wall + tile band
  mesh(new THREE.PlaneGeometry(14, 6), mat(0xf2dfc4, 0.95), scene, [0, 3, -2.2], null, null, false);
  const tiles = tileTexture();
  tiles.repeat.set(16, 2);
  mesh(
    new THREE.PlaneGeometry(8, 0.9),
    mat(0xffffff, 0.5, { map: tiles }),
    scene,
    [0, 1.35, -2.19],
    null,
    null,
    false,
  );
  // side walls
  mesh(
    new THREE.PlaneGeometry(8, 6),
    mat(0xead3b4, 0.95),
    scene,
    [-3.2, 3, 1],
    [0, Math.PI / 2, 0],
    null,
    false,
  );
  mesh(
    new THREE.PlaneGeometry(8, 6),
    mat(0xead3b4, 0.95),
    scene,
    [3.2, 3, 1],
    [0, -Math.PI / 2, 0],
    null,
    false,
  );

  // counter + cabinets along back wall
  const cab = mat(0x6f9c8e, 0.6);
  mesh(new THREE.BoxGeometry(5, 0.9, 0.6), cab, scene, [0, 0.45, -1.9]);
  mesh(new THREE.BoxGeometry(5.1, 0.06, 0.66), mat(0xf1ece2, 0.35), scene, [0, 0.93, -1.9]);
  mesh(new THREE.BoxGeometry(5, 0.7, 0.35), cab, scene, [0, 2.35, -2.02]);
  for (let i = -2; i <= 2; i++)
    mesh(new THREE.BoxGeometry(0.06, 0.06, 0.02), mat(0xd8c08a, 0.3), scene, [
      i * 0.9,
      0.75,
      -1.59,
    ]);
  // oven with glowing window
  mesh(new THREE.BoxGeometry(0.8, 0.8, 0.05), mat(0x3a3a3c, 0.4), scene, [-1.2, 0.45, -1.58]);
  mesh(
    new THREE.BoxGeometry(0.55, 0.35, 0.02),
    mat(0x1a0d06, 0.2, { emissive: 0xff7a2a, emissiveIntensity: 0.9 }),
    scene,
    [-1.2, 0.42, -1.55],
  );
  // smoke stain above oven
  // window
  mesh(
    new THREE.PlaneGeometry(1.3, 0.9),
    mat(0x000000, 1, { emissive: 0xffb36b, emissiveIntensity: 1.1 }),
    scene,
    [1.2, 1.95, -2.18],
    null,
    null,
    false,
  );
  const frameM = mat(0xfaf5ec, 0.5);
  mesh(new THREE.BoxGeometry(1.4, 0.06, 0.05), frameM, scene, [1.2, 2.42, -2.16]);
  mesh(new THREE.BoxGeometry(1.4, 0.06, 0.05), frameM, scene, [1.2, 1.48, -2.16]);
  mesh(new THREE.BoxGeometry(0.06, 0.96, 0.05), frameM, scene, [0.53, 1.95, -2.16]);
  mesh(new THREE.BoxGeometry(0.06, 0.96, 0.05), frameM, scene, [1.87, 1.95, -2.16]);
  mesh(new THREE.BoxGeometry(0.04, 0.9, 0.04), frameM, scene, [1.2, 1.95, -2.15]);
  // plant + jars on counter
  mesh(
    new THREE.CylinderGeometry(0.1, 0.08, 0.18, 20),
    mat(0xd9764a, 0.6),
    scene,
    [2.0, 1.05, -1.85],
  );
  for (const [x, y, s] of [
    [1.95, 1.28, 0.12],
    [2.07, 1.22, 0.1],
    [2.0, 1.36, 0.09],
  ])
    mesh(new THREE.SphereGeometry(s, 16, 12), mat(0x4f9a5c, 0.7), scene, [x, y, -1.85]);
  for (const [x, c] of [
    [-2.0, 0xe7c35a],
    [-1.8, 0xd0644f],
    [-1.62, 0x8fb3d9],
  ])
    mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.2, 16), mat(c, 0.4), scene, [x, 1.06, -1.85]);

  // pendant lamp
  mesh(
    new THREE.CylinderGeometry(0.01, 0.01, 1.2, 6),
    mat(0x222222),
    scene,
    [0, 3.0, 0.1],
    null,
    null,
    false,
  );
  mesh(
    new THREE.ConeGeometry(0.28, 0.25, 32, 1, true),
    mat(0xe8a64a, 0.5, { side: THREE.DoubleSide }),
    scene,
    [0, 2.35, 0.1],
    null,
    null,
    false,
  );
  mesh(
    new THREE.SphereGeometry(0.08, 16, 12),
    new THREE.MeshBasicMaterial({ color: 0xfff1d0 }),
    scene,
    [0, 2.24, 0.1],
    null,
    null,
    false,
  );

  // table with checked cloth
  const table = new THREE.Group();
  scene.add(table);
  const cloth = mat(0xffffff, 0.85, { map: checkTexture() });
  mesh(new THREE.BoxGeometry(2.1, 0.05, 1.0), cloth, table, [0, 0.76, 0.12]);
  mesh(new THREE.BoxGeometry(2.1, 0.42, 0.02), cloth, table, [0, 0.55, 0.625]);
  mesh(new THREE.BoxGeometry(0.02, 0.42, 1.0), cloth, table, [-1.05, 0.55, 0.12]);
  mesh(new THREE.BoxGeometry(0.02, 0.42, 1.0), cloth, table, [1.05, 0.55, 0.12]);
  for (const [x, z] of [
    [-0.95, 0.55],
    [0.95, 0.55],
    [-0.95, -0.3],
    [0.95, -0.3],
  ])
    mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.34, 10), mat(0x7a4f32), table, [x, 0.17, z]);

  // chairs (behind table, for mom and kid)
  const chairM = mat(0xc98e5a, 0.6);
  for (const [x, h] of [
    [-0.62, 0.45],
    [0.62, 0.45],
  ]) {
    mesh(new THREE.BoxGeometry(0.5, 0.05, 0.45), chairM, scene, [x, h, -0.4]);
    mesh(new THREE.BoxGeometry(0.5, 0.6, 0.05), chairM, scene, [x, h + 0.3, -0.62]);
    for (const [dx, dz] of [
      [-0.21, -0.18],
      [0.21, -0.18],
      [-0.21, 0.18],
      [0.21, 0.18],
    ])
      mesh(new THREE.CylinderGeometry(0.025, 0.025, h, 8), chairM, scene, [
        x + dx,
        h / 2,
        -0.4 + dz,
      ]);
  }
  // booster cushion for the kid
  mesh(new THREE.BoxGeometry(0.42, 0.14, 0.38), mat(0x6c8fd6, 0.8), scene, [0.62, 0.54, -0.38]);

  // two empty plates + glasses for mom and kid
  const plateM = mat(0xfdfdfb, 0.25);
  for (const x of [-0.62, 0.62]) {
    mesh(new THREE.CylinderGeometry(0.16, 0.13, 0.02, 32), plateM, scene, [x, 0.795, 0.12]);
    mesh(
      new THREE.CylinderGeometry(0.045, 0.04, 0.14, 20),
      mat(0xcfe8ff, 0.05, { transparent: true, opacity: 0.55 }),
      scene,
      [x + (x < 0 ? -0.24 : 0.24), 0.855, 0.0],
    );
  }
}

// The burnt, sunken cake on a plate.
export function makeCake() {
  const g = new THREE.Group();
  const plate = mesh(
    new THREE.CylinderGeometry(0.3, 0.25, 0.025, 40),
    mat(0xfdfdfb, 0.25),
    g,
    [0, 0.012, 0],
  );
  // lathe profile: base -> side -> sunken burnt top
  const pts = [];
  pts.push(new THREE.Vector2(0.0, 0.0));
  pts.push(new THREE.Vector2(0.22, 0.0));
  pts.push(new THREE.Vector2(0.225, 0.06));
  pts.push(new THREE.Vector2(0.215, 0.13));
  pts.push(new THREE.Vector2(0.19, 0.15));
  pts.push(new THREE.Vector2(0.12, 0.12));
  pts.push(new THREE.Vector2(0.05, 0.085));
  pts.push(new THREE.Vector2(0.0, 0.08));
  const geo = new THREE.LatheGeometry(pts, 48);
  // vertex colours: golden-brown sides, charred top, plus lumpy deformation
  const pos = geo.attributes.position;
  const colors = [];
  const cSide = new THREE.Color(0x9a5b2c);
  const cBurn = new THREE.Color(0x1f120c);
  const cMid = new THREE.Color(0x4a2a16);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const y = pos.getY(i);
    const z = pos.getZ(i);
    const a = Math.atan2(z, x);
    const lump = 1 + 0.04 * Math.sin(a * 5) + 0.03 * Math.sin(a * 11 + 1.3);
    pos.setX(i, x * lump);
    pos.setZ(i, z * lump);
    pos.setY(
      i,
      y + (y > 0.05 ? 0.02 * Math.sin(a * 3 + 0.5) - 0.015 * Math.max(0, Math.cos(a)) : 0),
    );
    const top = Math.min(1, Math.max(0, (y - 0.09) / 0.05));
    const c = cSide
      .clone()
      .lerp(cMid, Math.min(1, Math.max(0, (y - 0.06) / 0.05)))
      .lerp(cBurn, top);
    colors.push(c.r, c.g, c.b);
  }
  geo.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  const cake = mesh(geo, mat(0xffffff, 0.9, { vertexColors: true }), g, [0, 0.025, 0]);
  // a crack and a missing chunk (charcoal lumps)
  for (const [x, z, s] of [
    [0.05, 0.03, 0.026],
    [-0.07, -0.04, 0.022],
    [0.1, -0.08, 0.018],
    [-0.02, 0.09, 0.02],
    [-0.11, 0.06, 0.016],
  ])
    mesh(
      new THREE.DodecahedronGeometry(s, 0),
      mat(0x120a06, 0.95),
      g,
      [x, 0.125, z],
      [s * 40, s * 70, 0],
      [1.3, 0.55, 1.1],
    );
  return { group: g, cake, plate };
}

// A fork with an optional bite of cake on it.
export function makeFork() {
  const g = new THREE.Group();
  const steel = mat(0xd9dde2, 0.25, { metalness: 0.6 });
  mesh(new THREE.BoxGeometry(0.022, 0.2, 0.01), steel, g, [0, 0.1, 0]);
  for (const x of [-0.015, -0.005, 0.005, 0.015])
    mesh(new THREE.BoxGeometry(0.005, 0.06, 0.006), steel, g, [x, 0.23, 0]);
  const bite = mesh(
    new THREE.DodecahedronGeometry(0.035, 0),
    mat(0x3a2214, 0.9),
    g,
    [0, 0.24, 0.02],
    null,
    [1, 0.8, 1],
  );
  return { group: g, bite };
}

export function makeSmoke(tex, count = 9) {
  const sprites = [];
  const g = new THREE.Group();
  for (let i = 0; i < count; i++) {
    const m = new THREE.SpriteMaterial({
      map: tex,
      color: 0x6d6a66,
      transparent: true,
      opacity: 0,
      depthWrite: false,
    });
    const s = new THREE.Sprite(m);
    g.add(s);
    sprites.push(s);
  }
  return { group: g, sprites };
}

// Smoke puffs rise and fade in a loop: phase is a pure function of time.
export function poseSmoke(sm, t, amount, spread = 0.12) {
  const n = sm.sprites.length;
  for (let i = 0; i < n; i++) {
    const life = 1.8;
    const ph = ((t + (i * life) / n) % life) / life;
    const s = sm.sprites[i];
    const sway = Math.sin(ph * 5 + i * 1.7) * 0.05;
    s.position.set(
      Math.sin(i * 2.3) * spread * 0.6 + sway,
      0.12 + ph * 0.55,
      Math.cos(i * 1.9) * spread * 0.4,
    );
    const sc = 0.12 + ph * 0.3;
    s.scale.set(sc, sc, sc);
    s.material.opacity = amount * Math.sin(Math.PI * ph) * 0.55;
  }
}
