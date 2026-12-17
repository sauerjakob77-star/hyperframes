// "Papas Kuchen" — a deterministic Three.js short for HyperFrames.
import * as THREE from "../lib/three.module.min.js";
import { evalPose, evalKeys, spring, blinkAt, mulberry32, clamp } from "./engine.js";
import { makeHuman, poseHuman, HUMAN_DEFAULTS, makeDog, poseDog, DOG_DEFAULTS } from "./rig.js";
import { makeSet, makeCake, makeFork, makeSmoke, poseSmoke, smokeTexture } from "./set.js";
import { SHOTS, ANIM, BLINKS, PROPS, CAST } from "./anim.js";

const READY_KEY = "papas-kuchen";
const root = document.querySelector("[data-composition-id]");
const W = Number(root.dataset.width);
const H = Number(root.dataset.height);
const canvas = document.getElementById("film");

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x3a2a20);
scene.fog = new THREE.Fog(0x3a2a20, 7, 14);
const camera = new THREE.PerspectiveCamera(34, W / H, 0.05, 40);

// ---------------- lights: warm key, cool rim, warm pendant, soft fill
scene.add(new THREE.HemisphereLight(0xffeedd, 0x6a4a38, 0.75));
const key = new THREE.DirectionalLight(0xffd6a8, 2.4);
key.position.set(-2.2, 3.6, 3.2);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -2.6;
key.shadow.camera.right = 2.6;
key.shadow.camera.top = 3;
key.shadow.camera.bottom = -1;
key.shadow.camera.near = 0.5;
key.shadow.camera.far = 10;
key.shadow.bias = -0.0004;
key.shadow.normalBias = 0.02;
key.shadow.radius = 4;
scene.add(key);
const rim = new THREE.DirectionalLight(0x9cc4ff, 1.3);
rim.position.set(2.5, 2.8, -2.5);
scene.add(rim);
const pendant = new THREE.PointLight(0xffc27a, 6, 4.5, 1.6);
pendant.position.set(0, 2.15, 0.1);
scene.add(pendant);
const fill = new THREE.DirectionalLight(0xffe9d6, 0.5);
fill.position.set(1.5, 1.2, 4);
scene.add(fill);

// ---------------- set + cast
makeSet(scene);
const people = {};
for (const [name, cfg] of Object.entries(CAST)) {
  const h = makeHuman(cfg);
  scene.add(h.root);
  people[name] = h;
}
const dog = makeDog();
scene.add(dog.root);

const cake = makeCake();
scene.add(cake.group);
const smokeTex = smokeTexture();
const smoke = makeSmoke(smokeTex, 10);
cake.group.add(smoke.group);

// forks held in the right hand of each eater
const forks = {};
for (const name of ["mom", "kid", "dad"]) {
  const f = makeFork();
  people[name].arms.r.hand.add(f.group);
  f.group.position.set(0.0, -0.02, 0.05);
  f.group.rotation.set(-1.2, 0, 0.1);
  forks[name] = f;
}

// cake crumb on the floor for the dog, and spit crumbs
const crumbMat = new THREE.MeshStandardMaterial({ color: 0x2d1a10, roughness: 0.9 });
const floorBite = new THREE.Mesh(new THREE.DodecahedronGeometry(0.03, 0), crumbMat);
floorBite.scale.set(1.2, 0.7, 1);
floorBite.castShadow = true;
scene.add(floorBite);
const rnd = mulberry32(4242);
const spit = [];
for (let i = 0; i < 14; i++) {
  const m = new THREE.Mesh(new THREE.DodecahedronGeometry(0.012 + rnd() * 0.014, 0), crumbMat);
  scene.add(m);
  spit.push({
    m,
    vx: (rnd() - 0.5) * 0.9,
    vy: 0.6 + rnd() * 0.9,
    vz: 1.2 + rnd() * 1.1,
    d: rnd() * 0.06,
  });
}

// ---------------- camera from shot list (hard cuts, gentle eased drift inside a shot)
function shotAt(t) {
  for (const s of SHOTS) if (t >= s.t0 && t < s.t1) return s;
  return SHOTS[SHOTS.length - 1];
}
const _p = new THREE.Vector3();
const _q = new THREE.Vector3();
function poseCamera(t) {
  const s = shotAt(t);
  const x = clamp((t - s.t0) / (s.t1 - s.t0), 0, 1);
  const e = -(Math.cos(Math.PI * x) - 1) / 2;
  _p.set(...s.from).lerp(new THREE.Vector3(...s.to), e);
  _q.set(...s.lookFrom).lerp(new THREE.Vector3(...(s.lookTo || s.lookFrom)), e);
  camera.position.copy(_p);
  camera.fov = s.fov + ((s.fovTo ?? s.fov) - s.fov) * e;
  camera.updateProjectionMatrix();
  camera.lookAt(_q);
}

// ---------------- the cake rides on dad's hands while he holds it
const TABLE_Y = 0.775;
const _hr = new THREE.Vector3();
const _hl = new THREE.Vector3();
function heldCakePos(t) {
  const p = evalPose(ANIM.dad, Object.assign({}, HUMAN_DEFAULTS, CAST.dad.defaults), t);
  poseHuman(people.dad, p, t);
  people.dad.root.updateMatrixWorld(true);
  people.dad.arms.r.hand.getWorldPosition(_hr);
  people.dad.arms.l.hand.getWorldPosition(_hl);
  const m = _hr.clone().add(_hl).multiplyScalar(0.5);
  // plate rests on the hands, its centre a little in front of them
  m.x += Math.sin(p.twist) * 0.12;
  m.z += Math.cos(p.twist) * 0.12;
  m.y = Math.max(m.y + 0.04, TABLE_Y);
  return { pos: m, twist: p.twist };
}
let LAND = null;

// ---------------- pose everything at time t
function poseAt(t) {
  poseCamera(t);
  if (!LAND) LAND = heldCakePos(PROPS.landT).pos.clone();
  const carry = clamp(evalKeys(PROPS.carry, t), 0, 1);
  const held = carry > 0 ? heldCakePos(t) : { pos: LAND, twist: 0 };
  for (const [name, h] of Object.entries(people)) {
    const p = evalPose(ANIM[name], Object.assign({}, HUMAN_DEFAULTS, CAST[name].defaults), t);
    p.lidU = Math.max(p.lidU, blinkAt(t, BLINKS[name] || []));
    poseHuman(h, p, t);
    const f = forks[name];
    f.group.visible = evalKeys(PROPS[name + "Fork"], t) > 0.5;
    f.bite.visible = evalKeys(PROPS[name + "Bite"], t) > 0.5;
  }
  // dog with spring-driven ears
  const dp = evalPose(ANIM.dog, DOG_DEFAULTS, t);
  dp.lidU = Math.max(dp.lidU, blinkAt(t, BLINKS.dog || []));
  const headMove = (tt) => evalKeys(ANIM.dog.hx, tt) ?? 0;
  const earS = spring(headMove, t, { t0: Math.max(0, t - 2), k: 120, c: 7 }) - headMove(t);
  poseDog(dog, dp, t, earS);

  // cake: on dad's hands (carry = 1) or resting where he set it down (carry = 0)
  cake.group.position.copy(LAND).lerp(held.pos, carry);
  cake.group.rotation.y = held.twist * carry;
  const squash = evalKeys(PROPS.cakeSquash, t);
  cake.cake.scale.set(1 + squash * 0.08, 1 - squash * 0.15, 1 + squash * 0.08);
  cake.group.rotation.z = evalKeys(PROPS.cakeTilt, t);
  poseSmoke(smoke, t, evalKeys(PROPS.smoke, t));

  // floor bite for the dog
  floorBite.visible = evalKeys(PROPS.floorBite, t) > 0.5;
  floorBite.position.set(...PROPS.floorBitePos);

  // spit crumbs fly from the kid's mouth
  const ts = t - PROPS.spitT;
  const mouth = new THREE.Vector3();
  people.kid.mouthG.getWorldPosition(mouth);
  for (const c of spit) {
    const tt = ts - c.d;
    c.m.visible = tt > 0 && tt < 0.9;
    if (c.m.visible)
      c.m.position.set(
        mouth.x + c.vx * tt,
        mouth.y + c.vy * tt - 4.9 * tt * tt,
        mouth.z + 0.05 + c.vz * tt,
      );
  }
}

// ---------------- HyperFrames seek protocol
const pixel = new Uint8Array(4);
function draw(t) {
  poseAt(t);
  renderer.render(scene, camera);
  const gl = renderer.getContext();
  gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
}

async function setup() {
  await renderer.compileAsync(scene, camera);
  draw(0);
}

const ready = setup();
window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady[READY_KEY] = ready;

let queue = ready;
window.addEventListener("hf-seek", (event) => {
  const { time } = event.detail;
  queue = queue.catch(() => {}).then(() => draw(time));
  event.detail.waitUntil(queue);
});
