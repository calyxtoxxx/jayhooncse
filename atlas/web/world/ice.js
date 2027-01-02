import * as THREE from 'three';
import {
  C, G, detailMaps, glowMat, scene, toon, waterMaterial,
} from '../core/scene.js';
import {
  MODELS, addInstancedAuthored, addTerrainRibbon, celify, getAssetInfo, getAssetStats,
  phase2TemplateClone, placeGLB, registerPhase2Bridge, registerPhase2GLB,
} from '../core/assets.js';
import {
  ENV, TRAILS, WORLD, addBoxCollider, addCircleCollider, addRingCollider, clearPlacement,
  envRegister, footprintFromLocal, iceStairState, insideIceLake, mulberry32, nearTrail,
  nearestOnPolyline, polylinePoint, rr, terrainHeight,
} from './terrain.js';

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
  iceStairState.info = { x: p.x, z: p.z, baseY };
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


export {
  cragGeometry,
  buildIce,
};
