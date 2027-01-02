// The Hill Above — a Three.js remake of the Atlas world.
//
// WORLD scale, not district scale: the hill sits at the origin, the Candy
// Kingdom is ~450 m east, the Ice Kingdom ~470 m west, each a walled city with a
// castle, a town of dozens of buildings, groves, fields, colonies and outlying
// hamlets. Distant mountain rings close the horizon so the map reads as a place
// with edges, not a diorama.
//
// Golden-hour realism pass: PBR surfaces with procedural detail maps, image-
// based lighting, a painted dusk sky, HDR bloom and a filmic final grade.

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { installScannedWorldAssets } from './scanned-upgrade.js';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// ---------------------------------------------------------------------------
// Palette
// ---------------------------------------------------------------------------
const C = {
  skyTop: 0x7d5a78,
  skyMid: 0xf3a973,
  skyHorizon: 0xffdda0,
  grass: 0x66854e,
  grassDark: 0x465e39,
  grassLight: 0x92a56a,
  path: 0xb89068,
  rock: 0x8b8c8d,
  snow: 0xf0f5ff,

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
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.98;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
// Dusty rose-peach haze: it takes the hard neon edge off the far meadows and
// sinks the horizon ranges into the sunset instead of leaving them as crisp
// cardboard cut-outs behind the hill.
scene.fog = new THREE.FogExp2(0xe2b79f, 0.00027);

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
// The fireside is a graded terrace cut into the hill. Two metres of natural
// relief across the old firepit footprint used to launch logs, stones and the
// seated characters into mid-air. Terrain, props and supports now share this
// single datum.
const FIRE_SITE = { x: -16, z: -26, flatR: 9.5, blendR: 15.5, y: 22.6 };

// Six leaning Candy castle towers: [localX, localZ, stackHeight, baseRadius, leanX].
// Stored globally so town houses and market stalls can keep clear of their footprints.
const CANDY_BENT = [
  [-34, -18, 76, 8.4, 11], [30, -23, 68, 7.8, -9], [2, 36, 84, 9.0, -6],
  [-27, 24, 62, 7.2, 8], [33, 18, 70, 8.0, 10], [-47, 15, 56, 6.6, 7],
];

// ---------------------------------------------------------------------------
// Canonical navigation network. These polylines are the single source of truth
// for the baked trail colour, grass exclusion, tree/prop clearance and QA
// route tests. Both trails now terminate INSIDE their respective gate arches
// (previously they stopped ~115 m away from each gate).
// ---------------------------------------------------------------------------
const TRAILS = [
  {
    id: 'hill-candy', label: 'Hill to Candy gate',
    // A true walking track: 4.4 m clearance, 4 m of baked dirt and a 1.8 m
    // verge so grass grows close to the path instead of a 15 m bare scar.
    halfWidth: 4.4, dirtHalf: 4.0, clearMargin: 1.8,
    points: [[0, 50], [34, 60], [76, 52], [116, 22], [158, -34], [205, -105], [248, -186], [288, -255], [326, -305], [357, -325], [372, -325], [402, -325], [418, -325]],
  },
  {
    id: 'hill-ice', label: 'Hill to Ice gate',
    halfWidth: 4.4, dirtHalf: 4.0, clearMargin: 1.8,
    // The trail skirts the east and south shore of the frozen lake. Its old
    // three points ran straight across the open-water ellipse, so a visitor
    // following the markers literally walked on the water surface.
    points: [[0, 50], [-38, 50], [-78, 45], [-120, 28], [-168, 23], [-218, 44], [-242, 62], [-250, 92], [-256, 122], [-272, 146], [-298, 162], [-330, 177], [-357, 190], [-372, 190], [-375, 186], [-374, 184]],
  },
];
// Phase 2 authored bridges register their deck profile here. iceSurfaceAt()
// and walkGroundAt() honour these along with the existing stair/lake surfaces.
const PHASE2_BRIDGES = [];

function segDist2D(px, pz, ax, az, bx, bz) {
  const vx = bx - ax, vz = bz - az;
  const l2 = vx * vx + vz * vz || 1e-9;
  const t = Math.max(0, Math.min(1, ((px - ax) * vx + (pz - az) * vz) / l2));
  return Math.hypot(px - (ax + vx * t), pz - (az + vz * t));
}

function nearestOnPolyline(px, pz, points) {
  let best = { d: Infinity, x: 0, z: 0, t: 0, seg: 0 };
  let walked = 0, total = 0;
  for (let i = 0; i < points.length - 1; i++) total += Math.hypot(points[i + 1][0] - points[i][0], points[i + 1][1] - points[i][1]);
  for (let i = 0; i < points.length - 1; i++) {
    const [ax, az] = points[i], [bx, bz] = points[i + 1];
    const vx = bx - ax, vz = bz - az;
    const l2 = vx * vx + vz * vz || 1e-9;
    const t = Math.max(0, Math.min(1, ((px - ax) * vx + (pz - az) * vz) / l2));
    const qx = ax + vx * t, qz = az + vz * t;
    const d = Math.hypot(px - qx, pz - qz);
    const segLen = Math.sqrt(l2);
    if (d < best.d) best = { d, x: qx, z: qz, t, seg: i, progress: (walked + segLen * t) / total };
    walked += segLen;
  }
  return best;
}

function polylinePoint(points, t) {
  t = Math.max(0, Math.min(1, t));
  let total = 0;
  const lens = [];
  for (let i = 0; i < points.length - 1; i++) {
    const l = Math.hypot(points[i + 1][0] - points[i][0], points[i + 1][1] - points[i][1]);
    lens.push(l); total += l;
  }
  let target = t * total, acc = 0;
  for (let i = 0; i < lens.length; i++) {
    if (target <= acc + lens[i] || i === lens.length - 1) {
      const u = lens[i] ? Math.max(0, Math.min(1, (target - acc) / lens[i])) : 0;
      const ax = points[i][0], az = points[i][1], bx = points[i + 1][0], bz = points[i + 1][1];
      const dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz) || 1;
      return { x: ax + dx * u, z: az + dz * u, tx: dx / l, tz: dz / l, nx: -dz / l, nz: dx / l, progress: t };
    }
    acc += lens[i];
  }
  return { x: points[0][0], z: points[0][1], tx: 1, tz: 0, nx: 0, nz: 1, progress: 0 };
}

function trailAt(x, z) {
  let best = null;
  for (const tr of TRAILS) {
    const n = nearestOnPolyline(x, z, tr.points);
    if (!best || n.d < best.d) best = { trail: tr, ...n };
  }
  return best;
}

// Clearance test used by scatterers: true when (x,z) with radius r stays off
// every trail's walkable bed plus a per-trail margin.
function nearTrail(x, z, radius = 0) {
  for (const tr of TRAILS) {
    if (nearestOnPolyline(x, z, tr.points).d < tr.halfWidth + tr.clearMargin + radius) return true;
  }
  return false;
}

function zoneAt(x, z) {
  if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 305) return 'candy';
  if (Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 320) return 'ice';
  return 'hill';
}

// ---------------------------------------------------------------------------
// Atmosphere: a painted golden-hour sky, not a physical sky
// ---------------------------------------------------------------------------
// The visual sun is a low disc near the horizon; the key light comes from the
// same side but a little higher so the ground and treehouse still read clearly.
const skySunDir = new THREE.Vector3(-0.24, 0.095, -0.97).normalize();
const sunDir = new THREE.Vector3(-0.24, 0.52, -0.97).normalize();
let sky;

function buildSky() {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    depthTest: false,
    fog: false,
    toneMapped: false,
    uniforms: {
      uSunDir: { value: skySunDir },
      uTime: { value: 0 },
    },
    vertexShader: `
      varying vec3 vDir;
      void main() {
        vDir = position;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
    fragmentShader: `
      precision highp float;
      varying vec3 vDir;
      uniform vec3 uSunDir;
      uniform float uTime;
      float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123); }
      float noise(vec2 p) {
        vec2 i = floor(p); vec2 f = fract(p);
        f = f * f * (3.0 - 2.0 * f);
        return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
                   mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
      }
      float fbm(vec2 p) {
        float v = 0.0; float a = 0.52;
        mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);
        for (int i = 0; i < 6; i++) { v += a * noise(p); p = rot * p * 2.04 + vec2(13.7, 7.1); a *= 0.5; }
        return v;
      }
      void main() {
        vec3 d = normalize(vDir);
        float h = clamp(d.y, 0.0, 1.0);
        // A real dusk gradient: cool blue-violet overhead, dusty rose in the
        // middle, then a narrow burning-gold band on the horizon.
        vec3 horizon = vec3(0.98, 0.61, 0.30);
        vec3 mid = vec3(0.80, 0.34, 0.34);
        vec3 upper = vec3(0.24, 0.25, 0.50);
        vec3 top = vec3(0.05, 0.09, 0.30);
        vec3 col = mix(horizon, mid, smoothstep(0.0, 0.15, h));
        col = mix(col, upper, smoothstep(0.10, 0.44, h));
        col = mix(col, top, smoothstep(0.34, 0.90, h));
        vec3 sd = normalize(uSunDir);
        float sdot = max(dot(d, sd), 0.0);
        // Broad warm scattering around the sun plus a tight corona.
        col += vec3(1.0, 0.48, 0.21) * pow(sdot, 7.0) * 0.20;
        col += vec3(1.0, 0.68, 0.36) * pow(sdot, 55.0) * 0.28;
        col += vec3(1.0, 0.83, 0.54) * pow(sdot, 480.0) * 0.50;
        // Soft-edged solar disc; the bloom pass adds the visible flare.
        col += vec3(1.0, 0.92, 0.72) * smoothstep(0.99955, 0.99988, sdot) * 2.6;
        if (d.y > 0.004) {
          vec2 uv = d.xz / (d.y + 0.13);
          uv = mat2(0.84, -0.42, 0.42, 0.84) * uv;
          float warp = fbm(uv * 0.65 + vec2(1.2, 3.4) + uTime * 0.002);
          // Two cloud decks: long wind-combed cirrus and finer broken streaks.
          float n1 = fbm(uv * vec2(0.80, 2.50) + warp * 1.35 + vec2(4.2 + uTime * 0.007, 1.8));
          float n2 = fbm(uv * vec2(2.10, 5.60) + vec2(8.0 + uTime * 0.011, 2.6));
          float band1 = smoothstep(0.50, 0.64, n1);
          float band2 = smoothstep(0.53, 0.74, n2);
          float cover = clamp(band1 * 0.88 + band2 * 0.42, 0.0, 1.0);
          cover *= smoothstep(0.004, 0.085, d.y) * (1.0 - smoothstep(0.42, 0.82, d.y));
          // Undersides keep cool mauve shadow; sun-facing rims glow peach/gold.
          float lit = clamp(pow(sdot, 2.5) * 0.95 + 0.18, 0.0, 1.0);
          vec3 cloudShadow = mix(vec3(0.16, 0.16, 0.32), vec3(0.42, 0.25, 0.36), smoothstep(0.0, 0.35, h));
          vec3 cloudLight = mix(vec3(0.88, 0.46, 0.38), vec3(1.00, 0.78, 0.56), smoothstep(0.35, 0.8, h));
          vec3 cloud = mix(cloudShadow, cloudLight, clamp(smoothstep(0.48, 0.84, n1) * lit + band2 * 0.20, 0.0, 1.0));
          col = mix(col, cloud, cover * 0.88);
        }
        col = pow(max(col, 0.0), vec3(0.94));
        gl_FragColor = vec4(col, 1.0);
      }`,
  });
  sky = new THREE.Mesh(new THREE.SphereGeometry(9000, 40, 24), mat);
  sky.frustumCulled = false;
  sky.renderOrder = -1000;
  scene.add(sky);
}

buildSky();

// Image-based lighting: a tiny painted sunset equirect feeds a PMREM so ice,
// glass, brass and wet roofs pick up real warm highlights instead of flat
// lighting. The visible sky stays the shader above.
async function buildEnvironment() {
  // Photographic dusk sky: one HDRI drives background, reflections and
  // indirect light across all districts. Painted fallback only if unavailable.
  try {
    const hdr = await new HDRLoader().loadAsync('assets/textures/hdri/kloppenheim_06_puresky_4k.hdr');
    hdr.mapping = THREE.EquirectangularReflectionMapping;
    const pmrem = new THREE.PMREMGenerator(renderer);
    pmrem.compileEquirectangularShader();
    scene.environment = pmrem.fromEquirectangular(hdr).texture;
    scene.environmentIntensity = 0.6;
    scene.background = hdr;
    scene.backgroundBlurriness = 0.025;
    scene.backgroundIntensity = 0.64;
    scene.backgroundRotation = new THREE.Euler(0, 2.3, 0);
    scene.environmentRotation = new THREE.Euler(0, 2.3, 0);
    pmrem.dispose();
    return;
  } catch (e) {
    console.warn('HDR sky unavailable, using painted fallback', e);
  }
  const cv = document.createElement('canvas');
  cv.width = 1024; cv.height = 512;
  const ctx = cv.getContext('2d');
  const g = ctx.createLinearGradient(0, 0, 0, 512);
  g.addColorStop(0.00, '#1c2c55');
  g.addColorStop(0.24, '#594a72');
  g.addColorStop(0.42, '#d47a66');
  g.addColorStop(0.49, '#ffc07c');
  g.addColorStop(0.51, '#9e7a5a');
  g.addColorStop(0.72, '#3d4a38');
  g.addColorStop(1.00, '#1c2521');
  ctx.fillStyle = g; ctx.fillRect(0, 0, 1024, 512);
  const sx = 690, sy = 240;
  const sunGrad = ctx.createRadialGradient(sx, sy, 2, sx, sy, 170);
  sunGrad.addColorStop(0.0, 'rgba(255,248,218,1)');
  sunGrad.addColorStop(0.08, 'rgba(255,222,160,0.95)');
  sunGrad.addColorStop(0.38, 'rgba(255,160,96,0.36)');
  sunGrad.addColorStop(1.0, 'rgba(255,130,80,0)');
  ctx.fillStyle = sunGrad; ctx.fillRect(0, 0, 1024, 512);
  const tex = new THREE.CanvasTexture(cv);
  tex.mapping = THREE.EquirectangularReflectionMapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  const pmrem = new THREE.PMREMGenerator(renderer);
  pmrem.compileEquirectangularShader();
  scene.environment = pmrem.fromEquirectangular(tex).texture;
  scene.environmentIntensity = 0.58;
  tex.dispose();
  pmrem.dispose();
}
await buildEnvironment();


// ---------------------------------------------------------------------------
// Light
// ---------------------------------------------------------------------------
scene.add(new THREE.HemisphereLight(0xffe2d0, 0x4a5d45, 0.64));

const sun = new THREE.DirectionalLight(0xffd6ae, 4.35);
sun.position.copy(sunDir).multiplyScalar(600);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
sun.shadow.camera.near = 10;
sun.shadow.camera.far = 1400;
const S = 360;
sun.shadow.camera.left = -S;
sun.shadow.camera.right = S;
sun.shadow.camera.top = S;
sun.shadow.camera.bottom = -S;
sun.shadow.bias = -0.00035;
sun.shadow.normalBias = 0.032;
// The orthographic shadow frustum tightens around close views so the fixed
// 4096px map resolves crisp contact shadows, and opens up again for the wide
// district / world presets where every silhouette has to fit inside it.
let sunShadowSpan = S;
scene.add(sun);
scene.add(sun.target);

const rim = new THREE.DirectionalLight(0x91a9e8, 0.5);
rim.position.set(400, 230, 320);
scene.add(rim);

// A low warm bounce from the opposite horizon separates shadowed undersides
// without flattening the key light.
const bounce = new THREE.DirectionalLight(0xffae76, 0.18);
bounce.position.set(130, 45, 280);
scene.add(bounce);

// ---------------------------------------------------------------------------
// Post-processing: HDR bloom on embers/windows/sun, filmic grade, subtle lens
// vignette and grain. MSAA is kept on the composer target for clean edges.
// ---------------------------------------------------------------------------
const composerTarget = new THREE.WebGLRenderTarget(innerWidth, innerHeight, {
  type: THREE.HalfFloatType,
  samples: 4,
  depthBuffer: true,
});
const composer = new EffectComposer(renderer, composerTarget);
composer.setPixelRatio(renderer.getPixelRatio());
composer.setSize(innerWidth, innerHeight);
composer.addPass(new RenderPass(scene, camera));
const bloomPass = new UnrealBloomPass(
  new THREE.Vector2(innerWidth, innerHeight), 0.22, 0.55, 1.0
);
composer.addPass(bloomPass);
const GradeShader = {
  uniforms: {
    tDiffuse: { value: null },
    uTime: { value: 0 },
    uVignette: { value: 0.32 },
  },
  vertexShader: `
    varying vec2 vUv;
    void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse;
    uniform float uTime;
    uniform float uVignette;
    varying vec2 vUv;
    float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main() {
      vec3 c = texture2D(tDiffuse, vUv).rgb;
      float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
      // Filmic split-tone. The old 1.14 saturation pushed lime greens and
      // candy pinks into fluorescent territory; just below unity keeps dyes
      // rich without glowing, while highlights lean honey and shadows cool
      // toward dusty violet (the complementary bounce of a real sunset).
      c = mix(vec3(l), c, 0.94);
      c += vec3(0.010, 0.003, -0.008) * smoothstep(0.18, 0.9, l);
      c += vec3(-0.004, -0.001, 0.008) * (1.0 - smoothstep(0.0, 0.28, l));
      // Keep linear contrast monotonic for HDR highlights: a nonlinear curve
      // here folds values above 1.5 and produces rainbow fringes in the sun.
      c = max(c, 0.0);
      c = max((c - 0.16) * 1.095 + 0.16, 0.0);
      // Optical vignette and very fine grain.
      vec2 q = vUv - 0.5;
      float vig = 1.0 - uVignette * smoothstep(0.25, 0.82, length(q * vec2(1.02, 1.22)));
      c *= vig;
      c += (hash(vUv * vec2(1920.0, 1080.0) + fract(uTime) * 17.0) - 0.5) * 0.005;
      gl_FragColor = vec4(c, 1.0);
    }`,
};
const gradePass = new ShaderPass(GradeShader);
composer.addPass(gradePass);
composer.addPass(new OutputPass());

// ---------------------------------------------------------------------------
// Procedural PBR detail maps. Every surface gets a tiling albedo-detail and a
// height/bump map so timber has grain, plaster has tooth, roofs have overlapping
// shingles and ice catches the sunset instead of reading as flat paint.
// ---------------------------------------------------------------------------
const detailCache = new Map();
function detailMaps(kind) {
  if (detailCache.has(kind)) return detailCache.get(kind);
  const size = 512;
  const cv = document.createElement('canvas');
  cv.width = cv.height = size;
  const ctx = cv.getContext('2d');
  const img = ctx.createImageData(size, size);
  const d = img.data;
  const hash2 = (x, y, s = 0) => {
    let n = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(s | 0, 1442695041);
    n = Math.imul(n ^ (n >>> 13), 1274126177);
    return ((n ^ (n >>> 16)) >>> 0) / 4294967295;
  };
  const vnoise = (x, y, s = 0) => {
    const ix = Math.floor(x), iy = Math.floor(y);
    let fx = x - ix, fy = y - iy;
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
    const a = hash2(ix, iy, s), b = hash2(ix + 1, iy, s);
    const c = hash2(ix, iy + 1, s), e = hash2(ix + 1, iy + 1, s);
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + e) * fx * fy;
  };
  const fbm = (x, y, s = 0, oct = 4) => {
    let v = 0, a = 0.5, n = 0;
    for (let i = 0; i < oct; i++) {
      v += a * vnoise(x, y, s + i * 13);
      n += a; x = x * 2.03 + 11.7; y = y * 2.03 + 5.3; a *= 0.5;
    }
    return v / n;
  };
  // Shared periodic helpers for masonry / shingles so rows tile cleanly.
  let shingleRow = 0, shingleCol = 0, shingleBright = 0.9, shingleEdge = 0;
  for (let y = 0; y < size; y++) {
    const fy = y / size;
    // Shingle layout reused below in the per-pixel loop.
    const rowH = size / 8;
    shingleRow = Math.floor(y / rowH);
    const ry = y - shingleRow * rowH;
    const off = (shingleRow % 2) * (size / 16);
    for (let x = 0; x < size; x++) {
      const fx = x / size;
      let v = 0.9, bump = 0.5;
      switch (kind) {
        case 'bark': {
          const ridge = fbm(fx * 10, fy * 2.2, 3, 4);
          const crack = Math.abs(Math.sin(fx * 58 + fbm(fx * 7, fy * 2.6, 8) * 9));
          v = 0.70 + 0.20 * ridge + 0.10 * Math.sin(fx * 23 + fy * 2.0) - 0.18 * Math.pow(1 - crack, 8);
          break;
        }
        case 'wood': {
          const grain = fbm(fx * 2.2, fy * 22, 6, 4);
          const rings = Math.pow(Math.abs(Math.sin(fx * 28 + grain * 6)), 0.6);
          v = 0.76 + 0.14 * grain + 0.08 * rings - 0.08 * Math.pow(1 - rings, 5);
          const knot = Math.exp(-((fx - 0.62) ** 2 * 90 + (fy - 0.44) ** 2 * 150));
          v -= knot * 0.22;
          break;
        }
        case 'plaster': {
          const broad = fbm(fx * 5, fy * 5, 12, 5);
          const tooth = fbm(fx * 36, fy * 36, 4, 3);
          const streak = fbm(fx * 18 + broad, fy * 3, 9, 3);
          v = 0.83 + 0.09 * broad + 0.07 * tooth - 0.10 * Math.pow(streak, 3) - 0.04 * Math.pow(broad, 4);
          break;
        }
        case 'stone': {
          const rowH2 = size / 6, row = Math.floor(y / rowH2), ry2 = y - row * rowH2;
          const bw = size / 5, off2 = (row % 2) * bw * 0.5;
          const col = Math.floor((x + off2) / bw);
          const cx2 = (x + off2) - col * bw;
          const mortar = Math.min(ry2, rowH2 - ry2, cx2, bw - cx2);
          const chip = fbm(fx * 22, fy * 22, 2, 3);
          const tint = 0.78 + hash2(row, col, 31) * 0.14;
          v = tint + 0.08 * chip - 0.28 * Math.exp(-mortar * 0.55);
          break;
        }
        case 'shingle': {
          const ry2 = y - shingleRow * rowH;
          const colW = size / 8;
          shingleCol = Math.floor((x + off) / colW);
          const cx2 = (x + off) - shingleCol * colW;
          shingleBright = 0.84 + hash2(shingleRow, shingleCol, 7) * 0.14;
          // Weathering and moss on individual shingles.
          const weather = fbm(fx * 28, fy * 28, 5, 3);
          const edge = Math.min(ry2, rowH - ry2, cx2, colW - cx2);
          v = shingleBright + 0.09 * weather - 0.24 * Math.exp(-edge * 0.9);
          // Rounded lower lip catches light, the gap beneath falls to shadow.
          if (ry2 > rowH - 7) v = 0.58 + 0.08 * weather;
          if (ry2 < 4 || cx2 < 3) v *= 0.72;
          bump = 0.25 + 0.65 * Math.min(1, ry2 / (rowH * 0.6)) + 0.1 * weather - 0.35 * Math.exp(-edge * 0.7);
          break;
        }
        case 'ice': {
          const swirl = fbm(fx * 4, fy * 4, 14, 4);
          const crack = Math.pow(1 - Math.abs(Math.sin(fx * 18 + fy * 26 + swirl * 8)), 20);
          const fine = fbm(fx * 42, fy * 42, 8, 3);
          v = 0.84 + 0.10 * swirl + 0.05 * fine - 0.18 * crack;
          break;
        }
        case 'snow': {
          const drift = fbm(fx * 6, fy * 6, 15, 4);
          const powder = fbm(fx * 48, fy * 48, 2, 2);
          v = 0.90 + 0.06 * drift + 0.035 * powder;
          break;
        }
        case 'candy': {
          const swirl = fbm(fx * 7, fy * 7, 21, 4);
          const sugar = hash2(x, y, 4);
          const ribbon = Math.sin((fx + fy * 0.6) * 15 + swirl * 8) * 0.5 + 0.5;
          v = 0.87 + 0.065 * ribbon + 0.035 * (sugar - 0.5) + 0.03 * swirl;
          break;
        }
        case 'leaf': {
          const clump = fbm(fx * 11, fy * 11, 17, 4);
          const leaf = fbm(fx * 46, fy * 46, 9, 2);
          v = 0.72 + 0.20 * clump + 0.12 * leaf;
          break;
        }
        case 'fabric': {
          const warp = Math.sin(x * 1.7) * Math.sin(y * 1.7);
          const weave = fbm(fx * 30, fy * 30, 6, 2);
          v = 0.84 + 0.07 * warp + 0.07 * weave;
          break;
        }
        case 'metal': {
          const brush = fbm(fx * 2.5, fy * 46, 3, 3);
          v = 0.80 + 0.16 * brush;
          break;
        }
        default: v = 0.9;
      }
      v = Math.max(0.22, Math.min(1, v));
      const c = Math.round(v * 255);
      const i = (y * size + x) * 4;
      d[i] = c; d[i + 1] = c; d[i + 2] = c; d[i + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  const mkTex = (srgb) => {
    const t = new THREE.CanvasTexture(cv);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.anisotropy = renderer.capabilities.getMaxAnisotropy();
    const rep = { bark: [2.2, 1.4], wood: [2, 1.6], plaster: [2, 2], stone: [2, 2], shingle: [2, 3], ice: [2, 2], snow: [2, 2], candy: [2, 2], leaf: [2, 2], fabric: [3, 3], metal: [1, 1] }[kind] || [2, 2];
    t.repeat.set(rep[0], rep[1]);
    return t;
  };
  const maps = { map: mkTex(true), bump: mkTex(false) };
  detailCache.set(kind, maps);
  return maps;
}

// Colour families route shared primitives to the right procedural surface.
const FAMILY = {
  bark: new Set([C.bark, C.barkDark, 0x584438]),
  wood: new Set([C.timber, C.syrup, C.door, 0x7a4a30, 0x5c3c28, 0x3d2b1d, 0x513b2c]),
  shingle: new Set([C.roof, C.roofDark, 0x5e8a52, 0x7c5c3f, 0x5b7450, 0x486d47, 0x8a5a44]),
  leaf: new Set([C.grassDark, 0x3f6a3a, 0x4f7f3a, 0x3d6234]),
  stone: new Set([C.rock, 0x8a8172, 0x6e6658, 0x5f6570, 0x9a9285]),
  ice: new Set([C.ice, C.iceDeep, 0x8dbde2, 0xdfeef9, 0xb7d7ef, 0x7fc0e0]),
  snow: new Set([C.snow, C.iceWhite, 0xf2f4ef]),
  candy: new Set([C.candyCream, C.candyVanilla, C.candyPink, C.candyRose, C.candyMint, C.candyBerry, 0xfffaf2, 0xfff6e6, 0xf7a8c4, 0xa8c6f7, 0xe46f91, 0xf80f80]),
  fabric: new Set([...C.cloth]),
  metal: new Set([0xf1c15a, 0xc9a13a]),
};

function materialKind(color) {
  const hex = new THREE.Color(color).getHex();
  for (const k of ['bark', 'wood', 'shingle', 'leaf', 'stone', 'ice', 'snow', 'candy', 'fabric', 'metal']) {
    if (FAMILY[k].has(hex)) return k;
  }
  return 'plaster';
}

const cache = new Map();
function toon(color, opts) {
  const kind = materialKind(color);
  const key = `p${kind}:${color}:${opts ? JSON.stringify(opts) : ''}`;
  if (cache.has(key)) return cache.get(key);
  const dm = detailMaps(kind);
  const preset = {
    bark: { r: 0.94, m: 0.0, b: 0.40, cc: 0.0, ccr: 0.5, sheen: 0.05, env: 0.75 },
    wood: { r: 0.78, m: 0.0, b: 0.24, cc: 0.18, ccr: 0.5, sheen: 0.04, env: 0.9 },
    shingle: { r: 0.70, m: 0.0, b: 0.34, cc: 0.28, ccr: 0.42, sheen: 0.0, env: 1.0 },
    plaster: { r: 0.88, m: 0.0, b: 0.12, cc: 0.03, ccr: 0.6, sheen: 0.0, env: 0.82 },
    stone: { r: 0.86, m: 0.0, b: 0.30, cc: 0.05, ccr: 0.6, sheen: 0.0, env: 0.9 },
    leaf: { r: 0.76, m: 0.0, b: 0.22, cc: 0.0, ccr: 0.5, sheen: 0.28, env: 0.85 },
    ice: { r: 0.12, m: 0.0, b: 0.14, cc: 1.0, ccr: 0.055, sheen: 0.0, env: 2.25 },
    snow: { r: 0.70, m: 0.0, b: 0.09, cc: 0.12, ccr: 0.45, sheen: 0.32, env: 0.95 },
    candy: { r: 0.27, m: 0.0, b: 0.12, cc: 0.82, ccr: 0.16, sheen: 0.08, env: 1.12 },
    fabric: { r: 0.82, m: 0.0, b: 0.10, cc: 0.0, ccr: 0.5, sheen: 0.85, env: 0.82 },
    metal: { r: 0.26, m: 0.9, b: 0.07, cc: 0.15, ccr: 0.25, sheen: 0.0, env: 1.95 },
    default: { r: 0.84, m: 0.0, b: 0.10, cc: 0.02, ccr: 0.5, sheen: 0.0, env: 0.88 },
  }[kind] || { r: 0.84, m: 0.0, b: 0.10, cc: 0.02, ccr: 0.5, sheen: 0.0, env: 0.88 };
  const m = new THREE.MeshPhysicalMaterial({
    color,
    map: dm.map,
    bumpMap: dm.bump,
    bumpScale: preset.b,
    roughness: preset.r,
    metalness: preset.m,
    clearcoat: preset.cc,
    clearcoatRoughness: preset.ccr,
    sheen: preset.sheen,
    sheenColor: new THREE.Color(color),
    sheenRoughness: 0.62,
    ior: kind === 'ice' ? 1.31 : 1.5,
    envMapIntensity: preset.env,
    ...(opts || {}),
  });
  cache.set(key, m);
  return m;
}
function glowMat(color, emissive, intensity = 1.8) {
  const key = `g${color}${emissive}${intensity}`;
  if (cache.has(key)) return cache.get(key);
  const m = new THREE.MeshStandardMaterial({
    color,
    roughness: 0.32,
    metalness: 0.0,
    emissive: new THREE.Color(emissive),
    emissiveIntensity: intensity,
    envMapIntensity: 0.9,
  });
  cache.set(key, m);
  return m;
}

// Cel outlines are deliberately retired: the realistic pass relies on form,
// contact shadow and material breakup instead of ink hulls.
function ink(mesh, _amount = 0.04) {
  return mesh;
}

// ---------------------------------------------------------------------------
// Living water
// ---------------------------------------------------------------------------
// One shader family drives every open-water surface in the world: the leads in
// the frozen marsh, the Grass Lands brook and the swamp pools. The surface is
// built from travelling wavelets (analytic ripples + fbm micro-chop), a
// view-dependent Fresnel mix between deep body colour and the painted dusk
// sky, and a tight warm sun glint. It is deliberately world-space so it works
// on curved ribbons and irregular polynya geometry without UV seams.
const WATER_MATS = [];
function waterMaterial(opts = {}) {
  const deep = new THREE.Color(opts.deep ?? 0x041d2d);
  const shallow = new THREE.Color(opts.shallow ?? 0x0e5a70);
  const mat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    polygonOffset: true,
    polygonOffsetFactor: -1.5,
    polygonOffsetUnits: -1.5,
    uniforms: {
      uTime: { value: 0 },
      uDeep: { value: deep },
      uShallow: { value: shallow },
      uSunDir: { value: sunDir.clone() },
      uFogColor: { value: scene.fog.color.clone() },
      uFogDensity: { value: scene.fog.density },
      uAlpha: { value: opts.alpha ?? 0.9 },
      uWaveScale: { value: opts.waveScale ?? 0.6 },
      uFlow: { value: opts.flow ?? 0.55 },
      uChop: { value: opts.chop ?? 1.0 },
      uFoam: { value: opts.foam ?? 0.35 },
    },
    vertexShader: `
      varying vec3 vWorld;
      varying vec3 vNormalW;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorld = wp.xyz;
        vNormalW = normalize(mat3(modelMatrix) * normal);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }`,
    fragmentShader: `
      precision highp float;
      varying vec3 vWorld;
      varying vec3 vNormalW;
      uniform float uTime, uFogDensity, uAlpha, uWaveScale, uFlow, uChop, uFoam;
      uniform vec3 uDeep, uShallow, uSunDir, uFogColor;
      float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123); }
      float noise(vec2 p) {
        vec2 i = floor(p); vec2 f = fract(p);
        f = f * f * (3.0 - 2.0 * f);
        return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
                   mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
      }
      float fbm(vec2 p) {
        float v = 0.0; float a = 0.5;
        mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);
        for (int i = 0; i < 4; i++) { v += a * noise(p); p = rot * p * 2.03 + vec2(11.3, 5.7); a *= 0.5; }
        return v;
      }
      // Analytic slope of a handful of travelling directional wavelets. This
      // is what makes the reflections and sun glints actually move.
      vec2 waveSlope(vec2 p, float t, float flow) {
        vec2 g = vec2(0.0);
        vec2 d; float k; float s; float a;
        d = normalize(vec2(1.0, 0.35));  k = 0.95; s = 1.15; a = 0.085;
        g += d * cos(dot(p, d) * k + t * s * flow) * a * k;
        d = normalize(vec2(-0.5, 1.0)); k = 1.65; s = 1.85; a = 0.052;
        g += d * cos(dot(p, d) * k + t * s * flow + 1.7) * a * k;
        d = normalize(vec2(0.85, -0.8)); k = 2.7; s = 2.7; a = 0.030;
        g += d * cos(dot(p, d) * k + t * s * flow + 4.1) * a * k;
        d = normalize(vec2(-1.0, -0.2)); k = 4.6; s = 3.9; a = 0.014;
        g += d * cos(dot(p, d) * k + t * s * flow + 2.3) * a * k;
        return g;
      }
      void main() {
        vec2 p = vWorld.xz * uWaveScale;
        float t = uTime;
        // Large travelling ripples plus fine wind-driven chop.
        vec2 g = waveSlope(p, t, uFlow);
        float e = 0.22;
        vec2 q = p * 2.6 + vec2(t * 0.22 * uFlow, -t * 0.13 * uFlow);
        float h0 = fbm(q);
        float hx = fbm(q + vec2(e, 0.0));
        float hz = fbm(q + vec2(0.0, e));
        g += vec2(hx - h0, hz - h0) * 3.1 * uChop;
        vec3 N = normalize(vec3(-g.x * 0.62, 1.0, -g.y * 0.62));
        N = normalize(mix(normalize(vNormalW), N, 0.92));
        vec3 V = normalize(cameraPosition - vWorld);
        float ndv = clamp(dot(N, V), 0.0, 1.0);
        float fresnel = 0.035 + 0.965 * pow(1.0 - ndv, 4.2);
        vec3 R = reflect(-V, N);
        // Reflection of the same painted dusk palette as the sky dome.
        float h = clamp(R.y, 0.0, 1.0);
        vec3 horizon = vec3(1.0, 0.58, 0.27);
        vec3 mid = vec3(0.80, 0.34, 0.34);
        vec3 upper = vec3(0.24, 0.25, 0.50);
        vec3 sky = mix(horizon, mid, smoothstep(0.0, 0.16, h));
        sky = mix(sky, upper, smoothstep(0.12, 0.48, h));
        // Slightly warm the side of the sky facing the sun.
        float sunSide = clamp(dot(normalize(R.xz), normalize(uSunDir.xz)) * 0.5 + 0.5, 0.0, 1.0);
        sky = mix(sky, horizon * 1.08, sunSide * (1.0 - smoothstep(0.0, 0.22, h)) * 0.5);
        // Body colour: deeper in the troughs and richer toward the centre.
        float depthMix = fbm(vWorld.xz * 0.075 + vec2(t * 0.018, 0.0));
        vec3 body = mix(uDeep, uShallow, 0.24 + 0.52 * depthMix);
        // Soft sky-lit scattering just beneath the surface.
        body += uShallow * 0.24 * (0.5 + 0.5 * sin(depthMix * 8.0 + t * 0.45));
        vec3 col = mix(body, sky, clamp(fresnel * 0.9, 0.0, 0.86));
        // Sun path: a broad warm sheen and tight sparkling glints.
        vec3 L = normalize(uSunDir);
        vec3 H = normalize(V + L);
        float nh = max(dot(N, H), 0.0);
        float glint = pow(nh, 260.0) * 2.4 + pow(nh, 34.0) * 0.22;
        float sheen = pow(nh, 7.0) * 0.1;
        col += vec3(1.0, 0.80, 0.56) * (glint + sheen);
        // Fine foam/ripple crests; kept low and broken so it never reads as
        // milky paint. Stronger on the moving brook and mild on still pools.
        float crest = smoothstep(0.72, 0.86, fbm(p * 3.4 + vec2(-t * 0.42 * uFlow, t * 0.26 * uFlow)));
        col += vec3(0.92, 0.78, 0.66) * crest * 0.09 * uFoam * 2.0;
        float dist = length(cameraPosition - vWorld);
        float fog = 1.0 - exp(-uFogDensity * uFogDensity * dist * dist);
        col = mix(col, uFogColor, clamp(fog, 0.0, 1.0));
        float alpha = clamp(uAlpha + fresnel * 0.1 + glint * 0.25, 0.0, 1.0);
        gl_FragColor = vec4(col, alpha);
      }`,
  });
  WATER_MATS.push(mat);
  return mat;
}

const G = {
  box: new RoundedBoxGeometry(1, 1, 1, 2, 0.035),
  cyl: new THREE.CylinderGeometry(1, 1, 1, 24, 1),
  cylLow: new THREE.CylinderGeometry(1, 1, 1, 12, 1),
  sphere: new THREE.SphereGeometry(1, 24, 16),
  cone: new THREE.ConeGeometry(1, 1, 24, 2),
  coneLow: new THREE.ConeGeometry(1, 1, 12, 2),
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
  // Candy Kingdom gets the same treatment: a real flat golden shelf large
  // enough for the city disc, walls, town and approach. Its group is placed
  // at one baseY, so undulating terrain used to leave the disc and wall
  // floating several metres above the ground on one side.
  const candyDist = Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z);
  if (candyDist < 300) {
    const blend = smooth(Math.min(1, Math.max(0, (candyDist - 220) / 80)));
    h = 30 * (1 - blend) + h * blend;
  }
  // Ice Kingdom sits on a genuinely flat snow shelf. All of its walls, spires,
  // igloos, pines and the frozen stair are built in one group around baseY;
  // the rolling noise used to make them hover up to 6 m over the undulating
  // snow (and the outer pines up to 27 m). Blend from the flat shelf to the
  // natural rolling snow country outside the town.
  const iceDist = Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z);
  if (iceDist < 315) {
    // the flat shelf also carries the wide frozen lake and pine belt
    const blend = smooth(Math.min(1, Math.max(0, (iceDist - 245) / 70)));
    h = 21 * (1 - blend) + h * blend;
  }
  // Phase 4: carve a shallow basin under the frozen marsh/pool. The original
  // flat terrain sheet used to poke through the authored sheet's polynyas as
  // brown triangles. Lowering it inside the pool lets the deep-water fill and
  // the ice shelf's strata sit naturally below the walk datum (baseY + 0.14).
  {
    const pdx = (x - WORLD.ice.x - 155) / 64, pdz = (z - WORLD.ice.z + 92) / 51;
    const pd = Math.hypot(pdx, pdz);
    if (pd < 1) h -= 1.50 * smooth(1 - pd);
  }
  // Firepit terrace: flat within flatR, smoothly blended back into the hill.
  {
    const fd = Math.hypot(x - FIRE_SITE.x, z - FIRE_SITE.z);
    if (fd < FIRE_SITE.blendR) {
      const k = smooth(Math.min(1, Math.max(0, (fd - FIRE_SITE.flatR) / (FIRE_SITE.blendR - FIRE_SITE.flatR))));
      h = FIRE_SITE.y * (1 - k) + h * k;
    }
  }
  return h;
}

async function buildTerrain() {
  // Extend the ground to ±2400 m so every authored horizon range module
  // (centres at 1320/1545 m, widths up to ~1850 m tangentially) stands on
  // terrain instead of beyond its edge. The old 2400 m plane ended at ±1200
  // while legacy cone "peaks" sat at 1380-2050 m with nothing below them.
  const size = 4800;
  // Finer terrain grid keeps the narrower trail colour and plateau rims crisp.
  const seg = 620;
  const geo = new THREE.PlaneGeometry(size, size, seg, seg);
  geo.rotateX(-Math.PI / 2);

  const pos = geo.attributes.position;
  const colors = new Float32Array(pos.count * 3);
  const cG = new THREE.Color(C.grass);
  const cGD = new THREE.Color(C.grassDark);
  const cGL = new THREE.Color(C.grassLight);
  const cP = new THREE.Color(C.path);
  const cS = new THREE.Color(C.snow);
  const cCandy = new THREE.Color(0xc9aa96);
  const cRock = new THREE.Color(C.rock);
  const cDeep = new THREE.Color(0x3a543e);
  const cLush = new THREE.Color(0x557a4a);
  const cDry = new THREE.Color(0x9c946b);
  const tmp = new THREE.Color();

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
    // Broad sun-bleached / wetter meadow patches. The old two-tone vertex
    // colour read as one flat carpet from the world overview; these slow
    // overlapping waves give the open Grass Lands a believable dry-to-lush
    // mosaic without adding geometry or changing walkable terrain.
    const macro = 0.5 + 0.22 * Math.sin(x * 0.011 + 0.7 * Math.sin(z * 0.008))
      + 0.16 * Math.sin(z * 0.017 + x * 0.004 + 1.6) + 0.08 * Math.sin((x - z) * 0.031);
    tmp.lerp(cLush, smooth(Math.max(0, Math.min(1, (macro - 0.53) * 2.0))) * 0.44);
    tmp.lerp(cDry, smooth(Math.max(0, Math.min(1, (0.45 - macro) * 2.2))) * 0.34);

    // snow country around the ice kingdom. A low-frequency wobble in the
    // snowline replaces the perfect circular boundary that made the biome
    // look stamped onto the continent from the overview.
    const di = Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z)
      + 24 * Math.sin(x * 0.022 + z * 0.007) * Math.sin(z * 0.027 - 0.8) + 9 * Math.sin((x + z) * 0.051);
    if (di < 336) tmp.lerp(cS, smooth(Math.min(1, (336 - di) / 92)) * 0.97);

    // candy plateau: peanut brittle
    const dc = Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z);
    if (dc < 200) tmp.lerp(cCandy, smooth(Math.min(1, (200 - dc) / 95)) * 0.62);

    // trails are painted AFTER the district tints so the dirt road remains
    // legible all the way up to each gate instead of disappearing under snow
    // or the candy shelf.
    const tr = trailAt(x, z);
    const edge = tr.trail.dirtHalf;
    if (tr.d < edge + 4.5) {
      const fade = 1 - smooth(Math.min(1, Math.max(0, (tr.d - edge * 0.7) / (edge * 0.3 + 3.6))));
      tmp.lerp(cP, fade * 0.96);
      // dusty wheel-rut / verge variation so the trail is not a flat ribbon
      const wob = 0.94 + 0.06 * Math.sin(tr.d * 1.7 + x * 0.07);
      tmp.multiplyScalar(0.9 + 0.1 * wob);
    }

    // exposed rock high up, deep green in the hollows
    if (y > 78) tmp.lerp(cRock, smooth(Math.min(1, (y - 78) / 60)) * 0.7);
    if (y < 2) tmp.lerp(cDeep, 0.35);

    colors[k * 3] = tmp.r;
    colors[k * 3 + 1] = tmp.g;
    colors[k * 3 + 2] = tmp.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();

  const gt = await groundTextures();
  const mesh = new THREE.Mesh(
    geo,
    new THREE.MeshStandardMaterial({
      vertexColors: true,
      map: gt.map,
      bumpMap: gt.bumpMap,
      bumpScale: 0.55,
      roughness: 0.96,
      metalness: 0.0,
      envMapIntensity: 0.55,
    })
  );
  mesh.receiveShadow = true;
  scene.add(mesh);
}

// ---------------------------------------------------------------------------
// Grass + flower instancing, dense near the settlements
// ---------------------------------------------------------------------------
function scatterGrass() {
  // -------------------------------------------------------------------------
  // Meadow: dense multi-blade grass cards (a real fanned tuft, not three
  // sticks) and wind-bent alpha cards for the wildflowers. Everything is
  // seated on terrain and kept off the baked trails and settlement floors.
  // -------------------------------------------------------------------------
  const bladeCv = document.createElement('canvas');
  bladeCv.width = bladeCv.height = 256;
  const bctx = bladeCv.getContext('2d');
  let bs = 9417;
  const br = () => ((bs = Math.imul(bs, 1664525) + 1013904223 >>> 0) / 4294967296);
  const palette = ['#354d2d', '#425d32', '#516c38', '#607b3e', '#748c48', '#8b9b55'];
  // Draw back-to-front so the darker, taller culms sit behind sunlit blades.
  for (let pass = 0; pass < 3; pass++) {
    for (let i = 0; i < 11; i++) {
      const baseX = 128 + (br() - 0.5) * (70 + pass * 30);
      const tipX = baseX + (br() - 0.5) * (100 + pass * 25);
      const topY = 156 - br() * (84 + pass * 12) - (pass === 0 ? 16 : 0);
      const w = 4 + br() * 6 + pass;
      const col = palette[Math.min(palette.length - 1, Math.floor(br() * palette.length * 0.75) + pass)];
      const grad = bctx.createLinearGradient(0, 256, 0, topY);
      // Ground-coloured, slightly translucent roots blend the card into the
      // lawn instead of forming a hard dark slab under every tuft.
      grad.addColorStop(0, 'rgba(72,98,55,0.82)');
      grad.addColorStop(0.45, col);
      grad.addColorStop(1, '#bcc184');
      bctx.fillStyle = grad;
      bctx.globalAlpha = 0.9 + br() * 0.1;
      bctx.beginPath();
      bctx.moveTo(baseX - w, 256);
      bctx.bezierCurveTo(baseX - w * 0.6, 205, tipX - w * 0.15, topY + 50, tipX, topY);
      bctx.bezierCurveTo(tipX + w * 0.35, topY + 55, baseX + w * 0.7, 212, baseX + w, 256);
      bctx.closePath();
      bctx.fill();
      // A thin sunlit edge down one side gives each blade some volume.
      bctx.strokeStyle = 'rgba(214,220,154,0.30)';
      bctx.lineWidth = 1.1;
      bctx.beginPath();
      bctx.moveTo(baseX - w * 0.35, 252);
      bctx.quadraticCurveTo(baseX - w * 0.2, 205, tipX, topY);
      bctx.stroke();
      // A few oat-like seed heads catch the low sun.
      if (br() > 0.77) {
        bctx.fillStyle = 'rgba(202,184,126,0.80)';
        for (let k = 0; k < 5; k++) {
          bctx.beginPath();
          bctx.ellipse(tipX + (k - 2) * 2.8, topY + 7 + k * 4.5, 2.6, 5.2, (k - 2) * 0.25, 0, Math.PI * 2);
          bctx.fill();
        }
      }
    }
  }
  bctx.globalAlpha = 1;
  const bladeTex = new THREE.CanvasTexture(bladeCv);
  bladeTex.colorSpace = THREE.SRGBColorSpace;
  bladeTex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const blade = new THREE.PlaneGeometry(0.72, 0.74);
  blade.translate(0, 0.34, 0);
  const mats = [0xffffff, 0xf0f7dc, 0xdce9c0].map((c) =>
    new THREE.MeshStandardMaterial({
      color: c,
      map: bladeTex,
      alphaTest: 0.26,
      roughness: 0.94,
      metalness: 0.0,
      envMapIntensity: 0.55,
      side: THREE.DoubleSide,
    })
  );

  const total = 96000;
  const per = Math.floor(total / mats.length);
  const m = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const e = new THREE.Euler();
  const s = new THREE.Vector3();
  const p = new THREE.Vector3();

  const onTrail = (x, z) => nearTrail(x, z, 0.1);
  const centres = [
    { p: WORLD.hill, r: 135, w: 0.88 },
    { p: WORLD.candy, r: 175, w: 0.07 },
    { p: WORLD.ice, r: 165, w: 0.05 },
  ];
  const pickCentre = () => {
    const t = rnd();
    let acc = 0;
    for (const c of centres) { acc += c.w; if (t <= acc) return c; }
    return centres[0];
  };

  mats.forEach((mat) => {
    const inst = new THREE.InstancedMesh(blade, mat, per);
    inst.castShadow = false;
    inst.receiveShadow = false;
    inst.frustumCulled = false;
    let n = 0;
    for (let i = 0; i < per; i++) {
      const c = pickCentre();
      const a = rnd() * Math.PI * 2;
      const r = Math.pow(rnd(), 1.08) * c.r;
      const x = c.p.x + Math.cos(a) * r;
      const z = c.p.z + Math.sin(a) * r;
      if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 97) continue;
      if (Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 106) continue;
      if (onTrail(x, z) && rnd() > 0.12) continue;
      if (rnd() > c.w / 0.88) continue;
      const y = terrainHeight(x, z);
      p.set(x, y - 0.025, z);
      e.set(0, rnd() * Math.PI * 2, (rnd() - 0.5) * 0.3);
      q.setFromEuler(e);
      const k = rr(0.5, 1.12);
      s.set(k * rr(0.8, 1.25), k * rr(0.8, 1.34), k);
      m.compose(p, q, s);
      inst.setMatrixAt(n++, m);
    }
    inst.count = n;
    inst.instanceMatrix.needsUpdate = true;
    inst.userData.grass = true;
    scene.add(inst);
  });

  // Wildflower card: stem, leaves and a five-petal bloom tinted per instance.
  const fc = document.createElement('canvas');
  fc.width = fc.height = 128;
  const fctx = fc.getContext('2d');
  fctx.clearRect(0, 0, 128, 128);
  fctx.strokeStyle = '#4e7438'; fctx.lineWidth = 3.2; fctx.lineCap = 'round';
  fctx.beginPath(); fctx.moveTo(64, 126); fctx.quadraticCurveTo(61, 91, 66, 54); fctx.stroke();
  fctx.fillStyle = '#547b3b';
  fctx.beginPath(); fctx.ellipse(52, 94, 14, 5, -0.62, 0, Math.PI * 2); fctx.fill();
  fctx.beginPath(); fctx.ellipse(78, 82, 12, 4.4, 0.58, 0, Math.PI * 2); fctx.fill();
  for (let i = 0; i < 5; i++) {
    const ang = -Math.PI / 2 + i * Math.PI * 2 / 5;
    const cx = 64 + Math.cos(ang) * 21;
    const cy = 47 + Math.sin(ang) * 21;
    const pg = fctx.createRadialGradient(cx, cy, 2, cx, cy, 21);
    pg.addColorStop(0, 'rgba(255,255,250,1)');
    pg.addColorStop(0.62, 'rgba(255,250,239,0.98)');
    pg.addColorStop(1, 'rgba(244,236,222,0.85)');
    fctx.fillStyle = pg;
    fctx.beginPath(); fctx.ellipse(cx, cy, 18, 11, ang, 0, Math.PI * 2); fctx.fill();
  }
  const cg = fctx.createRadialGradient(64, 47, 1, 64, 47, 9);
  cg.addColorStop(0, '#fff2a8'); cg.addColorStop(0.55, '#f5c23e'); cg.addColorStop(1, '#c78c22');
  fctx.fillStyle = cg; fctx.beginPath(); fctx.arc(64, 47, 8.5, 0, Math.PI * 2); fctx.fill();
  const flowerTex = new THREE.CanvasTexture(fc);
  flowerTex.colorSpace = THREE.SRGBColorSpace;
  flowerTex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const fp1 = new THREE.PlaneGeometry(0.43, 0.43); fp1.translate(0, 0.205, 0);
  const fp2 = fp1.clone(); fp2.rotateY(Math.PI / 2);
  const fgeo = mergeGeometries([fp1, fp2]);
  const fm = new THREE.MeshStandardMaterial({
    color: 0xffffff, map: flowerTex, alphaTest: 0.32, roughness: 0.82,
    metalness: 0.0, envMapIntensity: 0.65, side: THREE.DoubleSide,
  });
  const flowerCols = [0xfff5dd, 0xe98ca4, 0xffd05d, 0xba97df, 0xf5b7c9, 0xf4edf8, 0xef9a62];
  const flowerCount = 5200;
  const flowers = new THREE.InstancedMesh(fgeo, fm, flowerCount);
  flowers.castShadow = false; flowers.receiveShadow = false; flowers.frustumCulled = false;
  let fn = 0;
  for (let i = 0; i < flowerCount; i++) {
    const a = rnd() * Math.PI * 2;
    const r = Math.pow(rnd(), 1.24) * 128;
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    if (Math.hypot(x, z) < 5 || onTrail(x, z)) continue;
    if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 112) continue;
    if (Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 120) continue;
    p.set(x, terrainHeight(x, z) - 0.01, z);
    e.set((rnd() - 0.5) * 0.15, rnd() * Math.PI * 2, (rnd() - 0.5) * 0.16);
    q.setFromEuler(e);
    const k = rr(0.62, 1.18);
    s.set(k, k * rr(0.85, 1.25), k);
    m.compose(p, q, s);
    flowers.setMatrixAt(fn, m);
    const c = new THREE.Color(flowerCols[Math.floor(rnd() * flowerCols.length)]);
    c.offsetHSL(0, 0, rr(-0.04, 0.04));
    flowers.setColorAt(fn, c);
    fn++;
  }
  flowers.count = fn;
  flowers.instanceMatrix.needsUpdate = true;
  flowers.instanceColor.needsUpdate = true;
  flowers.userData.flowers = true;
  scene.add(flowers);
}

// ---------------------------------------------------------------------------
// Collision shapes + walkable treehouse surfaces
// ---------------------------------------------------------------------------
const PLAYER_RADIUS = 0.48;
const PLAYER_HEIGHT = 1.72;
const PLAYER_EYE = 1.68;
const colliders = [];       // circles and oriented boxes, with a vertical range
const ringColliders = [];   // curtain walls with a gate opening
let nextColliderId = 1;
let treehouseInfo = null;
let iceStairInfo = null;
const TH_SCALE = 1.9;
const TH_YAW = Math.PI * 0.08;

function addCircleCollider(x, z, r, yMin = -1e9, yMax = 1e9, label = '') {
  if (r > 0) {
    const c = { id: `col-${nextColliderId++}`, type: 'circle', x, z, r, yMin, yMax, label };
    colliders.push(c);
    return c;
  }
  return null;
}
function addBoxCollider(x, z, hx, hz, rot, yMin = -1e9, yMax = 1e9, label = '') {
  if (!(hx > 0) || !(hz > 0)) return null;
  const c = { id: `col-${nextColliderId++}`, type: 'box', x, z, hx, hz, rot, yMin, yMax, label };
  colliders.push(c);
  return c;
}
function addRingCollider(x, z, r, thick, yMin, yMax, gateAngle, gateHalf, label = '') {
  const c = { id: `ring-${nextColliderId++}`, x, z, r, thick, yMin, yMax, gateAngle, gateHalf, label };
  ringColliders.push(c);
  return c;
}

// local-to-Ice footprint of the frozen pond (used to keep trees/piles off it)
function insideIceLake(lx, lz) {
  const ex = (lx - 155) / 68, ez = (lz + 92) / 56;
  return ex * ex + ez * ez < 1;
}

// Candy city floor tiers: measured walkable heights above the flat shelf.
// Steps between tiers are <= 0.08 m, so the old 1.05 m cliff is gone.
function candyFloorLocal(lx, lz) {
  const r = Math.hypot(lx, lz);
  if (r <= 78) return 0.28;
  if (r <= 88) return 0.20;
  if (r <= 96) return 0.12;
  return 0;
}
function candyFloorAt(x, z, maxY) {
  const lx = x - WORLD.candy.x, lz = z - WORLD.candy.z;
  if (Math.hypot(lx, lz) > 96) return null;
  const wy = terrainHeight(WORLD.candy.x, WORLD.candy.z) + candyFloorLocal(lx, lz);
  return wy <= maxY ? wy : null;
}

// Lowest terrain height under a footprint disc. Models on the hill slopes were
// anchored at terrainHeight(centre), so their downhill side hovered over the
// slope. Sampling the whole footprint lets us seat the base on the low side and
// bury the uphill side instead.
function groundUnder(x, z, radius = 0.5) {
  let g = terrainHeight(x, z);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    g = Math.min(g, terrainHeight(x + Math.cos(a) * radius, z + Math.sin(a) * radius));
  }
  return g;
}

// The treehouse GLB is built from measured local coordinates (build_treehouse.py:
// Blender X/Y/Z -> glTF X/Z/-Y). On top of terrain following, these rectangles
// and ramps make the switchback stair, balcony, rope bridge and lookout actually
// walkable instead of letting the visitor fall through the model.
function treehouseSurfaceAt(x, z, maxY) {
  if (!treehouseInfo) return null;
  const info = treehouseInfo;
  const dx = x - info.x;
  const dz = z - info.z;
  const c = Math.cos(info.yaw);
  const s = Math.sin(info.yaw);
  const lx = (c * dx - s * dz) / info.scale;
  const lz = (s * dx + c * dz) / info.scale;
  let best = null;
  const consider = (localY) => {
    const wy = info.y + info.scale * localY;
    if (wy <= maxY && (best === null || wy > best)) best = wy;
  };
  // three switchback flights at local z = 7.30 (glTF front is +z)
  if (Math.abs(lz - 7.30) <= 0.62) {
    if (lx >= 1.42 && lx <= 4.92) consider(((4.92 - lx) / 3.5) * 1.43);
    if (lx >= -3.86 && lx <= 0.14) consider(1.43 + ((0.14 - lx) / 4.0) * 1.44);
    if (lx >= -3.86 && lx <= 0.38) consider(2.87 + ((lx + 3.86) / 4.24) * 1.43);
  }
  if (Math.abs(lx - 0.78) <= 0.72 && Math.abs(lz - 7.30) <= 0.82) consider(1.43);
  if (Math.abs(lx + 4.50) <= 0.72 && Math.abs(lz - 7.30) <= 0.82) consider(2.87);
  if (Math.abs(lx - 0.34) <= 0.75 && lz >= 6.58 && lz <= 7.45) consider(4.30);
  // balcony deck
  if (lx >= -5.32 && lx <= 5.02 && lz >= 4.38 && lz <= 6.66) consider(4.30);
  // rope bridge, measured from the deck's front-right corner to the lookout
  {
    const ax = 4.87, az = 6.62, bx = 8.22, bz = 1.86;
    const vx = bx - ax, vz = bz - az, l2 = vx * vx + vz * vz;
    const t = ((lx - ax) * vx + (lz - az) * vz) / l2;
    if (t >= 0 && t <= 1) {
      const px = ax + vx * t, pz = az + vz * t;
      if (Math.hypot(lx - px, lz - pz) <= 0.64) {
        consider(4.32 + (4.83 - 4.32) * t - 0.34 * 4 * t * (1 - t));
      }
    }
  }
  // lookout platform
  if (lx >= 8.10 && lx <= 11.30 && lz >= 0.40 && lz <= 3.20) consider(4.86);
  return best;
}

function walkGroundAt(x, z, maxY) {
  let g = terrainHeight(x, z);
  const th = treehouseSurfaceAt(x, z, maxY);
  if (th !== null && th > g) g = th;
  const is = iceSurfaceAt(x, z, maxY);
  if (is !== null && is > g) g = is;
  const cf = candyFloorAt(x, z, maxY);
  if (cf !== null && cf > g) g = cf;
  return g;
}

// The rebuilt frozen stair on the east face of the Ice mountain: a landing
// across the cave mouth and a long stair down to the courtyard, both walkable.
function iceSurfaceAt(x, z, maxY) {
  let best = null;
  const considerWorld = (wy) => {
    if (wy <= maxY && (best === null || wy > best)) best = wy;
  };
  if (iceStairInfo) {
    const info = iceStairInfo;
    const lx = x - info.x, lz = z - info.z;
    const consider = (localY) => considerWorld(info.baseY + localY);
    if (lx >= 12 && lx <= 28.2 && lz >= -12.4 && lz <= 0.4) consider(40);
    if (lx > 28 && lx <= 96 && Math.abs(lz + 6) <= 6.4) {
      consider(0.15 + ((96 - lx) / 68) * 39.85);
    }
    // frozen lake: flush with the snow shelf and walkable as ice
    const ex = (lx - 155) / 60, ez = (lz + 92) / 48;
    if (ex * ex + ez * ez <= 1) consider(0.14);
    // Planked jetty: top at localY .515, with visible piles beneath. It takes
    // precedence over the lake sheet so the visitor walks ON the boards.
    if (lx >= 92.2 && lx <= 157.2 && Math.abs(lz + 60) <= 3.0) consider(0.515);
  }
  // Authored Phase 2 bridges: two shallow ramps meeting at the crown. The deck
  // is walkable across its full clear width; raised side rails are colliders.
  for (const b of PHASE2_BRIDGES) {
    const dx = x - b.x, dz = z - b.z;
    const c = Math.cos(b.rot), s = Math.sin(b.rot);
    const lx = c * dx - s * dz, lz = s * dx + c * dz;
    if (Math.abs(lx) <= b.halfLen && Math.abs(lz) <= b.halfWidth) {
      const prof = b.heightAt(lx);
      if (prof !== null && prof !== undefined) considerWorld(b.baseY + prof);
    }
  }
  return best;
}

// Push the player out of solid circles, oriented boxes and curtain-wall rings.
// Called after each horizontal move, so the surviving velocity slides along walls.
function resolveHorizontal(pos, feetY) {
  for (let iter = 0; iter < 3; iter++) {
    for (const c of ringColliders) {
      if (feetY + PLAYER_HEIGHT <= c.yMin || feetY >= c.yMax) continue;
      const dx = pos.x - c.x, dz = pos.z - c.z;
      const d = Math.hypot(dx, dz) || 1e-5;
      if (Math.abs(d - c.r) < c.thick * 0.5 + PLAYER_RADIUS) {
        const ang = Math.atan2(dz, dx);
        const diff = Math.atan2(Math.sin(ang - c.gateAngle), Math.cos(ang - c.gateAngle));
        if (Math.abs(diff) > c.gateHalf) {
          const target = d >= c.r ? c.r + c.thick * 0.5 + PLAYER_RADIUS : c.r - c.thick * 0.5 - PLAYER_RADIUS;
          pos.x = c.x + (dx / d) * target;
          pos.z = c.z + (dz / d) * target;
        }
      }
    }
    for (const c of colliders) {
      if (feetY + PLAYER_HEIGHT <= c.yMin || feetY >= c.yMax) continue;
      if (c.treehouseFlare) {
        if (treehouseSurfaceAt(pos.x, pos.z, feetY + 1.2) !== null) continue;
        // Allow only the short apron immediately outside the modelled stair
        // foot; the rest of the root-flare ring stays solid at ground level.
        if (treehouseInfo) {
          const ti = treehouseInfo, tc = Math.cos(ti.yaw), ts = Math.sin(ti.yaw);
          const tdx = pos.x - ti.x, tdz = pos.z - ti.z;
          const tlx = (tc * tdx - ts * tdz) / ti.scale, tlz = (ts * tdx + tc * tdz) / ti.scale;
          // The apron extends outward along the stair's approach axis so a
          // visitor arriving from the path can walk straight onto Stair A.
          if (Math.abs(tlz - 7.30) < 1.45 && tlx > 3.2) continue;
        }
      }
      if (c.type === 'circle') {
        const dx = pos.x - c.x, dz = pos.z - c.z;
        let d = Math.hypot(dx, dz);
        const min = c.r + PLAYER_RADIUS;
        if (d < min) {
          if (d < 1e-4) { d = 1; pos.x = c.x + min; pos.z = c.z; continue; }
          pos.x = c.x + (dx / d) * min;
          pos.z = c.z + (dz / d) * min;
        }
      } else {
        const cs = Math.cos(c.rot), sn = Math.sin(c.rot);
        const dx = pos.x - c.x, dz = pos.z - c.z;
        const lx = cs * dx - sn * dz;
        const lz = sn * dx + cs * dz;
        const qx = Math.max(-c.hx, Math.min(c.hx, lx));
        const qz = Math.max(-c.hz, Math.min(c.hz, lz));
        const ex = lx - qx, ez = lz - qz;
        const d2 = ex * ex + ez * ez;
        if (d2 < PLAYER_RADIUS * PLAYER_RADIUS) {
          let px, pz;
          if (d2 > 1e-8) {
            const d = Math.sqrt(d2);
            const push = PLAYER_RADIUS - d;
            px = (ex / d) * push;
            pz = (ez / d) * push;
          } else {
            const penX = c.hx + PLAYER_RADIUS - Math.abs(lx);
            const penZ = c.hz + PLAYER_RADIUS - Math.abs(lz);
            if (penX < penZ) { px = (lx >= 0 ? 1 : -1) * penX; pz = 0; }
            else { px = 0; pz = (lz >= 0 ? 1 : -1) * penZ; }
          }
          pos.x += cs * px + sn * pz;
          pos.z += -sn * px + cs * pz;
        }
      }
    }
  }
}

// ===========================================================================
// ENVIRONMENT REGISTRY, TRANSFORM MATH AND SUPPORT-AWARE PLACEMENT
// ===========================================================================
// Every environmental object is registered with its actual world bounds, an
// explicit physical class, its support mode/contact samples and any collider it
// owns. Scatterers ask this registry for clearance before placing anything.
const ENV = {
  records: [],
  byId: new Map(),
  exclusions: [],       // reserved non-object zones: hero sightlines, firepit yard...
  surfaces: [],         // asset-local support surfaces (counters, log tops)
  walkables: [],        // walkable ramps/platforms (treehouse, ice stair, jetty)
  nextId: 1,
  stats: { placed: 0, rejected: 0, overlapsRejected: 0, pathRejected: 0, slopeRejected: 0 },
};
const PHYSICS = new Set(['static-solid', 'walkable-surface', 'decorative-non-solid', 'interactive', 'dynamic']);

function percentile(sorted, p) {
  if (!sorted.length) return 0;
  const i = Math.max(0, Math.min(sorted.length - 1, p * (sorted.length - 1)));
  const lo = Math.floor(i), hi = Math.ceil(i);
  return sorted[lo] + (sorted[hi] - sorted[lo]) * (i - lo);
}

function computeWorldBounds(root) {
  root.updateWorldMatrix(true, true);
  return new THREE.Box3().setFromObject(root);
}

const assetInfoCache = new Map();
function getAssetInfo(key) {
  if (assetInfoCache.has(key)) return assetInfoCache.get(key);
  const src = MODELS[key];
  if (!src) return null;
  src.updateWorldMatrix(true, true);
  const box = new THREE.Box3().setFromObject(src);
  const size = box.getSize(new THREE.Vector3());
  const center = box.getCenter(new THREE.Vector3());
  let meshes = 0, tris = 0, verts = 0;
  src.traverse((o) => {
    if (!o.isMesh || !o.geometry) return;
    meshes++;
    const g = o.geometry;
    tris += (g.index ? g.index.count : g.attributes.position.count) / 3;
    verts += g.attributes.position?.count || 0;
  });
  const info = {
    key, min: box.min.clone(), max: box.max.clone(), size, center,
    minY: box.min.y, maxY: box.max.y,
    cx: (box.min.x + box.max.x) * 0.5, cz: (box.min.z + box.max.z) * 0.5,
    hx: (box.max.x - box.min.x) * 0.5, hz: (box.max.z - box.min.z) * 0.5,
    meshes, tris: Math.round(tris), verts,
  };
  assetInfoCache.set(key, info);
  return info;
}

function yRotate(lx, lz, rot) {
  const c = Math.cos(rot), s = Math.sin(rot);
  return [lx * c + lz * s, -lx * s + lz * c];
}

function footprintFromLocal(x, z, rot, info, shape, scale = 1, centerOverride = null, radiusFactor = 1) {
  if (shape === 'circle') {
    const lcx = centerOverride ? centerOverride[0] : info.cx;
    const lcz = centerOverride ? centerOverride[1] : info.cz;
    const [wx, wz] = yRotate(lcx * scale, lcz * scale, rot);
    const r = centerOverride && centerOverride[2] !== undefined
      ? centerOverride[2] * scale
      : Math.max(info.hx, info.hz) * scale * radiusFactor;
    return { shape: 'circle', x: x + wx, z: z + wz, r, yMin: -1e9, yMax: 1e9 };
  }
  const lcx = centerOverride ? centerOverride[0] : info.cx;
  const lcz = centerOverride ? centerOverride[1] : info.cz;
  const [wx, wz] = yRotate(lcx * scale, lcz * scale, rot);
  return {
    shape: 'obb', x: x + wx, z: z + wz,
    hx: info.hx * scale * radiusFactor, hz: info.hz * scale * radiusFactor,
    rot, yMin: -1e9, yMax: 1e9,
  };
}

// Dense terrain sampling over the actual footprint. Circles use concentric
// rings (79 points), rectangles use an 11×11 grid (121 points). This is not a
// nine-point "is it touching?" approximation: it returns min/max/median/p90
// and the worst gap/penetration.
function footprintLocalSamples(info, shape, nx = 11, rings = 6) {
  const pts = [];
  if (shape === 'circle') {
    pts.push([info.cx, info.cz]);
    for (let r = 1; r <= rings; r++) {
      const t = r / rings;
      const n = Math.max(10, r * 6);
      for (let k = 0; k < n; k++) {
        const a = (k / n) * Math.PI * 2 + (r % 2) * (Math.PI / n);
        pts.push([info.cx + Math.cos(a) * info.hx * t, info.cz + Math.sin(a) * info.hz * t]);
      }
    }
  } else {
    for (let iz = 0; iz < nx; iz++) for (let ix = 0; ix < nx; ix++) {
      pts.push([
        info.min.x + (info.max.x - info.min.x) * (ix / (nx - 1)),
        info.min.z + (info.max.z - info.min.z) * (iz / (nx - 1)),
      ]);
    }
  }
  return pts;
}

function sampleTerrainFootprint(x, z, rot, info, shape, scale = 1, sampler = terrainHeight) {
  const local = footprintLocalSamples(info, shape);
  const values = new Array(local.length);
  for (let i = 0; i < local.length; i++) {
    const [dx, dz] = yRotate(local[i][0] * scale, local[i][1] * scale, rot);
    values[i] = sampler(x + dx, z + dz);
  }
  const sorted = values.slice().sort((a, b) => a - b);
  return {
    count: values.length, values, sorted,
    min: sorted[0], max: sorted[sorted.length - 1],
    median: percentile(sorted, 0.5), p25: percentile(sorted, 0.25),
    p75: percentile(sorted, 0.75), p90: percentile(sorted, 0.9),
    mean: values.reduce((s, v) => s + v, 0) / values.length,
    relief: sorted[sorted.length - 1] - sorted[0],
    center: sampler(x, z),
  };
}

function footprintsOverlap(a, b, margin = 0) {
  if (!a || !b) return false;
  if (a.shape === 'circle' && b.shape === 'circle') {
    return Math.hypot(a.x - b.x, a.z - b.z) < a.r + b.r + margin;
  }
  if (a.shape === 'circle' || b.shape === 'circle') {
    const c = a.shape === 'circle' ? a : b;
    const o = a.shape === 'circle' ? b : a;
    const dx = c.x - o.x, dz = c.z - o.z;
    const cs = Math.cos(o.rot), sn = Math.sin(o.rot);
    const lx = cs * dx - sn * dz, lz = sn * dx + cs * dz;
    const qx = Math.max(-o.hx, Math.min(o.hx, lx));
    const qz = Math.max(-o.hz, Math.min(o.hz, lz));
    return Math.hypot(lx - qx, lz - qz) < c.r + margin;
  }
  // OBB vs OBB via separating axis theorem, inflated by margin on axes.
  const axes = [
    [Math.cos(a.rot), -Math.sin(a.rot)], [Math.sin(a.rot), Math.cos(a.rot)],
    [Math.cos(b.rot), -Math.sin(b.rot)], [Math.sin(b.rot), Math.cos(b.rot)],
  ];
  const dx = b.x - a.x, dz = b.z - a.z;
  for (const [ux, uz] of axes) {
    const ra = a.hx * Math.abs(ux * Math.cos(a.rot) - uz * Math.sin(a.rot))
      + a.hz * Math.abs(ux * Math.sin(a.rot) + uz * Math.cos(a.rot));
    const rb = b.hx * Math.abs(ux * Math.cos(b.rot) - uz * Math.sin(b.rot))
      + b.hz * Math.abs(ux * Math.sin(b.rot) + uz * Math.cos(b.rot));
    if (Math.abs(dx * ux + dz * uz) > ra + rb + margin) return false;
  }
  return true;
}

function boxFootprintFromBounds(box) {
  const c = box.getCenter(new THREE.Vector3());
  const s = box.getSize(new THREE.Vector3());
  return { shape: 'obb', x: c.x, z: c.z, hx: s.x * 0.5, hz: s.z * 0.5, rot: 0 };
}

function envRegister(record) {
  const root = record.root;
  if (!root) throw new Error('env record without root');
  if (!record.id) { record.id = `${record.zone || 'world'}:${record.kind || 'obj'}:${ENV.nextId++}`; }
  root.userData.envId = record.id;
  root.userData.zone = record.zone || 'world';
  root.userData.kind = record.kind || 'object';
  root.updateWorldMatrix(true, true);
  if (!record.bounds) record.bounds = computeWorldBounds(root);
  if (!record.footprint) record.footprint = boxFootprintFromBounds(record.bounds);
  record.footprint.yMin = record.colliderYMin ?? record.bounds.min.y;
  record.footprint.yMax = record.colliderYMax ?? record.bounds.max.y;
  if (!PHYSICS.has(record.physics)) throw new Error(`Invalid physical class on ${record.id}: ${record.physics}`);
  record.colliderIds = record.colliderIds || [];
  record.support = record.support || { type: 'terrain' };
  record.qa = record.qa || {};
  ENV.records.push(record);
  ENV.byId.set(record.id, record);
  ENV.stats.placed++;
  return record;
}

function envAttachCollider(record, shape, x, z, yMin, yMax, label) {
  let c;
  if (shape === 'circle') c = addCircleCollider(x, z, record.footprint.r, yMin, yMax, label);
  else c = addBoxCollider(x, z, record.footprint.hx, record.footprint.hz, record.footprint.rot, yMin, yMax, label);
  if (c) {
    record.colliderIds.push(c.id);
    c.envId = record.id;
  }
  return c;
}

// A spatial clearance query used by all deterministic scatterers.
function placementBlocked(fp, { margin = 0, ignore = null, zones = null, full = false } = {}) {
  for (const rec of ENV.records) {
    if (ignore && ignore.includes(rec.id)) continue;
    if (rec.noPlacementBlock) continue;
    if (rec.physics === 'decorative-non-solid' && !full) continue;
    if (zones && !zones.includes(rec.zone)) continue;
    if (footprintsOverlap(fp, rec.footprint, margin)) return rec;
  }
  return null;
}

function exclusionBlocked(fp, margin = 0) {
  for (const ex of ENV.exclusions) {
    const fp2 = ex.footprint;
    if (fp2 && footprintsOverlap(fp, fp2, margin)) return ex;
  }
  return null;
}

function clearPlacement(fp, { margin = 0, path = true, ignore = null, full = false, extraCheck = null } = {}) {
  if (path && nearTrail(fp.x, fp.z, fp.shape === 'circle' ? fp.r : Math.min(fp.hx, fp.hz))) {
    ENV.stats.rejected++; ENV.stats.pathRejected++;
    return { ok: false, reason: 'trail' };
  }
  const ex = exclusionBlocked(fp, margin);
  if (ex) { ENV.stats.rejected++; ENV.stats.overlapsRejected++; return { ok: false, reason: `exclusion:${ex.label || ex.id}`, other: ex }; }
  const rec = placementBlocked(fp, { margin, ignore, full });
  if (rec) { ENV.stats.rejected++; ENV.stats.overlapsRejected++; return { ok: false, reason: `record:${rec.id}`, other: rec }; }
  if (extraCheck) { const c = extraCheck(fp); if (c) { ENV.stats.rejected++; return { ok: false, reason: c }; } }
  return { ok: true };
}

function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Support-surface registry for asset-local countertops, shelves and platforms.
function addAssetSurface(record, name, localY, minX, maxX, minZ, maxZ) {
  const s = { assetId: record.id, name, localY, minX, maxX, minZ, maxZ, record };
  record.surfaces = record.surfaces || {};
  record.surfaces[name] = s;
  ENV.surfaces.push(s);
  return s;
}

function surfaceWorldPoint(record, surface, localX, localZ) {
  const root = record.root;
  const sc = root.scale.x;
  const [wx, wz] = yRotate(localX * sc, localZ * sc, root.rotation.y);
  return {
    x: root.position.x + wx,
    z: root.position.z + wz,
    y: root.position.y + surface.localY * sc,
    rot: root.rotation.y,
    scale: sc,
  };
}

function registerWalkableSurface(id, family, ownerId, a, b, halfWidth, kind, yStart, yEnd) {
  ENV.walkables.push({
    type: 'walkable-surface', id, family, ownerId, a: [a[0], a[1]], b: [b[0], b[1]],
    halfWidth, kind, yStart, yEnd,
  });
}

// Per-asset placement profile. `mode` decides the support plane from the dense
// footprint samples; `embed` is allowed ground penetration in local units;
// `collider` declares the physical footprint that must exist for solid props.
// Counter heights were measured from the actual GLB vertex levels, not guessed.
const STALL_COUNTER = { name: 'counter', y: 0.3655, minX: -0.30, maxX: 0.30, minZ: -0.46, maxZ: 0.46 };
const GLB_PROFILES = {
  gnarled: { shape: 'circle', mode: 'natural', supportPercentile: 0.25, anchor: 'pivot', embed: 0.16, contactKind: 'root', maxGapFactor: 0.24, physics: 'static-solid', collider: { type: 'circle', radius: 0.68 }, fpFactor: 0.95 },
  rocksBig: { shape: 'circle', mode: 'natural', embed: 0.28, contactKind: 'base', maxGapFactor: 0.10, physics: 'static-solid', collider: { type: 'circle', factor: 0.94 }, fpFactor: 0.94 },
  rockLarge: { shape: 'circle', mode: 'natural', embed: 0.14, contactKind: 'base', maxGapFactor: 0.10, physics: 'static-solid', collider: { type: 'circle', factor: 0.94 }, fpFactor: 0.94 },
  logLarge: { shape: 'obb', mode: 'natural', embed: 0.07, contactKind: 'base', maxGapFactor: 0.06, physics: 'static-solid', collider: { type: 'obb', factor: 0.95 }, surfaces: [{ name: 'top', y: 0.367, minX: -0.42, maxX: 0.42, minZ: -0.25, maxZ: 0.27 }] },
  logStack: { shape: 'obb', mode: 'natural', embed: 0.06, contactKind: 'base', maxGapFactor: 0.06, physics: 'static-solid', collider: { type: 'obb', factor: 0.95 }, surfaces: [{ name: 'top', y: 0.296, minX: -0.16, maxX: 0.16, minZ: -0.29, maxZ: 0.29 }] },
  campfire: { shape: 'circle', mode: 'center', embed: 0.0, contactKind: 'base', physics: 'decorative-non-solid', collider: 'none' },
  pancakes: { shape: 'circle', mode: 'center', embed: 0.03, contactKind: 'base', physics: 'decorative-non-solid', collider: 'none' },
  mug: { shape: 'circle', mode: 'center', embed: 0.03, contactKind: 'base', physics: 'decorative-non-solid', collider: 'none' },
  flowerRed: { shape: 'circle', mode: 'center', embed: 0.04, contactKind: 'base', physics: 'decorative-non-solid', collider: 'none' },
  flowerYel: { shape: 'circle', mode: 'center', embed: 0.04, contactKind: 'base', physics: 'decorative-non-solid', collider: 'none' },
  mushRed: { shape: 'circle', mode: 'center', embed: 0.085, contactKind: 'base', physics: 'decorative-non-solid', collider: 'none' },
  stall: { shape: 'obb', mode: 'rigid', embed: 0.012, contactKind: 'base', maxGapFactor: 0.02, physics: 'static-solid', collider: { type: 'obb', factor: 0.96 }, surfaces: [STALL_COUNTER] },
  stallRed: { shape: 'obb', mode: 'rigid', embed: 0.012, contactKind: 'base', maxGapFactor: 0.02, physics: 'static-solid', collider: { type: 'obb', factor: 0.94 }, surfaces: [STALL_COUNTER] },
  stallGreen: { shape: 'obb', mode: 'rigid', embed: 0.012, contactKind: 'base', maxGapFactor: 0.02, physics: 'static-solid', collider: { type: 'obb', factor: 0.94 }, surfaces: [STALL_COUNTER] },
  cart: { shape: 'obb', mode: 'rigid', embed: 0.025, contactKind: 'base', maxGapFactor: 0.03, physics: 'static-solid', collider: { type: 'obb', factor: 0.9 } },
  cartHigh: { shape: 'obb', mode: 'rigid', embed: 0.025, contactKind: 'base', maxGapFactor: 0.03, physics: 'static-solid', collider: { type: 'obb', factor: 0.9 } },
  barrel: { shape: 'circle', mode: 'rigid', embed: 0.03, contactKind: 'base', maxGapFactor: 0.03, physics: 'static-solid', collider: { type: 'circle', factor: 0.94 } },
  lantern: { shape: 'circle', mode: 'center', embed: 0.1, contactKind: 'base', maxGapFactor: 0.05, physics: 'static-solid', collider: { type: 'circle', radius: 0.18 } },
  hollyBench: { shape: 'obb', mode: 'rigid', embed: 0.015, contactKind: 'base', maxGapFactor: 0.02, physics: 'static-solid', collider: { type: 'obb', factor: 0.9 } },
  snowPile: { shape: 'circle', mode: 'natural', embed: 0.22, contactKind: 'base', physics: 'decorative-non-solid', collider: 'none' },
  snowman: { shape: 'circle', mode: 'natural', embed: 0.08, contactKind: 'base', maxGapFactor: 0.05, physics: 'static-solid', collider: { type: 'circle', radius: 0.45 } },
  lanternHang: { shape: 'circle', mode: 'hanging', physics: 'decorative-non-solid', collider: 'none' },
  flag: { shape: 'circle', mode: 'center', embed: 0.08, contactKind: 'base', maxGapFactor: 0.08, physics: 'static-solid', collider: { type: 'circle', radius: 0.12 } },
  canoe: { shape: 'obb', mode: 'surface', physics: 'static-solid', collider: { type: 'obb', factor: 0.82, liftMin: 0.0 } },
  caneRed: { shape: 'circle', mode: 'center', embed: 0.04, contactKind: 'base', maxGapFactor: 0.05, physics: 'static-solid', collider: { type: 'circle', radius: 0.18 } },
  caneGreen: { shape: 'circle', mode: 'center', embed: 0.04, contactKind: 'base', maxGapFactor: 0.05, physics: 'static-solid', collider: { type: 'circle', radius: 0.18 } },
  gingerMan: { shape: 'circle', mode: 'center', embed: 0.035, contactKind: 'base', physics: 'decorative-non-solid', collider: 'none' },
  gingerWoman: { shape: 'circle', mode: 'center', embed: 0.035, contactKind: 'base', physics: 'decorative-non-solid', collider: 'none' },
  cake: { shape: 'circle', mode: 'center', embed: 0, physics: 'decorative-non-solid', collider: 'none' },
  cupcake: { shape: 'circle', mode: 'center', embed: 0, physics: 'decorative-non-solid', collider: 'none' },
  candyBar: { shape: 'circle', mode: 'center', embed: 0, physics: 'decorative-non-solid', collider: 'none' },
  iceCream: { shape: 'circle', mode: 'center', embed: 0, physics: 'decorative-non-solid', collider: 'none' },
  cookie: { shape: 'circle', mode: 'center', embed: 0, physics: 'decorative-non-solid', collider: 'none' },
  pie: { shape: 'circle', mode: 'center', embed: 0, physics: 'decorative-non-solid', collider: 'none' },
  apple: { shape: 'circle', mode: 'center', embed: 0, physics: 'decorative-non-solid', collider: 'none' },
};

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

// A hand-built plaster-and-timber cottage, reused across the hill hamlet and
// the Candy town. Each one gets a little variation: wall/roof colour, a stone
// footing, dark timber framing, lit windows, a chimney and a flower box.
function cottage(x, z, ry, w = 7, d = 6, h = 4.2, roofMat) {
  // Foundations are levelled off the DENSE footprint relief, not a 9-point
  // minimum: the downhill side gets a taller stone footing, the uphill side
  // meets grade at the door, and the wall base never sinks into the slope.
  const fpInfo = {
    min: { x: -w * 0.525, z: -d * 0.525 }, max: { x: w * 0.525, z: d * 0.525 },
    cx: 0, cz: 0, hx: w * 0.525, hz: d * 0.525,
  };
  const tStats = sampleTerrainFootprint(x, z, ry, fpInfo, 'rect', 1);
  const supportY = tStats.max;
  const originY = supportY - 0.52;
  const footTopLocal = 0.55;
  const footBottomLocal = Math.min(-3.5, tStats.min - 0.35 - originY);
  const footHeight = footTopLocal - footBottomLocal;
  const g = new THREE.Group();
  g.position.set(x, originY, z);
  g.rotation.y = ry;
  const wallCols = [0xf2e4c8, 0xf5d7a6, 0xecd4bf, 0xe8e1c5, 0xf3ddbd, 0xe6d6c8];
  const roofCols = [0x4f7a4a, 0x5e8a52, 0x7c5c3f, 0x5b7450, 0x486d47, 0x8a5a44];
  const wallMat = toon(wallCols[Math.floor(rnd() * wallCols.length)]);
  const rMat = roofMat || toon(roofCols[Math.floor(rnd() * roofCols.length)]);
  const timber = toon(C.timber);
  const stone = toon(0x8a8172);
  const add = (m, inked = false) => { m.castShadow = true; m.receiveShadow = true; if (inked) ink(m, 0.035); g.add(m); return m; };
  const box = (mat, px, py, pz, sx, sy, sz, inked = false) => {
    const m = new THREE.Mesh(G.box, mat);
    m.position.set(px, py, pz);
    m.scale.set(sx, sy, sz);
    return add(m, inked);
  };

  // Stone footing: top tucks just under the plaster wall base; its depth is
  // calculated from the deepest terrain sample so even a 4 m slope cannot
  // leave the downhill edge hovering.
  box(stone, 0, (footTopLocal + footBottomLocal) * 0.5, 0, w * 1.05, footHeight, d * 1.05);
  const floor = 0.55;
  const body = box(wallMat, 0, floor + h * 0.5, 0, w, h, d, true);
  body.castShadow = true;

  const roof = new THREE.Group();
  roof.position.y = floor + h;
  const slope = new THREE.Mesh(G.box, rMat);
  slope.scale.set(w * 1.16, 0.42, d * 0.78);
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

  // Dark timber framing: corner posts, sill beam and gable rail on the front.
  const fz = -d * 0.5 - 0.03;
  for (const sx of [-1, 1]) {
    box(timber, sx * w * 0.44, floor + h * 0.5, fz, 0.24, h, 0.14);
    box(timber, sx * w * 0.44, floor + h * 0.5, -fz, 0.24, h, 0.14);
  }
  box(timber, 0, floor + h - 0.12, fz, w * 0.92, 0.24, 0.14);
  box(timber, 0, floor + 0.12, fz, w * 0.92, 0.24, 0.14);
  box(timber, 0, floor + h * 0.52, fz, w * 0.92, 0.14, 0.1);
  // A pair of diagonal braces across the plaster.
  for (const sx of [-1, 1]) {
    const br = new THREE.Mesh(G.box, timber);
    br.position.set(sx * w * 0.28, floor + h * 0.32, fz + 0.01);
    br.scale.set(w * 0.16, 0.13, 0.09);
    br.rotation.z = sx * 0.66;
    add(br);
  }
  // Side-wall timber framing: posts, sill, tie beam and a brace, so cottages
  // still read as hand-built when approached from the meadow (not just from
  // their front elevation).
  for (const sx of [-1, 1]) {
    const sf = sx * (w * 0.5 + 0.035);
    for (const sz of [-1, 1]) {
      box(timber, sf, floor + h * 0.5, sz * d * 0.43, 0.15, h, 0.25);
    }
    box(timber, sf, floor + h - 0.12, 0, 0.15, 0.24, d * 0.86);
    box(timber, sf, floor + 0.12, 0, 0.15, 0.24, d * 0.86);
    box(timber, sf, floor + h * 0.52, 0, 0.11, 0.14, d * 0.86);
    for (const sz of [-1, 1]) {
      const br = new THREE.Mesh(G.box, timber);
      br.position.set(sf, floor + h * 0.31, sz * d * 0.24);
      br.scale.set(0.09, 0.13, d * 0.17);
      br.rotation.x = sz * 0.62;
      add(br);
    }
  }

  // A little chimney with a cap.
  box(stone, w * 0.27, floor + h + 1.8, d * 0.13, 0.62, 2.8, 0.62);
  box(toon(0x6e6658), w * 0.27, floor + h + 3.25, d * 0.13, 0.82, 0.22, 0.82);

  // Lit windows, each in a chunky timber frame.
  const addWindow = (px, py, pz, sx, sy, side) => {
    const fr = new THREE.Mesh(G.box, timber);
    fr.position.set(px, py, pz);
    fr.scale.set(side ? 0.2 : sx * 1.35, sy * 1.35, side ? sx * 1.35 : 0.2);
    add(fr);
    const pane = new THREE.Mesh(G.box, glowMat(C.window, 0xffb55a, 1.7));
    pane.position.set(px + (side ? Math.sign(px) * 0.08 : 0), py, pz + (side ? 0 : -0.09));
    pane.scale.set(side ? 0.16 : sx, sy, side ? sx : 0.16);
    add(pane);
    // Timber mullions break the glowing pane into four lights.
    const vb = new THREE.Mesh(G.box, timber);
    const hb = new THREE.Mesh(G.box, timber);
    if (side) {
      const ox = px + Math.sign(px) * 0.17;
      vb.position.set(ox, py, pz); vb.scale.set(0.07, sy * 1.12, 0.085); add(vb);
      hb.position.set(ox, py, pz); hb.scale.set(0.07, 0.085, sx * 1.12); add(hb);
    } else {
      vb.position.set(px, py, pz - 0.18); vb.scale.set(0.085, sy * 1.12, 0.07); add(vb);
      hb.position.set(px, py, pz - 0.18); hb.scale.set(sx * 1.12, 0.085, 0.07); add(hb);
    }
  };
  addWindow(-w * 0.22, floor + h * 0.6, -d * 0.5 - 0.08, w * 0.21, h * 0.28, false);
  addWindow(w * 0.5 + 0.02, floor + h * 0.6, d * 0.08, w * 0.17, h * 0.26, true);
  addWindow(-w * 0.5 - 0.02, floor + h * 0.6, -d * 0.1, w * 0.17, h * 0.26, true);

  // Door with a timber surround and a brass knob.
  box(timber, w * 0.24, floor + h * 0.3, -d * 0.5 - 0.08, w * 0.21, h * 0.62, 0.2);
  box(toon(C.door), w * 0.24, floor + h * 0.3, -d * 0.5 - 0.14, w * 0.16, h * 0.54, 0.2);
  const knob = new THREE.Mesh(G.sphere, toon(0xf1c15a));
  knob.position.set(w * 0.24 + w * 0.05, floor + h * 0.3, -d * 0.5 - 0.27);
  knob.scale.setScalar(0.13);
  add(knob);

  // Flower box under the front window.
  box(timber, -w * 0.22, floor + h * 0.6 - h * 0.24, -d * 0.5 - 0.24, w * 0.26, 0.26, 0.34);
  const bloomMats = [toon(0xffd35c), toon(0xf28c9c), toon(0xfff2d4)];
  for (let k = 0; k < 5; k++) {
    const f = new THREE.Mesh(G.sphere, bloomMats[k % 3]);
    f.position.set(-w * 0.22 + (k - 2) * w * 0.05, floor + h * 0.6 - h * 0.24 + 0.22, -d * 0.5 - 0.3);
    f.scale.setScalar(0.16);
    add(f);
  }

  scene.add(g);
  g.userData.cottage = { x, z, ry, w, d, h, originY, supportY };
  const bodyFootprint = {
    shape: 'obb', x, z, hx: w * 0.5 + 0.25, hz: d * 0.5 + 0.25, rot: ry,
  };
  const rec = envRegister({
    kind: 'cottage', zone: zoneAt(x, z), root: g, physics: 'static-solid',
    footprint: bodyFootprint, bounds: computeWorldBounds(g),
    support: {
      type: 'terrain', mode: 'foundation', supportY,
      terrainMin: +tStats.min.toFixed(3), terrainMax: +tStats.max.toFixed(3),
      terrainMedian: +tStats.median.toFixed(3), relief: +tStats.relief.toFixed(3),
      sampleCount: tStats.count,
    },
    placement: { x, z, ry, w, d, h, originY },
  });
  rec.qa.foundation = {
    wallBaseY: originY + footTopLocal, footingTopY: originY + footTopLocal, footingBottomY: originY + footBottomLocal,
    terrainMin: tStats.min, terrainMax: tStats.max, terrainMedian: tStats.median,
    relief: tStats.relief, terrainSamples: tStats.count,
  };
  const c = addBoxCollider(x, z, w * 0.5 + 0.25, d * 0.5 + 0.25, ry, originY - 1.5, rec.bounds.max.y + 0.2, 'cottage');
  if (c) { c.envId = rec.id; rec.colliderIds.push(c.id); }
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
// A genuinely leaning, tapering tower: rings follow a parabolic bend so the
// shaft is one continuous curved surface instead of a staircase of drums.
function bentTowerGeometry(height, baseR, bendX, leanZ = 0) {
  const rings = 46, radial = 28;
  const pos = [], uv = [], idx = [];
  for (let i = 0; i <= rings; i++) {
    const t = i / rings;
    const cx = bendX * t * t;
    const cz = leanZ * t * t;
    // Subtle bell-cast flare at the foot, then a smooth taper to the crown.
    const flare = 1 + 0.12 * Math.pow(1 - t, 5);
    const rad = baseR * (1 - 0.34 * t) * flare;
    for (let j = 0; j <= radial; j++) {
      const a = (j / radial) * Math.PI * 2;
      pos.push(cx + Math.cos(a) * rad, t * height, cz + Math.sin(a) * rad);
      uv.push(j / radial, t);
    }
  }
  for (let i = 0; i < rings; i++) {
    for (let j = 0; j < radial; j++) {
      const a = i * (radial + 1) + j;
      const b = a + radial + 1;
      idx.push(a, b, a + 1, b, b + 1, a + 1);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}

// Cotton-candy crowns: a lumpy, softly billowing sphere so the grove reads as
// spun sugar rather than six identical smooth balls.
function fluffGeometry(seed = 0, radial = 24, rings = 16) {
  const g = new THREE.SphereGeometry(1, radial, rings);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const ang = Math.atan2(z, x);
    const lat = Math.asin(Math.max(-1, Math.min(1, y)));
    const lobe = 1 + 0.11 * Math.sin(ang * 4 + seed * 1.3 + lat * 2.0)
      + 0.08 * Math.sin(lat * 5 + seed * 2.1)
      + 0.055 * Math.sin(ang * 7 - lat * 4 + seed);
    p.setX(i, x * lobe);
    p.setY(i, y * lobe * 0.94);
    p.setZ(i, z * lobe);
  }
  g.computeVertexNormals();
  return g;
}

function buildCandyLegacy() {
  const c = WORLD.candy;
  const baseY = terrainHeight(c.x, c.z);
  const g = new THREE.Group();
  g.position.set(c.x, baseY, c.z);
  scene.add(g);
  addRingCollider(c.x, c.z, 92, 3.4, baseY - 20, baseY + 45, Math.PI, 0.115, 'candy wall');
  addCircleCollider(c.x, c.z, 31, baseY - 12, baseY + 100, 'candy castle');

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
  const fluffs = [fluffGeometry(1.2), fluffGeometry(3.8), fluffGeometry(6.1), fluffGeometry(9.4)];

  const mk = (geo, mat, x, y, z, sx, sy, sz, ry = 0, rx = 0, rz = 0) => {
    const m = new THREE.Mesh(geo, mat);
    // seat every piece on the ground beneath it (zero on the flat shelf; the
    // outer lollipop avenue, cotton-candy grove, hamlets and Rock Candy peaks
    // follow the surrounding natural terrain instead of hovering at baseY)
    const footR = Math.max(0.35, Math.min(12, 0.45 * Math.max(sx, sz)));
    m.position.set(x, y + groundUnder(c.x + x, c.z + z, footR) - baseY, z);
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
  // One smooth tapered, candy-striped shaft instead of 20 stacked grey drums.
  const stripeCv = document.createElement('canvas');
  stripeCv.width = 128;
  stripeCv.height = 512;
  const sctx = stripeCv.getContext('2d');
  const bandCols = ['#e46f91', '#f8e7c8', '#d9557a', '#fff6e6', '#ef7f9e', '#f8e7c8'];
  const nBands = 16;
  for (let i = 0; i < nBands; i++) {
    const y0 = Math.floor((i / nBands) * 512);
    const y1 = Math.ceil(((i + 1) / nBands) * 512);
    sctx.fillStyle = bandCols[i % bandCols.length];
    sctx.fillRect(0, y0, 128, y1 - y0);
    // thin white icing line between the candy bands
    sctx.fillStyle = 'rgba(255,250,240,0.85)';
    sctx.fillRect(0, y0, 128, 3);
  }
  for (let i = 0; i < 90; i++) {
    sctx.fillStyle = i % 3 === 0 ? 'rgba(255,255,255,0.35)' : 'rgba(120,45,70,0.12)';
    sctx.fillRect((i * 47) % 128, (i * 83) % 512, 2, 5);
  }
  const shaftTex = new THREE.CanvasTexture(stripeCv);
  shaftTex.colorSpace = THREE.SRGBColorSpace;
  shaftTex.wrapS = shaftTex.wrapT = THREE.RepeatWrapping;
  shaftTex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const shaftMat = new THREE.MeshStandardMaterial({
    map: shaftTex,
    bumpMap: detailMaps('candy').bump,
    bumpScale: 0.14,
    roughness: 0.36,
    metalness: 0.0,
    envMapIntensity: 0.95,
  });
  const shaftGeo = new THREE.CylinderGeometry(7.4 / 11.0, 1, 1, 24);
  mk(shaftGeo, shaftMat, 0, 25 + towerH * 0.5, 0, 11, towerH, 11);
  // base collar and corbelled crown
  mk(G.cyl, rose, 0, 25.4, 0, 11.8, 2.4, 11.8);
  mk(G.cyl, cream, 0, 25 + towerH - 0.8, 0, 8.9, 2.4, 8.9);
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * Math.PI * 2;
    mk(G.sphere, icing, Math.cos(a) * 8.7, 25 + towerH - 2.2, Math.sin(a) * 8.7, 0.85, 1.5, 0.85);
  }
  mk(G.cone, rose, 0, 25 + towerH + 8.5, 0, 11.8, 19, 11.8);
  mk(G.sphere, orbMat, 0, 25 + towerH + 20.5, 0, 5.0, 5.0, 5.0);
  // Windows follow the taper of the shaft: the old fixed radius (9.4) left
  // the upper row floating several metres off the narrowing tower.
  for (let i = 0; i < 16; i++) {
    const a = i * 1.9;
    const wy = 32 + i * 4.4;
    const shaftT = Math.max(0, Math.min(1, (wy - 25) / towerH));
    const shaftR = 11.0 - shaftT * (11.0 - 7.4);
    // warm oval porthole lights seated on the tapered shaft (half-embedded so
    // they follow the surface instead of hovering off the narrowing tower)
    mk(G.sphere, winMat, Math.cos(a) * (shaftR - 0.55), wy, Math.sin(a) * (shaftR - 0.55), 1.45, 2.05, 1.45);
  }

  const bent = CANDY_BENT;
  for (const [dx, dz, h, r, bendX] of bent) {
    addCircleCollider(c.x + dx, c.z + dz, r + 1.2, baseY - 5, baseY + 24 + h, 'candy tower');
    // The six leaning towers share the central shaft's hand-painted candy
    // bands, but as one continuous curved surface from the plaza to the crown.
    // This replaces the 24 stacked drums whose ring seams read as a staircase.
    const totalH = 22 + h;
    const leanZ = Math.sin(dx * 13.7 + dz * 7.1) * 3.2;
    const towerMesh = mk(bentTowerGeometry(totalH, r, bendX, leanZ), shaftMat, dx, 0, dz, 1, 1, 1);
    towerMesh.castShadow = true;
    // Icing belts wrap the bend at three heights, with a rolled collar below.
    const beltGeo = new THREE.TorusGeometry(1, 0.045, 10, 48);
    for (const t of [0.30, 0.59, 0.86]) {
      const bx = dx + bendX * t * t;
      const bz = dz + leanZ * t * t;
      const br = r * (1 - 0.34 * t);
      mk(beltGeo, icing, bx, totalH * t, bz, br * 1.035, br * 1.035, br * 1.035, 0, Math.PI / 2, 0);
    }
    // Warm porthole windows ring each bent shaft; each is seated on the local
    // radius at its own height, so no pane floats away from the taper.
    for (let k = 0; k < 9; k++) {
      const t = 0.16 + k * 0.088;
      const a = k * 2.28 + dx * 0.17;
      const bx = dx + bendX * t * t;
      const bz = dz + leanZ * t * t;
      const br = r * (1 - 0.34 * t);
      mk(G.sphere, winMat, bx + Math.cos(a) * br * 0.965, totalH * t, bz + Math.sin(a) * br * 0.965, 1.25, 1.75, 1.25);
    }
    mk(G.cyl, cream, dx, 1.8, dz, r * 1.28, 3.6, r * 1.28);
    mk(G.cyl, rose, dx, 3.8, dz, r * 1.18, 1.1, r * 1.18);
    mk(G.sphere, icing, dx, 4.6, dz, r * 1.15, 0.55, r * 1.15);
    mk(G.cone, rose, dx + bendX, totalH + r * 1.5, dz + leanZ, r * 1.3, r * 3.0, r * 1.3);
    mk(G.sphere, orbMat, dx + bendX, totalH + r * 3.4, dz + leanZ, r * 0.62, r * 0.62, r * 0.62);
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
  const houseR = kind === 'wafer' ? w * 0.56 : kind === 'dome' ? w * 0.62 : 3.8;
  // keep houses out of the now ground-reaching leaning tower footprints
  if (bent.some(([dx, dz, h, r]) => Math.hypot(x - dx, z - dz) < r * 1.25 + houseR + 1.2)) continue;
  addCircleCollider(c.x + x, c.z + z, houseR + 0.3, baseY - 3, baseY + 16, 'candy house');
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
    if (bent.some(([dx, dz, h, r]) => Math.hypot(x - dx, z - dz) < r * 1.25 + 5)) continue;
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
addCircleCollider(c.x - 46, c.z + 34, 9.6, baseY - 2, baseY + 10, 'candy fountain');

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
      mk(fluffs[i % fluffs.length], floss, x + Math.cos(a) * d, rr(7, 12) * s, z + Math.sin(a) * d, rr(3.4, 5.0) * s, rr(2.8, 4.2) * s, rr(3.4, 5.0) * s, rr(0, 6.3));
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
    // behind the city from the south-east inspection camera, not in front of it
    const a = rr(3.5, 5.3);
    const r = rr(300, 400);
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    const h = rr(26, 62);
    mk(G.cone, [berry, pink, mint, rose][i % 4], x, h * 0.5, z, rr(12, 24), h, rr(12, 24));
  }
}

// ---------------------------------------------------------------------------
// Ice Kingdom — a frozen mountain hold
// ---------------------------------------------------------------------------
// An eroded, asymmetric crag: concentric horizontal rings around a unit cone
// with angular buttresses and vertical fluting. Used for the ice peaks, spires
// and gatehouse so they read as wind-carved ice instead of perfect cones.
function cragGeometry(seed = 0, radial = 24, heightSeg = 7, rough = 0.17) {
  const gg = new THREE.ConeGeometry(1, 1, radial, heightSeg);
  const p = gg.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const ang = Math.atan2(z, x);
    const hh = Math.max(0, Math.min(1, y + 0.5));
    const lobe = 1 + rough * (
      0.64 * Math.sin(ang * 3 + seed * 1.7) * (1 - 0.4 * hh)
      + 0.35 * Math.sin(ang * 5 - seed * 0.9 + hh * 2.0)
      + 0.22 * Math.sin(ang * 9 + seed * 2.4) * hh
    );
    const shoulder = 0.055 * Math.sin(ang * 6 + seed * 1.1) * Math.sin(hh * Math.PI);
    p.setX(i, x * lobe);
    p.setZ(i, z * lobe);
    p.setY(i, y + shoulder);
  }
  gg.computeVertexNormals();
  return gg;
}

// A broad-based, narrowed-cap glacial pier for the frozen stair. Unlike a
// plain cone this keeps a real top surface that can meet the slab soffit, and
// its radius wanders with angle and height so it reads as carved blue ice.
function buttressGeometry(seed = 0, tiltK = 0) {
  const gg = new THREE.CylinderGeometry(0.62, 1.05, 1, 14, 9);
  const p = gg.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const ang = Math.atan2(z, x), hh = Math.max(0, Math.min(1, y + 0.5));
    const lobe = 1 + 0.22 * Math.sin(ang * 3 + seed * 1.7 + hh * 4.6)
      + 0.13 * Math.sin(ang * 5 - seed * 0.9 - hh * 6.4)
      + 0.075 * Math.sin(ang * 9 + seed * 2.2 + hh * 9.0);
    p.setX(i, x * lobe);
    p.setZ(i, z * lobe);
    p.setY(i, y + 0.045 * Math.sin(ang * 2 + seed + hh * 2.1) * Math.sin(hh * Math.PI));
  }
  // Optional shear on the upper courses: the cap then follows the ramp slope
  // exactly instead of cutting horizontally up through the treads.
  if (tiltK) {
    for (let i = 0; i < p.count; i++) {
      const hh = Math.max(0, Math.min(1, p.getY(i) + 0.5));
      p.setY(i, p.getY(i) + tiltK * p.getX(i) * hh);
    }
  }
  gg.computeVertexNormals();
  return gg;
}

function buildIceLegacy() {
  const p = WORLD.ice;
  const baseY = terrainHeight(p.x, p.z);
  const g = new THREE.Group();
  g.position.set(p.x, baseY, p.z);
  scene.add(g);
  addRingCollider(p.x, p.z, 104, 3.8, baseY - 20, baseY + 55, 0, 0.044, 'ice wall');
  // Only the foot of the mountain blocks the player; above the stair foot the
  // frozen stair/landing carry the visitor up to the cave mouth.
  addCircleCollider(p.x - 14, p.z - 6, 38, baseY - 12, baseY + 8, 'ice mountain foot');
  iceStairInfo = { x: p.x, z: p.z, baseY };
  addBoxCollider(p.x + 11.6, p.z - 6, 0.9, 5.2, 0, baseY + 39, baseY + 42.4, 'ice cave threshold');

  const ice = toon(C.ice);
  const deep = toon(C.iceDeep);
  const white = toon(C.iceWhite);
  const snow = toon(C.snow);
  const cave = toon(C.cave);
  const eyeMat = glowMat(C.iceGlow, 0x66e8ff, 2.3);
  const warmMat = glowMat(C.warmGlow, 0xff9440, 2.1);
  const crags = [cragGeometry(1.3), cragGeometry(3.7), cragGeometry(5.9), cragGeometry(8.2)];
  const snowCrags = [cragGeometry(2.1, 24, 6, 0.24), cragGeometry(4.6, 24, 6, 0.24)];
  const lakeMat = new THREE.MeshStandardMaterial({
    color: 0x5f91b0,
    map: detailMaps('ice').map,
    bumpMap: detailMaps('ice').bump,
    bumpScale: 0.65,
    roughness: 0.72,
    metalness: 0.04,
    envMapIntensity: 0.28,
  });

  const mk = (geo, mat, x, y, z, sx, sy, sz, ry = 0, rx = 0, rz = 0) => {
    const m = new THREE.Mesh(geo, mat);
    // seat every piece on the ground beneath it (zero on the flat shelf; the
    // outer snow pines and approach lanterns follow the falling terrain)
    const footR = Math.max(0.35, Math.min(12, 0.45 * Math.max(sx, sz)));
    m.position.set(x, y + groundUnder(p.x + x, p.z + z, footR) - baseY, z);
    m.scale.set(sx, sy, sz);
    m.rotation.set(rx, ry, rz);
    m.castShadow = true;
    m.receiveShadow = true;
    ink(m, 0.028);
    g.add(m);
    return m;
  };

  // Frozen pond outside the east wall, clear of the gate and the stair. It is
  // flush with the snow shelf (the old disc was 3 m thick and sat right across
  // the gate, so visitors walked straight into it).
  const lakeX = 155, lakeZ = -92;
  mk(G.cyl, deep, lakeX, -0.9, lakeZ, 66, 2.0, 54);
  mk(G.cyl, lakeMat, lakeX, -0.02, lakeZ, 60, 0.32, 48);
  for (let i = 0; i < 20; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(8, 50);
    const sx = rr(2.2, 5.6), sy = rr(0.7, 2.0), sz = rr(1.8, 4.2);
    mk(snowCrags[i % 2], white, lakeX + Math.cos(a) * r, 0.02 + sy * 0.35, lakeZ + Math.sin(a) * r * 0.75, sx, sy, sz, rr(0, 6.3));
  }
  // jetty
  for (let i = 0; i < 12; i++) {
    mk(G.box, toon(C.timber), lakeX - 60 + i * 5.4, 0.24, lakeZ + 32, 5.6, 0.55, 6.0);
  }

  // the mountain castle: a hollow peak with a face
  const peakH = 96;
  mk(crags[0], ice, -14, peakH * 0.5, -6, 46, peakH, 46);
  mk(snowCrags[0], snow, -14, peakH - 23, -6, 31, 48, 31);
  mk(crags[1], ice, -14, peakH - 52, -6, 41, 43, 41);
  // face: eyes + mouth
  mk(G.sphere, eyeMat, 6.4, 62, -16, 4.0, 3.2, 2.2);
  mk(G.sphere, eyeMat, 6.4, 62, 4, 4.0, 3.2, 2.2);
  mk(G.cyl, cave, 11.2, 40, -6, 14, 5, 18, 0, 0, Math.PI / 2);
  for (let i = 0; i < 14; i++) {
    const z = -18 + i * 1.7;
    const h = rr(4, 9);
    mk(G.cone, white, 13.4, 53 - h * 0.5, z, 1.0, h, 1.0, 0, Math.PI, 0);
  }
  mk(G.box, warmMat, 6.0, 22, -22, 4.0, 5.0, 1.4);

  // The frozen stair: a proper long flight from the courtyard up the east
  // face to a landing in front of the cave mouth. (The old loop marched from
  // x=18 to x=83 while rising, floating away from the mountain into mid-air.)
  const stairSteps = 68;
  for (let i = 0; i < stairSteps; i++) {
    const xc = 96 - ((i + 0.5) / stairSteps) * 68;
    const topY = 0.15 + ((96 - xc) / 68) * 39.85;
    // shallow treads whose tops always coincide with the walkable ramp, so the
    // camera never ends up inside a 2 m step riser
    mk(G.box, i % 2 ? white : toon(0xdfeef9), xc, topY - 0.25, -6, 1.02, 0.5, 8.4);
  }
  // solid ice ramp beneath the treads (top kept just below the walking surface)
  mk(G.box, ice, 62, 19.28, -6, 78.4, 1.6, 8.4, 0, 0, Math.atan2(39.85, -68));
  // landing across the cave mouth
  mk(G.box, white, 20.1, 39.4, -6, 16.2, 1.2, 10.0);
  mk(G.box, toon(0xdfeef9), 20.1, 40.03, -6, 15.6, 0.08, 9.4);
  for (const [px, pz] of [[12.4, -10.6], [12.4, -1.4], [27.6, -10.6], [27.6, -1.4]]) {
    mk(G.box, ice, px, 40.8, pz, 0.55, 1.7, 0.55);
  }

  // spire ridge
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2 + 0.3;
    const r = rr(70, 130);
    const h = rr(40, 92);
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    const sr = rr(12, 22);
    // keep the east gate/courtyard and the frozen stair open; the old random
    // spires landed on the gate corridor and buried the approach.
    const front = Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) < 0.95;
    const stairCorridor = x > 4 && Math.abs(z + 6) < sr + 8;
    if (front || stairCorridor) continue;
    mk(crags[i % 3], ice, x, h * 0.5, z, sr, h, sr);
  mk(snowCrags[i % 2], snow, x, h - h * 0.2, z, rr(9, 16), h * 0.34, rr(9, 16));
  addCircleCollider(p.x + x, p.z + z, sr * 0.82, baseY - 5, baseY + 22 + h, 'ice spire');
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
      mk(crags[2], ice, x, 24, z, 5.0, 14, 5.0, a);
      mk(snowCrags[1], snow, x, 30, z, 3.6, 5.0, 3.6, a);
    }
  }

// gatehouse
const gateX = 112;
for (const [dz, h, r] of [[-16, 44, 5.0], [16, 44, 5.0], [-8, 28, 3.4], [8, 28, 3.4]]) {
  mk(crags[3], ice, gateX, h * 0.5, dz, r, h, r);
  mk(snowCrags[1], snow, gateX, h - 6, dz, r * 0.84, 14, r * 0.84);
  addCircleCollider(p.x + gateX, p.z + dz, r * 0.9, baseY - 2, baseY + h, 'ice gatehouse');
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
    // Flippers, eye whites, pupils and webbed feet give each bird a readable
    // silhouette instead of a pair of black snowballs.
    for (const side of [-1, 1]) {
      mk(G.sphere, black, x + side * 0.98 * s, 1.12 * s, z + 0.02 * s, 0.25 * s, 0.86 * s, 0.48 * s, 0, 0, side * -0.24);
      mk(G.sphere, belly, x + side * 0.3 * s, 2.62 * s, z + 0.55 * s, 0.2 * s, 0.23 * s, 0.14 * s);
      mk(G.sphere, black, x + side * 0.3 * s, 2.6 * s, z + 0.66 * s, 0.085 * s, 0.1 * s, 0.07 * s);
      mk(G.sphere, beak, x + side * 0.38 * s, 0.14 * s, z + 0.58 * s, 0.36 * s, 0.13 * s, 0.46 * s);
    }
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
  // keep the stair and gate approach clear
  if (x > 0 && Math.abs(z + 6) < 28) continue;
  mk(G.sphere, snow, x, 2.0 * s * 0.5, z, 2.6 * s * 0.5, 2.4 * s * 0.5, 2.4 * s * 0.5);
  mk(G.sphere, snow, x, 2.0 * s, z, 1.9 * s * 0.5, 1.7 * s * 0.5, 1.7 * s * 0.5);
  mk(G.sphere, snow, x, 2.9 * s, z, 1.3 * s * 0.5, 1.2 * s * 0.5, 1.3 * s * 0.5);
  mk(G.sphere, eyeMat, x - 0.5, 2.95 * s, z - 1.1, 0.26, 0.26, 0.26);
  mk(G.sphere, eyeMat, x + 0.5, 2.95 * s, z - 1.1, 0.26, 0.26, 0.26);
  addCircleCollider(p.x + x, p.z + z, 1.15 * s, baseY - 2, baseY + 3.2 * s, 'snow golem');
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
    if (x > 4 && Math.abs(z + 6) < 1.5 * s + 12) continue;
    mk(G.sphere, snow, x, 2.4 * s * 0.5, z, 3.0 * s * 0.5, 2.5 * s * 0.5, 2.8 * s * 0.5);
    mk(G.cyl, cave, x, 2.0 * s * 0.5, z - 2.6 * s * 0.5, 0.9 * s * 0.5, 1.1 * s * 0.5, 0.9 * s * 0.5, 0, Math.PI / 2);
    addCircleCollider(p.x + x, p.z + z, 1.45 * s, baseY - 2, baseY + 2.6 * s, 'igloo');
  }
}

  // snow pine forest
const pine = (x, z, s) => {
  if (insideIceLake(x, z)) return;
  const wy = terrainHeight(p.x + x, p.z + z);
  addCircleCollider(p.x + x, p.z + z, Math.max(0.5, 0.6 * s), wy - 2, wy + 11.5 * s, 'snow pine');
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
function buildLegacyHorizon() {
  // A layered, hazy skyline: low weathered peaks behind rounded rolling hills.
  // Far colours lean sage / lavender (cooler around the Ice Kingdom) and the
  // fog dissolves them into the peach horizon instead of leaving hard pink
  // triangles standing on the edge of the map.
  const geos = [0, 1, 2].map((k) => {
    const gg = new THREE.ConeGeometry(1, 1, 22, 7);
    const p = gg.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const ang = Math.atan2(p.getZ(i), p.getX(i));
      const yy = Math.max(0, Math.min(1, p.getY(i) + 0.5));
      // Eroded ridges: broad buttresses, narrow gullies and a couple of
      // subordinate shoulders so the skyline is not a row of clean triangles.
      const kr = 1 + 0.24 * Math.sin(ang * 3 + k * 2.1) * (1 - 0.4 * yy)
        + 0.14 * Math.sin(ang * 5 + k * 1.7)
        + 0.09 * Math.sin(ang * 9 + k * 0.9 + yy * 2.0) * yy;
      const ridge = 0.075 * Math.sin(ang * 7 + k * 1.1) * Math.sin(yy * Math.PI)
        + 0.035 * Math.sin(ang * 13 + k * 2.4) * Math.sin(yy * Math.PI * 2);
      p.setX(i, p.getX(i) * kr);
      p.setZ(i, p.getZ(i) * kr);
      p.setY(i, p.getY(i) + ridge);
    }
    gg.computeVertexNormals();
    return gg;
  });
  const palettes = {
    sage: { ridge: [0x737f8b, 0x7f8996, 0x8d909c], cap: [0xffece2, 0xffe6d8, 0xffdfd0] },
    warm: { ridge: [0x887d8e, 0x978896, 0xa2919b], cap: [0xffede2, 0xffe6d6, 0xffdecc] },
    cool: { ridge: [0x74829f, 0x8490ad, 0x939ab6], cap: [0xfff3e8, 0xf8ecdf, 0xffe8da] },
  };
  // Cool peaks sit behind the Ice Kingdom, rosy peaks behind Candy, sage
  // elsewhere. (Angles are world-space because the ring is centred on origin.)
  const paletteAt = (x, z) => {
    const a = Math.atan2(z, x);
    if (a > 2.9 && a < 4.35) return palettes.cool;
    if (a > 4.35 && a < 5.25) return palettes.warm;
    return palettes.sage;
  };

  // Far jagged peaks, low and soft.
  for (let i = 0; i < 50; i++) {
    const a = (i / 50) * Math.PI * 2 + rr(-0.08, 0.08);
    const r = rr(1380, 2050);
    const h = rr(52, 150);
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    const pal = paletteAt(x, z);
    const base = terrainHeight(x, z) - 10;
    const m = new THREE.Mesh(geos[i % 3], toon(pal.ridge[i % 3]));
    m.position.set(x, base + h * 0.5, z);
    m.scale.set(rr(115, 250), h, rr(115, 250));
    m.rotation.y = a + rr(-0.35, 0.35);
    scene.add(m);
    if (h > 98) {
      const capH = h * 0.34;
      const cap = new THREE.Mesh(geos[(i + 1) % 3], toon(pal.cap[i % 3]));
      cap.position.set(x, base + h - capH * 0.5, z);
      cap.scale.set(rr(34, 60), capH, rr(34, 60));
      cap.rotation.y = m.rotation.y;
      scene.add(cap);
    }
  }

}

function buildHorizon() {
  // Phase 4: authored contiguous mountain ranges. Native modules are 850-1300 m
  // wide, 180-300 m tall, with connected snowfields and deep base skirts. They
  // are instanced in two overlapping rings on the enlarged terrain, so there
  // are no isolated cone peaks or free-standing snow caps left in the skyline.
  const keys = ['Phase4_HorizonRangeA', 'Phase4_HorizonRangeB', 'Phase4_HorizonRangeC'].filter((k) => MODELS[k]);
  if (keys.length < 3) { buildLegacyHorizon(); return; }
  const group = new THREE.Group(); group.name = 'phase4_authored_horizon_ranges'; scene.add(group);
  const rngH = mulberry32(0x40A170);
  const rH = (a, b) => a + (b - a) * rngH();
  const buildRing = (radius, count, startAngle, scaleLo, scaleHi, baseSink) => {
    const buckets = keys.map(() => []);
    for (let i = 0; i < count; i++) {
      const a = startAngle + (i / count) * Math.PI * 2 + rH(-0.045, 0.045);
      const rr0 = radius + rH(-75, 75);
      const x = Math.cos(a) * rr0, z = Math.sin(a) * rr0;
      const s = rH(scaleLo, scaleHi);
      buckets[i % keys.length].push({
        x, y: terrainHeight(x, z) - baseSink * s, z,
        rot: a + Math.PI / 2 + rH(-0.16, 0.16), s, // native ridge runs along X; keep tangent to the ring
      });
    }
    keys.forEach((key, ki) => addInstancedAuthored(group, key, buckets[ki], { castShadow: false }));
  };
  // Near ring: 18 substantial massifs forming a continuous skyline; far ring:
  // 14 larger/hazier ranges peeking through the saddles for real depth.
  // Deep skirts: the modules are wider than local terrain undulation, so the
  // old 24–26 m sink let the underside of distant ranges show as dark floating
  // slabs above the snow. Bury the base courses thoroughly; the summits stay
  // 200 m+ tall.
  buildRing(1320, 18, 0.13, 0.92, 1.18, 74);
  buildRing(1545, 14, 0.37, 1.10, 1.42, 88);
  group.userData = { rangeCount: 32, nearRing: 18, farRing: 14, keys, nativeRangeTris: keys.map((k) => getAssetStats(k).tris) };
}

// ---------------------------------------------------------------------------
// Sky life
// ---------------------------------------------------------------------------
const life = { motes: null, birds: [], flame: null, fireLight: null, flames: null, smoke: null, fireOn: true };

function buildLife() {
  const n = 720;
  const pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(16, 260);
    pos[i * 3] = Math.cos(a) * r;
    pos[i * 3 + 1] = rr(2.5, 48);
    pos[i * 3 + 2] = Math.sin(a) * r;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const moteCv = document.createElement('canvas');
  moteCv.width = moteCv.height = 64;
  const mctx = moteCv.getContext('2d');
  const mg = mctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  mg.addColorStop(0, 'rgba(255,246,214,1)');
  mg.addColorStop(0.3, 'rgba(255,225,164,0.75)');
  mg.addColorStop(1, 'rgba(255,210,140,0)');
  mctx.fillStyle = mg; mctx.fillRect(0, 0, 64, 64);
  const moteTex = new THREE.CanvasTexture(moteCv);
  moteTex.colorSpace = THREE.SRGBColorSpace;
  life.motes = new THREE.Points(
    geo,
    new THREE.PointsMaterial({
      color: 0xffe9b8,
      map: moteTex,
      size: 0.58,
      sizeAttenuation: true,
      transparent: true,
      opacity: 0.72,
      depthWrite: false,
      fog: true,
      blending: THREE.AdditiveBlending,
    })
  );
  scene.add(life.motes);

  // Proper little dusk birds: tapered swept wings hinged at a soft body with
  // head, beak and tail. They replace the old opaque rectangular cards that
  // read as black paper tents when they drifted near a ground camera.
  const wingShape = new THREE.BufferGeometry();
  wingShape.setAttribute('position', new THREE.Float32BufferAttribute([
    0.10, 0, 0.48, 2.55, 0.06, 0.06, 1.42, 0, -0.62, 0.10, 0, -0.42,
  ], 3));
  wingShape.setIndex([0, 1, 2, 0, 2, 3]);
  wingShape.computeVertexNormals();
  const birdBodyMat = toon(0x49342a, { roughness: 0.82 });
  const wingMat = toon(0x5a4030, { roughness: 0.84, side: THREE.DoubleSide });
  const beakMat = toon(0xd9984c, { roughness: 0.72 });
  for (let i = 0; i < 10; i++) {
    const b = new THREE.Group();
    const body = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), birdBodyMat);
    body.scale.set(0.34, 0.27, 0.92);
    const head = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 6), birdBodyMat);
    head.position.set(0, 0.14, 0.86); head.scale.setScalar(0.23);
    const beak = new THREE.Mesh(new THREE.ConeGeometry(1, 1, 6), beakMat);
    beak.position.set(0, 0.09, 1.18); beak.scale.set(0.10, 0.34, 0.10); beak.rotation.x = Math.PI / 2;
    const tail = new THREE.Mesh(new THREE.ConeGeometry(1, 1, 5), birdBodyMat);
    tail.position.set(0, 0.02, -0.92); tail.scale.set(0.28, 0.62, 0.07); tail.rotation.x = -Math.PI / 2;
    const l = new THREE.Group(); l.position.set(-0.1, 0.06, 0); l.scale.x = -1;
    l.add(new THREE.Mesh(wingShape, wingMat));
    const r = new THREE.Group(); r.position.set(0.1, 0.06, 0);
    r.add(new THREE.Mesh(wingShape, wingMat));
    b.add(body, head, beak, tail, l, r);
    b.scale.setScalar(rr(0.82, 1.0));
    b.userData = {
      radius: rr(190, 380),
      height: rr(115, 225),
      speed: rr(0.035, 0.085),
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

async function groundTextures() {
  // The imported ground photo is a muddy olive. Re-grade it to a bright,
  // nearly neutral detail texture so the vertex colours (grass, trail, snow,
  // candy plateau) actually read as their own colours instead of all turning
  // into the same brown.
  const img = await new Promise((resolve, reject) => {
    const im = new Image();
    im.onload = () => resolve(im);
    im.onerror = reject;
    im.src = 'assets/textures/grass_ground/diffuse.jpg';
  });
  const size = 512;
  const cv = document.createElement('canvas');
  cv.width = cv.height = size;
  const ctx = cv.getContext('2d');
  ctx.drawImage(img, 0, 0, size, size);
  const id = ctx.getImageData(0, 0, size, size);
  const d = id.data;
  const lums = new Float32Array(size * size);
  let sum = 0;
  for (let j = 0, i = 0; i < d.length; i += 4, j++) {
    const l = (0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]) / 255;
    lums[j] = l;
    sum += l;
  }
  const mean = sum / lums.length;
  for (let j = 0, i = 0; j < lums.length; j++, i += 4) {
    let v = 0.74 + (lums[j] - mean) * 2.15;
    v = Math.max(0.36, Math.min(0.99, v));
    d[i] = Math.round(v * 255 * 1.02);
    d[i + 1] = Math.round(v * 255);
    d[i + 2] = Math.round(v * 255 * 0.92);
  }
  ctx.putImageData(id, 0, 0);
  const map = new THREE.CanvasTexture(cv);
  map.wrapS = map.wrapT = THREE.RepeatWrapping;
  map.repeat.set(150, 150);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const bumpMap = new THREE.CanvasTexture(cv);
  bumpMap.wrapS = bumpMap.wrapT = THREE.RepeatWrapping;
  bumpMap.repeat.set(150, 150);
  bumpMap.colorSpace = THREE.NoColorSpace;
  bumpMap.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return { map, bumpMap };
}
const MODELS = {};

const KIT = {
  pine: 'kenney/nature-kit/tree-pine.glb',
};

const MANIFEST = [
  ['treehouse', 'assets/models/treehouse.glb'],
  ['gnarled', 'assets/models/gnarled_tree.glb'],
  // Authored benchmark buildings (Blender 5.3.1 sources in atlas/benchmark)
  ['heroCottage', 'assets/models/benchmarks/Hearthglow_Cottage.glb'],
  ['heroCandyShop', 'assets/models/benchmarks/Sugarplum_Confectionery.glb'],
  ['heroIceGate', 'assets/models/benchmarks/Frostgate_Gatehouse.glb'],
  // Phase 2 authored district assets (see atlas/benchmark/phase2)
  ['Phase2_GrassInn', 'assets/models/benchmarks/Phase2_GrassInn.glb'],
  ['Phase2_Apothecary', 'assets/models/benchmarks/Phase2_Apothecary.glb'],
  ['Phase2_GrassBridge', 'assets/models/benchmarks/Phase2_GrassBridge.glb'],
  ['Phase2_GrassTreeOak', 'assets/models/benchmarks/Phase2_GrassTreeOak.glb'],
  ['Phase2_GrassTreeBirch', 'assets/models/benchmarks/Phase2_GrassTreeBirch.glb'],
  ['Phase2_GrassTreePine', 'assets/models/benchmarks/Phase2_GrassTreePine.glb'],
  ['Phase2_GrassTreeWillow', 'assets/models/benchmarks/Phase2_GrassTreeWillow.glb'],
  ['Phase2_GrassCottageA', 'assets/models/benchmarks/Phase2_GrassCottageA.glb'],
  ['Phase2_GrassCottageB', 'assets/models/benchmarks/Phase2_GrassCottageB.glb'],
  ['Phase2_GrassCottageC', 'assets/models/benchmarks/Phase2_GrassCottageC.glb'],
  ['Phase2_GrassCottageD', 'assets/models/benchmarks/Phase2_GrassCottageD.glb'],
  ['Phase2_CandyFountain', 'assets/models/benchmarks/Phase2_CandyFountain.glb'],
  ['Phase2_CandyClocktower', 'assets/models/benchmarks/Phase2_CandyClocktower.glb'],
  ['Phase2_CandyCarriage', 'assets/models/benchmarks/Phase2_CandyCarriage.glb'],
  ['Phase2_CandyLamp', 'assets/models/benchmarks/Phase2_CandyLamp.glb'],
  ['Phase2_CandySignpost', 'assets/models/benchmarks/Phase2_CandySignpost.glb'],
  ['Phase2_CandyBench', 'assets/models/benchmarks/Phase2_CandyBench.glb'],
  ['Phase2_CandyDisplayCart', 'assets/models/benchmarks/Phase2_CandyDisplayCart.glb'],
  ['Phase2_CandyBollard', 'assets/models/benchmarks/Phase2_CandyBollard.glb'],
  ['Phase2_CandyPlanter', 'assets/models/benchmarks/Phase2_CandyPlanter.glb'],
  ['Phase2_CandyTownhouseA', 'assets/models/benchmarks/Phase2_CandyTownhouseA.glb'],
  ['Phase2_CandyTownhouseB', 'assets/models/benchmarks/Phase2_CandyTownhouseB.glb'],
  ['Phase2_CandyTownhouseC', 'assets/models/benchmarks/Phase2_CandyTownhouseC.glb'],
  ['Phase2_CandyTownhouseD', 'assets/models/benchmarks/Phase2_CandyTownhouseD.glb'],
  ['Phase2_IcePalace', 'assets/models/photoreal/Rimecourt_Rebuilt.glb'],
  ['Phase2_IceBridge', 'assets/models/benchmarks/Phase2_IceBridge.glb'],
  ['Phase2_IcePavilion', 'assets/models/benchmarks/Phase2_IcePavilion.glb'],
  ['Phase2_IceLantern', 'assets/models/benchmarks/Phase2_IceLantern.glb'],
  ['Phase2_IceMonumentObelisk', 'assets/models/benchmarks/Phase2_IceMonumentObelisk.glb'],
  ['Phase2_IceStatueOwl', 'assets/models/benchmarks/Phase2_IceStatueOwl.glb'],
  ['Phase2_IceStatueSentinel', 'assets/models/benchmarks/Phase2_IceStatueSentinel.glb'],
  ['Phase2_IceCrystalArch', 'assets/models/benchmarks/Phase2_IceCrystalArch.glb'],
  ['Phase2_IceCrystalCluster', 'assets/models/benchmarks/Phase2_IceCrystalCluster.glb'],
  ['Phase2_IceCrystalSpireA', 'assets/models/benchmarks/Phase2_IceCrystalSpireA.glb'],
  ['Phase2_IceCrystalSpireB', 'assets/models/benchmarks/Phase2_IceCrystalSpireB.glb'],
  ['Phase2_IceGeode', 'assets/models/benchmarks/Phase2_IceGeode.glb'],
  // PHASE3_MANIFEST_BEGIN
  ['Phase3_CandyBanner', 'assets/models/benchmarks/Phase3_CandyBanner.glb'],
  ['Phase3_CandyCastle', 'assets/models/photoreal/Sugarspire_Rebuilt.glb'],
  ['Phase3_CandyCottonTreeA', 'assets/models/benchmarks/Phase3_CandyCottonTreeA.glb'],
  ['Phase3_CandyCottonTreeB', 'assets/models/benchmarks/Phase3_CandyCottonTreeB.glb'],
  ['Phase3_CandyCottonTreeC', 'assets/models/benchmarks/Phase3_CandyCottonTreeC.glb'],
  ['Phase3_CandyGate', 'assets/models/benchmarks/Phase3_CandyGate.glb'],
  ['Phase3_CandyHamletA', 'assets/models/benchmarks/Phase3_CandyHamletA.glb'],
  ['Phase3_CandyHamletB', 'assets/models/benchmarks/Phase3_CandyHamletB.glb'],
  ['Phase3_CandyHouseE', 'assets/models/benchmarks/Phase3_CandyHouseE.glb'],
  ['Phase3_CandyHouseF', 'assets/models/benchmarks/Phase3_CandyHouseF.glb'],
  ['Phase3_CandyHouseG', 'assets/models/benchmarks/Phase3_CandyHouseG.glb'],
  ['Phase3_CandyHouseH', 'assets/models/benchmarks/Phase3_CandyHouseH.glb'],
  ['Phase3_CandyTowerA', 'assets/models/benchmarks/Phase3_CandyTowerA.glb'],
  ['Phase3_CandyTowerB', 'assets/models/benchmarks/Phase3_CandyTowerB.glb'],
  ['Phase3_CandyTowerC', 'assets/models/benchmarks/Phase3_CandyTowerC.glb'],
  ['Phase3_CandyTowerD', 'assets/models/benchmarks/Phase3_CandyTowerD.glb'],
  ['Phase3_CandyTowerE', 'assets/models/benchmarks/Phase3_CandyTowerE.glb'],
  ['Phase3_CandyTowerF', 'assets/models/benchmarks/Phase3_CandyTowerF.glb'],
  ['Phase3_CandyWallSegment', 'assets/models/benchmarks/Phase3_CandyWallSegment.glb'],
  ['Phase3_CandyWallTower', 'assets/models/benchmarks/Phase3_CandyWallTower.glb'],
  ['Phase3_GrassBanner', 'assets/models/benchmarks/Phase3_GrassBanner.glb'],
  ['Phase3_GrassFirA', 'assets/models/benchmarks/Phase3_GrassFirA.glb'],
  ['Phase3_GrassFirA_LOD', 'assets/models/benchmarks/Phase3_GrassFirA_LOD.glb'],
  ['Phase3_GrassFirB', 'assets/models/benchmarks/Phase3_GrassFirB.glb'],
  ['Phase3_GrassFirB_LOD', 'assets/models/benchmarks/Phase3_GrassFirB_LOD.glb'],
  ['Phase3_GrassRockA', 'assets/models/benchmarks/Phase3_GrassRockA.glb'],
  ['Phase3_GrassRockB', 'assets/models/benchmarks/Phase3_GrassRockB.glb'],
  ['Phase3_GrassWell', 'assets/models/benchmarks/Phase3_GrassWell.glb'],
  ['Phase3_IceBanner', 'assets/models/benchmarks/Phase3_IceBanner.glb'],
  ['Phase3_IceFlag', 'assets/models/benchmarks/Phase3_IceFlag.glb'],
  ['Phase3_IceFloeA', 'assets/models/benchmarks/Phase3_IceFloeA.glb'],
  ['Phase3_IceFloeB', 'assets/models/benchmarks/Phase3_IceFloeB.glb'],
  ['Phase3_IceGolem', 'assets/models/benchmarks/Phase3_IceGolem.glb'],
  ['Phase3_IceGolemB', 'assets/models/benchmarks/Phase3_IceGolemB.glb'],
  ['Phase3_IceIglooA', 'assets/models/benchmarks/Phase3_IceIglooA.glb'],
  ['Phase3_IceIglooB', 'assets/models/benchmarks/Phase3_IceIglooB.glb'],
  ['Phase3_IceIglooC', 'assets/models/benchmarks/Phase3_IceIglooC.glb'],
  ['Phase3_IceJetty', 'assets/models/benchmarks/Phase3_IceJetty.glb'],
  ['Phase3_IceMountain', 'assets/models/photoreal/Rimecourt_Mountain_Rebuilt.glb'],
  ['Phase3_IcePenguinA', 'assets/models/benchmarks/Phase3_IcePenguinA.glb'],
  ['Phase3_IcePenguinB', 'assets/models/benchmarks/Phase3_IcePenguinB.glb'],
  ['Phase3_IcePenguinC', 'assets/models/benchmarks/Phase3_IcePenguinC.glb'],
  ['Phase3_IceWallSegment', 'assets/models/benchmarks/Phase3_IceWallSegment.glb'],
  ['Phase3_IceWallTower', 'assets/models/benchmarks/Phase3_IceWallTower.glb'],
  ['Phase3_SwampDock', 'assets/models/benchmarks/Phase3_SwampDock.glb'],
  ['Phase3_SwampLilies', 'assets/models/benchmarks/Phase3_SwampLilies.glb'],
  ['Phase3_SwampLog', 'assets/models/benchmarks/Phase3_SwampLog.glb'],
  ['Phase3_SwampReeds', 'assets/models/benchmarks/Phase3_SwampReeds.glb'],
  ['Phase3_SwampWillow', 'assets/models/benchmarks/Phase3_SwampWillow.glb'],
  // PHASE3_MANIFEST_END
  // PHASE4_MANIFEST_BEGIN
  ['Phase4_CandyLollipopTreeA', 'assets/models/benchmarks/Phase4_CandyLollipopTreeA.glb'],
  ['Phase4_CandyLollipopTreeB', 'assets/models/benchmarks/Phase4_CandyLollipopTreeB.glb'],
  ['Phase4_CandyLollipopTreeC', 'assets/models/benchmarks/Phase4_CandyLollipopTreeC.glb'],
  ['Phase4_CandyRockCandyA', 'assets/models/benchmarks/Phase4_CandyRockCandyA.glb'],
  ['Phase4_CandyRockCandyB', 'assets/models/benchmarks/Phase4_CandyRockCandyB.glb'],
  ['Phase4_CandyRockCandyC', 'assets/models/benchmarks/Phase4_CandyRockCandyC.glb'],
  ['Phase4_HorizonRangeA', 'assets/models/benchmarks/Phase4_HorizonRangeA.glb'],
  ['Phase4_HorizonRangeB', 'assets/models/benchmarks/Phase4_HorizonRangeB.glb'],
  ['Phase4_HorizonRangeC', 'assets/models/benchmarks/Phase4_HorizonRangeC.glb'],
  ['Phase4_IceDeadTree', 'assets/models/benchmarks/Phase4_IceDeadTree.glb'],
  ['Phase4_IceMarshReedA', 'assets/models/benchmarks/Phase4_IceMarshReedA.glb'],
  ['Phase4_IceMarshReedB', 'assets/models/benchmarks/Phase4_IceMarshReedB.glb'],
  ['Phase4_IcePoolIceSheet', 'assets/models/benchmarks/Phase4_IcePoolIceSheet.glb'],
  ['Phase4_IcePoolShoreA', 'assets/models/benchmarks/Phase4_IcePoolShoreA.glb'],
  ['Phase4_IcePoolShoreB', 'assets/models/benchmarks/Phase4_IcePoolShoreB.glb'],
  // PHASE4_MANIFEST_END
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
  ['pine1', 'assets/kenney/fantasy-town-kit/tree.glb'],['pine2', 'assets/kenney/fantasy-town-kit/tree-crooked.glb'],['pine3', 'assets/kenney/fantasy-town-kit/tree-high-round.glb'],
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

// Convert loaded GLBs to PBR while preserving their authored roughness/metalness.
// Named materials from the Baku treehouse get matching procedural detail maps;
// Kenney kits keep their palette texture and receive a softer matte response.
function celify(obj) {
  obj.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = true;
    o.receiveShadow = true;
    const src = Array.isArray(o.material) ? o.material[0] : o.material;
    if (!src) return;
    const rawName = (src.name || '').toLowerCase();
    let kind = null;
    if (/bark|trunk|piling|driftwood/.test(rawName)) kind = 'bark';
    else if (/timber|door|wood|oak|plank|deck|beam|post|log|stump|handle/.test(rawName)) kind = 'wood';
    else if (/rope|cord|thread|cloth|banner|flag|fabric|awning|ribbon|hemp|scarf/.test(rawName)) kind = 'fabric';
    else if (/leaf|ivy|foliage|fern|grass|reed|sedge|moss|needle|herb|petal|flower|bloom|stem/.test(rawName)) kind = 'leaf';
    else if (/plaster|limewash|stucco|render/.test(rawName)) kind = 'plaster';
    else if (/roof|slate|shingle|thatch/.test(rawName)) kind = 'shingle';
    else if (/snow|slush|packed_snow|snow_cap|snow_crust|snow_dust|floe_snow/.test(rawName)) kind = 'snow';
    else if (/ice|glacier|borealis|crystal|hoar|rune_cyan|rune_amber|rime|frosted|stalactite|icicle/.test(rawName)) kind = 'ice';
    else if (/metal|brass|bronze|copper|gold|iron|steel|silver|pewter|bell|hardware|inlay|wire/.test(rawName)) kind = 'metal';
    else if (/stone|rock|ashlar|granite|fieldstone|coping|marble|cobble|gravel/.test(rawName)) kind = 'stone';
    else if (/frosting|icing|glaze|caramel|toffee|chocolate|cocoa|wafer|biscuit|sugar|gummy|gumdrop|fondant|macaron|peppermint|candy|sherbet|cream|lilac|mint|rose|enamel|porcelain|soda|licorice|lemon|pink|confection|cane|p3c|p4a|p4b|p4c|p3e|p3f|p3g|p3h|ct_|cta|ctb|ctc|ctd|cte|ctf|cc_|cq/.test(rawName)) kind = 'candy';
    else if (/glass|window/.test(rawName)) kind = 'glass';
    const isGlow = /lanternglow|glasswarm/.test(rawName);
    const isGlass = /glass/.test(rawName);
    const isMetal = kind === 'metal' || /metal|brass/.test(rawName);
    const dm = kind ? detailMaps(kind) : null;
    const useOwnDetail = dm && !src.map;
    const spec = {
      bark: { r: 0.94, cc: 0.0, ccr: 0.5, sheen: 0.05, env: 0.76, b: 0.4 },
      wood: { r: 0.76, cc: 0.2, ccr: 0.5, sheen: 0.04, env: 0.92, b: 0.26 },
      fabric: { r: 0.82, cc: 0.0, ccr: 0.5, sheen: 0.85, env: 0.82, b: 0.1 },
      leaf: { r: 0.76, cc: 0.0, ccr: 0.5, sheen: 0.3, env: 0.86, b: 0.22 },
      plaster: { r: 0.88, cc: 0.03, ccr: 0.6, sheen: 0.0, env: 0.84, b: 0.14 },
      shingle: { r: 0.72, cc: 0.28, ccr: 0.42, sheen: 0.0, env: 1.0, b: 0.34 },
      snow: { r: 0.7, cc: 0.14, ccr: 0.42, sheen: 0.34, env: 0.98, b: 0.1 },
      ice: { r: 0.11, cc: 1.0, ccr: 0.05, sheen: 0.0, env: 2.2, b: 0.16 },
      metal: { r: 0.25, cc: 0.18, ccr: 0.24, sheen: 0.0, env: 1.95, b: 0.08 },
      stone: { r: 0.86, cc: 0.04, ccr: 0.6, sheen: 0.0, env: 0.9, b: 0.3 },
      candy: { r: 0.28, cc: 0.78, ccr: 0.16, sheen: 0.1, env: 1.15, b: 0.12 },
      glass: { r: 0.08, cc: 1.0, ccr: 0.04, sheen: 0.0, env: 2.1, b: 0.04 },
    }[kind] || { r: 0.82, cc: 0.03, ccr: 0.5, sheen: 0.0, env: 0.9, b: 0.12 };
    const std = new THREE.MeshPhysicalMaterial({
      name: src.name || '',
      map: src.map || (useOwnDetail ? dm.map : null),
      bumpMap: useOwnDetail ? dm.bump : null,
      bumpScale: spec.b,
      normalMap: src.normalMap || null,
      normalScale: src.normalScale ? src.normalScale.clone() : new THREE.Vector2(1, 1),
      color: src.color ? src.color.clone() : new THREE.Color(0xffffff),
      roughness: isGlow || (kind === 'glass') ? 0.14 : (kind ? spec.r : (src.roughness ?? 0.8)),
      metalness: isMetal ? (src.metalness ?? 0.7) : src.metalness ?? 0.0,
      clearcoat: isGlow || kind === 'glass' ? 0.75 : spec.cc,
      clearcoatRoughness: isGlow ? 0.18 : spec.ccr,
      sheen: spec.sheen,
      sheenColor: (src.color || new THREE.Color(0xffffff)).clone(),
      sheenRoughness: 0.62,
      ior: kind === 'ice' ? 1.31 : 1.5,
      vertexColors: src.vertexColors === true,
      alphaTest: src.alphaTest || 0,
      transparent: src.transparent === true,
      opacity: src.opacity ?? 1,
      side: src.side ?? THREE.FrontSide,
      envMapIntensity: isGlass ? 2.1 : isMetal ? 1.95 : spec.env,
      emissive: src.emissive ? src.emissive.clone() : new THREE.Color(0x000000),
      emissiveIntensity: src.emissiveIntensity ?? 1.0,
      emissiveMap: src.emissiveMap || null,
    });
    if (isGlow) {
      std.emissive = new THREE.Color(/lantern/.test(rawName) ? 0xffb24a : 0xffa64d);
      std.emissiveIntensity = /lantern/.test(rawName) ? 2.3 : 1.25;
      std.color.set(0xffd39a);
    } else if (isGlass) {
      std.emissive = new THREE.Color(0x7cc8ff);
      std.emissiveIntensity = 0.22;
    } else if (src.emissive && src.emissive.getHex() !== 0) {
      std.emissiveIntensity = Math.max(1.2, std.emissiveIntensity);
    }
    if (kind === 'leaf') std.color.multiplyScalar(1.35);
    if (kind === 'bark') std.color.multiplyScalar(1.28);
    if (kind === 'wood') std.color.multiplyScalar(1.38);
    if (kind === 'plaster') std.color.multiplyScalar(1.07);
    o.material = std;
  });
  return obj;
}

// Register a cloned GLB at an exact base elevation. All GLB ground/scatter
// placement goes through placeGLB below; placeOnAssetSurface reuses the same
// path for countertop/top-surface items.
function registerGLBRoot(key, x, z, scale, rotY, baseY, profile, support, extra = {}) {
  const info = getAssetInfo(key);
  const src = MODELS[key];
  if (!src || !info) return null;
  const root = src.clone(true);
  root.position.set(x, baseY, z);
  root.scale.setScalar(scale);
  root.rotation.y = rotY;
  celify(root);
  if (key === 'pine' || key === 'pine1' || key === 'pine2' || key === 'pine3') {
    root.traverse((o) => {
      if (o.isMesh && o.material?.color) o.material.color.setRGB(1.12, 0.96, 0.46);
    });
  }
  root.userData.assetKey = key;
  root.userData.place = { x, z, scale, rotY, baseY };
  scene.add(root);
  root.updateWorldMatrix(true, true);
  const bounds = computeWorldBounds(root);
  const fpFactor = profile.fpFactor ?? 1;
  const footprint = footprintFromLocal(x, z, rotY, info, profile.shape || 'circle', scale, null, fpFactor);
  const grossFp = footprintFromLocal(x, z, rotY, info, profile.shape || 'circle', scale, null, 1.0);
  const contactLocalY = profile.anchor === 'pivot' ? 0 : info.min.y;
  const contactPlaneY = baseY + contactLocalY * scale;
  const vals = extra.terrainValues || null;
  const rec = envRegister({
    kind: extra.kind || key, assetKey: key, zone: extra.zone || zoneAt(x, z), root,
    physics: profile.physics || 'decorative-non-solid',
    bounds, footprint, grossFootprint: grossFp,
    support: support || { type: 'terrain' },
    placement: { x, z, scale, rotY, baseY, mode: profile.mode, embed: profile.embed || 0, ...(extra.placement || {}) },
  });
  if (extra.parentId) rec.parentId = extra.parentId;
  if (extra.label) rec.label = extra.label;
  for (const s of profile.surfaces || []) {
    addAssetSurface(rec, s.name, s.y, s.minX, s.maxX, s.minZ, s.maxZ);
  }
  // Measured ground/contact gaps relative to the physical contact plane.
  if (vals) {
    let gapMax = 0, penMax = 0;
    for (const v of vals) {
      gapMax = Math.max(gapMax, contactPlaneY - v);
      penMax = Math.max(penMax, v - contactPlaneY);
    }
    const relief = extra.terrainStats ? extra.terrainStats.relief : 0;
    rec.qa.ground = {
      contactKind: profile.contactKind || 'base',
      contactPlaneY, gapMax, penetrationMax: penMax, relief,
      sampleCount: vals.length,
      allowedGap: profile.maxGapFactor !== undefined ? profile.maxGapFactor * scale : null,
      allowedPenetration: profile.anchor === 'pivot'
        ? 0.95 * scale
        : (profile.mode === 'natural' ? 0.42 * scale : Math.max(0.16 * scale, (profile.embed || 0) * scale + 0.05)),
    };
    if (profile.contactKind === 'root') rec.qa.ground.sampleRadius = 1.15 * scale;
  }
  // Collision geometry is generated from the asset's actual footprint. It is
  // never a token circle added at the pivot for a large rectangular prop.
  if (profile.physics === 'static-solid' && profile.collider !== 'none') {
    const cfg = profile.collider || { type: footprint.shape };
    const yMin = profile.anchor === 'pivot' ? baseY - 1.6 : Math.min(baseY + info.min.y * scale, contactPlaneY) - 0.25;
    const yMax = bounds.max.y;
    let c = null;
    if (cfg.type === 'circle') {
      const r = (cfg.radius !== undefined ? cfg.radius : Math.max(info.hx, info.hz) * (cfg.factor ?? 1)) * scale;
      const ccx = cfg.centerAtPivot ? x : footprint.x;
      const ccz = cfg.centerAtPivot ? z : footprint.z;
      c = addCircleCollider(ccx, ccz, r, yMin, yMax, rec.zone + ':' + rec.kind);
    } else {
      const f = cfg.factor ?? 1;
      c = addBoxCollider(footprint.x, footprint.z, info.hx * scale * f, info.hz * scale * f, rotY, yMin, yMax, rec.zone + ':' + rec.kind);
    }
    if (c) { c.envId = rec.id; rec.colliderIds.push(c.id); }
  }
  return rec;
}

function placeGLB(key, x, z, scale = 1, rotY = 0, opts = {}) {
  const info = getAssetInfo(key);
  if (!info) return null;
  if (typeof opts === 'number') opts = { lift: opts };
  const profile = { ...(GLB_PROFILES[key] || { shape: 'circle', mode: 'center', embed: 0.03, physics: 'decorative-non-solid', collider: 'none' }), ...(opts.profile || {}) };
  const sampler = opts.sampler || terrainHeight;
  const stats = sampleTerrainFootprint(x, z, rotY, info, profile.shape || 'circle', scale, sampler);
  const mode = opts.supportY !== undefined ? 'surface' : profile.mode;
  let supportY;
  if (opts.supportY !== undefined) supportY = opts.supportY;
  else if (mode === 'center') supportY = stats.center;
  else if (mode === 'natural') supportY = profile.supportPercentile !== undefined ? percentile(stats.sorted, profile.supportPercentile) : stats.p75;
  else if (mode === 'rigid' || mode === 'foundation') supportY = stats.max;
  else if (mode === 'hanging') supportY = opts.supportY ?? stats.center;
  else supportY = stats.center;
  if (opts.lift) supportY += opts.lift;
  const anchorPivot = profile.anchor === 'pivot';
  const baseY = anchorPivot
    ? supportY - (profile.embed || 0) * scale
    : supportY - info.min.y * scale - (profile.embed || 0) * scale;
  return registerGLBRoot(key, x, z, scale, rotY, baseY, profile, {
    type: opts.supportType || 'terrain', mode, supportY,
    terrainMin: +stats.min.toFixed(3), terrainMax: +stats.max.toFixed(3),
    terrainMedian: +stats.median.toFixed(3), relief: +stats.relief.toFixed(3),
    sampleCount: stats.count,
  }, { terrainValues: stats.values, terrainStats: stats, kind: opts.kind, zone: opts.zone, parentId: opts.parentId, label: opts.label, placement: opts.placement });
}

// Backwards-compatible wrapper used by builders. The sixth argument used to
// be a free-floating `lift`; it is now interpreted as an explicit support op.
function place(key, x, z, scale = 1, rotY = 0, opts = {}) {
  return placeGLB(key, x, z, scale, rotY, opts)?.root || null;
}

// Seat a prop on an actual asset-local surface (market counter, log top, ...).
// The support plane comes from the measured surface; the item can never float
// above or sink below its shelf. Footprint containment is checked at build time.
function placeOnAssetSurface(parent, key, surfaceName, localX, localZ, scale = 1, rotOffset = 0, opts = {}) {
  const s = parent?.surfaces?.[surfaceName];
  const info = getAssetInfo(key);
  if (!s || !info) throw new Error(`Missing surface ${surfaceName} on ${parent?.id} or asset ${key}`);
  const margin = opts.margin ?? 0.03;
  if (localX - info.hx * scale < s.minX + margin || localX + info.hx * scale > s.maxX - margin
    || localZ - info.hz * scale < s.minZ + margin || localZ + info.hz * scale > s.maxZ - margin) {
    throw new Error(`Item ${key} does not fit on ${surfaceName} of ${parent.id} at (${localX}, ${localZ})`);
  }
  const profile = { ...(GLB_PROFILES[key] || { shape: 'circle', mode: 'center', embed: 0, physics: 'decorative-non-solid', collider: 'none' }), ...(opts.profile || {}) };
  const wp = surfaceWorldPoint(parent, s, localX, localZ);
  const seatLift = opts.lift ?? 0.008;
  const baseY = wp.y + seatLift - info.min.y * scale;
  const root = registerGLBRoot(key, wp.x, wp.z, scale, wp.rot + rotOffset, baseY, profile, {
    type: 'asset-surface', assetId: parent.id, surface: surfaceName,
    localX, localZ, surfaceY: wp.y,
  }, {
    kind: key, zone: parent.zone, parentId: parent.id, label: `${surfaceName}:${key}`,
  });
  if (root) {
    root.qa.surface = {
      supportY: wp.y, bottomY: baseY + info.min.y * scale,
      seatError: (baseY + info.min.y * scale) - wp.y,
      localX, localZ,
    };
    root.placement.localX = localX; root.placement.localZ = localZ;
  }
  return root;
}

// ---------------------------------------------------------------------------
// Authored benchmark assets. The local Blender source files, material authoring
// scripts and QA plates live in atlas/benchmark/; the GLBs are staged under
// web/assets/models/benchmarks/. These helpers keep the existing ENV register,
// collider types and QA hooks while replacing primitive-only hero shells.
// ---------------------------------------------------------------------------
// The Hearthglow GLB's water butt was authored at local (-3.86, 0, -3.20): at
// the wall-base height but just outside the stone foundation, so on the hill
// slope it hovered beside the downspout. Move only that barrel's vertices
// inward onto the plinth top (measured at y=0.635 there) where the downspout
// already ends. Other oak/iron parts outside the barrel cylinder are untouched.
function reseatHearthglowWaterButt(root, model) {
  const shift = new THREE.Vector3(0.44, 0.635, 0.30);
  const m = new THREE.Matrix4().copy(root.matrixWorld).invert();
  const v = new THREE.Vector3(), q = new THREE.Quaternion(), wq = new THREE.Quaternion();
  root.getWorldQuaternion(q);
  const dw = shift.clone().applyQuaternion(q);
  let moved = 0;
  model.traverse((o) => {
    if (!o.isMesh || !o.material) return;
    const matName = o.material.name || '';
    if (!/bench_cottage_(oak|forged_iron)$/.test(matName)) return;
    const pos = o.geometry.attributes.position;
    o.getWorldQuaternion(wq);
    const localShift = dw.clone().applyQuaternion(wq.clone().invert());
    let changed = false;
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld).applyMatrix4(m);
      const radial = Math.hypot(v.x + 3.86, v.z + 3.20);
      if (radial < 0.47 && v.y > -0.05 && v.y < 1.30) {
        pos.setXYZ(i, pos.getX(i) + localShift.x, pos.getY(i) + localShift.y, pos.getZ(i) + localShift.z);
        changed = true; moved++;
      }
    }
    if (changed) {
      pos.needsUpdate = true;
      o.geometry.computeBoundingBox();
      o.geometry.computeBoundingSphere();
    }
  });
  return moved;
}

function heroCottage(x, z, ry, w, d, h) {
  // Levelled fieldstone foundation computed from the same dense 11x11
  // footprint used by the rest of the hamlet; the GLB's stone skirt reaches
  // 4.25 m below the top grade so every downhill face meets the slope.
  const fpInfo = {
    min: { x: -w * 0.525, z: -d * 0.525 }, max: { x: w * 0.525, z: d * 0.525 },
    cx: 0, cz: 0, hx: w * 0.525, hz: d * 0.525,
  };
  const tStats = sampleTerrainFootprint(x, z, ry, fpInfo, 'rect', 1);
  const supportY = tStats.max;
  const src = MODELS.heroCottage;
  if (!src) return cottage(x, z, ry, w, d, h);
  // Keep the hamlet's downstream RNG stream identical to the generated cottage
  // path (it used two draws for wall/roof palette choices) so the authored
  // replacement cannot reshuffle the well, trees or later scatter categories.
  rnd(); rnd();
  const g = new THREE.Group();
  g.position.set(x, supportY, z);
  g.rotation.y = ry;
  const model = celify(src.clone(true));
  model.name = 'Hearthglow_Cottage_benchmark';
  g.add(model);
  scene.add(g);
  g.updateMatrixWorld(true);
  window.__hearthglowBarrelMoved = reseatHearthglowWaterButt(g, model);
  const hx = w * 0.5 + 0.25, hz = d * 0.5 + 0.25;
  const rec = envRegister({
    kind: 'cottage', zone: zoneAt(x, z), root: g, physics: 'static-solid', assetKey: 'heroCottage',
    footprint: { shape: 'obb', x, z, hx, hz, rot: ry },
    bounds: computeWorldBounds(g),
    support: {
      type: 'terrain', mode: 'foundation', supportY,
      terrainMin: +tStats.min.toFixed(3), terrainMax: +tStats.max.toFixed(3),
      terrainMedian: +tStats.median.toFixed(3), relief: +tStats.relief.toFixed(3),
      sampleCount: tStats.count,
    },
    placement: { x, z, ry, w, d, h, originY: supportY, benchmark: true, asset: 'Hearthglow_Cottage.glb' },
  });
  rec.qa.foundation = {
    wallBaseY: supportY, footingTopY: supportY, footingBottomY: supportY - 4.25,
    terrainMin: tStats.min, terrainMax: tStats.max, terrainMedian: tStats.median,
    relief: tStats.relief, terrainSamples: tStats.count, authoredSkirtDepth: 4.25,
  };
  const col = addBoxCollider(x, z, hx, hz, ry, supportY - 1.5, rec.bounds.max.y + 0.2, 'cottage');
  if (col) { col.envId = rec.id; rec.colliderIds.push(col.id); }
  rec.benchmark = {
    asset: 'Hearthglow_Cottage', tier: 'Grass Lands heroine cottage',
    source: 'atlas/benchmark/sources/Hearthglow_Cottage.blend',
    triangles: getAssetStats('heroCottage'),
  };
  return g;
}

function getAssetStats(key) {
  let tris = 0, meshes = 0, verts = 0;
  const src = MODELS[key];
  if (!src) return { tris, meshes, verts };
  src.traverse((o) => {
    if (!o.isMesh || !o.geometry) return;
    meshes++;
    const g = o.geometry;
    tris += (g.index ? g.index.count : g.attributes.position.count) / 3;
    verts += g.attributes.position?.count || 0;
  });
  return { tris: Math.round(tris), meshes, verts };
}

// ---------------------------------------------------------------------------
// Phase 2 authored-asset helpers: terrain-conforming ground ribbons, landmarks,
// scatter items and walkable authored bridges. These are production helpers
// used by the district builders below; they do not change existing placement
// rules or bypass ENV clearance/collider registration.
// ---------------------------------------------------------------------------
const PHASE2_GROUND_TEX = {};
function phase2GroundTexture(kind = 'cobble') {
  if (PHASE2_GROUND_TEX[kind]) return PHASE2_GROUND_TEX[kind];
  const cv = document.createElement('canvas');
  cv.width = cv.height = 256;
  const ctx = cv.getContext('2d');
  const R = mulberry32(kind === 'frost' ? 0xF2057 : kind === 'candy' ? 0xCA4D1 : kind === 'water' ? 0xB100C : 0xC0BB1E);
  if (kind === 'water') {
    const g = ctx.createLinearGradient(0, 0, 0, 256);
    g.addColorStop(0, '#12344c'); g.addColorStop(0.5, '#285f78'); g.addColorStop(1, '#0d283d');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 90; i++) {
      ctx.strokeStyle = `rgba(${170 + Math.floor(R() * 60)},${210 + Math.floor(R() * 35)},255,${0.06 + R() * 0.13})`;
      ctx.lineWidth = 1 + R() * 2.2; ctx.beginPath();
      const yy = R() * 256, xx = R() * 256, ww = 18 + R() * 70;
      ctx.moveTo(xx, yy); ctx.bezierCurveTo(xx + ww * 0.3, yy - 5, xx + ww * 0.7, yy + 5, xx + ww, yy);
      ctx.stroke();
    }
  } else if (kind === 'candy') {
    const cols = ['#e8b7c7', '#f3ddc2', '#a8d9c5', '#d9bfe9', '#f4c6a3'];
    ctx.fillStyle = '#b78b86'; ctx.fillRect(0, 0, 256, 256);
    for (let gy = 0; gy < 8; gy++) for (let gx = 0; gx < 8; gx++) {
      ctx.save();
      ctx.translate(gx * 32 + 16 + (gy % 2 ? 16 : 0), gy * 32 + 16);
      ctx.rotate(Math.PI / 4);
      ctx.fillStyle = cols[(gx + gy * 2) % cols.length];
      ctx.fillRect(-19, -19, 38, 38);
      ctx.strokeStyle = 'rgba(105,60,70,.34)'; ctx.lineWidth = 2; ctx.strokeRect(-19, -19, 38, 38);
      ctx.restore();
    }
  } else if (kind === 'frost') {
    ctx.fillStyle = '#7892ae'; ctx.fillRect(0, 0, 256, 256);
    for (let gy = 0; gy < 6; gy++) for (let gx = 0; gx < 6; gx++) {
      const x = gx * 46 + (gy % 2 ? -21 : 0) + R() * 5, y = gy * 44 + R() * 4;
      const v = 145 + Math.floor(R() * 55);
      ctx.fillStyle = `rgb(${v - 30},${v},${v + 30})`;
      ctx.beginPath(); ctx.roundRect(x + 2, y + 2, 43, 40, 7); ctx.fill();
      ctx.strokeStyle = 'rgba(25,50,75,.62)'; ctx.lineWidth = 2.2; ctx.stroke();
      ctx.strokeStyle = 'rgba(235,250,255,.42)'; ctx.lineWidth = 1.6; ctx.beginPath();
      ctx.moveTo(x + 7, y + 9); ctx.lineTo(x + 22, y + 4); ctx.lineTo(x + 38, y + 12); ctx.stroke();
      if (R() > 0.62) { ctx.beginPath(); ctx.moveTo(x + 9, y + 31); ctx.lineTo(x + 18, y + 23); ctx.lineTo(x + 27, y + 33); ctx.lineTo(x + 38, y + 24); ctx.strokeStyle = 'rgba(215,240,250,.55)'; ctx.stroke(); }
    }
    for (let i = 0; i < 160; i++) { ctx.fillStyle = `rgba(255,255,255,${0.1 + R() * 0.3})`; ctx.fillRect(R() * 256, R() * 256, 1 + R() * 2, 1 + R() * 2); }
  } else {
    ctx.fillStyle = '#5c554b'; ctx.fillRect(0, 0, 256, 256);
    for (let gy = 0; gy < 9; gy++) for (let gx = 0; gx < 8; gx++) {
      const x = gx * 35 + (gy % 2 ? 17 : 0) + R() * 4, y = gy * 29 + R() * 3;
      const w = 27 + R() * 7, h = 22 + R() * 5, v = 105 + Math.floor(R() * 50);
      ctx.fillStyle = `rgb(${v + 10},${v + 3},${v - 8})`;
      ctx.beginPath(); ctx.roundRect(x, y, w, h, 6 + R() * 3); ctx.fill();
      ctx.strokeStyle = 'rgba(36,32,27,.7)'; ctx.lineWidth = 2.2; ctx.stroke();
      ctx.strokeStyle = 'rgba(230,214,185,.25)'; ctx.lineWidth = 1.2; ctx.beginPath();
      ctx.moveTo(x + 5, y + 5); ctx.quadraticCurveTo(x + w * 0.5, y + 2, x + w - 5, y + 6); ctx.stroke();
    }
  }
  const tex = new THREE.CanvasTexture(cv);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  PHASE2_GROUND_TEX[kind] = tex;
  return tex;
}

function addTerrainRibbon(name, points, width, opts = {}) {
  // A conforming mesh strip: used for village cobble links, the brook under the
  // Grass bridge, Candy plaza inlays and the ice causeway to the palace.
  const curve = new THREE.CatmullRomCurve3(points.map(([x, z]) => new THREE.Vector3(x, 0, z)), false, 'catmullrom', 0.35);
  const len = curve.getLength();
  if (len < 0.5) return null;
  const n = Math.max(8, Math.ceil(len / (opts.step || 0.9)));
  const pos = [], uv = [], idx = [];
  const sampler = opts.sampler || terrainHeight;
  const tile = opts.tile || 2.0, off = opts.offset ?? 0.055;
  let walked = 0, prev = null;
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const p = curve.getPoint(t), tan = curve.getTangent(t);
    const nx = -tan.z, nz = tan.x;
    if (prev) walked += p.distanceTo(prev);
    prev = p.clone();
    // Optional soft pointed ends so a short causeway melts into snow at its
    // thresholds instead of stopping as an exposed rectangular patch.
    const taperK = opts.taperEnds ? (0.12 + 0.88 * smooth(Math.min(1, Math.min(t, 1 - t) / 0.18))) : 1;
    for (const side of [-1, 1]) {
      const px = p.x + nx * side * width * 0.5 * taperK, pz = p.z + nz * side * width * 0.5 * taperK;
      const py = (opts.flatY !== undefined ? opts.flatY : sampler(px, pz)) + off;
      pos.push(px, py, pz);
      uv.push(side < 0 ? 0 : 1, walked / tile);
    }
    if (i < n) {
      const a = i * 2;
      idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  const isWater = opts.kind === 'water';
  const mat = isWater
    ? waterMaterial({ deep: opts.deep ?? 0x072b3c, shallow: opts.shallow ?? 0x2a8094, alpha: opts.opacity ?? 0.92, waveScale: opts.waveScale ?? 0.85, flow: opts.flow ?? 1.0, chop: 1.15, foam: 0.55 })
    : new THREE.MeshStandardMaterial({
      map: phase2GroundTexture(opts.kind || 'cobble'), roughness: opts.roughness ?? 0.9, metalness: opts.metalness ?? 0.0,
      color: opts.color ?? 0xffffff, transparent: opts.opacity !== undefined && opts.opacity < 1, opacity: opts.opacity ?? 1,
      depthWrite: !opts.opacity || opts.opacity >= 1, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
      side: THREE.DoubleSide,
    });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = name; mesh.receiveShadow = !isWater; if (isWater) mesh.renderOrder = 3;
  scene.add(mesh);
  return mesh;
}

function addTerrainPool(name, cx, cz, rx, rz, opts = {}) {
  // Terrain-conforming shallow pool/bog water sheet for the Phase 3 swamp.
  const rings = 7, segs = 32, pos = [], uv = [], idx = [];
  const sampler = opts.sampler || terrainHeight, off = opts.offset ?? 0.065;
  for (let i = 0; i <= rings; i++) {
    const rr = i / rings;
    for (let k = 0; k < segs; k++) {
      const a = k * Math.PI * 2 / segs;
      const wob = 1 + 0.07 * Math.sin(3 * a + 1.2) + 0.045 * Math.cos(5 * a - 0.4);
      const x = cx + Math.cos(a) * rx * rr * wob, z = cz + Math.sin(a) * rz * rr * wob;
      pos.push(x, sampler(x, z) + off - (i === rings ? 0.012 : 0.0), z);
      uv.push(0.5 + Math.cos(a) * rr * 0.46, 0.5 + Math.sin(a) * rr * 0.46);
    }
  }
  for (let i = 0; i < rings; i++) for (let k = 0; k < segs; k++) {
    const a = i * segs + k, b = i * segs + (k + 1) % segs, c = (i + 1) * segs + (k + 1) % segs, d = (i + 1) * segs + k;
    idx.push(a, d, b, b, d, c);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx); geo.computeVertexNormals();
  // Swamp pools share the living-water shader, tuned slower and greener so
  // they read as still peaty backwater instead of a flat painted sheet.
  const mat = waterMaterial({
    deep: 0x0b2627, shallow: 0x5b876d, alpha: opts.opacity ?? 0.9,
    waveScale: 0.62, flow: 0.28, chop: 0.55, foam: 0.16,
  });
  const mesh = new THREE.Mesh(geo, mat); mesh.name = name; mesh.receiveShadow = false; mesh.renderOrder = 3; scene.add(mesh);
  return mesh;
}

// Grass and wildflowers are scattered before the Phase 2 brook and swamp are
// built. Once those water shapes exist, part the instanced meadow cards inside
// the wet beds so no blades or flowers grow out of the brook, pool or lobe.
function clearMeadowVegetationFromWater() {
  const w = window.__phase2WaterClear;
  if (!w) return { grass: 0, flowers: 0 };
  const inWater = (x, z) => {
    if (w.brook && w.brook.length > 1 && nearestOnPolyline(x, z, w.brook).d < (w.brookWidth || 2.35) * 0.5 + 0.38) return true;
    for (const c of [w.swamp, w.lobe]) {
      if (!c) continue;
      const dx = (x - c.x) / c.rx, dz = (z - c.z) / c.rz;
      if (dx * dx + dz * dz < 1.04) return true;
    }
    return false;
  };
  const m = new THREE.Matrix4(), p = new THREE.Vector3();
  const cleared = { grass: 0, flowers: 0 };
  scene.traverse((o) => {
    if (!o.isInstancedMesh || !(o.userData.grass || o.userData.flowers)) return;
    let changed = false;
    for (let i = 0; i < o.count; i++) {
      m.fromArray(o.instanceMatrix.array, i * 16); p.setFromMatrixPosition(m);
      // Also wear a small trodden clearing around the fireside terrace so the
      // stone ring, logs and seated pair are readable instead of buried in
      // waist-high cards.
      // The fork signpost also gets a small swept clearance in the meadow wedge.
      const atFire = Math.hypot(p.x - FIRE_SITE.x, p.z - FIRE_SITE.z) < 5.4;
      const atSign = Math.hypot(p.x - 5, p.z - 62) < 2.9;
      if (!inWater(p.x, p.z) && !atFire && !atSign) continue;
      m.makeScale(0, 0, 0).setPosition(p);
      o.setMatrixAt(i, m); changed = true;
      cleared[o.userData.flowers ? 'flowers' : 'grass']++;
    }
    if (changed) o.instanceMatrix.needsUpdate = true;
  });
  window.__meadowWaterClearing = cleared;
  return cleared;
}

function plantAuthoredFirs(items, snowy, lod = false) {
  // Instanced authored conifers: one InstancedMesh per mesh/material in the
  // source GLB, so 300+ trees still cost only a handful of draw calls.
  if (!items.length) return false;
  const suffix = lod ? '_LOD' : '';
  const keys = (snowy ? ['Phase3_GrassFirB', 'Phase3_GrassFirA'] : ['Phase3_GrassFirA', 'Phase3_GrassFirB']).map((k) => k + suffix).filter((k) => MODELS[k]);
  if (!keys.length) return false;
  const buckets = keys.map(() => []);
  items.forEach((it, i) => buckets[i % keys.length].push(it));
  const tmp = new THREE.Matrix4(), world = new THREE.Matrix4(), rotM = new THREE.Matrix4(), rel = new THREE.Matrix4();
  buckets.forEach((bucket, bi) => {
    if (!bucket.length) return;
    const key = keys[bi], template = phase2TemplateClone(key), info = getAssetInfo(key);
    template.updateWorldMatrix(true, true);
    const invRoot = template.matrixWorld.clone().invert();
    const parts = [];
    template.traverse((o) => {
      if (!o.isMesh || !o.geometry) return;
      parts.push({ geo: o.geometry, mat: o.material, local: invRoot.clone().multiply(o.matrixWorld) });
    });
    const baseScale = snowy ? 0.72 : 0.86;
    const inst = parts.map((p) => {
      const im = new THREE.InstancedMesh(p.geo, p.mat, bucket.length);
      im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; scene.add(im); return im;
    });
    bucket.forEach((it, j) => {
      const scale = it.s * baseScale;
      const trunkR = Math.max(0.3, (snowy ? 0.40 : 0.42) * scale);
      const groundInfo = { min: { x: -trunkR, z: -trunkR }, max: { x: trunkR, z: trunkR }, cx: 0, cz: 0, hx: trunkR, hz: trunkR };
      const gs = sampleTerrainFootprint(it.x, it.z, 0, groundInfo, 'circle', 1);
      const baseY = gs.min - 0.10;
      rotM.makeRotationY(it.rot);
      world.makeScale(scale, scale, scale).premultiply(rotM).setPosition(it.x, baseY, it.z);
      parts.forEach((p, pi) => { tmp.multiplyMatrices(world, p.local); inst[pi].setMatrixAt(j, tmp); });
      const canopyR = Math.max(info.hx, info.hz) * scale * 0.84;
      const marker = new THREE.Object3D(); marker.position.set(it.x, baseY, it.z); marker.rotation.y = it.rot; marker.scale.setScalar(scale); marker.visible = false; scene.add(marker);
      const b = new THREE.Box3(new THREE.Vector3(it.x - canopyR, baseY + info.min.y * scale, it.z - canopyR), new THREE.Vector3(it.x + canopyR, baseY + info.max.y * scale, it.z + canopyR));
      const rec = envRegister({
        kind: snowy ? 'snow-fir' : 'fir', assetKey: key, zone: it.zone || zoneAt(it.x, it.z), root: marker, physics: 'static-solid', bounds: b,
        footprint: { shape: 'circle', x: it.x, z: it.z, r: canopyR * 0.92 },
        support: { type: 'terrain', mode: 'root-embed', supportY: gs.min, sampleCount: gs.count, terrainMin: gs.min, terrainMax: gs.max, relief: gs.relief },
        placement: { x: it.x, z: it.z, scale, rot: it.rot, variant: bi, instanceIndex: j, baseY, phase3: true },
      });
      rec.qa.ground = { contactKind: 'root', contactPlaneY: baseY, gapMax: 0, penetrationMax: gs.max - baseY, relief: gs.relief, sampleCount: gs.count, sampleRadius: trunkR, allowedGap: 0.02, allowedPenetration: 1.05 * scale };
      const c = addCircleCollider(it.x, it.z, trunkR, baseY - 0.4, b.max.y, snowy ? 'snow fir' : 'fir');
      if (c) { c.envId = rec.id; rec.colliderIds.push(c.id); }
      rec.phase3 = { key, tag: 'authored conifer replacement', authored: true };
    });
    inst.forEach((im) => { im.instanceMatrix.needsUpdate = true; });
  });
  return true;
}

function addInstancedAuthored(parent, key, instances, opts = {}) {
  // Instanced authored module (e.g. 50+ curtain-wall bays). One draw per
  // source mesh/material instead of one full clone per bay, so the detailed
  // walls cost tens of draw calls while preserving every authored vertex.
  if (!instances.length || !MODELS[key]) return null;
  const template = phase2TemplateClone(key);
  template.updateWorldMatrix(true, true);
  const invRoot = template.matrixWorld.clone().invert();
  const parts = [];
  template.traverse((o) => {
    if (o.isMesh && o.geometry) parts.push({ geo: o.geometry, mat: o.material, local: invRoot.clone().multiply(o.matrixWorld) });
  });
  const ims = parts.map((p) => {
    const im = new THREE.InstancedMesh(p.geo, p.mat, instances.length);
    im.castShadow = opts.castShadow !== false; im.receiveShadow = true; im.frustumCulled = false;
    parent.add(im); return im;
  });
  const tmp = new THREE.Matrix4(), wm = new THREE.Matrix4(), rot = new THREE.Matrix4();
  instances.forEach((it, j) => {
    const s = it.s ?? 1;
    rot.makeRotationY(it.rot); wm.makeScale(s, s, s).premultiply(rot).setPosition(it.x, it.y, it.z);
    parts.forEach((p, pi) => { tmp.multiplyMatrices(wm, p.local); ims[pi].setMatrixAt(j, tmp); });
  });
  ims.forEach((im) => { im.instanceMatrix.needsUpdate = true; });
  return { key, instances: instances.length, drawParts: ims.length };
}

function registerPhase2GLB(key, x, z, ry, opts = {}) {
  const src = MODELS[key];
  const info = getAssetInfo(key);
  if (!src || !info) return null;
  const scale = opts.scale ?? 1;
  const shape = opts.shape || 'circle';
  const sampler = opts.sampler || terrainHeight;
  // When a root/trunk disk radius is supplied, sample contact only over that
  // disk (not the full canopy bounding box) so wide trees on slopes are judged
  // by their actual root contact, matching the qa.ground sampleRadius contract.
  const sampleInfo = opts.sampleRadius ? {
    min: { x: -opts.sampleRadius / scale, z: -opts.sampleRadius / scale },
    max: { x: opts.sampleRadius / scale, z: opts.sampleRadius / scale },
    cx: 0, cz: 0, hx: opts.sampleRadius / scale, hz: opts.sampleRadius / scale,
  } : info;
  const st = sampleTerrainFootprint(x, z, ry, sampleInfo, shape, scale, sampler);
  const mode = opts.mode || 'foundation';
  const supportY = opts.supportY !== undefined ? opts.supportY : (mode === 'center' ? st.center : st.max);
  const embed = opts.embed ?? 0;
  const anchorPivot = opts.anchorPivot === true;
  const baseY = opts.baseY !== undefined ? opts.baseY : supportY - (anchorPivot ? 0 : info.min.y * scale) - embed;
  const contactPlaneY = opts.contactPlaneY !== undefined ? opts.contactPlaneY : (anchorPivot ? supportY - embed : supportY - embed);
  let fp;
  if (opts.footprint) fp = { ...opts.footprint, x, z };
  else if (shape === 'obb') fp = { shape: 'obb', x, z, hx: opts.hx ?? info.hx * scale * 0.95, hz: opts.hz ?? info.hz * scale * 0.95, rot: ry };
  else fp = { shape: 'circle', x, z, r: opts.radius ?? Math.max(info.hx, info.hz) * scale * 0.90, rot: ry };
  const root = src.clone(true);
  root.position.set(x, baseY, z); root.rotation.y = ry; root.scale.setScalar(scale);
  celify(root); root.name = `phase2:${key}:${x.toFixed(1)},${z.toFixed(1)}`;
  scene.add(root);
  root.updateWorldMatrix(true, true);
  const bounds = computeWorldBounds(root);
  const physics = opts.physics || 'static-solid';
  const rec = envRegister({
    root, kind: opts.kind || key, assetKey: key, zone: opts.zone || zoneAt(x, z), physics,
    bounds, footprint: fp,
    support: {
      type: opts.supportType || (opts.sampler ? 'district-floor' : 'terrain'), mode, supportY,
      terrainMin: +st.min.toFixed(3), terrainMax: +st.max.toFixed(3), relief: +st.relief.toFixed(3), sampleCount: st.count,
    },
    placement: { x, z, ry, scale, baseY, phase2: true, ...(opts.placement || {}) },
  });
  if (physics === 'static-solid' && opts.collider !== 'none') {
    let col;
    if (shape === 'obb') col = addBoxCollider(x, z, fp.hx * (opts.colliderFactor ?? 0.92), fp.hz * (opts.colliderFactor ?? 0.92), ry, bounds.min.y - 0.3, bounds.max.y + 0.15, opts.label || ('phase2:' + (opts.kind || key)));
    else col = addCircleCollider(fp.x, fp.z, fp.r * (opts.colliderFactor ?? 0.90), bounds.min.y - 0.3, bounds.max.y + 0.15, opts.label || ('phase2:' + (opts.kind || key)));
    if (col) { col.envId = rec.id; rec.colliderIds.push(col.id); }
  }
  const allowedGap = opts.allowedGap !== undefined ? opts.allowedGap : Math.min(st.relief, opts.maxAllowedGap ?? 0.35);
  const gapMax = Math.max(0, contactPlaneY - st.min), penMax = Math.max(0, st.max - contactPlaneY);
  rec.qa.ground = {
    contactKind: opts.contactKind || 'foundation', contactPlaneY, gapMax, penetrationMax: penMax, relief: st.relief, sampleCount: st.count,
    allowedGap, allowedPenetration: opts.allowedPenetration ?? Math.max(0.1, embed + 0.12),
    ...(opts.sampleRadius ? { sampleRadius: opts.sampleRadius } : {}),
  };
  rec.phase2 = { key, tag: opts.tag || '', authored: true, triangles: getAssetStats(key) };
  return rec;
}

function registerPhase2Bridge(key, x, z, ry, opts = {}) {
  // Authored arch bridge: walk support follows the actual modelled deck height
  // curve, sampled into linked ramp strips for QA/gameplay, with raised side
  // rails as colliders. `heightAt(localX)` is relative to the asset origin.
  const src = MODELS[key], info = getAssetInfo(key);
  if (!src || !info) return null;
  const scale = opts.scale ?? 1;
  const baseY = opts.baseY ?? terrainHeight(x, z) - info.min.y * scale - (opts.embed ?? 0.05);
  const root = src.clone(true);
  root.position.set(x, baseY, z); root.rotation.y = ry; root.scale.setScalar(scale);
  celify(root); root.name = `phase2:${key}:${x.toFixed(1)},${z.toFixed(1)}`;
  scene.add(root); root.updateWorldMatrix(true, true);
  const bounds = computeWorldBounds(root);
  const halfLen = opts.halfLen, halfWidth = opts.halfWidth;
  const walkHalfLen = opts.walkHalfLen ?? halfLen, railHalfLen = opts.railHalfLen ?? halfLen;
  const heightAt = opts.heightAt || ((lx) => {
    const t = Math.max(0, Math.min(1, 1 - Math.abs(lx) / halfLen));
    return (opts.yEnd ?? 0.3) + ((opts.yCrown ?? 1.3) - (opts.yEnd ?? 0.3)) * t;
  });
  const endH = heightAt(-walkHalfLen), crownH = heightAt(0);
  const c = Math.cos(ry), s = Math.sin(ry);
  const rails = [];
  for (const side of [-1, 1]) {
    const lz = side * (halfWidth + (opts.railOffset ?? 0.20));
    const col = addBoxCollider(x + s * lz, z + c * lz, railHalfLen, opts.railThickness ?? 0.18, ry, baseY - 1.2, bounds.max.y + 0.2, 'phase2 bridge rail');
    if (col) rails.push(col.id);
  }
  const rec = envRegister({
    root, kind: opts.kind || key, assetKey: key, zone: opts.zone || zoneAt(x, z), physics: 'static-solid', complex: true,
    bounds, footprint: { shape: 'obb', x, z, hx: opts.footprintHalfLen ?? (walkHalfLen + 0.45), hz: Math.max(halfWidth + 0.45, info.hz * scale * 0.86), rot: ry },
    colliderIds: rails, support: { type: opts.supportType || 'authored-bridge', mode: 'ramp-arch', supportY: baseY + endH, baseY },
    placement: { x, z, ry, scale, baseY, halfLen, walkHalfLen, railHalfLen, halfWidth, heightProfile: opts.profile || 'custom', phase2: true, ...(opts.placement || {}) },
  });
  for (const id of rails) { const col = colliders.find((cc) => cc.id === id); if (col) col.envId = rec.id; }
  PHASE2_BRIDGES.push({ id: rec.id, x, z, rot: ry, halfLen: walkHalfLen, halfWidth, baseY, heightAt });
  const nSeg = opts.rampSegments ?? 10, step = (2 * walkHalfLen) / nSeg;
  for (let k = 0; k < nSeg; k++) {
    const lx0 = -walkHalfLen + k * step, lx1 = lx0 + step;
    registerWalkableSurface('phase2:' + key + ':seg' + k, 'phase2-bridge', rec.id,
      [x + c * lx0, z - s * lx0], [x + c * lx1, z - s * lx1], halfWidth, 'ramp', baseY + heightAt(lx0), baseY + heightAt(lx1));
  }
  rec.phase2 = { key, tag: opts.tag || 'authored bridge', authored: true, triangles: getAssetStats(key) };
  rec.qa.bridge = {
    profile: opts.profile || 'custom', clearWidth: halfWidth * 2, walkRun: walkHalfLen * 2, railRun: railHalfLen * 2,
    endY: baseY + endH, crownY: baseY + crownH, rampSegments: nSeg,
  };
  return rec;
}

const PHASE2_COTTAGE_KEYS = ['Phase2_GrassCottageA', 'Phase2_GrassCottageB', 'Phase2_GrassCottageC', 'Phase2_GrassCottageD'];
const PHASE2_CANDY_TOWNHOUSES = ['Phase2_CandyTownhouseA', 'Phase2_CandyTownhouseB', 'Phase2_CandyTownhouseC', 'Phase2_CandyTownhouseD', 'Phase3_CandyHouseE', 'Phase3_CandyHouseF', 'Phase3_CandyHouseG', 'Phase3_CandyHouseH'];
const PHASE2_TEMPLATES = {};
function phase2TemplateClone(key) {
  // Repeated scatter (trees, crystals, lamps) shares one prepared geometry +
  // material set per asset; clones share those GPU objects, while placement
  // transforms stay independent.
  if (!PHASE2_TEMPLATES[key]) {
    const t = MODELS[key].clone(true);
    t.position.set(0, 0, 0); t.rotation.set(0, 0, 0); t.scale.setScalar(1);
    celify(t);
    PHASE2_TEMPLATES[key] = t;
  }
  return PHASE2_TEMPLATES[key];
}

// Replace the generic hamlet cottages with authored Phase 2 variants wherever
// the authored foundation is deep enough for the site's terrain relief and the
// exact variant footprint is clear of every previously registered object.
function phase2CottageAt(key, x, z, ry, w, d, h) {
  const src = MODELS[key], info = getAssetInfo(key);
  if (!src || !info) return null;
  const hx = Math.max(w * 0.5 + 0.25, info.hx * 0.78), hz = Math.max(d * 0.5 + 0.25, info.hz * 0.78);
  const fp = { shape: 'obb', x, z, hx, hz, rot: ry };
  if (!clearPlacement(fp, { margin: 0.03, path: false, full: true }).ok) return null;
  const fpInfo = { min: { x: -hx, z: -hz }, max: { x: hx, z: hz }, cx: 0, cz: 0, hx, hz };
  const tStats = sampleTerrainFootprint(x, z, ry, fpInfo, 'rect', 1);
  const supportY = tStats.max;
  const skirt = -info.min.y;
  if (supportY - skirt > tStats.min + 0.05) return null;
  rnd(); rnd(); // match the two palette draws made by the generated cottage path
  const g = new THREE.Group();
  g.position.set(x, supportY, z); g.rotation.y = ry;
  const model = celify(src.clone(true)); model.name = key + '_root';
  g.add(model); scene.add(g);
  const rec = envRegister({
    kind: 'cottage', zone: zoneAt(x, z), root: g, physics: 'static-solid', assetKey: key,
    footprint: fp, bounds: computeWorldBounds(g),
    support: {
      type: 'terrain', mode: 'foundation', supportY,
      terrainMin: +tStats.min.toFixed(3), terrainMax: +tStats.max.toFixed(3), terrainMedian: +tStats.median.toFixed(3),
      relief: +tStats.relief.toFixed(3), sampleCount: tStats.count,
    },
    placement: { x, z, ry, w, d, h, originY: supportY, phase2: true, asset: key + '.glb' },
  });
  rec.qa.foundation = {
    wallBaseY: supportY, footingTopY: supportY, footingBottomY: supportY + info.min.y,
    terrainMin: tStats.min, terrainMax: tStats.max, terrainMedian: tStats.median, relief: tStats.relief,
    terrainSamples: tStats.count, authoredSkirtDepth: skirt,
  };
  const c = addBoxCollider(x, z, hx, hz, ry, supportY - 1.5, rec.bounds.max.y + 0.2, 'cottage');
  if (c) { c.envId = rec.id; rec.colliderIds.push(c.id); }
  rec.phase2 = { key, tag: 'village cottage replacement', authored: true, triangles: getAssetStats(key) };
  return g;
}

// ---------------------------------------------------------------------------
// The hill, built around the real Baku treehouse model
// ---------------------------------------------------------------------------
function buildTreehouseReal() {
  const baseY = terrainHeight(0, 0);
  const th = MODELS.treehouse;
  if (th) {
    const m = celify(th.clone(true));
    // Seat from the actual modelled stair foot, not the bounding-box minimum:
    // local stair entry is (4.92, 7.30, 0) in the measured treehouse frame.
    // Its world position under TH_SCALE/TH_YAW is made flush with terrain.
    m.scale.setScalar(TH_SCALE);
    m.rotation.y = TH_YAW;
    const cs0 = Math.cos(TH_YAW), sn0 = Math.sin(TH_YAW);
    const footX = cs0 * 4.92 * TH_SCALE + sn0 * 7.30 * TH_SCALE;
    const footZ = -sn0 * 4.92 * TH_SCALE + cs0 * 7.30 * TH_SCALE;
    const terrainAtFoot = terrainHeight(footX, footZ);
    m.position.set(0, terrainAtFoot - 0.02, 0);
    scene.add(m);

    // Fuller canopy pass. The authored crown consists of a handful of coarse
    // faceted blobs skewered on bare stubs. A previous pass hid them under 62
    // large smooth spheres, which traded faceting for a balloon-like silhouette.
    // Instead, keep a small set of dark interior masses for volume and cover
    // the crown with thousands of instanced, alpha-cut leaf sprays. The sprays
    // break the silhouette into real foliage, catch the low sun on their
    // outward-facing cards and still cost only two triangles apiece.
    {
      const crng = mulberry32(0x7EEA05E);
      const CR = (a, b) => a + (b - a) * crng();
      const leafGeo = new THREE.SphereGeometry(1, 12, 9);
      const lp = leafGeo.attributes.position;
      for (let i = 0; i < lp.count; i++) {
        const x = lp.getX(i), y = lp.getY(i), z = lp.getZ(i);
        const wob = 1 + 0.075 * Math.sin(x * 4.1 + y * 3.3 + z * 2.7) + 0.045 * Math.sin(x * 7.3 - z * 6.1 + y * 5.2);
        lp.setXYZ(i, x * wob, y * wob, z * wob);
      }
      leafGeo.computeVertexNormals();

      // Greyscale leaf-spray sprite (tinted per instance). A twig with paired
      // pointed leaves, midribs and subtle shading reads as foliage rather than
      // as a green rectangle, while alphaTest keeps the cutout crisp at range.
      //
      // The colour and coverage are painted on separate canvases and packed
      // into a DataTexture. With an ordinary transparent CanvasTexture, mipmaps
      // average the transparent black background into the leaf RGB; at hill
      // distance that turned every spray into a near-black silhouette. Keeping
      // full leaf colour under transparent texels means distant mips stay the
      // right green.
      const sprayCv = document.createElement('canvas');
      const maskCv = document.createElement('canvas');
      sprayCv.width = maskCv.width = 256;
      sprayCv.height = maskCv.height = 256;
      const sctx = sprayCv.getContext('2d');
      const mctx = maskCv.getContext('2d');
      sctx.fillStyle = 'rgb(218,218,218)'; sctx.fillRect(0, 0, 256, 256);
      const drawLeaf = (ctx, mask, x, y, len, wid, ang, tone) => {
        ctx.save();
        ctx.translate(x, y); ctx.rotate(ang);
        if (mask) {
          ctx.fillStyle = '#ffffff';
        } else {
          const g = ctx.createLinearGradient(-wid, 0, wid, 0);
          g.addColorStop(0, `rgb(${tone - 42},${tone - 42},${tone - 42})`);
          g.addColorStop(0.48, `rgb(${tone},${tone},${tone})`);
          g.addColorStop(1, `rgb(${tone - 26},${tone - 26},${tone - 26})`);
          ctx.fillStyle = g;
        }
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.bezierCurveTo(wid, -len * 0.26, wid * 0.74, -len * 0.72, 0, -len);
        ctx.bezierCurveTo(-wid * 0.74, -len * 0.72, -wid, -len * 0.26, 0, 0);
        ctx.closePath(); ctx.fill();
        if (!mask) {
          ctx.strokeStyle = `rgba(${tone - 96},${tone - 96},${tone - 96},0.72)`;
          ctx.lineWidth = 2.1; ctx.beginPath(); ctx.moveTo(0, -3); ctx.lineTo(0, -len + 5); ctx.stroke();
          ctx.lineWidth = 1.1;
          for (let k = 1; k < 5; k++) {
            const yy = -len * (0.15 + k * 0.16);
            ctx.beginPath(); ctx.moveTo(0, yy); ctx.lineTo(wid * 0.55, yy - len * 0.075);
            ctx.moveTo(0, yy); ctx.lineTo(-wid * 0.55, yy - len * 0.075); ctx.stroke();
          }
        }
        ctx.restore();
      };
      const drawTwig = (ctx, mask) => {
        ctx.strokeStyle = mask ? '#ffffff' : 'rgb(92,82,62)';
        ctx.lineWidth = 5; ctx.lineCap = 'round';
        ctx.beginPath(); ctx.moveTo(128, 252); ctx.quadraticCurveTo(120, 148, 130, 42); ctx.stroke();
      };
      drawTwig(sctx, false); drawTwig(mctx, true);
      const sprayLeaves = [
        [128, 234, 62, 20, -1.08], [126, 228, 66, 20, 0.94],
        [125, 194, 74, 23, -1.02], [126, 188, 72, 23, 1.05],
        [125, 150, 78, 24, -0.95], [128, 145, 78, 24, 0.90],
        [126, 108, 72, 22, -0.82], [130, 102, 70, 22, 0.76],
        [128, 72, 56, 18, -0.55], [130, 68, 54, 18, 0.48],
        [129, 44, 48, 15, 0.04],
      ];
      sprayLeaves.forEach((a, i) => {
        const tone = 196 + (i % 3) * 17;
        drawLeaf(sctx, false, a[0], a[1], a[2], a[3], a[4], tone);
        drawLeaf(mctx, true, a[0], a[1], a[2], a[3], a[4], tone);
      });
      const srgb = sctx.getImageData(0, 0, 256, 256).data;
      const malpha = mctx.getImageData(0, 0, 256, 256).data;
      const sprayPixels = new Uint8Array(256 * 256 * 4);
      for (let y = 0; y < 256; y++) {
        for (let x = 0; x < 256; x++) {
          const si = (y * 256 + x) * 4;
          // DataTexture origin is bottom-left; flip so the twig grows upward.
          const di = ((255 - y) * 256 + x) * 4;
          sprayPixels[di] = srgb[si]; sprayPixels[di + 1] = srgb[si + 1];
          sprayPixels[di + 2] = srgb[si + 2]; sprayPixels[di + 3] = malpha[si + 3];
        }
      }
      const sprayTex = new THREE.DataTexture(sprayPixels, 256, 256, THREE.RGBAFormat);
      sprayTex.colorSpace = THREE.SRGBColorSpace;
      sprayTex.generateMipmaps = true;
      sprayTex.minFilter = THREE.LinearMipmapLinearFilter;
      sprayTex.magFilter = THREE.LinearFilter;
      sprayTex.wrapS = sprayTex.wrapT = THREE.ClampToEdgeWrapping;
      sprayTex.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
      sprayTex.needsUpdate = true;
      const sprayGeo = new THREE.PlaneGeometry(1, 1);
      const sprayMat = new THREE.MeshStandardMaterial({
        map: sprayTex, color: 0xffffff, alphaTest: 0.36, side: THREE.DoubleSide,
        roughness: 0.9, metalness: 0, envMapIntensity: 0.3,
        // A faint warm-green fill stands in for sunlight transmitted through
        // thin leaves: the camera-facing side of the crown is backlit at dusk
        // and would otherwise collapse to a near-black mass.
        emissive: 0x1c3a1a, emissiveIntensity: 0.7,
      });

      const leafMats = [0x2c5230, 0x376335, 0x44743b].map((c) => new THREE.MeshStandardMaterial({
        color: c, roughness: 0.94, metalness: 0, envMapIntensity: 0.22,
      }));
      const canopy = new THREE.Group(); canopy.name = 'treehouse_replace_canopy';
      const centre = new THREE.Vector3(8.2, 53.2, 0.3);
      // Dark inner masses only hint at depth between the sprays; they no longer
      // define the silhouette.
      for (let i = 0; i < 26; i++) {
        const u = CR(-0.82, 0.88), ang = CR(0, Math.PI * 2), rad = CR(0.42, 0.76);
        const sq = Math.sqrt(Math.max(0, 1 - u * u));
        const px = centre.x + Math.cos(ang) * sq * 9.2 * rad;
        const pz = centre.z + Math.sin(ang) * sq * 6.3 * rad;
        const py = centre.y + u * 5.0 * rad - 0.6;
        const cl = new THREE.Mesh(leafGeo, leafMats[i % leafMats.length]);
        const s = CR(1.0, 1.75);
        cl.position.set(px, py, pz);
        cl.scale.set(s * CR(0.95, 1.2), s * CR(0.68, 0.9), s * CR(0.95, 1.2));
        cl.rotation.set(CR(-0.3, 0.3), CR(0, Math.PI * 2), CR(-0.3, 0.3));
        cl.castShadow = true; cl.receiveShadow = true;
        canopy.add(cl);
      }

      const sprayCount = 6400;
      const sprays = new THREE.InstancedMesh(sprayGeo, sprayMat, sprayCount);
      sprays.name = 'treehouse_canopy_leaf_sprays';
      sprays.frustumCulled = false;
      const tints = [0x5f8a59, 0x6d9a60, 0x7ca96c, 0x8ab678, 0x9ac086, 0xabc992, 0xbdd09c, 0xcfc992];
      const sm = new THREE.Matrix4(), sqQ = new THREE.Quaternion(), sqE = new THREE.Euler();
      const spos = new THREE.Vector3(), sscale = new THREE.Vector3(), sNormal = new THREE.Vector3();
      const zAxis = new THREE.Vector3(0, 0, 1), scolor = new THREE.Color();
      for (let i = 0; i < sprayCount; i++) {
        // Slightly flattened ellipsoid shell, with a wider drooping skirt and
        // gaps that let the dark core and a few branches show through.
        const u = CR(-0.94, 1), ang = CR(0, Math.PI * 2), rad = Math.pow(CR(0.72, 1.1), 0.72);
        const sq = Math.sqrt(Math.max(0, 1 - u * u));
        const ex = Math.cos(ang) * sq, ez = Math.sin(ang) * sq;
        const R = CR(0.94, 1.08);
        const px = centre.x + ex * 10.9 * rad * R;
        const pz = centre.z + ez * 7.35 * rad * R;
        const py = centre.y + u * 5.55 * rad * R + CR(-0.45, 0.45) - (u < 0 ? 0.35 : 0);
        // Face mostly outward from the crown centre, with much random roll and
        // tilt so the sun catches individual sprays at different angles.
        sNormal.set(ex * 0.95 + CR(-0.42, 0.42), u * 0.86 + CR(-0.36, 0.4), ez * 0.95 + CR(-0.42, 0.42)).normalize();
        sqQ.setFromUnitVectors(zAxis, sNormal);
        sqE.set(0, 0, CR(0, Math.PI * 2));
        sqQ.multiply(new THREE.Quaternion().setFromEuler(sqE));
        const sc = CR(1.22, 2.2);
        sscale.set(sc * CR(0.86, 1.18), sc * CR(0.86, 1.12), sc);
        spos.set(px, py, pz);
        sm.compose(spos, sqQ, sscale);
        sprays.setMatrixAt(i, sm);
        // Cool, darker greens on the underside/inner shell; warmer olive-gold
        // on the sunlit upper rim.
        const sunSide = Math.max(0, u * 0.62 + (-ex * 0.38 - ez * 0.3) * 0.45 + CR(-0.22, 0.22));
        const ti = Math.max(0, Math.min(tints.length - 1, Math.floor(sunSide * tints.length + CR(-0.8, 1.3))));
        scolor.setHex(tints[ti]).offsetHSL(CR(-0.012, 0.012), CR(-0.03, 0.03), CR(-0.025, 0.025));
        sprays.setColorAt(i, scolor);
      }
      sprays.instanceMatrix.needsUpdate = true;
      sprays.instanceColor.needsUpdate = true;
      // The dark core masses cast the crown's ground shadow. The thin sprays
      // stay out of the shadow pass, where thousands of alpha cards would cost
      // more than the soft foliage shadow they would add.
      sprays.castShadow = false; sprays.receiveShadow = false;
      canopy.add(sprays);
      scene.add(canopy);
    }

    treehouseInfo = { x: m.position.x, y: m.position.y, z: m.position.z, scale: TH_SCALE, yaw: TH_YAW };
    const cs = Math.cos(TH_YAW), sn = Math.sin(TH_YAW);
    const toW = (lx, lz) => {
      const wx = lx * TH_SCALE, wz = lz * TH_SCALE;
      return [m.position.x + cs * wx + sn * wz, m.position.z - sn * wx + cs * wz];
    };
    // solid trunk; the house itself is an OBB from deck height upward so the
    // visitor can still walk under the balcony.
    const trunkCol = addCircleCollider(0, 0, 5.2, baseY - 5, m.position.y + 16.1 * TH_SCALE, 'treehouse trunk');
    // The root flare spreads well beyond the 5.2 m core. A wide, low collider
    // covers just the ground-floor root bowl (up to stair-feet height) so a
    // first-person camera can never enter the dark bark geometry, while every
    // elevated stair/deck route stays above its top and remains walkable.
    const rootCol = addCircleCollider(0, 0, 22.0, baseY - 5, baseY + 2.4, 'treehouse root flare');
    // Ground walkers are kept outside the whole root/underside apron; a walker
    // actually standing on a registered stair/deck surface bypasses this one
    // flare collider (see resolveHorizontal) so every route stays open.
    rootCol.treehouseFlare = true;
    const [hxw, hzw] = toW(-0.425, 1.275);
    const houseCol = addBoxCollider(
      hxw, hzw, 4.475 * TH_SCALE, 3.575 * TH_SCALE, TH_YAW,
      m.position.y + 4.30 * TH_SCALE, m.position.y + 10.0 * TH_SCALE, 'treehouse house'
    );
    const thRec = envRegister({
      kind: 'treehouse', assetKey: 'treehouse', zone: 'hill', root: m, physics: 'static-solid',
      footprint: { shape: 'circle', x: 0, z: 0, r: 13.5 },
      support: { type: 'terrain', mode: 'stairs-foot', supportY: terrainAtFoot, foot: [footX, terrainAtFoot, footZ] },
      placement: { x: 0, z: 0, scale: TH_SCALE, yaw: TH_YAW, stairFootWorld: [footX, m.position.y, footZ] },
    });
    thRec.colliderIds.push(trunkCol.id, houseCol.id, rootCol.id);
    trunkCol.envId = thRec.id; houseCol.envId = thRec.id; rootCol.envId = thRec.id;
    thRec.qa.stairFoot = { world: [footX, m.position.y, footZ], terrain: terrainAtFoot, gap: m.position.y - terrainAtFoot };
    // The GLB contains the modelled stair/bridge/lookout geometry; these
    // surfaces are the matching walkable supports (not solid colliders).
    const W2 = (lx, lz) => toW(lx, lz);
    registerWalkableSurface('treehouse:stair-A', 'treehouse', thRec.id, W2(1.42, 7.3), W2(4.92, 7.3), 1.15, 'ramp', m.position.y + 1.43 * TH_SCALE, m.position.y);
    registerWalkableSurface('treehouse:stair-B', 'treehouse', thRec.id, W2(-3.86, 7.3), W2(0.14, 7.3), 1.15, 'ramp', m.position.y + 2.87 * TH_SCALE, m.position.y + 1.43 * TH_SCALE);
    registerWalkableSurface('treehouse:stair-C', 'treehouse', thRec.id, W2(-3.86, 7.3), W2(0.38, 7.3), 1.15, 'ramp', m.position.y + 2.87 * TH_SCALE, m.position.y + 4.30 * TH_SCALE);
    registerWalkableSurface('treehouse:balcony', 'treehouse', thRec.id, W2(-5.32, 5.52), W2(5.02, 5.52), 1.14 * TH_SCALE, 'platform', m.position.y + 4.30 * TH_SCALE, m.position.y + 4.30 * TH_SCALE);
    registerWalkableSurface('treehouse:bridge', 'treehouse', thRec.id, W2(4.87, 6.62), W2(8.22, 1.86), 0.64 * TH_SCALE, 'rope-bridge', m.position.y + 4.30 * TH_SCALE, m.position.y + 4.83 * TH_SCALE);
    registerWalkableSurface('treehouse:lookout', 'treehouse', thRec.id, W2(9.7, 0.40), W2(9.7, 3.20), 1.6 * TH_SCALE, 'platform', m.position.y + 4.86 * TH_SCALE, m.position.y + 4.86 * TH_SCALE);
  }
  // Firepit terrace, hamlet, woodland. The terrace is cut into the hill by
  // terrainHeight(), so stones, fire, logs and the seated pair all share one
  // physical datum instead of inheriting 2.8 m of slope relief.
  const fx = FIRE_SITE.x, fz = FIRE_SITE.z;
  const fireY = FIRE_SITE.y;
  const g = new THREE.Group();
  g.position.set(0, fireY, 0);
  scene.add(g);
  if (MODELS.Phase3_GrassRockA) {
    // Phase 3: carry the authored chipped-boulder/moss language into the
    // fireside ring too (replaces the old 12 smooth spheres by instancing).
    const ringInst = [];
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2 + (i % 3) * 0.045;
      ringInst.push({ x: fx + Math.cos(a) * 2.86, y: 0.08, z: fz + Math.sin(a) * 2.80, rot: -a + 0.35 + (i % 4) * 0.5, s: 0.34 + (i % 3) * 0.025 });
    }
    addInstancedAuthored(g, 'Phase3_GrassRockA', ringInst);
  } else {
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      const s = new THREE.Mesh(G.sphere, toon(C.rock));
      s.position.set(fx + Math.cos(a) * 2.8, 0.22, fz + Math.sin(a) * 2.8);
      s.scale.setScalar(0.58);
      s.castShadow = true;
      ink(s, 0.05);
      g.add(s);
    }
  }
  // Procedural flame tongues. Each crossed card runs a small turbulent shader:
  // two scrolling fbm fields bend the plume, carve holes that rise and vanish,
  // and ramp from a white-gold root through amber to a transparent red tip.
  // This replaces the old opaque painted teardrops, which read as yellow
  // cut-outs rather than fire.
  const flameMaterial = (seed) => new THREE.ShaderMaterial({
    uniforms: {
      uTime: { value: 0 }, uPhase: { value: seed * 9.17 }, uSeed: { value: seed },
    },
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide, toneMapped: false,
    vertexShader: `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
    fragmentShader: `
      precision highp float;
      varying vec2 vUv;
      uniform float uTime, uPhase, uSeed;
      float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float noise(vec2 p) {
        vec2 i = floor(p), f = fract(p);
        f = f * f * (3.0 - 2.0 * f);
        return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
                   mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
      }
      float fbm(vec2 p) {
        float v = 0.0, a = 0.52;
        for (int i = 0; i < 4; i++) { v += a * noise(p); p = p * 2.07 + vec2(7.3, 3.1); a *= 0.5; }
        return v;
      }
      void main() {
        vec2 uv = vUv;
        float y = uv.y;
        float t = uTime * 1.55 + uPhase;
        // The plume bends with low-frequency turbulence that is strongest at
        // the tip; flames lean and recover instead of pulsing symmetrically.
        float bend = fbm(vec2(y * 2.3 - t * 0.42 + uSeed * 13.0, uSeed * 7.0 + t * 0.16)) - 0.5;
        float x = (uv.x - 0.5) * 2.0 - bend * (0.24 + y * 0.78);
        // Teardrop envelope: broad at the burning base, pinched, then tapered.
        float w = mix(0.70, 0.03, smoothstep(0.02, 0.98, y)) * (0.88 + 0.12 * sin(y * 5.2 + uSeed * 4.0));
        w *= smoothstep(0.0, 0.085, y);
        float d = abs(x) / max(w, 0.001);
        float body = smoothstep(1.0, 0.18, d);
        // Upward-warped turbulence eats holes into the upper plume and makes
        // the lower body lick and flicker.
        float n = fbm(vec2(x * 2.35 + uSeed * 3.1, y * 3.6 - t * 2.55));
        float fine = fbm(vec2(x * 5.2 - uSeed * 9.0, y * 7.4 - t * 4.1));
        float flame = body + (n - 0.5) * (0.30 + y * 0.85) + (fine - 0.5) * 0.22;
        float alpha = smoothstep(0.14, 0.80, flame);
        alpha *= smoothstep(0.0, 0.055, y) * smoothstep(1.0, 0.72, y);
        // Hot core is bright and pale; outer edges and tongues cool to orange
        // and deep cherry. The bloom pass picks up only the hottest root.
        float heat = smoothstep(0.30, 1.0, flame) * smoothstep(0.72, 0.12, y);
        vec3 deep = vec3(0.82, 0.10, 0.008);
        vec3 amber = vec3(0.98, 0.36, 0.03);
        vec3 gold = vec3(1.0, 0.66, 0.18);
        vec3 col = mix(deep, amber, smoothstep(0.16, 0.56, heat));
        col = mix(col, gold, smoothstep(0.68, 1.0, heat));
        col *= 0.84 + 0.34 * heat;
        gl_FragColor = vec4(col * alpha, alpha * 0.82);
      }`,
  });
  const flameGroup = new THREE.Group();
  flameGroup.position.set(fx, 0.35, fz);
  // A ring of smaller licked tongues around two taller central plumes, kept
  // at character scale so the fire never towers over the people beside it.
  for (let i = 0; i < 11; i++) {
    const central = i < 2;
    const w = central ? rr(1.02, 1.25) : rr(0.64, 0.98);
    const h = central ? rr(1.7, 2.02) : rr(0.84, 1.5);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), flameMaterial(i * 0.173 + 0.07));
    const a = i < 2 ? i * 2.1 : rnd() * Math.PI * 2;
    const radius = central ? 0 : rr(0.16, 0.62);
    m.position.set(Math.cos(a) * radius, h * 0.5 - 0.06, Math.sin(a) * radius);
    m.rotation.y = rnd() * Math.PI;
    m.userData.phase = rnd() * Math.PI * 2;
    m.userData.baseH = h;
    m.userData.baseX = m.position.x;
    m.userData.baseY = m.position.y;
    flameGroup.add(m);
  }
  g.add(flameGroup);
  life.flames = flameGroup;
  life.flame = flameGroup;
  // Soft woodsmoke: normal-blended billboards that rise, spread and thin out
  // above the flame tips. They are deliberately low-contrast so they read as
  // drifting smoke against both the bright sky and the dark tree crown.
  const smokeCv = document.createElement('canvas');
  smokeCv.width = smokeCv.height = 128;
  const smctx = smokeCv.getContext('2d');
  const smgrad = smctx.createRadialGradient(64, 64, 3, 64, 64, 62);
  smgrad.addColorStop(0, 'rgba(220,214,208,0.62)');
  smgrad.addColorStop(0.42, 'rgba(188,182,180,0.32)');
  smgrad.addColorStop(1, 'rgba(150,146,150,0)');
  smctx.fillStyle = smgrad; smctx.fillRect(0, 0, 128, 128);
  const smokeTex = new THREE.CanvasTexture(smokeCv);
  smokeTex.colorSpace = THREE.SRGBColorSpace;
  const smokeGroup = new THREE.Group();
  smokeGroup.position.set(fx, 0, fz);
  for (let i = 0; i < 9; i++) {
    const sm = new THREE.Sprite(new THREE.SpriteMaterial({
      map: smokeTex, color: 0x81787a, transparent: true, opacity: 0.0,
      depthWrite: false, fog: true, toneMapped: true,
    }));
    sm.userData.phase = i / 9 + rr(-0.035, 0.035);
    sm.userData.drift = rr(-0.45, 0.55);
    sm.userData.swirl = rr(0.2, 0.55);
    smokeGroup.add(sm);
  }
  g.add(smokeGroup);
  life.smoke = smokeGroup;
  const fl = new THREE.PointLight(0xff8a3f, 24, 24, 2);
  fl.position.set(fx, 1.55, fz);
  g.add(fl);
  life.fireLight = fl;

  const fireRecord = envRegister({
    kind: 'firepit', zone: 'hill', root: g, physics: 'interactive', interaction: 'toggle-fire',
    footprint: { shape: 'circle', x: fx, z: fz, r: 3.0 },
    support: { type: 'terrain', mode: 'terrace', datum: fireY },
    placement: { x: fx, z: fz, kind: 'firepit' },
  });
  const fireCol = addCircleCollider(fx, fz, 3.0, fireY - 0.5, fireY + 3.0, 'hill:firepit');
  fireCol.envId = fireRecord.id;
  fireRecord.colliderIds.push(fireCol.id);
  placeGLB('campfire', fx, fz, 2.2, 0.3, { supportY: fireY, parentId: fireRecord.id, kind: 'campfire-logs' });
  const logLargeRec = placeGLB('logLarge', fx + 5.5, fz + 2.0, 1.6, 0.8, { supportY: fireY });
  placeGLB('logStack', fx - 6.0, fz + 3.5, 1.4, 0.4, { supportY: fireY });
  // The breakfast actually rests on the large log's top surface, not in grass.
  placeOnAssetSurface(logLargeRec, 'pancakes', 'top', -0.2, 0.0, 0.72, 0.4);
  placeOnAssetSurface(logLargeRec, 'mug', 'top', 0.2, 0.015, 0.68, 1.1);

  // Grass Lands hamlet: deterministically seated around the hill, explicitly
  // clear of both navigation trails, the fire terrace and the hero sightline.
  // (The old fixed 9-ring put a cottage at -22, 48 directly on the Ice trail.)
  const hamletRng = mulberry32(0x6A551A);
  const HR = (a, b) => a + (b - a) * hamletRng();
  let hamletPlaced = 0;
  for (let tries = 0; tries < 220 && hamletPlaced < 9; tries++) {
    const a = HR(0, Math.PI * 2);
    const r = HR(53, 86);
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    // leave the foreground of the default south-east view as open meadow
    if (Math.abs(Math.atan2(Math.sin(a - 0.92), Math.cos(a - 0.92))) < 0.55) continue;
    const w = HR(6.0, 8.4), d = HR(5.5, 7.2), h = HR(4.0, 5.2);
    const fp = { shape: 'circle', x, z, r: Math.hypot(w, d) * 0.52 };
    if (nearTrail(x, z, fp.r + 3.0)) continue;
    if (!clearPlacement(fp, { margin: 2.6, path: false, full: true }).ok) continue;
    // The sixth hamlet site (the one framed by the inspection camera) is the
    // authored Hearthglow Cottage benchmark; the other eight remain the
    // lightweight generated houses until their assets are rebuilt in turn.
    if (hamletPlaced === 5) heroCottage(x, z, -a + Math.PI, w, d, h);
    else {
      let variant = null;
      for (let vi = 0; vi < PHASE2_COTTAGE_KEYS.length && !variant; vi++) {
        const variantKey = PHASE2_COTTAGE_KEYS[(hamletPlaced + 1 + vi) % PHASE2_COTTAGE_KEYS.length];
        if (MODELS[variantKey]) variant = phase2CottageAt(variantKey, x, z, -a + Math.PI, w, d, h);
      }
      if (!variant) cottage(x, z, -a + Math.PI, w, d, h);
    }
    hamletPlaced++;
  }

  // A hand-built stone-and-timber village well gives the Grass Lands hamlet a
  // real civic landmark: stone ring, water, posts, gabled shingle roof, rope,
  // bucket and windlass. Placed through the same clearance registry as every
  // other prop, on a dense footprint sample.
  let wellRecord = null;
  for (let tries = 0; tries < 180 && !wellRecord; tries++) {
    const a = HR(0, Math.PI * 2), r = HR(42, 88);
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    const fp = { shape: 'circle', x, z, r: 2.95 };
    if (nearTrail(x, z, 6.0)) continue;
    if (!clearPlacement(fp, { margin: 2.0, path: false, full: true }).ok) continue;
    const wi = { min: { x: -2.95, z: -2.95 }, max: { x: 2.95, z: 2.95 }, cx: 0, cz: 0, hx: 2.95, hz: 2.95 };
    const ts = sampleTerrainFootprint(x, z, 0, wi, 'circle', 1);
    if (ts.relief > 1.35) continue;
    const wg = new THREE.Group();
    // The well stands on a cylindrical stone retaining plinth that reaches
    // below the lowest ground sample and is level with the highest one.
    const plinthH = ts.relief + 0.5;
    const wy = ts.max + 0.03;
    wg.position.set(x, wy, z);
    scene.add(wg);
    if (MODELS.Phase3_GrassWell) {
      // Phase 3: authored stone-and-timber village well replaces the old
      // sphere-ring/box assembly at the same site, support and collider.
      const wm = phase2TemplateClone('Phase3_GrassWell').clone(true);
      wm.position.set(0, 0, 0); wg.add(wm);
      wg.userData.assetKey = 'Phase3_GrassWell';
    } else {
      const stoneMat = toon(0x8a8172), timberMat = toon(C.timber), roofMatW = toon(C.roof);
      const wellWater = new THREE.MeshStandardMaterial({ color: 0x2c5a68, roughness: 0.16, metalness: 0.12, envMapIntensity: 1.2 });
      const plinth = new THREE.Mesh(G.cyl, stoneMat);
      plinth.position.y = -plinthH * 0.5;
      plinth.scale.set(2.95, plinthH, 2.95);
      plinth.castShadow = plinth.receiveShadow = true;
      wg.add(plinth);
      const ringStones = 12;
      for (let i = 0; i < ringStones; i++) {
        const a2 = (i / ringStones) * Math.PI * 2;
        const s = new THREE.Mesh(G.sphere, stoneMat);
        s.position.set(Math.cos(a2) * 1.95, 0.44, Math.sin(a2) * 1.95);
        s.scale.set(0.56, 0.46 + (i % 3) * 0.04, 0.52);
        s.rotation.y = a2;
        s.castShadow = s.receiveShadow = true;
        wg.add(s);
      }
      const water = new THREE.Mesh(G.cyl, wellWater);
      water.position.y = 0.36; water.scale.set(1.6, 0.24, 1.6); water.receiveShadow = true; wg.add(water);
      for (const sx of [-1.8, 1.8]) {
        const post = new THREE.Mesh(G.box, timberMat);
        post.position.set(sx, 2.0, 0); post.scale.set(0.3, 3.6, 0.3); post.castShadow = post.receiveShadow = true; wg.add(post);
      }
      const beam = new THREE.Mesh(G.cyl, timberMat);
      beam.position.set(0, 3.45, 0); beam.rotation.z = Math.PI / 2; beam.scale.set(0.16, 4.25, 0.16); beam.castShadow = true; wg.add(beam);
      for (const sx of [-2.05, 2.05]) {
        const crank = new THREE.Mesh(G.cyl, timberMat);
        crank.position.set(sx, 3.45, 0); crank.rotation.x = Math.PI / 2; crank.scale.set(0.11, 0.45, 0.11); crank.castShadow = true; wg.add(crank);
        const handle = new THREE.Mesh(G.box, toon(0x4a3826));
        handle.position.set(sx, 3.45, 0.28); handle.scale.set(0.14, 0.55, 0.14); wg.add(handle);
      }
      for (const sz of [-1, 1]) {
        const slope = new THREE.Mesh(G.box, roofMatW);
        slope.position.set(0, 4.42, sz * 0.82); slope.scale.set(4.8, 0.22, 2.15);
        slope.rotation.x = sz * 0.57; slope.castShadow = slope.receiveShadow = true; wg.add(slope);
      }
      const ridge = new THREE.Mesh(G.box, toon(C.roofDark));
      ridge.position.set(0, 4.98, 0); ridge.scale.set(4.95, 0.24, 0.3); wg.add(ridge);
      const rope = new THREE.Mesh(G.cyl, toon(C.syrup));
      rope.position.set(0.72, 2.25, 0.0); rope.scale.set(0.055, 2.4, 0.055); wg.add(rope);
      const bucket = new THREE.Mesh(G.cyl, timberMat);
      bucket.position.set(0.72, 1.08, 0.0); bucket.scale.set(0.4, 0.68, 0.4); bucket.castShadow = true; wg.add(bucket);
      for (const by of [0.78, 1.38]) {
        const band = new THREE.Mesh(new THREE.TorusGeometry(1, 0.06, 8, 20), toon(0x3d424a));
        band.position.set(0.72, by, 0.0); band.rotation.x = Math.PI / 2; band.scale.set(0.42, 0.42, 0.42); wg.add(band);
      }
    }
    const wcol = addCircleCollider(x, z, 2.85, wy - plinthH - .1, wy + 5.1, 'hill:village-well');
    wellRecord = envRegister({
      root: wg, kind: 'village-well', zone: 'hill', physics: 'static-solid',
      footprint: fp, colliderIds: [wcol.id],
      support: { type: 'terrain', mode: 'retaining-plinth', supportY: ts.max, terrainMin: ts.min, terrainMax: ts.max, relief: ts.relief, sampleCount: ts.count },
      placement: { x, z, radius: 2.95, originY: wy, plinthH },
    });
    wcol.envId = wellRecord.id;
    if (MODELS.Phase3_GrassWell) {
      wellRecord.assetKey = 'Phase3_GrassWell';
      wellRecord.phase3 = { key: 'Phase3_GrassWell', tag: 'authored village well replacement', authored: true, triangles: getAssetStats('Phase3_GrassWell') };
      wcol.yMin = Math.min(wcol.yMin, wellRecord.bounds.min.y - 0.2);
      wcol.yMax = Math.max(wcol.yMax, wellRecord.bounds.max.y + 0.15);
    }
    wellRecord.qa.ground = {
      contactKind: 'retaining-plinth', contactPlaneY: wy, gapMax: Math.max(0, wy - ts.min),
      penetrationMax: 0, relief: ts.relief, sampleCount: ts.count,
      allowedGap: ts.relief + 0.10, allowedPenetration: 0.1,
    };
  }
  window.__hamletSummary = { cottages: hamletPlaced, well: wellRecord ? [+wellRecord.placement.x.toFixed(2), +wellRecord.placement.z.toFixed(2)] : null };
}

// ---------------------------------------------------------------------------
// PHASE 2 · GRASS LANDS VILLAGE GREEN
// Places the authored inn/bakery, apothecary, arched bridge, brook, cobbled
// links and the varied tree collection as one coherent village composition.
// ---------------------------------------------------------------------------
function buildPhase2Grass() {
  const summary = { inn: null, apothecary: null, bridge: null, trees: 0, paths: 0, brook: false };
  window.__phase2GrassSummary = summary;
  const well = window.__hamletSummary?.well || [44.07, -24.08];
  const R2 = mulberry32(0x9A55E2);
  const r2 = (a, b) => a + (b - a) * R2();
  const p2 = (k) => (MODELS[k] ? k : null);
  const facePoint = (x, z, tx, tz) => Math.atan2(-(tx - x), -(tz - z));

  function tryBuilding(key, candidates, footFrac, tag) {
    const k = p2(key), info = k ? getAssetInfo(k) : null;
    if (!k || !info) return null;
    for (const [x, z] of candidates) {
      const ry = facePoint(x, z, well[0], well[1]);
      const fp = { shape: 'obb', x, z, hx: info.hx * footFrac, hz: info.hz * footFrac, rot: ry };
      if (!clearPlacement(fp, { margin: 0.5, path: false, full: true }).ok) continue;
      // Building skirts may be shallow; keep the site off the steepest scarps.
      let mn = 1e9, mx = -1e9;
      for (const [ox, oz] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]]) {
        const hh = terrainHeight(x + ox * fp.hx * 0.85, z + oz * fp.hz * 0.85);
        mn = Math.min(mn, hh); mx = Math.max(mx, hh);
      }
      if (mx - mn > 2.6) continue;
      const rec = registerPhase2GLB(k, x, z, ry, {
        shape: 'obb', hx: info.hx * footFrac, hz: info.hz * footFrac, colliderFactor: 0.94,
        mode: 'foundation', embed: 0.16, maxAllowedGap: 2.4, allowedPenetration: 0.32,
        contactKind: 'foundation', tag, placement: { role: tag },
      });
      if (rec) return rec;
    }
    return null;
  }

  // The inn anchors the green north-west of the well; the apothecary sits on
  // its east flank, both facing the well/plaza.
  summary.inn = tryBuilding('Phase2_GrassInn', [[23, -14], [25, -12], [23, -16], [21, -14], [25, -14], [27, -16]], 0.80, 'Village Inn & Bakery');
  summary.apothecary = tryBuilding('Phase2_Apothecary', [[37, -14], [35, -16], [39, -11], [42, -11], [36, -18], [40, -14]], 0.84, 'Apothecary & Workshop');

  // Find a bridge site with clear approaches and the least cross-slope relief.
  const bridgeKey = p2('Phase2_GrassBridge');
  const bInfo = bridgeKey ? getAssetInfo(bridgeKey) : null;
  if (bridgeKey && bInfo) {
    // Exact authored profiles (metres, relative to the GLB ground origin):
    // deck z = 1.16 - 0.70*(x/6.5)^2 for |x|<=6.5, aprons 6.5..8.15 fall from
    // 0.46 to 0.02; rails sit at y=±1.50, clear walking width 2.84 m.
    const deckHalfLen = 6.5, approachHalfLen = 8.15, halfWidth = 1.42, railHalfLen = 6.5;
    const heightAt = (lx) => {
      const ax = Math.abs(lx);
      if (ax > approachHalfLen) return null;
      if (ax <= deckHalfLen) return 1.16 - 0.70 * Math.pow(ax / deckHalfLen, 2);
      return 0.46 + (0.02 - 0.46) * (ax - deckHalfLen) / (approachHalfLen - deckHalfLen);
    };
    const footprintHalfLen = approachHalfLen + 0.15;
    let best = null;
    for (let x = 10; x <= 92; x += 4) {
      for (let z = -92; z <= 38; z += 4) {
        const wd = Math.hypot(x - well[0], z - well[1]);
        if (wd < 11 || wd > 46) continue;
        for (let ai = 0; ai < 8; ai++) {
          const ang = ai * Math.PI / 8;
          const fp = { shape: 'obb', x, z, hx: footprintHalfLen, hz: Math.max(halfWidth + 0.25, bInfo.hz * 0.86), rot: ang };
          if (!clearPlacement(fp, { margin: 0.25, path: false, full: true }).ok) continue;
          // Do not lay the bridge across either canonical trail.
          let pathClear = true;
          for (let s = -1; s <= 1.001; s += 0.25) {
            const px = x + Math.cos(ang) * approachHalfLen * s, pz = z - Math.sin(ang) * approachHalfLen * s;
            if (TRAILS.some((tr) => nearestOnPolyline(px, pz, tr.points).d < 5.2)) { pathClear = false; break; }
          }
          if (!pathClear) continue;
          const ex1 = x + Math.cos(ang) * approachHalfLen, ez1 = z - Math.sin(ang) * approachHalfLen;
          const ex2 = x - Math.cos(ang) * approachHalfLen, ez2 = z + Math.sin(ang) * approachHalfLen;
          const e1 = terrainHeight(ex1, ez1), e2 = terrainHeight(ex2, ez2);
          const diff = Math.abs(e1 - e2);
          if (diff > 1.05) continue;
          const score = diff + Math.abs(wd - 22) * 0.018;
          if (!best || score < best.score) best = { x, z, ang, e1, e2, score, ex1, ez1, ex2, ez2 };
        }
      }
    }
    if (best) {
      const baseY = (best.e1 + best.e2) * 0.5 - 0.02; // apron ends (z=0.02 local) land on grade
      summary.bridge = registerPhase2Bridge(bridgeKey, best.x, best.z, best.ang, {
        halfLen: deckHalfLen, walkHalfLen: approachHalfLen, railHalfLen, footprintHalfLen, halfWidth, heightAt,
        profile: 'parabolic-deck+linear-aprons', rampSegments: 10, baseY,
        embed: 0, railOffset: 0.08, railThickness: 0.15, tag: 'Arched village bridge', zone: 'hill',
      });
      if (summary.bridge) {
        const bx = best.x, bz = best.z, c = Math.cos(best.ang), s = Math.sin(best.ang);
        // Brook flows beneath the arch along the local Y direction.
        const across = (t, along = 0) => [bx + s * t + c * along, bz + c * t - s * along];
        const waterPts = [-13, -9, -5, -1.5, 1.5, 5, 9, 13].map((t) => across(t));
        // Publish the real brook centreline so the previously scattered meadow
        // cards can be cleared out of the water once the district is built.
        window.__phase2WaterClear = { brook: waterPts.map((p) => [p[0], p[1]]), brookWidth: 2.35, swamp: null, lobe: null };
        addTerrainRibbon('phase2_grass_brook', waterPts, 2.35, { kind: 'water', offset: 0.07, opacity: 0.92, tile: 2.6, roughness: 0.24, metalness: 0.05 });
        for (const side of [-1, 1]) {
          addTerrainRibbon('phase2_grass_brook_bank_' + side, [-13, -8, -4, 0, 4, 8, 13].map((t) => across(t, side * 1.52)), 0.62, { kind: 'cobble', offset: 0.075, tile: 1.4 });
        }
        // A few boulders dress the open brook banks. Keep them outside the
        // bridge footprint (deck ±6.5 m, approaches ±8.15 m); boulders placed
        // under the deck were completely hidden and read as missing props.
        // The Phase 3 swamp boardwalk is later placed at the pool end of this
        // same brook, so reserve a 3 m disc around its deterministic centre.
        const swampPre = across(16.8);
        let dockPreX = best.x - swampPre[0], dockPreZ = best.z - swampPre[1];
        const dockPreL = Math.hypot(dockPreX, dockPreZ) || 1; dockPreX /= dockPreL; dockPreZ /= dockPreL;
        const dockReserveX = swampPre[0] + dockPreX * (8.6 + 1.6), dockReserveZ = swampPre[1] + dockPreZ * (7.2 + 1.6);
        const boulderTs = [-12.0, -10.4, -8.8, 8.8, 10.4, 12.0];
        for (let i = 0; i < boulderTs.length; i++) {
          const t = boulderTs[i], side = i % 2 ? 1 : -1, along = side * (1.85 + (i % 3) * 0.28);
          const [rx, rz] = across(t, along);
          if (nearestOnPolyline(rx, rz, TRAILS[0].points).d < 6 || nearestOnPolyline(rx, rz, TRAILS[1].points).d < 6) continue;
          if (Math.hypot(rx - dockReserveX, rz - dockReserveZ) < 3.0) continue;
          placeGLB('rocksBig', rx, rz, r2(0.62, 1.05), r2(0, Math.PI * 2), { zone: 'hill', kind: 'phase2-brook-stone', profile: { physics: 'decorative-non-solid', collider: 'none', shape: 'circle', mode: 'rigid', embed: 0.46, contactKind: 'base', maxGapFactor: 0.03 }, placement: { phase2: true } });
        }
        summary.brook = true;
        // Cobbled village links: inn → well, apothecary → well, bridge ends → well.
        const innRec = summary.inn, apoRec = summary.apothecary;
        const links = [];
        if (innRec) links.push([[innRec.footprint.x + 2.8, innRec.footprint.z + 4.7], [33, -21], [39.5, -24.1], [well[0] - 2.9, well[1] + 1.2]]);
        if (apoRec) links.push([[apoRec.footprint.x - 1.5, apoRec.footprint.z - 3.2], [42, -20.5], [well[0] - 1.5, well[1] + 2.5]]);
        links.push([[best.ex1, best.ez1], [best.x * 0.55 + well[0] * 0.45, best.z * 0.45 + well[1] * 0.55], [well[0] + 1.8, well[1] - 2.6]]);
        links.push([[best.ex2, best.ez2], [41, -32], [45, -28]]);
        for (const pts of links) {
          if (addTerrainRibbon('phase2_village_link', pts, 1.8, { kind: 'cobble', offset: 0.065, tile: 1.9 })) summary.paths++;
        }
        // Phase 3: the brook runs on into a mossy village swamp pool, with an
        // authored boardwalk, reeds, lilies, fallen log, mossy boulders and a
        // swamp willow. The pool is an exclusion so the tree scatter (below)
        // and later vegetation leave the wet hollow clear.
        {
          const [swampX, swampZ] = across(16.8);
          const rxS = 8.6, rzS = 7.2;
          summary.swamp = { x: +swampX.toFixed(2), z: +swampZ.toFixed(2), assets: [] };
          if (window.__phase2WaterClear) {
            window.__phase2WaterClear.swamp = { x: swampX, z: swampZ, rx: rxS, rz: rzS };
            window.__phase2WaterClear.lobe = { x: swampX + 5.4, z: swampZ - 2.1, rx: 4.1, rz: 3.4 };
          }
          addTerrainPool('phase3_swamp_pool', swampX, swampZ, rxS, rzS, { color: 0x526f5d, opacity: 0.90, offset: 0.065 });
          // A second small peaty pool lobe and wet mud apron, terrain-conforming.
          addTerrainPool('phase3_swamp_pool_lobe', swampX + 5.4, swampZ - 2.1, 4.1, 3.4, { color: 0x4e6959, opacity: 0.88, offset: 0.07 });
          const swampDeco = (key, x, z, scale, rot, yLift = 0) => {
            if (!MODELS[key]) return null;
            const info = getAssetInfo(key), m = phase2TemplateClone(key).clone(true);
            m.position.set(x, terrainHeight(x, z) + yLift - info.min.y * scale, z); m.rotation.y = rot; m.scale.setScalar(scale);
            scene.add(m); summary.swamp.assets.push(key); return m;
          };
          const dockKey = MODELS.Phase3_SwampDock ? 'Phase3_SwampDock' : null;
          let dockDirX = best.x - swampX, dockDirZ = best.z - swampZ; const dockL = Math.hypot(dockDirX, dockDirZ) || 1; dockDirX /= dockL; dockDirZ /= dockL;
          if (dockKey) {
            const dInfo = getAssetInfo(dockKey);
            const dockX = swampX + dockDirX * (rxS + 1.6), dockZ = swampZ + dockDirZ * (rzS + 1.6);
            const dockRy = Math.atan2(-dockDirZ, dockDirX) + Math.PI; // local -X extends into the pool
            const dockRec = registerPhase2GLB(dockKey, dockX, dockZ, dockRy, {
              shape: 'obb', hx: dInfo.hx * 0.9, hz: dInfo.hz * 0.9, scale: 0.94, colliderFactor: 0.9,
              mode: 'foundation', embed: 0.22, maxAllowedGap: 2.2, allowedPenetration: 0.45,
              physics: 'static-solid', contactKind: 'dock', tag: 'Swamp boardwalk & punt', margin: 0.25,
            });
            if (dockRec) { dockRec.placement.localX = dockX; dockRec.placement.localZ = dockZ; summary.swamp.assets.push(dockKey); summary.swamp.dock = { x: +dockX.toFixed(2), z: +dockZ.toFixed(2), y: dockRec.support.supportY }; }
          }
          // Reserve the wet hollow from subsequent scatter once the dock is placed.
          ENV.exclusions.push({ id: 'phase3:swamp-pool', label: 'Phase 3 swamp pool clearing', footprint: { shape: 'circle', x: swampX, z: swampZ, r: 10.2 } });
          const reedKey = ['Phase3_SwampReeds'].find((k) => MODELS[k]);
          const lilyKey = ['Phase3_SwampLilies'].find((k) => MODELS[k]);
          const rockKeys = ['Phase3_GrassRockA', 'Phase3_GrassRockB'].filter((k) => MODELS[k]);
          const srng = mulberry32(0x5A3A9);
          if (reedKey) {
            for (let k = 0; k < 24; k++) {
              const a = (k / 24) * Math.PI * 2 + srng() * 0.16;
              if (Math.cos(a) * dockDirX + Math.sin(a) * dockDirZ > 0.72) continue;
              const rw = 0.94 + srng() * 0.16;
              swampDeco(reedKey, swampX + Math.cos(a) * rxS * rw, swampZ + Math.sin(a) * rzS * rw, 0.82 + srng() * 0.5, srng() * Math.PI * 2);
            }
          }
          if (lilyKey) {
            for (let k = 0; k < 11; k++) {
              const a = srng() * Math.PI * 2, rr = 0.18 + srng() * 0.64;
              const lx = swampX + Math.cos(a) * rxS * rr, lz = swampZ + Math.sin(a) * rzS * rr;
              const lm = phase2TemplateClone(lilyKey).clone(true);
              lm.position.set(lx, terrainHeight(lx, lz) + 0.078, lz); lm.rotation.y = srng() * Math.PI * 2; lm.scale.setScalar(0.62 + srng() * 0.36); scene.add(lm);
              summary.swamp.assets.push(lilyKey);
            }
          }
          for (let k = 0; k < 9 && rockKeys.length; k++) {
            const a = k * 0.69 + 0.3 + srng() * 0.22;
            if (Math.cos(a) * dockDirX + Math.sin(a) * dockDirZ > 0.78) continue;
            const rw = 1.06 + srng() * 0.12;
            const key = rockKeys[k % rockKeys.length];
            const rock = swampDeco(key, swampX + Math.cos(a) * rxS * rw, swampZ + Math.sin(a) * rzS * rw, 0.55 + srng() * 0.42, srng() * Math.PI * 2, 0.02);
            if (rock) rock.userData.phase3 = 'swamp bank boulder';
          }
          if (MODELS.Phase3_SwampLog) swampDeco('Phase3_SwampLog', swampX - 5.0, swampZ + 4.0, 0.92, 0.7, 0.08);
          // Authored swamp willow on the dry bank, west of the pool.
          if (MODELS.Phase3_SwampWillow) {
            const wInfo = getAssetInfo('Phase3_SwampWillow');
            let wRec = null, wlx = 0, wlz = 0, bestRel = 1e9;
            const baseA = Math.atan2(dockDirZ, dockDirX);
            for (const off of [Math.PI * 0.72, Math.PI * 0.85, Math.PI * 1.05, Math.PI * 0.55, -Math.PI * 0.7]) {
              for (const rr0 of [0.0, 1.4, 2.6]) {
                const wa = baseA + off + rr0 * 0.12;
                const cxw = swampX + Math.cos(wa) * (rxS + 4.7 + rr0), czw = swampZ + Math.sin(wa) * (rzS + 4.7 + rr0);
                const dfp = { shape: 'circle', x: cxw, z: czw, r: 2.3 };
                if (!clearPlacement(dfp, { margin: 0.35, path: true, full: true }).ok) continue;
                const tsW = sampleTerrainFootprint(cxw, czw, 0, { min: { x: -0.8, z: -0.8 }, max: { x: 0.8, z: 0.8 }, cx: 0, cz: 0, hx: 0.8, hz: 0.8 }, 'circle', 1);
                if (tsW.relief < bestRel) { bestRel = tsW.relief; wlx = cxw; wlz = czw; }
              }
            }
            if (bestRel < 0.78) {
              wRec = registerPhase2GLB('Phase3_SwampWillow', wlx, wlz, srng() * Math.PI * 2, {
                scale: 0.86, physics: 'static-solid', collider: 'none', mode: 'center', embed: 0.08,
                radius: Math.max(wInfo.hx, wInfo.hz) * 0.86 * 0.62, allowedGap: 0.55, maxAllowedGap: 0.8, allowedPenetration: 0.55,
                contactKind: 'root', sampleRadius: 0.62, tag: 'Swamp willow', margin: 0.3,
              });
            }
            if (wRec) {
              const tc = addCircleCollider(wlx, wlz, 0.55, wRec.bounds.min.y - 0.25, wRec.bounds.max.y + 0.1, 'swamp willow trunk');
              if (tc) { tc.envId = wRec.id; wRec.colliderIds.push(tc.id); }
              summary.swamp.assets.push('Phase3_SwampWillow'); summary.swamp.willow = wRec;
            }
          }
          summary.swamp.assets = [...new Set(summary.swamp.assets)];
        }
      }
    }
  }

  // Original tree collection scattered around the green and outer meadow.
  const treeKeys = ['Phase2_GrassTreeOak', 'Phase2_GrassTreeBirch', 'Phase2_GrassTreePine', 'Phase2_GrassTreeWillow'].filter((k) => MODELS[k]);
  if (treeKeys.length) {
    let tries = 0;
    while (summary.trees < 34 && tries++ < 1200) {
      const a = r2(0, Math.PI * 2), rad = r2(18, 116);
      const x = Math.cos(a) * rad, z = Math.sin(a) * rad;
      if (Math.hypot(x - FIRE_SITE.x, z - FIRE_SITE.z) < 16.5) continue;
      // Never plant an authored tree in the original fireside inspection
      // camera's foreground: trees added after a scatter-stream shift could
      // otherwise fill the frame with a trunk at 2.7 m from the lens.
      if (Math.hypot(x + 34, z + 22) < 7.5) continue;
      if (Math.hypot(x, z) < 22) continue;
      // No authored village tree pressed against a cottage facade: the old
      // pine at (-77,-20) covered most of cottage 14's lit entrance.
      if (ENV.records.some((rec) => rec.kind === 'cottage' && Math.hypot(rec.footprint.x - x, rec.footprint.z - z) < 13.5)) continue;
      // Preserve the open south-east foreground of the hill hero camera.
      if (x > 12 && z > 10 && Math.hypot(x, z) < 72) continue;
      const key = treeKeys[(summary.trees + tries) % treeKeys.length];
      const info = getAssetInfo(key);
      const scale = r2(0.86, 1.24);
      const canopyR = Math.max(info.hx, info.hz) * scale * 0.66;
      const fp = { shape: 'circle', x, z, r: canopyR };
      if (!clearPlacement(fp, { margin: 1.1, path: true, full: true }).ok) continue;
      // Root disk relief check (keeps the root flare in contact with slopes).
      let mn = 1e9, mx = -1e9;
      for (let k = 0; k < 8; k++) {
        const aa = k * Math.PI / 4, rr = 0.5 * scale;
        const hh = terrainHeight(x + Math.cos(aa) * rr, z + Math.sin(aa) * rr);
        mn = Math.min(mn, hh); mx = Math.max(mx, hh);
      }
      if (mx - mn > 0.52) continue;
      const rec = registerPhase2GLB(key, x, z, r2(0, Math.PI * 2), {
        scale, physics: 'static-solid', collider: 'none', mode: 'center', embed: 0.05,
        radius: canopyR, allowedGap: 0.30, allowedPenetration: 0.42, contactKind: 'root',
        sampleRadius: Math.max(0.45, 0.58 * scale), tag: 'Authored village tree', placement: { species: key.replace('Phase2_GrassTree', '') },
      });
      if (!rec) continue;
      const trunk = addCircleCollider(x, z, Math.max(0.32, 0.42 * scale), rec.bounds.min.y - 0.25, rec.bounds.max.y + 0.1, 'phase2 tree trunk');
      if (trunk) { trunk.envId = rec.id; rec.colliderIds.push(trunk.id); }
      summary.trees++;
    }
  }
  // Phase 3: authored festival banners dress the village green and well.
  if (MODELS.Phase3_GrassBanner) {
    const wRec = ENV.records.find((r) => r.kind === 'village-well');
    const anchors = [];
    if (wRec) anchors.push([wRec.placement.x - 5.4, wRec.placement.z + 2.8], [wRec.placement.x + 4.9, wRec.placement.z + 4.4]);
    if (summary.inn) anchors.push([summary.inn.placement.x + 6.4, summary.inn.placement.z - 2.1]);
    let made = 0;
    for (const [bx, bz] of anchors) {
      const fp = { shape: 'circle', x: bx, z: bz, r: 0.55 };
      if (!clearPlacement(fp, { margin: 0.55, path: true, full: true }).ok) continue;
      const rec = registerPhase2GLB('Phase3_GrassBanner', bx, bz, r2(-0.65, 0.65), {
        shape: 'circle', physics: 'static-solid', collider: 'none', mode: 'foundation', embed: 0.04,
        allowedGap: 0.34, maxAllowedGap: 0.5, allowedPenetration: 0.15, contactKind: 'base', sampleRadius: 0.36,
        tag: 'Festival banner', kind: 'village-banner', scale: 1.0,
      });
      if (rec) {
        const c = addCircleCollider(bx, bz, 0.19, rec.bounds.min.y - 0.15, rec.bounds.max.y + 0.05, 'banner pole');
        if (c) { c.envId = rec.id; rec.colliderIds.push(c.id); }
        rec.phase3 = { key: 'Phase3_GrassBanner', tag: 'authored village festival banner', authored: true };
        made++;
      }
    }
    summary.banners = made;
  }
  return summary;
}

// ---------------------------------------------------------------------------
// PHASE 2 · ICE KINGDOM OUTER COURT & PALACE WAY
// Runs inside buildIce before spires/igloos/dressing are scattered, so those
// finders automatically respect the new palace, bridge, statues and crystals.
// ---------------------------------------------------------------------------
function buildPhase2Ice(p, baseY, gateRec) {
  const summary = { palace: null, bridge: null, pavilion: null, statues: [], lanterns: [], crystals: [], obelisks: [] };
  window.__phase2IceSummary = summary;
  const R2 = mulberry32(0x1CEF2026);
  const r2 = (a, b) => a + (b - a) * R2();
  const p2 = (k) => (MODELS[k] ? k : null);
  const W = (lx, lz) => [p.x + lx, p.z + lz];
  const trailDist = (wx, wz) => Math.min(...TRAILS.map((tr) => nearestOnPolyline(wx, wz, tr.points).d));

  function icePlace(key, lx, lz, ry, opts = {}) {
    const k = p2(key);
    if (!k) return null;
    const info = getAssetInfo(k);
    const scale = opts.scale ?? 1, foot = opts.footFrac ?? 0.82;
    const [x, z] = W(lx, lz);
    const shape = opts.shape || 'circle';
    const radius = opts.radius ?? Math.max(info.hx, info.hz) * scale * foot;
    const hx = opts.hx ?? info.hx * scale * foot, hz = opts.hz ?? info.hz * scale * foot;
    const fp = shape === 'obb' ? { shape: 'obb', x, z, hx, hz, rot: ry } : { shape: 'circle', x, z, r: radius };
    if (!clearPlacement(fp, { margin: opts.margin ?? 0.5, path: false, full: true }).ok) return null;
    const rec = registerPhase2GLB(k, x, z, ry, {
      zone: 'ice', shape, hx, hz, radius, colliderFactor: opts.colliderFactor ?? 0.9,
      mode: opts.mode || 'foundation', embed: opts.embed ?? 0.14,
      allowedGap: opts.allowedGap ?? 0.30, maxAllowedGap: opts.maxAllowedGap ?? 0.8,
      allowedPenetration: opts.allowedPenetration ?? 0.36, contactKind: opts.contactKind || 'foundation',
      sampleRadius: opts.sampleRadius, tag: opts.tag || '', scale,
    });
    if (rec) {
      rec.placement.localX = lx; rec.placement.localZ = lz; rec.placement.role = opts.role || '';
      rec.phase2.tag = opts.tag || rec.phase2.tag;
    }
    return rec;
  }

  // 1. Frozen palace: outer south-east shelf on the approach side of Frostgate.
  const palaceCands = [[128, 38], [128, 55], [118, 42], [135, 45], [140, 30]];
  let px = 128, pz = 38;
  for (const [lx, lz] of palaceCands) {
    const dx = 112 - lx, dz = 0 - lz, ry = Math.atan2(-dx, -(dz));
    const rec = icePlace('Phase2_IcePalace', lx, lz, ry, {
      shape: 'obb', footFrac: 0.82, colliderFactor: 0.93, mode: 'foundation', embed: 0.12,
      allowedGap: 0.36, maxAllowedGap: 0.9, allowedPenetration: 0.36, margin: 0.65,
      tag: 'The Rimecourt Palace', role: 'palace',
    });
    if (rec) { summary.palace = rec; px = lx; pz = lz; break; }
  }

  // 2. Ceremonial bridge and frost causeway from the gate forecourt to the palace.
  const gateLx = 112, gateLz = 0;
  let dirx = gateLx - px, dirz = gateLz - pz;
  let dl = Math.hypot(dirx, dirz) || 1; dirx /= dl; dirz /= dl;
  const perpx = -dirz, perpz = dirx;
  const bridgeKey = p2('Phase2_IceBridge'), bInfo = bridgeKey ? getAssetInfo(bridgeKey) : null;
  let bridgeGateEnd = null, bridgePalEnd = null;
  if (bridgeKey && bInfo) {
    // Authored deck top z(x) = 0.42 + 4.80*cos(pi*|x|/16)^1.55 for |x|<=8.0;
    // flags span y=±1.52, rails at y=±1.40, clear walking half-width 1.18 m.
    const halfLen = 8.0, halfWidth = 1.18, ry = Math.atan2(-dirz, dirx);
    const heightAt = (lx) => {
      const ax = Math.abs(lx);
      if (ax > halfLen) return null;
      return 0.42 + 4.80 * Math.pow(Math.max(0, Math.cos(Math.PI * ax / 16)), 1.55);
    };
    let chosen = null;
    // The skybridge physically meets the gatehouse forecourt, so its own
    // footprint is allowed to touch the gate block while it is sited. Every
    // later scatter sees the gate as a solid blocker again.
    gateRec.noPlacementBlock = true;
    for (const [lx, lz] of [[121, 21], [119, 20], [123, 23], [120, 18], [118, 24]]) {
      const [x, z] = W(lx, lz);
      const fp = { shape: 'obb', x, z, hx: halfLen + 0.25, hz: Math.max(halfWidth + 0.4, bInfo.hz * 0.84), rot: ry };
      if (!clearPlacement(fp, { margin: 0.25, path: false, full: true }).ok) continue;
      let trailOk = true;
      for (let s = -1; s <= 1.001; s += 0.2) {
        const wx = x + dirx * halfLen * s, wz = z + dirz * halfLen * s;
        if (trailDist(wx, wz) < 5.4) { trailOk = false; break; }
      }
      if (!trailOk) continue;
      chosen = { lx, lz, x, z }; break;
    }
    gateRec.noPlacementBlock = false;
    if (chosen) {
      const e1 = terrainHeight(chosen.x - dirx * halfLen, chosen.z - dirz * halfLen);
      const e2 = terrainHeight(chosen.x + dirx * halfLen, chosen.z + dirz * halfLen);
      const baseY = (e1 + e2) * 0.5 - 0.42 + 0.02; // deck ends (local z=0.42) land flush with the shelf
      const rec = registerPhase2Bridge(bridgeKey, chosen.x, chosen.z, ry, {
        halfLen, walkHalfLen: halfLen, railHalfLen: halfLen, footprintHalfLen: halfLen + 0.2, halfWidth, heightAt,
        profile: 'cosine-crystal-arch', rampSegments: 16, baseY, embed: 0, railOffset: 0.22, railThickness: 0.16,
        tag: 'Palace Way skybridge', zone: 'ice', kind: 'phase2-ice-bridge',
      });
      if (rec) {
        summary.bridge = rec; rec.placement.localX = chosen.lx; rec.placement.localZ = chosen.lz;
        const palEnd = [chosen.lx - dirx * halfLen, chosen.lz - dirz * halfLen];
        const gateEnd = [chosen.lx + dirx * halfLen, chosen.lz + dirz * halfLen];
        bridgeGateEnd = gateEnd; bridgePalEnd = palEnd;
        const palFront = [px - dirx * 7.4, pz - dirz * 7.4];
        const nearGate = [gateLx + 3.8, gateLz + 0.6];
        const mid1 = [palEnd[0] - dirx * 2.6, palEnd[1] - dirz * 2.6];
        const mid2 = [gateEnd[0] + dirx * 2.8, gateEnd[1] + dirz * 2.8];
        const linkA = [[palFront], [mid1], [palEnd]].map(([q]) => W(q[0], q[1]));
        const linkB = [[gateEnd], [mid2], [[gateEnd[0] * 0.35 + nearGate[0] * 0.65, gateEnd[1] * 0.35 + nearGate[1] * 0.65]], [nearGate]].map(([q]) => W(q[0], q[1]));
        addTerrainRibbon('phase2_ice_causeway_palace', linkA, 2.35, { kind: 'frost', offset: 0.065, tile: 2.4, taperEnds: true });
        addTerrainRibbon('phase2_ice_causeway_gate', linkB, 2.35, { kind: 'frost', offset: 0.065, tile: 2.4, taperEnds: true });
        // A frozen meltwater runnel passes beneath the high arch.
        const runnel = [-12, -8, -4, 0, 4, 8, 12].map((t) => W(chosen.lx + perpx * t, chosen.lz + perpz * t));
        addTerrainRibbon('phase2_ice_runnel', runnel, 2.9, { kind: 'water', offset: 0.05, opacity: 0.88, tile: 3.0, roughness: 0.24, metalness: 0.08 });
        // Four ice lanterns flank the bridge landings.
        for (const [end, sign, tagname] of [[palEnd, -1, 'palace-side lantern'], [gateEnd, 1, 'gate-side lantern']]) {
          for (const side of [-1, 1]) {
            const baseLx = end[0] + perpx * side * (halfWidth + 2.15) + dirx * sign * 0.65;
            const baseLz = end[1] + perpz * side * (halfWidth + 2.15) + dirz * sign * 0.65;
            // The diagonal bridge meets Frostgate asymmetrically, so one
            // nominal gate-side flank falls inside the north tower. Swing that
            // lantern to the matching open shoulder of the landing instead.
            const shifts = [[0, 0], [-perpx * side * 6.0, -perpz * side * 6.0], [-perpx * side * 8.0, -perpz * side * 8.0], [dirx * sign * 2.5, dirz * sign * 2.5]];
            let placedLr = null;
            for (const [ox, oz] of shifts) {
              const lr = icePlace('Phase2_IceLantern', baseLx + ox, baseLz + oz, 0, {
                scale: 1.06, footFrac: 0.52, colliderFactor: 0.82, mode: 'foundation', embed: 0.10,
                allowedGap: 0.26, maxAllowedGap: 0.42, allowedPenetration: 0.28, margin: 0.25,
                tag: tagname, role: 'bridge-lantern',
              });
              if (lr) { summary.lanterns.push(lr); placedLr = lr; break; }
            }
            if (!placedLr) {
              // Guaranteed clear shoulders around the gate landing, used only
              // if the geometric flank candidates are all occupied.
              // The missing gate-side flank falls to the north-west palace
              // shoulder (negative lateral offset), balancing the pair.
              const fallbackPts = sign === 1 ? [[111, 25], [122, 9], [123, 10]] : [[126, 22], [131, 22], [133, 24]];
              for (const [flx, flz] of fallbackPts) {
                const lr = icePlace('Phase2_IceLantern', flx, flz, 0, {
                  scale: 1.06, footFrac: 0.52, colliderFactor: 0.82, mode: 'foundation', embed: 0.10,
                  allowedGap: 0.26, maxAllowedGap: 0.42, allowedPenetration: 0.28, margin: 0.25,
                  tag: tagname, role: 'bridge-lantern',
                });
                if (lr) { summary.lanterns.push(lr); break; }
              }
            }
          }
        }
      }
    }
  }

  // 3. Palace forecourt statues flanking the approach and obelisks at the gate way.
  const court = (fwd, side) => [px + dirx * fwd + perpx * side, pz + dirz * fwd + perpz * side];
  // Four guardian statues, two on each side of the palace-to-gate axis. Local
  // coordinates are explicit so the composition stays symmetric even where a
  // diagonal bridge clips the naive mirrored positions.
  const statueSpecs = [
    { key: 'Phase2_IceStatueSentinel', pts: [[119, 32], [113, 32], [116, 32], [115, 29]], scale: 0.94, tag: 'Sentinel of the Rimecourt' },
    { key: 'Phase2_IceStatueOwl', pts: [[129.44, 26.22], [131, 23], [118, 29], [132, 20]], scale: 1.02, tag: 'Frost Owl of the Gate' },
    { key: 'Phase2_IceStatueSentinel', pts: [[115, 29], [118, 26], [116, 32], [119, 32]], scale: 0.72, tag: 'Way-Warden Sentinel' },
    { key: 'Phase2_IceStatueOwl', pts: [[133, 24], [135, 25], [134, 27], [131, 23]], scale: 0.78, tag: 'Way-Watcher Owl' },
  ];
  for (const spec of statueSpecs) {
    let rec = null;
    for (const [lx, lz] of spec.pts) {
      const dx = 112 - lx, dz = 0 - lz;
      rec = icePlace(spec.key, lx, lz, Math.atan2(-dx, -dz), {
        scale: spec.scale, footFrac: 0.72, colliderFactor: 0.88, mode: 'foundation', embed: 0.12,
        allowedGap: 0.30, maxAllowedGap: 0.5, allowedPenetration: 0.30, margin: 0.4,
        tag: spec.tag, role: 'forecourt-statue',
      });
      if (rec) break;
    }
    if (rec) summary.statues.push(rec);
  }
  // Two rune obelisks on opposite sides of the causeway: one on the open
  // south-east gate landing shoulder, one on the north-west palace shoulder.
  const obeliskSpecs = [[121.37, 5.65, 1.04, 112, 0], [114, 26, 1.0, 112, 0]];
  for (const [lx, lz, sc, tx, tz] of obeliskSpecs) {
    const dx = tx - lx, dz = tz - lz;
    const rec = icePlace('Phase2_IceMonumentObelisk', lx, lz, Math.atan2(-dx, -dz), {
      scale: sc, footFrac: 0.72, colliderFactor: 0.88, mode: 'foundation', embed: 0.12,
      allowedGap: 0.28, maxAllowedGap: 0.45, allowedPenetration: 0.28, margin: 0.35,
      tag: 'Causeway rune obelisk', role: 'causeway-obelisk',
    });
    if (rec) summary.obelisks.push(rec);
  }
  // Optional garden pavilion on the palace flank.
  if (p2('Phase2_IcePavilion')) {
    const [lx, lz] = court(3.0, -13.5);
    const dx = px - lx, dz = pz - lz;
    summary.pavilion = icePlace('Phase2_IcePavilion', lx, lz, Math.atan2(-dx, -dz), {
      footFrac: 0.8, colliderFactor: 0.88, mode: 'foundation', embed: 0.12, allowedGap: 0.3, maxAllowedGap: 0.6,
      margin: 0.5, tag: 'Palace garden pavilion', role: 'pavilion',
    });
  }

  // 4. Original crystal formation collection: a palace garden ring plus inner-courtyard outcrops.
  const crystalKeys = ['Phase2_IceCrystalSpireA', 'Phase2_IceCrystalSpireB', 'Phase2_IceCrystalArch', 'Phase2_IceCrystalCluster', 'Phase2_IceGeode'].filter((k) => MODELS[k]);
  if (crystalKeys.length) {
    let made = 0;
    for (let tries = 0; made < 11 && tries < 220; tries++) {
      const a = r2(0, Math.PI * 2), rad = r2(17.5, 35);
      const lx = px + Math.cos(a) * rad, lz = pz + Math.sin(a) * rad;
      const [wx, wz] = W(lx, lz);
      if (trailDist(wx, wz) < 9.5) continue;
      // Keep the ceremonial approach corridor and the immediate flanking
      // statues/parapet line open; crystals frame the way instead of blocking it.
      {
        const rxv = lx - px, rzv = lz - pz;
        const along = rxv * dirx + rzv * dirz, side = rxv * perpx + rzv * perpz;
        if (along > -3 && along < 42 && Math.abs(side) < 9.2) continue;
        let nearStatue = false;
        for (const sr of [...summary.statues, ...summary.obelisks]) {
          if (Math.hypot(wx - sr.footprint.x, wz - sr.footprint.z) < 5.4) { nearStatue = true; break; }
        }
        if (nearStatue) continue;
      }
      const key = crystalKeys[(made + tries) % crystalKeys.length];
      const info = getAssetInfo(key), nm = key.replace('Phase2_IceCrystal', '');
      const sc = nm === 'Geode' ? r2(1.05, 1.45) : nm === 'Cluster' ? r2(1.0, 1.38) : nm === 'Arch' ? r2(0.78, 0.98) : nm === 'SpireA' ? r2(0.82, 1.08) : r2(0.85, 1.12);
      const radius = Math.max(info.hx, info.hz) * sc * 0.68;
      const rec = icePlace(key, lx, lz, r2(0, Math.PI * 2), {
        scale: sc, shape: 'circle', radius, colliderFactor: 0.88, mode: 'foundation', embed: 0.16,
        allowedGap: 0.30, maxAllowedGap: 0.55, allowedPenetration: 0.36, margin: 0.85,
        tag: 'Palace crystal garden', role: 'crystal-garden',
      });
      if (rec) { summary.crystals.push(rec); made++; }
    }
    // Inner-courtyard crystal groves (placed before spires/igloos so those scatterers avoid them).
    let inner = 0;
    for (let tries = 0; inner < 7 && tries < 260; tries++) {
      const a = r2(0, Math.PI * 2), rad = r2(38, 92);
      const lx = Math.cos(a) * rad, lz = Math.sin(a) * rad;
      const [wx, wz] = W(lx, lz);
      if (Math.hypot(lx - 155, lz + 92) < 64) continue;
      if (trailDist(wx, wz) < 10.5) continue;
      if (lx > 4 && Math.abs(lz + 6) < 19) continue; // keep the frozen stair corridor clear
      const key = crystalKeys[(inner + tries + 2) % crystalKeys.length];
      const info = getAssetInfo(key), nm = key.replace('Phase2_IceCrystal', '');
      const sc = nm === 'Geode' ? r2(1.1, 1.5) : nm === 'Cluster' ? r2(0.9, 1.3) : nm === 'Arch' ? r2(0.7, 0.9) : r2(0.66, 0.9);
      const radius = Math.max(info.hx, info.hz) * sc * 0.64;
      const rec = icePlace(key, lx, lz, r2(0, Math.PI * 2), {
        scale: sc, shape: 'circle', radius, colliderFactor: 0.88, mode: 'foundation', embed: 0.18,
        allowedGap: 0.32, maxAllowedGap: 0.6, allowedPenetration: 0.4, margin: 0.9,
        tag: 'Courtyard crystal grove', role: 'crystal-courtyard',
      });
      if (rec) { summary.crystals.push(rec); inner++; }
    }
  }
  return summary;
}

// ---------------------------------------------------------------------------
// Organic conifer forest. Each tree is assembled once from six overlapping
// ragged crag tiers with per-vertex dark-to-light colour, then instanced.
// Snowy variants add irregular wind-packed caps. This replaces the toy-like
// Kenney cones in the hill belt and the Ice Kingdom pine forest.
// ---------------------------------------------------------------------------
function makeFirVariant(seed, snowy) {
  const foliageParts = [];
  const snowParts = [];
  const tiers = 6;
  const dark = new THREE.Color(snowy ? 0x17382f : 0x173b27);
  const light = new THREE.Color(snowy ? 0x3e6856 : 0x5a7f42);
  const snowBase = new THREE.Color(0xaebfd6);
  const snowTip = new THREE.Color(0xf7fbff);
  for (let i = 0; i < tiers; i++) {
    const rt = i / (tiers - 1);
    const yc = 2.35 + i * 1.28;
    const rad = 3.15 * (1 - rt * 0.79) * (1 + 0.10 * Math.sin(seed * 2.7 + i * 1.8));
    const h = 3.0 * (1 - rt * 0.34);
    const g = cragGeometry(seed + i * 1.73, 16, 4, snowy ? 0.23 : 0.25).clone();
    const p = g.attributes.position;
    const cols = new Float32Array(p.count * 3);
    const c = new THREE.Color();
    for (let k = 0; k < p.count; k++) {
      const f = Math.max(0, Math.min(1, p.getY(k) + 0.5));
      c.copy(dark).lerp(light, Math.pow(f, 0.8) * (0.72 + 0.28 * rt));
      cols[k * 3] = c.r; cols[k * 3 + 1] = c.g; cols[k * 3 + 2] = c.b;
    }
    g.setAttribute('color', new THREE.BufferAttribute(cols, 3));
    const mat = new THREE.Matrix4().compose(
      new THREE.Vector3(0, yc, 0),
      new THREE.Quaternion().setFromEuler(new THREE.Euler(0, seed * 0.9 + i * 0.47, 0)),
      new THREE.Vector3(rad, h, rad * (0.91 + 0.15 * Math.sin(seed + i)))
    );
    g.applyMatrix4(mat);
    foliageParts.push(g);
    if (snowy) {
      const sg = cragGeometry(seed + 7.1 + i * 2.11, 18, 4, 0.21).clone();
      const sp = sg.attributes.position;
      const sc = new Float32Array(sp.count * 3);
      const cc = new THREE.Color();
      for (let k = 0; k < sp.count; k++) {
        const f = Math.max(0, Math.min(1, sp.getY(k) + 0.5));
        // Snow sits bright on the shoulders and bluer in the folds.
        cc.copy(snowBase).lerp(snowTip, Math.pow(f, 0.55));
        sc[k * 3] = cc.r; sc[k * 3 + 1] = cc.g; sc[k * 3 + 2] = cc.b;
      }
      sg.setAttribute('color', new THREE.BufferAttribute(sc, 3));
      sg.applyMatrix4(new THREE.Matrix4().compose(
        new THREE.Vector3(0, yc + h * 0.25, 0),
        new THREE.Quaternion().setFromEuler(new THREE.Euler(0, seed * 1.3 + i * 0.8, 0)),
        new THREE.Vector3(rad * 0.81, h * 0.54, rad * 0.77)
      ));
      snowParts.push(sg);
    }
  }
  const trunk = new THREE.CylinderGeometry(0.42, 0.58, 3.3, 9, 1);
  trunk.translate(0, 1.65, 0);
  return {
    foliage: mergeGeometries(foliageParts, false),
    snow: snowParts.length ? mergeGeometries(snowParts, false) : null,
    trunk,
  };
}

function plantLegacyFirs(items, snowy) {
  if (!items.length) return;
  const variants = [0, 1, 2].map((i) => makeFirVariant(i * 3.17 + (snowy ? 11.3 : 1.4), snowy));
  const variantBoxes = variants.map((v) => {
    const b = new THREE.Box3().setFromBufferAttribute(v.trunk.attributes.position);
    b.union(new THREE.Box3().setFromBufferAttribute(v.foliage.attributes.position));
    if (v.snow) b.union(new THREE.Box3().setFromBufferAttribute(v.snow.attributes.position));
    return b;
  });
  const leafMat = new THREE.MeshStandardMaterial({
    color: 0xffffff, map: detailMaps('leaf').map, bumpMap: detailMaps('leaf').bump,
    bumpScale: 0.26, roughness: 0.86, metalness: 0.0, envMapIntensity: 0.55,
    vertexColors: true,
  });
  const snowMat = new THREE.MeshStandardMaterial({
    color: 0xffffff, map: detailMaps('snow').map, bumpMap: detailMaps('snow').bump,
    bumpScale: 0.18, roughness: 0.7, metalness: 0.0, envMapIntensity: 0.45,
    vertexColors: true,
  });
  const trunkMat = toon(0x513b2c);
  const buckets = variants.map(() => []);
  items.forEach((it, i) => buckets[i % variants.length].push(it));
  const m = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const e = new THREE.Euler();
  const p = new THREE.Vector3();
  const s = new THREE.Vector3();
  buckets.forEach((bucket, vi) => {
    if (!bucket.length) return;
    const v = variants[vi];
    const fol = new THREE.InstancedMesh(v.foliage, leafMat, bucket.length);
    const trunk = new THREE.InstancedMesh(v.trunk, trunkMat, bucket.length);
    const snow = v.snow ? new THREE.InstancedMesh(v.snow, snowMat, bucket.length) : null;
    fol.castShadow = fol.receiveShadow = true;
    trunk.castShadow = trunk.receiveShadow = true;
    if (snow) { snow.castShadow = snow.receiveShadow = true; }
    const base = snowy ? 0.86 : 0.96;
    bucket.forEach((it, j) => {
      const scale = it.s * base;
      const vbox = variantBoxes[vi];
      const trunkR = Math.max(0.38, (snowy ? 0.68 : 0.62) * scale);
      const groundInfo = { min: { x: -trunkR, z: -trunkR }, max: { x: trunkR, z: trunkR }, cx: 0, cz: 0, hx: trunkR, hz: trunkR };
      const gs = sampleTerrainFootprint(it.x, it.z, 0, groundInfo, 'circle', 1);
      // Root anchor below the lowest sampled ground around the trunk: never
      // floating, and on a slope the uphill side naturally buries the root
      // flare instead of leaving the tree hovering.
      const baseY = gs.min - 0.08;
      p.set(it.x, baseY, it.z);
      e.set(0, it.rot, 0);
      q.setFromEuler(e);
      s.set(scale, scale, scale);
      m.compose(p, q, s);
      fol.setMatrixAt(j, m); trunk.setMatrixAt(j, m); if (snow) snow.setMatrixAt(j, m);
      // Register each tree at logical-object level and give it a trunk collider.
      const canopyR = Math.max(Math.abs(vbox.min.x), Math.abs(vbox.max.x), Math.abs(vbox.min.z), Math.abs(vbox.max.z)) * scale;
      const marker = new THREE.Object3D();
      marker.position.set(it.x, baseY, it.z);
      marker.rotation.y = it.rot;
      marker.scale.setScalar(scale);
      marker.visible = false;
      scene.add(marker);
      const b = new THREE.Box3(
        new THREE.Vector3(it.x - canopyR, baseY + vbox.min.y * scale, it.z - canopyR),
        new THREE.Vector3(it.x + canopyR, baseY + vbox.max.y * scale, it.z + canopyR)
      );
      const rec = envRegister({
        kind: snowy ? 'snow-fir' : 'fir', assetKey: snowy ? 'snow-fir' : 'fir', zone: it.zone || zoneAt(it.x, it.z),
        root: marker, physics: 'static-solid', bounds: b,
        footprint: { shape: 'circle', x: it.x, z: it.z, r: canopyR * 0.9 },
        support: { type: 'terrain', mode: 'root-embed', supportY: gs.min, sampleCount: gs.count, terrainMin: gs.min, terrainMax: gs.max, relief: gs.relief },
        placement: { x: it.x, z: it.z, scale, rot: it.rot, variant: vi, instanceIndex: j, baseY },
      });
      rec.qa.ground = {
        contactKind: 'root', contactPlaneY: baseY, gapMax: 0, penetrationMax: gs.max - baseY,
        relief: gs.relief, sampleCount: gs.count, sampleRadius: trunkR,
        allowedGap: 0.015, allowedPenetration: 1.0 * scale,
      };
      const c = addCircleCollider(it.x, it.z, trunkR, baseY - 0.4, b.max.y, snowy ? 'snow fir' : 'fir');
      if (c) { c.envId = rec.id; rec.colliderIds.push(c.id); }
    });
    fol.instanceMatrix.needsUpdate = true;
    trunk.instanceMatrix.needsUpdate = true;
    if (snow) snow.instanceMatrix.needsUpdate = true;
    fol.frustumCulled = false; trunk.frustumCulled = false; if (snow) snow.frustumCulled = false;
    scene.add(trunk, fol);
    if (snow) scene.add(snow);
  });
}

function plantFirs(items, snowy) {
  if (!items.length) return;
  if (!MODELS.Phase3_GrassFirA || !MODELS.Phase3_GrassFirB) { plantLegacyFirs(items, snowy); return; }
  // Performance-managed LOD: the detailed 28k/34k-tri authored conifers are
  // used for the playable surroundings (treehouse hill, village, Ice court and
  // lake shore). The low-poly legacy firs remain only as the distant forest
  // silhouette beyond the inspected environment, saving millions of sub-pixel
  // needle triangles without weakening any near/mid view.
  // Two authored tiers: full 28k/34k-tri master firs within 140 m of the
  // playable centre, and decimated copies of the SAME authored firs (A_LOD
  // 3.9k, B_LOD 7.0k tris) for the outer forest. No primitive cone firs remain.
  const lim = 140;
  const near = [], far = [];
  for (const it of items) {
    const dx = snowy ? it.x - WORLD.ice.x : it.x, dz = snowy ? it.z - WORLD.ice.z : it.z;
    (Math.hypot(dx, dz) < lim ? near : far).push(it);
  }
  if (near.length) plantAuthoredFirs(near, snowy, false);
  if (far.length) {
    const hasLods = MODELS.Phase3_GrassFirA_LOD && MODELS.Phase3_GrassFirB_LOD;
    if (hasLods) plantAuthoredFirs(far, snowy, true); else plantAuthoredFirs(far, snowy, false);
  }
}

// Dressing the world with the CC0 kits
function dressWorldLegacy() {
  const hillFirs = [];
  const snowFirs = [];
  // woodlands on the hill
  for (let i = 0; i < 190; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(115, 330);
    const x = Math.cos(a) * r;
    const z = Math.sin(a) * r;
    if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 240) continue;
    if (Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 240) continue;
    // keep the hero view from the south-east clear: no giant trunks between
    // the default camera and the treehouse
    if (r < 185 && x > 12 && z > 8) continue;
    const scale = rr(0.95, 2.2);
    const rot = rnd() * Math.PI * 2;
    hillFirs.push({ x, z, s: scale, rot });
    addCircleCollider(x, z, Math.max(0.55, scale * 0.62), terrainHeight(x, z) - 2, terrainHeight(x, z) + 11 * scale, 'fir');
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
    place(i % 2 ? 'gingerMan' : 'gingerWoman', c.x + Math.cos(a) * r, c.z + Math.sin(a) * r, rr(1.4, 2.2), -a);
  }
  // market square: real stalls, carts, food and barrels
  for (let i = 0; i < 12; i++) {
    const x = c.x - 76 + (i % 6) * 11;
    const z = c.z - 30 + Math.floor(i / 6) * 22;
    if (CANDY_BENT.some(([dx, dz, h, r]) => Math.hypot(x - c.x - dx, z - c.z - dz) < r * 1.25 + 5)) continue;
    place(i % 3 === 0 ? 'stallRed' : i % 3 === 1 ? 'stallGreen' : 'stall', x, z, rr(6, 8), rnd() * 6.3);
    const foods = ['cake', 'cupcake', 'candyBar', 'iceCream', 'cookie', 'pie', 'apple'];
    for (let k = 0; k < 3; k++) {
      place(foods[Math.floor(rnd() * foods.length)], x + rr(-3, 3), z + rr(-3, 3), rr(2.2, 3.4), rnd() * 6.3);
    }
  }
  for (let i = 0; i < 10; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(30, 80);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    if (CANDY_BENT.some(([dx, dz, h, tr]) => Math.hypot(lx - dx, lz - dz) < tr * 1.25 + 6)) continue;
    place(rnd() > 0.5 ? 'cart' : 'cartHigh', c.x + lx, c.z + lz, rr(6, 9), -a);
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
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    if (insideIceLake(lx, lz)) continue;
    const scale = rr(0.82, 1.65);
    const rot = rnd() * 6.3;
    snowFirs.push({ x: p.x + lx, z: p.z + lz, s: scale, rot });
    addCircleCollider(p.x + lx, p.z + lz, Math.max(0.55, scale * 0.75), terrainHeight(p.x + lx, p.z + lz) - 2, terrainHeight(p.x + lx, p.z + lz) + 11 * scale, 'snow fir');
  }
  for (let i = 0; i < 26; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(96, 190);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    if (insideIceLake(lx, lz)) continue;
    place('snowPile', p.x + lx, p.z + lz, rr(6, 10), rnd() * 6.3);
  }
  for (let i = 0; i < 10; i++) {
    const a = rnd() * Math.PI * 2;
    const r = rr(40, 90);
    place('snowman', p.x + Math.cos(a) * r, p.z + Math.sin(a) * r, rr(7, 10), -a);
  }
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    place('lanternHang', p.x + Math.cos(a) * 104, p.z + Math.sin(a) * 104, rr(8, 11), -a);
  }
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2;
    place('flag', p.x + Math.cos(a) * 108, p.z + Math.sin(a) * 108, rr(9, 13), -a);
  }
  place('canoe', p.x + 118, p.z - 60, 9, 1.2, 0.16);
  plantFirs(hillFirs, false);
  plantFirs(snowFirs, true);
}

// ===========================================================================
// SPATIALLY-AWARE CANDY KINGDOM
// ===========================================================================
function nearRingBand(wx, wz, c, minR) {
  return Math.hypot(wx - c.x, wz - c.z) < minR;
}

function buildCandy() {
  const c = WORLD.candy;
  const baseY = terrainHeight(c.x, c.z);
  const g = new THREE.Group();
  g.position.set(c.x, baseY, c.z);
  scene.add(g);
  const rng = mulberry32(0xCA4D1E);
  const R = (a, b) => a + (b - a) * rng();
  const pick = (arr) => arr[Math.floor(rng() * arr.length)];
  const floorSampler = (wx, wz) => baseY + candyFloorLocal(wx - c.x, wz - c.z);

  const cream = toon(C.candyCream), vanilla = toon(C.candyVanilla), pink = toon(C.candyPink);
  const rose = toon(C.candyRose), mint = toon(C.candyMint), berry = toon(C.candyBerry);
  const icing = toon(0xfffaf2), syrup = toon(C.syrup, { transparent: true, opacity: 0.94 });
  const winMat = glowMat(0xffe0a0, 0xffb347, 1.7);
  const orbMat = glowMat(0xffd6ee, 0xff77bb, 1.6);
  const fluffs = [fluffGeometry(1.2), fluffGeometry(3.8), fluffGeometry(6.1), fluffGeometry(9.4)];
  const add = (parent, geo, mat, x, y, z, sx = 1, sy = 1, sz = 1, ry = 0, rx = 0, rz = 0) => {
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z); m.scale.set(sx, sy, sz); m.rotation.set(rx, ry, rz);
    m.castShadow = true; m.receiveShadow = true;
    parent.add(m);
    return m;
  };
  const registerDistrictGroup = (root, kind, meta = {}) => envRegister({
    root, zone: 'candy', kind, physics: meta.physics || 'static-solid',
    footprint: meta.footprint, support: meta.support || { type: 'district-floor', mode: 'flat', supportY: baseY + (meta.floor || 0) },
    colliderIds: meta.colliderIds || [], noPlacementBlock: meta.noPlacementBlock === true,
    complex: meta.complex === true, overlapGroup: meta.overlapGroup, placement: meta.placement || {},
  });
  const placeProp = (key, lx, lz, scale, rot, opts = {}) => {
    const wx = c.x + lx, wz = c.z + lz;
    const info = getAssetInfo(key);
    if (!info) return null;
    const profile = { ...(GLB_PROFILES[key] || {}), ...(opts.profile || {}) };
    const fp = footprintFromLocal(wx, wz, rot, info, profile.shape || 'circle', scale, null, profile.fpFactor ?? 1);
    const cp = clearPlacement(fp, {
      margin: opts.clearance ?? 0.8, path: opts.pathCheck !== false, full: true,
      extraCheck: opts.extraCheck,
    });
    if (!cp.ok) return null;
    return placeGLB(key, wx, wz, scale, rot, {
      ...opts, supportY: floorSampler(wx, wz), supportType: 'candy-floor', sampler: floorSampler,
      zone: 'candy', placement: { ...(opts.placement || {}), localX: lx, localZ: lz },
    });
  };
  const phase2Candy = { fountain: null, clocktower: null, variants: 0, furniture: [], carriages: [] };
  window.__phase2CandySummary = phase2Candy;

  // --- walkable city floor: three shallow tiers (no more 1.05 m cliff) -----
  const floorGroup = new THREE.Group();
  g.add(floorGroup);
  add(floorGroup, G.cyl, toon(0xdcb98d), 0, 0.06, 0, 96, 0.12, 96);
  add(floorGroup, G.cyl, syrup, 0, 0.10, 0, 88, 0.20, 88);
  const plazaMat = toon(0xe7cfb8);
  add(floorGroup, G.cyl, plazaMat, 0, 0.14, 0, 78, 0.28, 78);
  // A real raised-toned frosting street runs from the gate to the castle
  // forecourt, split across the same three tiers as the walkable disc. This
  // gives the main route a legible material rhythm instead of an empty white
  // apron, and its top surfaces match the floor heights exactly.
  const streetMatA = toon(0xf0c9bb), streetMatB = toon(0xfff0dc);
  add(floorGroup, G.box, streetMatA, -93, 0.118, 0, 10.0, 0.012, 6.4);
  add(floorGroup, G.box, streetMatB, -83, 0.198, 0, 10.0, 0.012, 6.4);
  add(floorGroup, G.box, streetMatA, -55, 0.278, 0, 46.0, 0.012, 6.4);
  for (const zs of [-1, 1]) {
    add(floorGroup, G.box, streetMatB, -93, 0.118, zs * 3.25, 10.0, 0.014, 0.28);
    add(floorGroup, G.box, streetMatB, -83, 0.198, zs * 3.25, 10.0, 0.014, 0.28);
    add(floorGroup, G.box, streetMatB, -55, 0.278, zs * 3.25, 46.0, 0.014, 0.28);
  }
  // Alternating inlaid pavers along the inner stretch (geometry, not a decal).
  for (let k = 0; k < 12; k++) {
    const px = -75 + k * 3.7;
    add(floorGroup, G.box, k % 2 ? cream : rose, px, 0.2795, 0, 3.0, 0.014, 5.2);
  }
  const floorRec = registerDistrictGroup(floorGroup, 'candy-floor', {
    physics: 'walkable-surface', footprint: { shape: 'circle', x: c.x, z: c.z, r: 96 },
    support: { type: 'district-floor', mode: 'tiered', supportY: baseY + 0.28 }, noPlacementBlock: true,
    placement: { cx: c.x, cz: c.z, tiers: [0.12, 0.20, 0.28] },
  });
  ENV.walkables.push({
    type: 'walkable-surface', id: 'candy:floor', family: 'candy-floor', ownerId: floorRec.id,
    disc: { cx: c.x, cz: c.z, radii: [78, 88, 96], heights: [0.28, 0.20, 0.12] }, kind: 'tiered-floor',
  });

  // --- curtain wall, built as one logical ring -----------------------------
  const wallR = 92, segs = 62; // authored 9.76 m bays at 9.323 m pitch (0.077 m joint overlap)
  const ring = addRingCollider(c.x, c.z, wallR, 3.4, baseY - 20, baseY + 45, Math.PI, 0.115, 'candy wall');
  const wallGroup = new THREE.Group();
  g.add(wallGroup);
  const cWallSeg = MODELS.Phase3_CandyWallSegment ? 'Phase3_CandyWallSegment' : null;
  const cWallTower = MODELS.Phase3_CandyWallTower ? 'Phase3_CandyWallTower' : null;
  const cWallSegInstances = [], cWallTowerInstances = [];
  for (let i = 0; i < segs; i++) {
    const a = (i / segs) * Math.PI * 2;
    if (Math.abs(Math.atan2(Math.sin(a - Math.PI), Math.cos(a - Math.PI))) < 0.09) continue;
    const x = Math.cos(a) * wallR, z = Math.sin(a) * wallR;
    if (cWallSeg && cWallTower) {
      const useTower = i % 6 === 0;
      (useTower ? cWallTowerInstances : cWallSegInstances).push({ x, y: 0.04, z, rot: Math.atan2(-Math.cos(a), -Math.sin(a)), s: 1.0 });
    } else {
      add(wallGroup, G.box, i % 2 ? cream : vanilla, x, 8.5, z, 9.4, 17, 3.0, -a + Math.PI / 2);
      add(wallGroup, G.sphere, i % 2 ? rose : mint, x, 18.2, z, 1.2, 1.2, 1.2);
      if (i % 6 === 0) {
        add(wallGroup, G.cyl, vanilla, x, 11, z, 5.2, 22, 5.2);
        add(wallGroup, G.cone, rose, x, 25, z, 6.2, 8.0, 6.2);
        add(wallGroup, G.sphere, orbMat, x, 30.2, z, 2.2, 2.2, 2.2);
      }
    }
  }
  if (cWallSeg) addInstancedAuthored(wallGroup, cWallSeg, cWallSegInstances);
  if (cWallTower) addInstancedAuthored(wallGroup, cWallTower, cWallTowerInstances);
  const wallRec = registerDistrictGroup(wallGroup, 'candy-wall', {
    footprint: { shape: 'ring', x: c.x, z: c.z, r: wallR, half: 1.7 },
    colliderIds: [ring.id], noPlacementBlock: true, complex: true,
    support: { type: 'district-floor', mode: 'flat', supportY: baseY }, placement: { segments: segs },
  });
  ring.envId = wallRec.id;
  if (cWallSeg || cWallTower) {
    wallRec.assetKey = cWallTower || cWallSeg;
    wallRec.phase3 = { keys: [cWallSeg, cWallTower].filter(Boolean), tag: 'authored Candy curtain wall replacement', authored: true };
  }

  // --- gate: candy-cane pillars, arch and gumball guardians ----------------
  const gateGroup = new THREE.Group();
  g.add(gateGroup);
  const gateX = -100;
  if (MODELS.Phase3_CandyGate) {
    const gm = phase2TemplateClone('Phase3_CandyGate').clone(true);
    gm.position.set(gateX, 0.18, 0); gm.rotation.y = 0; gateGroup.add(gm);
    gateGroup.userData.assetKey = 'Phase3_CandyGate';
  } else {
    for (const zs of [-1, 1]) {
      const z = zs * 11.5;
      for (let i = 0; i < 22; i++) add(gateGroup, G.cyl, i % 2 ? cream : pink, gateX, 1.8 + i * 2.1, z, 2.1, 2.1, 2.1);
      add(gateGroup, G.sphere, rose, gateX, 49.0, z, 2.6, 2.6, 2.6);
    }
    for (let i = 0; i < 21; i++) {
      const t = i / 20, a = Math.PI * t;
      add(gateGroup, G.cyl, i % 2 ? cream : pink, gateX, 35.0 + Math.sin(a) * 4.4, -11.5 * Math.cos(a), 1.2, 2.2, 1.2, 0, Math.PI / 2);
    }
    for (let i = 0; i < 7; i++) add(gateGroup, G.cyl, toon(C.timber), gateX, 25.0 + i * 1.9, 0, 0.30, 20.0, 0.30, 0, Math.PI / 2);
    for (const zs of [-1, 1]) {
      const x = gateX - 13, z = zs * 22;
      add(gateGroup, G.cyl, vanilla, x, 1.6, z, 6.4, 3.2, 6.4);
      add(gateGroup, G.sphere, pink, x, 7.4, z, 6.0, 6.0, 6.0);
      add(gateGroup, G.sphere, cream, x, 13.6, z, 4.0, 4.0, 4.0);
      for (const arm of [-1, 1]) {
        add(gateGroup, G.sphere, pink, x + arm * 5.6, 7.2, z, 2.4, 3.0, 2.4);
        add(gateGroup, G.cyl, cream, x + arm * 6.2, 11.6, z + 1.0, 0.4, 7.0, 0.4, 0, 0.2 * arm);
        add(gateGroup, G.sphere, cream, x + arm * 6.6, 15.4, z + 2.4, 1.3, 1.3, 1.3);
      }
    }
  }
  const gateCols = [];
  for (const zs of [-1, 1]) {
    gateCols.push(addCircleCollider(c.x + gateX, c.z + zs * 11.5, 2.5, baseY - 1, baseY + 51, 'candy gate pillar'));
    gateCols.push(addCircleCollider(c.x + gateX - 13, c.z + zs * 22, 6.3, baseY - 1, baseY + 19, 'candy gate guardian'));
  }
  const gateRec = registerDistrictGroup(gateGroup, 'candy-gate', {
    footprint: { shape: 'obb', x: c.x + gateX, z: c.z, hx: 5, hz: 29, rot: 0 },
    colliderIds: gateCols.map((v) => v?.id).filter(Boolean), noPlacementBlock: true, complex: true,
    support: { type: 'terrain', mode: 'flat-shelf', supportY: baseY }, placement: { localX: gateX },
  });
  for (const col of gateCols) if (col) col.envId = gateRec.id;
  if (MODELS.Phase3_CandyGate) {
    gateRec.assetKey = 'Phase3_CandyGate';
    gateRec.phase3 = { key: 'Phase3_CandyGate', tag: 'authored Candy gateway replacement', authored: true };
  }

  // --- castle complex: base tiers + straight central tower ----------------
  const castleFloor = candyFloorLocal(0, 0);
  const castleGroup = new THREE.Group();
  castleGroup.position.y = castleFloor;
  g.add(castleGroup);
  let shaftMat = null;
  if (MODELS.Phase3_CandyCastle) {
    // Phase 3: the authored Sugar-Queen's castle replaces the old cylinder
    // tiers, cone roof and striped central column. Front (+Y) is turned toward
    // the western gate (local -X).
    const cm = phase2TemplateClone('Phase3_CandyCastle').clone(true);
    cm.position.set(0, 0, 0); cm.rotation.y = Math.PI / 2; castleGroup.add(cm);
    castleGroup.userData.assetKey = 'Phase3_CandyCastle';
  } else {
  add(castleGroup, G.cyl, vanilla, 0, 9, 0, 30, 18, 30);
  add(castleGroup, G.cyl, cream, 0, 19, 0, 24, 6, 24);
  add(castleGroup, G.cyl, vanilla, 0, 23, 0, 18, 4, 18);
  for (let i = 0; i < 60; i++) {
    const a = (i / 60) * Math.PI * 2;
    add(castleGroup, G.sphere, icing, Math.cos(a) * 29.4, 17.4, Math.sin(a) * 29.4, 1.6, 3.2, 1.6);
  }
  for (let i = 0; i < 36; i++) {
    const a = (i / 36) * Math.PI * 2;
    add(castleGroup, G.sphere, icing, Math.cos(a) * 23.4, 21.4, Math.sin(a) * 23.4, 1.2, 2.2, 1.2);
  }
  const stripeCv = document.createElement('canvas');
  stripeCv.width = 128; stripeCv.height = 512;
  const sctx = stripeCv.getContext('2d');
  const bandCols = ['#e46f91', '#f8e7c8', '#d9557a', '#fff6e6', '#ef7f9e', '#f8e7c8'];
  const nBands = 16;
  for (let i = 0; i < nBands; i++) {
    const y0 = Math.floor((i / nBands) * 512), y1 = Math.ceil(((i + 1) / nBands) * 512);
    sctx.fillStyle = bandCols[i % bandCols.length]; sctx.fillRect(0, y0, 128, y1 - y0);
    sctx.fillStyle = 'rgba(255,250,240,0.85)'; sctx.fillRect(0, y0, 128, 3);
  }
  for (let i = 0; i < 90; i++) {
    sctx.fillStyle = i % 3 === 0 ? 'rgba(255,255,255,0.35)' : 'rgba(120,45,70,0.12)';
    sctx.fillRect((i * 47) % 128, (i * 83) % 512, 2, 5);
  }
  const shaftTex = new THREE.CanvasTexture(stripeCv);
  shaftTex.colorSpace = THREE.SRGBColorSpace; shaftTex.wrapS = shaftTex.wrapT = THREE.RepeatWrapping;
  shaftTex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  shaftMat = new THREE.MeshStandardMaterial({
    map: shaftTex, bumpMap: detailMaps('candy').bump, bumpScale: 0.14,
    roughness: 0.36, metalness: 0.0, envMapIntensity: 0.95,
  });
  const towerH = 74;
  const shaftGeo = new THREE.CylinderGeometry(7.4 / 11.0, 1, 1, 24);
  add(castleGroup, shaftGeo, shaftMat, 0, 25 + towerH * 0.5, 0, 11, towerH, 11);
  add(castleGroup, G.cyl, rose, 0, 25.4, 0, 11.8, 2.4, 11.8);
  add(castleGroup, G.cyl, cream, 0, 25 + towerH - 0.8, 0, 8.9, 2.4, 8.9);
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * Math.PI * 2;
    add(castleGroup, G.sphere, icing, Math.cos(a) * 8.7, 25 + towerH - 2.2, Math.sin(a) * 8.7, 0.85, 1.5, 0.85);
  }
  add(castleGroup, G.cone, rose, 0, 25 + towerH + 8.5, 0, 11.8, 19, 11.8);
  add(castleGroup, G.sphere, orbMat, 0, 25 + towerH + 20.5, 0, 5.0, 5.0, 5.0);
  for (let i = 0; i < 16; i++) {
    const a = i * 1.9, wy = 32 + i * 4.4;
    const t = Math.max(0, Math.min(1, (wy - 25) / towerH));
    const rr2 = 11.0 - t * (11.0 - 7.4);
    add(castleGroup, G.sphere, winMat, Math.cos(a) * (rr2 - 0.55), wy, Math.sin(a) * (rr2 - 0.55), 1.45, 2.05, 1.45);
  }
  }
  if (!shaftMat) shaftMat = new THREE.MeshStandardMaterial({ color: 0xe8a0b5, roughness: 0.45, metalness: 0.0 });
  const castleCol = addCircleCollider(c.x, c.z, 31, baseY + castleFloor - 0.5, baseY + castleFloor + 124.5, 'candy castle');
  const castleRec = registerDistrictGroup(castleGroup, 'candy-castle', {
    footprint: { shape: 'circle', x: c.x, z: c.z, r: 31 }, colliderIds: [castleCol.id],
    overlapGroup: 'candy-castle-complex', placement: { floor: castleFloor },
    support: { type: 'district-floor', mode: 'flat', supportY: baseY + castleFloor },
  });
  castleCol.envId = castleRec.id;
  if (MODELS.Phase3_CandyCastle) {
    castleCol.yMin = castleRec.bounds.min.y - 0.3;
    castleCol.yMax = castleRec.bounds.max.y + 0.25;
    castleRec.assetKey = 'Phase3_CandyCastle';
    castleRec.phase3 = { key: 'Phase3_CandyCastle', tag: 'authored Candy castle landmark replacement', authored: true };
  }

  // --- six leaning towers: smooth continuous shafts, groups + colliders ----
  const beltGeo = new THREE.TorusGeometry(1, 0.045, 10, 48);
  const towerRecords = [];
  const phase3TowerKeys = ['Phase3_CandyTowerA', 'Phase3_CandyTowerB', 'Phase3_CandyTowerC', 'Phase3_CandyTowerD', 'Phase3_CandyTowerE', 'Phase3_CandyTowerF'].filter((k) => MODELS[k]);
  for (let ti = 0; ti < CANDY_BENT.length; ti++) {
    const [dx, dz, h, r, bendX] = CANDY_BENT[ti];
    const totalH = 22 + h;
    const leanZ = Math.sin(dx * 13.7 + dz * 7.1) * 3.2;
    const tg = new THREE.Group();
    g.add(tg);
    const tf = candyFloorLocal(dx, dz);
    tg.position.y = tf;
    const tkey = phase3TowerKeys[ti] || null;
    if (tkey) {
      const tInfo = getAssetInfo(tkey);
      const tSc = Math.min(1.22, Math.max(0.88, r / Math.max(tInfo.hx, tInfo.hz, 1)));
      const tm = phase2TemplateClone(tkey).clone(true);
      tm.position.set(dx, -tInfo.min.y * tSc, dz); tm.rotation.y = Math.atan2(dx, dz); tm.scale.setScalar(tSc);
      tg.add(tm); tg.userData.assetKey = tkey; tg.userData.authoredScale = tSc;
    } else {
      const towerMesh = add(tg, bentTowerGeometry(totalH, r, bendX, leanZ), shaftMat, dx, 0, dz, 1, 1, 1);
      towerMesh.castShadow = true;
      for (const t of [0.30, 0.59, 0.86]) {
        const bx = dx + bendX * t * t, bz = dz + leanZ * t * t;
        const br = r * (1 - 0.34 * t);
        add(tg, beltGeo, icing, bx, totalH * t, bz, br * 1.035, br * 1.035, br * 1.035, 0, Math.PI / 2, 0);
      }
      for (let k = 0; k < 9; k++) {
        const t = 0.16 + k * 0.088, a = k * 2.28 + dx * 0.17;
        const bx = dx + bendX * t * t, bz = dz + leanZ * t * t, br = r * (1 - 0.34 * t);
        add(tg, G.sphere, winMat, bx + Math.cos(a) * br * 0.965, totalH * t, bz + Math.sin(a) * br * 0.965, 1.25, 1.75, 1.25);
      }
      add(tg, G.cyl, cream, dx, 1.8, dz, r * 1.28, 3.6, r * 1.28);
      add(tg, G.cyl, rose, dx, 3.8, dz, r * 1.18, 1.1, r * 1.18);
      add(tg, G.sphere, icing, dx, 4.6, dz, r * 1.15, 0.55, r * 1.15);
      add(tg, G.cone, rose, dx + bendX, totalH + r * 1.5, dz + leanZ, r * 1.3, r * 3.0, r * 1.3);
      add(tg, G.sphere, orbMat, dx + bendX, totalH + r * 3.4, dz + leanZ, r * 0.62, r * 0.62, r * 0.62);
    }
    const col = addCircleCollider(c.x + dx, c.z + dz, r * 1.28, baseY + tf - 1, baseY + tf + 24 + h, 'candy tower');
    const rec = registerDistrictGroup(tg, 'candy-tower', {
      footprint: { shape: 'circle', x: c.x + dx, z: c.z + dz, r: r * 1.28 },
      colliderIds: [col.id], overlapGroup: 'candy-castle-complex', floor: tf,
      support: { type: 'district-floor', mode: 'flat', supportY: baseY + tf },
      placement: { localX: dx, localZ: dz, height: totalH, baseRadius: r, bendX, leanZ },
    });
    col.envId = rec.id;
    if (tkey) {
      col.yMin = rec.bounds.min.y - 0.3; col.yMax = rec.bounds.max.y + 0.25;
      rec.assetKey = tkey; rec.phase3 = { key: tkey, tag: 'individually authored leaning-tower replacement', authored: true };
    }
    towerRecords.push(rec);
  }

  // --- juice fountain, inside the plaza ------------------------------------
  const fx = -46, fz = 34, ff = candyFloorLocal(fx, fz);
  // Phase 2 public plaza landmark: replace the former three-cylinder fountain
  // with the authored Candy Fountain and surround it with a 24-sector inlaid
  // macaron paving ring (merged into four draw calls by colour).
  const plazaMats = [
    new THREE.MeshStandardMaterial({ color: 0xf1b9c6, roughness: 0.46, metalness: 0.0 }),
    new THREE.MeshStandardMaterial({ color: 0xf3e0c5, roughness: 0.50, metalness: 0.0 }),
    new THREE.MeshStandardMaterial({ color: 0xa7dbc7, roughness: 0.44, metalness: 0.0 }),
    new THREE.MeshStandardMaterial({ color: 0xd2b5eb, roughness: 0.46, metalness: 0.0 }),
  ];
  for (let k = 0; k < 24; k++) {
    const geo = new THREE.RingGeometry(k % 2 ? 4.72 : 4.46, 8.65, 3, 2, k * Math.PI * 2 / 24 + 0.008, Math.PI * 2 / 24 - 0.016);
    geo.rotateX(-Math.PI / 2);
    geo.translate(fx, ff + 0.018 + (k % 3) * 0.0007, fz);
    plazaMats[k % 4]._sectors = plazaMats[k % 4]._sectors || [];
    plazaMats[k % 4]._sectors.push(geo);
  }
  for (const mat of plazaMats) {
    const geos = mat._sectors || [];
    delete mat._sectors;
    if (!geos.length) continue;
    const merged = mergeGeometries(geos);
    const mesh = new THREE.Mesh(merged, mat);
    mesh.receiveShadow = true; mesh.name = 'candy-fountain-plaza-paving'; g.add(mesh);
  }
  for (const [r0, r1, mat, name] of [[8.70, 9.05, plazaMats[1], 'outer cream rim'], [3.22, 3.52, rose, 'inner rose rim'], [3.52, 3.72, plazaMats[1], 'inner cream rim']]) {
    const geo = new THREE.RingGeometry(r0, r1, 48, 1); geo.rotateX(-Math.PI / 2); geo.translate(fx, ff + 0.024, fz);
    const mesh = new THREE.Mesh(geo, mat); mesh.receiveShadow = true; mesh.name = 'candy-fountain-plaza-' + name; g.add(mesh);
  }
  const fountainKey = MODELS.Phase2_CandyFountain ? 'Phase2_CandyFountain' : null;
  const fountainGroup = new THREE.Group();
  fountainGroup.position.set(fx, ff, fz);
  g.add(fountainGroup);
  let fountainRec, fCol;
  if (fountainKey) {
    const fm = phase2TemplateClone(fountainKey).clone(true);
    fm.name = 'Candy_Fountain_Plaza';
    fountainGroup.add(fm);
    fCol = addCircleCollider(c.x + fx, c.z + fz, 3.35, baseY + ff - 0.5, baseY + ff + 8.0, 'candy fountain');
    fountainRec = registerDistrictGroup(fountainGroup, 'candy-fountain', {
      footprint: { shape: 'circle', x: c.x + fx, z: c.z + fz, r: 3.62 }, colliderIds: [fCol.id],
      floor: ff, overlapGroup: 'candy-castle-complex', placement: { localX: fx, localZ: fz, phase2: true, asset: fountainKey + '.glb' },
    });
    fountainRec.assetKey = fountainKey;
    fountainRec.phase2 = { key: fountainKey, tag: 'Candy Fountain public plaza', authored: true, triangles: getAssetStats(fountainKey) };
  } else {
    add(fountainGroup, G.cyl, rose, 0, 1.4, 0, 8.0, 2.8, 8.0);
    add(fountainGroup, G.cyl, icing, 0, 3.0, 0, 9.0, 0.6, 9.0);
    fCol = addCircleCollider(c.x + fx, c.z + fz, 3.35, baseY + ff - 0.5, baseY + ff + 8.0, 'candy fountain');
    fountainRec = registerDistrictGroup(fountainGroup, 'candy-fountain', {
      footprint: { shape: 'circle', x: c.x + fx, z: c.z + fz, r: 3.62 }, colliderIds: [fCol.id], floor: ff,
      overlapGroup: 'candy-castle-complex', placement: { localX: fx, localZ: fz },
    });
  }
  fCol.envId = fountainRec.id;
  phase2Candy.fountain = fountainRec;

  // --- town houses: deterministic, collision-checked, stacked from floor ---
  const houseKinds = ['dome', 'mint', 'wafer'];
  const houseRecords = [];
  let heroShopPlaced = false;
  let clocktowerPlaced = false;
  let phase2VariantHouses = 0;
  const PHASE2_HOUSE_BUDGET = 70;
  // Sugarplum Confectionery has a reserved site independent of the deterministic
  // candidate stream. Registering it before the generic house loop guarantees
  // the benchmark shop is never displaced when newer authored variants or the
  // smaller Phase 2 fountain footprint free additional lots elsewhere.
  if (MODELS.heroCandyShop) {
    const hsx = -60.493386635779196, hsz = -16.845428211134006;
    const hsFloor = candyFloorLocal(hsx, hsz), hswx = c.x + hsx, hswz = c.z + hsz;
    const hsR = 4.422048472166061;
    const hs = celify(MODELS.heroCandyShop.clone(true));
    hs.name = 'Sugarplum_Confectionery_benchmark';
    hs.position.set(hsx, hsFloor, hsz); hs.rotation.y = Math.PI; g.add(hs);
    const hb = computeWorldBounds(hs);
    const hcol = addCircleCollider(hswx, hswz, hsR + 0.25, hb.min.y - 0.2, hb.max.y + 0.2, 'candy house');
    const hrec = registerDistrictGroup(hs, 'candy-house', {
      footprint: { shape: 'circle', x: hswx, z: hswz, r: hsR + 0.3 },
      colliderIds: [hcol.id], floor: hsFloor,
      support: { type: 'district-floor', mode: 'flat', supportY: baseY + hsFloor },
      placement: {
        localX: hsx, localZ: hsz, houseKind: 'sugarplum-confectionery', width: 8.0, houseR: hsR,
        ring: 1, benchmark: true, asset: 'Sugarplum_Confectionery.glb', facing: '+Z local (main street)',
      },
    });
    hcol.envId = hrec.id; hrec.assetKey = 'heroCandyShop';
    hrec.benchmark = {
      asset: 'Sugarplum_Confectionery', tier: 'Candy Kingdom heroine shop',
      source: 'atlas/benchmark/sources/Sugarplum_Confectionery.blend', triangles: getAssetStats('heroCandyShop'),
    };
    houseRecords.push(hrec); heroShopPlaced = true;
  }
  for (let ringI = 0; ringI < 3; ringI++) {
    const radius = 44 + ringI * 15, count = 11 + ringI * 5;
    for (let i = 0; i < count; i++) {
      for (let attempt = 0; attempt < 4; attempt++) {
        const a = (i / count) * Math.PI * 2 + ringI * 0.37 + R(-0.07, 0.07) + attempt * 0.09;
        const rr0 = radius + R(-3.8, 3.8);
        const x = Math.cos(a) * rr0, z = Math.sin(a) * rr0;
        const kind = pick(houseKinds);
        const w = R(6.0, 8.2);
        const houseR = kind === 'wafer' ? w * 0.58 : kind === 'dome' ? w * 0.63 : 3.8;
        const wx = c.x + x, wz = c.z + z;
        const fp = { shape: 'circle', x: wx, z: wz, r: houseR + 0.35 };
        if (nearTrail(wx, wz, houseR + 0.8)) continue;
        if (!clearPlacement(fp, { margin: 0.75, path: false, full: true }).ok) continue;
        const floor = candyFloorLocal(x, z);
        // Replace the south-side town house at local (-60.49, -16.85) with the
        // authored Sugarplum Confectionery. Its circular collision footprint
        // and floor datum are unchanged, but the shop front turns to face the
        // main street (+Z local) instead of the castle.
        if (!heroShopPlaced && MODELS.heroCandyShop
            && Math.abs(x + 60.493386635779196) < 0.18
            && Math.abs(z + 16.845428211134006) < 0.18) {
          const hs = celify(MODELS.heroCandyShop.clone(true));
          hs.name = 'Sugarplum_Confectionery_benchmark';
          hs.position.set(x, floor, z);
          hs.rotation.y = Math.PI;
          g.add(hs);
          const hb = computeWorldBounds(hs);
          const col = addCircleCollider(wx, wz, houseR + 0.25, hb.min.y - 0.2, hb.max.y + 0.2, 'candy house');
          const rec = registerDistrictGroup(hs, 'candy-house', {
            footprint: { shape: 'circle', x: wx, z: wz, r: houseR + 0.3 },
            colliderIds: [col.id], floor,
            support: { type: 'district-floor', mode: 'flat', supportY: baseY + floor },
            placement: {
              localX: x, localZ: z, houseKind: 'sugarplum-confectionery', width: 8.0, houseR,
              ring: ringI, benchmark: true, asset: 'Sugarplum_Confectionery.glb', facing: '+Z local (main street)',
            },
          });
          col.envId = rec.id;
          rec.assetKey = 'heroCandyShop';
          rec.benchmark = {
            asset: 'Sugarplum_Confectionery', tier: 'Candy Kingdom heroine shop',
            source: 'atlas/benchmark/sources/Sugarplum_Confectionery.blend',
            triangles: getAssetStats('heroCandyShop'),
          };
          houseRecords.push(rec);
          heroShopPlaced = true;
          break;
        }
        // Civic landmark: replace the existing north-plaza house at
        // (-18.09, 42.37) with the authored Candy Clocktower / Town Hall. It
        // turns toward the fountain plaza while keeping the candidate footprint.
        if (!clocktowerPlaced && MODELS.Phase2_CandyClocktower
            && Math.abs(x + 18.093064844492606) < 0.18
            && Math.abs(z - 42.36839091345566) < 0.18) {
          const key = 'Phase2_CandyClocktower';
          const cit = getAssetInfo(key);
          const rot = Math.atan2(-(-46 - x), -(34 - z));
          const ct = phase2TemplateClone(key).clone(true);
          ct.name = 'Candy_Clocktower_TownHall';
          ct.position.set(x, floor, z); ct.rotation.y = rot; g.add(ct);
          const ctb = computeWorldBounds(ct);
          const fpR = Math.max(houseR + 0.3, Math.max(cit.hx, cit.hz) * 0.93);
          const col = addCircleCollider(wx, wz, fpR * 0.93, ctb.min.y - 0.2, ctb.max.y + 0.2, 'candy house');
          const rec = registerDistrictGroup(ct, 'candy-house', {
            footprint: { shape: 'circle', x: wx, z: wz, r: fpR }, colliderIds: [col.id], floor,
            support: { type: 'district-floor', mode: 'flat', supportY: baseY + floor },
            placement: { localX: x, localZ: z, houseKind: 'candy-clocktower-town-hall', width: 10.0, houseR, ring: ringI, phase2: true, asset: key + '.glb' },
          });
          col.envId = rec.id; rec.assetKey = key;
          rec.phase2 = { key, tag: 'Candy civic clocktower & town hall', authored: true, triangles: getAssetStats(key) };
          houseRecords.push(rec); clocktowerPlaced = true; break;
        }
        // Progressive replacement of the primitive round houses with authored
        // frosting townhouse variants, using the exact measured footprint.
        if (phase2VariantHouses < PHASE2_HOUSE_BUDGET) {
          const vkey = PHASE2_CANDY_TOWNHOUSES[phase2VariantHouses % PHASE2_CANDY_TOWNHOUSES.length];
          if (MODELS[vkey]) {
            const vi = getAssetInfo(vkey);
            const vr = Math.max(houseR + 0.3, Math.max(vi.hx, vi.hz) * 0.97);
            const vfp = { shape: 'circle', x: wx, z: wz, r: vr };
            if (clearPlacement(vfp, { margin: 0.42, path: false, full: true }).ok) {
              const vh = phase2TemplateClone(vkey).clone(true);
              vh.position.set(x, floor, z); vh.rotation.y = Math.atan2(x, z); g.add(vh);
              const vhb = computeWorldBounds(vh);
              const vcol = addCircleCollider(wx, wz, vr * 0.95, vhb.min.y - 0.2, vhb.max.y + 0.2, 'candy house');
              const vrec = registerDistrictGroup(vh, 'candy-house', {
                footprint: vfp, colliderIds: [vcol.id], floor,
                support: { type: 'district-floor', mode: 'flat', supportY: baseY + floor },
                placement: { localX: x, localZ: z, houseKind: 'phase2-' + vkey.replace('Phase2_CandyTownhouse', 'townhouse-'), width: 7.4, houseR, ring: ringI, phase2: true, asset: vkey + '.glb' },
              });
              vcol.envId = vrec.id; vrec.assetKey = vkey;
              vrec.phase2 = { key: vkey, tag: 'authored townhouse replacement', authored: true, triangles: getAssetStats(vkey) };
              if (vkey.startsWith('Phase3_')) vrec.phase3 = { key: vkey, tag: 'authored Phase 3 townhouse replacement', authored: true, triangles: getAssetStats(vkey) };
              houseRecords.push(vrec); phase2VariantHouses++; break;
            }
          }
        }
        // Phase 3 guarantee: if the strict-footprint pass above is blocked,
        // place an authored variant within the candidate's original cleared
        // lot radius instead of falling back to a primitive cylinder/dome/box.
        // This is how the final remaining generic Candy houses were retired.
        if (phase2VariantHouses < PHASE2_HOUSE_BUDGET) {
          const avail = PHASE2_CANDY_TOWNHOUSES.filter((k) => MODELS[k]);
          if (avail.length) {
            const vkey = avail[(phase2VariantHouses + ringI * 3 + i) % avail.length];
            const vi = getAssetInfo(vkey);
            const vr = Math.max(houseR + 0.3, Math.max(vi.hx, vi.hz) * 0.86);
            const vfp = { shape: 'circle', x: wx, z: wz, r: vr };
            const vh = phase2TemplateClone(vkey).clone(true);
            vh.position.set(x, floor, z); vh.rotation.y = Math.atan2(x, z); g.add(vh);
            const vhb = computeWorldBounds(vh);
            const vcol = addCircleCollider(wx, wz, vr * 0.93, vhb.min.y - 0.2, vhb.max.y + 0.2, 'candy house');
            const vrec = registerDistrictGroup(vh, 'candy-house', {
              footprint: vfp, colliderIds: [vcol.id], floor,
              support: { type: 'district-floor', mode: 'flat', supportY: baseY + floor },
              placement: { localX: x, localZ: z, houseKind: 'phase3-' + vkey.replace('Phase3_CandyHouse', 'townhouse-'), width: 7.4, houseR, ring: ringI, phase2: true, phase3: true, asset: vkey + '.glb' },
            });
            vcol.envId = vrec.id; vrec.assetKey = vkey;
            vrec.phase2 = { key: vkey, tag: 'Phase 3 authored townhouse replacement', authored: true, triangles: getAssetStats(vkey) };
            vrec.phase3 = { key: vkey, tag: 'authored Phase 3 townhouse replacement', authored: true, triangles: getAssetStats(vkey) };
            houseRecords.push(vrec); phase2VariantHouses++; break;
          }
        }
        const hg = new THREE.Group();
        hg.position.set(x, floor, z);
        g.add(hg);
        let windowZ = -w * 0.52, windowY = 4.4;
        if (kind === 'mint') {
          for (let k = 0; k < 6; k++) add(hg, G.cyl, k % 2 ? mint : cream, 0, 0.95 + k * 1.9, 0, 3.4, 1.92, 3.4);
          add(hg, G.cone, rose, 0, 13.55, 0, 4.0, 5.4, 4.0, 0);
          windowZ = -3.42; windowY = 4.6;
        } else if (kind === 'wafer') {
          add(hg, G.box, vanilla, 0, 3.4, 0, w, 6.8, w * 0.85, 0);
          add(hg, G.cyl, rose, 0, 8.2, 0, 3.0, w * 0.9, 3.0, 0, 0, Math.PI / 2);
          add(hg, G.box, cream, 0, 6.95, 0, w * 1.04, 0.3, w * 0.89, 0);
          windowZ = -w * 0.425 - 0.05; windowY = 4.1;
        } else {
          const ry2 = w * 0.6, bodyY = ry2 * 0.98, coneH = 4.6;
          add(hg, G.sphere, pink, 0, bodyY, 0, w * 0.63, ry2, w * 0.63);
          add(hg, G.cone, cream, 0, bodyY + ry2 * 0.62 + coneH * 0.5, 0, w * 0.6, coneH, w * 0.6, 0);
          windowZ = -w * 0.52; windowY = bodyY * 0.8;
        }
        add(hg, G.box, toon(C.door), 0.95, 1.25, windowZ + 0.2, 1.25, 2.3, 0.24);
        add(hg, G.sphere, winMat, -0.9, windowY, windowZ, 0.95, 1.2, 0.55);
        hg.rotation.y = Math.atan2(x, z);
        const hb = computeWorldBounds(hg);
        const col = addCircleCollider(wx, wz, houseR + 0.25, hb.min.y - 0.2, hb.max.y + 0.2, 'candy house');
        const rec = registerDistrictGroup(hg, 'candy-house', {
          footprint: { shape: 'circle', x: wx, z: wz, r: houseR + 0.3 },
          colliderIds: [col.id], floor,
          support: { type: 'district-floor', mode: 'flat', supportY: baseY + floor },
          placement: { localX: x, localZ: z, houseKind: kind, width: w, houseR, ring: ringI },
        });
        col.envId = rec.id;
        houseRecords.push(rec);
        break;
      }
    }
  }
  phase2Candy.variants = phase2VariantHouses;
  phase2Candy.clocktower = houseRecords.find((r) => r.assetKey === 'Phase2_CandyClocktower') || null;

  // --- Phase 2 authored street life: carriage, display cart, lamps, signpost,
  // benches and decorative fixtures placed before market stalls so those later
  // deterministic finders naturally keep clear of them.
  {
    const addP2Prop = (key, lx, lz, scale, rot, profile, tag, extra = {}) => {
      if (!MODELS[key]) return null;
      const rec = placeProp(key, lx, lz, scale, rot, {
        ...extra, profile, kind: key, label: 'phase2:' + key,
        placement: { ...(extra.placement || {}), phase2: true, role: tag },
      });
      if (rec) rec.phase2 = { key, tag, authored: true, triangles: getAssetStats(key) };
      return rec;
    };
    const tryProp = (key, cands, scale, profile, tag, opts = {}) => {
      for (const [lx, lz, rot] of cands) {
        const rec = addP2Prop(key, lx, lz, scale, lz === null ? 0 : rot, profile, tag, opts);
        if (rec) return rec;
      }
      return null;
    };
    const P_lamp = { shape: 'circle', mode: 'rigid', embed: 0.025, contactKind: 'base', maxGapFactor: 0.03, physics: 'static-solid', collider: { type: 'circle', factor: 0.70 } };
    const P_sign = { shape: 'circle', mode: 'rigid', embed: 0.025, contactKind: 'base', maxGapFactor: 0.03, physics: 'static-solid', collider: { type: 'circle', factor: 0.68 } };
    const P_bench = { shape: 'obb', mode: 'rigid', embed: 0.02, contactKind: 'base', maxGapFactor: 0.025, physics: 'static-solid', collider: { type: 'obb', factor: 0.9 } };
    const P_cart = { shape: 'obb', mode: 'rigid', embed: 0.025, contactKind: 'base', maxGapFactor: 0.03, physics: 'static-solid', collider: { type: 'obb', factor: 0.86 } };
    const P_car = { shape: 'obb', mode: 'rigid', embed: 0.035, contactKind: 'base', maxGapFactor: 0.035, physics: 'static-solid', collider: { type: 'obb', factor: 0.88 } };
    const z=undefined; // (keeps local coordinates explicit in the candidate tables below)
    // Four lamps around the fountain plaza rim.
    for (const [ang, fallback] of [[0.12, 9.5], [1.65, 9.5], [3.28, 9.5], [4.93, 9.5]]) {
      const lx = fx + Math.cos(ang) * fallback, lz = fz + Math.sin(ang) * fallback;
      const rec = tryProp('Phase2_CandyLamp', [[lx, lz, ang + Math.PI], [fx + Math.cos(ang + 0.25) * 9.2, fz + Math.sin(ang + 0.25) * 9.2, ang]], 1.02, P_lamp, 'Fountain plaza lamp', { clearance: 0.45, pathCheck: false });
      if (rec) phase2Candy.furniture.push(rec);
    }
    // Main-street lamps between the stalls and shopfronts (outside the walk lane).
    for (const [lx, lz, rot] of [[-91.0, 5.45, Math.PI], [-79.0, -5.45, 0], [-67.0, 5.45, Math.PI], [-55.0, -5.45, 0], [-43.6, 5.45, Math.PI]]) {
      const rec = tryProp('Phase2_CandyLamp', [[lx, lz, rot], [lx + 1.2, lz + (lz > 0 ? 0.45 : -0.45), rot]], 1.0, P_lamp, 'Main-street lamp', { clearance: 0.38, pathCheck: false });
      if (rec) phase2Candy.furniture.push(rec);
    }
    // Swirled signpost at the street mouth to the plaza.
    const sign = tryProp('Phase2_CandySignpost', [[-38.2, 25.8, -0.76], [-36.3, 23.6, -0.65], [-39.6, 22.4, -0.95], [-34.2, 28.0, -0.6]], 1.32, P_sign, 'Plaza signpost', { clearance: 0.45, pathCheck: false });
    if (sign) phase2Candy.furniture.push(sign);
    // Curl-backed benches ringing the fountain paving, facing inward.
    for (const ang of [0.35, 0.93, 2.45, 3.12, 4.10, 5.12, 5.82]) {
      const rr = 10.9, lx = fx + Math.cos(ang) * rr, lz = fz + Math.sin(ang) * rr;
      const rot = Math.atan2(Math.cos(ang), Math.sin(ang));
      const rec = tryProp('Phase2_CandyBench', [[lx, lz, rot], [fx + Math.cos(ang + 0.16) * 11.4, fz + Math.sin(ang + 0.16) * 11.4, rot + 0.16]], 1.16, P_bench, 'Fountain promenade bench', { clearance: 0.5, pathCheck: false });
      if (rec) phase2Candy.furniture.push(rec);
    }
    // Two additional benches along the market street, turned toward the lane.
    for (const [lx, lz, rot] of [[-72.0, 5.6, 0], [-60.0, -5.7, Math.PI], [-84.0, -5.7, Math.PI]]) {
      const rec = tryProp('Phase2_CandyBench', [[lx, lz, rot], [lx + 1.4, lz + 0.3, rot]], 1.08, P_bench, 'Market-street bench', { clearance: 0.45, pathCheck: false });
      if (rec) phase2Candy.furniture.push(rec);
    }
    // Confectionery display cart outside Sugarplum and one on the plaza.
    for (const cands of [[[-59.3, -8.4, Math.PI], [-61.3, -8.0, Math.PI], [-57.4, -8.7, Math.PI]], [[-38.9, 29.2, -0.8], [-37.2, 27.2, -0.7], [-40.0, 26.8, -1.0]]]) {
      const rec = tryProp('Phase2_CandyDisplayCart', cands, 1.55, P_cart, 'Confectionery display cart', { clearance: 0.55, pathCheck: false });
      if (rec) phase2Candy.furniture.push(rec);
    }
    // Authored delivery carriages on the main street and at the plaza approach.
    const carCands = [
      [-76.2, -6.0, -Math.PI / 2], [-79.0, 6.0, Math.PI / 2], [-67.0, -6.3, -Math.PI / 2],
      [-52.0, 6.0, Math.PI / 2], [-54.5, 19.5, -0.52], [-37.2, 18.2, -0.82], [-70.0, 18.8, -0.3],
    ];
    for (let ci = 0; ci < carCands.length && phase2Candy.carriages.length < 2; ci++) {
      const [lx, lz, rot] = carCands[ci];
      const rec = addP2Prop('Phase2_CandyCarriage', lx, lz, 1.06, rot, P_car, 'Sugarplum delivery carriage', { clearance: 0.65, pathCheck: false });
      if (rec) phase2Candy.carriages.push(rec);
    }
    // Optional bollards / planters if the furniture team exported them.
    for (const key of ['Phase2_CandyBollard', 'Phase2_CandyPlanter']) {
      if (!MODELS[key]) continue;
      for (const [lx, lz] of [[-92.0, 3.8], [-92.0, -3.8], [-88.6, 3.9], [-88.6, -3.9], [-42.0, 22.5], [-42.0, 45.5]]) {
        const rec = tryProp(key, [[lx, lz, 0], [lx + 0.5, lz + (lz > 0 ? 0.4 : -0.4), 0]], 1.05, P_lamp, 'Market bollard / planter', { clearance: 0.35, pathCheck: false });
        if (rec) phase2Candy.furniture.push(rec);
      }
    }
  }

  // --- market: real GLB stalls on the main street, food seated on counters --
  const FOOD_SCALES = { cake: 0.42, pie: 0.28, cupcake: 0.85, iceCream: 0.95, cookie: 1.2, candyBar: 1.5, apple: 1.25 };
  const FOOD_SETS = [
    ['cake', 'cupcake', 'iceCream'], ['pie', 'cookie', 'apple'], ['candyBar', 'cake', 'cupcake'],
    ['iceCream', 'pie', 'cookie'], ['apple', 'candyBar', 'cake'], ['cupcake', 'pie', 'iceCream'],
  ];
  const stallKinds = ['stallRed', 'stallGreen', 'stall'];
  const stallRecords = [];
  const stallCandidates = [];
  for (const side of [-1, 1]) {
    for (let row = 0; row < 2; row++) {
      for (let k = 0; k < 6; k++) {
        stallCandidates.push({ lx: -89 + k * 7.6 + (row ? 2.0 : 0), lz: side * (11.8 + row * 3.7), side });
      }
    }
  }
  for (let ci = 0; ci < stallCandidates.length && stallRecords.length < 10; ci++) {
    const cand = stallCandidates[(ci * 7 + 3) % stallCandidates.length];
    if (!cand || cand.used) continue;
    cand.used = true;
    const key = stallKinds[stallRecords.length % stallKinds.length];
    const scale = 2.8 + R(0, 0.25);
    // Face the counter toward the main street on both sides. (The old rotation
    // put the awning back and bare table towards the visitor.)
    const rot = cand.side > 0 ? 0 : Math.PI;
    const rec = placeProp(key, cand.lx, cand.lz, scale, rot, { clearance: 0.9, pathCheck: true });
    if (!rec) continue;
    const foods = FOOD_SETS[stallRecords.length % FOOD_SETS.length];
    const zSlots = [-0.33, -0.17, 0, 0.17, 0.33];
    for (let fi = 0; fi < zSlots.length; fi++) {
      const food = foods[(fi + stallRecords.length) % foods.length];
      const fsc = FOOD_SCALES[food] * (Math.abs(zSlots[fi]) > 0.3 ? 0.82 : 0.94);
      const rotOff = fi < 3 ? R(-0.3, 0.3) : (fi === 3 ? 0.16 : -0.16);
      try { placeOnAssetSurface(rec, food, 'counter', 0, zSlots[fi], fsc, rotOff); } catch {}
    }
    stallRecords.push(rec);
  }

  // The authored market awnings are single-sided in the source GLB; seen from
  // the rear they vanished into "bare tables with wings". Render both sides.
  for (const rec of stallRecords) {
    rec.root.traverse((o) => {
      if (!o.isMesh || !o.material) return;
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of mats) { m.side = THREE.DoubleSide; m.needsUpdate = true; }
    });
  }

  // --- carts, barrels, benches and street lanterns: deterministic clearance --
  const cartRecords = [];
  for (let i = 0, tries = 0; i < 6 && tries < 80; tries++) {
    const a = R(0, Math.PI * 2), r = R(33, 76);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    const key = rng() > 0.55 ? 'cartHigh' : 'cart';
    const rec = placeProp(key, lx, lz, R(2.7, 3.25), -a + R(-0.2, 0.2), { clearance: 1.2, pathCheck: true });
    if (rec) { cartRecords.push(rec); i++; }
  }
  const barrelRecords = [];
  for (let i = 0, tries = 0; i < 14 && tries < 180; tries++) {
    const a = R(0, Math.PI * 2), r = R(32, 85);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    const rec = placeProp('barrel', lx, lz, R(1.0, 1.35), R(0, Math.PI * 2), { clearance: 0.55, pathCheck: true });
    if (rec) { barrelRecords.push(rec); i++; }
  }
  const lanternRecords = [];
  for (let i = 0, tries = 0; i < 12 && tries < 70; tries++) {
    const a = R(0, Math.PI * 2), r = R(80.5, 86);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    if (Math.abs(Math.atan2(Math.sin(a - Math.PI), Math.cos(a - Math.PI))) < 0.28) continue;
    // Lanterns stand on the raised candy paving; override the generic terrain
    // embed so their plinths sit on the tier rather than 0.27 m inside it.
    const rec = placeProp('lantern', lx, lz, R(2.5, 2.95), -a, { clearance: 0.5, pathCheck: true, profile: { embed: 0.01 } });
    if (rec) { lanternRecords.push(rec); i++; }
  }
  const benchRecords = [];
  for (let i = 0, tries = 0; i < 8 && tries < 110; tries++) {
    const a = R(0, Math.PI * 2), r = R(70, 85);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    const rec = placeProp('hollyBench', lx, lz, R(1.7, 2.0), -a + Math.PI / 2, { clearance: 0.8, pathCheck: true });
    if (rec) { benchRecords.push(rec); i++; }
  }

  // --- lollipop avenue follows the real approach trail ---------------------
  const candyTrail = TRAILS[0];
  const lollipopRecords = [];
  for (const side of [-1, 1]) {
    for (let k = 0; k < 8; k++) {
      const p = polylinePoint(candyTrail.points, 0.69 + k * 0.036);
      const off = (11.2 + (k % 2) * 1.4) * side;
      const wx = p.x + p.nx * off, wz = p.z + p.nz * off;
      const lx = wx - c.x, lz = wz - c.z;
      const rad = Math.hypot(lx, lz);
      if (rad < 101.5 || rad > 204) continue;
      const fp = { shape: 'circle', x: wx, z: wz, r: 2.9 };
      if (nearestOnPolyline(wx, wz, candyTrail.points).d < candyTrail.halfWidth + 3.5) continue;
      if (!clearPlacement(fp, { margin: 0.8, path: false, full: true }).ok) continue;
      const h = 11 + R(0, 8);
      const lg = new THREE.Group();
      g.add(lg);
      const lolliKeys = ['Phase4_CandyLollipopTreeA', 'Phase4_CandyLollipopTreeB', 'Phase4_CandyLollipopTreeC'].filter((kk) => MODELS[kk]);
      let lolliKey = null, lolliScale = 1;
      if (lolliKeys.length) {
        lolliKey = lolliKeys[lollipopRecords.length % lolliKeys.length];
        const lInfo = getAssetInfo(lolliKey);
        lolliScale = Math.max(0.78, Math.min(1.18, h / 15.0));
        const lm = phase2TemplateClone(lolliKey).clone(true);
        lm.scale.setScalar(lolliScale); lm.position.y = -lInfo.min.y * lolliScale - 0.035; lm.rotation.y = R(0, Math.PI * 2);
        lg.position.set(lx, 0, lz); lg.add(lm); lg.userData.assetKey = lolliKey;
      } else {
        lg.position.set(lx, -0.18, lz);
        add(lg, G.cyl, icing, 0, h * 0.5, 0, 0.45, h, 0.45);
        add(lg, G.cyl, k % 2 ? pink : mint, 0, h, 0, 3.0, 0.65, 3.0, 0, Math.PI / 2);
        add(lg, G.sphere, icing, 0, h, 0, 1.25, 1.25, 0.32);
      }
      const col = addCircleCollider(wx, wz, Math.max(0.55, 0.58 * lolliScale), baseY - .3, baseY + h + 1, 'candy lollipop');
      const rec = registerDistrictGroup(lg, 'candy-lollipop', {
        footprint: fp, colliderIds: [col.id],
        support: { type: 'terrain', mode: 'pole', supportY: baseY, embed: .18 },
        placement: { localX: lx, localZ: lz, height: h },
      });
      col.envId = rec.id;
      rec.qa.ground = { contactKind: 'pole', contactPlaneY: baseY - .18, gapMax: 0, penetrationMax: .18, relief: 0, sampleCount: 1, allowedGap: .05, allowedPenetration: 1.0 };
      if (lolliKey) {
        col.yMin = rec.bounds.min.y - 0.25; col.yMax = rec.bounds.max.y + 0.2;
        rec.qa.ground = { contactKind: 'root', contactPlaneY: rec.bounds.min.y, gapMax: 0, penetrationMax: 0.08, relief: 0, sampleCount: 1, allowedGap: .08, allowedPenetration: .35 };
        rec.assetKey = lolliKey; rec.phase4 = { key: lolliKey, tag: 'authored avenue lollipop tree replacement', authored: true, triangles: getAssetStats(lolliKey) };
      }
      lollipopRecords.push(rec);
    }
  }

  // --- cotton-candy grove: whole trees (trunk + attached fluffs) -----------
  const cottonRecords = [];
  const cottonBlockers = [];
  const phase3CottonKeys = ['Phase3_CandyCottonTreeA', 'Phase3_CandyCottonTreeB', 'Phase3_CandyCottonTreeC'].filter((k) => MODELS[k]);
  for (let tries = 0; tries < 1600 && cottonRecords.length < 28; tries++) {
    const a = R(0, Math.PI * 2), r = R(110, 184);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    const s = R(0.95, 1.72);
    const wx = c.x + lx, wz = c.z + lz;
    const fp = { shape: 'circle', x: wx, z: wz, r: 6.2 * s };
    if (nearTrail(wx, wz, fp.r + 1.2)) continue;
    if (nearRingBand(wx, wz, c, 104.5)) continue;
    if (!clearPlacement(fp, { margin: 0.9, path: false, full: true, extraCheck: (f) => cottonBlockers.some((b) => footprintsOverlap(f, b, 0.8)) ? 'cotton-spacing' : null }).ok) continue;
    const tg = new THREE.Group();
    tg.position.set(lx, 0, lz);
    g.add(tg);
    let cottonKey = null;
    if (phase3CottonKeys.length) {
      cottonKey = phase3CottonKeys[(cottonRecords.length + tries) % phase3CottonKeys.length];
      const cInfo = getAssetInfo(cottonKey), cSc = s * 0.94;
      const cm = phase2TemplateClone(cottonKey).clone(true);
      cm.rotation.y = R(0, Math.PI * 2); cm.scale.setScalar(cSc); cm.position.y = -cInfo.min.y * cSc;
      tg.add(cm); tg.userData.assetKey = cottonKey;
    } else {
      add(tg, G.cyl, toon(C.bark), 0, s * 3.2, 0, 0.7 * s, 6.4 * s, 0.7 * s, 0, 0.08, 0);
      const floss = rng() > 0.5 ? toon(0xf7a8c4) : toon(0xa8c6f7);
      for (let i = 0; i < 6; i++) {
        const fa = R(0, Math.PI * 2), fd = R(0, 3.0) * s;
        add(tg, fluffs[i % fluffs.length], floss,
          Math.cos(fa) * fd, R(7, 12) * s, Math.sin(fa) * fd,
          R(3.4, 5.0) * s, R(2.8, 4.2) * s, R(3.4, 5.0) * s, R(0, 6.3));
      }
    }
    const col = addCircleCollider(wx, wz, Math.max(.55, .75 * s), baseY - .4, baseY + 14 * s, 'cotton tree');
    const rec = registerDistrictGroup(tg, 'cotton-tree', {
      footprint: fp, colliderIds: [col.id],
      support: { type: 'terrain', mode: 'flat-shelf', supportY: baseY },
      placement: { localX: lx, localZ: lz, scale: s },
    });
    col.envId = rec.id;
    // Keep the trunk collider's vertical extent matched to the authored canopy
    // bounds (orbiting QA rejects stale 14*s collider caps above the branches).
    col.yMin = rec.bounds.min.y - 0.3;
    col.yMax = rec.bounds.max.y + 0.25;
    rec.qa.ground = { contactKind: 'trunk', contactPlaneY: baseY, gapMax: 0, penetrationMax: 0.15, relief: 0, sampleCount: 9, allowedGap: .08, allowedPenetration: .6 };
    if (cottonKey) { rec.assetKey = cottonKey; rec.phase3 = { key: cottonKey, tag: 'authored cotton-candy tree replacement', authored: true, triangles: getAssetStats(cottonKey) }; }
    cottonBlockers.push(fp);
    cottonRecords.push(rec);
  }

  // --- outlying gumdrop hamlets: each house individually grounded ----------
  const hamletRecords = [];
  const hamBelt = new THREE.TorusGeometry(1, 0.055, 8, 28);
  // Four compact gumdrop hamlets sit on the flat outer Candy shelf just beyond
  // the cotton grove (r < 220 keeps them on the surveyed flat shelf).
  const hamletCentres = [[0.52, 203], [1.86, 203.5], [3.82, 203], [5.18, 203.5]];
  for (let hi = 0; hi < hamletCentres.length; hi++) {
    const [ang, rad] = hamletCentres[hi];
    const hx = Math.cos(ang) * rad, hz = Math.sin(ang) * rad;
    const offsets = [[0, 0]];
    for (let k = 0; k < 5; k++) {
      const aa = k * Math.PI * 2 / 5 + hi * 0.7;
      const rd = 11.2;
      offsets.push([Math.cos(aa) * rd, Math.sin(aa) * rd]);
    }
    for (let oi = 0; oi < offsets.length; oi++) {
      for (let attempt = 0; attempt < 3; attempt++) {
        const lx = hx + offsets[oi][0] + (attempt ? R(-2, 2) : 0);
        const lz = hz + offsets[oi][1] + (attempt ? R(-2, 2) : 0);
        const wx = c.x + lx, wz = c.z + lz;
        const rx = R(3.9, 4.8), ry = R(3.0, 3.9);
        const fp = { shape: 'circle', x: wx, z: wz, r: rx * 0.95 };
        if (nearTrail(wx, wz, rx + 2.0)) continue;
        const rInfo = { min: { x: -rx, z: -rx }, max: { x: rx, z: rx }, cx: 0, cz: 0, hx: rx, hz: rx };
        const ts = sampleTerrainFootprint(wx, wz, 0, rInfo, 'circle', 1);
        const radFromCandy = Math.hypot(lx, lz);
        if (radFromCandy - rx > 220) continue;
        if (ts.relief > 0.35) continue;
        if (!clearPlacement(fp, { margin: 1.2, path: false, full: true }).ok) continue;
        const originY = ts.min - 0.05 * ry;
        const hg = new THREE.Group();
        hg.position.set(wx, originY, wz);
        scene.add(hg);
        const bx = hx + 3 - lx, bz = hz + 1 - lz;
        hg.rotation.y = Math.atan2(-bx, -bz);
        const bodyY = ry * 0.95;
        const coneH = ry * 1.25;
        let authoredHamletKey = null;
        const hamletKeys3 = ['Phase3_CandyHamletA', 'Phase3_CandyHamletB'].filter((k) => MODELS[k]);
        if (hamletKeys3.length) {
          authoredHamletKey = hamletKeys3[(hi + oi) % hamletKeys3.length];
          const hInfo = getAssetInfo(authoredHamletKey);
          const hSc = Math.min(1.85, Math.max(0.62, (1.85 * rx) / Math.max(2 * hInfo.hx, 2 * hInfo.hz, 1)));
          const hm = phase2TemplateClone(authoredHamletKey).clone(true);
          hm.scale.setScalar(hSc); hm.position.y = -hInfo.min.y * hSc - 0.03;
          hg.rotation.y = Math.atan2(bx, bz); hg.add(hm); hg.userData.assetKey = authoredHamletKey;
        } else {
        const bodyY = ry * 0.95;
        const coneH = ry * 1.25;
        // Each village varies its gumdrop / icing / roof palette and adds a real
        // door frame, lintel, window surround and an icing belt — no two
        // neighbouring houses read as the same prefab.
        const bodyChoice = (hi * 2 + oi) % 3;
        const bodyMat = bodyChoice === 0 ? pink : bodyChoice === 1 ? mint : vanilla;
        const roofMatH = bodyChoice === 0 ? cream : bodyChoice === 1 ? rose : mint;
        add(hg, G.sphere, bodyMat, 0, bodyY, 0, rx, ry, rx * 0.94);
        add(hg, hamBelt, icing, 0, bodyY - ry * 0.04, 0, rx * 0.985, rx * 0.94, 1.8, 0, Math.PI / 2, 0);
        add(hg, G.cone, roofMatH, 0, bodyY + ry * 0.72 + coneH * 0.5, 0, rx * 0.87, coneH, rx * 0.87);
        add(hg, G.sphere, icing, 0, bodyY + ry * 0.72 + coneH, 0, rx * 0.13, rx * 0.13, rx * 0.13);
        // Window: dark surround then a smaller, forward glow pane.
        const winY = bodyY * 0.92;
        add(hg, G.sphere, toon(C.timber), 0, winY, -rx * 0.945, rx * 0.27, rx * 0.33, rx * 0.075);
        add(hg, G.sphere, winMat, 0, winY, -rx * 0.982, rx * 0.19, rx * 0.25, rx * 0.06);
        // Door: timber frame, red leaf and a projecting eave over the threshold.
        add(hg, G.box, toon(C.timber), 0, 1.58, -rx * 0.95, rx * 0.42, 3.12, 0.16);
        add(hg, G.box, toon(C.door), 0, 1.52, -rx * 0.985, rx * 0.32, 2.76, 0.16);
        add(hg, G.sphere, toon(0xf1c15a), rx * 0.10, 1.55, -rx * 1.075, 0.13, 0.13, 0.13);
        add(hg, G.box, roofMatH, 0, 3.14, -rx * 0.93, rx * 0.56, 0.16, 0.78);
        }
        const col = addCircleCollider(wx, wz, rx * 0.86, originY - .3, originY + bodyY + coneH, 'candy hamlet house');
        const rec = envRegister({
          root: hg, zone: 'candy', kind: 'candy-hamlet-house', physics: 'static-solid',
          footprint: { shape: 'circle', x: wx, z: wz, r: rx * 0.9 }, colliderIds: [col.id],
          overlapGroup: `hamlet-${hi}`,
          support: { type: 'terrain', mode: 'natural', supportY: originY, terrainMin: ts.min, terrainMax: ts.max, relief: ts.relief, sampleCount: ts.count },
          placement: { localX: lx, localZ: lz, hamlet: hi, radiusX: rx, radiusY: ry, originY },
        });
        col.envId = rec.id;
        if (authoredHamletKey) {
          col.yMin = rec.bounds.min.y - 0.3; col.yMax = rec.bounds.max.y + 0.25;
          rec.assetKey = authoredHamletKey; rec.phase3 = { key: authoredHamletKey, tag: 'authored gumdrop-hamlet cottage replacement', authored: true, triangles: getAssetStats(authoredHamletKey) };
        }
        rec.qa.ground = {
          contactKind: 'gumdrop', contactPlaneY: originY - 0.08 * ry,
          gapMax: 0, penetrationMax: Math.max(0, ts.max - (originY - 0.08 * ry)),
          relief: ts.relief, sampleCount: ts.count, allowedGap: .02, allowedPenetration: .9 * ry,
        };
        hamletRecords.push(rec);
        break;
      }
    }
  }

  // --- Rock Candy ridge behind the city -------------------------------------
  const rockRecords = [];
  const rockCols = [berry, pink, mint, rose];
  const ridgeKeys = ['Phase4_CandyRockCandyA', 'Phase4_CandyRockCandyB', 'Phase4_CandyRockCandyC'].filter((k) => MODELS[k]);
  const rockAngles = [3.52, 3.78, 4.03, 4.29, 4.54, 4.80, 5.04, 5.25, 3.65, 4.16, 4.66, 5.12];
  for (let i = 0; i < rockAngles.length; i++) {
    const a = rockAngles[i] + R(-0.035, 0.035), rad = R(305, 395);
    const lx = Math.cos(a) * rad, lz = Math.sin(a) * rad;
    const wx = c.x + lx, wz = c.z + lz;
    const ridgeKey = ridgeKeys.length ? ridgeKeys[i % ridgeKeys.length] : null;
    const ridgeInfo = ridgeKey ? getAssetInfo(ridgeKey) : null;
    const ridgeScale = ridgeKey ? R(0.86, 1.22) : 1;
    const rx = ridgeKey ? Math.max(ridgeInfo.hx, ridgeInfo.hz) * ridgeScale : R(13, 22);
    const h = ridgeKey ? (ridgeInfo.max.y - ridgeInfo.min.y) * ridgeScale : R(28, 58);
    const fp = { shape: 'circle', x: wx, z: wz, r: rx * 0.8 };
    if (!clearPlacement(fp, { margin: 2.0, path: true, full: true }).ok) continue;
    const rInfo = { min: { x: -rx, z: -rx }, max: { x: rx, z: rx }, cx: 0, cz: 0, hx: rx, hz: rx };
    const ts = sampleTerrainFootprint(wx, wz, 0, rInfo, 'circle', 1);
    const baseBottom = ts.min - h * 0.08;
    const mg = new THREE.Group();
    if (ridgeKey) {
      // Phase 4: authored multi-peak rock-candy mountains replace the stacked
      // crag cones at the same ridge positions. The GLB carries a broad buried
      // talus apron, so its root is seated by the terrain minimum and its
      // skirts disappear into the hillside rather than floating.
      mg.position.set(wx, ts.min + 0.06 - ridgeInfo.min.y * ridgeScale, wz);
      scene.add(mg);
      const rm = phase2TemplateClone(ridgeKey).clone(true);
      rm.scale.setScalar(ridgeScale); rm.rotation.y = R(0, Math.PI * 2); mg.add(rm); mg.userData.assetKey = ridgeKey;
    } else {
      mg.position.set(wx, baseBottom + h * 0.5, wz);
      scene.add(mg);
      const cg = cragGeometry(3.2 + i * 1.7, 24, 6, 0.19);
      add(mg, cg, rockCols[i % 4], 0, 0, 0, rx, h, rx * R(.84, 1.1), R(0, 6.3), 0);
      add(mg, cg, cream, 0, h * 0.28, 0, rx * 0.42, h * 0.22, rx * 0.39, R(0, 6.3));
    }
    const col = addCircleCollider(wx, wz, rx * 0.68, baseBottom, baseBottom + h, 'rock candy');
    const rec = envRegister({
      root: mg, zone: 'candy', kind: 'rock-candy', physics: 'static-solid',
      footprint: { shape: 'circle', x: wx, z: wz, r: rx * 0.72 }, colliderIds: [col.id],
      support: { type: 'terrain', mode: 'natural', supportY: baseBottom, terrainMin: ts.min, terrainMax: ts.max, relief: ts.relief, sampleCount: ts.count },
      placement: { localX: lx, localZ: lz, radius: rx, height: h },
    });
    col.envId = rec.id;
    if (ridgeKey) {
      // Authored mountains are seated on their ground origin (apron buried);
      // retire the old baseBottom datum so support/collider audits compare
      // against the real terrain-seated root height.
      rec.support.supportY = ts.min + 0.06;
      rec.support.mode = 'grounded-crystal-massif';
      rec.placement.originY = mg.position.y;
      rec.placement.asset = ridgeKey;
      col.yMin = Math.min(ts.min - 0.4, rec.bounds.min.y - 0.2);
      col.yMax = Math.max(col.yMax, rec.bounds.max.y + 0.2);
      rec.qa.ground = { contactKind: 'crag', contactPlaneY: ts.min + 0.06, gapMax: 0, penetrationMax: Math.max(0, ts.max - (ts.min + 0.06)), relief: ts.relief, sampleCount: ts.count, allowedGap: .02, allowedPenetration: Math.max(0.5, ts.relief + 0.6) };
      rec.assetKey = ridgeKey; rec.phase4 = { key: ridgeKey, tag: 'authored rock-candy mountain replacement', authored: true, triangles: getAssetStats(ridgeKey) };
    } else {
      rec.qa.ground = { contactKind: 'crag', contactPlaneY: baseBottom, gapMax: 0, penetrationMax: ts.max - baseBottom, relief: ts.relief, sampleCount: ts.count, allowedGap: .02, allowedPenetration: h * .55 };
    }
    rockRecords.push(rec);
  }
  window.__candySummary = {
    houses: houseRecords.length, stalls: stallRecords.length,
    foods: ENV.records.filter((r) => r.parentId && r.zone === 'candy' && r.qa.surface).length,
    cotton: cottonRecords.length, lollipops: lollipopRecords.length, carts: cartRecords.length,
    barrels: barrelRecords.length, lanterns: lanternRecords.length, benches: benchRecords.length,
    hamlets: hamletRecords.length, rocks: rockRecords.length,
  };
}

// ===========================================================================
// SPATIALLY-AWARE ICE KINGDOM
// ===========================================================================
function buildIce() {
  const p = WORLD.ice;
  const baseY = terrainHeight(p.x, p.z);
  const g = new THREE.Group();
  g.position.set(p.x, baseY, p.z);
  scene.add(g);
  const rng = mulberry32(0x1CE0A11);
  const R = (a, b) => a + (b - a) * rng();
  const ice = toon(C.ice), deep = toon(C.iceDeep), white = toon(C.iceWhite), snow = toon(C.snow), cave = toon(C.cave);
  const eyeMat = glowMat(C.iceGlow, 0x66e8ff, 2.3), warmMat = glowMat(C.warmGlow, 0xff9440, 2.1);
  const crags = [cragGeometry(1.3), cragGeometry(3.7), cragGeometry(5.9), cragGeometry(8.2)];
  const snowCrags = [cragGeometry(2.1, 24, 6, 0.24), cragGeometry(4.6, 24, 6, 0.24)];
  const buttressMat = toon(0x4f7f9f, { roughness: 0.58, metalness: 0.04 });
  const add = (parent, geo, mat, x, y, z, sx = 1, sy = 1, sz = 1, ry = 0, rx = 0, rz = 0) => {
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z); m.scale.set(sx, sy, sz); m.rotation.set(rx, ry, rz);
    m.castShadow = true; m.receiveShadow = true;
    parent.add(m);
    return m;
  };
  const reg = (root, kind, meta = {}) => envRegister({
    root, zone: 'ice', kind, physics: meta.physics || 'static-solid',
    footprint: meta.footprint, support: meta.support || { type: 'ice-shelf', mode: 'flat', supportY: baseY, datum: baseY },
    colliderIds: meta.colliderIds || [], noPlacementBlock: meta.noPlacementBlock === true,
    complex: meta.complex === true, overlapGroup: meta.overlapGroup, placement: meta.placement || {},
  });
  // Ice shelf is exactly flat for the whole inner district; record that fact so
  // QA can verify the world's support datum rather than assume it.
  const shelfSamples = [];
  for (const [dx, dz] of [[0, 0], [80, 0], [-80, 0], [0, 80], [0, -80], [150, 0], [0, -90], [-100, 100]]) {
    shelfSamples.push(terrainHeight(p.x + dx, p.z + dz));
  }
  g.userData.shelf = { datum: baseY, min: Math.min(...shelfSamples), max: Math.max(...shelfSamples) };

  // --- frozen lake + ice floes + jetty + canoe -----------------------------
  const lakeX = 155, lakeZ = -92;
  const lakeMat = new THREE.MeshStandardMaterial({
    color: 0x5f91b0, map: detailMaps('ice').map, bumpMap: detailMaps('ice').bump,
    bumpScale: 0.65, roughness: 0.72, metalness: 0.04, envMapIntensity: 0.28,
  });
  const lakeGroup = new THREE.Group();
  g.add(lakeGroup);
  const poolKey = MODELS.Phase4_IcePoolIceSheet ? 'Phase4_IcePoolIceSheet' : null;
  if (poolKey) {
    // Phase 4: the flat blue cylinder lake is gone. The authored frozen-marsh
    // sheet brings irregular coves/lobes, layered ice-shelf rims, snow drifts,
    // pressure ridges, cracks and dark brash-ice polynyas at the same datum
    // (top ≈ local y 0.14). A deep teal bed under the sheet guarantees every
    // opening reads as deep water rather than a hole through the world.
    const pInfo = getAssetInfo(poolKey);
    const pm = phase2TemplateClone(poolKey).clone(true);
    pm.position.set(lakeX, 0.14 - pInfo.min.y * 0.0, lakeZ); pm.rotation.y = 0;
    // The authored polynya water is a glossy transparent surface over a deep
    // bed. Its bed material exported near-brown, which read as soil poking
    // through the ice; grade it to the deep cold teal/navy of the pool water.
    // (Done on the cloned material only; the editable asset is untouched.)
    pm.traverse((o) => {
      if (!o.isMesh || !o.material) return;
      const m = o.material;
      if (m.name === 'P4_Ice_WaterBed') {
        m.color.setHex(0x0b3247); m.vertexColors = false; m.roughness = 0.36; m.metalness = 0.04; m.envMapIntensity = 0.45; m.needsUpdate = true;
      } else if (m.name === 'P4_Ice_Water') {
        // Open leads use the living-water shader: wind ripples, Fresnel sky
        // reflection and sun glints instead of a flat dark-blue fill. The bed
        // below stays visible through the slightly translucent surface.
        o.material = waterMaterial({
          deep: 0x031a2b, shallow: 0x135f78, alpha: 0.9,
          waveScale: 0.58, flow: 0.62, chop: 1.0, foam: 0.2,
        });
        o.renderOrder = 4;
      }
    });
    lakeGroup.add(pm); lakeGroup.userData.assetKey = poolKey;
  } else {
    add(lakeGroup, G.cyl, deep, lakeX, -0.9, lakeZ, 66, 2.0, 54);
    add(lakeGroup, G.cyl, lakeMat, lakeX, -0.02, lakeZ, 60, 0.32, 48);
  }
  const lakeRec = reg(lakeGroup, 'ice-lake', {
    physics: 'walkable-surface', footprint: { shape: 'circle', x: p.x + lakeX, z: p.z + lakeZ, r: 60 },
    support: { type: 'ice-sheet', mode: 'flat', supportY: baseY + 0.14, datum: baseY + 0.14 },
    noPlacementBlock: true, complex: true, placement: { localX: lakeX, localZ: lakeZ, rx: 60, rz: 48 },
  });
  ENV.walkables.push({
    type: 'walkable-surface', id: 'ice:lake', family: 'ice-lake', ownerId: lakeRec.id,
    ellipse: { cx: p.x + lakeX, cz: p.z + lakeZ, rx: 60, rz: 48, localY: 0.14, baseY }, kind: 'frozen-ellipse',
  });
  if (poolKey) {
    lakeRec.assetKey = poolKey;
    lakeRec.phase4 = { key: poolKey, tag: 'authored frozen marsh/pool surface replacing flat cylinder lake', authored: true };
    // Authored bank/reeds/snag dressing around the irregular rim, kept off the
    // jetty approach (west, local angle π) and away from the moored canoe.
    const shoreKeys = ['Phase4_IcePoolShoreA', 'Phase4_IcePoolShoreB'].filter((k) => MODELS[k]);
    const reedKeys = ['Phase4_IceMarshReedA', 'Phase4_IceMarshReedB'].filter((k) => MODELS[k]);
    const swampDress = new THREE.Group(); swampDress.name = 'phase4_ice_pool_marsh_dressing'; g.add(swampDress);
    const pR = mulberry32(0x1CEF0041), pr = (a, b) => a + (b - a) * pR();
    const atJetty = (a) => Math.abs(Math.atan2(Math.sin(a - Math.PI), Math.cos(a - Math.PI))) < 0.17;
    for (let k = 0; k < 24 && shoreKeys.length; k++) {
      const a = (k / 24) * Math.PI * 2 + pr(-0.045, 0.045);
      if (atJetty(a)) continue;
      const f = 1.035 + pr(0, 0.055);
      const lx = lakeX + Math.cos(a) * 61.5 * f, lz = lakeZ + Math.sin(a) * 49.5 * f;
      const sk = shoreKeys[k % shoreKeys.length], si = getAssetInfo(sk), sc = pr(1.0, 1.75);
      const sm = phase2TemplateClone(sk).clone(true);
      // Asset pool-facing ledges are local -Z; turn that toward the pool centre.
      sm.scale.setScalar(sc); sm.rotation.y = Math.PI / 2 - a + pr(-0.14, 0.14); sm.position.set(lx, -si.min.y * sc - 0.16, lz); swampDress.add(sm);
    }
    for (let k = 0; k < 48 && reedKeys.length; k++) {
      const a = (k / 48) * Math.PI * 2 + pr(-0.045, 0.045);
      if (atJetty(a)) continue;
      const inner = k % 3 === 0;
      const f = inner ? 0.90 + pr(0, 0.05) : 1.025 + pr(0, 0.085);
      const lx = lakeX + Math.cos(a) * 61.5 * f, lz = lakeZ + Math.sin(a) * 49.5 * f;
      if (Math.hypot(lx - 179, lz + 84) < 11) continue; // clear of the moored canoe
      const rk = reedKeys[(k + (inner ? 1 : 0)) % reedKeys.length], ri = getAssetInfo(rk), sc = pr(0.85, 1.6);
      const rm = phase2TemplateClone(rk).clone(true);
      rm.scale.setScalar(sc); rm.rotation.y = pr(0, Math.PI * 2); rm.position.set(lx, inner ? 0.115 : -ri.min.y * sc - 0.06, lz); swampDress.add(rm);
    }
    if (MODELS.Phase4_IceDeadTree) {
      for (const [a0, sc0] of [[1.18, 1.03], [2.56, 0.88], [4.42, 1.1]]) {
        const lx = lakeX + Math.cos(a0) * 66.0, lz = lakeZ + Math.sin(a0) * 53.5;
        const di = getAssetInfo('Phase4_IceDeadTree');
        const dm = phase2TemplateClone('Phase4_IceDeadTree').clone(true);
        dm.scale.setScalar(sc0); dm.rotation.y = a0 + 0.8; dm.position.set(lx, -di.min.y * sc0 - 0.08, lz); swampDress.add(dm);
      }
    }
  }
  // Canoe on open ice, well clear of the jetty.
  const canoeLocal = { x: 179, z: -84, rot: 1.35 };
  const canoeRec = placeGLB('canoe', p.x + canoeLocal.x, p.z + canoeLocal.z, 4.2, canoeLocal.rot, {
    supportY: baseY + 0.14, supportType: 'ice-lake', zone: 'ice',
    sampler: () => baseY + 0.14, placement: { localX: canoeLocal.x, localZ: canoeLocal.z },
  });
  if (canoeRec) {
    canoeRec.qa.surface = { supportY: baseY + 0.14, bottomY: canoeRec.bounds.min.y, seatError: canoeRec.bounds.min.y - (baseY + 0.14) };
    canoeRec.qa.ground = { contactKind: 'surface', contactPlaneY: baseY + 0.14, gapMax: 0, penetrationMax: 0, relief: 0, sampleCount: 1, allowedGap: .04, allowedPenetration: .08 };
  }
  const floeGroup = new THREE.Group();
  g.add(floeGroup);
  const floes = [];
  const iceFloeKeys = ['Phase3_IceFloeA', 'Phase3_IceFloeB'].filter((k) => MODELS[k]);
  for (let tries = 0; tries < 160 && floes.length < 18; tries++) {
    const a = R(0, Math.PI * 2), rr = Math.sqrt(rng()) * 0.72;
    const lx = lakeX + Math.cos(a) * 60 * rr, lz = lakeZ + Math.sin(a) * 48 * rr;
    const sx = R(2.0, 5.0), sy = R(0.55, 1.35), sz = R(1.7, 3.9);
    if (Math.abs(lx - (p.x + 125 - p.x)) < 0) { /* keep shape simple */ }
    // Stay off the jetty corridor (local z -63..-57, x 92..157) and canoe.
    if (lx > 90 && lx < 160 && Math.abs(lz + 60) < 5.2) continue;
    if (Math.hypot(lx - canoeLocal.x, lz - canoeLocal.z) < 10.5) continue;
    if (floes.some((f) => Math.hypot(f.lx - lx, f.lz - lz) < 8.0)) continue;
    const floeRot = R(0, 6.3);
    if (iceFloeKeys.length) {
      const fk = iceFloeKeys[floes.length % iceFloeKeys.length], fi = getAssetInfo(fk);
      const fsc = Math.min(1.75, Math.max(0.98, (sx / 3.8 + sz / 3.0) * 0.60));
      const fm = phase2TemplateClone(fk).clone(true);
      fm.position.set(lx, 0.14 - fi.min.y * fsc, lz); fm.rotation.y = floeRot; fm.scale.setScalar(fsc); floeGroup.add(fm);
    } else {
      add(floeGroup, snowCrags[floes.length % 2], white, lx, 0.14 + sy * 0.30, lz, sx, sy, sz, floeRot);
    }
    floes.push({ lx, lz, sx, sy, sz });
  }
  const floeRec = reg(floeGroup, 'ice-floes', {
    physics: 'decorative-non-solid', footprint: { shape: 'circle', x: p.x + lakeX, z: p.z + lakeZ, r: 58 },
    support: { type: 'ice-sheet', mode: 'attached', supportY: baseY + 0.14, datum: baseY + 0.14 },
    noPlacementBlock: true, complex: true, placement: { count: floes.length },
  });
  // Jetty: thick planks on visible piles, walkable at localY .515.
  const jettyGroup = new THREE.Group();
  g.add(jettyGroup);
  if (MODELS.Phase3_IceJetty) {
    const jm = phase2TemplateClone('Phase3_IceJetty').clone(true);
    jm.position.set(124.5, 0, -60); jm.rotation.y = 0; jettyGroup.add(jm);
    jettyGroup.userData.assetKey = 'Phase3_IceJetty';
  } else {
    for (let i = 0; i < 12; i++) add(jettyGroup, G.box, toon(C.timber), lakeX - 60 + i * 5.4, 0.24, lakeZ + 32, 5.6, 0.55, 6.0);
    for (let i = 0; i < 12; i += 2) {
      for (const pz of [lakeZ + 29.2, lakeZ + 34.8]) {
        add(jettyGroup, G.cyl, toon(C.barkDark), lakeX - 60 + i * 5.4, 0.02, pz, 0.24, 1.45, 0.24);
      }
    }
  }
  const jettyRec = reg(jettyGroup, 'ice-jetty', {
    physics: 'walkable-surface', footprint: { shape: 'obb', x: p.x + (lakeX - 60 + 154.4) / 2, z: p.z + lakeZ + 32, hx: 32.5, hz: 3.0, rot: 0 },
    support: { type: 'timber-piles', mode: 'elevated-deck', supportY: baseY + 0.515, datum: baseY + 0.515 },
    noPlacementBlock: true, complex: true, placement: { x0: lakeX - 62.8, x1: lakeX + 2.2, z0: lakeZ + 29, z1: lakeZ + 35, topLocalY: 0.515 },
  });
  if (MODELS.Phase3_IceJetty) {
    jettyRec.assetKey = 'Phase3_IceJetty';
    jettyRec.phase3 = { key: 'Phase3_IceJetty', tag: 'authored ice-pool jetty replacement', authored: true };
  }
  if (iceFloeKeys.length) floeRec.phase3 = { keys: iceFloeKeys, tag: 'authored ice floe replacement', authored: true };
  ENV.walkables.push({
    type: 'walkable-surface', id: 'ice:jetty', family: 'ice-jetty', ownerId: jettyRec.id,
    rect: { x0: p.x + lakeX - 62.8, x1: p.x + lakeX + 2.2, z0: p.z + lakeZ + 29, z1: p.z + lakeZ + 35, localY: 0.515, baseY }, kind: 'piled-jetty',
  });

  // --- mountain castle -----------------------------------------------------
  const mountainGroup = new THREE.Group();
  g.add(mountainGroup);
  const peakH = 96;
  const authMountain = MODELS.Phase3_IceMountain ? 'Phase3_IceMountain' : null;
  if (authMountain) {
    // Phase 3: authored carved mountain-castle replaces the smooth cone/face.
    // Authored origin is ground centre; +X is the portal direction, so placing
    // it at Ice local (-14,-6) puts the threshold at (12,-6), exactly on the
    // existing stair landing and threshold collider.
    const mm = phase2TemplateClone(authMountain).clone(true);
    mm.position.set(-14, 0, -6); mountainGroup.add(mm);
    mountainGroup.userData.assetKey = authMountain;
    // Lift the authored deep-ice / froststone maps out of near-black so the
    // carved mountain mass reads as glacial blue rock like the frostgate and
    // palace walls, while keeping the snow patches and runes untouched.
    mm.traverse((o) => {
      if (!o.isMesh || !o.material) return;
      const mat = o.material, nm = mat.name || '';
      if (!/deep_ice|froststone|glacial|basalt/i.test(nm)) return;
      if (mat.color) mat.color.setRGB(0.86, 1.0, 1.16);
      if (mat.emissive) { mat.emissive.setHex(0x22455e); mat.emissiveIntensity = 0.42; }
      mat.roughness = Math.min(0.82, (mat.roughness ?? 0.5) + 0.08);
      mat.needsUpdate = true;
    });
  } else {
    add(mountainGroup, crags[0], ice, -14, peakH * 0.5, -6, 46, peakH, 46);
    add(mountainGroup, snowCrags[0], snow, -14, peakH - 23, -6, 31, 48, 31);
    add(mountainGroup, crags[1], ice, -14, peakH - 52, -6, 41, 43, 41);
    add(mountainGroup, G.sphere, eyeMat, 6.4, 62, -16, 4.0, 3.2, 2.2);
    add(mountainGroup, G.sphere, eyeMat, 6.4, 62, 4, 4.0, 3.2, 2.2);
    add(mountainGroup, G.cyl, cave, 11.2, 40, -6, 14, 5, 18, 0, 0, Math.PI / 2);
    for (let i = 0; i < 14; i++) {
      const z = -18 + i * 1.7, h = R(4, 9);
      add(mountainGroup, G.cone, white, 13.4, 53 - h * 0.5, z, 1.0, h, 1.0, 0, Math.PI, 0);
    }
    add(mountainGroup, G.box, warmMat, 6.0, 22, -22, 4.0, 5.0, 1.4);
  }
  const mountainCol = addCircleCollider(p.x - 14, p.z - 6, 42, baseY - 12, baseY + 8, 'ice mountain foot');
  const mountainRec = reg(mountainGroup, 'ice-mountain', {
    footprint: { shape: 'circle', x: p.x - 14, z: p.z - 6, r: 42 }, colliderIds: [mountainCol.id],
    noPlacementBlock: true, complex: true, overlapGroup: 'ice-mountain', placement: { peakH: authMountain ? 115 : peakH, localX: -14, localZ: -6 },
  });
  mountainCol.envId = mountainRec.id;
  // The authored mountain is far wider than its 42 m foot collider. Reserve
  // its full visible mass for placement so golems, igloos, snowmen and crystal
  // scatters cannot end up buried inside its flanks.
  ENV.exclusions.push({ id: 'ice:mountain-mass', label: 'Ice mountain mass', footprint: { shape: 'circle', x: p.x - 14, z: p.z - 6, r: 60 } });
  if (authMountain) {
    mountainCol.yMin = Math.max(mountainCol.yMin, mountainRec.bounds.min.y - 1.4);
    mountainCol.yMax = Math.min(mountainCol.yMax, mountainRec.bounds.max.y + 1.5);
    mountainRec.assetKey = authMountain;
    mountainRec.phase3 = { key: authMountain, tag: 'authored carved mountain-castle replacement', authored: true, triangles: getAssetStats(authMountain) };
  }

  // --- walkable frozen stair + landing + rails ------------------------------
  const stairGroup = new THREE.Group();
  g.add(stairGroup);
  const stairSteps = 68;
  for (let i = 0; i < stairSteps; i++) {
    const xc = 96 - ((i + 0.5) / stairSteps) * 68;
    const topY = 0.15 + ((96 - xc) / 68) * 39.85;
    add(stairGroup, G.box, i % 2 ? white : toon(0xdfeef9), xc, topY - 0.25, -6, 1.02, 0.5, 12.8);
  }
  add(stairGroup, G.box, ice, 62, 19.28, -6, 78.4, 1.6, 12.8, 0, 0, Math.atan2(39.85, -68));
  add(stairGroup, G.box, white, 20.1, 39.4, -6, 16.2, 1.2, 13.0);
  add(stairGroup, G.box, toon(0xdfeef9), 20.1, 40.03, -6, 15.6, 0.08, 12.4);
  for (const [px, pz] of [[12.4, -10.6], [12.4, -1.4], [27.6, -10.6], [27.6, -1.4]]) {
    add(stairGroup, G.box, ice, px, 40.8, pz, 0.55, 1.7, 0.55);
  }
  // Low ice rail-posts along both stair edges, set on the ramp surface.
  for (let i = 5; i < stairSteps; i += 8) {
    const xc = 96 - ((i + 0.5) / stairSteps) * 68;
    const topY = 0.15 + ((96 - xc) / 68) * 39.85;
    for (const pz of [-12.1, 0.1]) add(stairGroup, G.box, ice, xc, topY + 0.55, pz, 0.34, 1.1, 0.34);
  }
  // Carved blue-ice piers carry the long ramp from below. Each has a broad
  // foot, a narrower capital that penetrates 0.35 m into the slab soffit, and
  // a matching solid collider so nobody can walk through its base.
  const buttressCols = [];
  for (let i = 0; i < 5; i++) {
    const xc = [86, 72, 58, 44, 32][i];
    const topY = 0.15 + ((96 - xc) / 68) * 39.85;
    const groundRel = terrainHeight(p.x + xc, p.z - 6) - baseY;
    const topTarget = topY - 0.9;
    const h = topTarget - groundRel;
    if (h < 1.0) continue;
    const sx = 4.6, sz = 6.4;
    // Shear so the cap is parallel to the tread slope (39.85 / 68).
    const capGeo = buttressGeometry(1.2 + i * 2.1, -(39.85 / 68) * sx / h);
    const buttress = add(stairGroup, capGeo, buttressMat, xc, groundRel + h * 0.5, -6, sx, h, sz, 0);
    buttress.userData.iceButtress = true;
    // Collision follows the taper of the ramp: at the downhill edge of the
    // broad foot the slab is ~2.5 m lower, so stop the solid proxy that far
    // below the central capital to keep the walkable ramp unambiguous.
    const bc = addBoxCollider(p.x + xc, p.z - 6, 4.3, 6.0, 0, baseY - 0.25, baseY + topTarget - 2.8, 'ice stair buttress');
    if (bc) { bc.userData = { ...(bc.userData || {}), stairButtress: true }; buttressCols.push(bc); }
  }
  iceStairInfo = { x: p.x, z: p.z, baseY };
  const caveCol = addBoxCollider(p.x + 11.6, p.z - 6, 0.9, 6.4, 0, baseY + 39, baseY + 42.4, 'ice cave threshold');
  const stairRec = reg(stairGroup, 'ice-stair', {
    physics: 'walkable-surface', footprint: { shape: 'obb', x: p.x + 52, z: p.z - 6, hx: 41, hz: 6.6, rot: 0 },
    support: { type: 'frozen-stair', mode: 'ramp+landing', supportY: baseY + 0.15, localRamp: { x0: 96, x1: 28, z: -6, halfWidth: 6.4, y0: 0.15, y1: 40.0 }, landing: { x0: 12, x1: 28.2, z0: -12.4, z1: 0.4, y: 40.0 } },
    colliderIds: [caveCol?.id, ...buttressCols.map((c) => c.id)].filter(Boolean), noPlacementBlock: true, complex: true, placement: { steps: stairSteps },
  });
  if (caveCol) caveCol.envId = stairRec.id;
  for (const bc of buttressCols) bc.envId = stairRec.id;
  ENV.walkables.push({
    type: 'walkable-surface', id: 'ice:stair-ramp', family: 'ice-stair', ownerId: stairRec.id,
    ramp: { ax: p.x + 96, az: p.z - 6, bx: p.x + 28, bz: p.z - 6, halfWidth: 6.4, y0: baseY + 0.15, y1: baseY + 40.0 }, kind: 'ramp',
  });
  ENV.walkables.push({
    type: 'walkable-surface', id: 'ice:stair-landing', family: 'ice-stair', ownerId: stairRec.id,
    rect: { x0: p.x + 12, x1: p.x + 28.2, z0: p.z - 12.4, z1: p.z + 0.4, localY: 40.0, baseY }, kind: 'platform',
  });

  // --- curtain wall ring ----------------------------------------------------
  const wallR = 104, segs = 60;
  const ring = addRingCollider(p.x, p.z, wallR, 3.8, baseY - 20, baseY + 55, 0, 0.044, 'ice wall');
  const wallGroup = new THREE.Group();
  g.add(wallGroup);
  const iWallSeg = MODELS.Phase3_IceWallSegment ? 'Phase3_IceWallSegment' : null;
  const iWallTower = MODELS.Phase3_IceWallTower ? 'Phase3_IceWallTower' : null;
  const iWallSegInstances = [], iWallTowerInstances = [];
  for (let i = 0; i < segs; i++) {
    const a = (i / segs) * Math.PI * 2;
    if (Math.abs(a) < 0.09) continue;
    const x = Math.cos(a) * wallR, z = Math.sin(a) * wallR;
    if (iWallSeg && iWallTower) {
      const useTower = i % 5 === 0;
      (useTower ? iWallTowerInstances : iWallSegInstances).push({ x, y: 0.04, z, rot: Math.atan2(-Math.cos(a), -Math.sin(a)), s: 1.0 });
    } else {
      add(wallGroup, G.box, white, x, 9.5, z, 11.0, 19, 3.4, -a + Math.PI / 2);
      if (i % 5 === 0) {
        add(wallGroup, crags[2], ice, x, 24, z, 5.0, 14, 5.0, a);
        add(wallGroup, snowCrags[1], snow, x, 30, z, 3.6, 5.0, 3.6, a);
      }
    }
  }
  if (iWallSeg) addInstancedAuthored(wallGroup, iWallSeg, iWallSegInstances);
  if (iWallTower) addInstancedAuthored(wallGroup, iWallTower, iWallTowerInstances);
  const iceWallRec = reg(wallGroup, 'ice-wall', {
    footprint: { shape: 'ring', x: p.x, z: p.z, r: wallR, half: 1.9 }, colliderIds: [ring.id],
    noPlacementBlock: true, complex: true, placement: { segments: 60, gateAngle: 0 },
  });
  ring.envId = iceWallRec.id;
  if (iWallSeg && iWallTower) {
    iceWallRec.assetKey = iWallTower;
    iceWallRec.phase3 = { keys: [iWallSeg, iWallTower], tag: 'authored frozen curtain-wall replacement', authored: true };
  }

  // --- gatehouse ------------------------------------------------------------
  const gateGroup = new THREE.Group();
  g.add(gateGroup);
  const gateX = 112;
  const gateModel = celify(MODELS.heroIceGate.clone(true));
  gateModel.name = 'Frostgate_Gatehouse_benchmark';
  gateModel.position.set(gateX, 0, 0);
  gateGroup.add(gateModel);
  // The authored Frostgate keeps the old walkable opening (|z| < 4.6 m, head
  // room > 9 m). Colliders sit on the two outer towers and the two carved
  // arch piers; crystal outcrops beyond them remain decorative.
  const gateCols = [];
  for (const [dz, h, r] of [[-16.55, 54.2, 5.5], [16.55, 54.2, 5.5], [-8.2, 23.5, 3.45], [8.2, 23.5, 3.45]]) {
    const c = addCircleCollider(p.x + gateX, p.z + dz, r, baseY - 2, baseY + h, 'ice gatehouse');
    gateCols.push(c);
  }
  const gateRec = reg(gateGroup, 'ice-gatehouse', {
    footprint: { shape: 'obb', x: p.x + gateX, z: p.z, hx: 7.2, hz: 24.0, rot: 0 },
    colliderIds: gateCols.map((c) => c.id), noPlacementBlock: false, complex: true,
    placement: {
      localX: gateX, innerPiers: 8.2, outerTowers: 16.55, clearHalfWidth: 4.6,
      benchmark: true, asset: 'Frostgate_Gatehouse.glb',
    },
  });
  gateRec.assetKey = 'heroIceGate';
  gateRec.benchmark = {
    asset: 'Frostgate_Gatehouse', tier: 'Ice Kingdom heroine gatehouse',
    source: 'atlas/benchmark/sources/Frostgate_Gatehouse.blend',
    triangles: getAssetStats('heroIceGate'),
  };
  for (const c of gateCols) c.envId = gateRec.id;

  // Phase 2: palace way, ceremonial bridge, statues and authored crystal groves.
  // Runs before spire/igloo/lantern scatter so every later finder avoids them.
  buildPhase2Ice(p, baseY, gateRec);

  // --- spires: inside courtyard + outside wall skyline ----------------------
  const spireRecords = [];
  const spireSpecs = [];
  const phase2SpireKeys = ['Phase2_IceCrystalSpireA', 'Phase2_IceCrystalSpireB', 'Phase2_IceCrystalArch', 'Phase2_IceCrystalCluster'].filter((k) => MODELS[k]);
  // Courtyard spires occupy the open east/south arcs, leaving the west mass
  // for the mountain-castle and the south-east basin for the lake.
  for (const angle of [0.35, 0.85, 1.35, 1.85, 2.35, 2.75, 4.25, 4.95]) spireSpecs.push({ angle, rMin: 64, rMax: 82, zone: 'inner' });
  for (let i = 0; i < 5; i++) spireSpecs.push({ angle: 1.45 + i * 1.05, rMin: 132, rMax: 148, zone: 'outer' });
  for (let si = 0; si < spireSpecs.length; si++) {
    const spec = spireSpecs[si];
    for (let attempt = 0; attempt < 42; attempt++) {
      const a = spec.angle + R(-0.12, 0.12), r = R(spec.rMin, spec.rMax);
      const x = Math.cos(a) * r, z = Math.sin(a) * r;
      // A crystal spire must not grow through the frozen lake / open water.
      if (insideIceLake(x, z)) continue;
      const sr = R(10, 16.5), h = R(38, 74);
      const fp = { shape: 'circle', x: p.x + x, z: p.z + z, r: sr * 0.92 };
      if (nearTrail(p.x + x, p.z + z, sr * 0.8 + 0.8)) continue;
      const cp = clearPlacement(fp, { margin: 1.0, path: false, full: true });
      if (!cp.ok) continue;
      const sg = new THREE.Group();
      g.add(sg);
      let spireKey = null;
      if (phase2SpireKeys.length) {
        spireKey = phase2SpireKeys[si % phase2SpireKeys.length];
        const siInfo = getAssetInfo(spireKey);
        const siScale = Math.min((h * 0.94) / siInfo.size.y, (sr * 1.52) / Math.max(siInfo.size.x, siInfo.size.z));
        const sm = phase2TemplateClone(spireKey).clone(true);
        sm.position.set(x, -siInfo.min.y * siScale - 0.12, z);
        sm.rotation.y = si * 1.713 + 0.31;
        sm.scale.setScalar(siScale);
        sg.add(sm);
        sg.userData.assetKey = spireKey;
      } else {
        add(sg, crags[si % 3], ice, x, h * 0.5, z, sr, h, sr, a);
        add(sg, snowCrags[si % 2], snow, x, h - h * 0.2, z, sr * 0.72, h * 0.34, sr * 0.72, a);
      }
      const ccol = addCircleCollider(p.x + x, p.z + z, sr * 0.82, baseY - 2, baseY + h, 'ice spire');
      const rec = reg(sg, 'ice-spire', {
        footprint: fp, colliderIds: [ccol.id],
        support: { type: 'ice-shelf', mode: 'natural', supportY: baseY, datum: baseY },
        placement: { localX: x, localZ: z, radius: sr, height: h, band: spec.zone, phase2: !!spireKey, asset: spireKey || 'procedural-crag' },
      });
      ccol.envId = rec.id;
      if (spireKey) {
        // Authored crystal clusters can be shorter than the procedural spire
        // height budget; trim the collider to the rendered asset bounds.
        ccol.yMin = rec.bounds.min.y - 0.3;
        ccol.yMax = rec.bounds.max.y + 0.25;
      }
      rec.qa.ground = { contactKind: 'crag', contactPlaneY: baseY - 0.12 * h, gapMax: 0, penetrationMax: .12 * h, relief: 0, sampleCount: 9, allowedGap: .02, allowedPenetration: .3 * h };
      if (spireKey) { rec.assetKey = spireKey; rec.phase2 = { key: spireKey, tag: 'authored ice-spire replacement', authored: true, triangles: getAssetStats(spireKey) }; }
      spireRecords.push(rec);
      break;
    }
  }

  // --- penguins: four colonies, collision-aware and deterministic -----------
  const penguinRecords = [];
  const colonies = [{ x: 46, z: -34 }, { x: -46, z: 42 }, { x: 12, z: 62 }, { x: -70, z: -30 }];
  for (let ci = 0; ci < colonies.length; ci++) {
    const col = colonies[ci];
    for (let k = 0, tries = 0; k < 6 && tries < 180; tries++) {
      const a = R(0, Math.PI * 2), rd = Math.sqrt(rng()) * 11;
      const x = col.x + Math.cos(a) * rd, z = col.z + Math.sin(a) * rd;
      const s = R(1.15, 1.75);
      const fp = { shape: 'circle', x: p.x + x, z: p.z + z, r: 1.15 * s };
      if (!clearPlacement(fp, { margin: 0.35, path: true, full: true }).ok) continue;
      const pg = new THREE.Group();
      pg.position.set(x, 0, z);
      g.add(pg);
      const penguinKeys = ['Phase3_IcePenguinA', 'Phase3_IcePenguinB', 'Phase3_IcePenguinC'].filter((kk) => MODELS[kk]);
      if (penguinKeys.length) {
        const pk = penguinKeys[(ci * 6 + k) % penguinKeys.length];
        const pInfo = getAssetInfo(pk);
        const pSc = s * 0.82 * (0.95 + 0.10 * ((ci + k) % 2));
        const pm = phase2TemplateClone(pk).clone(true);
        pm.scale.setScalar(pSc); pm.position.y = -pInfo.min.y * pSc - 0.03; pg.add(pm);
        pg.userData.assetKey = pk;
      } else {
        const black = toon(0x10131c), belly = toon(0xf2f4ef), beak = toon(0xf28a20);
        add(pg, G.sphere, black, 0, 1.0 * s, 0, 1.1 * s, 1.6 * s, 1.05 * s);
        add(pg, G.sphere, belly, 0, 0.95 * s, 0.35 * s, 0.8 * s, 1.1 * s, 0.7 * s);
        add(pg, G.sphere, black, 0, 2.5 * s, 0, 0.8 * s, 0.8 * s, 0.8 * s);
        for (const side of [-1, 1]) {
          add(pg, G.sphere, black, side * 0.98 * s, 1.12 * s, 0.02 * s, 0.25 * s, 0.86 * s, 0.48 * s, 0, 0, side * -0.24);
          add(pg, G.sphere, belly, side * 0.3 * s, 2.62 * s, 0.55 * s, 0.2 * s, 0.23 * s, 0.14 * s);
          add(pg, G.sphere, black, side * 0.3 * s, 2.6 * s, 0.66 * s, 0.085 * s, 0.1 * s, 0.07 * s);
          add(pg, G.sphere, beak, side * 0.38 * s, 0.14 * s, 0.58 * s, 0.36 * s, 0.13 * s, 0.46 * s);
        }
        add(pg, G.cone, beak, 0, 2.45 * s, 0.75 * s, 0.26 * s, 0.6 * s, 0.26 * s, 0, Math.PI / 2);
        if (k === 0) add(pg, G.cyl, glowMat(0xf4c649, 0xd9a12a, 1.2), 0, 3.1 * s, 0, 0.5 * s, 0.3 * s, 0.5 * s);
      }
      pg.rotation.y = R(-0.6, 0.6);
      const rec = reg(pg, 'penguin', {
        physics: 'decorative-non-solid', footprint: fp,
        support: { type: 'ice-shelf', mode: 'flat', supportY: baseY, datum: baseY },
        placement: { localX: x, localZ: z, scale: s, colony: ci },
      });
      rec.qa.ground = { contactKind: 'feet', contactPlaneY: baseY - 0.05 * s, gapMax: 0, penetrationMax: .05 * s, relief: 0, sampleCount: 9, allowedGap: .02, allowedPenetration: .15 };
      if (penguinKeys.length) { rec.assetKey = pg.userData.assetKey; rec.phase3 = { key: rec.assetKey, tag: 'authored penguin replacement', authored: true }; }
      penguinRecords.push(rec);
      k++;
    }
  }

  // --- snow golems: solid characters, candidate-checked ---------------------
  const golemRecords = [];
  for (let i = 0, tries = 0; i < 8 && tries < 100; tries++) {
    const a = R(0, Math.PI * 2), r = R(40, 90);
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    const s = R(1.15, 1.8);
    const fp = { shape: 'circle', x: p.x + x, z: p.z + z, r: 1.28 * s };
    if (x > 0 && Math.abs(z + 6) < 26) continue;
    if (!clearPlacement(fp, { margin: 0.9, path: true, full: true }).ok) continue;
    const sg = new THREE.Group();
    sg.position.set(x, 0, z);
    g.add(sg);
    const golemKeys = ['Phase3_IceGolem', 'Phase3_IceGolemB'].filter((kk) => MODELS[kk]);
    if (golemKeys.length) {
      const gk = golemKeys[i % golemKeys.length], gInfo = getAssetInfo(gk);
      const gSc = s * 0.94;
      const gm = phase2TemplateClone(gk).clone(true);
      gm.scale.setScalar(gSc); gm.position.y = -gInfo.min.y * gSc - 0.02; gm.rotation.y = R(-0.5, 0.5); sg.add(gm);
      sg.userData.assetKey = gk;
    } else {
      add(sg, G.sphere, snow, 0, 1.0 * s, 0, 1.3 * s, 1.2 * s, 1.2 * s);
      add(sg, G.sphere, snow, 0, 2.0 * s, 0, 0.95 * s, 0.85 * s, 0.85 * s);
      add(sg, G.sphere, snow, 0, 2.9 * s, 0, 0.65 * s, 0.6 * s, 0.65 * s);
      add(sg, G.sphere, eyeMat, -0.25 * s, 2.98 * s, -0.54 * s, 0.13 * s, 0.13 * s, 0.13 * s);
      add(sg, G.sphere, eyeMat, 0.25 * s, 2.98 * s, -0.54 * s, 0.13 * s, 0.13 * s, 0.13 * s);
      add(sg, G.cone, toon(0xf28a20), 0, 2.9 * s, -0.72 * s, 0.13 * s, 0.33 * s, 0.13 * s, 0, Math.PI / 2);
      add(sg, G.box, toon(C.timber), 0, 3.45 * s, 0, 1.15 * s, 0.09 * s, 0.12 * s);
    }
    const col = addCircleCollider(p.x + x, p.z + z, 1.15 * s, baseY - .4, baseY + 3.55 * s, 'snow golem');
    const rec = reg(sg, 'snow-golem', {
      footprint: fp, colliderIds: [col.id], support: { type: 'ice-shelf', mode: 'flat', supportY: baseY, datum: baseY },
      placement: { localX: x, localZ: z, scale: s },
    });
    col.envId = rec.id;
    if (golemKeys.length) {
      col.yMin = rec.bounds.min.y - 0.3; col.yMax = rec.bounds.max.y + 0.25;
      rec.assetKey = sg.userData.assetKey; rec.phase3 = { key: rec.assetKey, tag: 'authored snow golem replacement', authored: true };
    }
    rec.qa.ground = { contactKind: 'snowball', contactPlaneY: baseY - .2 * s, gapMax: 0, penetrationMax: .2 * s, relief: 0, sampleCount: 9, allowedGap: .02, allowedPenetration: .35 * s };
    golemRecords.push(rec);
    i++;
  }

  // --- igloo camps: real domes with entry tunnels, individually grounded ----
  const iglooRecords = [];
  // Camps ring every side of the courtyard except the mountain's west mass
  // (angle ≈3.5) and the lake basin in the south-east.
  const campAngles = [0.7, 1.55, 2.25, 5.1, 5.7];
  for (let ci = 0; ci < 5; ci++) {
    const cRad = R(58, 84);
    const ccx = Math.cos(campAngles[ci]) * cRad, ccz = Math.sin(campAngles[ci]) * cRad;
    for (let k = 0, tries = 0; k < 3 && tries < 180; tries++) {
      const a = R(0, Math.PI * 2), rd = R(0, 14);
      const x = ccx + Math.cos(a) * rd, z = ccz + Math.sin(a) * rd;
      const s = R(2.2, 3.1);
      const fp = { shape: 'circle', x: p.x + x, z: p.z + z, r: 1.62 * s };
      if (x > 4 && Math.abs(z + 6) < 1.56 * s + 12) continue;
      if (!clearPlacement(fp, { margin: 0.9, path: true, full: true }).ok) continue;
      const ig = new THREE.Group();
      ig.position.set(x, 0, z);
      g.add(ig);
      const iglooKeys = ['Phase3_IceIglooA', 'Phase3_IceIglooB', 'Phase3_IceIglooC'].filter((kk) => MODELS[kk]);
      if (iglooKeys.length) {
        const ik = iglooKeys[(ci + k) % iglooKeys.length], iInfo = getAssetInfo(ik);
        const iSc = Math.min(1.75, Math.max(0.5, (2.9 * s) / Math.max(2 * iInfo.hx, 2 * iInfo.hz, 1)));
        const im = phase2TemplateClone(ik).clone(true);
        im.scale.setScalar(iSc); im.position.y = -iInfo.min.y * iSc - 0.03; ig.add(im);
        ig.userData.assetKey = ik; ig.userData.authoredScale = iSc;
      } else {
        add(ig, G.sphere, snow, 0, 1.2 * s, 0, 1.5 * s, 1.25 * s, 1.4 * s);
        add(ig, G.cyl, cave, 0, .62 * s, 1.36 * s, .46 * s, .55 * s, .46 * s, 0, Math.PI / 2, 0);
        add(ig, G.box, ice, 0, .88 * s, 1.32 * s, .98 * s, .16 * s, .18 * s);
      }
      ig.rotation.y = R(-0.4, 0.4);
      const col = addCircleCollider(p.x + x, p.z + z, 1.45 * s, baseY - .3, baseY + 2.5 * s, 'igloo');
      const rec = reg(ig, 'igloo', {
        footprint: fp, colliderIds: [col.id], support: { type: 'ice-shelf', mode: 'flat', supportY: baseY, datum: baseY },
        placement: { localX: x, localZ: z, scale: s, camp: ci },
      });
      col.envId = rec.id;
      if (iglooKeys.length) {
        col.yMin = rec.bounds.min.y - 0.3; col.yMax = rec.bounds.max.y + 0.25;
        rec.assetKey = ig.userData.assetKey; rec.phase3 = { key: rec.assetKey, tag: 'authored igloo / ice dwelling replacement', authored: true };
      }
      rec.qa.ground = { contactKind: 'dome', contactPlaneY: baseY - .05 * s, gapMax: 0, penetrationMax: .05 * s, relief: 0, sampleCount: 9, allowedGap: .02, allowedPenetration: .25 * s };
      iglooRecords.push(rec);
      k++;
    }
  }

  // --- cyan approach lanterns follow the actual trail ------------------------
  const lanternRecords = [];
  const iceTrail = TRAILS[1];
  for (const side of [-1, 1]) {
    // Walk the whole snowfield approach in ~10 m steps, alternating offsets.
    // Each station tries a few shoulder offsets so the lake, carved basin and
    // Frostgate never leave the run short of its ten authored replacements.
    for (let k = 0; k < 9; k++) {
      const pt = polylinePoint(iceTrail.points, 0.78 + k * 0.024);
      for (const extra of [0, 1.6, -1.0, 3.0, -2.2, 0.8]) {
      const off = (7.7 + (k % 2) * 0.35 + extra) * side;
      const wx = pt.x + pt.nx * off, wz = pt.z + pt.nz * off;
      const lx = wx - p.x, lz = wz - p.z;
      if (Math.hypot(lx, lz) > 238) continue;
      // Never plant a trail lantern in the open lake, on a floe or in a carved
      // basin: the walk surface there is ice/water, not ground for a timber foot.
      if (insideIceLake(lx, lz)) continue;
      if (nearestOnPolyline(wx, wz, iceTrail.points).d < 6.9) continue;
      const fp = { shape: 'circle', x: wx, z: wz, r: 0.55 };
      if (!clearPlacement(fp, { margin: 0.5, path: false, full: true }).ok) continue;
      const h = 6.2 + R(-.6, .8);
      // Seat trail lanterns on the actual local ground. Most stand on the flat
      // shelf (baseY), but the Phase 4 pool basin lowers a few edge positions.
      const lanternGroundY = Math.max(terrainHeight(wx, wz), baseY + 0.12);
      const lg = new THREE.Group();
      lg.position.set(lx, lanternGroundY - baseY - 0.10, lz);
      g.add(lg);
      const lanternKey = MODELS.Phase2_IceLantern ? 'Phase2_IceLantern' : null;
      let lanternScale = 1, colR = 0.42, topAdd = 2.4;
      if (lanternKey) {
        const li = getAssetInfo(lanternKey);
        lanternScale = h / li.size.y;
        const lm = phase2TemplateClone(lanternKey).clone(true);
        lm.scale.setScalar(lanternScale);
        lm.position.y = -li.min.y * lanternScale - 0.02;
        lg.add(lm);
        colR = Math.max(0.46, 0.50 * lanternScale);
        fp.r = colR + 0.02;
        topAdd = 1.15 * lanternScale;
      } else {
        add(lg, G.cyl, ice, 0, h * 0.5, 0, 0.34, h, 0.34);
        add(lg, G.cyl, ice, 0, h + .14, 0, 0.65, 0.28, 0.65);
        add(lg, G.sphere, eyeMat, 0, h + .58, 0, 1.05, 1.32, 1.05);
        add(lg, G.cone, ice, 0, h + 1.95, 0, 0.72, 0.42, 0.72, 0, Math.PI, 0);
      }
      const col = addCircleCollider(wx, wz, colR, lanternGroundY - .3, lanternGroundY + h + topAdd, 'ice lantern');
      const rec = reg(lg, 'ice-lantern', {
        footprint: fp, colliderIds: [col.id], support: { type: 'ice-shelf', mode: 'pole', supportY: lanternGroundY, datum: lanternGroundY },
        placement: { localX: lx, localZ: lz, height: h, phase2: !!lanternKey, asset: lanternKey || 'procedural-lantern', scale: lanternScale },
      });
      col.envId = rec.id;
      if (lanternKey) {
        col.yMin = rec.bounds.min.y - 0.3;
        col.yMax = rec.bounds.max.y + 0.25;
      }
      rec.qa.ground = { contactKind: 'pole', contactPlaneY: lanternGroundY - .12, gapMax: 0, penetrationMax: .12, relief: 0, sampleCount: 9, allowedGap: .04, allowedPenetration: .4 };
      if (lanternKey) { rec.assetKey = lanternKey; rec.phase2 = { key: lanternKey, tag: 'authored approach lantern replacement', authored: true, triangles: getAssetStats(lanternKey) }; }
      lanternRecords.push(rec);
      break;
      }
    }
  }

  // --- flags outside the wall, human scale, clear of trail/gate --------------
  const flagKey = MODELS.Phase3_IceFlag ? 'Phase3_IceFlag' : 'flag';
  const flagProfile = flagKey === 'flag' ? undefined : { shape: 'circle', mode: 'rigid', embed: 0.05, contactKind: 'base', maxGapFactor: 0.06, physics: 'static-solid', collider: { type: 'circle', radius: 0.34, centerAtPivot: true } };
  for (let k = 0, tries = 0; k < 12 && tries < 80; tries++) {
    const a = R(0, Math.PI * 2), r = R(109, 116);
    if (Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) < 0.45) continue;
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    const wx = p.x + lx, wz = p.z + lz;
    const info = getAssetInfo(flagKey);
    const fSc = flagKey === 'flag' ? 3.0 + R(-.2, .25) : (1.04 + R(-.07, .10));
    const fp = footprintFromLocal(wx, wz, -a, info, 'circle', fSc, null, flagKey === 'flag' ? 1 : 0.86);
    if (!clearPlacement(fp, { margin: 0.7, path: true, full: true }).ok) continue;
    const rec = placeGLB(flagKey, wx, wz, fSc, -a, {
      kind: 'flag', label: 'phase3:ice-banner-pole', zone: 'ice', supportY: terrainHeight(wx, wz), supportType: 'ice-shelf',
      profile: flagProfile,
      sampler: terrainHeight, placement: { localX: lx, localZ: lz },
    });
    if (!rec) continue;
    if (flagKey !== 'flag') rec.phase3 = { key: flagKey, tag: 'authored district flag replacement', authored: true };
    k++;
  }

  // --- hanging lanterns mounted on iron brackets on the wall top -------------
  const hangingRecords = [];
  const wallTopY = baseY + 19.0;
  for (let k = 0; k < 10; k++) {
    const a = (k / 10) * Math.PI * 2 + 0.29;
    if (Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) < 0.23) continue;
    // Skip an angle if it coincides with a wall crown tower (i % 5 === 0).
    const segAcc = Math.round((a / (Math.PI * 2)) * 60);
    if (segAcc % 5 === 0) continue;
    // Inward bracket end (local x = -0.55) meets the authored wall's outer
    // face at r≈106.95; the lantern itself hangs outward at r≈108.3.
    const wx = p.x + Math.cos(a) * 107.50, wz = p.z + Math.sin(a) * 107.50;
    const hg = new THREE.Group();
    hg.position.set(wx, wallTopY + 0.18, wz);
    hg.rotation.y = -a;
    scene.add(hg);
    add(hg, G.box, toon(0x3c424d), 0.2, 0.02, 0, 1.5, 0.09, 0.09);
    add(hg, G.cyl, toon(0x3c424d), -0.55, 0.0, 0, 0.06, 0.9, 0.06);
    const lantern = celify(MODELS.lanternHang.clone(true));
    lantern.position.set(0.86, -0.03, 0.0);
    lantern.rotation.y = Math.PI;
    lantern.scale.setScalar(2.2);
    hg.add(lantern);
    const rec = reg(hg, 'ice-hanging-lantern', {
      physics: 'decorative-non-solid', footprint: { shape: 'circle', x: wx, z: wz, r: 1.15 },
      support: { type: 'wall-bracket', assetId: iceWallRec.id, bracketY: wallTopY, lanternPivotY: wallTopY + 0.15 },
      noPlacementBlock: true, placement: { angle: a, wallRadius: 107.50, scale: 2.2 },
    });
    rec.assetKey = 'lanternHang';
    rec.qa.support = { attachedTo: iceWallRec.id, bracketOverlap: true, hung: true };
    hangingRecords.push(rec);
  }
  // Phase 3 authored heraldic wall banners replace primitive cloth decoration.
  const bannerRecords = [];
  if (MODELS.Phase3_IceBanner) {
    const bInfo = getAssetInfo('Phase3_IceBanner');
    for (let k = 0; k < 8; k++) {
      const a = (k / 8) * Math.PI * 2 + 0.44;
      if (Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) < 0.3) continue;
      const segAcc = Math.round((a / (Math.PI * 2)) * 60);
      if (segAcc % 5 === 0) continue;
      // Raycast against the authored wall modules puts their outer face at
      // r≈106.9. The banner is 0.77 m deep, so centre it at r≈107.70 to put
      // its back against the stone instead of floating 1.3 m out in the air.
      const wx = p.x + Math.cos(a) * 107.70, wz = p.z + Math.sin(a) * 107.70;
      const by = baseY + 19.45;
      const bg = new THREE.Group(); bg.position.set(wx, by, wz);
      bg.rotation.y = Math.atan2(-Math.cos(a), -Math.sin(a)); // cloth front +Y -> radial outward
      const bm = phase2TemplateClone('Phase3_IceBanner').clone(true);
      bm.scale.setScalar(1.0); bm.position.y = -bInfo.max.y * 0.5; bg.add(bm);
      scene.add(bg);
      const rec = envRegister({
        root: bg, kind: 'ice-wall-banner', assetKey: 'Phase3_IceBanner', zone: 'ice', physics: 'decorative-non-solid',
        footprint: { shape: 'circle', x: wx, z: wz, r: 0.95 }, noPlacementBlock: true,
        support: { type: 'wall-bracket', assetId: iceWallRec.id, bracketY: by, mode: 'hanging-banner' },
        placement: { angle: a, wallRadius: 107.70, phase3: true, scale: 1.0 },
      });
      rec.phase3 = { key: 'Phase3_IceBanner', tag: 'authored heraldic wall banner', authored: true };
      bannerRecords.push(rec);
    }
  }

  window.__iceSummary = {
    spires: spireRecords.length, penguins: penguinRecords.length, golems: golemRecords.length,
    igloos: iglooRecords.length, lanterns: lanternRecords.length, hangingLanterns: hangingRecords.length,
    wallBanners: bannerRecords.length,
    floes: floes.length,
  };
}

// ===========================================================================
// DETERMINISTIC, COLLISION-AWARE WORLD DRESSING
// ===========================================================================
// No unfiltered random scatter: every candidate asks the registry for trail,
// footprint and exclusion clearance before the asset is built. Seeds are local
// to each category, so editing one category never reshuffles another.
function dressWorld() {
  const rng = mulberry32(0xD2E551);
  const R = (a, b) => a + (b - a) * rng();
  const TAU = Math.PI * 2;
  const tryGLB = (key, x, z, scale, rot, opts = {}) => {
    const info = getAssetInfo(key);
    if (!info) return null;
    const profile = { ...(GLB_PROFILES[key] || {}), ...(opts.profile || {}) };
    const fp = footprintFromLocal(x, z, rot, info, profile.shape || 'circle', scale, null, profile.fpFactor ?? 1);
    const cp = clearPlacement(fp, {
      margin: opts.clearance ?? 0.7, path: opts.pathCheck !== false, full: opts.full !== false,
      extraCheck: opts.extraCheck,
    });
    if (!cp.ok) return null;
    return placeGLB(key, x, z, scale, rot, opts);
  };

  // --- Hill woodland: instanced conifers, kept out of trail, yards, sightline --
  const hillFirs = [];
  const firBlockers = [];
  for (let tries = 0; tries < 9000 && hillFirs.length < 184; tries++) {
    const a = R(0, TAU), r = R(112, 332);
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 250) continue;
    if (Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 255) continue;
    // Preserve the open foreground of the hill hero camera.
    if (r < 190 && x > 10 && z > 8) continue;
    const scale = R(0.95, 2.15), rot = R(0, TAU);
    const fp = { shape: 'circle', x, z, r: 3.35 * scale };
    if (nearTrail(x, z, fp.r + 0.8)) continue;
    const cp = clearPlacement(fp, {
      margin: 1.0, path: false, full: true,
      extraCheck: (f) => firBlockers.some((b) => footprintsOverlap(f, b, 1.2)) ? 'fir-spacing' : null,
    });
    if (!cp.ok) continue;
    hillFirs.push({ x, z, s: scale, rot, zone: 'hill' });
    firBlockers.push(fp);
  }
  plantFirs(hillFirs, false);

  // --- Hero gnarled trees around the hill ------------------------------------
  const gnarledRecords = [];
  for (let i = 0, tries = 0; i < 8 && tries < 180; tries++) {
    const a = (i / 8) * TAU + 0.3 + R(-0.14, 0.14);
    const r = R(98, 162);
    const gx = Math.cos(a) * r, gz = Math.sin(a) * r;
    // Keep the huge gnarled hero trees well off the cottage facades and door
    // approaches; one previously stood directly in front of cottage 14.
    if (ENV.records.some((rec) => rec.kind === 'cottage' && Math.hypot(rec.footprint.x - gx, rec.footprint.z - gz) < 21)) continue;
    const rec = tryGLB('gnarled', gx, gz, R(1.6, 2.7), R(0, TAU), { clearance: 1.3 });
    if (rec) { gnarledRecords.push(rec); i++; }
  }

  // --- Hill meadow props ------------------------------------------------------
  let flowerCount = 0, flowerTries = 0;
  while (flowerCount < 42 && flowerTries++ < 800) {
    const a = R(0, TAU), r = R(36, 218);
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 240 || Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 245) continue;
    const key = rng() > 0.5 ? 'flowerRed' : 'flowerYel';
    const rec = tryGLB(key, x, z, R(0.2, 0.33), R(0, TAU), { clearance: 0.32 });
    if (rec) flowerCount++;
  }
  let mushCount = 0, mushTries = 0;
  while (mushCount < 40 && mushTries++ < 900) {
    const a = R(0, TAU), r = R(38, 205);
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 235 || Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 240) continue;
    const rec = tryGLB('mushRed', x, z, R(1.0, 1.72), R(0, TAU), { clearance: 0.28 });
    if (rec) mushCount++;
  }
  let rockCount = 0, rockTries = 0;
  while (rockCount < 24 && rockTries++ < 1400) {
    const a = R(0, TAU), r = R(62, 275);
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 240 || Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 250) continue;
    const scale = R(1.45, 2.65);
    const info = getAssetInfo('rocksBig');
    const fp = { shape: 'circle', x, z, r: Math.max(info.hx, info.hz) * scale * 0.94 };
    const stats = sampleTerrainFootprint(x, z, 0, info, 'circle', scale);
    const rec = tryGLB('rocksBig', x, z, scale, R(0, TAU), {
      clearance: 0.8,
      extraCheck: () => stats.relief > 0.42 * scale ? 'rock-slope' : null,
    });
    if (rec) rockCount++;
  }

  // --- Candy approach: canes, gingerbread, then the working market ----------
  const candyTrail = TRAILS[0];
  for (const side of [-1, 1]) {
    for (let k = 0; k < 6; k++) {
      const pt = polylinePoint(candyTrail.points, 0.79 + k * 0.029);
      const off = (9.4 + (k % 2) * 0.65) * side;
      const wx = pt.x + pt.nx * off, wz = pt.z + pt.nz * off;
      const cp = nearestOnPolyline(wx, wz, candyTrail.points);
      if (cp.d < candyTrail.halfWidth + 3.1) continue;
      // Striped canes line the country approach outside the walls; inside the
      // city the terracotta lanes belong to the authored lamps and planters.
      if (Math.hypot(wx - WORLD.candy.x, wz - WORLD.candy.z) < 103) continue;
      tryGLB(k % 3 === 0 ? 'caneGreen' : 'caneRed', wx, wz, R(4.3, 5.1), -Math.atan2(pt.tz, pt.tx) + R(-0.12, 0.12), {
        clearance: 0.5, pathCheck: false,
      });
    }
  }
  for (let i = 0, tries = 0; i < 12 && tries < 220; tries++) {
    const a = R(0, TAU), r = R(106, 152);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    const rec = tryGLB(i % 2 ? 'gingerMan' : 'gingerWoman', WORLD.candy.x + lx, WORLD.candy.z + lz, R(2.15, 2.75), -a + R(-0.2, 0.2), { clearance: 0.55 });
    if (rec) i++;
  }

  // --- Ice dressing: snow piles/snowmen on the flat shelf, then snow forest --
  let pileCount = 0, pileTries = 0;
  while (pileCount < 20 && pileTries++ < 450) {
    const a = R(0, TAU), r = R(96, 188);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    if (insideIceLake(lx, lz)) continue;
    const rec = tryGLB('snowPile', WORLD.ice.x + lx, WORLD.ice.z + lz, R(2.2, 3.8), R(0, TAU), { clearance: 0.9 });
    if (rec) pileCount++;
  }
  let snowmanCount = 0, snowmanTries = 0;
  while (snowmanCount < 8 && snowmanTries++ < 300) {
    const a = R(0, TAU), r = R(42, 92);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    if (insideIceLake(lx, lz)) continue;
    if (lx > 4 && Math.abs(lz + 6) < 22) continue;
    const rec = tryGLB('snowman', WORLD.ice.x + lx, WORLD.ice.z + lz, R(1.45, 1.9), -a + R(-0.4, 0.4), { clearance: 0.9 });
    if (rec) snowmanCount++;
  }
  const snowFirs = [];
  const snowFirBlockers = [];
  for (let tries = 0; tries < 8000 && snowFirs.length < 148; tries++) {
    const a = R(0, TAU), r = R(122, 305);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    if (insideIceLake(lx, lz)) continue;
    const wx = WORLD.ice.x + lx, wz = WORLD.ice.z + lz;
    const scale = R(0.82, 1.62), rot = R(0, TAU);
    const fp = { shape: 'circle', x: wx, z: wz, r: 3.35 * scale };
    if (nearTrail(wx, wz, fp.r + 0.8)) continue;
    const cp = clearPlacement(fp, {
      margin: 1.0, path: false, full: true,
      extraCheck: (f) => snowFirBlockers.some((b) => footprintsOverlap(f, b, 1.2)) ? 'fir-spacing' : null,
    });
    if (!cp.ok) continue;
    snowFirs.push({ x: wx, z: wz, s: scale, rot, zone: 'ice' });
    snowFirBlockers.push(fp);
  }
  plantFirs(snowFirs, true);
  window.__dressSummary = {
    hillFirs: hillFirs.length, snowFirs: snowFirs.length, gnarled: gnarledRecords.length,
    flowers: flowerCount, mushrooms: mushCount, rocks: rockCount, snowPiles: pileCount, snowmen: snowmanCount,
  };
}

// ===========================================================================
// AMBIENT LIFE & HAND-PLACED SMALL DETAILS
// ===========================================================================
// Purely decorative atmosphere layered on top of the audited environment:
// warmly lit trail lanterns, a hand-painted fork signpost, a picnic on the
// meadow, bunting and balloons on Candy's main street, butterflies and
// fireflies around the hill, campfire sparks, drifting ice-crystal motes and
// snow flurries over the Ice Kingdom. These objects are not ENV colliders;
// every ground placement is either off the trail or clearance-tested, so the
// walkable world and its navigation audits are unchanged.
function buildAmbientDressing() {
  const rng = mulberry32(0xA11B1E5);
  const R = (a, b) => a + (b - a) * rng();
  const TAU = Math.PI * 2;
  const amb = {
    lanterns: [], butterflies: [], balloons: [], poles: 0, flags: 0,
    polesWorld: [], flagMinClearance: Infinity,
    fireflies: null, fireflyData: null, sparks: null, snow: null, iceGlints: null, iceGlintData: null,
  };
  life.ambient = amb;

  const softDot = (inner, outer) => {
    const cv = document.createElement('canvas'); cv.width = cv.height = 64;
    const ctx = cv.getContext('2d');
    const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, inner); g.addColorStop(0.38, outer); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, 64, 64);
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
  };
  const warmDot = softDot('rgba(255,248,220,1)', 'rgba(255,196,112,0.62)');
  const sparkDot = softDot('rgba(255,246,214,1)', 'rgba(255,132,42,0.70)');
  const coolDot = softDot('rgba(244,253,255,1)', 'rgba(160,230,255,0.62)');
  const fireflyDot = softDot('rgba(250,255,210,1)', 'rgba(190,255,120,0.62)');
  const snowDot = softDot('rgba(255,255,255,1)', 'rgba(224,244,255,0.52)');

  const woodMat = toon(C.timber);
  const woodDark = toon(0x3d2b1d);
  const stoneMat = toon(C.rock);
  const ironMat = toon(0x3b3a3d);
  const goldMat = toon(0xc9a13a);
  const warmLamp = glowMat(0xffe1a0, 0xff8f3a, 2.4);
  const coolLamp = glowMat(0xc7f1ff, 0x5fdcff, 2.2);
  const shadow = (m, cast = true, recv = true) => { m.castShadow = cast; m.receiveShadow = recv; return m; };
  const add = (parent, geo, mat, x, y, z, sx = 1, sy = 1, sz = 1, ry = 0, rx = 0, rz = 0) => {
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z); m.scale.set(sx, sy, sz); m.rotation.set(rx, ry, rz);
    shadow(m); parent.add(m); return m;
  };

  // --- 1. Warm lanterns along both approach trails -------------------------
  // Positioned just outside the canonical trail clearance, alternating sides.
  // Each lantern is clearance-tested against every registered object so it
  // never pokes through a cottage, fir or stall.
  for (const tr of TRAILS) {
    const len = polylinePoint(tr.points, 1).progress ? (() => {
      let s = 0; for (let i = 0; i < tr.points.length - 1; i++) s += Math.hypot(tr.points[i + 1][0] - tr.points[i][0], tr.points[i + 1][1] - tr.points[i][1]); return s;
    })() : 1;
    let side = 1, n = 0;
    for (let d = 34; d < len - 16; d += 42) {
      const t = d / len;
      const pt = polylinePoint(tr.points, t);
      side = -side;
      let placed = false;
      for (const extra of [0, 1.6, -1.2, 3.0]) {
        const off = tr.halfWidth + 3.55 + extra;
        const x = pt.x + pt.nx * off * side, z = pt.z + pt.nz * off * side;
        // Trail lanterns belong on the country approach, never on Candy's
        // lamp-lined main street inside the city wall. Stop their run at the
        // gate threshold (local city radius 98 m).
        if (Math.hypot(x - WORLD.candy.x, z - WORLD.candy.z) < 98) continue;
        if (Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 98) continue;
        // No trail lantern in the frozen lake or on a carved basin: these are
        // ground posts, not posts that wade through open water.
        if (insideIceLake(x - WORLD.ice.x, z - WORLD.ice.z)) continue;
        // Do not plant a lamp against a cotton-candy tree trunk (the canopy
        // footprint is much wider than the trunk the clearance test sees).
        if (ENV.records.some((rec) => /cotton/i.test(rec.kind) && Math.hypot(rec.footprint.x - x, rec.footprint.z - z) < 3.0)) continue;
        const fp = { shape: 'circle', x, z, r: 0.5 };
        if (!clearPlacement(fp, { margin: 0.4, path: true, full: true }).ok) continue;
        // Seat the stone foot on the lowest ground under its disc so the base
        // is embedded on slopes rather than hovering over the downhill edge.
        let y = groundUnder(x, z, 0.38);
        if (Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 246) y = Math.max(y, terrainHeight(WORLD.ice.x, WORLD.ice.z) + 0.12);
        // Cool lanterns only once the trail is actually on the Ice snowfield
        // (the same 245 m shelf radius the terrain uses), not on green hills
        // that merely fall inside the wider district-clearance zone.
        const cold = Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z) < 246;
        // The Ice approach already carries ten authored crystal lanterns along
        // the trail; no extra ambient copies, which doubled into a lantern mob.
        if (cold) continue;
        const g = new THREE.Group();
        g.position.set(x, y, z);
        // Face the lamp arm across the trail toward the walker.
        g.rotation.y = Math.atan2(-pt.nx * side, -pt.nz * side);
        add(g, G.cylLow, stoneMat, 0, 0.14, 0, 0.31, 0.28, 0.31);
        add(g, G.box, woodMat, 0, 1.5, 0, 0.16, 2.55, 0.16);
        add(g, G.box, woodDark, 0, 2.76, 0.27, 0.11, 0.11, 0.68);
        add(g, G.box, woodDark, 0.16, 2.58, 0.55, 0.06, 0.31, 0.06);
        add(g, G.box, woodDark, -0.16, 2.58, 0.55, 0.06, 0.31, 0.06);
        add(g, G.box, cold ? coolLamp : warmLamp, 0, 2.35, 0.55, 0.25, 0.34, 0.25);
        add(g, G.coneLow, ironMat, 0, 2.58, 0.55, 0.27, 0.18, 0.27);
        add(g, G.sphere, goldMat, 0, 2.7, 0.55, 0.055, 0.075, 0.055);
        scene.add(g);
        amb.lanterns.push(g);
        placed = true; n++; break;
      }
      if (!placed) continue;
    }
    amb["lanterns_" + tr.id] = n;
  }

  // --- 2. Painted wayfinder on the wedge of meadow between the two trails ---
  // The fork itself is at (0,50). The sign stands symmetrically south of it
  // in the open meadow wedge at (5,62), off both trail beds and trees, facing north toward the hill so a walker
  // leaving the treehouse reads "Candy" to the left and "Ice" to the right.
  {
    // Clear of the willow at (-2.2,63.4) and both trail beds; confirmed by a
    // full-record clearance search in the current build.
    const found = { x: 5, z: 62, y: groundUnder(5, 62, 0.8) };
    {
      const sg = new THREE.Group();
      sg.position.set(found.x, found.y, found.z);
      add(sg, G.cylLow, stoneMat, 0, 0.12, 0, 0.6, 0.24, 0.6);
      add(sg, G.cylLow, woodMat, 0, 1.75, 0, 0.15, 3.3, 0.15);
      add(sg, G.coneLow, woodDark, 0, 3.46, 0, 0.26, 0.24, 0.26);
      const targets = [
        { label: 'Candy Kingdom', color: '#ffc1d6', dx: WORLD.candy.x - found.x, dz: WORLD.candy.z - found.z, y: 3.04 },
        { label: 'Ice Kingdom', color: '#bfe9ff', dx: WORLD.ice.x - found.x, dz: WORLD.ice.z - found.z, y: 2.48 },
      ];
      // Both boards face north toward the hill. From that approach Candy lies
      // to the left and Ice to the right, and the arrow flips accordingly.
      const faceYaw = Math.PI;
      const rightX = Math.cos(faceYaw), rightZ = -Math.sin(faceYaw);
      for (const tg of targets) {
        const board = new THREE.Group();
        board.rotation.y = faceYaw;
        const arrowRight = (tg.dx * rightX + tg.dz * rightZ) > 0;
        const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128;
        const ctx = cv.getContext('2d');
        ctx.clearRect(0, 0, 512, 128);
        // Board body is inset so a contrasting dark arrow can protrude
        // clearly beyond its edge; the label is centred inside the body.
        ctx.fillStyle = 'rgba(34,20,20,.30)'; ctx.beginPath(); ctx.roundRect(42, 13, 434, 108, 22); ctx.fill();
        ctx.fillStyle = tg.color; ctx.beginPath(); ctx.roundRect(40, 8, 428, 104, 22); ctx.fill();
        ctx.strokeStyle = 'rgba(70,36,30,.55)'; ctx.lineWidth = 5; ctx.beginPath(); ctx.roundRect(43, 11, 422, 98, 19); ctx.stroke();
        ctx.beginPath();
        if (arrowRight) { ctx.moveTo(448, 30); ctx.lineTo(508, 61); ctx.lineTo(448, 92); }
        else { ctx.moveTo(60, 30); ctx.lineTo(4, 61); ctx.lineTo(60, 92); }
        ctx.closePath(); ctx.fillStyle = 'rgba(54,29,25,.88)'; ctx.fill();
        ctx.fillStyle = '#2e1915'; ctx.font = '600 48px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(tg.label, 254, 62);
        const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
        const face = new THREE.Mesh(new THREE.PlaneGeometry(2.05, 0.51), new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.78, metalness: 0.0, side: THREE.DoubleSide }));
        face.position.set(arrowRight ? 1.38 : -1.38, tg.y, 0.17); face.castShadow = true;
        board.add(face);
        board.position.set(0, 0, 0);
        sg.add(board);
      }
      scene.add(sg);
      amb.signpost = { x: +found.x.toFixed(2), z: +found.z.toFixed(2) };
    }
  }

  // --- 3. A picnic laid out in the open foreground meadow -------------------
  // Fixed to (24,25): clear of the treehouse bounds (max x 24.9, max z 17.3),
  // both trails, the fireside terrace and every registered solid. Visible
  // from the default hill view and under open sky rather than the stairwell.
  {
    const site = { x: 24, z: 25, y: 0 };
    const cs = []; for (let ix = -2; ix <= 2; ix += 2) for (let iz = -2; iz <= 2; iz += 2) cs.push(terrainHeight(site.x + ix, site.z + iz));
    // Seat the basket and cushions on the highest sampled ground so they
    // never sink into an uphill edge; the cloth still follows every vertex.
    site.y = Math.max(...cs);
    if (site) {
      const g = new THREE.Group();
      g.position.set(site.x, site.y + 0.05, site.z);
      g.rotation.y = 0.32; // basket toward the hill, cushions toward the viewer
      // Part the tall meadow grass and flowers around the blanket so the
      // picnic reads as a little clearing rather than poking through blades.
      {
        const cosC = Math.cos(g.rotation.y), sinC = Math.sin(g.rotation.y);
        const tmpM = new THREE.Matrix4(), tmpP = new THREE.Vector3();
        scene.traverse((o) => {
          if (!o.isInstancedMesh || !(o.userData.grass || o.userData.flowers)) return;
          const arr = o.instanceMatrix.array, pad = o.userData.flowers ? 0.12 : 0.28;
          for (let i = 0; i < o.count; i++) {
            tmpM.fromArray(arr, i * 16); tmpP.setFromMatrixPosition(tmpM);
            const dx = tmpP.x - site.x, dz = tmpP.z - site.z;
            const lx = dx * cosC - dz * sinC, lz = dx * sinC + dz * cosC;
            if (Math.abs(lx) < 3.3 * 0.5 + pad && Math.abs(lz) < 2.45 * 0.5 + pad) {
              tmpM.makeScale(0, 0, 0).setPosition(tmpP);
              o.setMatrixAt(i, tmpM);
            }
          }
          o.instanceMatrix.needsUpdate = true;
        });
      }
      // Gingham cloth that conforms to the slope instead of hovering as a plane.
      const gc = document.createElement('canvas'); gc.width = gc.height = 128;
      const gx = gc.getContext('2d'); gx.fillStyle = '#f8ead6'; gx.fillRect(0, 0, 128, 128);
      gx.fillStyle = 'rgba(214,74,78,.72)'; for (let i = 0; i < 128; i += 32) { gx.fillRect(i, 0, 16, 128); gx.fillRect(0, i, 128, 16); }
      gx.fillStyle = 'rgba(214,74,78,.35)'; for (let i = 0; i < 128; i += 32) for (let j = 0; j < 128; j += 32) gx.fillRect(i, j, 16, 16);
      const gtex = new THREE.CanvasTexture(gc); gtex.wrapS = gtex.wrapT = THREE.RepeatWrapping; gtex.repeat.set(2.2, 1.7); gtex.colorSpace = THREE.SRGBColorSpace; gtex.anisotropy = 4;
      const cw = 3.3, cd = 2.45, NX = 8, NZ = 6, pos = [], uv = [], idx = [];
      const cosR = Math.cos(g.rotation.y), sinR = Math.sin(g.rotation.y);
      for (let iz = 0; iz <= NZ; iz++) for (let ix = 0; ix <= NX; ix++) {
        const lx = (ix / NX - 0.5) * cw, lz = (iz / NZ - 0.5) * cd;
        const wx = site.x + lx * cosR + lz * sinR, wz = site.z - lx * sinR + lz * cosR;
        pos.push(lx, terrainHeight(wx, wz) + 0.055 - (site.y + 0.05), lz);
        uv.push(ix / NX, iz / NZ);
      }
      for (let iz = 0; iz < NZ; iz++) for (let ix = 0; ix < NX; ix++) {
        const a = iz * (NX + 1) + ix, b = a + 1, c = a + NX + 1, d = c + 1;
        idx.push(a, c, b, b, c, d);
      }
      const cgeo = new THREE.BufferGeometry();
      cgeo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      cgeo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      cgeo.setIndex(idx); cgeo.computeVertexNormals();
      const cloth = new THREE.Mesh(cgeo, new THREE.MeshStandardMaterial({ map: gtex, roughness: 0.94, metalness: 0, side: THREE.DoubleSide }));
      cloth.receiveShadow = true; g.add(cloth);
      // Woven basket with a handle, a folded napkin and a pair of cushions.
      const wicker = toon(0xa86b3d), wickerDark = toon(0x6e4529), linen = toon(0xf4e5ce);
      // Local ground height under a point on the cloth, relative to the group.
      // Each item is seated on this so nothing floats above the sloping blanket.
      const clothY = (lx, lz) => terrainHeight(site.x + lx * cosR + lz * sinR, site.z - lx * sinR + lz * cosR) - site.y + 0.025;
      add(g, G.box, wicker, -0.78, clothY(-0.78, -0.42) + 0.22, -0.42, 0.78, 0.44, 0.52, 0.22);
      add(g, G.box, wickerDark, -0.78, clothY(-0.78, -0.42) + 0.46, -0.42, 0.82, 0.08, 0.56, 0.22);
      add(g, new THREE.TorusGeometry(1, 0.1, 8, 20), wickerDark, -0.78, clothY(-0.78, -0.42) + 0.5, -0.42, 0.31, 0.38, 0.28, 0.22, 0, Math.PI / 2);
      add(g, G.box, linen, -0.56, clothY(-0.56, -0.36) + 0.51, -0.36, 0.45, 0.035, 0.38, 0.5, 0, 0.18, 0.05);
      add(g, G.box, toon(0xe9b45c), 0.75, clothY(0.75, 0.32) + 0.085, 0.32, 0.62, 0.17, 0.62, 0.25);
      add(g, G.box, toon(0xcf7f8e), 0.03, clothY(0.03, 0.58) + 0.08, 0.58, 0.6, 0.16, 0.58, -0.3);
      // Two little plates, a round loaf and a red apple.
      const plateMat = toon(0xf7f0e4);
      add(g, G.cyl, plateMat, 0.85, clothY(0.85, -0.28) + 0.03, -0.28, 0.27, 0.035, 0.27);
      add(g, G.cyl, plateMat, 0.28, clothY(0.28, -0.45) + 0.03, -0.45, 0.24, 0.035, 0.24);
      add(g, G.sphere, toon(0xc98a4c), 0.85, clothY(0.85, -0.28) + 0.15, -0.28, 0.2, 0.15, 0.18);
      add(g, G.sphere, toon(0xd94a45), 0.28, clothY(0.28, -0.45) + 0.135, -0.45, 0.115, 0.115, 0.115);
      add(g, G.cylLow, woodDark, 0.28, clothY(0.28, -0.45) + 0.26, -0.45, 0.018, 0.1, 0.018, 0, 0, 0.25);
      scene.add(g);
      amb.picnic = { x: +site.x.toFixed(2), z: +site.z.toFixed(2) };
    }
  }

  // --- 4. Butterflies in the meadow ----------------------------------------
  {
    const wingGeo = new THREE.PlaneGeometry(0.3, 0.25);
    wingGeo.rotateX(-Math.PI / 2);
    const palette = [0xffd27a, 0xf5a6c8, 0xf7efe0, 0x9ed7ff, 0xffb07a, 0xd6b3ff];
    for (let i = 0; i < 18; i++) {
      const a = R(0, TAU), r = R(20, 108);
      const bx = Math.cos(a) * r, bz = Math.sin(a) * r;
      // Stay over open meadow, not under the treehouse stairs or roof.
      if (nearTrail(bx, bz, 2.5) || (bx > -16 && bx < 29 && bz > -16 && bz < 23)) { i--; continue; }
      // Do not seed a butterfly inside a cottage, tree trunk, rock or well;
      // its looping flight radius is up to 2.4 m, so reserve a 3.2 m disc.
      let blocked = false;
      for (const rec of ENV.records) {
        if (rec.physics === 'decorative-non-solid' || !rec.footprint) continue;
        if (footprintsOverlap({ shape: 'circle', x: bx, z: bz, r: 3.2 }, rec.footprint, 0.2)) { blocked = true; break; }
      }
      if (blocked) { i--; continue; }
      const gy = groundUnder(bx, bz, 1.2);
      const col = palette[i % palette.length];
      const wm = new THREE.MeshStandardMaterial({ color: col, roughness: 0.82, metalness: 0, emissive: new THREE.Color(col), emissiveIntensity: 0.16, side: THREE.DoubleSide });
      const g = new THREE.Group();
      const left = new THREE.Group(), right = new THREE.Group();
      const lw = new THREE.Mesh(wingGeo, wm); lw.position.x = -0.16; left.add(lw);
      const rw = new THREE.Mesh(wingGeo, wm); rw.position.x = 0.16; right.add(rw);
      const body = new THREE.Mesh(G.cylLow, toon(0x3a2a25)); body.scale.set(0.035, 0.26, 0.035); body.rotation.x = Math.PI / 2; body.position.z = 0.02; g.add(left, right, body);
      g.userData = { bx, bz, by: gy + R(1.2, 2.6), r: R(0.9, 2.4), speed: R(0.5, 1.1), phase: R(0, TAU), wing: R(8, 13), left, right, s: R(0.75, 1.15) };
      g.scale.setScalar(g.userData.s);
      scene.add(g); amb.butterflies.push(g);
    }
  }

  // --- 5. Fireflies around the fireside terrace and lower meadow -----------
  {
    const n = 110, pos = new Float32Array(n * 3), data = [];
    for (let i = 0, tries = 0; i < n && tries < 4000; tries++) {
      let bx, bz;
      if (i < 55) { const a = R(0, TAU), r = R(6, 28); bx = FIRE_SITE.x + Math.cos(a) * r; bz = FIRE_SITE.z + Math.sin(a) * r; }
      else { const a = R(0, TAU), r = R(18, 96); bx = Math.cos(a) * r; bz = Math.sin(a) * r; }
      // Outside the treehouse footprint and its stair/lookout apron.
      if (bx > -15 && bx < 28 && bz > -15 && bz < 21) continue;
      // Keep firefly clouds in open air, not inside cottages, trunks or rocks.
      let blocked = false;
      for (const rec of ENV.records) {
        if (rec.physics === 'decorative-non-solid' || !rec.footprint) continue;
        if (footprintsOverlap({ shape: 'circle', x: bx, z: bz, r: 1.8 }, rec.footprint, 0.1)) { blocked = true; break; }
      }
      if (blocked) continue;
      const by = groundUnder(bx, bz, 1.2) + R(0.7, 3.6);
      pos[i * 3] = bx; pos[i * 3 + 1] = by; pos[i * 3 + 2] = bz;
      data.push({ bx, by, bz, ph: R(0, TAU), sp: R(0.35, 0.9), rx: R(0.4, 1.6), ry: R(0.3, 0.8), rz: R(0.4, 1.6) });
      i++;
    }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xd8ff9e, map: fireflyDot, size: 0.5, sizeAttenuation: true, transparent: true, opacity: 0.88, depthWrite: false, blending: THREE.AdditiveBlending, fog: true }));
    pts.frustumCulled = false; scene.add(pts);
    amb.fireflies = pts; amb.fireflyData = data;
  }

  // --- 6. Campfire sparks rising and fading above the flames ---------------
  {
    const n = 64, pos = new Float32Array(n * 3), data = [];
    for (let i = 0; i < n; i++) {
      data.push({ ph: R(0, 1), sp: R(0.14, 0.34), rx: R(-1.1, 1.1), rz: R(-1.1, 1.1), sway: R(0, TAU) });
      pos[i * 3] = FIRE_SITE.x; pos[i * 3 + 1] = FIRE_SITE.y + 1; pos[i * 3 + 2] = FIRE_SITE.z;
    }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xffc070, map: sparkDot, size: 0.3, sizeAttenuation: true, transparent: true, opacity: 0.95, depthWrite: false, blending: THREE.AdditiveBlending, fog: true }));
    pts.frustumCulled = false; pts.visible = life.fireOn; scene.add(pts);
    amb.sparks = pts; amb.sparkData = data;
  }

  // --- 7. Candy main street: striped bunting poles, pennant garlands and
  //        helium balloons. Built in the district's local frame so the
  //        street's stepped floor datum is respected exactly. -----------------
  {
    const c = WORLD.candy, baseY = terrainHeight(c.x, c.z);
    const cg = new THREE.Group(); cg.position.set(c.x, baseY, c.z); scene.add(cg);
    const flagCols = [0xffd166, 0xff8fab, 0x8fd9c4, 0xa7c7ff, 0xfff0d0, 0xc9a7ff, 0xffb07a];
    const flagPos = [], bulbPos = [];
    const poleCols = [toon(C.candyCream), toon(C.candyRose), toon(C.candyMint)];
    const floorAt = (lx, lz) => candyFloorLocal(lx, lz);
    const poleTop = 5.55;
    let pairs = 0;
    for (let lx = -98; lx <= -43.5 && pairs < 7; lx += 4.4) {
      for (const sideOffset of [0, 0.8, -0.8]) {
        if (pairs >= 7) break;
        const lz = 4.9 + sideOffset;
        let ok = true;
        for (const s of [-1, 1]) {
          const wx = c.x + lx, wz = c.z + lz * s;
          if (!clearPlacement({ shape: 'circle', x: wx, z: wz, r: 0.38 }, { margin: 0.38, path: false, full: true }).ok) { ok = false; break; }
        }
        if (!ok) continue;
        for (const s of [-1, 1]) {
          const zz = lz * s, fy = floorAt(lx, zz);
          add(cg, G.cylLow, poleCols[(pairs + (s > 0 ? 0 : 1)) % poleCols.length], lx, fy + poleTop * 0.5, zz, 0.095, poleTop, 0.095);
          add(cg, G.sphere, glowMat(0xffe1a0, 0xff8f3a, 1.9), lx, fy + poleTop + 0.08, zz, 0.17, 0.2, 0.17);
          add(cg, G.sphere, toon(C.candyCream), lx, fy + 0.08, zz, 0.26, 0.11, 0.26);
          amb.polesWorld.push({ x: +(c.x + lx).toFixed(2), z: +(c.z + zz).toFixed(2), baseY: +(baseY + fy).toFixed(2), topY: +(baseY + fy + poleTop).toFixed(2), laneOffset: +Math.abs(zz).toFixed(2) });
        }
        // Catenary swag between the two poles, crossing above the walk lane.
        const A = [-0.0, floorAt(lx, lz) + poleTop - 0.28, lz], B = [0.0, floorAt(lx, -lz) + poleTop - 0.28, -lz];
        const flagsOnLine = 12;
        for (let k = 0; k < flagsOnLine; k++) {
          const t = (k + 0.5) / flagsOnLine;
          const z = A[2] + (B[2] - A[2]) * t;
          const sag = Math.sin(Math.PI * t) * 1.05 + 0.08;
          const y = A[1] + (B[1] - A[1]) * t - sag;
          flagPos.push({ x: lx + 0.02, y, z, rot: Math.PI / 2, color: flagCols[(k + pairs * 2) % flagCols.length] });
          // Lowest fabric edge above the stepped street floor: must clear a
          // visitor's head comfortably (poles/garlands are never eye-level).
          amb.flagMinClearance = Math.min(amb.flagMinClearance, y - 0.44 - floorAt(lx, z));
          if (k % 2 === 0) bulbPos.push({ x: lx, y: y + 0.07, z: z + (t < 0.5 ? 0.22 : -0.22) });
        }
        // Thin rope line following the swag (a tube of 14 straight segments).
        const rope = toon(0x6e4f35);
        const segs = 14;
        for (let k = 0; k < segs; k++) {
          const t0 = k / segs, t1 = (k + 1) / segs;
          const z0 = A[2] + (B[2] - A[2]) * t0, z1 = A[2] + (B[2] - A[2]) * t1;
          const y0 = A[1] + (B[1] - A[1]) * t0 - Math.sin(Math.PI * t0) * 1.05;
          const y1 = A[1] + (B[1] - A[1]) * t1 - Math.sin(Math.PI * t1) * 1.05;
          const dz = z1 - z0, dy = y1 - y0, L = Math.hypot(dz, dy);
          const m = add(cg, G.cylLow, rope, lx, (y0 + y1) * 0.5, (z0 + z1) * 0.5, 0.026, L, 0.026);
          m.rotation.x = Math.atan2(dz, dy);
        }
        pairs++;
        break;
      }
    }
    if (flagPos.length) {
      const tri = new THREE.BufferGeometry();
      tri.setAttribute('position', new THREE.Float32BufferAttribute([0, 0.02, 0, 0, -0.44, 0, 0.5, -0.21, 0], 3));
      tri.setIndex([0, 1, 2]); tri.computeVertexNormals();
      const fm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.78, metalness: 0, side: THREE.DoubleSide });
      const inst = new THREE.InstancedMesh(tri, fm, flagPos.length);
      const dummy = new THREE.Object3D(), col = new THREE.Color();
      flagPos.forEach((f, i) => {
        dummy.position.set(f.x, f.y, f.z); dummy.rotation.set(0, f.rot, 0); dummy.scale.setScalar(1.0); dummy.updateMatrix();
        inst.setMatrixAt(i, dummy.matrix); inst.setColorAt(i, col.setHex(f.color));
      });
      inst.instanceMatrix.needsUpdate = true; if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
      inst.castShadow = false; cg.add(inst); amb.flags = flagPos.length;
    }
    if (bulbPos.length) {
      const bg = new THREE.SphereGeometry(0.07, 8, 6);
      const bm = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 1.5, 0.78), toneMapped: false });
      const inst = new THREE.InstancedMesh(bg, bm, bulbPos.length);
      const dummy = new THREE.Object3D();
      bulbPos.forEach((b, i) => { dummy.position.set(b.x, b.y, b.z); dummy.updateMatrix(); inst.setMatrixAt(i, dummy.matrix); });
      inst.instanceMatrix.needsUpdate = true; cg.add(inst);
    }
    amb.poles = pairs;
    amb.bulbs = bulbPos.length;

    // Helium balloons tied beside the market lane.
    const balloonCols = [0xff9fbe, 0xffd36e, 0x92dcc7, 0xa9c2ff, 0xd2a6ff, 0xffb184];
    const balloonCands = [[-96.0, 7.2], [-92.4, -7.0], [-86.4, 6.9], [-82.0, -7.1], [-73.0, 7.2], [-66.5, -7.0], [-58.6, 7.2], [-52.4, -7.0], [-48.0, 7.1]];
    let bi = 0;
    for (const [lx, lz] of balloonCands) {
      if (bi >= 9) break;
      const wx = c.x + lx, wz = c.z + lz;
      if (!clearPlacement({ shape: 'circle', x: wx, z: wz, r: 0.42 }, { margin: 0.3, path: false, full: true }).ok) continue;
      const fy = floorAt(lx, lz), h = R(4.2, 5.3);
      const color = balloonCols[bi % balloonCols.length];
      const bm = new THREE.MeshStandardMaterial({ color, roughness: 0.22, metalness: 0.02, emissive: new THREE.Color(color), emissiveIntensity: 0.12, envMapIntensity: 0.85 });
      const g = new THREE.Group(); g.position.set(lx, fy, lz);
      const str = add(g, G.cylLow, toon(0xf3e7d5), 0, h * 0.5, 0, 0.012, h, 0.012); str.castShadow = false;
      add(g, G.coneLow, bm, 0, h + 0.02, 0, 0.11, 0.16, 0.11, 0, Math.PI);
      const b = add(g, G.sphere, bm, 0, h + 0.6, 0, 0.52, 0.66, 0.52); b.rotation.z = R(-0.12, 0.12);
      add(g, G.sphere, toon(C.candyCream), 0.16, 0.06, 0.12, 0.19, 0.09, 0.19).castShadow = false;
      g.userData = { baseY: fy, phase: R(0, TAU), speed: R(0.55, 1.0) };
      cg.add(g); amb.balloons.push(g); bi++;
    }
  }

  // --- 8. Ice-crystal glints hovering over the frozen lake and snow flurries
  //        across the whole Ice shelf. ---------------------------------------
  {
    const p = WORLD.ice, baseY = terrainHeight(p.x, p.z);
    const lakeX = p.x + 155, lakeZ = p.z - 92, n = 84, pos = new Float32Array(n * 3), data = [];
    for (let i = 0; i < n; i++) {
      const a = R(0, TAU), r = R(8, 56);
      const x = lakeX + Math.cos(a) * r, z = lakeZ + Math.sin(a) * r;
      const y = terrainHeight(x, z) + R(0.3, 2.1);
      pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z;
      data.push({ bx: x, by: y, bz: z, ph: R(0, TAU), sp: R(0.3, 0.8) });
    }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xc9f2ff, map: coolDot, size: 0.5, sizeAttenuation: true, transparent: true, opacity: 0.85, depthWrite: false, blending: THREE.AdditiveBlending, fog: true }));
    pts.frustumCulled = false; scene.add(pts); amb.iceGlints = pts; amb.iceGlintData = data;

    const sn = 900, sp = new Float32Array(sn * 3), sd = [];
    for (let i = 0; i < sn; i++) {
      const a = R(0, TAU), r = Math.sqrt(rng()) * 248;
      const bx = p.x + Math.cos(a) * r, bz = p.z + Math.sin(a) * r;
      const y0 = baseY + R(1, 74);
      sp[i * 3] = bx; sp[i * 3 + 1] = y0; sp[i * 3 + 2] = bz;
      sd.push({ bx, bz, y0, sp: R(0.9, 2.4), ph: R(0, TAU), dr: R(0.5, 2.0) });
    }
    const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(sp, 3));
    const snow = new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xf2fbff, map: snowDot, size: 0.58, sizeAttenuation: true, transparent: true, opacity: 0.8, depthWrite: false, blending: THREE.NormalBlending, fog: true }));
    snow.frustumCulled = false; scene.add(snow); amb.snow = snow; amb.snowData = sd; amb.iceBaseY = baseY;
  }

  window.__ambientSummary = {
    lanterns: amb.lanterns.length, signpost: !!amb.signpost, picnic: !!amb.picnic,
    butterflies: amb.butterflies.length, fireflies: amb.fireflyData?.length || 0,
    sparks: amb.sparkData?.length || 0, buntingPairs: amb.poles, flags: amb.flags,
    balloons: amb.balloons.length, iceGlints: amb.iceGlintData?.length || 0, snow: amb.snowData?.length || 0,
  };
}

function updateAmbient(dt, t) {
  const a = life.ambient;
  if (!a) return;
  const cam = camera.position;
  // Butterflies: lazy looping flight with quick wing beats.
  for (const b of a.butterflies) {
    const d = b.userData, ang = t * d.speed * 0.6 + d.phase;
    b.position.set(
      d.bx + Math.cos(ang) * d.r + Math.sin(t * 0.9 + d.phase) * 0.3,
      d.by + Math.sin(t * 1.7 + d.phase) * 0.32,
      d.bz + Math.sin(ang) * d.r * 0.72
    );
    b.rotation.y = -ang + Math.sin(t * 1.3 + d.phase) * 0.4;
    const flap = 0.28 + 0.62 * Math.sin(t * d.wing + d.phase);
    d.left.rotation.z = flap; d.right.rotation.z = -flap;
  }
  // Fireflies: soft drifting, visible around the hill only when near enough.
  if (a.fireflies) {
    const nearHill = Math.hypot(cam.x, cam.z) < 480;
    a.fireflies.visible = nearHill;
    if (nearHill) {
      const pos = a.fireflies.geometry.attributes.position;
      for (let i = 0; i < a.fireflyData.length; i++) {
        const d = a.fireflyData[i];
        pos.array[i * 3] = d.bx + Math.sin(t * d.sp + d.ph) * d.rx;
        pos.array[i * 3 + 1] = d.by + Math.sin(t * d.sp * 1.6 + d.ph * 1.9) * d.ry;
        pos.array[i * 3 + 2] = d.bz + Math.cos(t * d.sp * 0.8 + d.ph) * d.rz;
      }
      pos.needsUpdate = true;
    }
  }
  // Campfire sparks rise, drift and loop; hidden entirely when the fire is out.
  if (a.sparks) {
    a.sparks.visible = life.fireOn && Math.hypot(cam.x - FIRE_SITE.x, cam.z - FIRE_SITE.z) < 360;
    if (a.sparks.visible) {
      const pos = a.sparks.geometry.attributes.position;
      for (let i = 0; i < a.sparkData.length; i++) {
        const d = a.sparkData[i], age = (t * d.sp + d.ph) % 1;
        pos.array[i * 3] = FIRE_SITE.x + d.rx * (0.25 + age * 1.25) + Math.sin(t * 2.7 + d.sway) * 0.2 * age;
        pos.array[i * 3 + 1] = FIRE_SITE.y + 0.8 + age * 6.8;
        pos.array[i * 3 + 2] = FIRE_SITE.z + d.rz * (0.25 + age * 1.15) + Math.cos(t * 2.3 + d.sway) * 0.18 * age;
      }
      pos.needsUpdate = true;
    }
  }
  // Balloons bob gently on their strings.
  for (const g of a.balloons) {
    const d = g.userData;
    g.position.y = d.baseY + Math.sin(t * d.speed + d.phase) * 0.24;
    g.rotation.z = Math.sin(t * d.speed * 0.72 + d.phase) * 0.055;
    g.rotation.x = Math.cos(t * d.speed * 0.6 + d.phase) * 0.035;
  }
  // Ice glints and local snowfall.
  if (a.iceGlints) {
    const nearIce = Math.hypot(cam.x - WORLD.ice.x, cam.z - WORLD.ice.z) < 560;
    a.iceGlints.visible = nearIce;
    if (nearIce) {
      const pos = a.iceGlints.geometry.attributes.position;
      for (let i = 0; i < a.iceGlintData.length; i++) {
        const d = a.iceGlintData[i];
        pos.array[i * 3] = d.bx + Math.sin(t * d.sp + d.ph) * 0.7;
        pos.array[i * 3 + 1] = d.by + Math.sin(t * d.sp * 1.5 + d.ph * 2.1) * 0.35;
        pos.array[i * 3 + 2] = d.bz + Math.cos(t * d.sp * 0.8 + d.ph) * 0.7;
      }
      pos.needsUpdate = true;
    }
  }
  if (a.snow) {
    const nearIce = Math.hypot(cam.x - WORLD.ice.x, cam.z - WORLD.ice.z) < 560;
    a.snow.visible = nearIce;
    if (nearIce) {
      const pos = a.snow.geometry.attributes.position, H = 74;
      for (let i = 0; i < a.snowData.length; i++) {
        const d = a.snowData[i];
        let age = (d.y0 - a.iceBaseY - t * d.sp) % H; if (age < 0) age += H;
        pos.array[i * 3] = d.bx + Math.sin(t * 0.33 + d.ph) * d.dr;
        pos.array[i * 3 + 1] = a.iceBaseY + age + 0.6;
        pos.array[i * 3 + 2] = d.bz + Math.cos(t * 0.27 + d.ph * 1.3) * d.dr;
      }
      pos.needsUpdate = true;
    }
  }
}

// ---------------------------------------------------------------------------
// Build
// ---------------------------------------------------------------------------
await loadModels();
await buildTerrain();
scatterGrass();
buildTreehouseReal();
buildPhase2Grass();
clearMeadowVegetationFromWater();
buildCandy();
buildIce();
buildHorizon();
buildLife();
dressWorld();
buildAmbientDressing();
await installScannedWorldAssets({ scene, terrainHeight, WORLD, mulberry32, renderer, env: ENV });

// ---------------------------------------------------------------------------
// Marshall Lee (Jay) & Prince Gumball (Sunghoon): living at the fireside
// ---------------------------------------------------------------------------
// Two quiet residents, built from the real 3D character models (Jay Complete
// V6 and Sunghoon Complete V47, web-ready exports) with the old cutout sprites
// kept only as a load fallback. There is no nameplate, prompt, menu or dialogue
// for them: they follow their own small routine (make music, warm up, practise
// a flourish, watch the hill), keep one another company, and simply react when
// a visitor clicks or walks up to them.
const hillResidents = [];
const residentParticles = [];
const residentParticleTex = {};
const residentState = { hover: null };

const residentShadowTex = (() => {
  const cv = document.createElement('canvas');
  cv.width = 128; cv.height = 64;
  const c = cv.getContext('2d');
  c.save(); c.translate(64, 32); c.scale(1, .5);
  const g = c.createRadialGradient(0, 0, 2, 0, 0, 60);
  g.addColorStop(0, 'rgba(8,3,12,.72)');
  g.addColorStop(.55, 'rgba(8,3,12,.36)');
  g.addColorStop(1, 'rgba(8,3,12,0)');
  c.fillStyle = g; c.beginPath(); c.arc(0, 0, 60, 0, Math.PI * 2); c.fill(); c.restore();
  return new THREE.CanvasTexture(cv);
})();

function residentCanvasTexture(cv) {
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function residentParticleTexture(kind) {
  if (residentParticleTex[kind]) return residentParticleTex[kind];
  const cv = document.createElement('canvas');
  cv.width = 128; cv.height = 128;
  const c = cv.getContext('2d');
  c.lineJoin = 'round'; c.lineCap = 'round';
  if (kind === 'note') {
    c.fillStyle = '#ffe6a8'; c.strokeStyle = '#ffe6a8';
    c.lineWidth = 9; c.beginPath(); c.moveTo(77, 26); c.lineTo(77, 91); c.stroke();
    c.beginPath(); c.moveTo(77, 28); c.quadraticCurveTo(105, 38, 105, 59); c.lineWidth = 11; c.stroke();
    c.beginPath(); c.ellipse(58, 95, 22, 15, -.3, 0, Math.PI * 2); c.fill();
    c.beginPath(); c.ellipse(103, 83, 18, 13, -.3, 0, Math.PI * 2); c.fill();
  } else {
    c.translate(64, 64); c.beginPath();
    for (let i = 0; i < 10; i++) {
      const r = i % 2 ? 22 : 52, a = -Math.PI / 2 + i * Math.PI / 5;
      c.lineTo(Math.cos(a) * r, Math.sin(a) * r);
    }
    c.closePath(); c.fillStyle = '#ffd58d'; c.fill(); c.lineWidth = 5; c.strokeStyle = '#fff7df'; c.stroke();
  }
  residentParticleTex[kind] = residentCanvasTexture(cv);
  return residentParticleTex[kind];
}

function createCutoutResident(spec, texture) {
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const aspect = texture.image.width / texture.image.height;
  const group = new THREE.Group();
  const shadow = new THREE.Mesh(
    new THREE.PlaneGeometry(spec.h * aspect * 1.12, spec.h * aspect * .55),
    new THREE.MeshBasicMaterial({ map: residentShadowTex, transparent: true, opacity: .7, depthWrite: false, fog: false })
  );
  shadow.rotation.x = -Math.PI / 2; shadow.position.y = .035; shadow.renderOrder = 2;
  group.add(shadow);
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({
    map: texture, transparent: true, alphaTest: .035, depthWrite: true, fog: false,
    color: 0xfff5eb, toneMapped: true,
  }));
  sprite.center.set(.5, 0);
  sprite.scale.set(spec.h * aspect, spec.h, 1);
  sprite.position.y = .045;
  sprite.renderOrder = 8;
  group.add(sprite);
  scene.add(group);
  const actor = {
    ...spec, group, sprite, shadow, texture, aspect,
    baseW: spec.h * aspect, baseH: spec.h,
    x: spec.x, z: spec.z, facing: 1,
    planIndex: 0, state: 'act', action: null, beatElapsed: 0, beatDuration: 1,
    tx: spec.x, tz: spec.z, speed: .42,
    reaction: null, ackCooldown: 0, emitTimer: 0, listening: false, admiring: false,
    hovered: false, phase: spec.phase || 0,
  };
  group.position.set(actor.x, terrainHeight(actor.x, actor.z), actor.z);
  residentBeginBeat(actor);
  hillResidents.push(actor);
  return actor;
}

// Real 3D residents: a static GLB (no rig) standing on the terrain at its own
// origin, scaled to the resident's world height and animated as a whole figure.
function prepareResidentModel(root, id, clips = []) {
  root.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(root);
  const nativeHeight = Math.max(.5, box.max.y - Math.min(0, box.min.y));
  const pickMeshes = [];
  root.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = false; o.receiveShadow = false;
    o.userData.residentId = id;
    pickMeshes.push(o);
  });
  return { kind: 'model', root, nativeHeight, pickMeshes, clips };
}

// Clip library mapping for the rigged residents (clips baked into the GLBs).
const RESIDENT_CLIPS = {
  jay: { music: 'Guitar', rest: 'Idle', warm: 'Warm', view: 'View' },
  sunghoon: { staff: 'StaffFlourish', rest: 'Idle', look: 'Idle', view: 'View' },
};
const RESIDENT_GESTURES = {
  jay: ['Nod', 'Shrug', 'Laugh', 'Talk', 'ShakeHead'],
  sunghoon: ['Nod', 'Shrug', 'Laugh', 'Talk', 'ShakeHead', 'Surprise'],
};

function playResidentClip(a, name, opts = {}) {
  const next = a.actions && a.actions[name];
  if (!next) return;
  if (a.currentClip === name) {
    if (opts.timeScale != null) next.timeScale = opts.timeScale;
    return;
  }
  const prev = a.currentAction;
  const loop = opts.loop !== false;
  const fade = opts.fade ?? .28;
  next.reset();
  next.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, loop ? Infinity : 1);
  next.clampWhenFinished = !!opts.clamp;
  next.timeScale = opts.timeScale ?? 1;
  next.enabled = true;
  next.setEffectiveWeight(1);
  next.play();
  if (prev && prev !== next) {
    prev.fadeOut(fade);
    next.fadeIn(fade);
  }
  a.currentClip = name;
  a.currentAction = next;
}

function createResident(spec, asset) {
  if (asset.kind === 'cutout') return createCutoutResident(spec, asset.texture);
  const group = new THREE.Group();
  const shadow = new THREE.Mesh(
    new THREE.PlaneGeometry(spec.h * .92, spec.h * .46),
    new THREE.MeshBasicMaterial({ map: residentShadowTex, transparent: true, opacity: .72, depthWrite: false, fog: false })
  );
  shadow.rotation.x = -Math.PI / 2; shadow.position.y = .03; shadow.renderOrder = 2;
  group.add(shadow);
  const holder = new THREE.Group();
  asset.root.scale.setScalar(spec.h / asset.nativeHeight);
  asset.root.position.y = .02;
  holder.add(asset.root);
  group.add(holder);
  scene.add(group);
  const fireHeading = Math.atan2(FIRE_SITE.x - spec.x, FIRE_SITE.z - spec.z);
  let mixer = null, actions = null;
  if (asset.clips && asset.clips.length) {
    mixer = new THREE.AnimationMixer(asset.root);
    actions = {};
    for (const clip of asset.clips) actions[clip.name] = mixer.clipAction(clip);
  }
  const actor = {
    ...spec, group, holder, shadow, model: asset.root, pickMeshes: asset.pickMeshes,
    mixer, actions, currentClip: null, currentAction: null, gesture: null, gestureTimer: 3 + Math.random() * 6,
    x: spec.x, z: spec.z, facing: 1, heading: fireHeading,
    planIndex: 0, state: 'act', action: null, beatElapsed: 0, beatDuration: 1,
    tx: spec.x, tz: spec.z, speed: .68,
    reaction: null, ackCooldown: 0, emitTimer: 0, listening: false, admiring: false,
    hovered: false, hoverMix: 0, phase: spec.phase || 0,
  };
  group.position.set(actor.x, terrainHeight(actor.x, actor.z), actor.z);
  group.rotation.y = actor.heading;
  residentBeginBeat(actor);
  hillResidents.push(actor);
  return actor;
}

// Residents are kept to ground-level routes. At startup each walk is checked
// against terrain grade and every solid collider with a 0.78 m body clearance;
// an excursion that cannot clear everything is simply left out of the day.
function residentSpotClear(x, z, radius = .78) {
  const y = terrainHeight(x, z);
  for (const c of colliders) {
    if (y + 2.65 <= c.yMin || y + .05 >= c.yMax) continue;
    if (c.type === 'circle') {
      if (Math.hypot(x - c.x, z - c.z) < c.r + radius) return false;
    } else {
      const cs = Math.cos(c.rot), sn = Math.sin(c.rot);
      const dx = x - c.x, dz = z - c.z;
      const lx = cs * dx - sn * dz, lz = sn * dx + cs * dz;
      const qx = Math.max(-c.hx, Math.min(c.hx, lx));
      const qz = Math.max(-c.hz, Math.min(c.hz, lz));
      if (Math.hypot(lx - qx, lz - qz) < radius) return false;
    }
  }
  return true;
}

function residentRouteClear(points, radius = .78) {
  for (let i = 0; i < points.length - 1; i++) {
    const a = points[i], b = points[i + 1];
    const dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
    if (len < .02) continue;
    const steps = Math.max(1, Math.ceil(len / .3));
    let prevY = terrainHeight(a[0], a[1]);
    for (let k = 0; k <= steps; k++) {
      const t = k / steps, x = a[0] + dx * t, z = a[1] + dz * t;
      const y = terrainHeight(x, z);
      if (k > 0 && Math.abs(y - prevY) / (len / steps) > .22) return false;
      if (!residentSpotClear(x, z, radius)) return false;
      prevY = y;
    }
  }
  return true;
}

function residentExcursionClear(home, outer) {
  return residentRouteClear([home, ...outer, ...outer.slice(0, -1).reverse(), home]);
}

async function buildResidents() {
  const params = new URLSearchParams(location.search);
  if (params.get('residents') === '0' || params.get('duo') === '0') return;
  const gltfLoader = new GLTFLoader();
  let jayAsset, sunAsset;
  try {
    const [jayGltf, sunGltf] = await Promise.all([
      gltfLoader.loadAsync('assets/characters/jay_marshall_v6.glb'),
      gltfLoader.loadAsync('assets/characters/sunghoon_gumball_v47.glb'),
    ]);
    jayAsset = prepareResidentModel(jayGltf.scene, 'jay', jayGltf.animations || []);
    sunAsset = prepareResidentModel(sunGltf.scene, 'sunghoon', sunGltf.animations || []);
  } catch (e) {
    console.warn('Fireside resident 3D models unavailable, falling back to cutouts', e);
    const texLoader = new THREE.TextureLoader();
    try {
      const [jayTex, sunTex] = await Promise.all([
        texLoader.loadAsync('assets/characters/jay.webp'),
        texLoader.loadAsync('assets/characters/sunghoon.webp'),
      ]);
      jayAsset = { kind: 'cutout', texture: jayTex };
      sunAsset = { kind: 'cutout', texture: sunTex };
    } catch (e2) {
      console.warn('Fireside residents unavailable', e2);
      return;
    }
  }
  // Real, unhurried days: music, resting, warming up, practising, taking in the
  // view, and now-and-then a wander out to the edge of the terrace and back.
  // Sunghoon keeps to the right-hand side of the fire, clear of the large logs.
  const jayHome = [-19.3, -28.8];
  const sunHome = [-9.2, -23.2];
  const jayOuter = [[-17.3, -33.2], [-15.3, -34.8], [-13.4, -35.0]];
  const sunOuter = [[-7.0, -25.0], [-5.2, -28.0], [-3.0, -31.0], [-1.5, -33.0]];
  const jayHomeOk = residentRouteClear([jayHome, [-20.2, -30.0], [-18.55, -30.75], [-16.8, -31.15], [-17.75, -29.65], jayHome], .72);
  const sunHomeOk = residentRouteClear([sunHome, [-8.6, -21.7], [-9.6, -22.3], [-8.4, -24.4], sunHome], .72);
  const jayPlan = jayHomeOk ? [
    { do: 'act', action: 'music', dur: 11 },
    { do: 'walk', to: [-20.2, -30.0], speed: .62 },
    { do: 'act', action: 'rest', dur: 8 },
    { do: 'walk', to: [-18.55, -30.75], speed: .68 },
    { do: 'walk', to: [-16.8, -31.15], speed: .7 },
    { do: 'act', action: 'warm', dur: 9 },
    { do: 'walk', to: [-17.75, -29.65], speed: .65 },
    { do: 'act', action: 'music', dur: 10 },
    { do: 'walk', to: jayHome, speed: .65 },
    { do: 'act', action: 'rest', dur: 5 },
  ] : [
    { do: 'act', action: 'music', dur: 11 }, { do: 'act', action: 'rest', dur: 9 }, { do: 'act', action: 'warm', dur: 9 },
  ];
  if (jayHomeOk && residentExcursionClear(jayHome, jayOuter)) {
    jayPlan.push(
      { do: 'walk', to: jayOuter[0], speed: .8 },
      { do: 'walk', to: jayOuter[1], speed: .8 },
      { do: 'walk', to: jayOuter[2], speed: .77 },
      { do: 'act', action: 'view', dur: 8 },
      { do: 'walk', to: jayOuter[1], speed: .77 },
      { do: 'walk', to: jayOuter[0], speed: .8 },
      { do: 'walk', to: jayHome, speed: .8 },
      { do: 'act', action: 'rest', dur: 4 },
    );
  }
  const sunPlan = sunHomeOk ? [
    { do: 'act', action: 'staff', dur: 9 },
    { do: 'walk', to: [-8.6, -21.7], speed: .68 },
    { do: 'act', action: 'rest', dur: 7 },
    { do: 'walk', to: [-9.6, -22.3], speed: .68 },
    { do: 'act', action: 'look', dur: 10 },
    { do: 'walk', to: [-8.4, -24.4], speed: .65 },
    { do: 'act', action: 'rest', dur: 6 },
    { do: 'walk', to: sunHome, speed: .65 },
    { do: 'act', action: 'staff', dur: 7 },
  ] : [
    { do: 'act', action: 'staff', dur: 9 }, { do: 'act', action: 'rest', dur: 8 }, { do: 'act', action: 'look', dur: 9 },
  ];
  if (sunHomeOk && residentExcursionClear(sunHome, sunOuter)) {
    sunPlan.push(
      { do: 'walk', to: sunOuter[0], speed: .77 },
      { do: 'walk', to: sunOuter[1], speed: .77 },
      { do: 'walk', to: sunOuter[2], speed: .74 },
      { do: 'walk', to: sunOuter[3], speed: .74 },
      { do: 'act', action: 'view', dur: 8 },
      { do: 'walk', to: sunOuter[2], speed: .74 },
      { do: 'walk', to: sunOuter[1], speed: .74 },
      { do: 'walk', to: sunOuter[0], speed: .77 },
      { do: 'walk', to: sunHome, speed: .77 },
      { do: 'act', action: 'look', dur: 5 },
    );
  }
  createResident({
    id: 'jay', h: 2.82, x: jayHome[0], z: jayHome[1], phase: .4, plan: jayPlan,
  }, jayAsset);
  createResident({
    id: 'sunghoon', h: 2.68, x: sunHome[0], z: sunHome[1], phase: 2.1, plan: sunPlan,
  }, sunAsset);
}

function residentBeginBeat(a) {
  const beat = a.plan[a.planIndex % a.plan.length];
  a.reaction = null;
  if (beat.do === 'walk') {
    a.state = 'walk'; a.action = null;
    a.tx = beat.to[0]; a.tz = beat.to[1]; a.speed = beat.speed || .42;
    return;
  }
  a.state = 'act'; a.action = beat.action;
  a.beatElapsed = 0; a.beatDuration = beat.dur || 6;
  a.emitTimer = beat.action === 'music' ? .9 : beat.action === 'staff' ? 1.15 : 99;
}

function residentNextBeat(a) {
  a.planIndex = (a.planIndex + 1) % a.plan.length;
  residentBeginBeat(a);
}

function spawnResidentParticles(kind, actor, count = 1, energy = 1) {
  for (let i = 0; i < count; i++) {
    const mat = new THREE.SpriteMaterial({
      map: residentParticleTexture(kind), transparent: true, depthTest: false, depthWrite: false,
      fog: false, toneMapped: false, opacity: 1,
    });
    const s = new THREE.Sprite(mat);
    const gy = terrainHeight(actor.x, actor.z);
    s.position.set(
      actor.x + (Math.random() - .5) * .7,
      gy + 1.7 + Math.random() * .65,
      actor.z + (Math.random() - .5) * .3
    );
    const sc = .18 + Math.random() * .15;
    s.scale.set(sc, sc, 1); s.renderOrder = 35;
    scene.add(s);
    residentParticles.push({
      sprite: s, age: 0, life: 1.6 + Math.random() * .9,
      vx: (Math.random() - .5) * .65 * energy,
      vy: (.55 + Math.random() * .55) * energy,
      vz: (Math.random() - .5) * .3 * energy,
      spin: (Math.random() - .5) * 1.5,
    });
  }
}

function reactToResident(actor, greeting = false) {
  if (!actor) return;
  const jay = actor.id === 'jay';
  actor.reaction = {
    type: jay ? 'riff' : 'twirl',
    elapsed: 0,
    duration: greeting ? 2.05 : (jay ? 4.4 : 2.05),
    emitTimer: .08,
    greeting,
  };
  actor.emitTimer = .08;
  spawnResidentParticles(jay ? 'note' : 'star', actor, 2, greeting ? .7 : 1);
}

function residentEmit(actor, action, reaction, dt) {
  const kind = action === 'music' || action === 'riff' ? 'note'
    : action === 'staff' || action === 'twirl' ? 'star' : null;
  if (!kind) return;
  actor.emitTimer -= dt;
  if (actor.emitTimer > 0) return;
  spawnResidentParticles(kind, actor, reaction ? 1 : 1, reaction ? 1 : .72);
  if (reaction) actor.emitTimer = kind === 'note' ? .62 : .46;
  else actor.emitTimer = action === 'music' ? 1.55 : 1.95;
}

function updateResidentParticles(dt) {
  for (let i = residentParticles.length - 1; i >= 0; i--) {
    const p = residentParticles[i];
    p.age += dt;
    const k = p.age / p.life;
    if (k >= 1) {
      scene.remove(p.sprite); p.sprite.material.dispose();
      residentParticles.splice(i, 1); continue;
    }
    p.vy -= .2 * dt;
    p.sprite.position.x += p.vx * dt;
    p.sprite.position.y += p.vy * dt;
    p.sprite.position.z += p.vz * dt;
    p.sprite.material.rotation += p.spin * dt;
    p.sprite.material.opacity = Math.min(1, (1 - k) * 2.2);
    const pop = .8 + .2 * Math.sin(Math.min(1, k * 7) * Math.PI * .5);
    p.sprite.scale.setScalar((.17 + .1 * Math.sin(p.life * 2.3) ** 2) * pop);
  }
}

function updateResidents(dt, t) {
  if (!hillResidents.length) return;
  const fwd = new THREE.Vector3();
  camera.getWorldDirection(fwd);
  const rx = -fwd.z, rz = fwd.x;
  const jay = hillResidents.find((a) => a.id === 'jay');
  const sun = hillResidents.find((a) => a.id === 'sunghoon');
  const apart = jay && sun ? Math.hypot(jay.x - sun.x, jay.z - sun.z) : 99;
  const jayMakingMusic = !!(jay && (jay.action === 'music' || jay.reaction?.type === 'riff'));
  const sunFlourishing = !!(sun && (sun.action === 'staff' || sun.reaction?.type === 'twirl'));
  if (jay) jay.admiring = apart < 9.5 && sunFlourishing && !jay.reaction && jay.state === 'act';
  if (sun) sun.listening = apart < 9.5 && jayMakingMusic && !sun.reaction && sun.state === 'act';

  for (const a of hillResidents) {
    a.ackCooldown = Math.max(0, a.ackCooldown - dt);
    // A visitor walking right up to a resident gets a quiet, in-world hello.
    if (walk.on && !a.reaction && a.ackCooldown <= 0
        && Math.hypot(walk.pos.x - a.x, walk.pos.z - a.z) < 4.6) {
      reactToResident(a, true);
      a.ackCooldown = 24;
    }

    let action = null, react = null, moved = false, mx = 0, mz = 0;
    if (a.reaction) {
      react = a.reaction;
      react.elapsed += dt;
      action = react.type;
      residentEmit(a, action, true, dt);
      if (react.elapsed >= react.duration) a.reaction = null;
    } else if (a.state === 'act') {
      action = a.action;
      a.beatElapsed += dt;
      residentEmit(a, action, false, dt);
      if (a.beatElapsed >= a.beatDuration) {
        residentNextBeat(a);
        if (a.state === 'act') action = a.action; else action = null;
      }
    }
    if (!a.reaction && a.state === 'walk') {
      action = null;
      const dx = a.tx - a.x, dz = a.tz - a.z, d = Math.hypot(dx, dz);
      if (d < .065) {
        residentNextBeat(a);
        if (a.state === 'act') action = a.action;
      } else {
        const step = Math.min(d, a.speed * dt);
        mx = dx / d * step; mz = dz / d * step;
        a.x += mx; a.z += mz; moved = true;
        const screenMove = mx * rx + mz * rz;
        if (screenMove < -.0005) a.facing = -1;
        else if (screenMove > .0005) a.facing = 1;
      }
    }

    const gy = terrainHeight(a.x, a.z);
    a.group.position.set(a.x, gy, a.z);
    let bounce = .014 + Math.sin(t * 1.35 + a.phase) * .009;
    let sx = 1, sy = 1, rot = 0, spinX = 1;

    if (react) {
      const u = Math.min(1, react.elapsed / react.duration);
      const fade = 1 - u * .28;
      if (action === 'riff') {
        const beat = Math.abs(Math.sin(react.elapsed * Math.PI * 4));
        bounce = beat * (react.greeting ? .13 : .22) * fade;
        rot = Math.sin(react.elapsed * Math.PI * 8) * .035;
        sy = 1 - beat * .032;
      } else {
        const wave = Math.abs(Math.sin(react.elapsed * Math.PI * 2.4));
        bounce = wave * (react.greeting ? .08 : .14) * fade;
        const turn = Math.cos(react.elapsed * Math.PI * 3.2);
        spinX = .28 + .72 * (.5 + .5 * turn);
        sx = .86 + .14 * Math.abs(turn);
        rot = Math.sin(react.elapsed * Math.PI * 3.2) * .025;
      }
    } else if (action === 'music') {
      bounce = Math.abs(Math.sin(t * 2.7 + a.phase)) * .035;
      rot = Math.sin(t * 1.8 + a.phase) * .022;
      sx = 1 + Math.sin(t * 5.4 + a.phase) * .012;
      sy = 1 - Math.abs(Math.sin(t * 2.7 + a.phase)) * .012;
    } else if (action === 'staff') {
      const e = a.beatElapsed;
      bounce = Math.abs(Math.sin(e * 1.7)) * .045;
      const turn = Math.cos(e * 1.9);
      spinX = .4 + .6 * (.5 + .5 * turn);
      rot = Math.sin(e * 1.55) * .03;
    } else if (action === 'look') {
      rot = Math.sin(t * .65 + a.phase) * .013;
      bounce = .012 + Math.sin(t * 1.1 + a.phase) * .008;
    } else if (action === 'view') {
      rot = Math.sin(t * .48 + a.phase) * .02;
      bounce = .012 + Math.sin(t * .9 + a.phase) * .007;
    } else if (action === 'warm') {
      rot = Math.sin(t * .85 + a.phase) * .016;
      bounce = .015 + Math.sin(t * 1.5 + a.phase) * .01;
    } else if (action === 'rest') {
      sy = 1 + Math.sin(t * 1.25 + a.phase) * .007;
    } else if (moved) {
      bounce = Math.abs(Math.sin(t * 5.4 + a.phase)) * .06;
      sy = 1 + Math.sin(t * 10.8 + a.phase) * .012;
    }

    // Company: Sunghoon gently keeps time when Jay plays; Jay can't help but
    // tap along when Sunghoon practises with the staff. Walks are never canned.
    if (!react && action && a.listening) {
      bounce += Math.abs(Math.sin(t * 3.25 + a.phase)) * .034;
      rot += Math.sin(t * 3.25 + a.phase) * .022;
    }
    if (!react && action && a.admiring) {
      bounce += Math.abs(Math.sin(t * 2.35 + a.phase)) * .022;
      rot += Math.sin(t * 2.35 + a.phase) * .012;
    }

    if (a.holder) {
      // Real 3D resident: face the campfire while acting (or the walker when
      // greeting, or the other resident when listening/admiring) and face the
      // direction of travel while walking.
      const other = a.id === 'jay' ? sun : jay;
      let targetHeading = a.heading;
      if (react && react.greeting && walk.on) {
        targetHeading = Math.atan2(walk.pos.x - a.x, walk.pos.z - a.z);
      } else if (moved) {
        targetHeading = Math.atan2(mx, mz);
      } else if ((a.listening || a.admiring) && other) {
        targetHeading = Math.atan2(other.x - a.x, other.z - a.z);
      } else {
        targetHeading = Math.atan2(FIRE_SITE.x - a.x, FIRE_SITE.z - a.z);
      }
      let dh = targetHeading - a.heading;
      dh = Math.atan2(Math.sin(dh), Math.cos(dh));
      a.heading += dh * Math.min(1, dt * 5);
      a.group.rotation.y = a.heading;
      a.hoverMix += ((residentState.hover === a.id ? 1 : 0) - a.hoverMix) * Math.min(1, dt * 8);
      const hov = 1 + a.hoverMix * .025;
      if (a.mixer) {
        // Rigged resident: the GLB clips drive the whole body.
        a.holder.position.y = 0;
        a.holder.rotation.z = 0;
        a.holder.scale.setScalar(hov);
        let desired = null, loop = true, clamp = false, ts = 1;
        if (react) {
          if (react.greeting) { desired = 'Wave'; loop = false; clamp = true; }
          else if (action === 'riff') { desired = 'Guitar'; loop = true; }
          else { desired = 'Twirl'; loop = false; clamp = true; }
        } else if (a.state === 'walk') {
          desired = 'Walk'; loop = true; ts = Math.max(.55, Math.min(1.3, a.speed / .95));
        } else if (a.state === 'act') {
          desired = (RESIDENT_CLIPS[a.id] && RESIDENT_CLIPS[a.id][a.action]) || 'Idle';
          // Ambient little gestures while resting / warming / looking / listening
          const calm = a.action === 'rest' || a.action === 'look' || a.action === 'warm' || a.action === 'view' || a.listening || a.admiring;
          if (calm && a.actions) {
            if (a.gesture) {
              a.gesture.elapsed += dt;
              if (a.gesture.elapsed >= a.gesture.dur) { a.gesture = null; a.gestureTimer = 4 + Math.random() * 6; }
              else { desired = a.gesture.name; loop = false; clamp = true; }
            } else {
              a.gestureTimer -= dt;
              if (a.gestureTimer <= 0) {
                const pool = a.listening || a.admiring ? ['Nod', 'Laugh', 'Nod'] : RESIDENT_GESTURES[a.id];
                const pick = pool[Math.floor(Math.random() * pool.length)];
                const clip = a.actions[pick] && a.actions[pick].getClip();
                if (clip) {
                  a.gesture = { name: pick, elapsed: 0, dur: clip.duration };
                  desired = pick; loop = false; clamp = true;
                } else a.gestureTimer = 5;
              }
            }
          }
        }
        if (desired) playResidentClip(a, desired, { loop, clamp, timeScale: ts });
        a.mixer.update(dt);
      } else {
        a.holder.position.y = bounce;
        a.holder.rotation.z = rot;
        a.holder.scale.set(sx * hov, sy * hov, hov);
      }
    } else {
      a.sprite.position.y = .045 + bounce;
      a.sprite.scale.set(a.baseW * sx * a.facing * spinX, a.baseH * sy, 1);
      a.sprite.material.rotation = rot;
      const wantColor = residentState.hover === a.id ? 0xffffff : 0xfff5eb;
      a.sprite.material.color.lerp(new THREE.Color(wantColor), Math.min(1, dt * 8));
    }
  }
  updateResidentParticles(dt);
}

await buildResidents();

// Clicking a resident is a wordless, in-world interaction: a riff or a little
// flourish. No overlays, no cursor hijacking while orbiting or walking away.
const residentRay = new THREE.Raycaster();
const residentNdc = new THREE.Vector2();
let residentPointerDown = null;
function residentPickAt(e) {
  if (!hillResidents.length) return null;
  residentNdc.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  residentRay.setFromCamera(residentNdc, camera);
  const targets = [];
  for (const a of hillResidents) {
    if (a.holder) targets.push(...a.pickMeshes);
    else if (a.sprite) targets.push(a.sprite);
  }
  const hits = residentRay.intersectObjects(targets, false);
  if (!hits.length) return null;
  const id = hits[0].object.userData.residentId;
  if (id) return hillResidents.find((a) => a.id === id) || null;
  return hillResidents.find((a) => a.sprite === hits[0].object) || null;
}
renderer.domElement.addEventListener('pointerdown', (e) => {
  residentPointerDown = e.button === 0 ? { x: e.clientX, y: e.clientY } : null;
});
renderer.domElement.addEventListener('pointermove', (e) => {
  if (walk.on || photoMode || e.buttons) {
    residentState.hover = null; renderer.domElement.style.cursor = ''; return;
  }
  const hit = residentPickAt(e);
  residentState.hover = hit ? hit.id : null;
  renderer.domElement.style.cursor = hit ? 'pointer' : '';
});
renderer.domElement.addEventListener('pointerleave', () => {
  residentState.hover = null; renderer.domElement.style.cursor = '';
});
renderer.domElement.addEventListener('pointerup', (e) => {
  const down = residentPointerDown; residentPointerDown = null;
  if (!down || walk.on || photoMode || e.button !== 0) return;
  if (Math.hypot(e.clientX - down.x, e.clientY - down.y) > 7) return;
  const hit = residentPickAt(e);
  if (hit) reactToResident(hit);
});

// ---------------------------------------------------------------------------
// Walk mode: pointer-lock first person with gravity, jumping, collisions and
// walkable treehouse stair/deck/bridge/lookout surfaces
// ---------------------------------------------------------------------------
const walk = {
  on: false,
  pos: new THREE.Vector3(0, 0, 46),
  vel: new THREE.Vector3(),
  yaw: 0,
  pitch: -0.05,
  vy: 0,
  onGround: true,
  speed: 6.2,
  jumpBuffer: 0,
  lastDt: 0,
  baseFov: 48,
  sens: 0.0022,
  bob: 0,
  zoneName: '',
  enter: null,
  exit: null,
};
const GRAVITY = 22;
const JUMP_SPEED = 8.4;

function setupWalk() {
  const canvas = renderer.domElement;
  // First-person entry points for each orbit view. Dropping the walker at the
  // aerial camera's nadir used to strand visitors in the low meadow beneath
  // the hill postcard; each preset now steps onto its own path or threshold.
  const WALK_STARTS = {
    hill: { x: 34, z: 60, yaw: Math.atan2(34, 60), pitch: -0.02 },
    world: { x: 34, z: 60, yaw: Math.atan2(34, 60), pitch: -0.02 },
    candy: { x: 367, z: -325, yaw: -Math.PI / 2, pitch: -0.04 },
    market: { x: 367, z: -325, yaw: -Math.PI / 2, pitch: -0.04 },
    ice: { x: -368, z: 190, yaw: Math.PI / 2, pitch: -0.03 },
    lake: { x: -383, z: 130, yaw: -Math.PI / 2, pitch: -0.06 },
    fireside: { x: -29, z: -20, yaw: Math.atan2(-13, 6), pitch: -0.08 },
  };
  const requestLook = () => {
    try {
      const p = canvas.requestPointerLock?.();
      if (p && typeof p.catch === 'function') p.catch(() => {});
    } catch {}
  };
  const startWalk = () => {
    camera.fov = walk.baseFov;
    camera.updateProjectionMatrix();
    const start = WALK_STARTS[currentPlace] || WALK_STARTS.hill;
    const gx = start.x, gz = start.z;
    let gy = terrainHeight(gx, gz);
    const th = treehouseSurfaceAt(gx, gz, gy + 0.6);
    if (th !== null && th > gy) gy = th;
    walk.pos.set(gx, gy, gz);
    walk.vel.set(0, 0, 0);
    walk.vy = 0;
    walk.onGround = true;
    walk.jumpBuffer = 0;
    walk.bob = 0;
    walk.yaw = start.yaw;
    walk.pitch = start.pitch;
    resolveHorizontal(walk.pos, walk.pos.y);
    walk.pos.y = walkGroundAt(walk.pos.x, walk.pos.z, walk.pos.y + 0.6);
    requestLook();
  };
  const stopWalk = () => {
    if (document.pointerLockElement) document.exitPointerLock();
    walk.vel.set(0, 0, 0);
    walk.vy = 0;
    walk.bob = 0;
    camera.fov = walk.baseFov;
    camera.updateProjectionMatrix();
    camera.position.set(walk.pos.x, walk.pos.y + PLAYER_EYE, walk.pos.z);
    const d = new THREE.Vector3(
      -Math.sin(walk.yaw) * Math.cos(walk.pitch),
      Math.sin(walk.pitch),
      -Math.cos(walk.yaw) * Math.cos(walk.pitch)
    );
    controls.target.copy(camera.position).addScaledVector(d, 28);
    controls.update();
  };
  const enterWalk = (quiet = false) => {
    if (walk.on) return;
    if (tour.active) stopTour(true);
    if (photoMode) setPhoto(false);
    flying = null;
    walk.on = true;
    controls.enabled = false;
    startWalk();
    syncModeUI();
    updateHud();
    walk.zoneName = walkLocationName(walk.pos.x, walk.pos.z);
    setLocation(walk.zoneName, true);
    setHeading(walk.zoneName, 'On foot - W A S D to walk, Shift to run, V to orbit');
    if (!quiet) showToast('Walk mode · click the world to look around · V returns to orbit');
  };
  const exitWalk = (quiet = false) => {
    if (!walk.on) return;
    walk.on = false;
    controls.enabled = true;
    stopWalk();
    syncModeUI();
    updateHud();
    const meta = PLACE_META[currentPlace];
    if (meta) setLocation(meta.label, true); else setLocation('Exploring', true);
    if (meta) setHeading(meta.heading, meta.hud); else setHeading('The Hill Above', 'A small walkable world at golden hour');
    if (!quiet) showToast('Orbit view · drag to look around');
  };
  walk.enter = enterWalk;
  walk.exit = exitWalk;
  walk.toggle = () => { if (walk.on) exitWalk(); else enterWalk(); };

  addEventListener('keydown', (e) => {
    const k = e.key.toLowerCase();
    if ((k === 'v' || k === 'f') && !e.repeat) {
      if (walk.on) exitWalk(); else enterWalk();
    }
    if (k === 'escape' && walk.on) {
      exitWalk();
    }
    if (k === 'r' && walk.on) {
      resetWalkToHill();
    }
    if (k === ' ' && walk.on && !e.repeat) {
      walk.jumpBuffer = 0.15;
      e.preventDefault();
    }
    if (walk.on && (k === '[' || k === ']')) {
      walk.sens = Math.max(0.0008, Math.min(0.006, walk.sens + (k === ']' ? 0.00035 : -0.00035)));
      showToast(`Mouse sensitivity ${Math.round(walk.sens / 0.0022 * 100)}%`);
    }
  });

  canvas.addEventListener('click', () => {
    if (walk.on) requestLook();
  });

  document.addEventListener('pointerlockchange', () => {
    if (!document.pointerLockElement && walk.on) {
      // Keep walk mode active; a fresh click recaptures the mouse.
      updateHud();
    }
  });

  addEventListener('mousemove', (e) => {
    if (!walk.on || document.pointerLockElement !== canvas) return;
    walk.yaw -= e.movementX * walk.sens;
    walk.pitch = Math.max(-1.2, Math.min(1.2, walk.pitch - e.movementY * walk.sens * 0.9));
  });
}

function resetWalkToHill() {
  walk.pos.set(34, terrainHeight(34, 60), 60);
  walk.vel.set(0, 0, 0);
  walk.vy = 0;
  walk.onGround = true;
  walk.yaw = Math.atan2(34, 60);
  walk.pitch = -0.02;
  walk.jumpBuffer = 0;
  walk.bob = 0;
  updateHud();
  setLocation('The Hill', true);
  setHeading('The Hill Above', PLACE_META.hill.hud);
  showToast('Back on the hill path');
}

function walkLocationName(x, z) {
  if (Math.hypot(x - FIRE_SITE.x, z - FIRE_SITE.z) < 15) return 'The Fireside';
  const zd = zoneAt(x, z);
  if (zd === 'candy') return 'Candy Kingdom';
  if (zd === 'ice') return 'Ice Kingdom';
  if (Math.hypot(x, z) < 44) return 'The Hill';
  return 'Grass Lands meadow';
}

function updateWalk(dt) {
  walk.lastDt = dt;
  // Arrow keys offer keyboard-only looking alongside pointer lock.
  const lookSpeed = 1.55;
  if (keys.has('arrowleft')) walk.yaw += lookSpeed * dt;
  if (keys.has('arrowright')) walk.yaw -= lookSpeed * dt;
  if (keys.has('arrowup')) walk.pitch = Math.min(1.2, walk.pitch + lookSpeed * 0.72 * dt);
  if (keys.has('arrowdown')) walk.pitch = Math.max(-1.2, walk.pitch - lookSpeed * 0.72 * dt);

  const fwd = new THREE.Vector3(-Math.sin(walk.yaw), 0, -Math.cos(walk.yaw));
  const right = new THREE.Vector3(-fwd.z, 0, fwd.x);
  const wish = new THREE.Vector3();
  if (keys.has('w')) wish.add(fwd);
  if (keys.has('s')) wish.sub(fwd);
  if (keys.has('d')) wish.add(right);
  if (keys.has('a')) wish.sub(right);
  const running = keys.has('shift');
  if (wish.lengthSq() > 0) wish.normalize().multiplyScalar(walk.speed * (running ? 2.1 : 1));
  // Accelerate toward the wish velocity; in the air there is little steering,
  // so a running jump keeps its forward momentum instead of stopping dead.
  const resp = walk.onGround ? 16 : 3.8;
  const k = 1 - Math.exp(-resp * dt);
  walk.vel.x += (wish.x - walk.vel.x) * k;
  walk.vel.z += (wish.z - walk.vel.z) * k;
  if (walk.onGround && wish.lengthSq() === 0 && Math.hypot(walk.vel.x, walk.vel.z) < 0.02) {
    walk.vel.x = 0;
    walk.vel.z = 0;
  }

  // Horizontal move, then solid/ring resolution. Re-derive velocity from the
  // corrected displacement, which naturally slides along walls and lets us
  // keep moving along the unblocked axis.
  const oldX = walk.pos.x, oldZ = walk.pos.z;
  let nx = oldX + walk.vel.x * dt;
  let nz = oldZ + walk.vel.z * dt;
  if (walk.onGround) {
    // never let a walker ghost up a near-vertical terrain wall
    const ahead = terrainHeight(nx, nz);
    if (ahead - walk.pos.y > 0.65 && ahead > terrainHeight(oldX, oldZ) + 0.1) {
      nx = oldX;
      nz = oldZ;
    }
  }
  walk.pos.x = nx;
  walk.pos.z = nz;
  resolveHorizontal(walk.pos, walk.pos.y);
  if (dt > 0) {
    walk.vel.x = (walk.pos.x - oldX) / dt;
    walk.vel.z = (walk.pos.z - oldZ) / dt;
  }

  // Buffered, edge-triggered jump (holding Space no longer auto-bunny-hops).
  walk.jumpBuffer = Math.max(0, walk.jumpBuffer - dt);
  if (walk.jumpBuffer > 0 && walk.onGround) {
    walk.vy = JUMP_SPEED;
    walk.onGround = false;
    walk.pos.y += 0.035;
    walk.jumpBuffer = 0;
  }

  // Gravity + ground/platform follow.
  walk.vy -= GRAVITY * dt;
  walk.pos.y += walk.vy * dt;
  const ground = walkGroundAt(walk.pos.x, walk.pos.z, walk.pos.y + 0.58);
  if (walk.vy <= 0 && (walk.pos.y <= ground || (walk.onGround && walk.pos.y - ground <= 0.58))) {
    walk.pos.y = ground;
    walk.vy = 0;
    walk.onGround = true;
  } else {
    walk.onGround = false;
  }

  // Subtle head bob and a small sprint FOV kick make movement feel grounded
  // without touching the physical walk state used by the traversal audit.
  const moving = Math.hypot(walk.vel.x, walk.vel.z);
  let bob = 0;
  if (walk.onGround && moving > 0.45) {
    walk.bob += dt * moving * (running ? 0.9 : 1.05);
    bob = Math.sin(walk.bob * 2.1) * 0.042 + Math.abs(Math.sin(walk.bob)) * 0.025;
  }
  const targetFov = walk.baseFov + (running && moving > 4.5 ? 6.5 : 0);
  camera.fov += (targetFov - camera.fov) * (1 - Math.exp(-6 * dt));
  camera.updateProjectionMatrix();
  camera.position.set(walk.pos.x, walk.pos.y + PLAYER_EYE + bob, walk.pos.z);
  const dir = new THREE.Vector3(
    -Math.sin(walk.yaw) * Math.cos(walk.pitch),
    Math.sin(walk.pitch),
    -Math.cos(walk.yaw) * Math.cos(walk.pitch)
  );
  camera.lookAt(camera.position.clone().add(dir));

  const zoneName = walkLocationName(walk.pos.x, walk.pos.z);
  if (zoneName !== walk.zoneName) {
    walk.zoneName = zoneName;
    setLocation(zoneName, false, 'Entering ');
    setHeading(zoneName, 'On foot - W A S D to walk, Shift to run, V to orbit');
  }
}

// ---------------------------------------------------------------------------
// UI, destinations, guided tour, photo mode and help
// ---------------------------------------------------------------------------
const ui = {
  location: document.getElementById('location-name'),
  mode: document.getElementById('mode-name'),
  brandTitle: document.querySelector('#brand .title'),
  hudName: document.querySelector('#hud .name'),
  toolbar: document.getElementById('toolbar'),
  btnWalk: document.querySelector('#toolbar [data-action="walk"]'),
  btnTour: document.querySelector('#toolbar [data-action="tour"]'),
  btnPhoto: document.querySelector('#toolbar [data-action="photo"]'),
  btnHelp: document.querySelector('#toolbar [data-action="help"]'),
  tourbar: document.getElementById('tourbar'),
  tourCount: document.getElementById('tourCount'),
  tourTitle: document.getElementById('tourTitle'),
  tourBlurb: document.getElementById('tourBlurb'),
  tourProgress: document.getElementById('tourProgress'),
  tourDots: document.getElementById('tourDots'),
  tourPlay: document.getElementById('tourPlay'),
  toast: document.getElementById('toast'),
  help: document.getElementById('help'),
  photoExit: document.getElementById('photoExit'),
  compass: document.getElementById('compassDial'),
};
let toastTimer = 0;
function showToast(message, ms = 2400) {
  if (!ui.toast) return;
  ui.toast.textContent = message;
  ui.toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => ui.toast.classList.remove('show'), ms);
}

let currentPlace = 'hill';
let photoMode = false;
let helpOpen = false;

const PLACE_META = {
  world: { label: 'World overview', title: 'The whole world', heading: 'The Whole World', hud: 'Three kingdoms, one golden hour', blurb: 'Three kingdoms and a treehouse hill, held together by one long golden hour.' },
  hill: { label: 'The Hill', title: 'The Hill & treehouse', heading: 'The Hill Above', hud: 'The treehouse, the hamlet and the open meadow', blurb: 'Home: a crooked treehouse above the meadow, ringed by a cottage hamlet and conifer woods.' },
  candy: { label: 'Candy Kingdom', title: 'Candy Kingdom', heading: 'Candy Kingdom', hud: 'Sugarspire, the frosted town and the busy market', blurb: 'Sugarspire palace, striped towers and the frosted town at the heart of the east.' },
  ice: { label: 'Ice Kingdom', title: 'Ice Kingdom', heading: 'Ice Kingdom', hud: 'Rimecourt Palace above the frozen marsh', blurb: 'Rimecourt Palace rises from the snowfield, guarded by crystal spires and a frozen stair.' },
  fireside: { label: 'The Fireside', title: 'The fireside', heading: 'The Fireside', hud: 'The campfire in the evening grass', blurb: 'The campfire, with sparks, fireflies and butterflies in the grass.' },
  lake: { label: 'The Frozen Lake', title: 'The frozen lake', heading: 'The Frozen Lake', hud: 'Open water between shelves of blue ice', blurb: 'Open leads of dark, rippling water between shelves of blue ice and snow-capped floes.' },
  market: { label: 'Candy Main Street', title: 'Candy main street', heading: 'Candy Main Street', hud: 'Bunting, balloons and market stalls below Sugarspire', blurb: 'Market stalls, carriages and bunting beneath the clock tower and Sugarspire palace.' },
};
function setLocation(label, clearZone = false, prefix = '') {
  if (ui.location && ui.location.textContent !== label) ui.location.textContent = label;
  if (!clearZone && prefix) showToast(prefix + label, 1700);
  if (clearZone && walk.on) walk.zoneName = label.replace('Entering ', '');
}
function setHeading(title, hud) {
  if (ui.brandTitle) ui.brandTitle.textContent = title;
  if (ui.hudName) ui.hudName.textContent = hud;
}
function syncModeUI() {
  document.body.classList.toggle('walking', walk.on);
  document.body.classList.toggle('touring', tour.active);
  document.body.classList.toggle('photo-mode', photoMode);
  ui.btnWalk?.setAttribute('aria-pressed', String(walk.on));
  ui.btnTour?.setAttribute('aria-pressed', String(tour.active));
  ui.btnPhoto?.setAttribute('aria-pressed', String(photoMode));
  ui.btnHelp?.setAttribute('aria-pressed', String(helpOpen));
  if (ui.mode) ui.mode.textContent = photoMode ? 'Photo' : walk.on ? 'Walk' : tour.active ? 'Tour' : 'Orbit';
}
function setPhoto(on) {
  photoMode = !!on;
  syncModeUI();
  if (photoMode) {
    if (helpOpen) setHelp(false);
    showToast('Photo mode · press P to bring the interface back', 1800);
  } else {
    showToast('Interface restored');
  }
}
function setHelp(on) {
  helpOpen = !!on;
  ui.help?.classList.toggle('hidden', !helpOpen);
  ui.help?.setAttribute('aria-hidden', String(!helpOpen));
  ui.btnHelp?.setAttribute('aria-pressed', String(helpOpen));
  if (helpOpen) document.getElementById('helpClose')?.focus();
}
function updateHud() {
  const el = document.querySelector('#hud .keys');
  if (!el) return;
  el.innerHTML = walk.on
    ? '<kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> walk · <kbd>Shift</kbd> run · <kbd>Space</kbd> jump · click to capture mouse · <kbd>E</kbd> light / smother fire · <kbd>R</kbd> hill · <kbd>V</kbd> orbit'
    : 'drag to orbit · scroll to zoom · <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> glide · <kbd>V</kbd> walk · <kbd>E</kbd> light / smother fire · <kbd>T</kbd> tour · <kbd>P</kbd> photo · <kbd>H</kbd> help';
}

// ---------------------------------------------------------------------------
// Camera presets
// ---------------------------------------------------------------------------
const candyBase = terrainHeight(WORLD.candy.x, WORLD.candy.z);
const VIEWS = {
  world: {
    pos: new THREE.Vector3(345, 194, 450),
    target: new THREE.Vector3(10, 35, -50),
    fov: 65,
  },
  hill: {
    pos: new THREE.Vector3(54, 38, 70),
    target: new THREE.Vector3(0, 29, 0),
  },
  candy: {
    pos: new THREE.Vector3(WORLD.candy.x + 208, 152, WORLD.candy.z + 226),
    target: new THREE.Vector3(WORLD.candy.x, 58, WORLD.candy.z),
  },
  ice: {
    pos: new THREE.Vector3(WORLD.ice.x + 236, 158, WORLD.ice.z + 232),
    target: new THREE.Vector3(WORLD.ice.x, 54, WORLD.ice.z),
  },
  fireside: {
    pos: new THREE.Vector3(-27.4, terrainHeight(-16, -26) + 4.0, -18.8),
    target: new THREE.Vector3(-15.0, terrainHeight(-16, -26) + 1.65, -25.7),
    fov: 43,
  },
  lake: {
    pos: new THREE.Vector3(WORLD.ice.x + 226, 40, WORLD.ice.z - 62),
    target: new THREE.Vector3(WORLD.ice.x + 158, 24, WORLD.ice.z - 92),
    fov: 48,
  },
  market: {
    pos: new THREE.Vector3(WORLD.candy.x - 101, candyBase + 2.1, WORLD.candy.z + 0.2),
    target: new THREE.Vector3(WORLD.candy.x - 45, candyBase + 3.6, WORLD.candy.z - 0.3),
    fov: 60,
  },
};

let flying = null;
function setActivePlace(name) {
  document.querySelectorAll('#places button').forEach((b) => b.classList.toggle('active', b.dataset.place === name));
}
function goTo(name, instant = false, fromTour = false) {
  let v = VIEWS[name];
  if (!v) return;
  if (name === 'fireside' && innerWidth / innerHeight < .8) {
    const fy = terrainHeight(FIRE_SITE.x, FIRE_SITE.z);
    v = {
      pos: new THREE.Vector3(-37.5, fy + 5.2, -17.5),
      target: new THREE.Vector3(-14.9, fy + 1.6, -25.7),
      fov: 64,
    };
  }
  const meta = PLACE_META[name];
  const fov = v.fov || 48;
  if (instant) {
    flying = null;
    camera.fov = fov;
    camera.updateProjectionMatrix();
    camera.position.copy(v.pos);
    controls.target.copy(v.target);
    controls.update();
  } else {
    const dist = camera.position.distanceTo(v.pos);
    flying = {
      t: 0,
      dur: Math.max(0.85, Math.min(2.1, 0.8 + dist / 950)),
      lift: Math.min(58, dist * 0.055),
      fromFov: camera.fov,
      toFov: fov,
      fromPos: camera.position.clone(),
      fromTarget: controls.target.clone(),
      toPos: v.pos.clone(),
      toTarget: v.target.clone(),
    };
  }
  currentPlace = name;
  setActivePlace(name);
  if (meta) { setLocation(meta.label, true); setHeading(meta.heading, meta.hud); }
  if (!instant && !fromTour) showToast(meta ? `Flying to ${meta.label}` : name);
}
// ---------------------------------------------------------------------------
// Guided cinematic tour
// ---------------------------------------------------------------------------
const TOUR = ['world', 'hill', 'fireside', 'market', 'ice', 'lake'];
const tour = { active: false, playing: true, index: 0, timer: 0, hold: 9.5 };
function buildTourDots() {
  if (!ui.tourDots) return;
  ui.tourDots.innerHTML = TOUR.map((name, i) =>
    `<button type="button" data-tour="${i}" title="${PLACE_META[name].title}" aria-label="Stop ${i + 1}: ${PLACE_META[name].title}"></button>`
  ).join('');
  ui.tourDots.querySelectorAll('button').forEach((b) =>
    b.addEventListener('click', () => { if (tour.active) { tour.playing = true; goTourStop(Number(b.dataset.tour)); } })
  );
}
function updateTourUI() {
  if (!ui.tourbar) return;
  const name = TOUR[tour.index], meta = PLACE_META[name];
  ui.tourCount.textContent = `Tour · ${tour.index + 1} / ${TOUR.length}`;
  ui.tourTitle.textContent = meta.title;
  ui.tourBlurb.textContent = meta.blurb;
  ui.tourPlay.textContent = tour.playing ? '❚❚' : '▶';
  ui.tourPlay.setAttribute('aria-label', tour.playing ? 'Pause tour' : 'Resume tour');
  ui.tourPlay.title = tour.playing ? 'Pause tour' : 'Resume tour';
  ui.tourDots.querySelectorAll('button').forEach((b, i) => b.classList.toggle('on', i === tour.index));
}
function goTourStop(i, instant = false) {
  tour.index = (i + TOUR.length) % TOUR.length;
  tour.timer = 0;
  goTo(TOUR[tour.index], instant, true);
  updateTourUI();
}
function startTour() {
  if (tour.active) return;
  if (walk.on) walk.exit(true);
  if (photoMode) setPhoto(false);
  tour.active = true; tour.playing = true; tour.index = 0; tour.timer = 0;
  ui.tourbar?.classList.remove('hidden');
  goTourStop(0);
  syncModeUI();
  showToast('Guided tour · T to stop, drag to pause');
}
function stopTour(quiet = false) {
  if (!tour.active) return;
  tour.active = false; tour.playing = false;
  ui.tourbar?.classList.add('hidden');
  syncModeUI();
  if (!quiet) showToast('Tour ended · explore freely');
}
function toggleTour() { if (tour.active) stopTour(); else startTour(); }

ui.btnWalk?.addEventListener('click', () => walk.toggle());
ui.btnTour?.addEventListener('click', toggleTour);
ui.btnPhoto?.addEventListener('click', () => setPhoto(!photoMode));
ui.btnHelp?.addEventListener('click', () => setHelp(!helpOpen));
ui.photoExit?.addEventListener('click', () => setPhoto(false));
document.getElementById('helpClose')?.addEventListener('click', () => setHelp(false));
ui.help?.addEventListener('click', (e) => { if (e.target === ui.help) setHelp(false); });
document.getElementById('tourPlay')?.addEventListener('click', () => {
  if (!tour.active) return;
  tour.playing = !tour.playing;
  if (tour.playing && tour.timer >= tour.hold) tour.timer = 0;
  updateTourUI();
});
document.getElementById('tourNext')?.addEventListener('click', () => { if (tour.active) goTourStop(tour.index + 1); });
document.getElementById('tourPrev')?.addEventListener('click', () => { if (tour.active) goTourStop(tour.index - 1); });
document.getElementById('tourClose')?.addEventListener('click', () => stopTour());
buildTourDots();

document.querySelectorAll('#places button').forEach((b) =>
  b.addEventListener('click', () => {
    if (walk.on) walk.exit(true);
    if (tour.active) stopTour(true);
    goTo(b.dataset.place);
  })
);

// Cancel scripted camera motion the moment the visitor takes the controls.
const cancelScriptedCamera = () => {
  if (flying) flying = null;
  if (tour.active && tour.playing) { tour.playing = false; updateTourUI(); }
};
renderer.domElement.addEventListener('pointerdown', cancelScriptedCamera);
renderer.domElement.addEventListener('wheel', cancelScriptedCamera, { passive: true });

const keys = new Set();
addEventListener('keydown', (e) => {
  const k = e.key.toLowerCase();
  keys.add(k);
  if (k === 'e' && !e.repeat) {
    life.fireOn = !life.fireOn;
    if (life.flames) life.flames.visible = life.fireOn;
    if (life.smoke) life.smoke.visible = life.fireOn;
    showToast(life.fireOn ? 'Campfire lit' : 'Campfire out', 1500);
    updateHud();
  }
  const placeKeys = { '1': 'world', '2': 'hill', '3': 'candy', '4': 'ice', '5': 'fireside', '6': 'lake' };
  if (placeKeys[k] && !e.repeat) {
    if (walk.on) walk.exit(true);
    if (tour.active) stopTour(true);
    goTo(placeKeys[k]);
  }
  if (k === 't' && !e.repeat) toggleTour();
  if (k === 'p' && !e.repeat) setPhoto(!photoMode);
  if ((k === 'h' || k === '?') && !e.repeat) setHelp(!helpOpen);
  if (k === 'escape' && !e.repeat) {
    if (helpOpen) { setHelp(false); return; }
    if (photoMode) { setPhoto(false); return; }
    if (tour.active) stopTour();
  }
});
addEventListener('keyup', (e) => keys.delete(e.key.toLowerCase()));
addEventListener('blur', () => keys.clear());

// ---------------------------------------------------------------------------
// Animate
// ---------------------------------------------------------------------------
const clock = new THREE.Clock();
const tmp = new THREE.Vector3();
const camDirTmp = new THREE.Vector3();
const focusTmp = new THREE.Vector3();

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  const t = clock.elapsedTime;

  // Guided tour timing / caption progress.
  if (tour.active) {
    if (tour.playing && !flying) {
      tour.timer += dt;
      if (tour.timer >= tour.hold) goTourStop(tour.index + 1);
    }
    if (ui.tourProgress) ui.tourProgress.style.width = `${Math.min(100, (tour.timer / tour.hold) * 100)}%`;
  }

  if (flying) {
    flying.t = Math.min(1, flying.t + dt / flying.dur);
    const k = smooth(flying.t);
    camera.position.lerpVectors(flying.fromPos, flying.toPos, k);
    camera.position.y += Math.sin(Math.PI * k) * flying.lift;
    controls.target.lerpVectors(flying.fromTarget, flying.toTarget, k);
    camera.fov = flying.fromFov + (flying.toFov - flying.fromFov) * k;
    camera.updateProjectionMatrix();
    if (flying.t >= 1) {
      camera.position.copy(flying.toPos);
      controls.target.copy(flying.toTarget);
      camera.fov = flying.toFov;
      camera.updateProjectionMatrix();
      flying = null;
    }
  }

  if (walk.on) {
    updateWalk(dt);
  } else {
    // Orbit-mode keyboard controls: WASD glides along the ground, arrows orbit
    // around the look-at point, +/- zooms. All are additive with the mouse.
    let mapChanged = false;
    const speed = 240 * dt;
    const fwd = tmp.copy(controls.target).sub(camera.position).setY(0).normalize();
    const right = new THREE.Vector3(-fwd.z, 0, fwd.x);
    const move = new THREE.Vector3();
    if (keys.has('w')) move.add(fwd);
    if (keys.has('s')) move.sub(fwd);
    if (keys.has('d')) move.add(right);
    if (keys.has('a')) move.sub(right);
    if (move.lengthSq() > 0) {
      move.normalize().multiplyScalar(speed * (keys.has('shift') ? 2.2 : 1));
      controls.target.add(move);
      camera.position.add(move);
      mapChanged = true;
    }
    const orbitKeys = keys.has('arrowleft') || keys.has('arrowright') || keys.has('arrowup') || keys.has('arrowdown');
    if (orbitKeys && !flying) {
      const offset = new THREE.Vector3().subVectors(camera.position, controls.target);
      const sph = new THREE.Spherical().setFromVector3(offset);
      if (keys.has('arrowleft')) sph.theta -= dt * 1.25;
      if (keys.has('arrowright')) sph.theta += dt * 1.25;
      if (keys.has('arrowup')) sph.phi -= dt * 0.8;
      if (keys.has('arrowdown')) sph.phi += dt * 0.8;
      sph.phi = Math.max(0.12, Math.min(controls.maxPolarAngle - 0.01, sph.phi));
      offset.setFromSpherical(sph);
      camera.position.copy(controls.target).add(offset);
      mapChanged = true;
    }
    if ((keys.has('+') || keys.has('=') || keys.has('-') || keys.has('_')) && !flying) {
      const offset = new THREE.Vector3().subVectors(camera.position, controls.target);
      const d = offset.length();
      const nd = Math.max(controls.minDistance, Math.min(controls.maxDistance, d * (keys.has('-') || keys.has('_') ? 1.025 : 0.975)));
      offset.setLength(nd);
      camera.position.copy(controls.target).add(offset);
      mapChanged = true;
    }
    if (mapChanged) cancelScriptedCamera();
  }

  // painted sky follows the eye, and the key light stays low and warm from
  // the sunward side so the shadow frustum stays on what we are looking at
  sky.position.copy(camera.position);
  sky.material.uniforms.uTime.value = t;
  // In walk mode the shadow focus follows the walker instead of the old orbit
  // target, so late-afternoon shadows stay crisp wherever the visitor roams.
  if (walk.on) focusTmp.set(
    walk.pos.x - Math.sin(walk.yaw) * Math.cos(walk.pitch) * 26,
    walk.pos.y + 1.5 + Math.sin(walk.pitch) * 26,
    walk.pos.z - Math.cos(walk.yaw) * Math.cos(walk.pitch) * 26
  );
  else focusTmp.copy(controls.target);
  sun.position.copy(focusTmp).addScaledVector(sunDir, 600);
  sun.target.position.copy(focusTmp);
  sun.target.updateMatrixWorld();
  const wantSpan = Math.max(88, Math.min(360, camera.position.distanceTo(focusTmp) * 0.95 + 24));
  if (Math.abs(wantSpan - sunShadowSpan) > 0.5) {
    sunShadowSpan = wantSpan;
    const sc = sun.shadow.camera;
    sc.left = -wantSpan; sc.right = wantSpan; sc.top = wantSpan; sc.bottom = -wantSpan;
    sc.updateProjectionMatrix();
  }

  for (const wm of WATER_MATS) wm.uniforms.uTime.value = t;
  updateAmbient(dt, t);
  updateResidents(dt, t);

  for (const b of life.birds) {
    const d = b.userData;
    const a = t * d.speed + d.phase;
    b.position.set(Math.cos(a) * d.radius, d.height + Math.sin(a * 2) * 8, Math.sin(a) * d.radius);
    b.rotation.y = -a; // nose along the tangent of the circling flight
    const flap = Math.sin(t * 3.2 + d.phase) * 0.38;
    d.l.rotation.z = -(0.12 + flap);
    d.r.rotation.z = 0.12 + flap;
  }

  if (life.fireLight) {
    life.fireLight.intensity = life.fireOn ? 27 + Math.sin(t * 10.4) * 4.6 + Math.sin(t * 23.3) * 2.2 + Math.sin(t * 37.1) * 1.1 : 0;
  }
  if (life.flames) {
    life.flames.visible = life.fireOn;
    life.flames.children.forEach((m, i) => {
      const ph = m.userData.phase;
      const pulse = 0.9 + 0.1 * Math.sin(t * (5.7 + i * 0.31) + ph) + 0.045 * Math.sin(t * 12.9 + i * 1.9);
      m.scale.y = pulse;
      m.scale.x = 0.92 + 0.09 * Math.sin(t * 4.0 + ph * 1.7);
      m.position.x = m.userData.baseX + Math.sin(t * 2.7 + ph) * 0.07;
      m.position.y = m.userData.baseY + Math.sin(t * 3.4 + ph * 2.1) * 0.035;
      m.material.uniforms.uTime.value = t;
    });
  }
  if (life.smoke) {
    life.smoke.visible = life.fireOn;
    life.smoke.children.forEach((sm, i) => {
      const d = sm.userData;
      const age = (t * 0.075 + d.phase + 1) % 1;
      const rise = age * 5.6;
      sm.position.set(
        Math.sin(age * 6.2 + i * 1.7) * d.swirl * (0.25 + age) + d.drift * age * 1.7,
        1.72 + rise,
        Math.cos(age * 5.1 + i * 2.3) * d.swirl * (0.2 + age) + 0.14 * age
      );
      const s = 0.48 + age * 1.9;
      sm.scale.set(s * (0.92 + 0.14 * Math.sin(i * 2.1)), s, 1);
      sm.material.rotation = Math.sin(i * 1.9) * 0.6 + age * 0.35 * (i % 2 ? 1 : -1);
      // Ease in above the flame tips, then thin out as the plume disperses.
      sm.material.opacity = Math.pow(Math.sin(Math.PI * Math.min(1, age * 1.04)), 1.15) * (0.255 + 0.055 * Math.sin(t * 1.3 + i));
    });
  }

  // Compass dial: rotate the card so the heading always sits at the pointer.
  if (ui.compass) {
    camera.getWorldDirection(camDirTmp);
    const heading = Math.atan2(camDirTmp.x, -camDirTmp.z);
    ui.compass.style.transform = `rotate(${-heading}rad)`;
  }

  if (!walk.on) controls.update();
  gradePass.uniforms.uTime.value = t;
  composer.render();
}

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
  composer.setPixelRatio(renderer.getPixelRatio());
  composer.setSize(innerWidth, innerHeight);
});

setupWalk();
updateHud();
syncModeUI();

goTo('hill', true);

// Small handle for local inspection / regression checks in the console.
window.__atlasDebug = {
  THREE, scene, camera, renderer, controls, walk, VIEWS, MODELS, terrainHeight, goTo,
  composer, gradePass, bloomPass, tour, TOUR, startTour, stopTour, setPhoto, setHelp,
  get photoMode() { return photoMode; }, get helpOpen() { return helpOpen; },
  waterMats: WATER_MATS, ambient: life.ambient,
  life,
  hillResidents, residentState, reactToResident, residentParticles, residentRouteClear, residentExcursionClear,
  get flying() { return flying; },
  stepResidents: updateResidents,
  env: ENV, trails: TRAILS, physicsClasses: PHYSICS, getAssetInfo, footprintsOverlap,
  candyFloorAt, candyFloorLocal, nearestOnPolyline, polylinePoint, sampleTerrainFootprint, groundUnder,
  manifest: MANIFEST, missingAssets, fireSite: FIRE_SITE, world: WORLD,
  colliders, ringColliders, keys, walkGroundAt, resolveHorizontal, treehouseSurfaceAt,
  get treehouseInfo() { return treehouseInfo; },
  iceSurfaceAt, get iceStairInfo() { return iceStairInfo; },
  GRAVITY, JUMP_SPEED,
};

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
