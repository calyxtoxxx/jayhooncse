// Generic blendshape / morph-target controller.
// Discovers every morph target on the loaded GLB, folds exporter naming variants
// into canonical keys, then drives expression + viseme channels each frame.
// No Three.js import here: works with any {morphTargetDictionary,
// morphTargetInfluences} mesh and is unit-testable with plain objects.
import { EXPRESSIONS } from './config.js';

const NORMALIZED_ALIASES = {
  happy: ['happy', 'joy', 'happiness', 'joyful'],
  sad: ['sad', 'sorrow', 'sadness'],
  angry: ['angry', 'anger', 'rage', 'mad'],
  surprised: ['surprised', 'surprise', 'shock', 'shocked', 'astonished'],
  playful: ['playful', 'smirk', 'sly', 'mischief'],
  relaxed: ['relaxed', 'neutral', 'calm', 'rest'],
  smile: ['smile', 'smiling'],
  jawopen: ['jawopen', 'mouthopen', 'jawdrop', 'mouthopening'],
  blink: ['blink', 'eyeblink'],
  eyeblinkleft: ['eyeblinkleft', 'blinkleft', 'eyeblinkl', 'eyecloseleft', 'eyesclosedleft'],
  eyeblinkright: ['eyeblinkright', 'blinkright', 'eyeblinkr', 'eyecloseright', 'eyesclosedright'],
  eyesleft: ['eyesleft', 'eyelookleft', 'eyelookinleft', 'eyelookoutleft'],
  eyesright: ['eyesright', 'eyelookright', 'eyelookinright', 'eyelookoutright'],
  eyesup: ['eyesup', 'eyelookup', 'eyelookupin', 'eyelookupout'],
  eyesdown: ['eyesdown', 'eyelookdown', 'eyelookdownin', 'eyelookdownout'],
  cheekSquintLeft: ['cheeksquintleft'],
  cheekSquintRight: ['cheeksquintright'],
};

const ALIAS_TO_CANONICAL = (() => {
  const map = new Map();
  for (const [canonical, aliases] of Object.entries(NORMALIZED_ALIASES)) {
    map.set(canonical.toLowerCase(), canonical);
    for (const a of aliases) if (!map.has(a)) map.set(a, canonical);
  }
  return map;
})();

/** Fold a raw morph name (e.g. "viseme_AA", "mouthSmileLeft") to a lookup key. */
export function canonicalMorphKey(raw) {
  const n = String(raw ?? '').toLowerCase().replace(/[^a-z0-9]/g, '');
  if (!n) return '';
  if (n.startsWith('viseme')) {
    // viseme_PP -> visemepp, viseme_AA -> visemeaa, viseme_kk -> visemekk
    return n;
  }
  if (n.startsWith('mouth') || n.startsWith('brow') || n.startsWith('eye') || n.startsWith('cheek') || n.startsWith('nose') || n.startsWith('tongue')) {
    // Keep the normalized ARKit-style name; a few broad names still fold.
    const direct = NORMALIZED_ALIASES[n];
    if (direct) return n;
    return n;
  }
  return ALIAS_TO_CANONICAL.get(n) || n;
}

/** Per-viseme contributions. If the GLB exposes only a subset, only those
 * channels are driven; `jawopen` is the universal fallback mouth shape. */
export const VISEME_SHAPES = {
  AA: { visemeaa: 1, jawopen: 0.72, mouthlowerdownleft: 0.22, mouthlowerdownright: 0.22 },
  E: { visemee: 1, jawopen: 0.32, mouthstretchleft: 0.28, mouthstretchright: 0.28, mouthwide: 0.45 },
  I: { visemei: 1, jawopen: 0.18, mouthsmileleft: 0.3, mouthsmileright: 0.3, mouthwide: 0.3, mouthsmile: 0.2 },
  O: { visemeo: 1, jawopen: 0.56, mouthfunnel: 0.32, mouthround: 0.55 },
  U: { visemeu: 1, jawopen: 0.28, mouthpucker: 0.52, mouthfunnel: 0.34, mouthround: 0.35 },
  PP: { visemepp: 1, jawopen: 0.02, mouthclose: 0.28 },
  FF: { visemeff: 0.9, jawopen: 0.05, mouthrolllower: 0.24 },
  TH: { visemeth: 0.9, jawopen: 0.12 },
  DD: { visemedd: 0.9, jawopen: 0.16 },
  KK: { visemekk: 0.9, jawopen: 0.18 },
  CH: { visemech: 0.9, jawopen: 0.12, mouthfunnel: 0.15 },
  SS: { visemess: 0.85, jawopen: 0.06 },
  NN: { visemenn: 0.85, jawopen: 0.12 },
  RR: { visemerr: 0.8, jawopen: 0.14 },
};
const REST = 'rest';

/** Collect morph target channels from a scene graph. */
export function discoverMorphTargets(root) {
  const channels = new Map();
  const rawNames = [];
  let meshCount = 0;
  root?.traverse?.((mesh) => {
    const dict = mesh.morphTargetDictionary;
    const infl = mesh.morphTargetInfluences;
    if (!dict || !infl) return;
    meshCount++;
    for (const [rawName, index] of Object.entries(dict)) {
      rawNames.push(rawName);
      const key = canonicalMorphKey(rawName);
      if (!channels.has(key)) channels.set(key, []);
      channels.get(key).push({ mesh, index, rawName });
    }
  });
  return { channels, rawNames, meshCount };
}

export class MorphController {
  constructor(root = null) {
    this.channels = new Map();
    this.rawNames = [];
    this.meshCount = 0;
    this.current = new Map();
    this.expressionWeights = {};
    this.visemeWeights = {};
    this.autoBlink = true;
    // Expression-only gain. Visemes, jawOpen and blink remain at full strength;
    // single-shell reconstruction rigs may need softer authored expressions.
    this.expressionGain = 1.0;
    this.blinkClock = 0;
    this.nextBlinkAt = 2.2 + Math.random() * 2.4;
    this.blinkValue = 0;
    this.lastApplied = 0;
    this.lastTargets = new Map();
    this.eyeSway = null; // {left, right, up, down} extra targets, set by stage
    if (root) this.discover(root);
  }

  discover(root) {
    const found = discoverMorphTargets(root);
    this.channels = found.channels;
    this.rawNames = found.rawNames;
    this.meshCount = found.meshCount;
    // Start from a neutral face.
    for (const entries of this.channels.values()) {
      for (const e of entries) e.mesh.morphTargetInfluences[e.index] = 0;
    }
    this.current.clear();
    return this;
  }

  get hasMorphs() { return this.channels.size > 0; }
  get targetCount() { return this.rawNames.length; }

  has(key) { return this.channels.has(key); }

  /** Quick capability list for diagnostics. */
  capabilities() {
    return {
      hasMorphs: this.hasMorphs,
      targetCount: this.targetCount,
      meshCount: this.meshCount,
      keys: [...this.channels.keys()].sort(),
      rawNames: [...this.rawNames],
    };
  }

  setExpressionWeights(weights) { this.expressionWeights = weights || {}; }
  setVisemeWeights(weights) { this.visemeWeights = weights || {}; }

  /** Set viseme weights from a viseme code + strength (from visemes.js). */
  setActiveViseme(viseme, strength = 0) {
    const target = {};
    if (viseme && VISEME_SHAPES[viseme] && strength > 0) {
      for (const [k, w] of Object.entries(VISEME_SHAPES[viseme])) target[k] = w * strength;
    }
    this.visemeWeights = target;
  }

  setEyeSway({ left = 0, right = 0, up = 0, down = 0 } = {}) {
    this.eyeSway = { left, right, up, down };
  }

  /**
   * Build the target map for this frame. Contribution = max (not sum) so a
   * smile from an expression and a vowel from speech don't overdrive a channel.
   */
  computeTargets() {
    const target = new Map();
    const raise = (key, value) => {
      if (!this.channels.has(key)) return;
      const v = Math.min(1.5, Math.max(0, value));
      if (v > (target.get(key) || 0)) target.set(key, v);
    };
    for (const [name, weight] of Object.entries(this.expressionWeights)) {
      if (!weight || weight < 0.001) continue;
      const ex = EXPRESSIONS[name];
      if (!ex) continue;
      for (const [mkey, mweight] of Object.entries(ex.morphs)) raise(mkey.toLowerCase(), mweight * weight * this.expressionGain);
    }
    for (const [key, value] of Object.entries(this.visemeWeights)) raise(key, value);
    if (this.eyeSway) {
      // Small, life-like gaze offsets; autoBlink still owns the lids.
      for (const [k, w] of Object.entries(this.eyeSway)) if (w) raise(k, w);
    }
    if (this.blinkValue > 0.001) {
      for (const k of ['blink', 'eyeblinkleft', 'eyeblinkright', 'eyesclosedleft', 'eyesclosedright', 'eyecloseleft', 'eyecloseright']) raise(k, this.blinkValue);
    }
    return target;
  }

  update(dt) {
    const step = Math.min(Math.max(dt, 0), 0.1);
    // Idle blinking: quick close (65ms), short hold, slightly slower open.
    if (this.autoBlink) {
      this.blinkClock += step;
      if (this.blinkClock >= this.nextBlinkAt) {
        const t = this.blinkClock - this.nextBlinkAt;
        if (t < 0.07) this.blinkValue = t / 0.07;
        else if (t < 0.13) this.blinkValue = 1;
        else if (t < 0.27) this.blinkValue = 1 - (t - 0.13) / 0.14;
        else { this.blinkValue = 0; this.blinkClock = 0; this.nextBlinkAt = 2.2 + Math.random() * 3.4; }
      } else {
        this.blinkValue = 0;
      }
    } else {
      this.blinkValue = 0;
    }

    const targets = this.computeTargets();
    this.lastTargets = targets;
    let applied = 0;
    for (const [key, entries] of this.channels) {
      const target = targets.get(key) || 0;
      const current = this.current.get(key) || 0;
      // Visemes need to snap quickly; expressions can ease in more gently.
      const rate = key.startsWith('viseme') || key === 'jawopen' || key === 'blink' ? 26 : 9;
      const next = current + (target - current) * (1 - Math.exp(-rate * step));
      const settled = Math.abs(target - next) < 0.0015 ? target : next;
      this.current.set(key, settled);
      for (const e of entries) {
        const influence = Math.min(1, Math.max(0, settled));
        // Some exporters expose the same target on several primitives; write
        // all of them so the face stays coherent.
        e.mesh.morphTargetInfluences[e.index] = influence;
        if (influence > 0.01) applied++;
      }
    }
    this.lastApplied = applied;
    return applied;
  }

  /** Snap all influences back to zero (used on reload / teardown). */
  reset() {
    for (const entries of this.channels.values()) for (const e of entries) e.mesh.morphTargetInfluences[e.index] = 0;
    this.current.clear();
    this.visemeWeights = {};
    this.expressionWeights = {};
  }
}
