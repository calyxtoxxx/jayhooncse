import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { C, renderer, scene } from '../core/scene.js';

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

  const total = 66000;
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
  const flowerCount = 3600;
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
const treehouseState = { info: null };
const iceStairState = { info: null };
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
  if (!treehouseState.info) return null;
  const info = treehouseState.info;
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
  if (iceStairState.info) {
    const info = iceStairState.info;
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
        if (treehouseState.info) {
          const ti = treehouseState.info, tc = Math.cos(ti.yaw), ts = Math.sin(ti.yaw);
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


export {
  WORLD,
  FIRE_SITE,
  TRAILS,
  PHASE2_BRIDGES,
  nearestOnPolyline,
  polylinePoint,
  trailAt,
  nearTrail,
  zoneAt,
  rnd,
  rr,
  smooth,
  terrainHeight,
  buildTerrain,
  scatterGrass,
  PLAYER_RADIUS,
  PLAYER_HEIGHT,
  PLAYER_EYE,
  colliders,
  ringColliders,
  treehouseState,
  iceStairState,
  TH_SCALE,
  TH_YAW,
  addCircleCollider,
  addBoxCollider,
  addRingCollider,
  insideIceLake,
  candyFloorLocal,
  candyFloorAt,
  groundUnder,
  treehouseSurfaceAt,
  walkGroundAt,
  iceSurfaceAt,
  resolveHorizontal,
  ENV,
  PHYSICS,
  percentile,
  computeWorldBounds,
  yRotate,
  footprintFromLocal,
  footprintLocalSamples,
  sampleTerrainFootprint,
  footprintsOverlap,
  envRegister,
  envAttachCollider,
  placementBlocked,
  exclusionBlocked,
  clearPlacement,
  mulberry32,
  addAssetSurface,
  surfaceWorldPoint,
  registerWalkableSurface,
};
