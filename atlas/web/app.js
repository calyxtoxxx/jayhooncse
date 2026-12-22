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
  grass: 0x6f9948,
  grassDark: 0x476b35,
  grassLight: 0xa5c069,
  path: 0xbf9a6d,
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
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = true;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xf1b17f, 0.00036);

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

// Six leaning Candy castle towers: [localX, localZ, stackHeight, baseRadius, leanX].
// Stored globally so town houses and market stalls can keep clear of their footprints.
const CANDY_BENT = [
  [-34, -18, 76, 8.4, 11], [30, -23, 68, 7.8, -9], [2, 36, 84, 9.0, -6],
  [-27, 24, 62, 7.2, 8], [33, 18, 70, 8.0, 10], [-40, 4, 56, 6.6, 7],
];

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
function buildEnvironment() {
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
  scene.environmentIntensity = 0.72;
  tex.dispose();
  pmrem.dispose();
}
buildEnvironment();


// ---------------------------------------------------------------------------
// Light
// ---------------------------------------------------------------------------
scene.add(new THREE.HemisphereLight(0xffe8d8, 0x506c40, 1.18));

const sun = new THREE.DirectionalLight(0xffdcb8, 4.05);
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
sun.shadow.bias = -0.00055;
sun.shadow.normalBias = 0.045;
scene.add(sun);
scene.add(sun.target);

const rim = new THREE.DirectionalLight(0x94b4ff, 0.9);
rim.position.set(400, 230, 320);
scene.add(rim);

// A low warm bounce from the opposite horizon separates shadowed undersides
// without flattening the key light.
const bounce = new THREE.DirectionalLight(0xffb77d, 0.28);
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
  new THREE.Vector2(innerWidth, innerHeight), 0.34, 0.62, 0.86
);
composer.addPass(bloomPass);
const GradeShader = {
  uniforms: {
    tDiffuse: { value: null },
    uTime: { value: 0 },
    uVignette: { value: 0.30 },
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
      // Saturation lift with a split-tone: warm highlights, cool plum shadows.
      c = mix(vec3(l), c, 1.14);
      c += vec3(0.012, 0.006, -0.008) * smoothstep(0.15, 0.8, l);
      // Keep linear contrast monotonic for HDR highlights: a nonlinear curve
      // here folds values above 1.5 and produces rainbow fringes in the sun.
      c = max(c, 0.0);
      c = max((c - 0.18) * 1.08 + 0.18, 0.0);
      // Optical vignette and very fine grain.
      vec2 q = vUv - 0.5;
      float vig = 1.0 - uVignette * smoothstep(0.25, 0.82, length(q * vec2(1.02, 1.22)));
      c *= vig;
      c += (hash(vUv * vec2(1920.0, 1080.0) + fract(uTime) * 17.0) - 0.5) * 0.006;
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
    bark: [0.94, 0.0, 0.34],
    wood: [0.80, 0.0, 0.20],
    shingle: [0.78, 0.0, 0.30],
    plaster: [0.90, 0.0, 0.10],
    stone: [0.90, 0.0, 0.26],
    leaf: [0.80, 0.0, 0.22],
    ice: [0.20, 0.04, 0.12],
    snow: [0.72, 0.0, 0.09],
    candy: [0.40, 0.0, 0.11],
    fabric: [0.86, 0.0, 0.10],
    metal: [0.27, 0.78, 0.07],
    default: [0.86, 0.0, 0.10],
  }[kind] || [0.86, 0.0, 0.10];
  const m = new THREE.MeshStandardMaterial({
    color,
    map: dm.map,
    bumpMap: dm.bump,
    bumpScale: preset[2],
    roughness: preset[0],
    metalness: preset[1],
    envMapIntensity: kind === 'ice' ? 1.65 : 0.72,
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
  return h;
}

async function buildTerrain() {
  const size = 2400;
  const seg = 380;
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
  const cDeep = new THREE.Color(0x3e6040);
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
    if (near < 10) tmp.lerp(cP, smooth(1 - near / 10) * 0.95);

    // snow country around the ice kingdom
    const di = Math.hypot(x - WORLD.ice.x, z - WORLD.ice.z);
    if (di < 330) tmp.lerp(cS, smooth(Math.min(1, (330 - di) / 85)) * 0.97);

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
  const palette = ['#3c5929', '#4d6b2d', '#5f7d33', '#748e3b', '#8da148', '#a8b45a'];
  // Draw back-to-front so the darker, taller culms sit behind sunlit blades.
  for (let pass = 0; pass < 3; pass++) {
    for (let i = 0; i < 11; i++) {
      const baseX = 128 + (br() - 0.5) * (70 + pass * 30);
      const tipX = baseX + (br() - 0.5) * (100 + pass * 25);
      const topY = 156 - br() * (84 + pass * 12) - (pass === 0 ? 16 : 0);
      const w = 4 + br() * 6 + pass;
      const col = palette[Math.min(palette.length - 1, Math.floor(br() * palette.length * 0.75) + pass)];
      const grad = bctx.createLinearGradient(0, 256, 0, topY);
      grad.addColorStop(0, '#2c4521');
      grad.addColorStop(0.45, col);
      grad.addColorStop(1, '#c6d37a');
      bctx.fillStyle = grad;
      bctx.globalAlpha = 0.9 + br() * 0.1;
      bctx.beginPath();
      bctx.moveTo(baseX - w, 256);
      bctx.bezierCurveTo(baseX - w * 0.6, 205, tipX - w * 0.15, topY + 50, tipX, topY);
      bctx.bezierCurveTo(tipX + w * 0.35, topY + 55, baseX + w * 0.7, 212, baseX + w, 256);
      bctx.closePath();
      bctx.fill();
      // A thin sunlit edge down one side gives each blade some volume.
      bctx.strokeStyle = 'rgba(224,235,150,0.35)';
      bctx.lineWidth = 1.1;
      bctx.beginPath();
      bctx.moveTo(baseX - w * 0.35, 252);
      bctx.quadraticCurveTo(baseX - w * 0.2, 205, tipX, topY);
      bctx.stroke();
      // A few oat-like seed heads catch the low sun.
      if (br() > 0.77) {
        bctx.fillStyle = 'rgba(213,194,120,0.85)';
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

  const segDist = (x, z, ax, az, bx, bz) => {
    const vx = bx - ax, vz = bz - az;
    const t = Math.max(0, Math.min(1, ((x - ax) * vx + (z - az) * vz) / (vx * vx + vz * vz)));
    return Math.hypot(x - (ax + vx * t), z - (az + vz * t));
  };
  const onTrail = (x, z) => Math.min(
    segDist(x, z, 0, 90, WORLD.candy.x - 150, WORLD.candy.z + 120),
    segDist(x, z, 0, 80, WORLD.ice.x + 160, WORLD.ice.z - 110)
  ) < 6.2;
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
let treehouseInfo = null;
let iceStairInfo = null;
const TH_SCALE = 1.9;
const TH_YAW = Math.PI * 0.08;

function addCircleCollider(x, z, r, yMin = -1e9, yMax = 1e9, label = '') {
  if (r > 0) colliders.push({ type: 'circle', x, z, r, yMin, yMax, label });
}
function addBoxCollider(x, z, hx, hz, rot, yMin = -1e9, yMax = 1e9, label = '') {
  colliders.push({ type: 'box', x, z, hx, hz, rot, yMin, yMax, label });
}
function addRingCollider(x, z, r, thick, yMin, yMax, gateAngle, gateHalf, label = '') {
  ringColliders.push({ x, z, r, thick, yMin, yMax, gateAngle, gateHalf, label });
}

// local-to-Ice footprint of the frozen pond (used to keep trees/piles off it)
function insideIceLake(lx, lz) {
  const ex = (lx - 155) / 68, ez = (lz + 92) / 56;
  return ex * ex + ez * ez < 1;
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
  return g;
}

// The rebuilt frozen stair on the east face of the Ice mountain: a landing
// across the cave mouth and a long stair down to the courtyard, both walkable.
function iceSurfaceAt(x, z, maxY) {
  if (!iceStairInfo) return null;
  const info = iceStairInfo;
  const lx = x - info.x, lz = z - info.z;
  let best = null;
  const consider = (localY) => {
    const wy = info.baseY + localY;
    if (wy <= maxY && (best === null || wy > best)) best = wy;
  };
  if (lx >= 12 && lx <= 28.2 && lz >= -11 && lz <= -1) consider(40);
  if (lx > 28 && lx <= 96 && Math.abs(lz + 6) <= 4.2) {
    consider(0.15 + ((96 - lx) / 68) * 39.85);
  }
  // frozen lake: flush with the snow shelf and walkable as ice
  {
    const ex = (lx - 155) / 60, ez = (lz + 92) / 48;
    if (ex * ex + ez * ez <= 1) consider(0.14);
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

// Models placed through place() that should block the visitor. Radius is
// multiplied by the instance scale.
const PROP_COLLIDERS = {
  pine: 0.16, pine1: 0.16, pine2: 0.16, pine3: 0.16,
  gnarled: 0.68,
  rocksBig: 0.42, rockLarge: 0.42,
  cart: 0.34, cartHigh: 0.34,
  stall: 0.38, stallRed: 0.38, stallGreen: 0.38,
  barrel: 0.3,
  snowTreeA: 0.18, snowTreeB: 0.18, snowman: 0.22,
  hollyBench: 0.3,
  logLarge: 0.42, logStack: 0.42, canoe: 0.46, campfire: 0.34,
  caneRed: 0.09, caneGreen: 0.09,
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
  // Seat on the lowest corner of the footprint: a hill cottage must not hover
  // on its downhill side while its centre touches the slope.
  const y = groundUnder(x, z, Math.hypot(w, d) * 0.52);
  const g = new THREE.Group();
  g.position.set(x, y - 0.15, z);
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

  // Deep stone footing reaches below the downhill slope; its top sits just
  // under the plaster walls.
  box(stone, 0, -1.25, 0, w * 1.05, 4.5, d * 1.05);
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

  // The body plus a little breathing room; roof/overhang doesn't matter at eye height.
  addBoxCollider(x, z, w * 0.5 + 0.25, d * 0.5 + 0.25, ry, y - 1.5, y + h + 6, 'cottage');

  scene.add(g);
  g.userData.cottage = { x, z, ry, w, d, h };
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

function buildCandy() {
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

function buildIce() {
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
function buildHorizon() {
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

// ---------------------------------------------------------------------------
// Sky life
// ---------------------------------------------------------------------------
const life = { motes: null, birds: [], flame: null, fireLight: null };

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
    if (/bark/.test(rawName)) kind = 'bark';
    else if (/timber|door|rope/.test(rawName)) kind = rawName.includes('rope') ? 'fabric' : 'wood';
    else if (/plaster/.test(rawName)) kind = 'plaster';
    else if (/stone/.test(rawName)) kind = 'stone';
    else if (/roof/.test(rawName)) kind = 'shingle';
    else if (/leaf|ivy/.test(rawName)) kind = 'leaf';
    else if (/flag|flower/.test(rawName)) kind = 'fabric';
    else if (/brass|metal/.test(rawName)) kind = 'metal';
    const isGlow = /lanternglow|glasswarm/.test(rawName);
    const isGlass = /glass/.test(rawName);
    const isMetal = kind === 'metal' || /metal|brass/.test(rawName);
    const dm = kind ? detailMaps(kind) : null;
    const useOwnDetail = dm && !src.map;
    const std = new THREE.MeshStandardMaterial({
      name: src.name || '',
      map: src.map || (useOwnDetail ? dm.map : null),
      bumpMap: useOwnDetail ? dm.bump : null,
      bumpScale: kind === 'bark' ? 0.38 : kind === 'wood' ? 0.22 : kind === 'shingle' ? 0.32 : 0.14,
      normalMap: src.normalMap || null,
      normalScale: src.normalScale ? src.normalScale.clone() : new THREE.Vector2(1, 1),
      color: src.color ? src.color.clone() : new THREE.Color(0xffffff),
      roughness: isGlow || isGlass && /blue/.test(rawName) ? 0.16 : src.roughness ?? (kind === 'leaf' ? 0.82 : 0.8),
      metalness: isMetal ? (src.metalness ?? 0.7) : src.metalness ?? 0.0,
      vertexColors: src.vertexColors === true,
      alphaTest: src.alphaTest || 0,
      transparent: src.transparent === true,
      opacity: src.opacity ?? 1,
      side: src.side ?? THREE.FrontSide,
      envMapIntensity: isGlass ? 1.9 : isMetal ? 1.35 : kind === 'ice' ? 1.6 : 0.85,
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

function place(key, x, z, scale = 1, rotY = 0, lift = 0) {
  const src = MODELS[key];
  if (!src) return null;
  const m = src.clone(true);
  const cr = PROP_COLLIDERS[key];
  const colR = (cr || 0.16) * scale;
  // lifted items (food on a stall, gingerbread on a plinth) keep their centre
  // height; ground props seat on the lowest point of their footprint
  const baseGround = lift > 0 ? terrainHeight(x, z) : groundUnder(x, z, Math.max(0.35, Math.min(colR, 2.6)));
  m.position.set(x, baseGround + lift, z);
  m.scale.setScalar(scale);
  m.rotation.y = rotY;
  celify(m);
  // Kenney's pine atlas is a bright blue-teal; pull it toward a natural
  // late-summer forest green so the woodland sits in the golden-hour palette.
  if (key === 'pine' || key === 'pine1' || key === 'pine2' || key === 'pine3') {
    m.traverse((o) => {
      if (o.isMesh && o.material?.color) o.material.color.setRGB(1.12, 0.96, 0.46);
    });
  }
  m.userData.assetKey = key;
  m.userData.place = { x, z, scale, rotY, lift, baseGround };
  if (cr) {
    const gy = baseGround;
    addCircleCollider(x, z, Math.max(0.32, cr * scale), gy - 1, gy + Math.max(6, scale * 3), key);
  }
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
    // Seat it on the terrain by measurement. The extra drop puts the bottom
    // of the real switchback stair (local y = 0) on the slope at its foot;
    // before this the stair and the treehouse hovered about 2 m above ground.
    m.scale.setScalar(TH_SCALE);
    const box = new THREE.Box3().setFromObject(m);
    m.position.set(0, baseY - box.min.y - 1.45, 0);
    m.rotation.y = TH_YAW;
    scene.add(m);

    treehouseInfo = { x: m.position.x, y: m.position.y, z: m.position.z, scale: TH_SCALE, yaw: TH_YAW };
    const cs = Math.cos(TH_YAW), sn = Math.sin(TH_YAW);
    const toW = (lx, lz) => {
      const wx = lx * TH_SCALE, wz = lz * TH_SCALE;
      return [m.position.x + cs * wx + sn * wz, m.position.z - sn * wx + cs * wz];
    };
    // solid trunk; the house itself is an OBB from deck height upward so the
    // visitor can still walk under the balcony.
    addCircleCollider(0, 0, 5.2, baseY - 5, baseY + 55, 'treehouse trunk');
    const [hxw, hzw] = toW(-0.425, 1.275);
    addBoxCollider(
      hxw, hzw, 4.475 * TH_SCALE, 3.575 * TH_SCALE, TH_YAW,
      m.position.y + 4.30 * TH_SCALE, m.position.y + 10.0 * TH_SCALE, 'treehouse house'
    );
  }
  // firepit, figures, hamlet, woodland
  const fx = -16.0, fz = -26.0;
  const g = new THREE.Group();
  g.position.set(0, groundUnder(fx, fz, 4.2), 0);
  scene.add(g);
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const s = new THREE.Mesh(G.sphere, toon(C.rock));
    s.position.set(fx + Math.cos(a) * 2.8, 0.5, fz + Math.sin(a) * 2.8);
    s.scale.setScalar(0.62);
    s.castShadow = true;
    ink(s, 0.05);
    g.add(s);
  }
  // Layered flame cards: additive teardrops of different widths/heights sway
  // independently, so the campfire reads as living fire instead of a single
  // orange pyramid.
  const fcv = document.createElement('canvas');
  fcv.width = 128; fcv.height = 256;
  const fctx = fcv.getContext('2d');
  const fgrad = fctx.createLinearGradient(0, 256, 0, 4);
  fgrad.addColorStop(0.0, 'rgba(255,244,180,0.95)');
  fgrad.addColorStop(0.22, 'rgba(255,204,86,0.95)');
  fgrad.addColorStop(0.52, 'rgba(255,116,28,0.82)');
  fgrad.addColorStop(0.82, 'rgba(222,52,10,0.38)');
  fgrad.addColorStop(1.0, 'rgba(160,20,0,0)');
  fctx.fillStyle = fgrad;
  fctx.beginPath();
  fctx.moveTo(64, 252);
  fctx.bezierCurveTo(6, 224, 20, 136, 46, 86);
  fctx.bezierCurveTo(56, 62, 56, 34, 68, 8);
  fctx.bezierCurveTo(78, 60, 96, 96, 104, 148);
  fctx.bezierCurveTo(116, 200, 104, 238, 64, 252);
  fctx.closePath();
  fctx.fill();
  const flameTex = new THREE.CanvasTexture(fcv);
  flameTex.colorSpace = THREE.SRGBColorSpace;
  const flameGroup = new THREE.Group();
  flameGroup.position.set(fx, 0.35, fz);
  for (let i = 0; i < 10; i++) {
    const w = rr(1.0, 2.3), h = rr(2.3, 5.0);
    const mat = new THREE.MeshBasicMaterial({
      map: flameTex, transparent: true, blending: THREE.AdditiveBlending,
      depthWrite: false, side: THREE.DoubleSide, toneMapped: false,
      color: new THREE.Color().setHSL(0.09 + rr(-0.015, 0.015), 1.0, 0.58 + rr(-0.05, 0.08)),
    });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
    m.position.set(rr(-0.75, 0.75), h * 0.5 - 0.1, rr(-0.75, 0.75));
    m.rotation.y = rnd() * Math.PI;
    m.userData.phase = rnd() * Math.PI * 2;
    m.userData.baseH = h;
    m.userData.baseX = m.position.x;
    flameGroup.add(m);
  }
  g.add(flameGroup);
  life.flames = flameGroup;
  life.flame = flameGroup;
  const fl = new THREE.PointLight(0xff944a, 34, 34, 2);
  fl.position.set(fx, 2.8, fz);
  g.add(fl);
  life.fireLight = fl;

  place('campfire', fx, fz, 2.4, 0.3, 0);
  place('logLarge', fx + 5.5, fz + 2.0, 1.6, 0.8);
  place('logStack', fx - 6.0, fz + 3.5, 1.4, 0.4);
  place('pancakes', fx + 2.4, fz + 1.6, 0.8, 0.9, 0);
  place('mug', fx + 3.0, fz + 2.4, 0.75, 0.2, 0);

  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI * 2 + 0.6;
    const r = 62 + rr(-12, 16);
    // leave the foreground of the default south-east view as open meadow
    if (Math.abs(Math.atan2(Math.sin(a - 0.92), Math.cos(a - 0.92))) < 0.55) continue;
    cottage(Math.cos(a) * r, Math.sin(a) * r, -a + Math.PI, rr(6, 9), rr(5.5, 7.5), rr(4, 5.6));
  }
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

function plantFirs(items, snowy) {
  if (!items.length) return;
  const variants = [0, 1, 2].map((i) => makeFirVariant(i * 3.17 + (snowy ? 11.3 : 1.4), snowy));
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
      const y = terrainHeight(it.x, it.z);
      p.set(it.x, y - 0.2, it.z);
      e.set(0, it.rot, 0);
      q.setFromEuler(e);
      s.set(it.s * base, it.s * base, it.s * base);
      m.compose(p, q, s);
      fol.setMatrixAt(j, m); trunk.setMatrixAt(j, m); if (snow) snow.setMatrixAt(j, m);
    });
    fol.instanceMatrix.needsUpdate = true;
    trunk.instanceMatrix.needsUpdate = true;
    if (snow) snow.instanceMatrix.needsUpdate = true;
    fol.frustumCulled = false; trunk.frustumCulled = false; if (snow) snow.frustumCulled = false;
    scene.add(trunk, fol);
    if (snow) scene.add(snow);
  });
}

// Dressing the world with the CC0 kits
function dressWorld() {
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

// ---------------------------------------------------------------------------
// Build
// ---------------------------------------------------------------------------
await loadModels();
await buildTerrain();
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
    root.position.set(spot.x, groundUnder(spot.x, spot.z, 0.4), spot.z);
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
};
const GRAVITY = 22;
const JUMP_SPEED = 8.4;

function setupWalk() {
  const canvas = renderer.domElement;
  const requestLook = () => {
    try {
      const p = canvas.requestPointerLock?.();
      if (p && typeof p.catch === 'function') p.catch(() => {});
    } catch {}
  };
  const startWalk = () => {
    camera.fov = 48;
    camera.updateProjectionMatrix();
    const gx = camera.position.x, gz = camera.position.z;
    let gy = terrainHeight(gx, gz);
    const th = treehouseSurfaceAt(gx, gz, gy + 0.6);
    if (th !== null && th > gy) gy = th;
    walk.pos.set(gx, gy, gz);
    walk.vel.set(0, 0, 0);
    walk.vy = 0;
    walk.onGround = true;
    walk.jumpBuffer = 0;
    const dir = new THREE.Vector3().subVectors(controls.target, camera.position).normalize();
    walk.yaw = Math.atan2(-dir.x, -dir.z);
    walk.pitch = Math.max(-0.7, Math.min(0.35, Math.asin(Math.max(-1, Math.min(1, dir.y)))));
    resolveHorizontal(walk.pos, walk.pos.y);
    walk.pos.y = walkGroundAt(walk.pos.x, walk.pos.z, walk.pos.y + 0.6);
    requestLook();
  };
  const stopWalk = () => {
    if (document.pointerLockElement) document.exitPointerLock();
    walk.vel.set(0, 0, 0);
    walk.vy = 0;
    camera.position.set(walk.pos.x, walk.pos.y + PLAYER_EYE, walk.pos.z);
    const d = new THREE.Vector3(
      -Math.sin(walk.yaw) * Math.cos(walk.pitch),
      Math.sin(walk.pitch),
      -Math.cos(walk.yaw) * Math.cos(walk.pitch)
    );
    controls.target.copy(camera.position).addScaledVector(d, 28);
    controls.update();
  };
  addEventListener('keydown', (e) => {
    const k = e.key.toLowerCase();
    if (k === 'v') {
      if (walk.on) {
        walk.on = false;
        controls.enabled = true;
        stopWalk();
      } else {
        walk.on = true;
        controls.enabled = false;
        startWalk();
      }
      updateHud();
    }
    if (k === 'escape' && walk.on) {
      walk.on = false;
      controls.enabled = true;
      stopWalk();
      updateHud();
    }
    if (k === 'r' && walk.on) {
      walk.pos.set(36, terrainHeight(36, 42), 42);
      walk.vel.set(0, 0, 0);
      walk.vy = 0;
      walk.onGround = true;
      walk.yaw = 0.71;
      walk.pitch = -0.02;
      walk.jumpBuffer = 0;
      updateHud();
    }
    if (k === ' ' && walk.on && !e.repeat) walk.jumpBuffer = 0.15;
  });

  canvas.addEventListener('click', () => {
    if (walk.on) requestLook();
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
  walk.lastDt = dt;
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

  camera.position.set(walk.pos.x, walk.pos.y + PLAYER_EYE, walk.pos.z);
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
    ? 'WALK - <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> move · <kbd>Shift</kbd> run · <kbd>Space</kbd> jump · click to look · <kbd>R</kbd> reset · <kbd>V</kbd> orbit · <kbd>Esc</kbd>'
    : 'drag to orbit · scroll to zoom · <kbd>V</kbd> walk the world · <kbd>1</kbd> world <kbd>2</kbd> candy <kbd>3</kbd> ice <kbd>4</kbd> hill';
}
// ---------------------------------------------------------------------------
// Camera presets
// ---------------------------------------------------------------------------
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
};

let flying = null;
function goTo(name, instant = false) {
  const v = VIEWS[name];
  if (!v) return;
  const fov = v.fov || 48;
  if (Math.abs(camera.fov - fov) > 0.01) {
    camera.fov = fov;
    camera.updateProjectionMatrix();
  }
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

  // painted sky follows the eye, and the key light stays low and warm from
  // the sunward side so the shadow frustum stays on what we are looking at
  sky.position.copy(camera.position);
  sky.material.uniforms.uTime.value = t;
  sun.position.copy(controls.target).addScaledVector(sunDir, 600);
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
    life.fireLight.intensity = 38 + Math.sin(t * 11) * 6 + Math.sin(t * 23) * 3;
  }
  if (life.flames) {
    life.flames.children.forEach((m, i) => {
      const ph = m.userData.phase;
      const pulse = 0.84 + 0.17 * Math.sin(t * (6.0 + i * 0.37) + ph) + 0.07 * Math.sin(t * 13.3 + i * 1.9);
      m.scale.y = pulse;
      m.scale.x = 0.9 + 0.12 * Math.sin(t * 4.2 + ph * 1.7);
      m.position.x = m.userData.baseX + Math.sin(t * 3.1 + ph) * 0.1;
      m.rotation.y += dt * (0.7 + (i % 3) * 0.25);
      m.material.opacity = 0.72 + 0.22 * Math.sin(t * (5.4 + i * 0.51) + ph);
    });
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

// The 2026 remake uses rigid bone-parented meshes (no skin weights), so the old
// black-shell issue does not apply. Characters are on by default; ?chars=0
// hides them for screenshots or debugging.
if (new URLSearchParams(location.search).get('chars') !== '0') buildCharacters();
setupWalk();
updateHud();

goTo('hill', true);

// Small handle for local inspection / regression checks in the console.
window.__atlasDebug = {
  THREE, scene, camera, renderer, controls, actors, walk, VIEWS, MODELS, terrainHeight, goTo,
  composer, gradePass, bloomPass,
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
