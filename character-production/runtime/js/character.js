// A studio performer: loads a GLB, discovers its clips/bones/morph targets,
// runs native AnimationMixer clips where available and a layered, character-
// space procedural pose system where a clip is missing or as an expressive
// overlay. No animation names are hard-required.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { canonicalClipName, pickIdle, ANIMATION_NAMES } from './animMap.js';
import { MorphController } from './morphs.js';
import { CHARACTERS, EXPRESSIONS, ANIMATION_ALIASES } from './config.js';
import { normName } from './animMap.js';

const TARGET_HEIGHT = 1.84;
const AXES = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 1, 0), z: new THREE.Vector3(0, 0, 1) };

const BONE_ALIASES = {
  pelvis: ['pelvis', 'hips', 'hip'],
  spine: ['spine', 'spine1', 'spine01', 'lower spine'],
  chest: ['chest', 'spine2', 'spine02', 'upperchest'],
  neck: ['neck', 'neck1'],
  head: ['head'],
  jaw: ['jaw', 'chin'],
  upperArmL: ['upperarml', 'leftupperarm', 'upperarmleft', 'leftarm', 'arml', 'upperarml'],
  upperArmR: ['upperarmr', 'rightupperarm', 'upperarmright', 'rightarm', 'armr'],
  forearmL: ['forearml', 'leftforearm', 'forearmleft', 'lowerarml', 'leftlowerarm', 'lowerarmleft'],
  forearmR: ['forearmr', 'rightforearm', 'forearmright', 'lowerarmr', 'rightlowerarm', 'lowerarmright'],
  handL: ['handl', 'lefthand', 'handleft'],
  handR: ['handr', 'righthand', 'handright'],
  thighL: ['thighl', 'leftthigh', 'thighleft', 'upperlegl', 'leftupperleg', 'upperlegleft', 'legl', 'leftleg'],
  thighR: ['thighr', 'rightthigh', 'thighright', 'upperlegr', 'rightupperleg', 'upperlegright', 'legr', 'rightleg'],
  shinL: ['shinl', 'leftshin', 'shinleft', 'calfl', 'leftcalf', 'calfleft', 'lowerlegl', 'leftlowerleg', 'lowerlegleft'],
  shinR: ['shinr', 'rightshin', 'shinright', 'calfr', 'rightcalf', 'calfright', 'lowerlegr', 'rightlowerleg', 'lowerlegright'],
  footL: ['footl', 'leftfoot', 'footleft'],
  footR: ['footr', 'rightfoot', 'footright'],
};
const ARM_ROLES = ['upperArmL', 'forearmL', 'handL', 'upperArmR', 'forearmR', 'handR'];
const LEG_ROLES = ['thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR'];

function smooth01(x) { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); }
function wrapAngle(a) { while (a > Math.PI) a -= Math.PI * 2; while (a < -Math.PI) a += Math.PI * 2; return a; }
function lerpAngle(a, b, t) { return a + wrapAngle(b - a) * t; }
function pulse(t, start, length, attack = 0.15, release = 0.25) {
  if (t < start || t > start + length) return 0;
  const u = t - start;
  return smooth01(u / attack) * smooth01((length - u) / release);
}
function envelope(t, duration, attack = 0.24, release = 0.32) {
  return smooth01(t / attack) * smooth01((duration - t) / release);
}

function makeBlobTexture() {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(64, 64, 2, 64, 64, 62);
  g.addColorStop(0, 'rgba(0,0,0,0.72)');
  g.addColorStop(0.55, 'rgba(0,0,0,0.34)');
  g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(c);
}

// ---------------------------------------------------------------------------
// Procedural gesture library. Arm angles are ABSOLUTE directions in character
// space (0 = arm hanging down, positive `out` = raised sideways, `fwd` = raised
// toward +Z) so the same numbers work for A-pose, T-pose or arms-down rigs.
// Each pose returns ops + bob. Ops are character-space world-axis rotations.
// ---------------------------------------------------------------------------
const arm = (side, out = 0.1, fwd = 0.03, foreBend = 0, foreOut = 0, handBend = 0) => [
  { arm: side, out, fwd }, { fore: side, bend: foreBend, out: foreOut, hand: handBend },
];

const PROC = {
  Wave: {
    duration: 2.5, attack: 0.26, release: 0.3,
    pose(t, d, w) {
      const e = envelope(t, d, 0.26, 0.3);
      const wave = Math.sin(t * 9.2) * (0.22 + 0.12 * smooth01((t - 0.25) / 1.6));
      return {
        bob: 0.012 * Math.abs(Math.sin(t * 4.6)) * e,
        ops: [
          ...arm('R', 2.32 + wave * 0.55, 0.28, 0, 0.42 + wave * 0.9, 0.1 * Math.sin(t * 9.2)),
          ...arm('L', 0.14, 0.06 + 0.12 * e, -0.18 * e),
          { role: 'chest', axis: 'z', angle: -0.06 * e + wave * 0.07 },
          { role: 'chest', axis: 'y', angle: 0.08 * e },
          { role: 'head', axis: 'z', angle: 0.11 * e + wave * 0.05 },
          { role: 'head', axis: 'x', angle: -0.04 * e },
          { role: 'pelvis', axis: 'z', angle: 0.02 * e },
        ],
      };
    },
  },
  Point: {
    duration: 1.85, attack: 0.22, release: 0.3,
    pose(t, d) {
      const e = envelope(t, d, 0.22, 0.3);
      const jab = Math.sin(Math.max(0, t - 0.3) * 6.0) * 0.05 * e;
      return {
        bob: 0, ops: [
          ...arm('R', 0.52, 1.32 + jab, 0.04, 0, 0),
          ...arm('L', 0.16, 0.05, -0.25 * e),
          { role: 'chest', axis: 'y', angle: 0.16 * e },
          { role: 'chest', axis: 'x', angle: 0.05 * e },
          { role: 'head', axis: 'y', angle: -0.12 * e },
          { role: 'head', axis: 'x', angle: -0.03 * e + 0.05 * e * Math.sin(t * 6.5) },
        ],
      };
    },
  },
  CrossArms: {
    duration: 2.9, attack: 0.3, release: 0.38,
    pose(t, d) {
      const e = envelope(t, d, 0.3, 0.38);
      const breathe = Math.sin(t * 2.1) * 0.015 * e;
      return {
        bob: breathe * 0.4, ops: [
          ...arm('L', 0.5, 0.95 + breathe, -0.35, 0.25, 0),
          ...arm('R', 0.5, 0.95 + breathe, -0.35, 0.25, 0),
          { role: 'forearmL', axis: 'z', angle: -0.95 * e },
          { role: 'forearmR', axis: 'z', angle: 0.95 * e },
          { role: 'upperArmL', axis: 'z', angle: 0.32 * e },
          { role: 'upperArmR', axis: 'z', angle: -0.32 * e },
          { role: 'chest', axis: 'x', angle: -0.035 * e },
          { role: 'head', axis: 'z', angle: 0.06 * e * Math.sin(t * 1.9) },
          { role: 'head', axis: 'x', angle: -0.06 * e },
        ],
      };
    },
  },
  Shrug: {
    duration: 1.9, attack: 0.22, release: 0.34,
    pose(t, d) {
      const e = envelope(t, d, 0.22, 0.34);
      const bounce = Math.sin(t * 6.0) * 0.025 * e;
      return {
        bob: bounce, ops: [
          ...arm('L', 0.58, 0.28, -0.45, 0, 0),
          ...arm('R', 0.58, 0.28, -0.45, 0, 0),
          { role: 'forearmL', axis: 'x', angle: -0.95 * e },
          { role: 'forearmR', axis: 'x', angle: -0.95 * e },
          { role: 'forearmL', axis: 'z', angle: 0.45 * e },
          { role: 'forearmR', axis: 'z', angle: -0.45 * e },
          { role: 'chest', axis: 'x', angle: -0.04 * e },
          { role: 'head', axis: 'x', angle: 0.07 * e },
          { role: 'head', axis: 'z', angle: 0.15 * e },
        ],
      };
    },
  },
  Nod: {
    duration: 1.45, attack: 0.16, release: 0.25,
    pose(t, d) {
      const e = envelope(t, d, 0.16, 0.25);
      const nod = Math.sin(Math.min(1, Math.max(0, (t - 0.12) / (d - 0.35))) * Math.PI * 4 - Math.PI / 2) * 0.5 + 0.5;
      return {
        bob: 0, ops: [
          { role: 'head', axis: 'x', angle: 0.34 * nod * e },
          { role: 'neck', axis: 'x', angle: 0.1 * nod * e },
          { role: 'chest', axis: 'x', angle: 0.035 * nod * e },
          ...arm('R', 0.12, 0.08, -0.22 * e),
          ...arm('L', 0.12, 0.08, -0.22 * e),
        ],
      };
    },
  },
  ShakeHead: {
    duration: 1.65, attack: 0.16, release: 0.26,
    pose(t, d) {
      const e = envelope(t, d, 0.16, 0.26);
      const s = Math.sin(t * 8.4) * e;
      return {
        bob: 0, ops: [
          { role: 'head', axis: 'y', angle: 0.46 * s },
          { role: 'neck', axis: 'y', angle: 0.14 * s },
          { role: 'head', axis: 'z', angle: 0.05 * s },
          { role: 'chest', axis: 'y', angle: -0.05 * s },
          ...arm('L', 0.22, 0.15, -0.55 * e),
          ...arm('R', 0.22, 0.15, -0.55 * e),
          { role: 'forearmL', axis: 'z', angle: 0.5 * e },
          { role: 'forearmR', axis: 'z', angle: -0.5 * e },
        ],
      };
    },
  },
  Laugh: {
    duration: 2.2, attack: 0.2, release: 0.36,
    pose(t, d) {
      const e = envelope(t, d, 0.2, 0.36);
      const shake = Math.sin(t * 13.0) * e;
      const heave = 0.5 + 0.5 * Math.sin(t * 6.4 - 0.6);
      return {
        bob: 0.015 * heave * e, ops: [
          ...arm('R', 0.32, 0.42, -0.65 + shake * 0.06, 0.15, 0),
          ...arm('L', 0.28, 0.36, -0.8 + shake * 0.06, 0.15, 0),
          { role: 'chest', axis: 'x', angle: -0.1 * e * heave },
          { role: 'head', axis: 'x', angle: -0.16 * e + 0.12 * e * heave },
          { role: 'head', axis: 'z', angle: 0.1 * shake },
          { role: 'chest', axis: 'y', angle: 0.05 * shake },
        ],
      };
    },
  },
  Surprise: {
    duration: 1.5, attack: 0.1, release: 0.34,
    pose(t, d) {
      const e = envelope(t, d, 0.1, 0.34);
      const jump = Math.sin(Math.min(1, Math.max(0, t / 0.52)) * Math.PI) * 0.085;
      return {
        bob: jump * e, ops: [
          ...arm('L', 1.05, 0.32, -0.55, 0.25, 0),
          ...arm('R', 1.05, 0.32, -0.55, 0.25, 0),
          { role: 'forearmL', axis: 'x', angle: -0.55 * e },
          { role: 'forearmR', axis: 'x', angle: -0.55 * e },
          { role: 'chest', axis: 'x', angle: -0.1 * e },
          { role: 'head', axis: 'x', angle: -0.16 * e },
          { role: 'head', axis: 'z', angle: 0.05 * e },
        ],
      };
    },
  },
  Think: {
    duration: 3.0, loop: true, holdMs: 3400, attack: 0.35, release: 0.3,
    pose(t, d) {
      const e = envelope(t % d, d, 0.35, 0.3);
      const tap = Math.sin(t * 5.4) * 0.05;
      return {
        bob: 0, ops: [
          ...arm('R', 0.3, 0.72, -1.2 + tap, 0.25, 0),
          { role: 'forearmR', axis: 'z', angle: 0.55 * e },
          ...arm('L', 0.1, 0.05, -0.55 * e),
          { role: 'forearmL', axis: 'z', angle: 0.4 * e },
          { role: 'chest', axis: 'x', angle: 0.04 * e },
          { role: 'head', axis: 'z', angle: -0.14 * e + tap * 0.4 },
          { role: 'head', axis: 'x', angle: 0.08 * e },
          { role: 'head', axis: 'y', angle: 0.1 * e },
        ],
      };
    },
  },
  Guitar: {
    duration: 2.2, loop: true, holdMs: 5600, attack: 0.3, release: 0.4,
    pose(t, d, w, ch) {
      const e = envelope(t % d, d, 0.3, 0.4);
      const strum = Math.sin(t * 12.5);
      const sway = Math.sin(t * 3.2);
      const power = ch?.guitarStyle === 'prince' ? 0.85 : 1;
      return {
        bob: 0.022 * Math.abs(Math.sin(t * 6.2)) * e,
        ops: [
          // Fretting arm (left): out and bent up across the body
          ...arm('L', 0.58, 0.86 + 0.1 * sway, -0.55, 0.5, 0),
          { role: 'forearmL', axis: 'x', angle: -0.55 * e },
          { role: 'forearmL', axis: 'z', angle: 0.3 * e },
          // Strumming arm (right): elbow bent, hand strumming across the guitar body
          ...arm('R', 0.42, 0.7 + 0.14 * strum, -0.35, 0.15 + 0.12 * strum * power, 0),
          { role: 'forearmR', axis: 'x', angle: (-0.78 + 0.28 * strum) * e },
          { role: 'forearmR', axis: 'z', angle: -0.35 * e - 0.22 * strum * power },
          { role: 'handR', axis: 'x', angle: 0.25 * strum * e },
          { role: 'chest', axis: 'x', angle: (0.08 + 0.06 * Math.sin(t * 6.2)) * e },
          { role: 'chest', axis: 'y', angle: 0.1 * sway * e },
          { role: 'chest', axis: 'z', angle: -0.05 * sway * e },
          { role: 'head', axis: 'x', angle: (0.14 + 0.1 * Math.sin(t * 6.2 + 0.5)) * e },
          { role: 'head', axis: 'z', angle: -0.1 * sway * e },
          { role: 'thighL', axis: 'x', angle: -0.12 * e },
          { role: 'thighR', axis: 'x', angle: 0.08 * e },
        ],
      };
    },
  },
  Dance: {
    duration: 2.4, loop: true, holdMs: 5200, attack: 0.3, release: 0.4,
    pose(t, d) {
      const e = envelope(t % d, d, 0.3, 0.4);
      const beat = t * 6.3;
      const s = Math.sin(beat), c = Math.cos(beat);
      return {
        bob: 0.035 * Math.abs(s) * e,
        ops: [
          ...arm('L', 1.1 + 0.65 * s, 0.3, -0.3, 0.3 + 0.25 * c, 0),
          ...arm('R', 1.1 - 0.65 * s, 0.3, -0.3, 0.3 - 0.25 * c, 0),
          { role: 'forearmL', axis: 'x', angle: -0.55 * e },
          { role: 'forearmR', axis: 'x', angle: -0.55 * e },
          { role: 'chest', axis: 'z', angle: 0.13 * s * e },
          { role: 'chest', axis: 'y', angle: 0.12 * c * e },
          { role: 'head', axis: 'z', angle: -0.12 * s * e },
          { role: 'head', axis: 'x', angle: 0.08 * c * e },
          { role: 'thighL', axis: 'x', angle: -0.18 * Math.max(0, s) * e },
          { role: 'thighR', axis: 'x', angle: -0.18 * Math.max(0, -s) * e },
        ],
      };
    },
  },
  Cheer: {
    duration: 1.9, attack: 0.2, release: 0.32,
    pose(t, d) {
      const e = envelope(t, d, 0.2, 0.32);
      const pump = 0.5 + 0.5 * Math.sin(t * 10);
      return {
        bob: 0.04 * Math.abs(Math.sin(t * 5.2)) * e,
        ops: [
          ...arm('L', 2.45, 0.25, 0, 0.25 + 0.25 * pump, 0),
          ...arm('R', 2.45, 0.25, 0, 0.25 + 0.25 * pump, 0),
          { role: 'chest', axis: 'x', angle: -0.08 * e },
          { role: 'head', axis: 'x', angle: -0.12 * e },
          { role: 'head', axis: 'z', angle: 0.08 * Math.sin(t * 5.2) * e },
        ],
      };
    },
  },
  Bow: {
    duration: 2.2, attack: 0.32, release: 0.38,
    pose(t, d) {
      const e = envelope(t, d, 0.32, 0.38);
      return {
        bob: 0, ops: [
          { role: 'spine', axis: 'x', angle: 0.32 * e },
          { role: 'chest', axis: 'x', angle: 0.25 * e },
          { role: 'neck', axis: 'x', angle: 0.1 * e },
          ...arm('R', 0.28, 0.65, -0.45, 0.3, 0),
          { role: 'forearmR', axis: 'x', angle: -0.6 * e },
          ...arm('L', 0.45, -0.08, -0.25, 0, 0),
          { role: 'thighL', axis: 'x', angle: -0.1 * e },
          { role: 'shinL', axis: 'x', angle: 0.2 * e },
        ],
      };
    },
  },
  Turn: {
    duration: 0.95, attack: 0.18, release: 0.2,
    pose(t, d) {
      const e = envelope(t, d, 0.18, 0.2);
      return {
        bob: 0.025 * Math.sin(Math.PI * Math.min(1, t / d)) * e,
        ops: [
          ...arm('L', 0.48 * e + 0.1, 0.1, -0.15),
          ...arm('R', 0.48 * e + 0.1, 0.1, -0.15),
          { role: 'head', axis: 'y', angle: 0.25 * e * Math.sin(t * 5.0) },
          { role: 'chest', axis: 'z', angle: 0.06 * e * Math.sin(t * 5.0) },
        ],
      };
    },
  },
};

// Procedural fallback names that aren't gesture library entries map to closest.
const PROC_SYNONYMS = { Talk: 'Think', Cheer: 'Cheer', Bow: 'Bow' };

// Whole-actor root reactions for stability-restricted rigs (Jay). These only
// move the avatar wrapper (bounce, lean, sway, jump) and never touch a bone or
// SkinnedMesh, so they cannot tear the exported mesh. Expression morphs carry
// the emotional acting; the root motion carries presence.
const SAFE_ROOT_SPECS = {
  Wave: { duration: 2.3, attack: 0.28, release: 0.34, mood: 'happy' },
  Point: { duration: 1.8, attack: 0.24, release: 0.32, mood: 'playful' },
  CrossArms: { duration: 2.8, attack: 0.32, release: 0.38, mood: 'playful' },
  Shrug: { duration: 1.9, attack: 0.24, release: 0.36, mood: 'playful' },
  Nod: { duration: 1.45, attack: 0.18, release: 0.28, mood: 'happy' },
  ShakeHead: { duration: 1.65, attack: 0.18, release: 0.28, mood: 'playful' },
  Laugh: { duration: 2.2, attack: 0.22, release: 0.38, mood: 'happy' },
  Surprise: { duration: 1.45, attack: 0.12, release: 0.36, mood: 'surprised' },
  Think: { duration: 3.0, loop: true, holdMs: 3400, attack: 0.35, release: 0.32, mood: 'neutral' },
  Guitar: { duration: 2.2, loop: true, holdMs: 5600, attack: 0.3, release: 0.4, mood: 'playful' },
  Dance: { duration: 2.4, loop: true, holdMs: 5200, attack: 0.3, release: 0.4, mood: 'happy' },
  Cheer: { duration: 1.9, attack: 0.22, release: 0.34, mood: 'happy' },
  Bow: { duration: 2.1, attack: 0.32, release: 0.38, mood: 'neutral' },
  Turn: { duration: 0.98, attack: 0.16, release: 0.2, mood: 'playful' },
};

export class Character {
  constructor({ id, scene, loader = null }) {
    this.id = id;
    this.def = CHARACTERS[id];
    this.scene = scene;
    this.loader = loader || new GLTFLoader();
    this.group = new THREE.Group();
    this.group.name = `Actor_${id}`;
    scene.add(this.group);
    this.home = { x: this.def.stage.x, z: this.def.stage.z, yaw: this.def.stage.rotY };
    this.group.position.set(this.home.x, 0, this.home.z);
    this.group.rotation.y = this.home.yaw;
    this.ready = false;
    this.error = null;
    this.loadMs = 0;

    this.mixer = null;
    this.clips = new Map();          // canonical -> {clip, rawName}
    this.rawClipNames = [];
    this.baseName = null;
    this.baseAction = null;
    this.currentNative = null;       // {name, action, loop, holdMs, elapsed}
    this.procAction = null;          // {name, elapsed, duration, holdMs, loop}
    this.currentActionName = 'Idle';
    this.currentSource = 'rest';

    this.morph = new MorphController();
    this.bones = {};
    this.restQuats = new Map();
    this.restAlpha = { L: 0, R: 0 };
    this.restBeta = { L: 0, R: 0 };

    this.expression = 'neutral';
    this.expressionBlend = { neutral: 1 };
    this.expressionHold = 0;
    this.autoExpression = true;
    this.viseme = null;
    this.speaking = false;
    this.talkBlend = 0;

    this.seated = false;
    this.seating = 0;

    this.travel = null;
    this.locomotionProc = false;
    this.idleTime = Math.random() * 12;
    this.guitarStyle = id === 'sunghoon' ? 'prince' : 'vamp';
    // Flow-derived r384 rigs replace the old procedural skinned figures. Their
    // native clips are independently weighted and validated; keep every
    // canonical clip and the layered procedural overlay enabled for both.
    // The restricted-mode branches below remain available for diagnostics or
    // deliberate rollback to a legacy rig.
    this.boneOverlaySafe = true;
    // Flow reconstruction shells are single fused surfaces with custom fitted
    // bones. Native clips and facial morphs are authored for those surfaces;
    // the legacy full-body pose overlay assumes the old procedural skeleton
    // and can shear the head/face during expression bones. Keep native clips,
    // morphs and safe whole-avatar motion, but do not layer legacy bone poses.
    this.allowPoseOverlay = false;
    this.safeNativeClips = new Set(['Idle', 'Guitar']);
    this.onStateChange = null;
    this._worldQuat = new THREE.Quaternion();
    this._parentQuat = new THREE.Quaternion();
    this._deltaQuat = new THREE.Quaternion();
    this._tmpA = new THREE.Vector3();
    this._tmpB = new THREE.Vector3();
    this._guitarStyle = this.guitarStyle;
  }

  get label() { return this.def.shortName; }

  async load(url) {
    const started = performance.now();
    try {
      const gltf = await this.loader.loadAsync(url);
      this.gltf = gltf;
      const model = gltf.scene || gltf.scenes?.[0];
      if (!model) throw new Error('GLB contains no scene');
      model.traverse((obj) => {
        if (obj.isMesh) {
          obj.castShadow = true;
          obj.receiveShadow = true;
          if (obj.isSkinnedMesh) obj.frustumCulled = false;
          const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
          for (const m of mats) {
            if (!m) continue;
            if ('envMapIntensity' in m) m.envMapIntensity = 0.7;
            m.needsUpdate = true;
          }
        }
      });
      // Normalise to a consistent stage height and ground the feet at y=0.
      const box = new THREE.Box3().setFromObject(model);
      const size = new THREE.Vector3(); box.getSize(size);
      const center = new THREE.Vector3(); box.getCenter(center);
      const height = size.y || 1.8;
      const scale = Number.isFinite(height) && height > 0.01 ? TARGET_HEIGHT / height : 1;
      model.scale.multiplyScalar(scale);
      model.position.set(-center.x * scale, -box.min.y * scale, -center.z * scale);
      this.avatar = new THREE.Group();
      this.avatar.name = `Avatar_${this.id}`;
      this.avatar.add(model);
      this.group.add(this.avatar);
      this.model = model;
      this.avatarBaseY = model.position.y;
      this.normalizedHeight = TARGET_HEIGHT;
      // Keep the contact shadow on the ground wrapper, outside the bob/lean
      // wrapper, so whole-actor root reactions never lift the shadow.
      this.group.add(this._makeContactShadow());

      // Discover everything about the rig at runtime.
      this._discoverClips(gltf.animations || []);
      this._discoverBones(model);
      this.mixer = new THREE.AnimationMixer(model);
      this.mixer.addEventListener('finished', (e) => this._onMixerFinished(e));
      this._snapshotRestArmDirections();
      this.morph = new MorphController(model);
      // Flow Sunghoon's cheek/mouth regions are non-additive: the legacy full
      // coarse weights tear the mouth diagonally. Keep visemes/blink at full
      // strength but ease authored expression sets for that single shell.
      this.morph.expressionGain = this.id === 'sunghoon' ? 0.32 : 1.0;
      this._startBase();
      this.ready = true;
      this.loadMs = Math.round(performance.now() - started);
      return this.getDiagnostics();
    } catch (err) {
      this.error = String(err?.message || err);
      this.loadMs = Math.round(performance.now() - started);
      throw err;
    }
  }

  _makeContactShadow() {
    if (!this._shadowTex) this._shadowTex = makeBlobTexture();
    const geo = new THREE.PlaneGeometry(1.45, 0.62);
    const mat = new THREE.MeshBasicMaterial({ map: this._shadowTex, transparent: true, depthWrite: false, opacity: 0.72, color: 0x050208 });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.rotation.x = -Math.PI / 2;
    mesh.position.y = 0.012;
    mesh.renderOrder = 2;
    mesh.name = 'contact-shadow';
    return mesh;
  }

  _discoverClips(animations) {
    this.rawClipNames = animations.map((a) => a.name);
    this.clips.clear();
    const duplicates = [];
    for (const clip of animations) {
      const canonical = canonicalClipName(clip.name);
      if (!canonical) { duplicates.push(clip.name); continue; }
      if (this.clips.has(canonical)) { duplicates.push(clip.name); continue; }
      this.clips.set(canonical, { clip, rawName: clip.name });
    }
    this.unmappedClipNames = duplicates;
  }

  _discoverBones(model) {
    model.updateWorldMatrix(true, true);
    const prefix = normName(this.def.shortName);
    const candidates = {};
    model.traverse((obj) => {
      if (!obj.isBone) return;
      let key = normName(obj.name);
      if (prefix && key.startsWith(prefix)) key = key.slice(prefix.length);
      if (!key) return;
      for (const [role, aliases] of Object.entries(BONE_ALIASES)) {
        if (!aliases.includes(key)) continue;
        const list = candidates[role] || (candidates[role] = []);
        list.push(obj);
      }
    });
    this.bones = {};
    this.restQuats.clear();
    for (const [role, list] of Object.entries(candidates)) {
      // Prefer the most specific (shortest) matching bone name.
      list.sort((a, b) => a.name.length - b.name.length);
      this.bones[role] = list[0];
      this.restQuats.set(role, list[0].quaternion.clone());
    }
  }

  _snapshotRestArmDirections() {
    this.restAlpha = { L: 0, R: 0 };
    this.restBeta = { L: 0, R: 0 };
    if (!this.bones.upperArmL && !this.bones.upperArmR) return;
    this.group.updateWorldMatrix(true, true);
    const rootQ = new THREE.Quaternion();
    this.group.getWorldQuaternion(rootQ).invert();
    for (const side of ['L', 'R']) {
      const shoulder = this.bones[`upperArm${side}`];
      const hand = this.bones[`hand${side}`] || this.bones[`forearm${side}`];
      if (!shoulder || !hand) continue;
      const a = new THREE.Vector3(); shoulder.getWorldPosition(a);
      const b = new THREE.Vector3(); hand.getWorldPosition(b);
      const dir = b.sub(a).applyQuaternion(rootQ);
      if (dir.lengthSq() < 1e-6) continue;
      dir.normalize();
      const sign = side === 'L' ? 1 : -1;
      this.restAlpha[side] = Math.atan2(sign * dir.x, -dir.y);
      this.restBeta[side] = Math.atan2(dir.z, Math.hypot(dir.x, dir.y) || 1e-6);
      // Clamp unrealistic residual angles from odd bind poses.
      this.restAlpha[side] = Math.max(-2.9, Math.min(2.9, this.restAlpha[side]));
      this.restBeta[side] = Math.max(-1.4, Math.min(1.4, this.restBeta[side]));
    }
  }

  // ---- native clip playback -------------------------------------------------
  _startBase() {
    this.baseName = pickIdle(this.clips);
    this.baseAction = null;
    if (!this.baseName) { this.currentSource = 'rest'; this.currentActionName = 'Idle'; return; }
    const entry = this.clips.get(this.baseName);
    const action = this.mixer.clipAction(entry.clip);
    action.reset();
    action.setLoop(THREE.LoopRepeat, Infinity);
    action.clampWhenFinished = false;
    action.enabled = true;
    action.setEffectiveTimeScale(1);
    action.setEffectiveWeight(1);
    action.play();
    this.baseAction = action;
    this.currentSource = 'clip';
    this.currentActionName = this.baseName;
  }

  _ensureTalk() {
    if (!this.speaking) return;
    if (!this.boneOverlaySafe) return;
    if (!this.clips.has('Talk')) return;
    if (this.currentNative?.name === 'Talk') return;
    if (this.currentNative && this.currentNative.name !== 'Talk') return; // let gesture finish
    this._startNative('Talk', { loop: true, holdMs: 0, fade: 0.28, restart: false });
  }

  _startNative(name, { loop = false, holdMs = 0, fade = 0.24, restart = true } = {}) {
    const entry = this.clips.get(name);
    if (!entry) return false;
    if (!this.boneOverlaySafe && !this.safeNativeClips.has(name)) return false;
    const action = this.mixer.clipAction(entry.clip);
    const prev = this.currentNative?.action || this.baseAction;
    if (prev === action) {
      if (restart) action.reset();
      action.enabled = true;
      action.setEffectiveTimeScale(1);
      action.setEffectiveWeight(1);
      action.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, loop ? Infinity : 1);
      action.clampWhenFinished = !loop;
      action.play();
      if (this.baseAction && action !== this.baseAction && this.baseAction.isRunning?.()) {
        try { this.baseAction.setEffectiveWeight(0); } catch { /* noop */ }
      }
    } else {
      action.reset();
      action.enabled = true;
      action.setEffectiveTimeScale(1);
      action.setEffectiveWeight(1);
      action.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, loop ? Infinity : 1);
      action.clampWhenFinished = !loop;
      action.play();
      if (prev && prev.isRunning?.() && prev.getEffectiveWeight?.() > 0.001) prev.crossFadeTo(action, fade, false);
      else action.fadeIn(fade);
    }
    this.currentNative = { name, action, loop, holdMs, elapsed: 0 };
    this.currentSource = 'clip';
    this.currentActionName = name;
    this.procAction = null;
    this.locomotionProc = false;
    return true;
  }

  _onMixerFinished(e) {
    if (!this.currentNative || e.action !== this.currentNative.action) return;
    if (this.currentNative.loop) return;
    this._returnToNativeBase(0.28);
  }

  _returnToNativeBase(fade = 0.28) {
    const cur = this.currentNative?.action || null;
    this.currentNative = null;
    if (this.speaking && this.clips.has('Talk') && this.boneOverlaySafe) {
      this._startNative('Talk', { loop: true, holdMs: 0, fade, restart: false });
      return;
    }
    const base = this.baseAction;
    this.procAction = this.procAction || null;
    if (!cur) {
      if (base) { base.enabled = true; base.setEffectiveWeight(1); base.play(); this.currentSource = 'clip'; this.currentActionName = this.baseName; }
      return;
    }
    if (!base || cur === base) {
      if (base) {
        base.enabled = true; base.setEffectiveWeight(1); base.play();
        if (cur && cur !== base) cur.fadeOut(fade);
      } else {
        cur.fadeOut(fade);
        setTimeout(() => { try { cur.stop(); } catch { /* noop */ } }, fade * 1000 + 120);
      }
      this.currentSource = base ? 'clip' : 'rest';
      this.currentActionName = this.baseName || 'Idle';
      return;
    }
    base.reset();
    base.enabled = true;
    base.setEffectiveTimeScale(1);
    base.setEffectiveWeight(1);
    base.play();
    cur.crossFadeTo(base, fade, false);
    this.currentSource = 'clip';
    this.currentActionName = this.baseName;
  }

  /** Public motion trigger. Uses a native clip when present, else procedural. */
  triggerAction(name, opts = {}) {
    if (!this.ready || !name) return { ok: false };
    if (!this.boneOverlaySafe && !this.safeNativeClips.has(name)) {
      // Stability-restricted rig: no FK clips and no bone overlays. Seated
      // poses are the only motions we refuse outright; everything else gets a
      // safe whole-actor root reaction + facial morphs.
      if (name === 'Sit' || name === 'StandUp' || name === 'Walk' || name === 'Run') {
        return { ok: false, native: false, soft: true, name, reason: 'rig-stability: facial expression / root motion only' };
      }
      if (name === 'Turn') {
        const spin = { active: true, spin: true, t: 0, duration: 0.98, fromYaw: this.group.rotation.y, toYaw: this.group.rotation.y + Math.PI * 2, fromX: this.group.position.x, fromZ: this.group.position.z, toX: this.group.position.x, toZ: this.group.position.z, callback: null };
        this.travel = spin;
      }
      return this._startSafeRootAction(name, opts);
    }
    if (name === 'Sit') return this.sitDown(opts);
    if (name === 'StandUp') return this.standUp(opts);
    if (name === 'Idle') {
      this.procAction = null;
      this.locomotionProc = false;
      this.seated = false;
      if (this.currentNative) this._returnToNativeBase(0.25);
      else if (this.baseAction) { this.baseAction.reset(); this.baseAction.enabled = true; this.baseAction.setEffectiveWeight(1); this.baseAction.play(); this.currentSource = 'clip'; this.currentActionName = this.baseName; }
      return { ok: true, native: !!this.baseAction, name: 'Idle' };
    }
    if (name === 'Turn' && !this.clips.has('Turn')) {
      // Procedural spin + twirl pose, applied to root yaw as well.
      const spin = { active: true, spin: true, t: 0, duration: 0.98, fromYaw: this.group.rotation.y, toYaw: this.group.rotation.y + Math.PI * 2, toX: this.group.position.x, toZ: this.group.position.z, callback: null };
      this.travel = spin;
      const res = this.startProcedural('Turn', { loop: false });
      return { ...res, name: 'Turn' };
    }
    let loop = false;
    let holdMs = 0;
    if (name === 'Guitar') { loop = true; holdMs = opts.holdMs ?? 5600; }
    else if (name === 'Dance') { loop = true; holdMs = opts.holdMs ?? 5200; }
    else if (name === 'Talk') { loop = true; holdMs = opts.holdMs ?? 0; }
    else if (name === 'Walk') { loop = true; holdMs = opts.holdMs ?? 0; }
    if (this.clips.has(name)) {
      this.procAction = null;
      this._startNative(name, { loop, holdMs, fade: opts.fade ?? 0.22, restart: true });
      return { ok: true, native: true, name, loop };
    }
    if (name === 'Walk' || name === 'Run') return { ok: false, native: false, name, reason: 'locomotion is procedural' };
    return { ...this.startProcedural(name, { loop, holdMs, duration: opts.duration }), ok: true };
  }

  startProcedural(name, { loop = false, holdMs = 0, duration = 0 } = {}) {
    let key = PROC[name] ? name : (PROC_SYNONYMS[name] || null);
    if (!key) key = 'Nod';
    const def = PROC[key];
    // A procedural gesture layered over the idle base: fade any native overlay
    // (e.g. Talk) back to base first so it doesn't fight the procedural pose.
    if (this.currentNative) this._returnToNativeBase(0.2);
    const hold = loop ? (holdMs || def.holdMs || 3200) : (duration || def.duration);
    this.procAction = { name: key, requested: name, elapsed: 0, duration: def.duration, holdMs: hold, loop: !!loop || hold > def.duration };
    this.currentSource = 'procedural';
    this.currentActionName = key;
    return { native: false, name: key, loop: this.procAction.loop, holdMs: hold };
  }

  /**
   * Root-only reaction for rigs with boneOverlaySafe=false. Uses the same
   * procAction timer as procedural gestures (so the Studio highlight and
   * Diagnostics work unchanged) but the pose is applied by _applySafeRootMotion
   * to the whole avatar wrapper only.
   */
  _startSafeRootAction(name, opts = {}) {
    const key = SAFE_ROOT_SPECS[name] ? name : null;
    if (!key) return { ok: false, native: false, soft: true, name, reason: 'no safe root reaction for that action' };
    if (this.currentNative) this._returnToNativeBase(0.2);
    const spec = SAFE_ROOT_SPECS[key];
    const hold = Math.max(0.35, opts.duration ?? (spec.loop ? (opts.holdMs ?? spec.holdMs ?? 3200) : spec.duration));
    this.procAction = { name: key, requested: name, elapsed: 0, duration: spec.duration, holdMs: hold, loop: !!spec.loop || spec.duration > 0, rootOnly: true };
    this.currentSource = 'root-morph';
    this.currentActionName = key;
    this.locomotionProc = false;
    if (!opts.keepExpression && this.autoExpression && EXPRESSIONS[spec.mood]) {
      this.setExpression(spec.mood, { holdMs: hold * 1000, force: true });
    }
    return { ok: true, native: false, soft: true, name: key, holdMs: hold, reason: 'rig-stability: facial expression + whole-actor root reaction' };
  }

  sitDown(opts = {}) {
    if (!this.boneOverlaySafe) return { ok: false, native: false, name: 'Sit', reason: 'rig-stability: this rig does not support seated deformation' };
    this.seated = true;
    this.procAction = null;
    if (this.clips.has('Sit')) {
      this._startNative('Sit', { loop: true, holdMs: 0, fade: 0.35, restart: true });
      return { ok: true, native: true, name: 'Sit' };
    }
    if (this.currentNative) this._returnToNativeBase(0.25);
    this.currentSource = 'procedural';
    this.currentActionName = 'Sit';
    return { ok: true, native: false, name: 'Sit' };
  }

  standUp(opts = {}) {
    if (!this.boneOverlaySafe) return { ok: false, native: false, name: 'StandUp', reason: 'rig-stability: this rig does not support seated deformation' };
    this.seated = false;
    if (this.clips.has('StandUp')) {
      this._startNative('StandUp', { loop: false, holdMs: 0, fade: 0.3, restart: true });
      return { ok: true, native: true, name: 'StandUp' };
    }
    if (this.currentNative?.name === 'Sit') this._returnToNativeBase(0.3);
    if (this.currentNative?.name === 'StandUp') { /* it is now one-shot */ }
    this.currentSource = this.baseAction ? 'clip' : 'rest';
    this.currentActionName = this.baseName || 'Idle';
    return { ok: true, native: false, name: 'StandUp' };
  }

  toggleSit() { return this.seated ? this.standUp() : this.sitDown(); }

  // ---- travel / facing --------------------------------------------------------
  travelTo({ x, z, yaw, motion = 'Walk', duration = null, onArrive = null } = {}) {
    if (!this.ready) return false;
    const targetX = Number.isFinite(x) ? x : this.group.position.x;
    const targetZ = Number.isFinite(z) ? z : this.group.position.z;
    const targetYaw = Number.isFinite(yaw) ? yaw : this.group.rotation.y;
    const dx = targetX - this.group.position.x, dz = targetZ - this.group.position.z;
    const dist = Math.hypot(dx, dz);
    const speed = motion === 'Run' ? 2.0 : 0.46;
    const dur = duration ?? Math.max(motion === 'Run' ? 0.5 : 1.15, dist / speed);
    this.travel = {
      active: true, t: 0, duration: dur, fromX: this.group.position.x, fromZ: this.group.position.z,
      toX: targetX, toZ: targetZ, fromYaw: this.group.rotation.y, toYaw: targetYaw,
      motion, callback: onArrive,
    };
    this.procAction = null;
    if (!this.boneOverlaySafe) {
      // Stable root-only travel: the actor glides while the validated Idle clip
      // loops. No risky locomotion bones are applied to this exported rig.
      if (this.currentNative) this._returnToNativeBase(0.2);
      this.locomotionProc = false;
      this.currentSource = 'clip';
      this.currentActionName = this.baseName || 'Idle';
    } else if (this.clips.has(motion)) {
      this._startNative(motion, { loop: true, holdMs: 0, fade: 0.2, restart: true });
      this.locomotionProc = false;
    } else {
      // Layer procedural gait over the idle base while we translate.
      if (this.currentNative) this._returnToNativeBase(0.2);
      this.locomotionProc = true;
      this.currentSource = 'procedural';
      this.currentActionName = motion;
    }
    return true;
  }

  // ---- expression / speech ----------------------------------------------------
  setExpression(name, { holdMs = 0, force = false } = {}) {
    if (!EXPRESSIONS[name]) return false;
    if (!force && !this.autoExpression && !(holdMs === 0)) return false;
    this.expression = name;
    this.expressionHold = holdMs > 0 ? holdMs / 1000 : 0;
    if (holdMs === 0) this.expressionAuto = false; // manual choice stays until changed
    else this.expressionAuto = true;
    return true;
  }

  react({ mood = 'neutral', gesture = 'none', intensity = 0.7, textLength = 40 } = {}) {
    if (!this.ready) return;
    if (this.autoExpression && EXPRESSIONS[mood]) {
      const holdMs = Math.max(3200, Math.min(6500, 2200 + textLength * 45));
      this.setExpression(mood, { holdMs, force: true });
    }
    if (gesture && gesture !== 'none' && gesture !== 'talk') {
      const map = { wave: 'Wave', point: 'Point', crossarms: 'CrossArms', shrug: 'Shrug', nod: 'Nod', shake: 'ShakeHead', laugh: 'Laugh', surprise: 'Surprise', guitar: 'Guitar' };
      const action = map[gesture];
      if (action) this.triggerAction(action, { keepExpression: true });
    }
  }

  setSpeaking(speaking) {
    speaking = !!speaking;
    if (speaking === this.speaking) { if (speaking) this._ensureTalk(); return; }
    this.speaking = speaking;
    if (speaking) {
      this._ensureTalk();
    } else {
      this.viseme = null;
      this.morph.setActiveViseme(null, 0);
      if (this.currentNative?.name === 'Talk') this._returnToNativeBase(0.3);
    }
  }

  setViseme(active) {
    this.viseme = active && active.viseme ? active : null;
    if (this.viseme) this.morph.setActiveViseme(this.viseme.viseme, this.viseme.strength ?? 0.8);
    else this.morph.setActiveViseme(null, 0);
  }

  // ---- animation loop ---------------------------------------------------------
  update(dt, elapsed) {
    if (!this.ready) return;
    dt = Math.min(Math.max(dt, 0), 0.14);
    this.idleTime += dt;

    this._updateExpression(dt);
    this._updateTravel(dt);
    this._updateProceduralTimers(dt);
    this._updateSeating(dt);

    // Reset role bones to rest BEFORE the mixer writes its tracks. Bones that
    // the active clip doesn't animate therefore don't accumulate overlay pose.
    for (const [role, bone] of Object.entries(this.bones)) {
      const q = this.restQuats.get(role);
      if (q) bone.quaternion.copy(q);
    }
    this.avatar.position.y = this.avatarBaseY;
    if (this.mixer) this.mixer.update(dt);
    this.group.updateWorldMatrix(true, true);

    if (this.boneOverlaySafe && this.allowPoseOverlay) {
      const { ops, bob } = this._collectPose(dt, elapsed);
      for (const op of ops) this._applyOp(op);
      this.avatar.position.y = this.avatarBaseY + bob;
    } else {
      // No extra procedural bone rotations on the stability-restricted rig.
      // Only the whole-avatar wrapper moves (safe root reactions + speech
      // presence); facial acting comes from morph targets below.
      this._applySafeRootMotion(dt);
    }

    // Blendshapes: expression weights always drive morph targets; the same
    // weights also drive procedural head/chest expressions when no morphs exist.
    this.morph.expressionWeights = this.expressionBlend;
    this.morph.update(dt);

    // Gaze micro-sway for models that have eyeLook shapes: subtle, alive.
    const sway = Math.sin(elapsed * 0.37 + (this.id === 'jay' ? 0 : 1.7)) * 0.12;
    this.morph.setEyeSway({ left: Math.max(0, sway) * 0.25, right: Math.max(0, -sway) * 0.25 });
  }

  /** Whole-avatar-only answers for the stability-restricted rig. */
  _applySafeRootMotion(dt) {
    const it = this.idleTime;
    let bob = Math.sin(it * 1.35) * 0.004;
    let yaw = Math.sin(it * 0.43) * 0.012;
    let pitch = Math.sin(it * 1.35) * 0.002;
    let roll = Math.sin(it * 0.62) * 0.006;
    let z = 0;

    const tr = this.travel;
    if (tr?.active) {
      const p = Math.min(1, tr.t / tr.duration);
      if (tr.spin) {
        bob += 0.02 * Math.sin(Math.PI * p);
        roll += 0.022 * Math.sin(Math.PI * p);
      } else {
        const run = tr.motion === 'Run';
        const phase = tr.t * (run ? 12.0 : 7.2);
        bob += Math.abs(Math.sin(phase)) * (run ? 0.055 : 0.026);
        roll += Math.sin(phase) * (run ? 0.06 : 0.034);
        pitch += run ? 0.05 : 0.022;
      }
    }

    const pa = this.procAction;
    if (pa && SAFE_ROOT_SPECS[pa.name]) {
      const spec = SAFE_ROOT_SPECS[pa.name];
      const t = pa.elapsed;
      const env = smooth01(t / (spec.attack || 0.25)) * smooth01((pa.holdMs - t) / (spec.release || 0.3));
      switch (pa.name) {
        case 'Wave':
          yaw += (0.1 + 0.055 * Math.sin(t * 5)) * env; roll += 0.05 * Math.sin(t * 5) * env; pitch -= 0.015 * env;
          bob += 0.012 * Math.abs(Math.sin(t * 6)) * env; break;
        case 'Point':
          yaw += 0.18 * env; pitch += 0.03 * env; z += 0.05 * env; bob += 0.006 * env; break;
        case 'CrossArms':
          pitch -= 0.03 * env; roll += 0.035 * env; yaw -= 0.05 * env; break;
        case 'Shrug':
          yaw += 0.07 * Math.sin(t * 4) * env; roll += 0.045 * Math.sin(t * 4 + 0.5) * env;
          bob += 0.022 * env * (0.5 + 0.5 * Math.sin(t * 5)); break;
        case 'Nod': {
          const n = 0.5 + 0.5 * Math.sin(t * 6.4 - 1.2);
          pitch += 0.085 * n * env; bob -= 0.006 * n * env; break;
        }
        case 'ShakeHead':
          yaw += 0.15 * Math.sin(t * 8.4) * env; roll += 0.02 * Math.sin(t * 8.4) * env;
          bob += 0.003 * Math.abs(Math.sin(t * 8.4)) * env; break;
        case 'Laugh':
          bob += 0.024 * Math.abs(Math.sin(t * 7.6)) * env; pitch += (-0.04 + 0.028 * Math.sin(t * 7.6)) * env;
          roll += 0.032 * Math.sin(t * 3.8) * env; yaw += 0.035 * Math.sin(t * 3.8) * env; break;
        case 'Surprise':
          bob += 0.07 * Math.sin(Math.PI * Math.min(1, t / 0.55)) * env; pitch -= 0.055 * env; break;
        case 'Think':
          yaw += 0.12 * env; roll -= 0.055 * env; pitch -= 0.018 * env; break;
        case 'Guitar':
          yaw += 0.14 * Math.sin(t * 3.2) * env; roll += 0.05 * Math.sin(t * 3.2) * env;
          pitch += (0.035 + 0.03 * Math.sin(t * 6.4)) * env; bob += 0.022 * Math.abs(Math.sin(t * 6.4)) * env; break;
        case 'Dance':
          yaw += 0.22 * Math.sin(t * 3.15) * env; roll += 0.09 * Math.sin(t * 6.3) * env;
          bob += 0.034 * Math.abs(Math.sin(t * 6.3)) * env; pitch += 0.02 * Math.sin(t * 6.3) * env; break;
        case 'Cheer':
          bob += 0.05 * Math.abs(Math.sin(t * 5.2)) * env; pitch -= 0.03 * env; yaw += 0.08 * Math.sin(t * 5.2) * env; break;
        case 'Bow':
          pitch += 0.22 * env; bob -= 0.02 * env; break;
        case 'Turn':
          bob += 0.012 * Math.abs(Math.sin(t * 6)) * env; roll += 0.02 * Math.sin(t * 6) * env; break;
        default: break;
      }
    }

    // Speaking presence without a native Talk clip: subtle whole-body sway and
    // a tiny emphasis per viseme. The mouth itself is driven by morph targets.
    if (this.speaking) {
      this.safeTalkTime = (this.safeTalkTime || 0) + dt;
      const t = this.safeTalkTime;
      const mouth = this.viseme?.strength || 0;
      yaw += 0.035 * Math.sin(t * 1.9) + 0.018 * Math.sin(t * 3.1);
      roll += 0.026 * Math.sin(t * 2.3);
      pitch += 0.012 * Math.sin(t * 2.7) + 0.022 * mouth;
      bob += 0.006 * Math.abs(Math.sin(t * 2.7));
    } else if (this.safeTalkTime) {
      this.safeTalkTime = Math.max(0, this.safeTalkTime - dt * 2.5);
    }

    this.avatar.position.set(0, this.avatarBaseY + bob, z);
    this.avatar.rotation.set(pitch, yaw, roll);
  }

  _updateExpression(dt) {
    if (this.expressionHold > 0) {
      this.expressionHold -= dt;
      if (this.expressionHold <= 0 && this.expressionAuto) {
        this.expression = 'neutral';
        this.expressionHold = 0;
      }
    }
    const k = 1 - Math.exp(-7.5 * dt);
    for (const name of Object.keys(EXPRESSIONS)) {
      const target = name === this.expression ? 1 : 0;
      const cur = this.expressionBlend[name] || 0;
      this.expressionBlend[name] = cur + (target - cur) * k;
    }
  }

  _updateSeating(dt) {
    const target = this.seated ? 1 : 0;
    const rate = this.seated ? 4.6 : 4.0;
    this.seating += (target - this.seating) * (1 - Math.exp(-rate * dt));
    if (this.seating < 0.001) this.seating = 0;
  }

  _updateProceduralTimers(dt) {
    if (this.currentNative) {
      const c = this.currentNative;
      c.elapsed += dt;
      if (c.loop && c.holdMs > 0 && c.elapsed * 1000 >= c.holdMs) {
        this.currentNative = null;
        this._returnToNativeBase(0.3);
      }
    }
    if (this.procAction) {
      const p = this.procAction;
      p.elapsed += dt;
      if (p.elapsed >= p.holdMs) {
        this.procAction = null;
        if (this.speaking && this.clips.has('Talk') && this.boneOverlaySafe) this._ensureTalk();
        else { this.currentSource = this.baseAction ? 'clip' : 'rest'; this.currentActionName = this.baseName || 'Idle'; }
      }
    }
    if (Math.abs(this.talkBlend - (this.speaking && !this.clips.has('Talk') ? 1 : 0)) > 0.001) {
      const target = this.speaking && !this.clips.has('Talk') ? 1 : 0;
      this.talkBlend += (target - this.talkBlend) * (1 - Math.exp(-7 * dt));
    }
  }

  _updateTravel(dt) {
    const tr = this.travel;
    if (!tr || !tr.active) return;
    tr.t += dt;
    const p = Math.min(1, tr.t / tr.duration);
    const e = p * p * (3 - 2 * p);
    if (tr.spin) {
      this.group.rotation.y = tr.fromYaw + (tr.toYaw - tr.fromYaw) * e;
      if (p >= 1) {
        this.group.rotation.y = wrapAngle(tr.fromYaw);
        this.travel = null;
        if (tr.callback) tr.callback();
      }
      return;
    }
    this.group.position.x = tr.fromX + (tr.toX - tr.fromX) * e;
    this.group.position.z = tr.fromZ + (tr.toZ - tr.fromZ) * e;
    this.group.rotation.y = lerpAngle(tr.fromYaw, tr.toYaw, e);
    if (p >= 1) {
      this.group.position.x = tr.toX;
      this.group.position.z = tr.toZ;
      this.group.rotation.y = tr.toYaw;
      const callback = tr.callback;
      this.travel = null;
      if (tr.motion && this.currentNative?.name === tr.motion) this._returnToNativeBase(0.28);
      this.locomotionProc = false;
      if (callback) callback();
    }
  }

  // ---- pose composition -------------------------------------------------------
  _collectPose(dt, elapsed) {
    const ops = [];
    let bob = 0;
    const idleW = this.baseName === 'Idle' ? 0.28 : (this.baseName ? 0.35 : 1);
    const it = this.idleTime;
    // Always-on subtle breathing / weight shift. Keeps static rigs alive.
    ops.push({ role: 'chest', axis: 'x', angle: Math.sin(it * 1.35) * 0.018 * idleW });
    ops.push({ role: 'chest', axis: 'z', angle: Math.sin(it * 0.62) * 0.022 * idleW });
    ops.push({ role: 'head', axis: 'z', angle: Math.sin(it * 0.71 + 0.4) * 0.022 * idleW });
    ops.push({ role: 'head', axis: 'y', angle: Math.sin(it * 0.43) * 0.035 * idleW });
    ops.push({ role: 'upperArmL', axis: 'z', angle: Math.sin(it * 1.35 + 0.3) * 0.012 * idleW });
    ops.push({ role: 'upperArmR', axis: 'z', angle: -Math.sin(it * 1.35 + 0.3) * 0.012 * idleW });
    bob += Math.sin(it * 1.35) * 0.003 * idleW;

    // Procedural gait for rigs without a Walk/Run clip.
    if (this.travel?.active && !this.travel.spin && this.locomotionProc) {
      const run = this.travel.motion === 'Run';
      const phase = this.travel.t * (run ? 11.5 : 6.6);
      const amp = run ? 0.62 : 0.42;
      const s = Math.sin(phase), c = Math.cos(phase);
      const gait = [{ role: 'thighL', axis: 'x', angle: -amp * s }, { role: 'thighR', axis: 'x', angle: amp * s },
        { role: 'shinL', axis: 'x', angle: Math.max(0, c) * (run ? 0.9 : 0.5) + (run ? 0.25 : 0.06) },
        { role: 'shinR', axis: 'x', angle: Math.max(0, -c) * (run ? 0.9 : 0.5) + (run ? 0.25 : 0.06) },
        { role: 'upperArmL', axis: 'x', angle: (-0.38 - (run ? 0.25 : 0)) * s * -1 }, { role: 'upperArmR', axis: 'x', angle: (0.38 + (run ? 0.25 : 0)) * s },
        { role: 'forearmL', axis: 'x', angle: -0.25 - (run ? 0.65 : 0.15) }, { role: 'forearmR', axis: 'x', angle: -0.25 - (run ? 0.65 : 0.15) },
        { role: 'chest', axis: 'x', angle: run ? 0.13 : 0.04 }, { role: 'chest', axis: 'y', angle: 0.09 * s },
        { role: 'head', axis: 'y', angle: -0.07 * s }, { role: 'head', axis: 'x', angle: run ? -0.06 : 0 }];
      ops.push(...gait);
      bob += Math.abs(Math.sin(phase)) * (run ? 0.055 : 0.022);
    }

    // Seated fallback (or leg pose while transition is happening).
    const nativeSeating = (this.currentNative?.name === 'Sit') || (this.currentNative?.name === 'StandUp') || (this.seated && this.clips.has('Sit'));
    if (!nativeSeating && this.seating > 0.001) {
      const w = this.seating;
      ops.push({ role: 'thighL', axis: 'x', angle: -1.42 * w }, { role: 'thighR', axis: 'x', angle: -1.42 * w });
      ops.push({ role: 'shinL', axis: 'x', angle: 1.36 * w }, { role: 'shinR', axis: 'x', angle: 1.36 * w });
      ops.push({ role: 'footL', axis: 'x', angle: 0.08 * w }, { role: 'footR', axis: 'x', angle: 0.08 * w });
      ops.push({ role: 'chest', axis: 'x', angle: 0.08 * w }, { role: 'head', axis: 'x', angle: -0.04 * w });
      bob -= 0.39 * w;
    }

    // One-shot / looping procedural gesture.
    if (this.procAction) {
      const key = this.procAction.name;
      const def = PROC[key];
      if (def) {
        const t = this.procAction.elapsed;
        const localT = def.loop ? t % def.duration : Math.min(t, def.duration - 0.0001);
        const pose = def.pose(localT, def.duration, 1, this);
        // For one-shot clips the final release is handled inside envelope();
        // for held loops fade in/out at the hold boundaries.
        let w = 1;
        if (def.loop) w = smooth01(t / (def.attack || 0.25)) * smooth01((this.procAction.holdMs - t) / (def.release || 0.3));
        for (const op of pose.ops) ops.push({ ...op, weight: w, angle: (op.angle || 0) * w });
        bob += (pose.bob || 0) * (def.loop ? w : 1);
      }
    }

    // Procedural talk layer when no native Talk clip exists.
    if (this.talkBlend > 0.01) {
      const w = this.talkBlend;
      const t = elapsed;
      const mouth = this.viseme?.strength ?? 0;
      const beat = Math.sin(t * 3.2);
      const strum = Math.sin(t * 4.6);
      ops.push(...this._armOps('R', 0.36 + 0.06 * beat, 0.52 + 0.12 * strum).map((o) => ({ ...o, weight: w })));
      ops.push(...this._armOps('L', 0.16 + 0.05 * beat, 0.16 + 0.06 * strum).map((o) => ({ ...o, weight: w })));
      ops.push({ role: 'forearmR', axis: 'x', angle: (-0.62 + 0.12 * strum) * w });
      ops.push({ role: 'forearmL', axis: 'x', angle: -0.35 * w });
      ops.push({ role: 'head', axis: 'x', angle: (0.03 + 0.045 * mouth + 0.025 * Math.sin(t * 2.4)) * w });
      ops.push({ role: 'head', axis: 'z', angle: (0.055 * beat + 0.035 * Math.sin(t * 1.7)) * w });
      ops.push({ role: 'head', axis: 'y', angle: 0.07 * Math.sin(t * 1.3) * w });
      ops.push({ role: 'chest', axis: 'y', angle: 0.045 * beat * w });
      ops.push({ role: 'chest', axis: 'x', angle: 0.025 * strum * w });
      bob += 0.007 * Math.abs(Math.sin(t * 2.7)) * w;
      // If the rig happens to have a jaw bone, drive it directly as a last-resort mouth.
      if (this.bones.jaw) ops.push({ role: 'jaw', axis: 'x', angle: (0.1 + 0.28 * mouth) * w });
    }

    // Procedural expression overlay (always active for head/body; this is the
    // visible fallback when a model has no blendshapes).
    for (const [name, w] of Object.entries(this.expressionBlend)) {
      if (w < 0.01 || name === 'neutral') continue;
      const ex = EXPRESSIONS[name];
      if (!ex) continue;
      const b = ex.bones || {};
      const ww = w;
      if (b.headRoll) ops.push({ role: 'head', axis: 'z', angle: b.headRoll * ww });
      if (b.headTilt) ops.push({ role: 'head', axis: 'y', angle: b.headTilt * ww });
      if (b.headDown) ops.push({ role: 'head', axis: 'x', angle: b.headDown * ww });
      if (b.headUp) ops.push({ role: 'head', axis: 'x', angle: -b.headUp * ww });
      if (b.chestUp) ops.push({ role: 'chest', axis: 'x', angle: -b.chestUp * ww });
      if (b.chestDown) ops.push({ role: 'chest', axis: 'x', angle: b.chestDown * ww });
      if (b.bounce) bob += b.bounce * ww * (0.7 + 0.3 * Math.sin(elapsed * 3.2 + (this.id === 'jay' ? 0 : 1)));
      if (b.shouldersDrop) {
        ops.push({ role: 'upperArmL', axis: 'z', angle: -b.shouldersDrop * ww });
        ops.push({ role: 'upperArmR', axis: 'z', angle: b.shouldersDrop * ww });
      }
      if (b.shouldersUp) {
        ops.push({ role: 'upperArmL', axis: 'z', angle: b.shouldersUp * ww });
        ops.push({ role: 'upperArmR', axis: 'z', angle: -b.shouldersUp * ww });
      }
      if (b.handsOpen) {
        ops.push(...this._armOps('L', 0.2 + b.handsOpen, 0.2 + b.handsOpen * 0.5).map((o) => ({ ...o, weight: ww })));
        ops.push(...this._armOps('R', 0.2 + b.handsOpen, 0.2 + b.handsOpen * 0.5).map((o) => ({ ...o, weight: ww })));
        ops.push({ role: 'forearmL', axis: 'x', angle: -0.35 * ww }, { role: 'forearmR', axis: 'x', angle: -0.35 * ww });
        ops.push({ role: 'forearmL', axis: 'z', angle: 0.2 * ww }, { role: 'forearmR', axis: 'z', angle: -0.2 * ww });
      }
      if (b.smirkArm) {
        ops.push(...this._armOps('R', 0.22 + b.smirkArm, 0.25 + b.smirkArm).map((o) => ({ ...o, weight: ww })));
        ops.push({ role: 'forearmR', axis: 'x', angle: -0.6 * ww }, { role: 'forearmR', axis: 'z', angle: -0.15 * ww });
      }
      if (b.tense) {
        ops.push({ role: 'forearmL', axis: 'x', angle: -b.tense * ww * 3 });
        ops.push({ role: 'forearmR', axis: 'x', angle: -b.tense * ww * 3 });
      }
    }
    return { ops, bob };
  }

  _armOps(side, out, fwd, foreBend = 0, foreOut = 0, handBend = 0) {
    const restAlpha = this.restAlpha[side] || 0;
    const restBeta = this.restBeta[side] || 0;
    const sign = side === 'L' ? 1 : -1;
    const ops = [];
    const dOut = out - restAlpha;
    const dFwd = fwd - restBeta;
    ops.push({ role: `upperArm${side}`, axis: 'z', angle: sign * dOut });
    ops.push({ role: `upperArm${side}`, axis: 'x', angle: -dFwd });
    if (foreBend) ops.push({ role: `forearm${side}`, axis: 'x', angle: foreBend });
    if (foreOut) ops.push({ role: `forearm${side}`, axis: 'z', angle: sign * foreOut });
    if (handBend) ops.push({ role: `hand${side}`, axis: 'x', angle: handBend });
    return ops;
  }

  _applyOp(op) {
    const weight = op.weight ?? 1;
    if (op.arm) {
      const armOps = this._armOps(op.arm, op.out, op.fwd, 0, 0, 0);
      // Only the upper-arm ops here; forearms are separate entries.
      for (const sub of armOps) this._applyRot(sub.role, sub.axis, sub.angle * weight);
      return;
    }
    if (op.fore) {
      const side = op.fore;
      if (op.bend) this._applyRot(`forearm${side}`, 'x', op.bend * weight);
      if (op.out) this._applyRot(`forearm${side}`, 'z', (side === 'L' ? 1 : -1) * op.out * weight);
      if (op.hand) this._applyRot(`hand${side}`, 'x', op.hand * weight);
      return;
    }
    if (op.angle === undefined || !op.angle) return;
    this._applyRot(op.role, op.axis, op.angle);
  }

  _applyRot(role, axis, angle) {
    if (!angle || Math.abs(angle) < 1e-5) return;
    const bone = this.bones[role];
    if (!bone) return;
    const parent = bone.parent;
    // Conversion from a character-space (group-local) rotation to the bone's
    // local frame: qLocalDelta = parentWorld^-1 * qDelta * parentWorld.
    if (parent) parent.getWorldQuaternion(this._parentQuat);
    else this._parentQuat.identity();
    this._deltaQuat.setFromAxisAngle(AXES[axis] || AXES.x, angle);
    this._deltaQuat.premultiply(this._parentQuat).multiply(this._parentQuat.clone().invert());
    bone.quaternion.premultiply(this._deltaQuat);
    bone.updateWorldMatrix(false, true);
  }

  // ---- diagnostics ------------------------------------------------------------
  getDiagnostics() {
    const allClips = [...this.clips.keys()];
    // `clips` = clips enabled for playback. For the stability-restricted rig
    // only the verified safe subset is enabled; the rest are reported under
    // quarantinedClips so UI/diagnostics never advertise an unsafe motion.
    const nativeClips = this.boneOverlaySafe ? allClips : allClips.filter((n) => this.safeNativeClips.has(n));
    const quarantinedClips = this.boneOverlaySafe ? [] : allClips.filter((n) => !this.safeNativeClips.has(n));
    const persist = (name) => nativeClips.includes(name);
    return {
      id: this.id, name: this.def.name, ready: this.ready, error: this.error, loadMs: this.loadMs,
      rawClips: this.rawClipNames, clips: nativeClips, allClips, quarantinedClips, unmappedClips: this.unmappedClipNames || [],
      rig: {
        mode: this.boneOverlaySafe ? 'full' : 'root-morph-only',
        boneOverlaySafe: this.boneOverlaySafe,
        enabledNativeClips: nativeClips,
        quarantinedClips,
        note: this.boneOverlaySafe ? 'Native clips + morph targets + layered procedural poses' : 'Idle/Guitar + facial morph targets + whole-actor root motion only (other FK clips quarantined after visual QA tearing)',
      },
      baseClip: this.baseName, grip: this.guitarStyle,
      expectedClips: ANIMATION_NAMES,
      native: {
        idle: persist('Idle'), walk: persist('Walk'), run: persist('Run'), wave: persist('Wave'),
        point: persist('Point'), crossArms: persist('CrossArms'), shrug: persist('Shrug'),
        nod: persist('Nod'), shakeHead: persist('ShakeHead'), talk: persist('Talk'), laugh: persist('Laugh'),
        surprise: persist('Surprise'), sit: persist('Sit'), standUp: persist('StandUp'), guitar: persist('Guitar'),
        turn: persist('Turn'), dance: persist('Dance'), think: persist('Think'),
      },
      bones: Object.keys(this.bones),
      morphs: this.morph.capabilities(),
      state: {
        action: this.currentActionName, source: this.currentSource, expression: this.expression,
        speaking: this.speaking, viseme: this.viseme?.viseme || null, seated: this.seated,
        position: { x: +this.group.position.x.toFixed(3), z: +this.group.position.z.toFixed(3) },
        yaw: +this.group.rotation.y.toFixed(3), traveling: !!this.travel?.active,
        nativeAction: this.currentNative?.name || null, proceduralAction: this.procAction?.name || null,
      },
      mixerTime: this.mixer ? +this.mixer.time.toFixed(3) : 0,
      morphApplied: this.morph.lastApplied,
    };
  }
}
