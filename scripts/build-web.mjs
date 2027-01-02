#!/usr/bin/env node
// Build the Atlas world static site into dist/ for Cloudflare Workers Builds.
// Stages runtime assets from atlas/assets, installs three, and copies the
// runtime tree (no qa/reports/tools) into dist/.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync, execSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const WEB = path.join(ROOT, 'atlas', 'web');
const DIST = path.join(ROOT, 'dist');

execSync('npm ci', { cwd: WEB, stdio: 'inherit' });
execFileSync(process.execPath, ['stage-assets.mjs'], { cwd: WEB, stdio: 'inherit' });

fs.rmSync(DIST, { recursive: true, force: true });
fs.mkdirSync(DIST, { recursive: true });

for (const f of ['index.html', 'favicon.svg', 'app.js', 'scanned-upgrade.js']) {
  fs.copyFileSync(path.join(WEB, f), path.join(DIST, f));
}
for (const d of ['core', 'world', 'characters', 'controls', 'interface', 'assets']) {
  fs.cpSync(path.join(WEB, d), path.join(DIST, d), { recursive: true });
}
fs.cpSync(path.join(WEB, 'node_modules', 'three'), path.join(DIST, 'node_modules', 'three'), { recursive: true });

let files = 0, bytes = 0;
const walk = (p) => {
  for (const e of fs.readdirSync(p, { withFileTypes: true })) {
    const full = path.join(p, e.name);
    if (e.isDirectory()) walk(full);
    else { files++; bytes += fs.statSync(full).size; }
  }
};
walk(DIST);
console.log('built dist/: ' + files + ' files, ' + (bytes / 1048576).toFixed(1) + ' MB');
