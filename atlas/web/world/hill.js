import * as THREE from 'three';
import { C, G, glowMat, ink, renderer, scene, toon } from '../core/scene.js';
import {
  MODELS, PHASE2_COTTAGE_KEYS, addInstancedAuthored, addTerrainPool, addTerrainRibbon,
  celify, getAssetInfo, getAssetStats, phase2CottageAt, phase2TemplateClone, placeGLB,
  placeOnAssetSurface, registerPhase2Bridge, registerPhase2GLB,
} from '../core/assets.js';
import {
  ENV, FIRE_SITE, TH_SCALE, TH_YAW, TRAILS, WORLD, addBoxCollider, addCircleCollider,
  clearPlacement, computeWorldBounds, envRegister, mulberry32, nearTrail,
  nearestOnPolyline, registerWalkableSurface, rnd, rr, sampleTerrainFootprint,
  terrainHeight, treehouseState, zoneAt,
} from './terrain.js';
import { life } from './environment.js';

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

    treehouseState.info = { x: m.position.x, y: m.position.y, z: m.position.z, scale: TH_SCALE, yaw: TH_YAW };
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


export {
  buildTreehouseReal,
  buildPhase2Grass,
};
