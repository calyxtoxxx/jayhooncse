// The Hill Above — a Three.js remake of the Atlas world.
//
// WORLD scale, not district scale: the hill sits at the origin, the Candy
// Kingdom is ~450 m east, the Ice Kingdom ~470 m west, each a walled city with a
// castle, a town of dozens of buildings, groves, fields, colonies and outlying
// hamlets. Distant mountain rings close the horizon so the map reads as a place
// with edges, not a diorama.
//
// One cel language throughout: toon bands, ink outlines, painted sky.

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { Sky } from 'three/addons/objects/Sky.js';

// ---------------------------------------------------------------------------
// Palette
// ---------------------------------------------------------------------------
const C = {
  skyTop: 0x5d4278,
  skyMid: 0xe8814f,
  skyHorizon: 0xf7c98a,
  grass: 0x79a648,
  grassDark: 0x557a36,
  grassLight: 0x9dc05e,
  path: 0xc9a173,
  rock: 0x8d8f93,
  snow: 0xf4f9ff,

  bark: 0x6d4b32,
  barkDark: 0x4b3323,
  roof: 0x4f7a4a,
  roofDark: 0x3a5c38,
  plaster: 0xf0e6d2,
  timber: 0x4a3826,
  window: 0xffcf7a,
  door: 0xa8342f,
  cloth: [0xe2604c, 0xf0c05a, 0x7fb0d8],

  candyCream: 0xf6e6c8,
  candyVanilla: 0xfff6e6,
  candyPink: 0xef7f9e,
  candyRose: 0xd9557a,
  candyMint: 0x8fd8bf,
  candyBerry: 0x9a4b86,
  syrup: 0x9c5a24,

  ice: 0x9dc4e6,
  iceDeep: 0x5f8fc4,
  iceWhite: 0xe8f4ff,
  iceGlow: 0x7fe4ff,
  warmGlow: 0xffb268,
  cave: 0x141c2c,

  ink: 0x171021,
};

// ---------------------------------------------------------------------------
// Renderer / scene / camera
// ---------------------------------------------------------------------------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.9;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xf0bb8e, 620, 3200);

const camera = new THREE.PerspectiveCamera(48, innerWidth / innerHeight, 0.5, 26000);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minDistance = 12;
controls.maxDistance = 1500;

// world layout --------------------------------------------------------------
const WORLD = {
  hill: new THREE.Vector3(0, 0, 0),
  candy: new THREE.Vector3(455, 0, -325),
  ice: new THREE.Vector3(-470, 0, 190),
};

// ---------------------------------------------------------------------------
// Atmosphere: physical sky + image-based lighting from it
// ---------------------------------------------------------------------------
let sky, sunDir = new THREE.Vector3();

function buildSky() {
  sky = new Sky();
  sky.scale.setScalar(12000);
  const u = sky.material.uniforms;
  u.turbidity.value = 3.4;
  u.rayleigh.value = 1.35;
  u.mieCoefficient.value = 0.006;
  u.mieDirectionalG.value = 0.82;
  // low golden sun
  const elevation = 26.0;
  const azimuth = 116;
  const phi = THREE.MathUtils.degToRad(90 - elevation);
  const theta = THREE.MathUtils.degToRad(azimuth);
  sunDir.setFromSphericalCoords(1, phi, theta);
  u.sunPosition.value.copy(sunDir);
  scene.add(sky);

  // environment lighting baked from the same sky
  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();
  const envScene = new THREE.Scene();
  const skyClone = new Sky();
  skyClone.scale.setScalar(12000);
  Object.assign(skyClone.material.uniforms, sky.material.uniforms);
  skyClone.material.uniforms.turbidity.value = u.turbidity.value;
  skyClone.material.uniforms.rayleigh.value = u.rayleigh.value;
  skyClone.material.uniforms.sunPosition.value.copy(sunDir);
  envScene.add(skyClone);
  const env = pmrem.fromScene(envScene, 0, 0.1, 1000);
  scene.environment = env.texture;
  scene.environmentIntensity = 0.55;
  scene.background = null;
  pmrem.dispose();

  // fog takes the horizon colour so distance still reads
  scene.fog = new THREE.FogExp2(0xcfae8a, 0.00042);
}

// The sky must exist before the sun and the environment are derived from it.
buildSky();


// ---------------------------------------------------------------------------
// Light
// ---------------------------------------------------------------------------
scene.add(new THREE.HemisphereLight(0xa8c4e8, 0x4a5236, 0.55));

const sun = new THREE.DirectionalLight(0xffd2a0, 3.1);
sun.position.copy(sunDir).multiplyScalar(600);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.near = 10;
sun.shadow.camera.far = 1400;
const S = 420;
sun.shadow.camera.left = -S;
sun.shadow.camera.right = S;
sun.shadow.camera.top = S;
sun.shadow.camera.bottom = -S;
sun.shadow.bias = -0.0009;
scene.add(sun);
scene.add(sun.target);

const rim = new THREE.DirectionalLight(0x9ab8ff, 0.5);
rim.position.set(-400, 200, -300);
scene.add(rim);

// ---------------------------------------------------------------------------
// Toon material + ink helpers
// ---------------------------------------------------------------------------
const gradient = (() => {
  const tex = new THREE.DataTexture(new Uint8Array([64, 128, 190, 255]), 4, 1, THREE.RedFormat);
  tex.minFilter = THREE.NearestFilter;
  tex.magFilter = THREE.NearestFilter;
  tex.needsUpdate = true;
  return tex;
})();

const cache = new Map();
function toon(color, opts) {
  // Cel pass: flat bands from the 4-step gradient, no physical sheen.
  const key = `t${color}${opts ? JSON.stringify(opts) : ''}`;
  if (cache.has(key)) return cache.get(key);
  const m = new THREE.MeshToonMaterial({
    color,
    gradientMap: gradient,
    ...(opts || {}),
  });
  cache.set(key, m);
  return m;
}
function glowMat(color, emissive, intensity = 1.8) {
  const key = `g${color}${emissive}${intensity}`;
  if (cache.has(key)) return cache.get(key);
  const m = new THREE.MeshToonMaterial({
    color,
    gradientMap: gradient,
    emissive: new THREE.Color(emissive),
    emissiveIntensity: intensity,
  });
  cache.set(key, m);
  return m;
}

const inkMat = new THREE.MeshBasicMaterial({ color: C.ink, side: THREE.BackSide, fog: true });
function ink(mesh, amount = 0.04) {
  // Inverted hull: a back-face copy of the primitive, slightly inflated.
  if (!mesh || !mesh.geometry || mesh.isInstancedMesh) return mesh;
  if (mesh.children.some((c) => c.userData.isInkHull)) return mesh;
  const hull = new THREE.Mesh(mesh.geometry, inkMat);
  hull.userData.isInkHull = true;
  hull.castShadow = false;
  hull.receiveShadow = false;
  hull.scale.setScalar(1 + amount);
  mesh.add(hull);
  return mesh;
}

const G = {
  box: new THREE.BoxGeometry(1, 1, 1),
  cyl: new THREE.CylinderGeometry(1, 1, 1, 16),
  cylLow: new THREE.CylinderGeometry(1, 1, 1, 8),
  sphere: new THREE.SphereGeometry(1, 14, 10),
  cone: new THREE.ConeGeometry(1, 1, 14),
  coneLow: new THREE.ConeGeometry(1, 1, 7),
};

// deterministic noise so the world is the same every load
let seed = 1337;
function rnd() {
  seed = (seed * 1664525 + 1013904223) % 4294967296;
  return seed / 4294967296;
}
const rr = (a, b) => a + (b - a) * rnd();

// ---------------------------------------------------------------------------
// Terrain — one continent of rolling hills with two settled plateaus
// ---------------------------------------------------------------------------
function smooth(t) {
  return t * t * (3 - 2 * t);
}
function bump(x, z, cx, cz, radius, height) {
  const d = Math.hypot(x - cx, z - cz) / radius;
  if (d >= 1) return 0;
  return height * smooth(1 - d);
}

function terrainHeight(x, z) {
  // the hill the treehouse stands on
  let h = bump(x, z, 0, 0, 120, 26);
  h += bump(x, z, -40, 55, 85, 8);
  h += bump(x, z, 60, -40, 80, 6);

  // kingdom plateaus, wide and flat on top
  const c = WORLD.candy;
  const dc = Math.hypot(x - c.x, z - c.z);
  if (dc < 260) h = Math.max(h, 26 * smooth(Math.min(1, (260 - dc) / 110)));
  const i = WORLD.ice;
  const di = Math.hypot(x - i.x, z - i.z);
  if (di < 250) h = Math.max(h, 21 * smooth(Math.min(1, (250 - di) / 100)));

  // broad rolling ground
  h += Math.sin(x * 0.011) * Math.cos(z * 0.009) * 6.5;
  h += Math.sin(x * 0.031 + 1.7) * Math.cos(z * 0.027) * 2.2;
  // the far rim climbs so the world has an edge you can see
  const r = Math.hypot(x, z);
  if (r > 1080) h += smooth(Math.min(1, (r - 1080) / 520)) * 130;
  return h;
}

function buildTerrain() {
  const size = 2400;
  const seg = 340;
  const geo = new THREE.PlaneGeometry(size, size, seg, seg);
  geo.rotateX(-Math.PI / 2);

  const pos = geo.attributes.position;
  const colors = new Float32Array(pos.count * 3);
  const cG = new THREE.Color(C.grass);
  const cGD = new THREE.Color(C.grassDark);
  const cGL = new THREE.Color(C.grassLight);
  const cP = new THREE.Color(C.path);
  const cS = new THREE.Color(C.snow);
  const cCandy = new THREE.Color(0xdcb98d);
  const cRock = new THREE.Color(C.rock);
  const cDeep = new THREE.Color(0x5d7f57);
  const tmp = new THREE.Color();

  const segDist = (x, z, ax, az, bx, bz) => {
    const vx = bx - ax, vz = bz - az;
    const t = Math.max(0, Math.min(1, ((x - ax) * vx + (z - az) * vz) / (vx * vx + vz * vz)));
    return Math.hypot(x - (ax + vx * t), z - (az + vz * t));
  };

  for (let k = 0; k < pos.count; k++) {
    const x = pos.getX(k);
    const z = pos.getZ(k);
    const y = terrainHeight(x, z);
    pos.setY(k, y);

    const e = 4.0;
    const slope =
      Math.abs(terrainHeight(x + e, z) - y) + Math.abs(terrainHeight(x, z + e) - y);
    tmp.copy(cG).lerp(cGD, Math.min(1, slope * 0.14));
    tmp.lerp(cGL, 0.12 + 0.16 * Math.sin(x * 0.05) * Math.cos(z * 0.043));

    // trails: hill to both kingdoms, and out to the horizon
    const d1 = segDist(x, z, 0, 90, WORLD.candy.x - 150, WORLD.candy.z + 120);
    const d2 = segDist(x, z, 0, 80, WORLD.ice.x + 160, WORLD.ice.z - 110);
    const near = Math.min(d1, d2);
    if (near < 9) tmp.lerp(cP, smooth(1 - near / 9) * 0.92);

    // snow country around the ice kingdom
    const di = Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z);
    if (di < 215) tmp.lerp(cS, smooth(Math.min(1, (215 - di) / 105)) * 0.94);

    // candy plateau: peanut brittle
    const dc = Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z);
    if (dc < 200) tmp.lerp(cCandy, smooth(Math.min(1, (200 - dc) / 95)) * 0.62);

    // exposed rock high up, deep green in the hollows
    if (y > 78) tmp.lerp(cRock, smooth(Math.min(1, (y - 78) / 60)) * 0.7);
    if (y < 2) tmp.lerp(cDeep, 0.35);

    colors[k * 3] = tmp.r;
    colors[k * 3 + 1] = tmp.g;
    colors[k * 3 + 2] = tmp.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();

  const gt = groundTextures();
  const mesh = new THREE.Mesh(
    geo,
    new THREE.MeshToonMaterial({
      vertexColors: true,
      map: gt.map,
      gradientMap: gradient,
    })
  );
  mesh.receiveShadow = true;
  scene.add(mesh);
}

// ---------------------------------------------------------------------------
// Grass + flower instancing, dense near the settlements
// ---------------------------------------------------------------------------
function scatterGrass() {
  const blade = new THREE.PlaneGeometry(0.26, 0.62);
  const bladeTex = textureLoader.load('assets/textures/leafy_grass/diffuse.jpg');
  bladeTex.wrapS = bladeTex.wrapT = THREE.RepeatWrapping;
  bladeTex.colorSpace = THREE.SRGBColorSpace;
  const mats = [0x9dbf63, 0x86b04d, 0xb0cf72].map((c) =>
    new THREE.MeshToonMaterial({
      color: c,
      map: bladeTex,
      gradientMap: gradient,
      side: THREE.DoubleSide,
    })
  );

  const total = 46000;
  const per = Math.floor(total / mats.length);
  const m = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const e = new THREE.Euler();
  const s = new THREE.Vector3();
  const p = new THREE.Vector3();

  const centres = [
    { p: WORLD.hill, r: 240, w: 0.55 },
    { p: WORLD.candy, r: 230, w: 0.2 },
    { p: WORLD.ice, r: 220, w: 0.05 },
  ];

  mats.forEach((mat) => {
    const inst = new THREE.InstancedMesh(blade, mat, per);
    inst.castShadow = false;
    inst.receiveShadow = false;
    let n = 0;
    for (let i = 0; i < per; i++) {
      const c = centres[Math.floor(rnd() * centres.length)];
      const a = rnd() * Math.PI * 2;
      const r = Math.pow(rnd(), 0.55) * c.r;
      const x = c.p.x + Math.cos(a) * r;
      const z = c.p.z + Math.sin(a) * r;
      if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 96) continue;
      if (Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 104) continue;
      if (rnd() > c.w) continue;
      const y = terrainHeight(x, z);
      p.set(x, y + 0.5, z);
      e.set(0, rnd() * Math.PI, (rnd() - 0.5) * 0.26);
      q.setFromEuler(e);
      const k = rr(0.4, 0.95);
      s.set(k, k * rr(0.8, 1.4), k);
      m.compose(p, q, s);
      inst.setMatrixAt(n++, m);
    }
    inst.count = n;
    inst.instanceMatrix.needsUpdate = true;
    scene.add(inst);
  });

  // flower speckles
  const fgeo = new THREE.SphereGeometry(0.22, 5, 4);
  [0xfff1c9, 0xf7a8c4, 0xffd166].forEach((c) => {
    const inst = new THREE.InstancedMesh(fgeo, toon(c), 6000);
    let n = 0;
    for (let i = 0; i < 6000; i++) {
      const a = rnd() * Math.PI * 2;
      const r = rr(20, 300);
      const x = Math.cos(a) * r;
      const z = Math.sin(a) * r;
      if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 110) continue;
      if (Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 120) continue;
      m.makeTranslation(x, terrainHeight(x, z) + 0.7, z);
      inst.setMatrixAt(n++, m);
    }
    inst.count = n;
    inst.instanceMatrix.needsUpdate = true;
    scene.add(inst);
  });
}

// ---------------------------------------------------------------------------
// Shared prop builders (used by the towns)
// ---------------------------------------------------------------------------
function tree(x, z, s = 1, kind = 'round') {
  const y = terrainHeight(x, z);
  const g = new THREE.Group();
  g.position.set(x, y, z);
  const trunkH = (kind === 'pine' ? 3.4 : 4.6) * s;
  const trunk = new THREE.Mesh(G.cylLow, toon(C.bark));
  trunk.position.y = trunkH * 0.5;
  trunk.scale.set(0.5 * s, trunkH, 0.5 * s);
  trunk.castShadow = true;
  ink(trunk, 0.06);
  g.add(trunk);

  if (kind === 'pine') {
    for (const [h, r] of [[1.5, 3.4], [2.6, 2.6], [3.7, 1.8]]) {
      const c = new THREE.Mesh(G.cone, toon(C.roofDark));
      c.position.y = h * s + trunkH * 0.5;
      c.scale.set(r * s, 2.6 * s, r * s);
      c.castShadow = true;
      ink(c, 0.06);
      g.add(c);
    }
  } else {
    for (const [ox, oy, oz, r] of [[0, 0, 0, 3.2], [-1.6, -0.5, 0.9, 2.2], [1.5, -0.3, -0.8, 2.4]]) {
      const b = new THREE.Mesh(G.sphere, toon(C.grassDark));
      b.position.set(ox * s, trunkH + (oy + 1.2) * s, oz * s);
      b.scale.setScalar(r * s * 0.42);
      b.castShadow = true;
      ink(b, 0.05);
      g.add(b);
    }
  }
  scene.add(g);
  return g;
}

// A generic plaster cottage, reused across the hill hamlet and Grass Lands.
function cottage(x, z, ry, w = 7, d = 6, h = 4.2, roofMat) {
  const y = terrainHeight(x, z);
  const g = new THREE.Group();
  g.position.set(x, y, z);
  g.rotation.y = ry;

  const body = new THREE.Mesh(G.box, toon(C.plaster));
  body.position.y = h * 0.5;
  body.scale.set(w, h, d);
  body.castShadow = true;
  body.receiveShadow = true;
  ink(body, 0.035);
  g.add(body);

  const roof = new THREE.Group();
  roof.position.y = h;
  const slope = new THREE.Mesh(G.box, roofMat || toon(C.roof));
  slope.scale.set(w * 1.16, 0.4, d * 0.78);
  slope.position.set(0, 1.5, -d * 0.28);
  slope.rotation.x = -0.62;
  slope.castShadow = true;
  ink(slope, 0.035);
  roof.add(slope);
  const slope2 = slope.clone();
  slope2.position.z = d * 0.28;
  slope2.rotation.x = 0.62;
  roof.add(slope2);
  g.add(roof);

  const win = new THREE.Mesh(G.box, glowMat(C.window, 0xffb55a, 1.6));
  win.position.set(0, h * 0.58, -d * 0.51);
  win.scale.set(w * 0.22, h * 0.28, 0.3);
  g.add(win);

  const door = new THREE.Mesh(G.box, toon(C.door));
  door.position.set(w * 0.24, h * 0.26, -d * 0.51);
  door.scale.set(w * 0.16, h * 0.5, 0.24);
  g.add(door);

  scene.add(g);
  return g;
}

// ---------------------------------------------------------------------------
// The Hill: treehouse + a small hamlet, as the hub of the world
// ---------------------------------------------------------------------------
function buildTreehouse() {
  const baseY = terrainHeight(0, 0);
  const g = new THREE.Group();
  g.position.set(0, baseY, 0);
  scene.add(g);

  const bark = toon(C.bark);
  const barkDark = toon(C.barkDark);
  const plaster = toon(C.plaster);
  const timber = toon(C.timber);
  const roofMat = toon(C.roof);
  const roofDark = toon(C.roofDark);
  const winMat = glowMat(C.window, 0xffb55a, 2.0);

  const put = (m) => { m.castShadow = true; m.receiveShadow = true; ink(m, 0.035); g.add(m); return m; };
  const b = (mat, x, y, z, sx, sy, sz, ry = 0) => {
    const m = new THREE.Mesh(G.box, mat);
    m.position.set(x, y, z);
    m.scale.set(sx, sy, sz);
    m.rotation.y = ry;
    return put(m);
  };
  const cy = (mat, x, y, z, r, h) => {
    const m = new THREE.Mesh(G.cyl, mat);
    m.position.set(x, y, z);
    m.scale.set(r, h, r);
    return put(m);
  };
  const sp = (mat, x, y, z, r) => {
    const m = new THREE.Mesh(G.sphere, mat);
    m.position.set(x, y, z);
    m.scale.setScalar(r);
    return put(m);
  };

  // trunk
  for (let i = 0; i < 10; i++) {
    const t = i / 10;
    cy(i % 2 ? bark : barkDark, Math.sin(t * 2.4) * 3.0 * t, 1.4 + t * 24, Math.sin(t * 1.5) * 2.0, 4.6 * (1 - t * 0.52), 3.2);
  }
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2 + 0.4;
    const m = new THREE.Mesh(G.coneLow, barkDark);
    m.position.set(Math.cos(a) * 4.2, 1.2, Math.sin(a) * 4.2);
    m.rotation.set(Math.cos(a) * 0.4, -a, Math.sin(a) * 0.4);
    m.scale.set(2.8, 6.4, 2.8);
    put(m);
  }

  // cottage
  const hy = 22;
  const collar = new THREE.Mesh(G.cyl, timber);
  collar.position.set(0, hy - 4.6, 0);
  collar.scale.set(13.0, 1.8, 10.0);
  put(collar);
  b(timber, 0, hy - 3.9, 0, 22, 0.9, 15);
  b(plaster, -5.4, hy - 0.3, -0.8, 11.6, 7.8, 13);
  b(plaster, 5.8, hy + 1.1, 1.0, 11.0, 9.4, 11.6);
  for (const [x, w, h] of [[-5.4, 11.8, 8.0], [5.8, 11.2, 9.6]]) {
    b(timber, x, hy + h * 0.5 - 3.6, -0.8, w, 0.5, 0.6);
    b(timber, x, hy + h * 0.5 - 0.6, -0.8, w, 0.5, 0.6);
  }
  const slope = (x, y, z, w, d, tilt, mat) => {
    const m = new THREE.Mesh(G.box, mat);
    m.position.set(x, y, z);
    m.scale.set(w, 0.6, d);
    m.rotation.x = tilt;
    return put(m);
  };
  slope(-5.4, hy + 4.6, -4.4, 13, 8.2, -0.6, roofMat);
  slope(-5.4, hy + 4.6, 3.0, 13, 8.2, 0.6, roofDark);
  slope(6.0, hy + 5.9, -3.6, 12.4, 7.8, -0.64, roofMat);
  slope(6.0, hy + 5.9, 3.4, 12.4, 7.8, 0.64, roofDark);
  b(roofDark, -5.4, hy + 7.9, -0.8, 0.9, 0.7, 13.4);
  b(roofDark, 6.0, hy + 9.1, -0.2, 0.9, 0.7, 12);
  b(toon(C.rock), 8.0, hy + 10.0, -3.0, 2.0, 5.6, 2.0);

  const win = (x, y, z, s = 1) => b(winMat, x, y, z, 1.9 * s, 2.0 * s, 0.4);
  win(-7.6, hy + 0.6, -6.9);
  win(-2.8, hy + 0.8, -6.9);
  win(4.0, hy + 1.4, -6.9);
  win(8.6, hy + 1.4, -6.9, 0.9);
  b(toon(C.door), 0.8, hy - 2.4, -6.95, 2.6, 4.6, 0.4);

  // balcony
  b(timber, 0, hy - 4.7, -8.4, 23.6, 0.6, 3.8);
  for (let i = 0; i < 26; i++) {
    b(timber, -11 + i * 0.88, hy - 3.2, -10.1, 0.2, 2.6, 0.2);
  }
  b(timber, 0, hy - 1.9, -10.1, 23.2, 0.24, 0.24);

  // stairs
  for (let i = 0; i < 9; i++) {
    b(timber, -7.4 + i * 1.1, hy - 5.8 - i * 0.62, -11.4, 2.6, 0.28, 1.8);
  }
  b(timber, 1.4, hy - 12.1, -11.6, 5.0, 0.4, 5.6);
  for (let i = 0; i < 10; i++) {
    b(timber, 2.6 - i * 1.1, hy - 12.6 - i * 0.66, -10.4 + i * 1.2, 2.6, 0.28, 1.8);
  }

  // bough + lookout
  const bough = cy(bark, 15.2, hy + 2.8, 2.2, 1.7, 15.0);
  bough.rotation.z = Math.PI / 2 - 0.2;
  const hx = 28.0, hutY = hy - 0.2;
  b(timber, hx, hutY - 2.6, 2.2, 7.6, 0.5, 7.6);
  for (const [dx, dz] of [[-3.4, -3.4], [3.4, -3.4], [-3.4, 3.4], [3.4, 3.4]]) {
    b(timber, hx + dx, hutY + 0.6, 2.2 + dz, 0.34, 6.2, 0.34);
  }
  b(plaster, hx, hutY + 1.8, 2.2, 7.0, 4.4, 7.0);
  win(hx, hutY + 2.2, 2.2 - 3.55, 0.9);
  const hroof = new THREE.Mesh(new THREE.ConeGeometry(6.4, 4.0, 4), roofMat);
  hroof.position.set(hx, hutY + 5.8, 2.2);
  hroof.rotation.y = Math.PI / 4;
  put(hroof);

  // bridge
  const bridge = new THREE.Mesh(G.box, timber);
  bridge.position.set(18.0, hy - 4.4, -2.4);
  bridge.scale.set(16.0, 0.28, 3.0);
  bridge.rotation.z = -0.06;
  put(bridge);
  for (let i = 0; i < 16; i++) {
    const t = i / 15;
    b(timber, 10.4 + t * 14.4, hy - 5.4, -3.8, 0.16, 2.2, 0.16);
    b(timber, 10.4 + t * 14.4, hy - 5.4, -1.0, 0.16, 2.2, 0.16);
  }

  // bunting
  for (let i = 0; i < 14; i++) {
    const t = i / 13;
    const flag = new THREE.Mesh(new THREE.ConeGeometry(0.4, 0.9, 3), toon(C.cloth[i % 3]));
    flag.position.set(-11 + t * 22, hy - 1.6 + Math.sin(t * Math.PI) * 1.4, -10.4);
    flag.rotation.x = Math.PI;
    put(flag);
  }

  // firepit
  const fx = -2.0, fz = -21.0;
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const s = new THREE.Mesh(G.sphere, toon(C.rock));
    s.position.set(fx + Math.cos(a) * 2.6, 0.5, fz + Math.sin(a) * 2.6);
    s.scale.setScalar(0.6);
    put(s);
  }
  const flame = new THREE.Mesh(new THREE.ConeGeometry(1.3, 3.8, 8), glowMat(0xff9b3d, 0xff6a1f, 2.6));
  flame.position.set(fx, 2.0, fz);
  g.add(flame);
  life.flame = flame;

  const fl = new THREE.PointLight(0xff8a3c, 60, 46, 2);
  fl.position.set(fx, 2.6, fz);
  g.add(fl);
  life.fireLight = fl;

  // two figures by the fire
  const skin = toon(0xf0c9a8);
  const figure = (x, z, ry, shirt) => {
    const fg = new THREE.Group();
    fg.position.set(x, 0, z);
    fg.rotation.y = ry;
    const legs = new THREE.Mesh(G.cylLow, toon(0x2f3446));
    legs.position.y = 1.5; legs.scale.set(0.8, 3.0, 0.8);
    put(legs.clone()); g.add(legs);
    const torso = new THREE.Mesh(G.box, toon(shirt));
    torso.position.y = 3.7; torso.scale.set(1.7, 2.1, 1.1);
    ink(torso, 0.05); fg.add(torso);
    const head = new THREE.Mesh(G.sphere, skin);
    head.position.y = 5.3; head.scale.setScalar(0.66);
    ink(head, 0.05); fg.add(head);
    g.add(fg);
  };
  figure(-6.0, -17.6, 0.5, 0x9c3b46);
  figure(-0.6, -16.9, -0.4, 0xe0603f);

  // hamlet around the hill
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2 + 0.6;
    const r = 58 + rr(-10, 14);
    cottage(Math.cos(a) * r, Math.sin(a) * r, -a + Math.PI, rr(5.5, 8.5), rr(5, 7), rr(3.6, 5.2));
  }
  // woodland belt
  for (let i = 0; i < 130; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(80, 300);
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 230) continue;
    if (Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 230) continue;
    tree(x, z, rr(0.9, 1.9), rnd() > 0.55 ? 'pine' : 'round');
  }
}

// ---------------------------------------------------------------------------
// Candy Kingdom — a walled city with a castle at its heart
// ---------------------------------------------------------------------------
function buildCandy() {
  const c = WORLD.candy;
  const baseY = terrainHeight(c.x, c.z);
  const g = new THREE.Group();
  g.position.set(c.x, baseY, c.z);
  scene.add(g);

  const cream = toon(C.candyCream);
  const vanilla = toon(C.candyVanilla);
  const pink = toon(C.candyPink);
  const rose = toon(C.candyRose);
  const mint = toon(C.candyMint);
  const berry = toon(C.candyBerry);
  const icing = toon(0xfffaf2);
  const syrup = toon(C.syrup, { transparent: true, opacity: 0.94 });
  const winMat = glowMat(0xffe0a0, 0xffb347, 1.7);
  const orbMat = glowMat(0xffd6ee, 0xff77bb, 1.6);

  const mk = (geo, mat, x, y, z, sx, sy, sz, ry = 0, rx = 0, rz = 0) => {
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    m.scale.set(sx, sy, sz);
    m.rotation.set(rx, ry, rz);
    m.castShadow = true;
    m.receiveShadow = true;
    ink(m, 0.03);
    g.add(m);
    return m;
  };

  // --- city floor: plaza, moat, ring road --------------------------------
  mk(G.cyl, toon(0xdcb98d), 0, 0.3, 0, 96, 0.6, 96);
  mk(G.cyl, syrup, 0, 0.5, 0, 88, 0.4, 88);
  mk(G.cyl, vanilla, 0, 0.8, 0, 78, 0.5, 78);

  // --- curtain wall: 72 segments with towers every 6 ---------------------
  const wallR = 92;
  const segs = 72;
  for (let i = 0; i < segs; i++) {
    const a = (i / segs) * Math.PI * 2;
    // gate gap facing west (toward the hill)
    if (Math.abs(Math.atan2(Math.sin(a - Math.PI), Math.cos(a - Math.PI))) < 0.09) continue;
    const x = Math.cos(a) * wallR;
    const z = Math.sin(a) * wallR;
    mk(G.box, i % 2 ? cream : vanilla, x, 8.5, z, 9.4, 17, 3.0, -a + Math.PI / 2);
    if (i % 6 === 0) {
      mk(G.cyl, vanilla, x, 11, z, 5.2, 22, 5.2);
      mk(G.cone, rose, x, 25, z, 6.2, 8.0, 6.2);
      mk(G.sphere, orbMat, x, 30.2, z, 2.2, 2.2, 2.2);
    }
  }
  // icing trim along the wall tops
  for (let i = 0; i < segs; i += 1) {
    const a = (i / segs) * Math.PI * 2;
    if (Math.abs(Math.atan2(Math.sin(a - Math.PI), Math.cos(a - Math.PI))) < 0.09) continue;
    const x = Math.cos(a) * wallR;
    const z = Math.sin(a) * wallR;
    mk(G.sphere, i % 2 ? rose : mint, x, 18.2, z, 1.2, 1.2, 1.2);
  }

  // --- gate: candy canes, arch, portcullis, guardians -------------------
  const gateX = -100;
  for (const zs of [-1, 1]) {
    const z = zs * 11.5;
    for (let i = 0; i < 22; i++) {
      mk(G.cyl, i % 2 ? cream : pink, gateX, 1.8 + i * 2.1, z, 2.1, 2.1, 2.1);
    }
    mk(G.sphere, rose, gateX, 49.0, z, 2.6, 2.6, 2.6);
  }
  for (let i = 0; i < 21; i++) {
    const t = i / 20;
    const a = Math.PI * t;
    mk(G.cyl, i % 2 ? cream : pink, gateX, 35.0 + Math.sin(a) * 4.4, -11.5 * Math.cos(a), 1.2, 2.2, 1.2, 0, Math.PI / 2);
  }
  for (let i = 0; i < 9; i++) {
    mk(G.cyl, toon(C.timber), gateX, 4.0 + i * 4.2, 0, 0.34, 22.0, 0.34, 0, Math.PI / 2);
  }
  for (const zs of [-1, 1]) {
    const x = gateX - 13;
    const z = zs * 22;
    mk(G.cyl, vanilla, x, 1.6, z, 6.4, 3.2, 6.4);
    mk(G.sphere, pink, x, 7.4, z, 6.0, 6.0, 6.0);
    mk(G.sphere, cream, x, 13.6, z, 4.0, 4.0, 4.0);
    for (const arm of [-1, 1]) {
      mk(G.sphere, pink, x + arm * 5.6, 7.2, z, 2.4, 3.0, 2.4);
      mk(G.cyl, cream, x + arm * 6.2, 11.6, z + 1.0, 0.4, 7.0, 0.4, 0, 0.2 * arm);
      mk(G.sphere, cream, x + arm * 6.6, 15.4, z + 2.4, 1.3, 1.3, 1.3);
    }
  }

  // --- castle: cake tiers, one straight tower, six bent towers ----------
  mk(G.cyl, vanilla, 0, 9, 0, 30, 18, 30);
  mk(G.cyl, cream, 0, 19, 0, 24, 6, 24);
  mk(G.cyl, vanilla, 0, 23, 0, 18, 4, 18);
  // icing drips
  for (let i = 0; i < 60; i++) {
    const a = (i / 60) * Math.PI * 2;
    mk(G.sphere, icing, Math.cos(a) * 29.4, 17.4, Math.sin(a) * 29.4, 1.6, 3.2, 1.6);
  }
  for (let i = 0; i < 36; i++) {
    const a = (i / 36) * Math.PI * 2;
    mk(G.sphere, icing, Math.cos(a) * 23.4, 21.4, Math.sin(a) * 23.4, 1.2, 2.2, 1.2);
  }
  // central tower ~ 95 m
  const towerH = 74;
  for (let i = 0; i < 20; i++) {
    const t = i / 20;
    const r = 11.0 - t * 3.6;
    mk(G.cyl, i % 3 === 0 ? cream : vanilla, 0, 25 + t * towerH, 0, r, towerH / 20 + 0.3, r);
  }
  mk(G.cone, rose, 0, 25 + towerH + 9, 0, 12.5, 20, 12.5);
  mk(G.sphere, orbMat, 0, 25 + towerH + 21, 0, 5.4, 5.4, 5.4);
  for (let i = 0; i < 16; i++) {
    const a = i * 1.9;
    mk(G.sphere, winMat, Math.cos(a) * 9.4, 32 + i * 4.4, Math.sin(a) * 9.4, 1.5, 2.1, 1.5);
  }

  const bent = [
    [-34, -18, 76, 8.4, 11], [30, -23, 68, 7.8, -9], [2, 36, 84, 9.0, -6],
    [-27, 24, 62, 7.2, 8], [33, 18, 70, 8.0, 10], [-40, 4, 56, 6.6, 7],
  ];
  for (const [dx, dz, h, r, bendX] of bent) {
    const n = 16;
    for (let i = 0; i < n; i++) {
      const t = i / n;
      const drift = bendX * t * t;
      const rad = r * (1 - t * 0.34);
      mk(G.cyl, i % 3 === 0 ? pink : i % 3 === 1 ? cream : vanilla, dx + drift, 22 + (i + 0.5) * (h / n), dz, rad * 1.08, h / n + 0.2, rad * 1.08);
      mk(G.cyl, icing, dx + drift, 22 + (i + 1) * (h / n), dz, rad * 1.07, 0.7, rad * 1.07);
    }
    mk(G.cone, rose, dx + bendX, 22 + h + r * 1.5, dz, r * 1.3, r * 3.0, r * 1.3);
    mk(G.sphere, orbMat, dx + bendX, 22 + h + r * 3.4, dz, r * 0.62, r * 0.62, r * 0.62);
  }

  // --- the town: rows of candy houses between the wall and the castle ---
  const houseKinds = ['dome', 'mint', 'wafer'];
  for (let ring = 0; ring < 3; ring++) {
    const radius = 44 + ring * 15;
    const count = 10 + ring * 5;
    for (let i = 0; i < count; i++) {
      const a = (i / count) * Math.PI * 2 + ring * 0.4;
      const x = Math.cos(a) * radius + rr(-6, 6);
      const z = Math.sin(a) * radius + rr(-6, 6);
      const kind = houseKinds[Math.floor(rnd() * houseKinds.length)];
      const ry = -a + Math.PI / 2;
      const w = rr(6.0, 9.0);
      if (kind === 'mint') {
        for (let k = 0; k < 6; k++) {
          mk(G.cyl, k % 2 ? mint : cream, x, 1.6 + k * 2.0, z, 3.4, 2.1, 3.4);
        }
        mk(G.cone, rose, x, 14.4, z, 4.0, 5.4, 4.0);
      } else if (kind === 'wafer') {
        mk(G.box, vanilla, x, 3.4, z, w, 6.8, w * 0.85, ry);
        const roll = new THREE.Mesh(G.cyl, rose);
        roll.position.set(x, 8.2, z);
        roll.scale.set(3.0, w * 0.9, 3.0);
        roll.rotation.set(0, ry, Math.PI / 2);
        ink(roll, 0.03);
        g.add(roll);
      } else {
        mk(G.sphere, pink, x, 4.4, z, w * 0.62, w * 0.6, w * 0.62);
        mk(G.cone, cream, x, 9.4, z, w * 0.6, 4.6, w * 0.6, ry);
      }
      mk(G.sphere, winMat, x, 4.4, z - w * 0.52, 1.0, 1.3, 0.7, ry);
    }
  }

  // market square just inside the gate
  for (let i = 0; i < 10; i++) {
    const x = -74 + (i % 5) * 9;
    const z = -22 + Math.floor(i / 5) * 16;
    for (const px of [-3.0, 3.0]) {
      mk(G.box, toon(C.timber), x, 2.6, z + px, 0.4, 5.2, 0.4);
    }
    mk(G.box, toon(C.timber), x, 1.2, z, 6.4, 2.4, 3.4);
    for (let k = 0; k < 6; k++) {
      const t = (k / 5 - 0.5) * 6.4;
      mk(G.box, k % 2 ? rose : cream, x + t, 5.6, z, 1.2, 0.3, 4.4);
    }
  }
  // juice fountain
  mk(G.cyl, rose, -46, 1.4, 34, 8.0, 2.8, 8.0);
  mk(G.cyl, icing, -46, 3.0, 34, 9.0, 0.6, 9.0);
  mk(G.sphere, orbMat, -46, 6.4, 34, 3.0, 3.0, 3.0);

  // --- outside the walls: lollipop avenue, groves, hamlets, ridge -------
  for (let i = 0; i < 16; i++) {
    const t = i / 15;
    const x = -118 - t * 60;
    const z = -18 + Math.sin(t * Math.PI * 2) * 10;
    const h = rr(14, 24);
    mk(G.cyl, icing, x, h * 0.5, z, 0.5, h, 0.5);
    mk(G.cyl, i % 2 ? pink : mint, x, h, z, 3.4, 0.8, 3.4, 0, Math.PI / 2);
  }
  const cotton = (x, z, s, pinkish) => {
    mk(G.cyl, toon(C.bark), x, s * 3.2, z, 0.7 * s, 6.4 * s, 0.7 * s, 0, 0.08);
    const floss = pinkish ? toon(0xf7a8c4) : toon(0xa8c6f7);
    for (let i = 0; i < 6; i++) {
      const a = rnd() * Math.PI * 2;
      const d = rr(0, 3.0) * s;
      mk(G.sphere, floss, x + Math.cos(a) * d, rr(7, 12) * s, z + Math.sin(a) * d, rr(3.4, 5.0) * s, rr(2.8, 4.2) * s, rr(3.4, 5.0) * s);
    }
  };
  for (let i = 0; i < 34; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(108, 205);
    cotton(Math.cos(a) * r, Math.sin(a) * r, rr(1.0, 1.9), rnd() > 0.5);
  }
  // outlying hamlets: gumdrop villages out on the plain
  for (let hI = 0; hI < 4; hI++) {
    const a = (hI / 4) * Math.PI * 2 + 0.5;
    const hx = Math.cos(a) * rr(215, 285);
    const hz = Math.sin(a) * rr(215, 285);
    for (let i = 0; i < 7; i++) {
      const aa = rnd() * Math.PI * 2;
      const r = rr(6, 26);
      const x = hx + Math.cos(aa) * r;
      const z = hz + Math.sin(aa) * r;
      mk(G.sphere, rnd() > 0.5 ? pink : mint, x, 5.0, z, rr(4, 6), rr(4, 6), rr(4, 6));
      mk(G.cone, cream, x, 11.0, z, rr(4.4, 6.2), rr(4, 7), rr(4.4, 6.2));
    }
  }
  // Rock Candy mountains behind the city
  for (let i = 0; i < 12; i++) {
    const a = rr(0.2, 1.5);
    const r = rr(250, 360);
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    const h = rr(40, 96);
    mk(G.cone, [berry, pink, mint, rose][i % 4], x, h * 0.5, z, rr(16, 34), h, rr(16, 34));
  }
}

// ---------------------------------------------------------------------------
// Ice Kingdom — a frozen mountain hold
// ---------------------------------------------------------------------------
function buildIce() {
  const p = WORLD.ice;
  const baseY = terrainHeight(p.x, p.z);
  const g = new THREE.Group();
  g.position.set(p.x, baseY, p.z);
  scene.add(g);

  const ice = toon(C.ice);
  const deep = toon(C.iceDeep);
  const white = toon(C.iceWhite);
  const snow = toon(C.snow);
  const cave = toon(C.cave);
  const eyeMat = glowMat(C.iceGlow, 0x66e8ff, 2.3);
  const warmMat = glowMat(C.warmGlow, 0xff9440, 2.1);

  const mk = (geo, mat, x, y, z, sx, sy, sz, ry = 0, rx = 0, rz = 0) => {
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    m.scale.set(sx, sy, sz);
    m.rotation.set(rx, ry, rz);
    m.castShadow = true;
    m.receiveShadow = true;
    ink(m, 0.028);
    g.add(m);
    return m;
  };

  // frozen lake to the east
  const lakeX = 118, lakeZ = -70;
  mk(G.cyl, deep, lakeX, 1.2, lakeZ, 96, 2.0, 78);
  mk(G.cyl, toon(0x8dbde2), lakeX, 2.4, lakeZ, 88, 1.2, 70);
  for (let i = 0; i < 26; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(10, 82);
    const h = rr(3, 14);
    mk(G.cone, white, lakeX + Math.cos(a) * r, 2.4 + h * 0.45, lakeZ + Math.sin(a) * r * 0.8, rr(2, 7), h, rr(2, 7));
  }
  // jetty
  for (let i = 0; i < 12; i++) {
    mk(G.box, toon(C.timber), lakeX - 92 + i * 5.4, 2.6, lakeZ + 46, 5.6, 0.7, 6.0);
  }

  // the mountain castle: a hollow peak with a face
  const peakH = 96;
  mk(G.cone, ice, -14, peakH * 0.5, -6, 44, peakH, 44);
  mk(G.cone, snow, -14, peakH - 24, -6, 30, 46, 30);
  mk(G.cone, ice, -14, peakH - 52, -6, 40, 40, 40);
  // face: eyes + mouth
  mk(G.sphere, eyeMat, 12.5, 62, -16, 4.0, 3.2, 2.2);
  mk(G.sphere, eyeMat, 11.5, 62, 6, 4.0, 3.2, 2.2);
  mk(G.cyl, cave, 10.0, 40, -5, 14, 5, 18, 0, 0, Math.PI / 2);
  for (let i = 0; i < 14; i++) {
    const z = -15 + i * 1.6;
    const h = rr(4, 9);
    mk(G.cone, white, 11, 44 - h * 0.5, z, 1.1, h, 1.1, 0, Math.PI, 0);
  }
  for (let i = 0; i < 14; i++) {
    mk(G.box, white, 18 + i * 5.0, 2.0 + i * 4.0, -5, 6.0, 1.2, 13);
  }
  mk(G.box, warmMat, 6.0, 22, -22, 4.0, 5.0, 1.4);

  // spire ridge
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2 + 0.3;
    const r = rr(70, 130);
    const h = rr(40, 92);
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    mk(G.cone, ice, x, h * 0.5, z, rr(12, 22), h, rr(12, 22));
    mk(G.cone, snow, x, h - h * 0.2, z, rr(9, 16), h * 0.34, rr(9, 16));
  }

  // ice curtain wall
  const wallR = 104;
  const segs = 60;
  for (let i = 0; i < segs; i++) {
    const a = (i / segs) * Math.PI * 2;
    // gate gap facing east (toward the hill)
    if (Math.abs(a) < 0.09) continue;
    const x = Math.cos(a) * wallR;
    const z = Math.sin(a) * wallR;
    mk(G.box, white, x, 9.5, z, 11.0, 19, 3.4, -a + Math.PI / 2);
    if (i % 5 === 0) {
      mk(G.cone, ice, x, 24, z, 5.0, 14, 5.0, a);
      mk(G.cone, snow, x, 30, z, 3.6, 5.0, 3.6, a);
    }
  }

  // gatehouse
  const gateX = 112;
  for (const [dz, h, r] of [[-16, 44, 5.0], [16, 44, 5.0], [-8, 28, 3.4], [8, 28, 3.4]]) {
    mk(G.cone, ice, gateX, h * 0.5, dz, r, h, r);
    mk(G.cone, snow, gateX, h - 6, dz, r * 0.84, 14, r * 0.84);
  }
  mk(G.box, white, gateX, 34, 0, 6.0, 3.0, 34);
  for (const pz of [-16, 16]) {
    mk(G.box, white, gateX, 17, pz, 3.4, 34, 3.4);
  }
  for (let i = 0; i < 14; i++) {
    mk(G.cone, white, gateX, 31, -15 + i * 2.3, 0.7, 5, 0.7, 0, Math.PI, 0);
  }

  // penguin colonies (three of them)
  const penguin = (x, z, s, crown) => {
    const black = toon(0x10131c);
    const belly = toon(0xf2f4ef);
    const beak = toon(0xf28a20);
    mk(G.sphere, black, x, 1.0 * s, z, 1.1 * s, 1.6 * s, 1.05 * s);
    mk(G.sphere, belly, x, 0.95 * s, z + 0.35 * s, 0.8 * s, 1.1 * s, 0.7 * s);
    mk(G.sphere, black, x, 2.5 * s, z, 0.8 * s, 0.8 * s, 0.8 * s);
    mk(G.cone, beak, x, 2.45 * s, z + 0.75 * s, 0.26 * s, 0.6 * s, 0.26 * s, 0, Math.PI / 2);
    if (crown) mk(G.cyl, glowMat(0xf4c649, 0xd9a12a, 1.2), x, 3.1 * s, z, 0.5 * s, 0.3 * s, 0.5 * s);
  };
  const colonies = [
    { x: 46, z: -34 }, { x: -46, z: 42 }, { x: 12, z: 62 }, { x: -70, z: -30 },
  ];
  for (const col of colonies) {
    for (let i = 0; i < 8; i++) {
      penguin(col.x + rr(-14, 14), col.z + rr(-14, 14), rr(1.4, 2.6), i === 0);
    }
  }

  // snow golems
  for (let i = 0; i < 10; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(40, 92);
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    const s = rr(2.0, 3.4);
    mk(G.sphere, snow, x, 2.0 * s * 0.5, z, 2.6 * s * 0.5, 2.4 * s * 0.5, 2.4 * s * 0.5);
    mk(G.sphere, snow, x, 2.0 * s, z, 1.9 * s * 0.5, 1.7 * s * 0.5, 1.7 * s * 0.5);
    mk(G.sphere, snow, x, 2.9 * s, z, 1.3 * s * 0.5, 1.2 * s * 0.5, 1.3 * s * 0.5);
    mk(G.sphere, eyeMat, x - 0.5, 2.95 * s, z - 1.1, 0.26, 0.26, 0.26);
    mk(G.sphere, eyeMat, x + 0.5, 2.95 * s, z - 1.1, 0.26, 0.26, 0.26);
  }

  // igloo camps
  for (let c = 0; c < 5; c++) {
    const a = (c / 5) * Math.PI * 2 + 0.7;
    const r = rr(50, 92);
    const cx = Math.cos(a) * r;
    const cz = Math.sin(a) * r;
    for (let i = 0; i < 3; i++) {
      const x = cx + rr(-12, 12);
      const z = cz + rr(-12, 12);
      const s = rr(2.0, 3.2);
      mk(G.sphere, snow, x, 2.4 * s * 0.5, z, 3.0 * s * 0.5, 2.5 * s * 0.5, 2.8 * s * 0.5);
      mk(G.cyl, cave, x, 2.0 * s * 0.5, z - 2.6 * s * 0.5, 0.9 * s * 0.5, 1.1 * s * 0.5, 0.9 * s * 0.5, 0, Math.PI / 2);
    }
  }

  // snow pine forest
  const pine = (x, z, s) => {
    mk(G.cyl, toon(0x584438), x, 1.8 * s, z, 0.5 * s, 3.6 * s, 0.5 * s);
    for (const [h, r] of [[5.4, 4.0], [8.0, 3.1], [10.4, 2.2]]) {
      mk(G.cone, toon(0x2f4f42), x, h * s, z, r * s, 4.6 * s, r * s);
      mk(G.cone, snow, x, (h + 1.2) * s, z, r * 0.86 * s, 2.4 * s, r * 0.86 * s);
    }
  };
  for (let i = 0; i < 150; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(120, 300);
    pine(Math.cos(a) * r, Math.sin(a) * r, rr(0.9, 2.0));
  }

  // cyan lanterns along the approach
  for (let i = 0; i < 14; i++) {
    const x = 118 + i * 9;
    const z = -12 + Math.sin(i * 0.4) * 24;
    mk(G.cyl, ice, x, 5.0, z, 0.6, 10, 0.6);
    mk(G.sphere, eyeMat, x, 10.6, z, 1.5, 2.0, 1.5);
  }
}

// ---------------------------------------------------------------------------
// Distant horizon: mountain rings + cloud banks so the map has an edge
// ---------------------------------------------------------------------------
function buildHorizon() {
  for (let i = 0; i < 46; i++) {
    const a = (i / 46) * Math.PI * 2 + rr(-0.05, 0.05);
    const r = rr(1180, 1560);
    const h = rr(90, 260);
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    const y = terrainHeight(x, z);
    const m = new THREE.Mesh(G.cone, toon(i % 3 === 0 ? 0x6c7f8f : 0x7d8a94));
    m.position.set(x, y + h * 0.5, z);
    m.scale.set(rr(90, 190), h, rr(90, 190));
    m.rotation.y = a;
    scene.add(m);
    if (h > 170) {
      const cap = new THREE.Mesh(G.cone, toon(0xdfe9f2));
      cap.position.set(x, y + h - h * 0.18, z);
      cap.scale.set(rr(40, 80), h * 0.34, rr(40, 80));
      scene.add(cap);
    }
  }
  // cloud banks: a few high banks on the horizon only
  for (let i = 0; i < 16; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(950, 1900);
    const g = new THREE.Group();
    g.position.set(Math.cos(a) * r, rr(300, 460), Math.sin(a) * r);
    const mat = toon(0xf8dcc0);
    for (let k = 0; k < 5; k++) {
      const b = new THREE.Mesh(G.sphere, mat);
      b.position.set(rr(-40, 40), rr(-8, 8), rr(-28, 28));
      b.scale.set(rr(30, 62), rr(8, 16), rr(24, 48));
      g.add(b);
    }
    scene.add(g);
  }
}

// ---------------------------------------------------------------------------
// Sky life
// ---------------------------------------------------------------------------
const life = { motes: null, birds: [], flame: null, fireLight: null };

function buildLife() {
  const n = 2600;
  const pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(20, 620);
    pos[i * 3] = Math.cos(a) * r;
    pos[i * 3 + 1] = rr(3, 80);
    pos[i * 3 + 2] = Math.sin(a) * r;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  life.motes = new THREE.Points(
    geo,
    new THREE.PointsMaterial({
      color: 0xffe9b8,
      size: 0.7,
      sizeAttenuation: true,
      transparent: true,
      opacity: 0.5,
      depthWrite: false,
      fog: true,
    })
  );
  scene.add(life.motes);

  for (let i = 0; i < 10; i++) {
    const b = new THREE.Group();
    const wingGeo = new THREE.BoxGeometry(6, 0.5, 1.6);
    const bm = toon(0x2a2233);
    const l = new THREE.Mesh(wingGeo, bm);
    l.position.x = -3;
    l.rotation.z = 0.3;
    const r = new THREE.Mesh(wingGeo, bm);
    r.position.x = 3;
    r.rotation.z = -0.3;
    b.add(l, r);
    b.userData = {
      radius: rr(120, 320),
      height: rr(90, 210),
      speed: rr(0.04, 0.1),
      phase: rnd() * Math.PI * 2,
      l, r,
    };
    scene.add(b);
    life.birds.push(b);
  }
}

// ---------------------------------------------------------------------------
// Real modelled assets (Kenney CC0 kits + the Baku treehouse), not primitives
// ---------------------------------------------------------------------------
const loader = new GLTFLoader();
const textureLoader = new THREE.TextureLoader();

function groundTextures() {
  const load = (file, srgb) => {
    const tex = textureLoader.load('assets/textures/' + file);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(150, 150);
    tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
    if (srgb) tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  };
  return {
    map: load('grass_ground/diffuse.jpg', true),
    normalMap: load('grass_ground/normal.jpg', false),
    roughnessMap: load('grass_ground/arm.jpg', false),
  };
}
const MODELS = {};

const KIT = {
  pine: 'kenney/nature-kit/tree-pine.glb',
};

const MANIFEST = [
  ['treehouse', 'assets/models/treehouse.glb'],
  ['jay', 'assets/models/jay.glb'],
  ['sunghoon', 'assets/models/sunghoon.glb'],
  ['gnarled', 'assets/models/gnarled_tree.glb'],
  // fantasy town
  ['cart', 'assets/kenney/fantasy-town-kit/cart.glb'],
  ['cartHigh', 'assets/kenney/fantasy-town-kit/cart-high.glb'],
  ['stall', 'assets/kenney/fantasy-town-kit/stall.glb'],
  ['stallRed', 'assets/kenney/fantasy-town-kit/stall-red.glb'],
  ['stallGreen', 'assets/kenney/fantasy-town-kit/stall-green.glb'],
  ['bench', 'assets/kenney/fantasy-town-kit/rock-small.glb'],
  ['lantern', 'assets/kenney/fantasy-town-kit/lantern.glb'],
  ['rockLarge', 'assets/kenney/fantasy-town-kit/rock-large.glb'],
  ['rockSmall', 'assets/kenney/fantasy-town-kit/rock-small.glb'],
  // food
  ['cake', 'assets/kenney/food-kit/cake.glb'],
  ['cupcake', 'assets/kenney/food-kit/cupcake.glb'],
  ['candyBar', 'assets/kenney/food-kit/candy-bar.glb'],
  ['iceCream', 'assets/kenney/food-kit/ice-cream.glb'],
  ['cookie', 'assets/kenney/food-kit/cookie.glb'],
  ['pie', 'assets/kenney/food-kit/pie.glb'],
  ['pancakes', 'assets/kenney/food-kit/pancakes.glb'],
  ['mug', 'assets/kenney/food-kit/mug.glb'],
  ['barrel', 'assets/kenney/food-kit/barrel.glb'],
  ['apple', 'assets/kenney/food-kit/apple.glb'],
  // holiday
  ['caneRed', 'assets/kenney/holiday-kit/candy-cane-red.glb'],
  ['caneGreen', 'assets/kenney/holiday-kit/candy-cane-green.glb'],
  ['gingerMan', 'assets/kenney/holiday-kit/gingerbread-man.glb'],
  ['gingerWoman', 'assets/kenney/holiday-kit/gingerbread-woman.glb'],
  ['snowTreeA', 'assets/kenney/holiday-kit/tree-snow-a.glb'],
  ['snowTreeB', 'assets/kenney/holiday-kit/tree-snow-b.glb'],
  ['snowman', 'assets/kenney/holiday-kit/snowman.glb'],
  ['snowPile', 'assets/kenney/holiday-kit/snow-pile.glb'],
  ['hollyBench', 'assets/kenney/holiday-kit/bench.glb'],
  ['lanternHang', 'assets/kenney/holiday-kit/lantern-hanging.glb'],
  // nature
  ['pine', 'assets/kenney/fantasy-town-kit/tree-high.glb'],
  ['pine1', 'assets/kenney/fantasy-town-kit/tree.glb'],['pine2', 'assets/kenney/fantasy-town-kit/tree-crooked.glb'],['pine3', 'assets/kenney/fantasy-town-kit/tree-high-round.glb'],['pine2', 'assets/kenney/fantasy-town-kit/tree-crooked.glb'],['pine3', 'assets/kenney/fantasy-town-kit/tree-high-round.glb'],
  ['logStack', 'assets/kenney/nature-kit/log_stack.glb'],
  ['logLarge', 'assets/kenney/nature-kit/log_large.glb'],
  ['mushRed', 'assets/kenney/nature-kit/mushroom_redGroup.glb'],
  ['flowerRed', 'assets/kenney/nature-kit/flower_redA.glb'],
  ['flowerYel', 'assets/kenney/nature-kit/flower_yellowA.glb'],
  ['campfire', 'assets/kenney/nature-kit/campfire_logs.glb'],
  ['canoe', 'assets/kenney/nature-kit/canoe.glb'],
  // castle
  ['flag', 'assets/kenney/castle-kit/flag.glb'],
  ['rocksBig', 'assets/kenney/castle-kit/rocks-large.glb'],
];

// KayKit/Kenney nature kit names differ from the fantasy kit, so try a few.
const NATURE_FALLBACK = [
  'tree_pine.glb', 'tree_pineRoundA.glb', 'tree.glb', 'tree-high.glb',
];

const missingAssets = [];

function showAssetWarning() {
  if (!missingAssets.length) return;
  const names = [...new Set(missingAssets)].map((p) => p.split('/').pop());
  window.__assetFailures = names;
  const box = document.createElement('div');
  box.id = 'asset-warning';
  box.textContent = `Missing world assets (${names.length}): ${names.join(', ')} — this scene is incomplete.`;
  box.style.cssText = [
    'position:fixed', 'left:50%', 'top:12px', 'transform:translateX(-50%)', 'z-index:50',
    'max-width:min(900px,calc(100vw - 24px))', 'padding:10px 16px', 'border-radius:8px',
    'background:#3b1d1d', 'color:#ffd7c2', 'border:1px solid #9a4b3c',
    'font:600 13px/1.4 "Segoe UI",system-ui,sans-serif', 'text-align:center',
    'box-shadow:0 4px 18px rgba(0,0,0,.35)',
  ].join(';');
  document.body.appendChild(box);
}

async function loadModels() {
  const jobs = MANIFEST.map(async ([key, path]) => {
    try {
      const gltf = await loader.loadAsync(path);
      MODELS[key] = gltf.scene;
      // GLTFLoader keeps clips on the result, not on scene. buildCharacters()
      // reads them from MODELS[key], so carry them across here.
      gltf.scene.animations = gltf.animations;
    } catch (e) {
      // fall back to the fantasy kit tree if a nature-kit file is named differently
      if (key === 'pine' || key === 'pine1') {
        for (const alt of ['assets/kenney/nature-kit/tree_default.glb', 'assets/kenney/fantasy-town-kit/tree.glb']) {
          try {
            const g = await loader.loadAsync(alt);
            MODELS[key] = g.scene;
            g.scene.animations = g.animations;
            return;
          } catch (_) {}
        }
      }
      console.error('MISSING WORLD ASSET', path);
      missingAssets.push(path);
    }
  });
  await Promise.all(jobs);
  showAssetWarning();
}

// Convert a loaded model to the same cel language (toon bands, ink on big pieces)
function celify(obj) {
  obj.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = true;
    o.receiveShadow = true;
    const src = Array.isArray(o.material) ? o.material[0] : o.material;
    if (!src) return;
    const toonMat = new THREE.MeshToonMaterial({
      map: src.map || null,
      color: src.color ? src.color.clone() : new THREE.Color(0xffffff),
      gradientMap: gradient,
      vertexColors: src.vertexColors === true,
      alphaTest: src.alphaTest || 0,
      transparent: src.transparent === true,
      opacity: src.opacity ?? 1,
      side: src.side ?? THREE.FrontSide,
    });
    if (src.emissive && src.emissive.getHex() !== 0) {
      toonMat.emissive = src.emissive.clone();
      toonMat.emissiveIntensity = 1.2;
    }
    o.material = toonMat;
  });
  return obj;
}

function place(key, x, z, scale = 1, rotY = 0, lift = 0) {
  const src = MODELS[key];
  if (!src) return null;
  const m = src.clone(true);
  m.position.set(x, terrainHeight(x, z) + lift, z);
  m.scale.setScalar(scale);
  m.rotation.y = rotY;
  celify(m);
  scene.add(m);
  return m;
}

// ---------------------------------------------------------------------------
// The hill, built around the real Baku treehouse model
// ---------------------------------------------------------------------------
function buildTreehouseReal() {
  const baseY = terrainHeight(0, 0);
  const th = MODELS.treehouse;
  if (th) {
    const m = celify(th.clone(true));
    // Seat it on the terrain by measurement: scale, measure the box, then
    // drop it so the lowest root vertex sits just under the grass. The old
    // guessed offset left the whole model hovering.
    m.scale.setScalar(1.9);
    const box = new THREE.Box3().setFromObject(m);
    m.position.set(0, baseY - box.min.y + 0.6, 0);
    m.rotation.y = Math.PI * 0.08;
    scene.add(m);

    // a grass mound round the root flare so it grows out of the hill
    const mound = new THREE.Mesh(G.sphere, toon(0x86b04d));
    mound.position.set(0, baseY - 4.0, 0);
    mound.scale.set(26, 7.5, 22);
    mound.receiveShadow = true;
    scene.add(mound);
    for (let i = 0; i < 10; i++) {
      const a = (i / 10) * Math.PI * 2;
      const r = 7 + (i % 3) * 1.6;
      const b = new THREE.Mesh(G.sphere, toon(C.barkDark));
      b.position.set(Math.cos(a) * r, baseY + 1.0 + (i % 2) * 1.2, Math.sin(a) * r);
      b.scale.set(2.2, 3.4, 2.2);
      b.rotation.set(Math.cos(a) * 0.3, -a, Math.sin(a) * 0.3);
      b.castShadow = true;
      ink(b, 0.04);
      scene.add(b);
    }
    // a walkable stair ramp up to the balcony approach, so the house reads reachable
    for (let i = 0; i < 14; i++) {
      const t2 = i / 13;
      const st = new THREE.Mesh(G.box, toon(C.timber));
      st.position.set(-13.5 + t2 * 11.0, baseY + 1.2 + t2 * 12.0, -15.5 + t2 * 3.2);
      st.scale.set(4.2, 0.5, 2.6);
      st.rotation.y = 0.24;
      st.castShadow = true;
      st.receiveShadow = true;
      ink(st, 0.04);
      scene.add(st);
    }
    // stepping stones up the hill
    for (let i = 0; i < 26; i++) {
      const t2 = i / 25;
      const sx = Math.sin(t2 * 3.1) * 9 + rr(-1.5, 1.5);
      const sz = -34 + t2 * 62 + rr(-1.5, 1.5);
      const s = new THREE.Mesh(G.cylLow, toon(0x9a9a92));
      s.position.set(sx, terrainHeight(sx, sz) + 0.25, sz);
      s.scale.set(rr(1.6, 2.6), 0.35, rr(1.4, 2.3));
      s.receiveShadow = true;
      ink(s, 0.05);
      scene.add(s);
    }
  }
  // firepit, figures, hamlet, woodland
  const g = new THREE.Group();
  g.position.set(0, baseY, 0);
  scene.add(g);
  const fx = -16.0, fz = -26.0;
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const s = new THREE.Mesh(G.sphere, toon(C.rock));
    s.position.set(fx + Math.cos(a) * 2.8, 0.5, fz + Math.sin(a) * 2.8);
    s.scale.setScalar(0.62);
    s.castShadow = true;
    ink(s, 0.05);
    g.add(s);
  }
  const flame = new THREE.Mesh(new THREE.ConeGeometry(1.4, 4.0, 8), glowMat(0xff9b3d, 0xff6a1f, 2.6));
  flame.position.set(fx, 2.1, fz);
  g.add(flame);
  life.flame = flame;
  const fl = new THREE.PointLight(0xff8a3c, 60, 48, 2);
  fl.position.set(fx, 2.8, fz);
  g.add(fl);
  life.fireLight = fl;

  place('campfire', fx, fz, 2.4, 0.3, 0.05);
  place('logLarge', fx + 5.5, fz + 2.0, 1.6, 0.8);
  place('logStack', fx - 6.0, fz + 3.5, 1.4, 0.4);
  place('pancakes', fx + 2.4, fz + 1.6, 0.8, 0.9, 0.35);
  place('mug', fx + 3.0, fz + 2.4, 0.75, 0.2, 0.35);

  const skin = toon(0xf0c9a8);
  const figure = (x, z, ry, shirt) => {
    const fg = new THREE.Group();
    fg.position.set(x, 0, z);
    fg.rotation.y = ry;
    const legs = new THREE.Mesh(G.cylLow, toon(0x2f3446));
    legs.position.y = 1.5; legs.scale.set(0.8, 3.0, 0.8);
    legs.castShadow = true; ink(legs, 0.05); fg.add(legs);
    const torso = new THREE.Mesh(G.box, toon(shirt));
    torso.position.y = 3.7; torso.scale.set(1.7, 2.1, 1.1);
    ink(torso, 0.05); fg.add(torso);
    const head = new THREE.Mesh(G.sphere, skin);
    head.position.y = 5.3; head.scale.setScalar(0.66);
    ink(head, 0.05); fg.add(head);
    g.add(fg);
  };
  figure(fx + 3.6, fz + 4.2, 2.4, 0x9c3b46);
  figure(fx + 5.0, fz + 6.0, 2.9, 0xe0603f);

  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2 + 0.6;
    const r = 62 + rr(-12, 16);
    cottage(Math.cos(a) * r, Math.sin(a) * r, -a + Math.PI, rr(6, 9), rr(5.5, 7.5), rr(4, 5.6));
  }
}

// Dressing the world with the CC0 kits
function dressWorld() {
  // woodlands on the hill
  for (let i = 0; i < 190; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(70, 330);
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 240) continue;
    if (Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 240) continue;
    const key = rnd() > 0.35 ? 'pine' : 'pine1';
    place(key, x, z, rr(5, 12), rnd() * Math.PI * 2);
  }
  // hero trees at the hill
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 + 0.3;
    place('gnarled', Math.cos(a) * rr(95, 170), Math.sin(a) * rr(95, 170), rr(1.6, 3.0), rnd() * Math.PI * 2);
  }
  // meadow dressing
  for (let i = 0; i < 42; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(40, 240);
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    place(rnd() > 0.5 ? 'flowerRed' : 'flowerYel', x, z, rr(0.14, 0.26), rnd() * 6.3);
  }
  for (let i = 0; i < 40; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(40, 200);
    place('mushRed', Math.cos(a) * r, Math.sin(a) * r, rr(1.1, 1.9), rnd() * 6.3);
  }
  for (let i = 0; i < 26; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(60, 260);
    place('rocksBig', Math.cos(a) * r, Math.sin(a) * r, rr(1.4, 3.0), rnd() * 6.3);
  }

  const c = WORLD.candy;
  // candy canes and gingerbread lining the approach
  for (let i = 0; i < 26; i++) {
    const side = i % 2 === 0 ? -1 : 1;
    const x = c.x - 118 - i * 6.5;
    const z = c.z + side * (12 + (i % 4) * 3);
    place(i % 3 === 0 ? 'caneGreen' : 'caneRed', x, z, rr(4.5, 6.5), rnd() * 0.8);
  }
  for (let i = 0; i < 18; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(104, 150);
    place(i % 2 ? 'gingerMan' : 'gingerWoman', c.x + Math.cos(a) * r, c.z + Math.sin(a) * r, rr(1.4, 2.2), -a, 2.2);
  }
  // market square: real stalls, carts, food and barrels
  for (let i = 0; i < 12; i++) {
    const x = c.x - 76 + (i % 6) * 11;
    const z = c.z - 30 + Math.floor(i / 6) * 22;
    place(i % 3 === 0 ? 'stallRed' : i % 3 === 1 ? 'stallGreen' : 'stall', x, z, rr(6, 8), rnd() * 6.3);
    const foods = ['cake', 'cupcake', 'candyBar', 'iceCream', 'cookie', 'pie', 'apple'];
    for (let k = 0; k < 3; k++) {
      place(foods[Math.floor(rnd() * foods.length)], x + rr(-3, 3), z + rr(-3, 3), rr(2.2, 3.4), rnd() * 6.3, 2.2);
    }
  }
  for (let i = 0; i < 10; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(30, 80);
    place(rnd() > 0.5 ? 'cart' : 'cartHigh', c.x + Math.cos(a) * r, c.z + Math.sin(a) * r, rr(6, 9), -a);
  }
  for (let i = 0; i < 26; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(100, 190);
    place('barrel', c.x + Math.cos(a) * r, c.z + Math.sin(a) * r, rr(5, 8), rnd() * 6.3);
  }
  for (let i = 0; i < 20; i++) {
    const a = (i / 20) * Math.PI * 2;
    place('lantern', c.x + Math.cos(a) * 96, c.z + Math.sin(a) * 96, rr(7, 9), -a);
  }
  for (let i = 0; i < 14; i++) {
    const a = (i / 14) * Math.PI * 2;
    place('hollyBench', c.x + Math.cos(a) * 74, c.z + Math.sin(a) * 74, rr(7, 9), -a + Math.PI / 2);
  }

  const p = WORLD.ice;
  for (let i = 0; i < 120; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(110, 300);
    place(rnd() > 0.5 ? 'snowTreeA' : 'snowTreeB', p.x + Math.cos(a) * r, p.z + Math.sin(a) * r, rr(7, 13), rnd() * 6.3);
  }
  for (let i = 0; i < 26; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(96, 190);
    place('snowPile', p.x + Math.cos(a) * r, p.z + Math.sin(a) * r, rr(6, 10), rnd() * 6.3);
  }
  for (let i = 0; i < 10; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(40, 90);
    place('snowman', p.x + Math.cos(a) * r, p.z + Math.sin(a) * r, rr(7, 10), -a);
  }
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    place('lanternHang', p.x + Math.cos(a) * 104, p.z + Math.sin(a) * 104, rr(8, 11), -a, 8.5);
  }
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2;
    place('flag', p.x + Math.cos(a) * 108, p.z + Math.sin(a) * 108, rr(9, 13), -a);
  }
  place('canoe', p.x + 118, p.z - 30, 9, 1.2, 1.5);
}

// ---------------------------------------------------------------------------
// Build
// ---------------------------------------------------------------------------
await loadModels();
buildTerrain();
scatterGrass();
buildTreehouseReal();
buildCandy();
buildIce();
buildHorizon();
buildLife();
dressWorld();

// ---------------------------------------------------------------------------
// Jay and Sunghoon: the rigged GLBs from the game, with their clips playing
// ---------------------------------------------------------------------------
const actors = [];

function buildCharacters() {
  const spots = [
    { key: 'jay', x: -13.0, z: -24.0, ry: 2.3, clip: 'Guitar' },
    { key: 'sunghoon', x: -8.6, z: -22.4, ry: -0.8, clip: 'Idle' },
  ];
  for (const spot of spots) {
    const src = MODELS[spot.key];
    if (!src) {
      console.warn('character missing', spot.key);
      continue;
    }
    // Skinned meshes must be cloned with SkeletonUtils; a plain clone breaks the
    // bone bindings and the mesh explodes across the world.
    const root = celify(cloneSkinned(src));
    root.position.set(spot.x, terrainHeight(spot.x, spot.z), spot.z);
    root.rotation.y = spot.ry;
    scene.add(root);

    const mixer = new THREE.AnimationMixer(root);
    const clip = src.animations.find((c) => c.name === spot.clip) || src.animations[0];
    if (clip) {
      const action = mixer.clipAction(clip);
      action.play();
    }
    actors.push({ root, mixer, name: spot.key });
  }
}

// Simple collision: big solids the player cannot walk through.
const SOLIDS = [
  { x: 0, z: 0, r: 9 }, // treehouse trunk
  { x: WORLD.candy.x, z: WORLD.candy.z, r: 34 }, // candy castle
  { x: WORLD.ice.x - 14, z: WORLD.ice.z - 6, r: 46 }, // ice mountain
];

// ---------------------------------------------------------------------------
// Walk mode: pointer-lock first person with gravity, jump and collision
// ---------------------------------------------------------------------------
const walk = {
  on: false,
  pos: new THREE.Vector3(0, 0, 46),
  yaw: 0,
  pitch: -0.05,
  vy: 0,
  onGround: true,
  speed: 6.2,
};

function setupWalk() {
  const canvas = renderer.domElement;
  addEventListener('keydown', (e) => {
    const k = e.key.toLowerCase();
    if (k === 'v') {
      walk.on = !walk.on;
      controls.enabled = !walk.on;
      if (walk.on) {
        // start where the camera is looking, on the ground
        walk.pos.set(camera.position.x, terrainHeight(camera.position.x, camera.position.z), camera.position.z);
        const dir = new THREE.Vector3().subVectors(controls.target, camera.position);
        walk.yaw = Math.atan2(-dir.x, -dir.z);
        canvas.requestPointerLock?.();
      } else if (document.pointerLockElement) {
        document.exitPointerLock();
      }
      updateHud();
    }
    if (k === 'escape' && walk.on) {
      walk.on = false;
      controls.enabled = true;
      if (document.pointerLockElement) document.exitPointerLock();
      updateHud();
    }
  });

  canvas.addEventListener('click', () => {
    if (walk.on) canvas.requestPointerLock?.();
  });

  document.addEventListener('pointerlockchange', () => {
    if (!document.pointerLockElement && walk.on) {
      // keep walk mode but require a click to look again
      updateHud();
    }
  });

  addEventListener('mousemove', (e) => {
    if (!walk.on || document.pointerLockElement !== canvas) return;
    walk.yaw -= e.movementX * 0.0022;
    walk.pitch = Math.max(-1.2, Math.min(1.2, walk.pitch - e.movementY * 0.002));
  });
}

function updateWalk(dt) {
  const fwd = new THREE.Vector3(-Math.sin(walk.yaw), 0, -Math.cos(walk.yaw));
  const right = new THREE.Vector3(-fwd.z, 0, fwd.x);
  const move = new THREE.Vector3();
  if (keys.has('w')) move.add(fwd);
  if (keys.has('s')) move.sub(fwd);
  if (keys.has('d')) move.add(right);
  if (keys.has('a')) move.sub(right);
  const running = keys.has('shift');
  if (move.lengthSq() > 0) {
    move.normalize().multiplyScalar(walk.speed * (running ? 2.1 : 1) * dt);
    const nx = walk.pos.x + move.x;
    const nz = walk.pos.z + move.z;
    let blocked = false;
    for (const s of SOLIDS) {
      if (Math.hypot(nx - s.x, nz - s.z) < s.r) {
        blocked = true;
        break;
      }
    }
    if (!blocked) {
      walk.pos.x = nx;
      walk.pos.z = nz;
    }
  }

  // gravity + ground follow
  walk.vy -= 22 * dt;
  walk.pos.y += walk.vy * dt;
  const ground = terrainHeight(walk.pos.x, walk.pos.z);
  if (walk.pos.y <= ground) {
    walk.pos.y = ground;
    walk.vy = 0;
    walk.onGround = true;
  } else {
    walk.onGround = false;
  }
  if (keys.has(' ') && walk.onGround) {
    walk.vy = 8.0;
    walk.onGround = false;
  }

  camera.position.set(walk.pos.x, walk.pos.y + 1.72, walk.pos.z);
  const dir = new THREE.Vector3(
    -Math.sin(walk.yaw) * Math.cos(walk.pitch),
    Math.sin(walk.pitch),
    -Math.cos(walk.yaw) * Math.cos(walk.pitch)
  );
  camera.lookAt(camera.position.clone().add(dir));
}

function updateHud() {
  const el = document.querySelector('#hud .keys');
  if (!el) return;
  el.innerHTML = walk.on
    ? 'WALK - <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> move · <kbd>Shift</kbd> run · <kbd>Space</kbd> jump · click to look · <kbd>V</kbd> orbit · <kbd>Esc</kbd>'
    : 'drag to orbit · scroll to zoom · <kbd>V</kbd> walk the world · <kbd>1</kbd> world <kbd>2</kbd> candy <kbd>3</kbd> ice <kbd>4</kbd> hill';
}
// ---------------------------------------------------------------------------
// Camera presets
// ---------------------------------------------------------------------------
const VIEWS = {
  world: {
    pos: new THREE.Vector3(520, 340, 660),
    target: new THREE.Vector3(0, 30, 0),
  },
  hill: {
    pos: new THREE.Vector3(78, 52, 96),
    target: new THREE.Vector3(2, 26, 0),
  },
  candy: {
    pos: new THREE.Vector3(WORLD.candy.x + 208, 152, WORLD.candy.z + 226),
    target: new THREE.Vector3(WORLD.candy.x, 58, WORLD.candy.z),
  },
  ice: {
    pos: new THREE.Vector3(WORLD.ice.x + 236, 158, WORLD.ice.z + 232),
    target: new THREE.Vector3(WORLD.ice.x, 54, WORLD.ice.z),
  },
};

let flying = null;
function goTo(name, instant = false) {
  const v = VIEWS[name];
  if (!v) return;
  if (instant) {
    camera.position.copy(v.pos);
    controls.target.copy(v.target);
    controls.update();
    return;
  }
  flying = {
    t: 0,
    fromPos: camera.position.clone(),
    fromTarget: controls.target.clone(),
    toPos: v.pos.clone(),
    toTarget: v.target.clone(),
  };
}

document.querySelectorAll('#places button').forEach((b) =>
  b.addEventListener('click', () => goTo(b.dataset.place))
);

const keys = new Set();
addEventListener('keydown', (e) => {
  keys.add(e.key.toLowerCase());
  if (e.key === '1') goTo('world');
  if (e.key === '2') goTo('candy');
  if (e.key === '3') goTo('ice');
  if (e.key === '4') goTo('hill');
});
addEventListener('keyup', (e) => keys.delete(e.key.toLowerCase()));

// ---------------------------------------------------------------------------
// Animate
// ---------------------------------------------------------------------------
const clock = new THREE.Clock();
const tmp = new THREE.Vector3();

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  const t = clock.elapsedTime;

  if (flying) {
    flying.t = Math.min(1, flying.t + dt * 1.1);
    const k = smooth(flying.t);
    camera.position.lerpVectors(flying.fromPos, flying.toPos, k);
    controls.target.lerpVectors(flying.fromTarget, flying.toTarget, k);
    if (flying.t >= 1) flying = null;
  }

  if (walk.on) {
    updateWalk(dt);
  } else if (keys.size) {
    const speed = 240 * dt;
    const fwd = tmp.copy(controls.target).sub(camera.position).setY(0).normalize();
    const right = new THREE.Vector3(-fwd.z, 0, fwd.x);
    const move = new THREE.Vector3();
    if (keys.has('w')) move.add(fwd);
    if (keys.has('s')) move.sub(fwd);
    if (keys.has('d')) move.add(right);
    if (keys.has('a')) move.sub(right);
    if (move.lengthSq() > 0) {
      move.normalize().multiplyScalar(speed);
      controls.target.add(move);
      camera.position.add(move);
    }
  }

  // keep the shadow frustum on what we are looking at
  sun.position.set(controls.target.x + 320, 240, controls.target.z + 280);
  sun.target.position.copy(controls.target);
  sun.target.updateMatrixWorld();

  for (const a of actors) a.mixer.update(dt);

  for (const b of life.birds) {
    const d = b.userData;
    const a = t * d.speed + d.phase;
    b.position.set(Math.cos(a) * d.radius, d.height + Math.sin(a * 2) * 8, Math.sin(a) * d.radius);
    b.rotation.y = -a + Math.PI / 2;
    const flap = Math.sin(t * 3 + d.phase) * 0.4;
    d.l.rotation.z = 0.3 + flap;
    d.r.rotation.z = -0.3 - flap;
  }

  if (life.fireLight) {
    life.fireLight.intensity = 58 + Math.sin(t * 11) * 8 + Math.sin(t * 23) * 4;
  }

  if (!walk.on) controls.update();
  renderer.render(scene, camera);
}

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

// The 2026 remake uses rigid bone-parented meshes (no skin weights), so the old
// black-shell issue does not apply. Characters are on by default; ?chars=0
// hides them for screenshots or debugging.
if (new URLSearchParams(location.search).get('chars') !== '0') buildCharacters();
setupWalk();
updateHud();

goTo('hill', true);

// Small handle for local inspection / regression checks in the console.
window.__atlasDebug = { scene, camera, renderer, controls, actors, walk, VIEWS, MODELS, terrainHeight, goTo };

// ?cam=x,y,z,tx,ty,tz overrides the view, for inspection shots
{
  const q = new URLSearchParams(location.search).get('cam');
  if (q) {
    const v = q.split(',').map(Number);
    if (v.length >= 6 && v.every((n) => Number.isFinite(n))) {
      camera.position.set(v[0], v[1], v[2]);
      controls.target.set(v[3], v[4], v[5]);
      controls.update();
    }
  }
}

animate();
document.getElementById('loading').classList.add('gone');
