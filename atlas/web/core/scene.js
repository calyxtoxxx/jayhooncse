import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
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
const shadowState = { span: S };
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

// Cross-module mutable state. Object properties keep later writes shared without
// circular imports or reassignment of imported ES module bindings.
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
const keys = new Set();
const uiState = { currentPlace: 'hill', photoMode: false, helpOpen: false };
const cameraState = { flying: null };


export {
  C,
  renderer,
  scene,
  camera,
  controls,
  sky,
  sunDir,
  sun,
  shadowState,
  composer,
  bloomPass,
  gradePass,
  detailMaps,
  toon,
  glowMat,
  ink,
  WATER_MATS,
  waterMaterial,
  G,
  walk,
  keys,
  uiState,
  cameraState,
};
