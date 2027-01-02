import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { C, G, detailMaps, glowMat, renderer, scene, toon } from '../core/scene.js';
import {
  GLB_PROFILES, MODELS, PHASE2_CANDY_TOWNHOUSES, addInstancedAuthored, celify,
  getAssetInfo, getAssetStats, phase2TemplateClone, placeGLB, placeOnAssetSurface,
} from '../core/assets.js';
import {
  ENV, TRAILS, WORLD, addCircleCollider, addRingCollider, candyFloorLocal, clearPlacement,
  computeWorldBounds, envRegister, footprintFromLocal, footprintsOverlap, mulberry32,
  nearTrail, nearestOnPolyline, polylinePoint, rr, sampleTerrainFootprint, terrainHeight,
} from './terrain.js';
import { cragGeometry } from './ice.js';

// Six leaning Candy castle towers: [localX, localZ, stackHeight, baseRadius, leanX].
// Stored globally so town houses and market stalls can keep clear of their footprints.
const CANDY_BENT = [
  [-34, -18, 76, 8.4, 11], [30, -23, 68, 7.8, -9], [2, 36, 84, 9.0, -6],
  [-27, 24, 62, 7.2, 8], [33, 18, 70, 8.0, 10], [-47, 15, 56, 6.6, 7],
];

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
  for (let i = 0, tries = 0; i < 4 && tries < 80; tries++) {
    const a = R(0, Math.PI * 2), r = R(33, 76);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    const key = rng() > 0.55 ? 'cartHigh' : 'cart';
    const rec = placeProp(key, lx, lz, R(2.7, 3.25), -a + R(-0.2, 0.2), { clearance: 1.2, pathCheck: true });
    if (rec) { cartRecords.push(rec); i++; }
  }
  const barrelRecords = [];
  for (let i = 0, tries = 0; i < 9 && tries < 180; tries++) {
    const a = R(0, Math.PI * 2), r = R(32, 85);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    const rec = placeProp('barrel', lx, lz, R(1.0, 1.35), R(0, Math.PI * 2), { clearance: 0.55, pathCheck: true });
    if (rec) { barrelRecords.push(rec); i++; }
  }
  const lanternRecords = [];
  for (let i = 0, tries = 0; i < 8 && tries < 70; tries++) {
    const a = R(0, Math.PI * 2), r = R(80.5, 86);
    const lx = Math.cos(a) * r, lz = Math.sin(a) * r;
    if (Math.abs(Math.atan2(Math.sin(a - Math.PI), Math.cos(a - Math.PI))) < 0.28) continue;
    // Lanterns stand on the raised candy paving; override the generic terrain
    // embed so their plinths sit on the tier rather than 0.27 m inside it.
    const rec = placeProp('lantern', lx, lz, R(2.5, 2.95), -a, { clearance: 0.5, pathCheck: true, profile: { embed: 0.01 } });
    if (rec) { lanternRecords.push(rec); i++; }
  }
  const benchRecords = [];
  for (let i = 0, tries = 0; i < 6 && tries < 110; tries++) {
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
    for (let attempt = 0; attempt < 8; attempt++) {
    const a = rockAngles[i] + R(-0.035, 0.035) + (attempt ? R(-0.14, 0.14) : 0);
    const rad = R(305, 395) + (attempt ? R(-24, 24) : 0);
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
    break;
    }
  }
  window.__candySummary = {
    houses: houseRecords.length, stalls: stallRecords.length,
    foods: ENV.records.filter((r) => r.parentId && r.zone === 'candy' && r.qa.surface).length,
    cotton: cottonRecords.length, lollipops: lollipopRecords.length, carts: cartRecords.length,
    barrels: barrelRecords.length, lanterns: lanternRecords.length, benches: benchRecords.length,
    hamlets: hamletRecords.length, rocks: rockRecords.length,
  };
}


export {
  buildCandy,
};
