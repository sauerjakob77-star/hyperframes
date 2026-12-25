// Painted water that can spin into a whirlpool: a polar grid whose funnel is computed on the CPU (so riders can sit
// on it and the ink pass sees the real shape) and a shader that adds spiral foam and a dark throat.
import * as THREE from "three";
import { waterFar, waterNear } from "../bridge/paint";
import { LFB, untone } from "../bridge/shade";
import type { WorldLook } from "../bridge/lights";

const DECL = `#include <common>
varying vec3 vWP;
uniform vec3 wNearC, wMidC, wFarC, wCrest, wTrough, wGlint, wShade;
uniform sampler2D wNearTex, wFarTex;
uniform float wTime, uSwirl, uSpin, uScale, uDark, uFlow, uFoam;
uniform vec2 uCentre;`;
const COLOUR = `
  vec3 wV = vWP - cameraPosition;
  float wd = length(wV);
  float wDep = asin(clamp(-wV.y / wd, 0.0, 1.0));
  float wf = 1.0 - smoothstep(0.0, 0.42, wDep);
  vec3 wc = mix(mix(wNearC, wMidC, smoothstep(0.0, 0.55, wf)), wFarC, smoothstep(0.55, 1.0, wf));
  vec2 wp = vWP.xz / uScale + vec2(0.35 * wTime, uFlow);
  vec4 mk = mix(texture2D(wNearTex, wp / 8.0), texture2D(wFarTex, wp / 40.0 + 0.37), smoothstep(25.0, 90.0, wd / uScale));
  mk *= 1.0 - 0.8 * uSwirl;
  wc = mix(wc, wTrough, mk.g * 0.6);
  wc = mix(wc, wCrest, mk.r * 0.7);
  wc = mix(wc, wGlint, mk.b * (0.3 + 0.5 * wf));
  vec2 q = (vWP.xz - uCentre) / uScale;
  float r = length(q), th = atan(q.y, q.x) - uSpin;
  float lg = log(r + 1.5);
  float s1 = sin(4.0 * th + 7.0 * lg + 0.5 * sin(3.0 * th + r * 0.21));
  float s2 = sin(9.0 * th + 15.0 * lg + 0.9 * sin(2.0 * th - r * 0.33));
  wc = mix(wc, wTrough, uSwirl * 0.55 * smoothstep(0.1, 0.35, -s1));
  wc = mix(wc, wCrest, uSwirl * 0.5 * smoothstep(0.62, 0.72, s1));
  wc = mix(wc, vec3(0.95), uSwirl * uFoam * smoothstep(0.9, 0.95, s2) * smoothstep(-0.2, 0.6, s1));
  wc = mix(wc, vec3(0.006, 0.03, 0.07), uSwirl * smoothstep(0.35, 0.95, -vWP.y / max(uDark, 0.01)));
  diffuseColor.rgb = wc;`;

export type WaterMat = {
  mat: THREE.MeshLambertMaterial;
  u: Record<string, THREE.IUniform>;
  look: (w: WorldLook["water"]) => void;
};
export const waterMat = (scale = 1): WaterMat => {
  const near = waterNear();
  const far = waterFar();
  for (const t of [near, far]) {
    t.colorSpace = THREE.NoColorSpace;
    t.anisotropy = 16;
    t.needsUpdate = true;
  }
  const col = () => ({ value: new THREE.Color() });
  const u: Record<string, THREE.IUniform> = {
    wNearC: col(),
    wMidC: col(),
    wFarC: col(),
    wCrest: col(),
    wTrough: col(),
    wGlint: col(),
    wShade: { value: new THREE.Vector3(0.5, 0.56, 0.72) },
    wNearTex: { value: near },
    wFarTex: { value: far },
    wTime: { value: 0 },
    uSwirl: { value: 0 },
    uSpin: { value: 0 },
    uScale: { value: scale },
    uDark: { value: 1 },
    uFlow: { value: 0 },
    uFoam: { value: 0.8 },
    uCentre: { value: new THREE.Vector2() },
  };
  const mat = new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide });
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vWP;")
      .replace(
        "#include <project_vertex>",
        "#include <project_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;",
      );
    sh.fragmentShader = sh.fragmentShader
      .replace("#include <common>", DECL)
      .replace("#include <map_fragment>", COLOUR)
      .replace("#include <lights_fragment_begin>", "float sunVis = 1.0;\n" + LFB)
      .replace(
        "#include <lights_fragment_end>",
        "#include <lights_fragment_end>\n  reflectedLight.directDiffuse = diffuseColor.rgb * mix(wShade, vec3(1.0), sunVis);\n  reflectedLight.indirectDiffuse = vec3(0.0);",
      );
  };
  mat.customProgramCacheKey = () => "lakeWater2";
  const look = (w: WorldLook["water"]) => {
    untone(w.near, u.wNearC.value);
    untone(w.mid, u.wMidC.value);
    untone(w.far, u.wFarC.value);
    untone(w.crest, u.wCrest.value);
    untone(w.trough, u.wTrough.value);
    untone(w.glint, u.wGlint.value);
    u.wShade.value.set(...w.shade);
  };
  return { mat, u, look };
};

/** funnel height below the calm level at radius r */
export const funnel = (r: number, depth: number, w: number) => -depth / (1 + (r / w) ** 2) ** 1.1;

const NR = 90,
  NA = 120;
export class SwirlDisc {
  mesh: THREE.Mesh;
  private g = new THREE.BufferGeometry();
  constructor(
    public rOut: number,
    public m: WaterMat,
  ) {
    this.g.setAttribute(
      "position",
      new THREE.BufferAttribute(new Float32Array(NR * (NA + 1) * 3), 3),
    );
    this.g.setAttribute(
      "normal",
      new THREE.BufferAttribute(new Float32Array(NR * (NA + 1) * 3), 3),
    );
    this.g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(NR * (NA + 1) * 2), 2));
    const idx: number[] = [];
    for (let i = 0; i < NR - 1; i++)
      for (let k = 0; k < NA; k++) {
        const a = i * (NA + 1) + k,
          b = a + NA + 1;
        idx.push(a, a + 1, b + 1, a, b + 1, b);
      }
    this.g.setIndex(idx);
    this.mesh = new THREE.Mesh(this.g, m.mat);
    this.mesh.frustumCulled = false;
    this.mesh.receiveShadow = true;
  }
  /** depth 0 = calm; hole = inner radius left open (tub drain); sx stretches it to an ellipse */
  set(depth: number, w: number, hole = 0.0001, sx = 1) {
    const p = this.g.attributes.position.array as Float32Array,
      n = this.g.attributes.normal.array as Float32Array;
    for (let i = 0; i < NR; i++) {
      const r = hole + (this.rOut - hole) * (i / (NR - 1)) ** 2;
      const y = funnel(r, depth, w),
        dy = (funnel(r + 0.01, depth, w) - y) / 0.01,
        nl = Math.hypot(1, dy);
      const st = 1 + (sx - 1) * (r / this.rOut) ** 2;
      for (let k = 0; k <= NA; k++) {
        const a = (k / NA) * Math.PI * 2,
          o = (i * (NA + 1) + k) * 3,
          c = Math.cos(a),
          s = Math.sin(a);
        p[o] = r * c * st;
        p[o + 1] = y;
        p[o + 2] = r * s;
        n[o] = (-dy * c) / nl;
        n[o + 1] = 1 / nl;
        n[o + 2] = (-dy * s) / nl;
      }
    }
    this.g.attributes.position.needsUpdate = true;
    this.g.attributes.normal.needsUpdate = true;
  }
}
