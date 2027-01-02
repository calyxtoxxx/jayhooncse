#!/usr/bin/env node
// Reproducible repository inventory generated from actual Git tree data.
// Usage: node scripts/repo-inventory.mjs [--base <ref>] [--head <ref>] [--out <file>]
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const repoRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const arg = (name, fallback) => { const i = args.indexOf(name); return i >= 0 && args[i + 1] ? args[i + 1] : fallback; };
const baseRef = arg('--base', 'main');
const headRef = arg('--head', 'HEAD');
const outFile = arg('--out', path.join(repoRoot, 'inventory.md'));
const git = (a, opts = {}) => execFileSync('git', a, { cwd: repoRoot, maxBuffer: 256 * 1024 * 1024, ...opts });
const resolve = (ref) => git(['rev-parse', ref], { encoding: 'utf8' }).trim();

function tree(ref) {
  const buf = git(['ls-tree', '-r', '-l', '-z', ref]);
  const entries = [];
  for (const rec of buf.toString('utf8').split('\0')) {
    if (!rec) continue;
    const tab = rec.indexOf('\t');
    const meta = rec.slice(0, tab).split(/\s+/);
    const p = rec.slice(tab + 1);
    entries.push({ mode: meta[0], type: meta[1], sha: meta[2], size: Number(meta[3]) || 0, path: p });
  }
  return entries;
}

function summarize(entries) {
  const byTop = new Map(), byExt = new Map();
  let bytes = 0;
  for (const e of entries) {
    bytes += e.size;
    const top = e.path.includes('/') ? e.path.split('/')[0] : '(root)';
    byTop.set(top, (byTop.get(top) || 0) + 1);
    const ext = path.extname(e.path).toLowerCase() || '(none)';
    byExt.set(ext, (byExt.get(ext) || 0) + 1);
  }
  return { count: entries.length, bytes, byTop, byExt };
}

function duplicateGroups(entries) {
  const bySha = new Map();
  for (const e of entries) { if (e.type !== 'blob') continue; if (!bySha.has(e.sha)) bySha.set(e.sha, []); bySha.get(e.sha).push(e.path); }
  return [...bySha.entries()].filter(([, paths]) => paths.length > 1).map(([sha, paths]) => ({ sha, paths: paths.sort() }));
}

function diffStatus(base, head) {
  const buf = git(['diff', '--name-status', '-z', '--no-renames', base, head]);
  const parts = buf.toString('utf8').split('\0').filter(Boolean);
  const out = { added: [], removed: [], modified: [] };
  for (let i = 0; i < parts.length; i += 2) {
    const status = parts[i][0], p = parts[i + 1];
    if (status === 'A') out.added.push(p); else if (status === 'D') out.removed.push(p); else out.modified.push(p);
  }
  return out;
}

const baseSha = resolve(baseRef);
const headSha = resolve(headRef);
const baseEntries = tree(baseSha);
const headEntries = tree(headSha);
const base = summarize(baseEntries);
const head = summarize(headEntries);
const baseDup = duplicateGroups(baseEntries);
const headDup = duplicateGroups(headEntries);
const diff = diffStatus(baseSha, headSha);
const fmt = (n) => n.toLocaleString('en-US');
const townhouse = (dups) => dups.filter((d) => d.paths.some((p) => /Phase2_CandyTownhouse[ABCD]\.blend$/.test(p)) && d.paths.every((p) => p.endsWith('.blend')));
const blendDup = (dups) => dups.filter((d) => d.paths.some((p) => p.toLowerCase().endsWith('.blend')));

const lines = [];
const p = (s = '') => lines.push(s);
p('# Repository inventory');
p();
p(`Generated: ${new Date().toISOString().slice(0, 10)} by \`scripts/repo-inventory.mjs\``);
p();
p('This file is generated from the local Git trees; do not edit the numbers by hand.');
p();
p('## Revisions');
p();
p(`- Baseline (\`${baseRef}\`): \`${baseSha}\``);
p(`- Current (\`${headRef}\` at generation time): \`${headSha}\``);
p();
p('This inventory is committed on top of the revision above; regenerate after any commit with `node scripts/repo-inventory.mjs`.');
p();
p('## Totals');
p();
p('| Metric | Baseline | Current | Change |');
p('|---|---:|---:|---:|');
p(`| Tracked files | ${fmt(base.count)} | ${fmt(head.count)} | ${fmt(head.count - base.count)} |`);
p(`| Tracked blob bytes | ${fmt(base.bytes)} | ${fmt(head.bytes)} | ${fmt(head.bytes - base.bytes)} |`);
p(`| Net change | | | ${fmt(head.count - base.count)} files, ${fmt(head.bytes - base.bytes)} bytes |`);
p();
const fileDelta = base.count - head.count, byteDelta = base.bytes - head.bytes;
p(`Tracked files ${fileDelta >= 0 ? 'decreased' : 'increased'} by ${fmt(Math.abs(fileDelta))}; tracked blob bytes ${byteDelta >= 0 ? 'decreased' : 'increased'} by ${fmt(Math.abs(byteDelta))}${byteDelta < 0 ? ' (the restored historical character-production archive adds more bytes than the removed duplicate/unused files)' : ''}.`);
p();
p('## Top-level directories (current)');
p();
p('| Directory | Files |');
p('|---|---:|');
for (const [k, v] of [...head.byTop.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))) p(`| \`${k}\` | ${fmt(v)} |`);
p();
p('## File extensions (current)');
p();
p('| Extension | Files |');
p('|---|---:|');
for (const [k, v] of [...head.byExt.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))) p(`| \`${k}\` | ${fmt(v)} |`);
p();
p('## Exact duplicate files (identical Git blob SHA)');
p();
p(`- Baseline: ${baseDup.length} duplicate group(s) covering ${baseDup.reduce((n, d) => n + d.paths.length - 1, 0)} redundant file(s).`);
p(`- Current: ${headDup.length} duplicate group(s) covering ${headDup.reduce((n, d) => n + d.paths.length - 1, 0)} redundant file(s).`);
p();
p('### Duplicate Blender files (baseline)');
p();
if (blendDup(baseDup).length === 0) p('- None.');
for (const d of blendDup(baseDup)) p(`- ${d.paths.map((x) => `\`${x}\``).join(' <-> ')}`);
p();
p('### Known duplicate Candy Townhouse sources (baseline)');
p();
const th = townhouse(baseDup);
if (th.length === 0) p('- None remain in this baseline.');
for (const d of th) p(`- ${d.paths.map((x) => `\`${x}\``).join(' <-> ')}`);
p();
p('### Duplicate Blender files (current)');
p();
if (blendDup(headDup).length === 0) p('- None.');
for (const d of blendDup(headDup)) p(`- ${d.paths.map((x) => `\`${x}\``).join(' <-> ')}`);
p();
p('## Branch comparison');
p();
p(`Comparing \`${baseRef}\` (${baseSha}) to \`${headRef}\` (${headSha}): ${diff.added.length} added, ${diff.removed.length} removed, ${diff.modified.length} modified.`);
p();
p('### Added files');
p();
if (!diff.added.length) p('- None.');
for (const f of diff.added) p(`- \`${f}\``);
p();
p('### Removed files');
p();
if (!diff.removed.length) p('- None.');
for (const f of diff.removed) p(`- \`${f}\``);
p();
p('### Modified files');
p();
if (!diff.modified.length) p('- None.');
for (const f of diff.modified) p(`- \`${f}\``);
p();
p('## Repository directories');
p();
for (const [k, desc] of [
  ['atlas/web', 'Primary Three.js runtime (index.html, app.js entry, ES modules, staging script, QA).'],
  ['atlas/assets', 'Authoritative runtime asset sources; stage-assets copies selected models, textures, Kenney assets and characters from here.'],
  ['atlas/web/assets', 'Mixed tracked and staged runtime assets: committed photoreal models/textures and HDR content coexist with generated copies. The .gitignore rule excludes new untracked files only; it does not untrack committed files.'],
  ['atlas/benchmark', 'Blender source files, authored models, generation scripts and validation.'],
  ['atlas/research', 'Research material, reference images and HDR sources.'],
  ['archive/character-production', 'Historical Flow and Blender character-production material recovered from 8acb58e.'],
  ['archive/bevy-prototype', 'Previous Bevy/Rust implementation, archived unchanged.'],
  ['visual-direction', 'Visual references and art direction.'],
  ['adventure-time-3d', 'Character and world reference material.'],
  ['comfy-tatami', 'Workflow and related production material.'],
  ['scripts', 'Repository maintenance scripts, including this inventory generator.'],
  ['atlas/qa-cleanup', 'Before/after cleanup screenshots (baseline 2d65f6f vs cleanup branch).'],
]) p(`- \`${k}/\` — ${desc}`);
p();

fs.writeFileSync(outFile, lines.join('\n'));
console.log(`Wrote ${outFile}: baseline ${base.count} files / ${base.bytes} bytes; current ${head.count} files / ${head.bytes} bytes; ${baseDup.length}->${headDup.length} duplicate groups; diff ${diff.added.length} added / ${diff.removed.length} removed / ${diff.modified.length} modified.`);
