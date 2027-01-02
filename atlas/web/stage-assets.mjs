#!/usr/bin/env node
// Stage the web world's gitignored asset folder from the repo's tracked assets.
//
// Usage (from anywhere):
//   node atlas/web/stage-assets.mjs
//   node atlas/web/stage-assets.mjs --check   # report only, change nothing
//
// Hero models and benchmark GLBs are tracked in atlas/assets/. The HDR sky is
// tracked at atlas/web/assets/textures/hdri/ and preserved in place by staging;
// the app falls back to a painted sky if it is absent.

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const webDir = path.dirname(fileURLToPath(import.meta.url));
const atlasDir = path.dirname(webDir);
const assetsDir = path.join(atlasDir, 'assets');
const destDir = path.join(webDir, 'assets');
const checkOnly = process.argv.includes('--check');

const textures = [
  'grass_ground/diffuse.jpg',
  'grass_ground/normal.jpg',
  'grass_ground/arm.jpg',
  'leafy_grass/diffuse.jpg',
];

// Four tree GLBs were never staged into assets/free/kenney, but they are in the
// full Kenney packs. Put them where the web MANIFEST expects them.
const treeExtras = [
  ['free/packs/kenney/fantasy-town-kit/Models/GLB format/tree.glb', 'kenney/fantasy-town-kit/tree.glb'],
  ['free/packs/kenney/fantasy-town-kit/Models/GLB format/tree-high.glb', 'kenney/fantasy-town-kit/tree-high.glb'],
  ['free/packs/kenney/fantasy-town-kit/Models/GLB format/tree-crooked.glb', 'kenney/fantasy-town-kit/tree-crooked.glb'],
  ['free/packs/kenney/fantasy-town-kit/Models/GLB format/tree-high-round.glb', 'kenney/fantasy-town-kit/tree-high-round.glb'],
  ['free/packs/kenney/nature-kit/Models/GLTF format/tree_default.glb', 'kenney/nature-kit/tree_default.glb'],
];

// If the hero models are restored later, stage them too. They live outside git
// (atlas/assets/models/ is ignored) and are currently absent from this clone.
const heroModels = ['treehouse.glb', 'gnarled_tree.glb'];

function removeEntry(p) {
  let st;
  try { st = fs.lstatSync(p); } catch (e) { if (e.code === 'ENOENT') return; throw e; }
  if (st.isSymbolicLink()) fs.unlinkSync(p);        // includes Windows junctions
  else if (st.isDirectory()) fs.rmSync(p, { recursive: true, force: true });
  else fs.unlinkSync(p);
}

function verify() {
  const srcs = ['core/scene.js', 'core/assets.js', 'world/terrain.js', 'characters/residents.js', 'scanned-upgrade.js']
    .map(f => fs.readFileSync(path.join(webDir, f), 'utf8')).join('\n');
  const wanted = [...new Set([...srcs.matchAll(/'(assets\/(?:models|kenney|characters|textures)\/[^']+)'/g)].map((m) => m[1]))];
  const hdr = wanted.filter((rel) => rel.includes('/hdri/'));
  const missing = wanted.filter((rel) => !fs.existsSync(path.join(webDir, rel)));
  const requiredMissing = missing.filter((rel) => !hdr.includes(rel));
  const texturesMissing = textures.filter((rel) => !fs.existsSync(path.join(destDir, 'textures', rel)));
  console.log(`MANIFEST: ${wanted.length - missing.length}/${wanted.length} files present`);
  if (requiredMissing.length) console.log('MISSING REQUIRED:\n  ' + requiredMissing.join('\n  '));
  if (texturesMissing.length) console.log('MISSING TEXTURES:\n  ' + texturesMissing.join('\n  '));
  if (hdr.some((rel) => !fs.existsSync(path.join(webDir, rel)))) console.log('HDR sky absent (painted fallback will be used):\n  ' + hdr.join('\n  '));
  if (!requiredMissing.length && !texturesMissing.length) console.log('All required web assets are staged.');
  return requiredMissing.length + texturesMissing.length;
}

if (!checkOnly) {
  fs.mkdirSync(destDir, { recursive: true });

  // Replace any old links/copies with a fresh plain copy, then overlay the packs.
  removeEntry(path.join(destDir, 'kenney'));
  // Keep destDir/textures in place: the tracked HDR sky lives under
  // assets/textures/hdri and must not be wiped by a re-stage. The adventure
  // textures below are simply overwritten in place.
  fs.cpSync(path.join(assetsDir, 'free', 'kenney'), path.join(destDir, 'kenney'), { recursive: true });
  for (const [from, to] of treeExtras) {
    fs.mkdirSync(path.dirname(path.join(destDir, to)), { recursive: true });
    fs.copyFileSync(path.join(assetsDir, from), path.join(destDir, to));
  }
  for (const rel of textures) {
    const dst = path.join(destDir, 'textures', rel);
    fs.mkdirSync(path.dirname(dst), { recursive: true });
    fs.copyFileSync(path.join(assetsDir, 'textures', 'adventure', rel), dst);
  }
  for (const name of heroModels) {
    const src = path.join(assetsDir, 'models', name);
    if (!fs.existsSync(src)) continue;
    const dst = path.join(destDir, 'models', name);
    fs.mkdirSync(path.dirname(dst), { recursive: true });
    fs.copyFileSync(src, dst);
  }
  // Authored benchmark buildings (sources/scripts in atlas/benchmark/, exports
  // cached locally in atlas/assets/models/benchmarks/).
  const benchSrc = path.join(assetsDir, 'models', 'benchmarks');
  const benchDst = path.join(destDir, 'models', 'benchmarks');
  if (fs.existsSync(benchSrc)) {
    fs.mkdirSync(benchDst, { recursive: true });
    for (const f of fs.readdirSync(benchSrc)) {
      if (f.toLowerCase().endsWith('.glb')) fs.copyFileSync(path.join(benchSrc, f), path.join(benchDst, f));
    }
  }
  // In-world fireside residents (Marshall Lee / Jay and Prince Gumball /
  // Sunghoon): web-ready 3D model GLBs plus the old cutout WebPs kept as a
  // load fallback.
  const charSrc = path.join(assetsDir, 'characters');
  const charDst = path.join(destDir, 'characters');
  if (fs.existsSync(charSrc)) {
    fs.mkdirSync(charDst, { recursive: true });
    for (const f of fs.readdirSync(charSrc)) {
      if (/\.(webp|png|jpg|glb)$/i.test(f)) fs.copyFileSync(path.join(charSrc, f), path.join(charDst, f));
    }
  }
  console.log('Staged recoverable assets into ' + destDir);
}

process.exitCode = verify() ? 1 : 0;
