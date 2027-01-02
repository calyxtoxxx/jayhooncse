// Reproducible QA entry point. Starts its own static server for every step, so
// it does not depend on the preview server being up on any particular port.
// Runs: world audit, resident smoke, traversal audit, phase2 audit, phase3 audit,
// phase4 audit, then inspection capture unless --no-shots is passed.
// Usage (from atlas/web):  node qa/run-all.mjs [--no-shots]
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const node = process.execPath;
const steps = [
  ['world-audit', 'run-world-audit.mjs'],
  ['resident-smoke', 'run-resident-smoke.mjs'],
  ['traversal-audit', 'run-traversal-audit.mjs'],
  ['phase2-audit', 'run-phase2-audit.mjs'],
  ['phase3-audit', 'run-phase3-audit.mjs'],
  ['phase4-audit', 'run-phase4-audit.mjs'],
];
if (!process.argv.includes('--no-shots')) steps.push(['inspection-capture', 'capture-inspection.mjs']);
let failed = false;
for (const [name, file] of steps) {
  console.log(`\n=== ${name} ===`);
  const r = spawnSync(node, [path.join(__dirname, file)], { cwd: path.resolve(__dirname, '..'), stdio: 'inherit', env: process.env });
  if (r.status !== 0) { failed = true; console.error(`${name} exited with ${r.status}`); }
}
console.log(failed ? '\nQA: failures present; inspect reports/current/*.md' : '\nQA: all automated checks passed');
process.exitCode = failed ? 1 : 0;
