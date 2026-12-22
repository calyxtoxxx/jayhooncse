// MIDNIGHT DUET — application wiring: Three.js studio stage, camera presets,
// UI controls, conversation director, speech playback and diagnostics.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Character } from './character.js';
import {
  CHARACTERS, CHARACTER_ORDER, STUDIO, EXPRESSIONS, EXPRESSION_ORDER,
  GESTURE_BUTTONS, MOTION_BUTTONS, QUICK_PROMPTS,
} from './config.js';
import { DialogueEngine, createApiClient } from './brain.js';
import { SpeechOutput, SpeechInput } from './speech.js';
import { resolveCues, deriveCues } from './visemes.js';

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const esc = (value) => String(value ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const icon = (name, cls = '') => `<svg class="${cls}" aria-hidden="true"><use href="#i-${name}"/></svg>`;
const EXPR_COLORS = { neutral: '#d9cbe8', happy: '#ffcf86', sad: '#9fc8ff', angry: '#ff8395', surprised: '#ffe7a8', playful: '#ff9aca' };
const EXPR_GLYPHS = { neutral: '○', happy: '◡', sad: '︵', angry: '≋', surprised: '○!', playful: '✦' };
const GESTURE_ICON = { hand: 'wave', arrow: 'arrow', fold: 'fold', shrug: 'shrug', nod: 'nod', shake: 'shake', laugh: 'laugh', wow: 'wow', guitar: 'guitar', think: 'think' };
const MOTION_ICON = { walk: 'walk', run: 'run', apart: 'apart', turn: 'turn', sit: 'sit', dance: 'dance' };
const CUE_TO_ACTION = { wave: 'Wave', point: 'Point', crossarms: 'CrossArms', shrug: 'Shrug', nod: 'Nod', shake: 'ShakeHead', laugh: 'Laugh', surprise: 'Surprise', guitar: 'Guitar' };
const PROVIDER_LABEL = { pollinations: 'Pollinations', openai: 'OpenAI-compatible', llm7: 'LLM7', 'offline-understudy': 'Offline understudy' };

const state = {
  ready: false, activeId: 'jay', target: 'group', duetTurns: 4,
  lastProvider: null, lastNotice: '', health: null, healthError: '',
  cameraPreset: 'wide', speakingActorId: null, subtitleTimer: null, lastUserText: '',
  fps: 60, frames: 0, fpsTime: 0, loaded: {}, errors: {}, tab: 'motion',
  drawCalls: 0, triangles: 0, speechEngine: '', browserMic: null,
  bootError: null, modelsLoading: false,
};

// Element references (index.html is parsed before this module runs).
const els = {
  app: $('#app'), viewport: $('#stageViewport'), canvas: $('#stageCanvas'),
  stageLoading: $('#stageLoading'), stageError: $('#stageError'),
  castCards: $('#castCards'), nameTags: $('#nameTags'), modeSegment: $('#modeSegment'),
  targetChip: $('#targetChip'), modeHint: $('#modeHint'), quickPrompts: $('#quickPrompts'),
  letTalkBtn: $('#letTalkBtn'), duetCountPill: $('#duetCountPill'), transcript: $('#transcript'),
  clearTranscriptBtn: $('#clearTranscriptBtn'), mobileCastBtn: $('#mobileCastBtn'),
  mobileStudioBtn: $('#mobileStudioBtn'), studioPanel: $('#studioPanel'), leftSidebar: $('#leftSidebar'),
  scrim: $('#scrim'), studioCloseBtn: $('#studioCloseBtn'), diagnosticsTopBtn: $('#diagnosticsTopBtn'),
  providerChip: $('#providerChip'), cameraBar: $('#cameraBar'), nowPlaying: $('#nowPlaying'),
  nowLabel: $('#nowLabel'), nowName: $('#nowName'), nowDetail: $('#nowDetail'),
  offlineBanner: $('#offlineBanner'), offlineBannerText: $('#offlineBannerText'), offlineRetryBtn: $('#offlineRetryBtn'),
  subtitleWrap: $('#subtitleWrap'), subtitleSpeaker: $('#subtitleSpeaker'), subtitleMood: $('#subtitleMood'),
  subtitleText: $('#subtitleText'), subtitleProgress: $('#subtitleProgress'),
  composer: $('#composer'), input: $('#messageInput'), composerHint: $('#composerHint'),
  micBtn: $('#micBtn'), stopBtn: $('#stopBtn'), sendBtn: $('#sendBtn'), listeningHint: $('#listeningHint'),
  ttsEngineChip: $('#ttsEngineChip'),
  studioActorPill: $('#studioActorPill'), gestureActorLabel: $('#gestureActorLabel'), gestureGrid: $('#gestureGrid'),
  motionList: $('#motionList'), expressionGrid: $('#expressionGrid'), autoExpressionToggle: $('#autoExpressionToggle'),
  morphSummary: $('#morphSummary'), faceTitle: $('#faceTitle'), faceBody: $('#faceBody'),
  lipMeter: $('#lipMeter'), lipState: $('#lipState'), morphMeter: $('#morphMeter'), morphState: $('#morphState'),
  diagContent: $('#diagContent'), refreshDiagBtn: $('#refreshDiagBtn'), reloadModelsBtn: $('#reloadModelsBtn'),
  directorNote: $('#directorNote'), toastRegion: $('#toastRegion'),
};

let renderer = null, scene = null, camera = null, controls = null, clock = null;
let actors = { jay: null, sunghoon: null };
let speech = null, stt = null, engine = null;
let camTween = null;
let stage = { stars: null, dust: null, archGlow: [], floorRings: [] };
let bootPromise = null;
const diagnosticsState = { renderer: '', webgl: '', vendor: '' };

// ---------------------------------------------------------------------------
// Small UI utilities
// ---------------------------------------------------------------------------
function toast(message, { tone = 'info', ms = 3400 } = {}) {
  if (!els.toastRegion) return;
  const el = document.createElement('div');
  el.className = `toast${tone === 'warn' ? ' warn' : ''}`;
  el.textContent = message;
  els.toastRegion.appendChild(el);
  while (els.toastRegion.children.length > 3) els.toastRegion.firstElementChild.remove();
  setTimeout(() => { el.classList.add('is-leaving'); setTimeout(() => el.remove(), 300); }, ms);
}

function getActor(id = state.activeId) { return actors[id] || null; }
function actorAt(id) { return actors[id]; }

function setAccent(id) {
  const def = CHARACTERS[id] || CHARACTERS.jay;
  els.studioPanel.style.setProperty('--accent', def.colors.primary);
  els.studioPanel.style.setProperty('--accent-soft', def.colors.soft);
  els.studioActorPill.textContent = def.shortName;
  els.gestureActorLabel.textContent = `for ${def.shortName}`;
  els.studioActorPill.style.setProperty('--accent', def.colors.primary);
  els.letTalkBtn.style.setProperty('--accent', def.colors.primary);
}

// ---------------------------------------------------------------------------
// UI construction
// ---------------------------------------------------------------------------
function buildCastCards() {
  els.castCards.innerHTML = CHARACTER_ORDER.map((id) => {
    const c = CHARACTERS[id];
    return `<button type="button" class="cast-card" data-actor="${id}" data-active="${id === state.activeId}" style="--accent:${c.colors.primary};--accent-soft:${c.colors.soft}" aria-pressed="${id === state.activeId}" title="Spotlight ${esc(c.name)}">
      <span class="cast-avatar" aria-hidden="true"><i>${c.order}</i><span>${esc(c.shortName[0])}</span></span>
      <span class="cast-meta">
        <span class="cast-heading"><strong>${esc(c.name)}</strong></span>
        <em>${esc(c.title)}</em>
        <span class="cast-status"><i class="status-dot"></i><span>${esc(c.role)}</span></span>
      </span>
      <span class="cast-live-tag">Spotlight</span>
    </button>`;
  }).join('');
  els.nameTags.innerHTML = CHARACTER_ORDER.map((id) => {
    const c = CHARACTERS[id];
    return `<div class="name-tag" data-tag="${id}" style="--accent:${c.colors.primary}"><strong>${esc(c.name)}</strong><span>${esc(c.title)}</span></div>`;
  }).join('');
}

function buildStudioControls() {
  els.motionList.innerHTML = MOTION_BUTTONS.map((m) => `<button type="button" class="motion-btn" data-motion="${m.id}" data-action="${m.action}" title="${esc(m.hint)}">
      <span class="motion-icon">${icon(MOTION_ICON[m.id] || 'arrow')}</span>
      <span class="motion-copy"><strong>${esc(m.label)}</strong><small>${esc(m.hint)}</small></span>
      <span class="motion-key">${['turn', 'sit'].includes(m.id) ? 'Spotlight' : 'Both'}</span>
    </button>`).join('');

  els.gestureGrid.innerHTML = GESTURE_BUTTONS.map((g) => `<button type="button" class="gesture-btn" data-action="${g.action}" title="${esc(g.label)} — real GLB clip when available, otherwise a procedural fallback">
      ${icon(GESTURE_ICON[g.icon] || 'wave')}<span>${esc(g.label)}</span>
    </button>`).join('');

  els.expressionGrid.innerHTML = EXPRESSION_ORDER.map((id) => {
    const ex = EXPRESSIONS[id];
    return `<button type="button" class="expression-btn" data-expression="${id}" style="--accent:${EXPR_COLORS[id]}" title="${esc(ex.note)}; drives morph targets and head/chest motion">
      <span class="expr-glyph">${esc(EXPR_GLYPHS[id] || ex.glyph)}</span><strong>${esc(ex.label)}</strong>
    </button>`;
  }).join('');
}

function buildQuickPrompts() {
  const list = QUICK_PROMPTS[state.target] || QUICK_PROMPTS.group;
  els.quickPrompts.innerHTML = list.map((p) => `<button type="button" class="prompt-chip" data-prompt="${esc(p)}">“${esc(p)}”</button>`).join('');
  els.targetChip.textContent = state.target === 'group' ? 'Duet' : CHARACTERS[state.target].shortName;
  els.modeHint.textContent = state.target === 'group'
    ? 'Both characters share the stage. The director picks who answers — and who gets the last word.'
    : state.target === 'jay'
      ? 'All lines go to Jay. Sunghoon stays on stage and reacts from the wings.'
      : 'All lines go to Sunghoon. Jay stays on stage and reacts from the wings.';
  els.input.placeholder = state.target === 'group' ? 'Say something to the duet…' : `Say something to ${CHARACTERS[state.target].shortName}…`;
  els.composerHint.textContent = state.target === 'group' ? 'Duet is on: the director will pick who answers.' : `Speaking directly to ${CHARACTERS[state.target].name}.`;
}

function setActiveActor(id, { fromCast = false } = {}) {
  if (!CHARACTERS[id]) return;
  state.activeId = id;
  setAccent(id);
  engine?.setActiveCharacter(id);
  $$('.cast-card').forEach((card) => {
    const active = card.dataset.actor === id;
    card.dataset.active = String(active);
    card.setAttribute('aria-pressed', String(active));
  });
  if (fromCast && state.target !== 'group') setTarget(id);
  updateActorUI();
  syncUI();
}

function setTarget(target) {
  if (!['jay', 'sunghoon', 'group'].includes(target)) return;
  state.target = target;
  engine?.setTarget(target);
  $$('#modeSegment button').forEach((b) => {
    const active = b.dataset.target === target;
    b.classList.toggle('is-active', active);
    b.setAttribute('aria-pressed', String(active));
  });
  if (target !== 'group') setActiveActor(target);
  buildQuickPrompts();
  renderDiag();
}

function updateActorUI() {
  const actor = getActor();
  const diag = actor?.getDiagnostics?.();
  // Native vs procedural gesture markers.
  const rootOnly = diag?.rig?.mode === 'root-morph-only';
  const legend = $('#gestureLegend');
  if (legend) {
    legend.innerHTML = rootOnly
      ? '<i class="legend-dot safe"></i>face + root motion <span class="legend-note">(Idle-only rig)</span>'
      : '<i class="legend-dot native"></i>GLB clip <i class="legend-dot proc"></i>procedural';
  }
  $$('.gesture-btn', els.gestureGrid).forEach((btn) => {
    const native = !!diag?.clips?.includes(btn.dataset.action);
    btn.classList.toggle('is-native', native);
    btn.classList.toggle('is-safe', rootOnly && !native);
    btn.classList.toggle('is-proc', !native && !rootOnly);
    btn.title = `${btn.querySelector('span')?.textContent || btn.dataset.action} — ${native ? 'real GLB clip' : rootOnly ? 'facial morphs + whole-actor root reaction (Jay\'s rig is Idle-only for stability)' : 'procedural fallback (no clip in this GLB)'}`;
  });
  // Seated motion is only available on the full rig; label it honestly.
  const sitBtn = $('.motion-btn[data-motion="sit"]', els.motionList);
  if (sitBtn) {
    const sitSpec = MOTION_BUTTONS.find((m) => m.id === 'sit');
    const unavailable = rootOnly;
    sitBtn.classList.toggle('is-unavailable', unavailable);
    sitBtn.querySelector('.motion-key').textContent = unavailable ? 'Sunghoon only' : 'Spotlight';
    sitBtn.querySelector('small').textContent = unavailable ? `Jay's rig is Idle-only — seat Sunghoon instead` : sitSpec.hint;
    sitBtn.title = unavailable ? "Jay's rig is Idle-only for stability; switch the spotlight to Sunghoon to use Sit." : sitSpec.hint;
  }
  if (els.directorNote) {
    els.directorNote.textContent = rootOnly
      ? "Jay is in safe mode: Idle/Guitar, facial morphs and whole-body root motion only — his other FK clips are quarantined. Switch the spotlight to Sunghoon for full native clips and seated poses."
      : "Sunghoon performs native GLB clips with layered fallbacks (Cross arms, Turn, Dance, Think). Gesture buttons act on the spotlighted performer; movement buttons direct both.";
  }
  // Face tab copy.
  if (diag) {
    const m = diag.morphs;
    if (m.hasMorphs) {
      els.morphSummary.textContent = `${m.targetCount} targets · ${m.keys.length} channels`;
      els.faceTitle.textContent = 'Blendshape face rig live';
      els.faceBody.textContent = `${m.targetCount} morph targets detected on ${m.meshCount} mesh${m.meshCount > 1 ? 'es' : ''}. Expressions and speech visemes drive them directly, with automatic blinking.`;
    } else {
      els.morphSummary.textContent = `No blendshapes · ${diag.bones.length} bones`;
      els.faceTitle.textContent = 'Procedural performance fallback';
      els.faceBody.textContent = 'This GLB exposes no facial morph targets. Expression buttons drive head tilt, chest and pose; speech drives a layered talk performance and lip meter.';
    }
  }
  setTtsChipDefault();
  renderDiagnosticsFromState();
}

function setTtsChipDefault() {
  if (speech?.state === 'speaking' || speech?.state === 'loading') return;
  const installed = state.health?.tts?.installed;
  els.ttsEngineChip.textContent = installed === false ? 'Voice: browser fallback' : 'Voice: edge-tts ready';
  els.ttsEngineChip.title = 'Text-to-speech engine for character lines (browser speechSynthesis is the fallback).';
}

// ---------------------------------------------------------------------------
// 3D stage
// ---------------------------------------------------------------------------
function seededRandom(seed) {
  let a = seed >>> 0;
  return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

function makeGlowTexture(color = '255,255,255', size = 64) {
  const c = document.createElement('canvas'); c.width = c.height = size;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  g.addColorStop(0, `rgba(${color},1)`); g.addColorStop(0.28, `rgba(${color},0.65)`); g.addColorStop(1, `rgba(${color},0)`);
  ctx.fillStyle = g; ctx.fillRect(0, 0, size, size);
  return new THREE.CanvasTexture(c);
}

function makeMoonTexture() {
  const size = 512;
  const c = document.createElement('canvas'); c.width = c.height = size;
  const ctx = c.getContext('2d');
  const cx = size / 2, cy = size / 2, r = size * 0.42;
  const g = ctx.createRadialGradient(cx - r * 0.28, cy - r * 0.35, r * 0.05, cx, cy, r);
  g.addColorStop(0, '#fff4e4'); g.addColorStop(0.45, '#ffd7b5'); g.addColorStop(0.8, '#eaa0b8'); g.addColorStop(1, '#b46d9f');
  // soft outer halo
  const halo = ctx.createRadialGradient(cx, cy, r * 0.82, cx, cy, r * 1.28);
  halo.addColorStop(0, 'rgba(255,196,180,0.34)'); halo.addColorStop(1, 'rgba(255,196,180,0)');
  ctx.fillStyle = halo; ctx.beginPath(); ctx.arc(cx, cy, r * 1.3, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill();
  // painterly craters
  const rng = seededRandom(42);
  for (let i = 0; i < 16; i++) {
    const ang = rng() * Math.PI * 2, rr = Math.sqrt(rng()) * r * 0.78, cr = r * (0.025 + rng() * 0.09);
    const x = cx + Math.cos(ang) * rr, y = cy + Math.sin(ang) * rr;
    const cg = ctx.createRadialGradient(x - cr * 0.3, y - cr * 0.3, 1, x, y, cr);
    cg.addColorStop(0, 'rgba(172,104,144,0.26)'); cg.addColorStop(1, 'rgba(172,104,144,0)');
    ctx.fillStyle = cg; ctx.beginPath(); ctx.arc(x, y, cr, 0, Math.PI * 2); ctx.fill();
  }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  return tex;
}

function buildStage() {
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(33, 1, 0.05, 70);
  camera.position.set(0, 1.36, 6.05);

  // Headless / software-GL QA runs use a lighter render path so animation,
  // camera tweens and automated interaction stay real-time on SwiftShader.
  // Real browsers (and ?quality=high) get the full path: MSAA, env map, shadows.
  const params = new URLSearchParams(location.search);
  state.lite = /[?&]lite=1/.test(location.search) || params.get('quality') === 'lite'
    || ((navigator.webdriver === true || /HeadlessChrome/i.test(navigator.userAgent)) && params.get('quality') !== 'high');
  const LITE = state.lite;
  renderer = new THREE.WebGLRenderer({ canvas: els.canvas, antialias: !LITE, alpha: true, powerPreference: 'high-performance', preserveDrawingBuffer: false });
  renderer.setPixelRatio(LITE ? 0.85 : Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  renderer.shadowMap.enabled = !LITE;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.setClearColor(0x000000, 0);
  renderer.domElement.style.outline = 'none';

  if (!LITE) try {
    const gl = renderer.getContext();
    const dbg = gl.getExtension('WEBGL_debug_renderer_info');
    diagnosticsState.renderer = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
    diagnosticsState.webgl = renderer.capabilities.isWebGL2 ? 'WebGL 2' : 'WebGL 1';
  } catch { diagnosticsState.renderer = 'WebGL'; diagnosticsState.webgl = 'WebGL'; }
  diagnosticsState.vendor = `Three.js r${THREE.REVISION}`;

  // Environment reflections (soft studio room).
  try {
    const pmrem = new THREE.PMREMGenerator(renderer);
    const envScene = new RoomEnvironment();
    scene.environment = pmrem.fromScene(envScene, 0.04).texture;
    scene.environmentIntensity = 0.42;
    envScene.traverse?.((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
    pmrem.dispose();
  } catch (err) { console.warn('[stage] environment map skipped', err); }

  // Lights: warm key, cool fill, rose and cyan cross spots, glow behind the arch.
  scene.add(new THREE.HemisphereLight(0xb9a8ff, 0x150a20, 1.15));
  const key = new THREE.DirectionalLight(0xffe8da, 2.35);
  key.position.set(2.1, 5.0, 4.8);
  key.target.position.set(0, 1.0, 0);
  key.castShadow = !LITE;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.camera.left = -3.4; key.shadow.camera.right = 3.4; key.shadow.camera.top = 4.2; key.shadow.camera.bottom = -1.0;
  key.shadow.camera.near = 0.5; key.shadow.camera.far = 14;
  key.shadow.bias = -0.0007; key.shadow.normalBias = 0.025; key.shadow.radius = 4;
  scene.add(key, key.target);
  const fill = new THREE.DirectionalLight(0x8fbcff, 0.55);
  fill.position.set(-4, 2.4, 3.5);
  scene.add(fill);

  const roseSpot = new THREE.SpotLight(0xff5c8a, 62, 16, 0.55, 0.9, 1.6);
  roseSpot.position.set(-2.9, 3.6, 2.4); roseSpot.target.position.set(-1.05, 1.05, 0);
  scene.add(roseSpot, roseSpot.target);
  const cyanSpot = new THREE.SpotLight(0x73e6ff, 74, 16, 0.55, 0.9, 1.6);
  cyanSpot.position.set(2.9, 3.6, 2.4); cyanSpot.target.position.set(1.05, 1.05, 0);
  scene.add(cyanSpot, cyanSpot.target);
  const warmBack = new THREE.PointLight(0xffbf90, 26, 11, 1.8);
  warmBack.position.set(0, 3.2, -1.6);
  scene.add(warmBack);

  const world = new THREE.Group(); world.name = 'StudioSet'; scene.add(world);

  // Glossy circular floor + dais.
  const floor = new THREE.Mesh(new THREE.CircleGeometry(12, 96), new THREE.MeshStandardMaterial({ color: 0x100a1d, roughness: 0.38, metalness: 0.55, envMapIntensity: 0.55 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.06; floor.receiveShadow = true; world.add(floor);
  const dais = new THREE.Mesh(new THREE.CylinderGeometry(3.1, 3.34, 0.11, 96), new THREE.MeshStandardMaterial({ color: 0x1a102b, roughness: 0.27, metalness: 0.6, envMapIntensity: 0.7 }));
  dais.position.y = -0.055; dais.receiveShadow = true; world.add(dais);

  const ring = (rIn, rOut, color, opacity, y = 0.008) => {
    const m = new THREE.Mesh(new THREE.RingGeometry(rIn, rOut, 128), new THREE.MeshBasicMaterial({ color, transparent: true, opacity, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }));
    m.rotation.x = -Math.PI / 2; m.position.y = y; world.add(m); stage.floorRings.push(m); return m;
  };
  ring(2.08, 2.095, 0xff7aa0, 0.55, 0.011);
  ring(2.86, 2.875, 0x83eaff, 0.36, 0.011);
  ring(3.52, 3.526, 0xffd9b0, 0.18, 0.0);
  ring(0.92, 0.928, 0xffd4e1, 0.14, 0.011);

  // Neon picture-frame arch behind the performers.
  const archCenter = new THREE.Vector3(0, 1.26, -2.35);
  const addArc = (radius, tube, start, length, color, opacity, glow = false) => {
    const geo = new THREE.TorusGeometry(radius, tube, 10, 100, length);
    const mat = new THREE.MeshBasicMaterial({ color, transparent: true, opacity, depthWrite: !glow, toneMapped: false, blending: glow ? THREE.AdditiveBlending : THREE.NormalBlending });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.copy(archCenter); mesh.rotation.z = start; mesh.renderOrder = glow ? 1 : 2;
    world.add(mesh);
    if (!glow) stage.archGlow.push(mesh);
    return mesh;
  };
  const arcCyan = -0.05, arcRose = Math.PI * 0.49;
  addArc(2.65, 0.045, arcCyan, Math.PI * 0.55, 0x8beaff, 0.95);
  addArc(2.65, 0.14, arcCyan, Math.PI * 0.55, 0x5ddcff, 0.085, true);
  addArc(2.65, 0.28, arcCyan, Math.PI * 0.55, 0x4acbff, 0.03, true);
  addArc(2.65, 0.045, arcRose, Math.PI * 0.55, 0xff6b9b, 0.95);
  addArc(2.65, 0.14, arcRose, Math.PI * 0.55, 0xff4d87, 0.09, true);
  addArc(2.65, 0.28, arcRose, Math.PI * 0.55, 0xff4d87, 0.035, true);
  addArc(2.22, 0.012, Math.PI * 0.02, Math.PI * 0.96, 0xffd8ae, 0.3);
  addArc(1.84, 0.008, Math.PI * 0.08, Math.PI * 0.84, 0xbca7ff, 0.2);

  // A painterly moon hung behind the arch.
  const moon = new THREE.Mesh(new THREE.PlaneGeometry(4.4, 4.4), new THREE.MeshBasicMaterial({ map: makeMoonTexture(), transparent: true, opacity: 0.92, depthWrite: false, toneMapped: false }));
  moon.position.set(2.45, 3.25, -5.6); moon.renderOrder = 0; world.add(moon);

  // Slender pillars with light strips.
  const pillarMat = new THREE.MeshStandardMaterial({ color: 0x21142f, roughness: 0.26, metalness: 0.62, envMapIntensity: 0.7 });
  const stripMats = [new THREE.MeshBasicMaterial({ color: 0xffc995, transparent: true, opacity: 0.55, toneMapped: false }), new THREE.MeshBasicMaterial({ color: 0x9feaff, transparent: true, opacity: 0.46, toneMapped: false })];
  [[-3.95, -3.35, 0], [3.95, -3.35, 1], [-4.9, -4.2, 0], [4.9, -4.2, 1]].forEach(([x, z, k], i) => {
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.14, 5.4, 20), pillarMat);
    p.position.set(x, 2.66, z); world.add(p);
    const cap = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.025, 8, 24), new THREE.MeshBasicMaterial({ color: i % 2 ? 0x9feaff : 0xffb1c9, transparent: true, opacity: 0.6, toneMapped: false }));
    cap.rotation.x = Math.PI / 2; cap.position.set(x, 0.18, z); world.add(cap);
    const strip = new THREE.Mesh(new THREE.PlaneGeometry(0.024, 4.4), stripMats[k]);
    strip.position.set(x, 2.85, z + 0.155); world.add(strip);
    const strip2 = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 4.4), new THREE.MeshBasicMaterial({ color: k ? 0x72dcff : 0xff7ca7, transparent: true, opacity: 0.045, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
    strip2.position.set(x, 2.85, z + 0.16); world.add(strip2);
  });

  // Floating spotlight pools on the floor.
  const poolTex = makeGlowTexture('255,255,255', 128);
  [[-1.05, 0.012, 0xff729d, 0.2], [1.05, 0.012, 0x79e7ff, 0.2], [0, 0.012, 0xffd7b0, 0.11]].forEach(([x, y, color, opacity]) => {
    const pool = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 1.25), new THREE.MeshBasicMaterial({ map: poolTex, color, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }));
    pool.rotation.x = -Math.PI / 2; pool.position.set(x, y, 0.25); pool.renderOrder = 1; world.add(pool);
  });

  // Star field and dust motes.
  const starGeo = new THREE.BufferGeometry();
  const srng = seededRandom(7);
  const starPositions = new Float32Array(220 * 3);
  for (let i = 0; i < 220; i++) {
    starPositions[i * 3] = (srng() - 0.5) * 15; starPositions[i * 3 + 1] = 1.3 + srng() * 5.8; starPositions[i * 3 + 2] = -5.6 + srng() * 3.4;
  }
  starGeo.setAttribute('position', new THREE.BufferAttribute(starPositions, 3));
  stage.stars = new THREE.Points(starGeo, new THREE.PointsMaterial({ size: 0.07, map: makeGlowTexture('255,235,250', 32), transparent: true, opacity: 0.68, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, sizeAttenuation: true }));
  world.add(stage.stars);

  const dustGeo = new THREE.BufferGeometry();
  const drng = seededRandom(19);
  const dustPos = new Float32Array(90 * 3);
  for (let i = 0; i < 90; i++) { dustPos[i * 3] = (drng() - 0.5) * 6.4; dustPos[i * 3 + 1] = 0.2 + drng() * 3.2; dustPos[i * 3 + 2] = -1.6 + drng() * 3.2; }
  dustGeo.setAttribute('position', new THREE.BufferAttribute(dustPos, 3));
  stage.dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ size: 0.05, map: makeGlowTexture('255,220,205', 32), transparent: true, opacity: 0.36, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, sizeAttenuation: true }));
  world.add(stage.dust);

  controls = new OrbitControls(camera, els.canvas);
  controls.enableDamping = true; controls.dampingFactor = 0.075;
  controls.target.set(0, 0.98, 0);
  controls.minDistance = 1.05; controls.maxDistance = 9.8;
  controls.minPolarAngle = 0.28; controls.maxPolarAngle = Math.PI * 0.492;
  controls.rotateSpeed = 0.62; controls.zoomSpeed = 0.8; controls.panSpeed = 0.55;
  controls.screenSpacePanning = true;
  controls.addEventListener('start', () => { camTween = null; $$('#cameraBar button').forEach((b) => b.classList.remove('is-active')); });
  controls.update();

  clock = new THREE.Clock();
  resizeStage();
  if (window.ResizeObserver) new ResizeObserver(resizeStage).observe(els.viewport);
  window.addEventListener('resize', resizeStage);
  setCameraPreset('wide', { instant: true });
}

function resizeStage() {
  if (!renderer || !camera) return;
  const w = Math.max(1, els.viewport.clientWidth), h = Math.max(1, els.viewport.clientHeight);
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  if (state.cameraPreset === 'wide' && !camTween) {
    // Keep both heroes comfortably framed across aspect ratios without
    // interrupting a manual orbit.
    const preset = computeCameraPreset('wide');
    if (state.autoFramedWide !== false) {
      camera.position.copy(preset.pos); controls.target.copy(preset.target); camera.fov = preset.fov; camera.updateProjectionMatrix(); controls.update();
    }
  }
}

function computeCameraPreset(key) {
  const aspect = Math.max(0.4, els.viewport.clientWidth / Math.max(1, els.viewport.clientHeight));
  if (key === 'wide') {
    const fov = 33;
    const tanHalf = Math.tan(THREE.MathUtils.degToRad(fov) / 2);
    const dist = clamp(1.78 / (tanHalf * aspect), 6.05, 9.8);
    return { fov, pos: new THREE.Vector3(0, 1.36 + (dist - 6.05) * 0.1, dist), target: new THREE.Vector3(0, 0.99, 0.02) };
  }
  const id = key.startsWith('jay') ? 'jay' : 'sunghoon';
  const actor = actors[id];
  const x = actor?.group?.position.x ?? CHARACTERS[id].stage.x;
  const z = actor?.group?.position.z ?? CHARACTERS[id].stage.z;
  const side = id === 'jay' ? 1 : -1;
  if (key.endsWith('portrait')) {
    return { fov: 28, pos: new THREE.Vector3(x + side * 0.44, 1.66, z + 1.56), target: new THREE.Vector3(x, 1.56, z + 0.04) };
  }
  return { fov: 30, pos: new THREE.Vector3(x + side * 0.62, 1.12, z + 3.72), target: new THREE.Vector3(x, 0.96, z) };
}

function setCameraPreset(key, { instant = false } = {}) {
  if (!camera) return;
  const preset = computeCameraPreset(key);
  state.cameraPreset = key;
  state.autoFramedWide = key === 'wide';
  $$('#cameraBar button').forEach((b) => b.classList.toggle('is-active', b.dataset.preset === key));
  if (key.startsWith('jay') || key.startsWith('sunghoon')) {
    const id = key.startsWith('jay') ? 'jay' : 'sunghoon';
    if (state.activeId !== id) setActiveActor(id);
  }
  if (instant) {
    camera.position.copy(preset.pos); controls.target.copy(preset.target); camera.fov = preset.fov; camera.updateProjectionMatrix(); controls.update(); camTween = null; return;
  }
  camTween = { t: 0, dur: 1.0, fromPos: camera.position.clone(), toPos: preset.pos, fromTarget: controls.target.clone(), toTarget: preset.target, fromFov: camera.fov, toFov: preset.fov };
}

function updateCameraTween(dt) {
  if (!camTween) return;
  camTween.t += dt;
  const p = Math.min(1, camTween.t / camTween.dur);
  const e = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
  camera.position.lerpVectors(camTween.fromPos, camTween.toPos, e);
  controls.target.lerpVectors(camTween.fromTarget, camTween.toTarget, e);
  camera.fov = camTween.fromFov + (camTween.toFov - camTween.fromFov) * e;
  camera.updateProjectionMatrix();
  if (p >= 1) camTween = null;
}

const _tagVec = new THREE.Vector3();
function updateNameTags() {
  if (!camera || !els.viewport) return;
  const w = els.viewport.clientWidth, h = els.viewport.clientHeight;
  for (const id of CHARACTER_ORDER) {
    const el = $(`[data-tag="${id}"]`, els.nameTags);
    const actor = actors[id];
    if (!el) continue;
    if (!actor?.ready) { el.classList.remove('is-visible'); continue; }
    _tagVec.set(actor.group.position.x, -0.035, actor.group.position.z + 0.32).project(camera);
    const x = (_tagVec.x * 0.5 + 0.5) * w, y = (-_tagVec.y * 0.5 + 0.5) * h;
    const visible = _tagVec.z < 1 && x > 40 && x < w - 40 && y > h * 0.35 && y < h * 0.88;
    el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) translate(-50%, -50%)`;
    el.classList.toggle('is-visible', visible);
  }
}

// ---------------------------------------------------------------------------
// Model loading
// ---------------------------------------------------------------------------
async function loadModels({ reload = false } = {}) {
  if (state.modelsLoading) return;
  state.modelsLoading = true;
  els.stageLoading?.classList.remove('is-hidden');
  els.stageError.hidden = true;
  els.reloadModelsBtn.disabled = true;
  // Dispose old actors when reloading.
  for (const id of CHARACTER_ORDER) {
    if (actors[id]) {
      try { scene?.remove(actors[id].group); actors[id].dispose?.(); } catch { /* noop */ }
      actors[id] = null;
    }
  }
  state.loaded = {}; state.errors = {}; state.ready = false;
  const loader = new (await import('three/addons/loaders/GLTFLoader.js')).GLTFLoader();
  const bump = reload ? `?v=${Date.now()}` : '';
  const results = await Promise.allSettled(CHARACTER_ORDER.map(async (id) => {
    const actor = new Character({ id, scene, loader });
    actor.group.position.set(actor.home.x, 0, actor.home.z);
    actor.group.rotation.y = actor.home.yaw;
    await actor.load(`${STUDIO.modelBase}${CHARACTERS[id].model}${bump}`);
    actors[id] = actor;
    state.loaded[id] = true;
    return actor;
  }));
  results.forEach((r, i) => {
    if (r.status === 'rejected') { const id = CHARACTER_ORDER[i]; state.errors[id] = String(r.reason?.message || r.reason); }
  });
  state.modelsLoading = false;
  els.reloadModelsBtn.disabled = false;
  const anyLoaded = CHARACTER_ORDER.some((id) => state.loaded[id]);
  state.ready = anyLoaded;
  els.app.dataset.ready = String(state.ready);
  if (anyLoaded) {
    els.stageLoading?.classList.add('is-hidden');
    setCameraPreset('wide', { instant: true });
    updateActorUI(); syncUI(); renderDiag();
    const failed = CHARACTER_ORDER.filter((id) => state.errors[id]);
    if (failed.length) toast(`${failed.map((id) => CHARACTERS[id].shortName).join(' and ')} failed to load — check Diagnostics.`, { tone: 'warn', ms: 5000 });
    if (reload) toast('Performers reloaded from disk.');
  } else {
    els.stageLoading?.classList.add('is-hidden');
    showStageError('The performers could not take the stage.', CHARACTER_ORDER.map((id) => `${CHARACTERS[id].shortName}: ${state.errors[id] || 'unknown error'}`).join(' · '), true);
  }
  await refreshHealth();
  return anyLoaded;
}

function showStageError(message, detail = '', retry = true) {
  if (!els.stageError) return;
  els.stageError.hidden = false;
  els.stageError.innerHTML = `<strong>${esc(message)}</strong><small>${esc(detail)}</small>${retry ? '<div class="error-actions"><button type="button" class="btn btn-rose" data-retry-models>Try again</button><button type="button" class="btn btn-ghost" data-open-diag>Diagnostics</button></div>' : ''}`;
}

// ---------------------------------------------------------------------------
// Conversation / speech wiring
// ---------------------------------------------------------------------------
function setNowPlaying({ kind = 'idle', accent = null, label = 'Stage is live', name = 'Ask them anything', detail = 'Type a line or tap the mic to begin.' }) {
  els.nowPlaying.dataset.state = kind;
  if (accent) els.nowPlaying.style.setProperty('--now-accent', accent);
  els.nowLabel.textContent = label; els.nowName.textContent = name; els.nowDetail.textContent = detail;
}

function idleNowPlaying() {
  setNowPlaying({});
}

function showSubtitle(entry, cues) {
  clearTimeout(state.subtitleTimer);
  const def = CHARACTERS[entry.speaker];
  els.subtitleWrap.style.setProperty('--subtitle-accent', def.colors.primary);
  els.subtitleSpeaker.textContent = def.name;
  els.subtitleMood.textContent = EXPRESSIONS[cues.mood]?.label || 'Neutral';
  els.subtitleMood.style.color = EXPR_COLORS[cues.mood] || '#d9cbe8';
  els.subtitleText.textContent = entry.text;
  els.subtitleProgress.style.transform = 'scaleX(0)';
  els.subtitleWrap.dataset.visible = 'true';
}
function hideSubtitle() { els.subtitleWrap.dataset.visible = 'false'; }
function scheduleHideSubtitle(ms = 1800) {
  clearTimeout(state.subtitleTimer);
  state.subtitleTimer = setTimeout(() => { if (!engine?.busy) hideSubtitle(); }, ms);
}

function renderTranscript() {
  if (!engine || !engine.transcript.length) {
    els.transcript.innerHTML = '<div class="transcript-empty">No lines yet. Say hello to Jay and Sunghoon, or press <strong>Let them talk</strong> and watch them riff.</div>';
    return;
  }
  els.transcript.innerHTML = engine.transcript.map((entry) => {
    if (entry.speaker === 'user') {
      return `<div class="t-entry user" data-entry="${esc(entry.id)}"><span class="t-avatar" aria-hidden="true">YOU</span><div class="t-body"><div class="t-head"><span class="t-name">You</span></div><div class="t-text">${esc(entry.text)}</div></div></div>`;
    }
    const c = CHARACTERS[entry.speaker];
    const offline = entry.online === false;
    const tag = offline ? '<span class="t-tag t-offline">Offline understudy</span>' : `<span class="t-tag">${esc(PROVIDER_LABEL[entry.provider] || entry.provider || 'AI')}</span>`;
    return `<div class="t-entry" data-entry="${esc(entry.id)}" style="--entry-accent:${c.colors.primary}"><span class="t-avatar" aria-hidden="true">${esc(c.shortName[0])}</span><div class="t-body"><div class="t-head"><span class="t-name">${esc(c.shortName)}</span>${tag}</div><div class="t-text">${esc(entry.text)}</div></div></div>`;
  }).join('');
  requestAnimationFrame(() => { els.transcript.scrollTop = els.transcript.scrollHeight; });
}

function markTranscriptSpeaking(entryId) {
  $$('.t-entry', els.transcript).forEach((el) => el.classList.toggle('is-speaking', el.dataset.entry === entryId));
  const active = $(`.t-entry[data-entry="${CSS.escape(entryId || '')}"]`, els.transcript);
  if (active) active.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
}

function updateProviderBanner(entry) {
  if (!entry) return;
  const offline = entry.online === false || entry.fallback === true;
  state.lastProvider = entry.provider || (offline ? 'offline-understudy' : 'unknown');
  state.lastNotice = entry.notice || '';
  if (offline) {
    els.providerChip.className = 'chip chip-offline';
    els.providerChip.innerHTML = '<i></i><span>Offline understudy</span>';
    els.providerChip.title = entry.notice || 'Generative providers were unavailable; this line is local and rule-based.';
    els.offlineBanner.hidden = false;
    els.offlineBannerText.textContent = entry.notice || 'Free AI endpoint unavailable — local understudy is covering.';
  } else {
    els.providerChip.className = 'chip chip-live';
    els.providerChip.innerHTML = `<i></i><span>Live AI · ${esc(PROVIDER_LABEL[entry.provider] || entry.provider || 'online')}</span>`;
    els.providerChip.title = `Generated by ${entry.provider || 'provider'} · ${entry.latencyMs || 0} ms`;
    els.offlineBanner.hidden = true;
  }
  renderDiag();
}

function reactListener(speakerId, cues, textLength) {
  const listenerId = speakerId === 'jay' ? 'sunghoon' : 'jay';
  const listener = actors[listenerId];
  if (!listener?.ready || !listener.autoExpression) return;
  let gesture = 'none';
  if (cues.gesture === 'surprise' || cues.mood === 'surprised') gesture = 'Surprise';
  else if (cues.gesture === 'shake' || cues.mood === 'angry') gesture = 'ShakeHead';
  else if (cues.gesture === 'laugh' || cues.mood === 'happy' || cues.mood === 'playful') gesture = cues.mood === 'playful' && listenerId === 'sunghoon' ? 'Nod' : 'Nod';
  else if (cues.gesture === 'guitar') gesture = listenerId === 'sunghoon' ? 'Nod' : 'CrossArms';
  else if (cues.mood === 'sad') gesture = 'Nod';
  listener.setExpression(cues.mood === 'angry' ? (listenerId === 'sunghoon' ? 'surprised' : 'playful') : cues.mood, { holdMs: Math.max(2800, Math.min(5200, textLength * 42)), force: true });
  if (gesture !== 'none') listener.triggerAction(gesture, { keepExpression: true });
}

function wireEngine() {
  const api = createApiClient({ baseUrl: '' });
  speech = new SpeechOutput({
    onViseme: (active) => {
      const id = state.speakingActorId;
      const actor = actors[id];
      if (actor) actor.setViseme(active);
      state.visemeStrength = active?.strength || 0;
    },
    onState: (speechState, detail = {}) => {
      if (speechState === 'speaking') {
        const engineName = detail.engine || 'audio';
        state.speechEngine = engineName;
        const nice = engineName === 'edge-tts' ? 'Voice: edge-tts · neural' : engineName === 'speechSynthesis' ? 'Voice: browser synth' : 'Voice: timer fallback';
        els.ttsEngineChip.textContent = nice;
        els.ttsEngineChip.title = engineName === 'edge-tts' ? 'High-quality neural TTS from the local /api/tts endpoint with real word-boundary timings.' : `edge-tts unavailable${detail.reason ? ` (${detail.reason})` : ''}; using browser speechSynthesis with estimated viseme timing.`;
      } else if (speechState === 'idle') {
        state.visemeStrength = 0;
        setTtsChipDefault();
      }
      syncUI();
    },
    onTimeline: (timeline) => { state.timeline = timeline; },
  });
  stt = new SpeechInput({
    onState: (sttState) => {
      state.listening = sttState === 'listening';
      els.micBtn.classList.toggle('is-listening', state.listening);
      els.micBtn.setAttribute('aria-pressed', String(state.listening));
      els.listeningHint.hidden = !state.listening;
      els.input.placeholder = state.listening ? 'Listening… speak your line' : (state.target === 'group' ? 'Say something to the duet…' : `Say something to ${CHARACTERS[state.target].shortName}…`);
    },
    onInterim: (text) => { els.input.value = text; autoGrowInput(); },
    onFinal: (text) => {
      els.input.value = text; autoGrowInput();
      if (!engine.busy) sendMessage(); else toast('They are still talking — press stop first.');
    },
    onError: (message) => { toast(message, { tone: 'warn', ms: 5200 }); els.listeningHint.hidden = true; els.micBtn.classList.remove('is-listening'); els.micBtn.setAttribute('aria-pressed', 'false'); },
  });
  state.browserMic = stt.supported;

  engine = new DialogueEngine({
    api,
    speakFn: async (entry, signal) => {
      await speech.prime();
      await speech.speak(entry, signal);
    },
    onTranscript: (entry) => { renderTranscript(); },
    onStatus: ({ phase, detail, speaker }) => {
      if (phase === 'thinking') {
        const targetId = state.target === 'group' ? (state.activeId || 'jay') : state.target;
        const def = CHARACTERS[targetId];
        const lookingFor = state.target === 'group' && /setting the scene|thinking/i.test(detail || '');
        if (/setting the scene/i.test(detail || '')) {
          setNowPlaying({ kind: 'thinking', accent: def.colors.primary, label: 'In the wings', name: 'Setting the scene', detail: 'The director is drafting an improvised duet…' });
        } else {
          setNowPlaying({ kind: 'thinking', accent: def.colors.primary, label: 'In the wings', name: `${def.shortName} is thinking`, detail: detail || 'Finding the perfect reply…' });
        }
      } else if (phase === 'error') {
        setNowPlaying({ kind: 'idle', accent: CHARACTERS.jay.colors.primary, label: 'Cue missed', name: 'Something went wrong', detail: detail || 'Please try again.' });
        toast(detail || 'Conversation failed', { tone: 'warn' });
      } else if (phase === 'idle') {
        if (!state.speakingActorId) idleNowPlaying();
        scheduleHideSubtitle(1400);
      }
      syncUI();
    },
    onTurnStart: (entry) => {
      clearTimeout(state.subtitleTimer);
      const actor = actors[entry.speaker];
      const cues = resolveCues(entry.text, { mood: entry.mood, gesture: entry.gesture });
      entry.cues = cues;
      state.speakingActorId = entry.speaker;
      if (actor) {
        actor.setSpeaking(true);
        if (actor.autoExpression) actor.react({ mood: cues.mood, gesture: cues.gesture, intensity: cues.intensity, textLength: entry.text.length });
      }
      reactListener(entry.speaker, cues, entry.text.length);
      showSubtitle(entry, cues);
      markTranscriptSpeaking(entry.id);
      const def = CHARACTERS[entry.speaker];
      const off = entry.online === false;
      setNowPlaying({ kind: 'speaking', accent: def.colors.primary, label: off ? 'Offline understudy · speaking' : 'Now speaking', name: def.name, detail: `${def.title} · ${off ? 'local rule-based understudy' : (PROVIDER_LABEL[entry.provider] || 'live AI')}` });
      updateProviderBanner(entry);
      idleNowPlayingIfStale(entry);
      syncUI();
    },
    onTurnEnd: (entry) => {
      const actor = actors[entry.speaker];
      if (actor) actor.setSpeaking(false);
      if (state.speakingActorId === entry.speaker) state.speakingActorId = null;
      markTranscriptSpeaking(null);
      state.visemeStrength = 0;
      if (!engine.busy) idleNowPlaying();
      scheduleHideSubtitle(1600);
      syncUI();
    },
    onStop: () => {
      // Called by the engine before every new run and on explicit stop.
      clearTimeout(state.subtitleTimer);
      state.speakingActorId = null;
      state.visemeStrength = 0;
      for (const id of CHARACTER_ORDER) { const actor = actors[id]; if (actor?.ready) { actor.setSpeaking(false); actor.setViseme(null); } }
      markTranscriptSpeaking(null);
      hideSubtitle();
      idleNowPlaying();
      syncUI();
    },
  });
  engine.setTarget(state.target);
  engine.setActiveCharacter(state.activeId);
}

function idleNowPlayingIfStale() { /* hook kept for symmetry; now-playing is updated on turn start */ }

async function sendMessage() {
  const text = els.input.value.trim();
  if (!text) { toast('Give them a line to work with first.'); els.input.focus(); return { ok: false, reason: 'empty' }; }
  if (engine.busy) { toast('They are still talking — press stop to interrupt.'); return { ok: false, reason: 'busy' }; }
  if (!state.ready) { toast('The stage is still loading. One moment…', { tone: 'warn' }); return { ok: false, reason: 'not-ready' }; }
  if (stt.listening) stt.stop();
  state.lastUserText = text;
  els.input.value = ''; autoGrowInput();
  await speech.prime();
  const result = await engine.sendUserMessage(text);
  if (result?.error) toast(result.error, { tone: 'warn' });
  return result;
}

async function letThemTalk({ topic = null, turns = null, opener = null } = {}) {
  if (engine.busy) { toast('They are already mid-scene — press stop to interrupt.'); return { ok: false, reason: 'busy' }; }
  if (!state.ready) { toast('The stage is still loading. One moment…', { tone: 'warn' }); return { ok: false, reason: 'not-ready' }; }
  if (stt.listening) stt.stop();
  const prompt = topic ?? (els.input.value.trim() || '');
  if (prompt) { els.input.value = ''; autoGrowInput(); }
  await speech.prime();
  return engine.letThemTalk({ topic: prompt, turns: turns || state.duetTurns, opener: opener || state.activeId });
}

function stopEverything() {
  if (stt?.listening) stt.stop();
  if (engine?.busy) engine.stop();
  else {
    speech?.stop();
    for (const id of CHARACTER_ORDER) { const actor = actors[id]; if (actor?.ready) { actor.setSpeaking(false); actor.setViseme(null); } }
    state.speakingActorId = null; state.visemeStrength = 0;
    hideSubtitle(); idleNowPlaying(); syncUI();
  }
}

// ---------------------------------------------------------------------------
// Direct controls
// ---------------------------------------------------------------------------
function triggerGesture(action, id = state.activeId) {
  const actor = actors[id];
  if (!actor?.ready) return { ok: false, reason: 'not-ready' };
  const res = actor.triggerAction(action);
  syncUI();
  return res;
}

function triggerMotion(id) {
  const jay = actors.jay, sun = actors.sunghoon;
  if (id === 'sit') {
    const actor = getActor();
    if (!actor?.ready) return { ok: false, reason: 'not-ready' };
    const res = actor.toggleSit();
    syncUI();
    return res;
  }
  if (id === 'turn') {
    const actor = getActor();
    if (!actor?.ready) return { ok: false, reason: 'not-ready' };
    const res = actor.triggerAction('Turn');
    syncUI();
    return res;
  }
  const allReady = CHARACTER_ORDER.every((k) => actors[k]?.ready);
  if (!allReady) {
    // With one loaded actor, still let them move on their own.
    const only = CHARACTER_ORDER.find((k) => actors[k]?.ready);
    if (!only) return { ok: false, reason: 'not-ready' };
  }
  const setTravel = (actor, toX, yaw, motion, duration) => {
    if (!actor?.ready) return;
    actor.setSpeaking(false);
    actor.triggerAction('Idle');
    actor.travelTo({ x: toX, z: 0.02, yaw, motion, duration, onArrive: () => { if (state.cameraPreset !== 'wide') setCameraPreset(state.cameraPreset); syncUI(); } });
  };
  if (id === 'walk') {
    setTravel(jay, -0.56, Math.PI / 2, 'Walk', 1.75);
    setTravel(sun, 0.56, -Math.PI / 2, 'Walk', 1.75);
    toast('They meet centre stage, face to face.');
  } else if (id === 'run') {
    setTravel(jay, -0.56, Math.PI / 2, 'Run', 0.9);
    setTravel(sun, 0.56, -Math.PI / 2, 'Run', 0.9);
    toast('A quick dash into the shared spotlight.');
  } else if (id === 'apart') {
    setTravel(jay, CHARACTERS.jay.stage.x, CHARACTERS.jay.stage.rotY, 'Walk', 1.6);
    setTravel(sun, CHARACTERS.sunghoon.stage.x, CHARACTERS.sunghoon.stage.rotY, 'Walk', 1.6);
    toast('Back to their marks.');
  } else if (id === 'dance') {
    for (const k of CHARACTER_ORDER) {
      const actor = actors[k];
      if (!actor?.ready) continue;
      actor.setSpeaking(false);
      actor.triggerAction('Dance');
    }
    toast('Midnight dance break!');
  }
  syncUI();
  return { ok: true };
}

function onExpressionClick(name) {
  const actor = getActor();
  if (!actor?.ready) return;
  // Manual expression choice stays until the user picks another (or a new line auto-reacts when Auto is on).
  actor.setExpression(name, { holdMs: 0, force: true });
  syncUI();
}

function setAutoExpression(enabled) {
  for (const k of CHARACTER_ORDER) { const actor = actors[k]; if (actor) actor.autoExpression = enabled; }
  els.autoExpressionToggle.classList.toggle('is-on', enabled);
  els.autoExpressionToggle.setAttribute('aria-checked', String(enabled));
}

function autoGrowInput() {
  const el = els.input;
  el.style.height = 'auto';
  el.style.height = `${Math.min(110, Math.max(34, el.scrollHeight))}px`;
}

// ---------------------------------------------------------------------------
// Health, diagnostics, sync
// ---------------------------------------------------------------------------
async function refreshHealth() {
  try {
    const res = await fetch('/api/health', { cache: 'no-store' });
    state.health = await res.json();
  } catch (err) { state.health = null; state.healthError = String(err?.message || err); }
  updateProviderChipFromHealth();
  setTtsChipDefault();
  renderDiag();
}

function updateProviderChipFromHealth() {
  if (state.lastProvider) return; // last turn label is more specific
  const h = state.health;
  if (!h) { els.providerChip.className = 'chip chip-neutral'; els.providerChip.innerHTML = '<i></i><span>Backend offline</span>'; return; }
  const online = (h.providers || []).filter((p) => p.online);
  if (!online.length) {
    els.providerChip.className = 'chip chip-offline';
    els.providerChip.innerHTML = '<i></i><span>Offline understudy</span>';
    els.providerChip.title = 'No generative provider is configured; every line is from the clearly-labelled local understudy.';
  } else if (h.cooldownRemaining > 0) {
    els.providerChip.className = 'chip chip-thinking';
    els.providerChip.innerHTML = `<i></i><span>Free AI cooling · ${h.cooldownRemaining}s</span>`;
    els.providerChip.title = 'The anonymous free endpoint allows about one reply every 45 seconds. A line sent now uses the offline understudy.';
  } else {
    els.providerChip.className = 'chip chip-live';
    els.providerChip.innerHTML = '<i></i><span>Live AI · free tier</span>';
    els.providerChip.title = `Provider chain: ${(h.providers || []).map((p) => p.id).join(' → ')}`;
    els.offlineBanner.hidden = true;
  }
}

function renderDiagnosticsFromState() {
  if (!els.diagContent) return;
  const h = state.health;
  const chain = h?.providers?.map((p) => p.id).join(' → ') || 'checking…';
  const cooldown = h?.cooldownRemaining ?? 0;
  const sessionShort = engine ? engine.sessionId.slice(-8) : '—';
  let html = '';
  html += `<div class="diag-block"><h4>Stage runtime <em id="diagFps">${Math.round(state.fps)} fps</em></h4>
    <div class="diag-row"><span>Renderer</span><strong>${esc(diagnosticsState.vendor)} · ${esc(diagnosticsState.webgl)}</strong></div>
    <div class="diag-row"><span>GPU</span><strong title="${esc(diagnosticsState.renderer)}">${esc(String(diagnosticsState.renderer).slice(0, 34) || 'WebGL')}</strong></div>
    <div class="diag-row"><span>Actors on stage</span><strong class="${state.ready ? 'ok' : 'warn'}">${CHARACTER_ORDER.filter((id) => state.loaded[id]).length}/2 loaded</strong></div>
    <div class="diag-row"><span>Camera</span><strong>${esc(state.cameraPreset)}${camTween ? ' · moving' : ''}</strong></div>
    <div class="diag-row"><span>Session</span><strong>${esc(sessionShort)}</strong></div></div>`;

  html += `<div class="diag-block"><h4>AI director <em>${esc(state.lastProvider ? (PROVIDER_LABEL[state.lastProvider] || state.lastProvider) : 'awaiting first line')}</em></h4>
    <div class="diag-row"><span>Provider chain</span><strong class="${state.lastProvider === 'offline-understudy' ? 'warn' : ''}">${esc(chain)}</strong></div>
    <div class="diag-row"><span>Addressing</span><strong>${state.target === 'group' ? 'Duet (director picks)' : CHARACTERS[state.target].shortName}</strong></div>
    <div class="diag-row"><span>Free-tier cooldown</span><strong class="${cooldown > 0 ? 'warn' : ''}">${cooldown > 0 ? `${cooldown}s` : 'none'}</strong></div>
    <div class="diag-row"><span>Last line</span><strong class="${state.lastProvider === 'offline-understudy' ? 'warn' : (state.lastProvider ? 'ok' : '')}">${esc(state.lastProvider || '—')}</strong></div>
    ${state.lastNotice ? `<div class="diag-row"><span>Notice</span><strong class="warn">${esc(String(state.lastNotice).slice(0, 110))}</strong></div>` : ''}</div>`;

  html += `<div class="diag-block"><h4>Speech <em>${esc(state.speechEngine || 'idle')}</em></h4>
    <div class="diag-row"><span>Neural TTS</span><strong class="${h?.tts?.installed ? 'ok' : 'warn'}">${h ? (h.tts.installed ? 'edge-tts installed' : 'missing · browser fallback') : 'checking…'}</strong></div>
    <div class="diag-row"><span>Browser STT</span><strong class="${state.browserMic ? 'ok' : 'warn'}">${state.browserMic ? 'SpeechRecognition ready' : 'unavailable · type instead'}</strong></div>
    <div class="diag-row"><span>Voice cache</span><strong>${h?.tts?.cache?.entries ?? 0} clips · ${Math.round((h?.tts?.cache?.bytes || 0) / 1024)} KB</strong></div>
    <div class="diag-row"><span>Playback state</span><strong>${esc(speech?.state || 'idle')}</strong></div></div>`;

  for (const id of CHARACTER_ORDER) {
    const c = CHARACTERS[id];
    const d = actors[id]?.getDiagnostics?.();
    if (!d) {
      html += `<div class="diag-block"><h4>${esc(c.shortName)} <em class="${state.errors[id] ? 'bad' : ''}">${state.errors[id] ? 'failed' : 'loading…'}</em></h4>
        ${state.errors[id] ? `<div class="diag-row"><span>Error</span><strong class="bad">${esc(String(state.errors[id]).slice(0, 120))}</strong></div>` : ''}</div>`;
      continue;
    }
    const native = d.clips;
    const quarantined = d.quarantinedClips || [];
    const missing = d.expectedClips.filter((n) => !(d.allClips || native).includes(n));
    const procFallback = ['CrossArms', 'Turn', 'Dance', 'Think', 'StandUp', 'Cheer', 'Bow'].filter((n) => !native.includes(n));
    const rootOnly = d.rig?.mode === 'root-morph-only';
    html += `<div class="diag-block"><h4>${esc(c.shortName)} <em>${d.rawClips.length} GLB clip${d.rawClips.length === 1 ? '' : 's'} · ${d.bones.length} bones</em></h4>
      <div class="diag-row"><span>GLB status</span><strong class="${d.ready ? 'ok' : 'bad'}">${d.ready ? `loaded in ${d.loadMs} ms` : 'not ready'}</strong></div>
      <div class="diag-row"><span>Rig policy</span><strong class="${rootOnly ? 'warn' : 'ok'}">${rootOnly ? 'Idle/Guitar + morphs + root only' : 'full rig enabled'}</strong></div>
      <div class="diag-row"><span>Base clip</span><strong>${esc(d.baseClip || 'none → procedural')}</strong></div>
      <div class="diag-row"><span>Morph targets</span><strong class="${d.morphs.hasMorphs ? 'ok' : 'warn'}">${d.morphs.hasMorphs ? `${d.morphs.targetCount} targets · ${d.morphs.meshCount} meshes` : 'none → bone fallback'}</strong></div>
      <div class="diag-row"><span>Action · source</span><strong>${esc(d.state.action)} · ${esc(d.state.source)}</strong></div>
      <div class="diag-row"><span>Expression</span><strong>${esc(d.state.expression)} · ${d.morphApplied} channels live</strong></div>
      <div class="diag-row"><span>Position</span><strong>x ${d.state.position.x} · z ${d.state.position.z} · yaw ${d.state.yaw}</strong></div>
      <div class="clip-chips">${native.map((n) => `<span class="clip-chip" title="Enabled native clip">${esc(n)}</span>`).join('')}${quarantined.map((n) => `<span class="clip-chip off-chip" title="Present in GLB but disabled: visual QA showed skinning deformation on this rig">${esc(n)} · quarantined</span>`).join('')}${missing.filter((n) => !quarantined.includes(n)).map((n) => `<span class="clip-chip proc-chip" title="No clip in this GLB${procFallback.includes(n) ? ' — safe fallback available' : ''}">${esc(n)} · none</span>`).join('')}</div>
      ${d.morphs.hasMorphs ? `<div class="clip-chips">${d.morphs.rawNames.slice(0, 26).map((n) => `<span class="clip-chip proc-chip">${esc(n)}</span>`).join('')}${d.morphs.rawNames.length > 26 ? `<span class="clip-chip proc-chip">+${d.morphs.rawNames.length - 26}</span>` : ''}</div>` : ''}
    </div>`;
  }
  els.diagContent.innerHTML = html;
}

function renderDiag() { renderDiagnosticsFromState(); }

let syncAccumulator = 0;
function syncUI() {
  const actor = getActor();
  const diag = actor?.getDiagnostics?.();
  // Expression buttons reflect the active actor.
  if (diag) {
    $$('.expression-btn', els.expressionGrid).forEach((b) => b.classList.toggle('is-active', b.dataset.expression === diag.state.expression));
    // Gesture playing state.
    $$('.gesture-btn', els.gestureGrid).forEach((b) => {
      const action = b.dataset.action;
      const active = (diag.state.nativeAction === action) || (diag.state.proceduralAction === action) || (action === 'Talk' && diag.state.speaking && !diag.state.nativeAction);
      b.classList.toggle('is-playing', !!active);
    });
    // Motion buttons.
    const anyTravel = CHARACTER_ORDER.some((id) => actors[id]?.ready && actors[id].travel?.active && !actors[id].travel.spin);
    const travelMotion = CHARACTER_ORDER.map((id) => actors[id]?.ready && actors[id].travel?.active ? actors[id].travel.motion : null).find(Boolean);
    $$('.motion-btn', els.motionList).forEach((b) => {
      let on = false;
      if (b.dataset.motion === 'walk' || b.dataset.motion === 'run') on = anyTravel && travelMotion === b.dataset.action;
      else if (b.dataset.motion === 'apart') on = anyTravel && travelMotion === 'Walk' && actors.jay?.group.position.x < 0 && actors.sunghoon?.group.position.x > 0 && Math.abs((actors.jay?.group.position.x ?? -1) - CHARACTERS.jay.stage.x) < 0.08;
      else if (b.dataset.motion === 'sit') on = !!actor?.seated;
      else if (b.dataset.motion === 'turn') on = diag.state.nativeAction === 'Turn' || diag.state.proceduralAction === 'Turn';
      else if (b.dataset.motion === 'dance') on = diag.state.nativeAction === 'Dance' || diag.state.proceduralAction === 'Dance';
      b.classList.toggle('is-active', !!on);
    });
    const lip = state.visemeStrength || 0;
    els.lipMeter.style.transform = `scaleX(${clamp(lip / 1.15, 0, 1).toFixed(3)})`;
    els.lipState.textContent = actor?.speaking ? (lip > 0.05 ? 'Viseme active' : 'Between words') : 'Resting';
    const m = diag.morphs;
    const liveChannels = diag.morphApplied || 0;
    els.morphMeter.style.transform = `scaleX(${m.hasMorphs ? clamp(liveChannels / Math.max(3, m.targetCount * 0.4), 0, 1).toFixed(3) : 0})`;
    els.morphState.textContent = m.hasMorphs ? `${liveChannels} active` : 'bone fallback';
  }
  const busy = !!engine?.busy;
  els.composer.classList.toggle('is-busy', busy);
  els.sendBtn.disabled = busy || !state.ready || state.modelsLoading;
  const speechActive = !!speech && speech.state !== 'idle';
  els.stopBtn.disabled = !(busy || speechActive);
  els.micBtn.disabled = !state.ready || state.modelsLoading;
}

// ---------------------------------------------------------------------------
// Event wiring
// ---------------------------------------------------------------------------
function closeDrawers() {
  els.leftSidebar.classList.remove('is-open');
  els.studioPanel.classList.remove('is-open');
  els.scrim.hidden = true;
}
function openDrawer(sidebar) {
  closeDrawers();
  sidebar.classList.add('is-open');
  els.scrim.hidden = false;
}
function switchTab(tab) {
  if (!['motion', 'face', 'system'].includes(tab)) return;
  state.tab = tab;
  $$('.tabs button').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.tab === tab)));
  $$('.tab-panel').forEach((p) => { p.hidden = p.id !== `tab-${tab}`; });
  if (tab === 'system') { refreshHealth(); renderDiag(); }
}

function wireEvents() {
  // Cast cards.
  els.castCards.addEventListener('click', (e) => {
    const card = e.target.closest('[data-actor]');
    if (!card) return;
    setActiveActor(card.dataset.actor, { fromCast: true });
    toast(`${CHARACTERS[card.dataset.actor].name} takes the spotlight.`);
  });
  els.modeSegment.addEventListener('click', (e) => {
    const btn = e.target.closest('button[data-target]');
    if (btn) setTarget(btn.dataset.target);
  });
  els.quickPrompts.addEventListener('click', (e) => {
    const chip = e.target.closest('[data-prompt]');
    if (!chip) return;
    if (engine.busy) { toast('They are still talking — press stop first.'); return; }
    els.input.value = chip.dataset.prompt; autoGrowInput(); sendMessage();
  });
  els.clearTranscriptBtn.addEventListener('click', () => {
    if (engine.busy) return;
    engine.transcript.length = 0; engine.lastSpeaker = null;
    renderTranscript(); hideSubtitle(); state.lastUserText = '';
    toast('Transcript and scene memory cleared.');
  });
  els.letTalkBtn.addEventListener('click', () => { if (!engine.busy) letThemTalk(); });
  els.duetCountPill.addEventListener('click', (e) => {
    e.stopPropagation(); e.preventDefault();
    state.duetTurns = state.duetTurns === 2 ? 4 : state.duetTurns === 4 ? 6 : 2;
    els.duetCountPill.textContent = `${state.duetTurns} lines`;
    toast(`Duet length: ${state.duetTurns} alternating lines.`);
  });

  // Camera presets.
  els.cameraBar.addEventListener('click', (e) => {
    const btn = e.target.closest('button[data-preset]');
    if (!btn) return;
    setCameraPreset(btn.dataset.preset);
    if (state.activeId && (btn.dataset.preset.startsWith('jay') || btn.dataset.preset.startsWith('sunghoon'))) updateActorUI();
  });

  // Studio tabs & buttons.
  $$('.tabs button').forEach((b) => b.addEventListener('click', () => switchTab(b.dataset.tab)));
  els.diagnosticsTopBtn?.addEventListener('click', () => { switchTab('system'); if (window.innerWidth <= 1140) openDrawer(els.studioPanel); renderDiag(); });
  els.refreshDiagBtn.addEventListener('click', () => refreshHealth());
  els.reloadModelsBtn.addEventListener('click', () => loadModels({ reload: true }));
  els.stageError.addEventListener('click', (e) => {
    if (e.target.closest('[data-retry-models]')) loadModels({ reload: true });
    if (e.target.closest('[data-open-diag]')) { switchTab('system'); if (window.innerWidth <= 1140) openDrawer(els.studioPanel); }
  });
  els.motionList.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-motion]');
    if (!btn) return;
    const res = triggerMotion(btn.dataset.motion);
    if (res && res.ok === false && res.reason) {
      const who = CHARACTERS[state.activeId]?.shortName || 'This performer';
      toast(res.reason === 'not-ready' ? 'The stage is still loading. One moment…' : `${who} can't take a seat on this rig — switch the spotlight to Sunghoon and try again.`, { tone: 'warn', ms: 4600 });
    }
  });
  els.gestureGrid.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-action]');
    if (!btn) return;
    if (!state.ready) { toast('The stage is still loading. One moment…', { tone: 'warn' }); return; }
    const res = triggerGesture(btn.dataset.action, state.activeId);
    if (!res.ok) toast('That move is not available right now.', { tone: 'warn' });
  });
  els.expressionGrid.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-expression]');
    if (!btn) return;
    if (!state.ready) { toast('The stage is still loading. One moment…', { tone: 'warn' }); return; }
    onExpressionClick(btn.dataset.expression);
  });
  els.autoExpressionToggle.addEventListener('click', () => {
    const next = !els.autoExpressionToggle.classList.contains('is-on');
    setAutoExpression(next);
    toast(next ? 'Auto-reactions on: their faces and gestures will follow each line.' : 'Auto-reactions off: expressions stay where you set them.');
  });

  // Composer.
  els.composer.addEventListener('submit', (e) => { e.preventDefault(); sendMessage(); });
  els.input.addEventListener('input', autoGrowInput);
  els.input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); if (!engine.busy) sendMessage(); }
    if (e.key === 'Escape') { els.input.blur(); }
  });
  els.micBtn.addEventListener('click', async () => {
    await speech?.prime();
    if (!stt) return;
    if (!stt.supported) { toast('Speech recognition is not supported in this browser. Text entry works everywhere.', { tone: 'warn', ms: 5000 }); return; }
    if (engine.busy) { toast('They are still talking — press stop before using the mic.'); return; }
    stt.toggle();
  });
  els.stopBtn.addEventListener('click', stopEverything);
  els.offlineRetryBtn.addEventListener('click', () => {
    if (engine.busy) { toast('Give them a moment before retrying the live endpoint.'); return; }
    if (!state.lastUserText) { toast('Send a line first, then I can retry it on the live endpoint.'); return; }
    state.lastProvider = null;
    engine.sendUserMessage(state.lastUserText);
  });

  // Mobile drawers.
  els.mobileCastBtn.addEventListener('click', () => openDrawer(els.leftSidebar));
  els.mobileStudioBtn.addEventListener('click', () => openDrawer(els.studioPanel));
  els.studioCloseBtn.addEventListener('click', closeDrawers);
  els.scrim.addEventListener('click', closeDrawers);
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      if (!els.scrim.hidden) { closeDrawers(); return; }
      const tag = document.activeElement?.tagName;
      if (tag !== 'TEXTAREA' && tag !== 'INPUT' && (engine?.busy || speech?.state !== 'idle')) stopEverything();
    }
  });

  window.addEventListener('unhandledrejection', (e) => {
    const msg = String(e.reason?.message || e.reason || '');
    if (msg.includes('AbortError') || msg.includes('Speech interrupted')) return;
    state.consoleErrors = state.consoleErrors || []; state.consoleErrors.push(`unhandledrejection: ${msg}`);
  });
}

// ---------------------------------------------------------------------------
// Render loop
// ---------------------------------------------------------------------------
let uiAccumulator = 0;
function animate() {
  requestAnimationFrame(animate);
  if (!renderer) return;
  const dt = Math.min(clock.getDelta(), state.lite ? 0.16 : 0.06);
  const elapsed = clock.elapsedTime;
  state.frames++; state.fpsTime += dt;
  if (state.fpsTime >= 0.5) { state.fps = state.frames / state.fpsTime; state.frames = 0; state.fpsTime = 0; const el = $('#diagFps'); if (el) el.textContent = `${Math.round(state.fps)} fps`; }

  updateCameraTween(dt);
  for (const id of CHARACTER_ORDER) { const actor = actors[id]; if (actor?.ready) actor.update(dt, elapsed); }
  if (speech) speech.tick();
  // Environment motion.
  if (stage.stars) stage.stars.rotation.y = Math.sin(elapsed * 0.045) * 0.035;
  if (stage.dust) { stage.dust.rotation.y = elapsed * 0.018; stage.dust.position.y = Math.sin(elapsed * 0.21) * 0.06; }
  stage.archGlow.forEach((m, i) => { m.material.opacity = 0.86 + 0.09 * Math.sin(elapsed * 0.9 + i * 0.9); });

  controls.update();
  renderer.render(scene, camera);
  updateNameTags();

  // Subtitle progress + live meter.
  const prog = speech?.progress?.();
  if (prog && state.speakingActorId) {
    els.subtitleProgress.style.transform = `scaleX(${prog.ratio.toFixed(4)})`;
    state.visemeStrength = Math.max(state.visemeStrength || 0, 0);
    els.lipMeter.style.transform = `scaleX(${clamp((state.visemeStrength || 0) / 1.15, 0, 1).toFixed(3)})`;
    els.lipState.textContent = (state.visemeStrength || 0) > 0.05 ? 'Viseme active' : 'Between words';
  } else if (!state.speakingActorId) {
    els.lipMeter.style.transform = 'scaleX(0)';
  }

  uiAccumulator += dt;
  if (uiAccumulator >= 0.16) { uiAccumulator = 0; syncUI(); }
}

// ---------------------------------------------------------------------------
// Public QA / integration API
// ---------------------------------------------------------------------------
function buildStudioApi() {
  return {
    version: '1.0.0',
    get ready() { return state.ready && !state.modelsLoading; },
    get bootError() { return state.bootError; },
    get state() { return state; },
    get characters() { return actors; },
    get transcript() { return engine?.transcript || []; },
    get sessionId() { return engine?.sessionId || null; },
    get speech() { return speech; },
    get engine() { return engine; },
    get camera() { return camera; },
    get controls() { return controls; },
    get renderer() { return renderer; },
    get scene() { return scene; },
    get diagnostics() { return { jay: actors.jay?.getDiagnostics?.() || null, sunghoon: actors.sunghoon?.getDiagnostics?.() || null }; },
    getDiagnostics() { return { state: { ready: state.ready, activeId: state.activeId, target: state.target, cameraPreset: state.cameraPreset, lastProvider: state.lastProvider, speechState: speech?.state, speechEngine: state.speechEngine, listening: !!state.listening, consoleErrors: state.consoleErrors || [] }, jay: actors.jay?.getDiagnostics?.() || null, sunghoon: actors.sunghoon?.getDiagnostics?.() || null, health: state.health }; },
    triggerGesture, triggerMotion,
    setExpression(name, id = state.activeId) { const a = actors[id]; if (!a?.ready) return false; const ok = a.setExpression(name, { holdMs: 0, force: true }); syncUI(); return ok; },
    setActive(id) { setActiveActor(id); },
    setTarget,
    setCameraPreset,
    sendMessage, letThemTalk, stop: stopEverything,
    activatePreset(key) { return setCameraPreset(key); },
    refreshHealth, reloadModels: () => loadModels({ reload: true }),
    async speakTest(text = 'Testing one, two, three.', id = state.activeId) {
      if (!state.ready) return { ok: false, reason: 'not-ready' };
      await speech.prime();
      state.speakingActorId = id;
      const actor = actors[id]; actor.setSpeaking(true);
      try { await speech.speak({ speaker: id, text }, new AbortController().signal); } finally { actor.setSpeaking(false); state.speakingActorId = null; }
      return { ok: true };
    },
    renderNow() { if (renderer) { renderer.render(scene, camera); updateNameTags(); } },
    projectActor(id) { const a = actors[id]; if (!a || !camera) return null; const v = new THREE.Vector3(a.group.position.x, 0.93, a.group.position.z).project(camera); return { x: (v.x * 0.5 + 0.5), y: (-v.y * 0.5 + 0.5), z: v.z }; },
  };
}

// ---------------------------------------------------------------------------
// Boot
// ---------------------------------------------------------------------------
async function boot() {
  buildCastCards();
  buildStudioControls();
  buildQuickPrompts();
  setAccent(state.activeId);
  renderTranscript();
  // Wire events that don't need the engine first? Engine must exist before events.
  try {
    buildStage();
  } catch (err) {
    state.bootError = String(err?.message || err);
    els.stageLoading.classList.add('is-hidden');
    showStageError('WebGL could not start on this device.', state.bootError, false);
    els.app.dataset.ready = 'false';
    // Still create engine/speech so the rest of the UI is inspectable.
    wireEngine();
    wireEvents();
    window.__studio = buildStudioApi();
    return;
  }
  wireEngine();
  wireEvents();
  window.__studio = buildStudioApi();
  animate();
  await refreshHealth();
  await loadModels();
  // Refresh health again after any provider state changes from preload.
  setTimeout(refreshHealth, 1500);
  // Keep the free-tier cooldown countdown and provider chip current.
  setInterval(() => { if (!document.hidden) refreshHealth(); }, 10000);
}

boot().catch((err) => {
  state.bootError = String(err?.stack || err);
  state.consoleErrors = state.consoleErrors || []; state.consoleErrors.push(state.bootError);
  console.error('[midnight-duet] boot failed', err);
  els.stageLoading?.classList.add('is-hidden');
  showStageError('The studio hit an unexpected snag.', err?.message || String(err), true);
  window.__studio = window.__studio || buildStudioApi();
});

// Export for any embedder that wants a handle without the global.
export { state, actors };
