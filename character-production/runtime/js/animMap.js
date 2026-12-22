// Robust clip-name resolution. Incoming GLBs may use Blender names, Mixamo
// prefixes, Ready Player Me names or numbered variants ("Wave_01", "Armature|Idle").
import { ANIMATION_ALIASES } from './config.js';

export const ANIMATION_NAMES = Object.keys(ANIMATION_ALIASES);

export function normName(value) {
  return String(value ?? '').toLowerCase().replace(/[^a-z0-9]/g, '');
}

const ALIAS_INDEX = (() => {
  const map = new Map();
  // Longer canonical names win ties on duplicate aliases.
  for (const canonical of ANIMATION_NAMES) {
    for (const alias of ANIMATION_ALIASES[canonical]) {
      const key = normName(alias);
      if (!map.has(key)) map.set(key, canonical);
    }
  }
  return map;
})();

/**
 * Resolve a raw GLB clip name to a canonical motion name.
 * @param {string} raw
 * @returns {string|null}
 */
export function canonicalClipName(raw) {
  const key = normName(raw);
  if (!key) return null;
  if (ALIAS_INDEX.has(key)) return ALIAS_INDEX.get(key);

  // Strip common exporter prefixes / suffixes and retry exact lookup.
  const stripped = key
    .replace(/^(armature|rig|mixamo|character|root|skeleton|rigify|metarig)/, '')
    .replace(/(action|animation|clip|take|baked|final|loop)$/, '');
  if (ALIAS_INDEX.has(stripped)) return ALIAS_INDEX.get(stripped);

  // Fuzzy containment, preferring the most specific alias.
  let best = null;
  let bestScore = 0;
  for (const canonical of ANIMATION_NAMES) {
    for (const alias of ANIMATION_ALIASES[canonical]) {
      const a = normName(alias);
      if (a.length < 3 || !key.includes(a)) continue;
      const score = a.length / key.length + (key.startsWith(a) ? 0.35 : 0) + (key.endsWith(a) ? 0.2 : 0);
      if (score > bestScore) { best = canonical; bestScore = score; }
    }
  }
  return best;
}

/**
 * Choose a base idle action given discovered clips. Falls back to the first
 * clip so a model with only "Guitar" still moves, then to null.
 */
export function pickIdle(discovered) {
  const available = discovered instanceof Map ? [...discovered.keys()] : Object.keys(discovered || {});
  if (available.includes('Idle')) return 'Idle';
  if (available.includes('StandUp')) return 'StandUp';
  if (available.includes('Talk')) return 'Talk';
  return available[0] || null;
}

/** One-shots return to idle; locomotion and performance clips loop while active. */
export const LOOPING_MOTIONS = new Set(['Idle', 'Walk', 'Run', 'Talk', 'Guitar', 'Dance', 'Breathing']);
export const ONE_SHOT_MOTIONS = new Set(['Turn', 'Wave', 'Point', 'CrossArms', 'Shrug', 'Nod', 'ShakeHead', 'Laugh', 'Surprise', 'StandUp', 'Cheer', 'Bow', 'Think']);
