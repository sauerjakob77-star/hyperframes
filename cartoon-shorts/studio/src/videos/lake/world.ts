// Lights, sky, clouds and sprite plumbing around the sets; update() poses shot `id` at frame f (pure function).
import * as THREE from "three";
import { V } from "../bridge/build";
import { cloudHD, ctex } from "../bridge/paint";
import { CHAR, TONE, untone } from "../bridge/shade";
import { NOINK } from "../bridge/ink";
import { Actor, Fx, Pool, Stage, setLight } from "./cast";
import { LIGHTS, LOOK, Light } from "./lights";
import { buildSets, Sets } from "./sets";
import { camAt, FPS, SHOTS, ShotR } from "./shots";

const glow = (key: string, soft: boolean) =>
  ctex(key, 256, 256, (g) => {
    const gr = g.createRadialGradient(128, 128, soft ? 0 : 114, 128, 128, 128);
    gr.addColorStop(0, soft ? "rgba(255,255,255,.6)" : "rgba(255,255,255,1)");
    if (soft) gr.addColorStop(0.35, "rgba(255,255,255,.28)");
    gr.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = gr;
    g.fillRect(0, 0, 256, 256);
  });

export class World {
  root = new THREE.Group();
  sets: Sets;
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 1.1);
  private sun = new THREE.DirectionalLight("#fff0d6", 2.6);
  private skyMat: THREE.ShaderMaterial;
  private sky: THREE.Mesh;
  private fog = new THREE.Fog("#bccbec", 25, 420);
  private disc: THREE.Sprite;
  private halo: THREE.Sprite;
  private clouds: THREE.Mesh[] = [];
  private maps: Record<"day" | "golden", THREE.Texture[]>;
  private suns = new Map<number, THREE.Vector3>();
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4();
  private v = new THREE.Vector3();
  private sph = new THREE.Sphere();

  constructor() {
    const R = this.root;
    const c = () => ({ value: new THREE.Color() });
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: c(), c1: c(), c2: c(), c3: c(), c4: c(), e: { value: new THREE.Vector4() } },
      vertexShader:
        "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el));
          c = mix(c, c2, smoothstep(e.x, e.y, el)); c = mix(c, c3, smoothstep(e.y, e.z, el)); c = mix(c, c4, smoothstep(e.z, e.w, el));
          gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide,
      depthWrite: false,
      fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), this.skyMat);
    this.sky.renderOrder = -1;
    this.sky.frustumCulled = false;
    this.sky.layers.set(NOINK);
    this.disc = new THREE.Sprite(
      new THREE.SpriteMaterial({
        map: glow("sunDisc", false),
        color: new THREE.Color(6, 4.4, 2.4),
        fog: false,
        depthWrite: false,
      }),
    );
    this.halo = new THREE.Sprite(
      new THREE.SpriteMaterial({
        map: glow("sunHalo", true),
        fog: false,
        depthWrite: false,
        transparent: true,
        blending: THREE.AdditiveBlending,
      }),
    );
    this.disc.renderOrder = -0.5;
    this.halo.renderOrder = 5;
    for (const m of [this.disc, this.halo]) {
      m.frustumCulled = false;
      m.layers.set(NOINK);
    }
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(2048, 2048);
    R.add(this.sky, this.disc, this.halo, this.hemi, this.sun, this.sun.target);
    this.maps = {
      day: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.day.cloud)),
      golden: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.golden.cloud)),
    };
    for (let i = 0; i < 11; i++) {
      const a = (i / 11) * Math.PI * 2 + 0.3,
        d = 620 + (i % 3) * 60,
        w = 130 + (i % 4) * 30;
      const m = new THREE.Mesh(
        new THREE.PlaneGeometry(1, 1),
        new THREE.MeshBasicMaterial({
          color: new THREE.Color(1.1, 1.1, 1.1),
          transparent: true,
          depthWrite: false,
          fog: false,
        }),
      );
      m.position.set(Math.cos(a) * d, 110 + (i % 4) * 42, Math.sin(a) * d);
      m.scale.set(w, w / 2, 1);
      m.layers.set(NOINK);
      this.clouds.push(m);
      R.add(m);
    }
    this.sets = buildSets();
    for (const k of ["lake", "fall", "cut", "deep", "tub", "head"] as const) R.add(this.sets[k].g);
  }

  /** camera-relative sun, frozen per shot */
  private shotSun(s: ShotR) {
    let v = this.suns.get(s.id);
    if (v) return v;
    let fx = 0,
      fz = 0;
    for (let f = s.fa; f < s.fb; f += 4) {
      const c = camAt(s, f / FPS),
        x = c.look[0] - c.pos[0],
        z = c.look[2] - c.pos[2],
        n = Math.hypot(x, z) || 1;
      fx += x / n;
      fz += z / n;
    }
    const n = Math.hypot(fx, fz) || 1;
    fx /= n;
    fz /= n;
    const L = LIGHTS[s.light],
      az = THREE.MathUtils.degToRad(s.sunAz ?? L.az),
      el = THREE.MathUtils.degToRad(s.sunEl ?? L.el);
    v = new THREE.Vector3(
      (fx * Math.cos(az) - fz * Math.sin(az)) * Math.cos(el),
      Math.sin(el),
      (fz * Math.cos(az) + fx * Math.sin(az)) * Math.cos(el),
    ).normalize();
    this.suns.set(s.id, v);
    return v;
  }
  private actor(i: number) {
    while (this.actors.length <= i) this.actors.push(new Actor(this.root));
    return this.actors[i];
  }
  private fx(i: number) {
    while (this.fxs.length <= i) this.fxs.push(new Fx(this.root));
    return this.fxs[i];
  }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const s = SHOTS[id - 1],
      t = f / FPS,
      L = LIGHTS[s.light],
      K = LOOK[s.light],
      c = camAt(s, t);
    const pal: "day" | "golden" = s.light === "golden" ? "golden" : "day";
    cam.position.set(...c.pos);
    cam.up.set(0, 1, 0);
    cam.lookAt(...c.look);
    cam.rotateZ(c.roll);
    cam.fov = c.fov;
    cam.near = 0.2;
    cam.far = 1500;
    cam.updateProjectionMatrix();
    cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...c.look),
      dist = cam.position.distanceTo(focus),
      dir = this.shotSun(s);
    // light rig
    this.hemi.color.set(L.sky);
    this.hemi.groundColor.set(L.ground);
    this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol);
    this.sun.intensity = L.sunI;
    const lampLit = s.light === "mine";
    this.sun.castShadow = true;
    let R = THREE.MathUtils.clamp(dist * 1.15 + 7, 12, 110);
    if (pal === "golden") R = Math.max(R, 30);
    this.sun.position.copy(focus).addScaledVector(dir, 220);
    this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera;
    sc.left = -R;
    sc.right = R;
    sc.top = R;
    sc.bottom = -R;
    sc.near = 20;
    sc.far = 480;
    sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias;
    this.sun.shadow.normalBias = L.normalBias * (R / 12) * 1.6;
    TONE.uLitCol.value.set(...L.lit);
    TONE.uShadeCol.value.set(...L.shade);
    TONE.uShadeLift.value.set(...L.lift);
    // underground everything lies in the roof's shadow: let the shade tone carry the lamp light
    if (s.set === "cut") {
      if (lampLit) TONE.uShadeCol.value.set(0.86, 0.68, 0.62);
      else TONE.uShadeCol.value.set(0.62, 0.52, 0.54);
    }
    if (s.set === "deep") TONE.uShadeCol.value.set(0.42, 0.46, 0.62);
    TONE.uLambert.value = L.lambert;
    TONE.uSideK.value = L.sideK;
    TONE.uTerm.value = L.term;
    TONE.uBounce.value.set(...K.bounce);
    TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint);
    CHAR.uCharShade.value = L.charShade;
    CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad;
    CHAR.uSideTint.value.set(...L.sideTint);
    // sky, fog, sun, clouds
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((d) => THREE.MathUtils.degToRad(d));
    su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    untone(L.fog, this.fog.color);
    this.fog.near = L.fogNear;
    this.fog.far = L.fogFar;
    if (!lampLit) {
      this.fog.near = Math.max(L.fogNear, 60);
      this.fog.far = 520;
    }
    scene.fog = this.fog;
    scene.background = null;
    this.disc.visible = this.halo.visible = pal === "golden";
    if (pal === "golden") {
      this.disc.position.copy(cam.position).addScaledVector(dir, 900);
      this.disc.scale.setScalar(1800 * Math.tan(THREE.MathUtils.degToRad(1.7)));
      this.halo.position.copy(this.disc.position);
      this.halo.scale.setScalar(1800 * Math.tan(THREE.MathUtils.degToRad(24)));
      this.halo.material.color.set(L.sunDisc).multiplyScalar(1.1);
    }
    this.clouds.forEach((m, i) => {
      m.lookAt(cam.position.x, m.position.y, cam.position.z);
      (m.material as THREE.MeshBasicMaterial).map = this.maps[pal][i % 4];
    });
    // sets
    const S = this.sets;
    for (const k of ["lake", "fall", "cut", "deep", "tub", "head"] as const)
      S[k].g.visible = k === s.set;
    for (const w of [S.wm, S.fall.canal, S.fall.bottom.m, S.tub.water.m, S.cut.floodM]) {
      w.look(K.water);
      w.u.wTime.value = t * 1.6;
    }
    if (lampLit) S.cut.floodM.u.wShade.value.set(0.9, 0.95, 1);
    if (s.set === "fall") S.fall.bottom.m.u.wShade.value.set(0.7, 0.78, 0.92);
    // cast + effects
    setLight(pal, dir);
    const right = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0),
      st: Stage = { places: [], fx: [] };
    s.stage({ t, S, out: st, cam: { pos: cam.position, right } });
    this.frustum.setFromProjectionMatrix(
      this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse),
    );
    const used: Actor[] = [],
      fused: Fx[] = [];
    for (const p of st.places) {
      const k = p.scale ?? 1;
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y + 1.1 * k, p.z), 2 * k)))
        continue;
      const a = this.actor(used.length),
        [w, h, z] = p.size ?? [300, 500, 0.5];
      a.r = this.pool.req(p.key, w, h, z, p.draw);
      a.mesh.visible = true;
      a.mesh.position.set(p.x, p.y, p.z);
      a.mesh.rotation.set(
        0,
        p.yaw ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z),
        p.roll ?? 0,
      );
      a.mesh.scale.set(p.mirror ? -k : k, k, k);
      a.mesh.castShadow = L.actorShadow;
      used.push(a);
    }
    for (let i = used.length; i < this.actors.length; i++) this.actors[i].mesh.visible = false;
    for (const p of st.fx) {
      if (
        !this.frustum.intersectsSphere(
          this.sph.set(this.v.set(p.x, p.y, p.z), Math.max(Math.abs(p.w), p.h)),
        )
      )
        continue;
      const x = this.fx(fused.length);
      x.r = this.pool.req(p.key, p.cw, p.ch, 1, p.draw);
      x.use(!!p.soft);
      x.mesh.visible = true;
      x.mesh.position.set(p.x, p.y, p.z);
      if (p.flat) x.mesh.rotation.set(-Math.PI / 2, 0, p.rot ?? 0);
      else {
        x.mesh.quaternion.copy(cam.quaternion);
        x.mesh.rotateZ(p.rot ?? 0);
      }
      x.mesh.scale.set(p.w, p.h, 1);
      fused.push(x);
    }
    for (let i = fused.length; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush();
    for (const a of used) a.bind();
    for (const x of fused) x.bind();
    return focus;
  }
}
export type { Light };
