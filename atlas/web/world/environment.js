import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import {
  C, G, camera, detailMaps, glowMat, renderer, scene, toon,
} from '../core/scene.js';
import {
  GLB_PROFILES, MODELS, addInstancedAuthored, getAssetInfo, getAssetStats,
  placeGLB, plantAuthoredFirs,
} from '../core/assets.js';
import {
  ENV, FIRE_SITE, TRAILS, WORLD, addCircleCollider, candyFloorLocal, clearPlacement, envRegister,
  footprintFromLocal, footprintsOverlap, groundUnder, insideIceLake, mulberry32,
  nearTrail, nearestOnPolyline, polylinePoint, rnd, rr, sampleTerrainFootprint, terrainHeight, zoneAt,
} from './terrain.js';
import { cragGeometry } from './ice.js';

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
    const n = 60, pos = new Float32Array(n * 3), data = []; // reduced from 110: fewer floating particles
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

    const sn = 450, sp = new Float32Array(sn * 3), sd = []; // reduced from 900: fewer floating particles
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


export {
  life,
  buildHorizon,
  buildLife,
  clearMeadowVegetationFromWater,
  plantFirs,
  dressWorld,
  buildAmbientDressing,
  updateAmbient,
};
