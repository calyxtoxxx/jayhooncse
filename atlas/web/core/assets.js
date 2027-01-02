import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { detailMaps, renderer, scene, waterMaterial } from '../core/scene.js';
import {
  PHASE2_BRIDGES, addAssetSurface, addBoxCollider, addCircleCollider, clearPlacement,
  colliders, computeWorldBounds, envRegister, footprintFromLocal, mulberry32, percentile,
  registerWalkableSurface, rnd, rr, sampleTerrainFootprint, smooth, surfaceWorldPoint,
  terrainHeight, zoneAt,
} from '../world/terrain.js';

const loader = new GLTFLoader();
const draco = new DRACOLoader();
draco.setDecoderPath(new URL('../node_modules/three/examples/jsm/libs/draco/gltf/', import.meta.url).href);
loader.setDRACOLoader(draco);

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


export {
  MODELS,
  KIT,
  MANIFEST,
  missingAssets,
  loadModels,
  celify,
  getAssetInfo,
  GLB_PROFILES,
  registerGLBRoot,
  placeGLB,
  place,
  placeOnAssetSurface,
  getAssetStats,
  phase2GroundTexture,
  addTerrainRibbon,
  addTerrainPool,
  plantAuthoredFirs,
  addInstancedAuthored,
  registerPhase2GLB,
  registerPhase2Bridge,
  PHASE2_COTTAGE_KEYS,
  PHASE2_CANDY_TOWNHOUSES,
  phase2TemplateClone,
  phase2CottageAt,
};
