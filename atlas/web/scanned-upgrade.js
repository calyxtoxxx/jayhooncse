// In-place scanned-asset replacement for the original ATLAS world.
// CC0 Poly Haven photogrammetry models and 2K PBR sets are installed around the
// existing authored landmarks. Layout, controls, residents and HUD are untouched.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';

export async function installScannedWorldAssets({ scene, terrainHeight, WORLD, mulberry32, renderer, env }) {
  const BASE = 'assets/photoreal';
  const scanLoader = new GLTFLoader();
  const scanDraco = new DRACOLoader();
  scanDraco.setDecoderPath(new URL('./node_modules/three/examples/jsm/libs/draco/gltf/', import.meta.url).href);
  scanLoader.setDRACOLoader(scanDraco);
  const texLoader = new THREE.TextureLoader();
  const aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const loadTex = async (path, srgb) => {
    const t = await texLoader.loadAsync(`${BASE}/${path}`);
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; t.channel = 0; t.needsUpdate = true; return t;
  };
  const loadPbr = async (id) => ({
    map: await loadTex(`textures/${id}/diff.jpg`, true),
    nor: await loadTex(`textures/${id}/nor.jpg`, false),
    arm: await loadTex(`textures/${id}/arm.jpg`, false),
  });
  const [grassPbr, snowPbr] = await Promise.all([loadPbr('aerial_grass_rock'), loadPbr('snow_02')]);
  const ids = ['island_tree_02', 'tree_small_02', 'shrub_01', 'fern_02', 'grass_medium_02', 'rock_moss_set_01', 'tree_stump_01', 'fir_sapling', 'Lantern_01', 'wooden_barrels_01', 'food_apple_01', 'carrot_cake', 'strawberry_chocolate_cake'];
  const scans = {};
  await Promise.all(ids.map(async (id) => { const g = await scanLoader.loadAsync(`${BASE}/models/${id}/${id}.gltf`); scans[id] = g.scene; }));

  const prepareScan = (root, winter = false, summerTint = null) => {
    root.traverse((o) => {
      if (!o.isMesh) return;
      o.castShadow = true; o.receiveShadow = true;
      const mats = (Array.isArray(o.material) ? o.material : [o.material]).map((m) => {
        const c = m.clone();
        if (c.map) { c.map.anisotropy = aniso; c.map.needsUpdate = true; }
        if (c.transparent || c.alphaTest > 0 || /leaves/i.test(c.name || '')) {
          c.transparent = false; c.alphaTest = Math.max(0.32, c.alphaTest || 0); c.alphaToCoverage = true;
          c.depthWrite = true; c.side = THREE.DoubleSide; c.needsUpdate = true;
        }
        c.envMapIntensity = 0.95;
        if (winter) {
          const leaf = /leaf|leaves|shrub|fern|grass/i.test(c.name || '') || (c.map && c.alphaTest > 0);
          c.color.lerp(new THREE.Color(leaf ? 0x9fb7c4 : 0x9ba8b1), leaf ? 0.62 : 0.42);
          if (leaf) c.color.multiplyScalar(0.82);
        } else if (summerTint) c.color.multiply(summerTint);
        return c;
      });
      o.material = Array.isArray(o.material) ? mats : mats[0];
    });
    return root;
  };
  const boundsOf = (o) => { o.updateMatrixWorld(true); return new THREE.Box3().setFromObject(o); };
  const batches = new Map();
  // Any prepared scan can be registered as a batch. `place` then only records
  // its instance matrix; the real InstancedMesh objects are built once at the
  // end with exact capacities. Unregistered roots (the hero oak) keep the
  // original clone-and-add path.
  const registerBatch = (root, opts = {}) => {
    root.updateMatrixWorld(true);
    batches.set(root, { root, matrices: [], bounds: null, opts });
    return root;
  };
  const place = (root, x, z, height, rot = 0, sink = 0.06) => {
    const batch = batches.get(root);
    if (batch) {
      const b = batch.bounds || (batch.bounds = boundsOf(root)), s = height / (b.max.y - b.min.y);
      const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, rot, 0));
      const m = new THREE.Matrix4().compose(new THREE.Vector3(x, terrainHeight(x, z) - b.min.y * s - sink, z), q, new THREE.Vector3(s, s, s));
      batch.matrices.push(m);
      return root;
    }
    const b = boundsOf(root), clone = root.clone(true), s = height / (b.max.y - b.min.y);
    clone.scale.multiplyScalar(s); clone.rotation.y = rot;
    clone.position.set(x, terrainHeight(x, z) - b.min.y * s - sink, z);
    scene.add(clone); return clone;
  };
  const rnd = mulberry32(0xA71A55), rr = (a, b) => a + (b - a) * rnd();

  // Sample the original valid vegetation positions before hiding the old cards.
  const spots = [], cards = [];
  scene.traverse((o) => { if (o.isMesh && (o.userData.grass || o.userData.flowers)) cards.push(o); });
  for (const c of cards) {
    if (!c.userData.grass) { c.visible = false; continue; }
    const m = new THREE.Matrix4(), count = c.count || 0;
    for (let i = 0; i < count; i += Math.max(1, Math.floor(count / 7000))) { c.getMatrixAt(i, m); spots.push(new THREE.Vector3().setFromMatrixPosition(m)); }
    c.visible = false;
  }
  // Concentrate the scanned meadow in the hero bowl so it actually displaces the
  // old card meadow rather than thinning out over 75 m of hillside.
  const hillSpots = spots.filter((p) => { const r = Math.hypot(p.x, p.z); return r > 4.5 && r < 47; });
  const candyD = (p) => Math.hypot(p.x - WORLD.candy.x, p.z - WORLD.candy.z);
  const iceD = (p) => Math.hypot(p.x - WORLD.ice.x, p.z - WORLD.ice.z);
  const candySpots = spots.filter((p) => candyD(p) < 180 && candyD(p) > 88);
  const iceSpots = spots.filter((p) => iceD(p) < 170 && iceD(p) > 105);
  const pick = (arr) => arr[Math.floor(rnd() * arr.length)] || { x: 0, z: 0 };
  const red = new THREE.Color(1, 1, 1);
  const dayGrass = prepareScan(scans.grass_medium_02.clone(true));
  const dayFern = prepareScan(scans.fern_02.clone(true));
  const dayShrub = prepareScan(scans.shrub_01.clone(true), false, new THREE.Color(1.02, 0.98, 0.9));
  const dayRocks = prepareScan(scans.rock_moss_set_01.clone(true));
  const dayStump = prepareScan(scans.tree_stump_01.clone(true));
  const warmTree = prepareScan(scans.tree_small_02.clone(true), false, new THREE.Color(1.0, 0.95, 0.82));
  const winterTree = prepareScan(scans.tree_small_02.clone(true), true);
  const winterShrub = prepareScan(scans.shrub_01.clone(true), true);
  const winterGrass = prepareScan(scans.grass_medium_02.clone(true), true);
  const winterRock = prepareScan(scans.rock_moss_set_01.clone(true), true);
  const snowRock = prepareScan(scans.rock_moss_set_01.clone(true), true);
  const tintIce = (root, r, g, b, er, eg, eb) => root.traverse((o) => { if (o.isMesh) { const ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach((m) => { m.color.setRGB(r, g, b); if (m.emissive) { m.emissive.setRGB(er, eg, eb); m.emissiveIntensity = 1.0; } }); } });
  snowRock.traverse((o) => { if (o.isMesh) { const ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach((m) => m.color.setRGB(1.55, 1.68, 1.82)); } });
  const iceRock = prepareScan(scans.rock_moss_set_01.clone(true), true);
  tintIce(iceRock, 1.05, 1.42, 1.82, 0.03, 0.07, 0.12);
  tintIce(winterRock, 0.9, 1.08, 1.24, 0.015, 0.025, 0.04);
  const roseRock = prepareScan(scans.rock_moss_set_01.clone(true), false, new THREE.Color(1.65, 0.82, 1.05));
  scans.fir_sapling.updateMatrixWorld(true);
  const firMeshes = []; scans.fir_sapling.traverse((o) => { if (o.isMesh) firMeshes.push(o); });
  const firBake = (src, winter) => {
    const geo = src.geometry.clone(); geo.applyMatrix4(src.matrixWorld);
    return prepareScan(new THREE.Mesh(geo, src.material), winter, winter ? null : new THREE.Color(1.0, 0.96, 0.84));
  };
  const dayFirs = firMeshes.slice(0, 3).map((m) => firBake(m, false));
  const snowFirs = firMeshes.slice(0, 3).map((m) => firBake(m, true));
  const lanternScan = prepareScan(scans.Lantern_01.clone(true));
  lanternScan.traverse((o) => { if (o.isMesh) { const ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach((m) => { m.envMapIntensity = 1.5; if (/glass|lamp|light|glow/i.test(m.name || '')) { m.emissive = new THREE.Color(0xffa64d); m.emissiveIntensity = 2.2; m.color.set(0xffd39a); } else if (m.metalness < 0.25) m.metalness = 0.75; }); } });
  const barrelScan = prepareScan(scans.wooden_barrels_01.clone(true), false, new THREE.Color(1.0, 0.94, 0.86));
  const appleScan = prepareScan(scans.food_apple_01.clone(true));
  const carrotCakeScan = prepareScan(scans.carrot_cake.clone(true));
  const chocCakeScan = prepareScan(scans.strawberry_chocolate_cake.clone(true));

  // ---- Register the repeated scans as instanced batches ----
  // `kind` selects the adaptive detail profile (distance/LOD thresholds) and
  // `lod` is the fraction of leaf/detail components kept by the far LOD.
  registerBatch(dayGrass, { kind: 'grass', castShadow: false, receiveShadow: false, lod: 0.42 });
  registerBatch(winterGrass, { kind: 'grass', castShadow: false, receiveShadow: false, lod: 0.36 });
  registerBatch(dayFern, { kind: 'fern', lod: 0.5 });
  registerBatch(dayShrub, { kind: 'shrub', tiers: [{ keep: 0.55, idle: 72, moving: 44 }, { keep: 0.26 }] });
  registerBatch(winterShrub, { kind: 'shrub', tiers: [{ keep: 0.55, idle: 72, moving: 44 }, { keep: 0.26 }] });
  registerBatch(dayRocks, { kind: 'rock' });
  registerBatch(winterRock, { kind: 'rock' });
  registerBatch(snowRock, { kind: 'rock' });
  registerBatch(iceRock, { kind: 'rock' });
  registerBatch(roseRock, { kind: 'landmark' });
  registerBatch(dayStump, { kind: 'rock' });
  registerBatch(warmTree, { kind: 'tree', tiers: [{ keep: 0.38, idle: 125, moving: 70 }, { keep: 0.12 }] });
  registerBatch(winterTree, { kind: 'tree', tiers: [{ keep: 0.38, idle: 125, moving: 70 }, { keep: 0.12 }] });
  dayFirs.forEach((r) => registerBatch(r, { kind: 'fir', lod: 0.4 }));
  snowFirs.forEach((r) => registerBatch(r, { kind: 'fir', lod: 0.4 }));
  registerBatch(lanternScan, { kind: 'prop' });
  registerBatch(barrelScan, { kind: 'prop' });
  registerBatch(appleScan, { kind: 'prop' });
  registerBatch(carrotCakeScan, { kind: 'prop' });
  registerBatch(chocCakeScan, { kind: 'prop' });

  // Replace the stylised treehouse canopy with the crown of a scanned ancient oak.
  const oldCanopy = scene.getObjectByName('treehouse_replace_canopy'); if (oldCanopy) oldCanopy.visible = false;
  scene.traverse((o) => { if (o.isMesh && o.material && /^(IvyLeaf|LeafDark|LeafMid|LeafLight)$/.test(o.material.name || '')) o.visible = false; });
  const heroOak = prepareScan(scans.island_tree_02.clone(true), false, new THREE.Color(1.0, 0.98, 0.86));
  place(heroOak, -3.8, -3.2, 31.5, 0.68, 0.2);

  // Hill understory.
  [[27, -13, 10.6, 2.1], [-25.5, -11.5, 9.8, 4.0]].forEach(([x, z, h, r]) => place(warmTree, x, z, h, r, 0.12));
  for (let i = 0; i < 14; i++) { const p = pick(hillSpots); place(dayShrub, p.x, p.z, rr(1.0, 1.95), rr(0, 6.28), 0.03); }
  for (let i = 0; i < 60; i++) { const p = pick(hillSpots); place(dayFern, p.x + rr(-1, 1), p.z + rr(-1, 1), rr(0.55, 1.15), rr(0, 6.28), 0.02); }
  for (let i = 0; i < 620; i++) { const p = pick(hillSpots); place(dayGrass, p.x + rr(-0.9, 0.9), p.z + rr(-0.9, 0.9), rr(0.62, 1.15), rr(0, 6.28), 0.01); }
  [[-18, 1.5, 1.2, 0.4], [13, 8.5, 0.95, 2.2], [-29, -17, 1.4, 1.1], [29, 17, 1.0, 4.2]].forEach(([x, z, h, r]) => place(dayRocks, x, z, h, r, 0.04));
  [[-21, 10.5, 0.95, 0.6], [18, -6.2, 0.72, 2.9]].forEach(([x, z, h, r]) => place(dayStump, x, z, h, r, 0.02));

  // Candy Kingdom outskirts.
  for (let i = 0; i < 100 && candySpots.length; i++) { const p = pick(candySpots); place(dayGrass, p.x + rr(-1, 1), p.z + rr(-1, 1), rr(0.45, 0.95), rr(0, 6.28), 0.01); }
  for (let i = 0; i < 18; i++) { const a = i / 18 * Math.PI * 2 + 0.13, r = 108 + rr(-5, 6); place(dayShrub, WORLD.candy.x + Math.cos(a) * r, WORLD.candy.z + Math.sin(a) * r, rr(1.4, 2.3), rr(0, 6.28), 0.04); }
  for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2, r = 101 + rr(0, 12); place(dayFern, WORLD.candy.x + Math.cos(a) * r, WORLD.candy.z + Math.sin(a) * r, rr(0.65, 1.15), rr(0, 6.28), 0.02); }
  [[-82, 78, 11.2, 0.8], [76, -78, 10.2, 2.4], [-106, -34, 9.6, 4.0], [109, 36, 10.4, 1.5]].forEach(([dx, dz, h, r]) => place(warmTree, WORLD.candy.x + dx, WORLD.candy.z + dz, h, r, 0.14));
  [[-126, -42, 1.3, 1.2], [119, 60, 1.15, 3.4]].forEach(([dx, dz, h, r]) => place(dayRocks, WORLD.candy.x + dx, WORLD.candy.z + dz, h, r, 0.04));

  // Ice Kingdom / Frozen Lake snow boundary.
  [[-112, -54, 10.4, 1.2], [113, -48, 9.6, 3.8], [-12, 122, 10.8, 0.4], [76, 106, 9.4, 2.1]].forEach(([dx, dz, h, r]) => place(winterTree, WORLD.ice.x + dx, WORLD.ice.z + dz, h, r, 0.16));
  for (let i = 0; i < 18; i++) { const a = i / 18 * Math.PI * 2 + 0.24, r = 114 + rr(-5, 8); place(winterShrub, WORLD.ice.x + Math.cos(a) * r, WORLD.ice.z + Math.sin(a) * r, rr(0.95, 1.8), rr(0, 6.28), 0.04); }
  for (let i = 0; i < 180; i++) { const a = rr(0, 6.28), r = rr(109, 138); place(winterGrass, WORLD.ice.x + Math.cos(a) * r, WORLD.ice.z + Math.sin(a) * r, rr(0.38, 0.85), rr(0, 6.28), 0.01); }
  [[-94, 34, 1.25, 1.0], [95, 55, 1.3, 3.1], [15, 118, 1.0, 2.1], [-26, -64, 0.85, 4.6]].forEach(([dx, dz, h, r]) => place(winterRock, WORLD.ice.x + dx, WORLD.ice.z + dz, h, r, 0.04));
  // Scanned winter planting around the original frozen lake (155,-92 local to Ice).
  const lakeW = { x: WORLD.ice.x + 155, z: WORLD.ice.z - 92 };
  [[-78, 62, 10.2, 0.8], [84, -46, 9.2, 2.5]].forEach(([dx, dz, h, r]) => place(winterTree, lakeW.x + dx, lakeW.z + dz, h, r, 0.16));
  for (let i = 0; i < 18; i++) { const a = i / 18 * Math.PI * 2 + 0.11, r = 88 + rr(-4, 12); place(winterShrub, lakeW.x + Math.cos(a) * r, lakeW.z + Math.sin(a) * r * 0.82, rr(0.9, 1.7), rr(0, 6.28), 0.04); }
  for (let i = 0; i < 140; i++) { const a = rr(0, 6.28), r = rr(84, 112); place(winterGrass, lakeW.x + Math.cos(a) * r, lakeW.z + Math.sin(a) * r * 0.82, rr(0.36, 0.8), rr(0, 6.28), 0.01); }
  [[-82, -38, 1.1, 1.4], [74, 52, 1.25, 2.2], [12, -76, 0.95, 3.8], [-48, 78, 1.0, 0.5]].forEach(([dx, dz, h, r]) => place(winterRock, lakeW.x + dx, lakeW.z + dz, h, r, 0.04));

  // ---- Replace stylised ENV props in place with the matching scanned assets ----
  // The authored transforms/colliders stay in the registry; only the visible
  // meshes at those exact placements are swapped.
  if (env?.records) {
    let fi = 0, dayFirCount = 0, snowFirCount = 0, gnarledCount = 0;
    const DAY_FIR_CAP = 72, SNOW_FIR_CAP = 88;
    const wp = new THREE.Vector3();
    for (const rec of env.records) {
      const p = rec.placement || {};
      if (rec.root) { rec.root.updateWorldMatrix(true, false); rec.root.getWorldPosition(wp); }
      const tx = p.x ?? wp.x, tz = p.z ?? wp.z, ty = p.baseY ?? (rec.root ? wp.y : p.originY) ?? null, tr = p.rotY ?? (rec.root ? rec.root.rotation.y : 0);
      if (rec.kind === 'fir' && p.x !== undefined) {
        if (dayFirCount >= DAY_FIR_CAP) continue;
        if (rec.root) rec.root.visible = false;
        const h = Math.max(2.6, Math.min(8.8, 4.1 * (p.scale ?? 1)));
        place(dayFirs[fi++ % dayFirs.length], p.x, p.z, h, p.rotY ?? rr(0, 6.28), 0.08); dayFirCount++;
      } else if (rec.kind === 'snow-fir' && p.x !== undefined) {
        if (snowFirCount >= SNOW_FIR_CAP) continue;
        if (rec.root) rec.root.visible = false;
        const h = Math.max(2.2, Math.min(7.6, 3.5 * (p.scale ?? 1)));
        place(snowFirs[fi++ % snowFirs.length], p.x, p.z, h, p.rotY ?? rr(0, 6.28), 0.08); snowFirCount++;
      } else if (rec.kind === 'cotton-tree' && rec.root) {
        if (rec.root) rec.root.visible = false;
        place(dayShrub, tx, tz, rr(3.8, 5.6) * Math.min(1.15, p.scale ?? 1), tr + rr(-0.4, 0.4), 0.04);
      } else if (rec.kind === 'candy-lollipop' && rec.root) {
        if (rec.root) rec.root.visible = false;
        place(dayShrub, tx, tz, Math.max(2.8, Math.min(5.8, (p.height ?? 12) * 0.34)), tr, 0.04);
      } else if (rec.kind === 'rock-candy' && rec.root) {
        if (rec.root) rec.root.visible = false;
        place(roseRock, tx, tz, Math.max(9, Math.min(38, (p.height ?? 45) * 0.58)), tr + rr(-0.5, 0.5), 0.08, ty ?? undefined);
      } else if (rec.kind === 'gnarled' && rec.root) {
        if (rec.root) rec.root.visible = false;
        const bh = rec.bounds ? rec.bounds.max.y - rec.bounds.min.y : 17;
        if (gnarledCount++ < 2) place(warmTree, tx, tz, Math.max(7, Math.min(23, bh * 0.92)), tr + rr(-0.3, 0.3), 0.14, ty ?? undefined);
        else place(dayShrub, tx, tz, Math.max(7.5, Math.min(17, bh * 0.78)), tr + rr(-0.5, 0.5), 0.06, ty ?? undefined);
      } else if (rec.kind === 'rocksBig' && rec.root) {
        if (rec.root) rec.root.visible = false;
        const bh = rec.bounds ? rec.bounds.max.y - rec.bounds.min.y : 1.5;
        place(dayRocks, tx, tz, Math.max(0.75, Math.min(6.5, bh * 1.55)), tr + rr(-0.4, 0.4), 0.04, ty ?? undefined);
      } else if (rec.kind === 'snowPile' && rec.root) {
        if (rec.root) rec.root.visible = false;
        const bh = rec.bounds ? rec.bounds.max.y - rec.bounds.min.y : 0.7;
        place(snowRock, tx, tz, Math.max(0.55, Math.min(3.8, bh * 2.2)), tr + rr(-0.4, 0.4), 0.05, ty ?? undefined);
      } else if (/^Phase2_GrassTree/.test(rec.kind || '') && rec.root) {
        if (rec.root) rec.root.visible = false;
        const bh = rec.bounds ? rec.bounds.max.y - rec.bounds.min.y : 10;
        if (/Oak/.test(rec.kind)) place(warmTree, tx, tz, Math.max(6, Math.min(19, bh * 0.9)), tr + rr(-0.3, 0.3), 0.14, ty ?? undefined);
        else if (/Pine/.test(rec.kind)) place(dayFirs[fi++ % dayFirs.length], tx, tz, Math.max(3.4, Math.min(17, bh * 0.88)), tr, 0.1, ty ?? undefined);
        else place(dayShrub, tx, tz, Math.max(3.0, Math.min(14.5, bh * 0.8)), tr + rr(-0.4, 0.4), 0.06, ty ?? undefined);
      } else if (['ice-spire', 'Phase2_IceCrystalSpireA', 'Phase2_IceCrystalSpireB', 'Phase2_IceCrystalCluster', 'Phase2_IceGeode'].includes(rec.kind) && rec.root) {
        if (rec.root) rec.root.visible = false;
        const bh = rec.bounds ? rec.bounds.max.y - rec.bounds.min.y : 5;
        place(iceRock, tx, tz, Math.max(1.3, Math.min(13, bh * 0.72)), tr + rr(-0.45, 0.45), 0.08, ty ?? undefined);
      } else if (['lantern', 'Phase2_CandyLamp', 'Phase2_IceLantern', 'ice-lantern'].includes(rec.kind) && rec.root) {
        if (rec.root) rec.root.visible = false;
        const bh = rec.bounds ? rec.bounds.max.y - rec.bounds.min.y : 2.2;
        place(lanternScan, tx, tz, Math.max(0.85, Math.min(4.8, bh * 1.02)), tr, 0.03, ty ?? undefined);
      } else if (rec.kind === 'barrel' && rec.root) {
        if (rec.root) rec.root.visible = false;
        const bh = rec.bounds ? rec.bounds.max.y - rec.bounds.min.y : 1;
        place(barrelScan, tx, tz, Math.max(0.55, Math.min(2.2, bh * 1.05)), tr, 0.02, ty ?? undefined);
      } else if (rec.kind === 'apple' && rec.root) {
        if (rec.root) rec.root.visible = false;
        const bh = rec.bounds ? rec.bounds.max.y - rec.bounds.min.y : 0.2;
        place(appleScan, tx, tz, Math.max(0.16, Math.min(0.9, bh * 1.05)), tr, 0.01, ty ?? undefined);
      } else if (rec.kind === 'pie' && rec.root) {
        if (rec.root) rec.root.visible = false;
        const bh = rec.bounds ? rec.bounds.max.y - rec.bounds.min.y : 0.4;
        place(carrotCakeScan, tx, tz, Math.max(0.35, Math.min(1.8, bh * 1.02)), tr, 0.01, ty ?? undefined);
      } else if (rec.kind === 'cake' && rec.root) {
        if (rec.root) rec.root.visible = false;
        const bh = rec.bounds ? rec.bounds.max.y - rec.bounds.min.y : 0.5;
        place(chocCakeScan, tx, tz, Math.max(0.4, Math.min(2.0, bh * 1.02)), tr, 0.01, ty ?? undefined);
      }
    }
  }

  // ---- Build the instanced batches, far-LOD geometry and adaptive culling ----
  // Distance profiles (metres) for the two camera states. "Moving" thresholds
  // apply while walking/orbiting; full detail is restored shortly after the
  // camera stops. Trees/firs keep a far LOD rather than disappearing so the
  // skyline and the distant biomes stay populated.
  const DETAIL = {
    grass: { nearMoving: 20, nearIdle: 40, maxMoving: 80, maxIdle: 150 },
    fern: { nearMoving: 26, nearIdle: 48, maxMoving: 95, maxIdle: 180 },
    shrub: { nearMoving: 20, nearIdle: 30, maxMoving: 220, maxIdle: 400 },
    fir: { nearMoving: 42, nearIdle: 72, maxMoving: 420, maxIdle: 980 },
    tree: { nearMoving: 20, nearIdle: 32, maxMoving: 820, maxIdle: 1500 },
    rock: { nearMoving: 45, nearIdle: 90, maxMoving: 130, maxIdle: 280 },
    prop: { nearMoving: 42, nearIdle: 82, maxMoving: 110, maxIdle: 230 },
    // Oversized rock-candy formations are skyline landmarks: never distance-cull them.
    landmark: { nearMoving: 1e9, nearIdle: 1e9, maxMoving: 1e9, maxIdle: 1e9 },
  };
  const IDENTITY = new THREE.Matrix4();
  const lodCache = new Map();
  // Component-aware index thinning: leaf cards/twigs are connected clusters,
  // so dropping whole clusters (rather than random triangles) keeps every kept
  // leaf intact while reducing the far silhouette's triangle count.
  const makeLodGeometry = (geo, keep, key) => {
    if (!geo.index) return null;
    const cached = lodCache.get(key);
    if (cached) return cached;
    const src = geo.index.array, tris = src.length / 3, n = geo.attributes.position.count;
    const parent = new Int32Array(n);
    for (let i = 0; i < n; i++) parent[i] = i;
    const find = (x) => { while (parent[x] !== x) { parent[x] = parent[parent[x]]; x = parent[x]; } return x; };
    for (let t = 0; t < tris; t++) {
      const i = t * 3, a = find(src[i]), b = find(src[i + 1]), c = find(src[i + 2]);
      if (b !== a) parent[b] = a;
      if (c !== a) parent[c] = a;
    }
    const kept = new Map();
    const out = new src.constructor(Math.ceil(src.length * Math.min(1, keep + 0.02)) + 3);
    let o = 0;
    for (let t = 0; t < tris; t++) {
      const i = t * 3, root = find(src[i]);
      let k = kept.get(root);
      if (k === undefined) { k = ((Math.imul(root + 1, 2654435761) >>> 0) / 4294967296) < keep; kept.set(root, k); }
      if (!k) continue;
      out[o++] = src[i]; out[o++] = src[i + 1]; out[o++] = src[i + 2];
    }
    const lod = new THREE.BufferGeometry();
    for (const name in geo.attributes) lod.setAttribute(name, geo.attributes[name]);
    lod.setIndex(new THREE.BufferAttribute(out.subarray(0, o), 1));
    lod.boundingSphere = geo.boundingSphere ? geo.boundingSphere.clone() : null;
    lod.boundingBox = geo.boundingBox ? geo.boundingBox.clone() : null;
    if (!lod.boundingSphere) lod.computeBoundingSphere();
    lodCache.set(key, lod);
    return lod;
  };
  const activeBatches = [];
  for (const batch of batches.values()) {
    const { root, opts, matrices } = batch, count = matrices.length;
    if (!count) continue;
    root.updateMatrixWorld(true);
    const srcMeshes = []; root.traverse((o) => { if (o.isMesh && o.geometry) srcMeshes.push(o); });
    const recs = [];
    for (const o of srcMeshes) {
      const identity = o.matrixWorld.equals(IDENTITY);
      const geo = identity ? o.geometry : o.geometry.clone().applyMatrix4(o.matrixWorld);
      geo.computeBoundingSphere();
      const tris = (geo.index ? geo.index.count : geo.attributes.position.count) / 3;
      const full = new THREE.InstancedMesh(geo, o.material, count);
      full.name = `scan:${opts.kind || 'batch'}:full`;
      full.castShadow = opts.castShadow !== false; full.receiveShadow = opts.receiveShadow !== false;
      full.frustumCulled = false; full.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      full.count = count;
      for (let i = 0; i < count; i++) full.setMatrixAt(i, matrices[i]);
      full.instanceMatrix.needsUpdate = true; scene.add(full);
      // Foliage primitives get one or more distance LODs made by dropping whole
      // leaf/twig clusters; trunks, branches, rocks and props keep their exact
      // scan geometry at every distance. Trees use a mid and a far tier so the
      // 1.9M-triangle crown only shows at full density right beside the camera.
      const tiers = opts.tiers || (opts.lod ? [{ keep: opts.lod }] : []);
      const lodInsts = [];
      const lodEligible = tris >= 120000 || opts.kind === 'grass' || opts.kind === 'fern';
      if (tiers.length && lodEligible) {
        for (const tier of tiers) {
          const lodGeo = makeLodGeometry(geo, tier.keep, `${geo.uuid}:${tier.keep}`);
          if (!lodGeo) continue;
          const lodInst = new THREE.InstancedMesh(lodGeo, o.material, count);
          lodInst.name = `scan:${opts.kind || 'batch'}:lod`;
          lodInst.castShadow = false; lodInst.receiveShadow = opts.receiveShadow !== false;
          lodInst.frustumCulled = false; lodInst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
          lodInst.count = 0; lodInst.visible = false; scene.add(lodInst);
          lodInsts.push(lodInst);
        }
      }
      full.count = 0; full.visible = false;
      recs.push({ full, lodInsts, src: o });
    }
    const bounds = batch.bounds || boundsOf(root);
    const bc = bounds.getCenter(new THREE.Vector3()), br = bounds.getSize(new THREE.Vector3()).length() * 0.5;
    const centers = new Array(count), radii = new Float64Array(count), state = new Uint8Array(count).fill(1);
    for (let i = 0; i < count; i++) {
      const m = matrices[i];
      centers[i] = bc.clone().applyMatrix4(m);
      radii[i] = br * Math.hypot(m.elements[0], m.elements[1], m.elements[2]);
    }
    batch.recs = recs; batch.count = count; batch.centers = centers; batch.radii = radii; batch.state = state;
    batch.hasLod = recs.some((r) => r.lodInsts.length); batch.detail = DETAIL[opts.kind];
    // Upper distance for each intermediate LOD tier (the final tier is unlimited).
    batch.tierLimits = (opts.tiers || []).map((t, i) => (i < opts.tiers.length - 1 ? t : null));
    activeBatches.push(batch);
  }

  // Per-instance visibility / LOD partitioning. Casters are never culled by
  // the view frustum (so off-screen trees still cast their shadows into view);
  // non-casting grass and ferns are.
  const frustum = new THREE.Frustum(), shadowFrustum = new THREE.Frustum(), projScreen = new THREE.Matrix4(), testSphere = new THREE.Sphere();
  let shadowLight = null;
  const camPos = new THREE.Vector3();
  const refreshBatches = (camera, now, moving) => {
    camera.updateMatrixWorld();
    projScreen.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    frustum.setFromProjectionMatrix(projScreen);
    if (!shadowLight) scene.traverse((o) => { if (!shadowLight && o.isDirectionalLight && o.castShadow) shadowLight = o; });
    if (shadowLight) {
      shadowLight.shadow.updateMatrices(shadowLight);
      projScreen.multiplyMatrices(shadowLight.shadow.camera.projectionMatrix, shadowLight.shadow.camera.matrixWorldInverse);
      shadowFrustum.setFromProjectionMatrix(projScreen);
    }
    camera.getWorldPosition(camPos);
    for (const batch of activeBatches) {
      const d = batch.detail; if (!d) continue;
      const nearD = moving ? d.nearMoving : d.nearIdle, maxD = moving ? d.maxMoving : d.maxIdle;
      const { centers, radii, state, hasLod, recs, matrices, opts, tierLimits } = batch;
      const tierCount = (tierLimits && tierLimits.length) || (hasLod ? 1 : 0);
      const fullCounts = new Array(recs.length).fill(0);
      const farCounts = recs.map(() => new Array(tierCount).fill(0));
      for (let i = 0, len = batch.count; i < len; i++) {
        const c = centers[i], dist = camPos.distanceTo(c), prev = state[i];
        // Level 1 = full scan detail, level 2..n = LOD tiers, 0 = culled.
        // Hysteresis at every boundary keeps the choice stable while drifting.
        let ns = dist > maxD * (prev ? 0.96 : 0.94) ? 0 : 1;
        if (ns) {
          if (hasLod && dist > nearD * (prev >= 2 ? 0.95 : 1.05)) {
            ns = 2;
            for (let t = 0; t < tierCount - 1; t++) {
              const lim = moving ? tierLimits[t].moving : tierLimits[t].idle;
              if (dist > lim * (prev > ns ? 0.95 : 1.05)) ns++; else break;
            }
          }
        }
        if (ns) {
          testSphere.center = c; testSphere.radius = radii[i] * 1.03;
          let visible = frustum.intersectsSphere(testSphere);
          // Near-LOD casters are kept alive when they fall inside the sun's
          // shadow frustum, so off-screen trees still cast into the view.
          if (!visible && ns === 1 && opts.castShadow !== false && shadowLight) visible = shadowFrustum.intersectsSphere(testSphere);
          if (!visible) ns = 0;
        }
        state[i] = ns;
        if (!ns) continue;
        const m = matrices[i];
        if (ns === 1) {
          for (let k = 0; k < recs.length; k++) recs[k].full.setMatrixAt(fullCounts[k]++, m);
        } else {
          const tier = ns - 2;
          for (let k = 0; k < recs.length; k++) {
            const r = recs[k];
            const inst = r.lodInsts[tier];
            if (inst) inst.setMatrixAt(farCounts[k][tier]++, m); else r.full.setMatrixAt(fullCounts[k]++, m);
          }
        }
      }
      for (let k = 0; k < recs.length; k++) {
        const r = recs[k];
        r.full.count = fullCounts[k]; r.full.visible = fullCounts[k] > 0;
        if (fullCounts[k]) r.full.instanceMatrix.needsUpdate = true;
        for (let t = 0; t < r.lodInsts.length; t++) {
          const li = r.lodInsts[t], n = farCounts[k][t] || 0;
          li.count = n; li.visible = n > 0;
          if (n) li.instanceMatrix.needsUpdate = true;
        }
      }
      batch.farCounts = farCounts;
    }
  };
  // The camera/controls live on the app's debug handle, published after this
  // installer returns. Until it exists the batches render at full count.
  const lastPos = new THREE.Vector3(1e9, 1e9, 1e9), lastQuat = new THREE.Quaternion();
  let detailReady = false, lastMoveAt = 0, lastMoving = false, lastFov = 0, lastAspect = 0;
  const detailTick = (now) => {
    requestAnimationFrame(detailTick);
    const dbg = typeof window !== 'undefined' ? window.__atlasDebug : null, camera = dbg?.camera;
    if (!camera || !activeBatches.length) return;
    const m = now ?? performance.now();
    const moved = !detailReady || camera.position.distanceToSquared(lastPos) > 0.0009
      || Math.abs(camera.quaternion.dot(lastQuat)) < 0.999999 || camera.fov !== lastFov || camera.aspect !== lastAspect;
    if (moved) {
      lastMoveAt = m; lastPos.copy(camera.position); lastQuat.copy(camera.quaternion); lastFov = camera.fov; lastAspect = camera.aspect;
      detailReady = true;
    }
    const moving = m - lastMoveAt < 320;
    if (!moved && moving === lastMoving) return;
    lastMoving = moving;
    refreshBatches(camera, m, moving);
  };
  if (activeBatches.length && typeof requestAnimationFrame === 'function') requestAnimationFrame(detailTick);

  // Replace the main meadow texture stack with the scanned 2K grass-rock PBR set.
  scene.traverse((o) => {
    if (!o.isMesh || !o.material) return;
    const src = o.material.map?.image?.src || '';
    if (src.includes('grass_ground') && o.geometry?.type === 'PlaneGeometry' && o.geometry.attributes.position?.count > 50000) {
      const m = o.material;
      m.map = grassPbr.map; m.normalMap = grassPbr.nor; m.normalScale = new THREE.Vector2(1.15, 1.15);
      m.roughnessMap = grassPbr.arm; m.aoMap = grassPbr.arm; m.bumpMap = null; m.roughness = 1.0; m.needsUpdate = true;
    }
  });

  // Scanned snowfield overlay over the existing Ice snow biome, fading at its rim.
  {
    const geo = new THREE.PlaneGeometry(720, 720, 56, 56); geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position, uv = geo.attributes.uv;
    for (let i = 0; i < pos.count; i++) {
      const x = WORLD.ice.x + pos.getX(i), z = WORLD.ice.z + pos.getZ(i);
      pos.setXYZ(i, x, terrainHeight(x, z) + 0.065, z);
      uv.setXY(i, pos.getX(i) * 0.055, pos.getZ(i) * 0.055);
    }
    geo.computeVertexNormals();
    const cv = document.createElement('canvas'); cv.width = cv.height = 256; const c = cv.getContext('2d');
    const g = c.createRadialGradient(128, 128, 70, 128, 128, 127); g.addColorStop(0, '#fff'); g.addColorStop(0.72, '#fff'); g.addColorStop(1, '#000'); c.fillStyle = g; c.fillRect(0, 0, 256, 256);
    const alpha = new THREE.CanvasTexture(cv); alpha.colorSpace = THREE.NoColorSpace;
    const snowMat = new THREE.MeshPhysicalMaterial({ map: snowPbr.map, normalMap: snowPbr.nor, roughnessMap: snowPbr.arm, aoMap: snowPbr.arm, alphaMap: alpha, transparent: true, opacity: 0.97, roughness: 0.78, metalness: 0, clearcoat: 0.18, clearcoatRoughness: 0.4, envMapIntensity: 0.9, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
    snowMat.normalScale.set(1.2, 1.2); snowMat.alphaTest = 0.02;
    const snowMesh = new THREE.Mesh(geo, snowMat); snowMesh.receiveShadow = true; snowMesh.renderOrder = -1; scene.add(snowMesh);
  }
}
