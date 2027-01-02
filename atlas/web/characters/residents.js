import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { camera, renderer, scene, uiState, walk } from '../core/scene.js';
import { FIRE_SITE, colliders, terrainHeight } from '../world/terrain.js';
import { life } from '../world/environment.js';

// ---------------------------------------------------------------------------
// Marshall Lee (Jay) & Prince Gumball (Sunghoon): living at the fireside
// ---------------------------------------------------------------------------
// Two quiet residents, built from the real 3D character models (Jay Complete
// V6 and Sunghoon Complete V47, web-ready exports) with the old cutout sprites
// kept only as a load fallback. There is no nameplate, prompt, menu or dialogue
// for them: they follow their own small routine (make music, warm up, practise
// a flourish, watch the hill), keep one another company, and simply react when
// a visitor clicks or walks up to them.
const hillResidents = [];
const residentParticles = [];
const residentParticleTex = {};
const residentState = { hover: null };

const residentShadowTex = (() => {
  const cv = document.createElement('canvas');
  cv.width = 128; cv.height = 64;
  const c = cv.getContext('2d');
  c.save(); c.translate(64, 32); c.scale(1, .5);
  const g = c.createRadialGradient(0, 0, 2, 0, 0, 60);
  g.addColorStop(0, 'rgba(8,3,12,.72)');
  g.addColorStop(.55, 'rgba(8,3,12,.36)');
  g.addColorStop(1, 'rgba(8,3,12,0)');
  c.fillStyle = g; c.beginPath(); c.arc(0, 0, 60, 0, Math.PI * 2); c.fill(); c.restore();
  return new THREE.CanvasTexture(cv);
})();

function residentCanvasTexture(cv) {
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return tex;
}

function residentParticleTexture(kind) {
  if (residentParticleTex[kind]) return residentParticleTex[kind];
  const cv = document.createElement('canvas');
  cv.width = 128; cv.height = 128;
  const c = cv.getContext('2d');
  c.lineJoin = 'round'; c.lineCap = 'round';
  if (kind === 'note') {
    c.fillStyle = '#ffe6a8'; c.strokeStyle = '#ffe6a8';
    c.lineWidth = 9; c.beginPath(); c.moveTo(77, 26); c.lineTo(77, 91); c.stroke();
    c.beginPath(); c.moveTo(77, 28); c.quadraticCurveTo(105, 38, 105, 59); c.lineWidth = 11; c.stroke();
    c.beginPath(); c.ellipse(58, 95, 22, 15, -.3, 0, Math.PI * 2); c.fill();
    c.beginPath(); c.ellipse(103, 83, 18, 13, -.3, 0, Math.PI * 2); c.fill();
  } else {
    c.translate(64, 64); c.beginPath();
    for (let i = 0; i < 10; i++) {
      const r = i % 2 ? 22 : 52, a = -Math.PI / 2 + i * Math.PI / 5;
      c.lineTo(Math.cos(a) * r, Math.sin(a) * r);
    }
    c.closePath(); c.fillStyle = '#ffd58d'; c.fill(); c.lineWidth = 5; c.strokeStyle = '#fff7df'; c.stroke();
  }
  residentParticleTex[kind] = residentCanvasTexture(cv);
  return residentParticleTex[kind];
}

function createCutoutResident(spec, texture) {
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = renderer.capabilities.getMaxAnisotropy();
  const aspect = texture.image.width / texture.image.height;
  const group = new THREE.Group();
  const shadow = new THREE.Mesh(
    new THREE.PlaneGeometry(spec.h * aspect * 1.12, spec.h * aspect * .55),
    new THREE.MeshBasicMaterial({ map: residentShadowTex, transparent: true, opacity: .7, depthWrite: false, fog: false })
  );
  shadow.rotation.x = -Math.PI / 2; shadow.position.y = .035; shadow.renderOrder = 2;
  group.add(shadow);
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({
    map: texture, transparent: true, alphaTest: .035, depthWrite: true, fog: false,
    color: 0xfff5eb, toneMapped: true,
  }));
  sprite.center.set(.5, 0);
  sprite.scale.set(spec.h * aspect, spec.h, 1);
  sprite.position.y = .045;
  sprite.renderOrder = 8;
  group.add(sprite);
  scene.add(group);
  const actor = {
    ...spec, group, sprite, shadow, texture, aspect,
    baseW: spec.h * aspect, baseH: spec.h,
    x: spec.x, z: spec.z, facing: 1,
    planIndex: 0, state: 'act', action: null, beatElapsed: 0, beatDuration: 1,
    tx: spec.x, tz: spec.z, speed: .42,
    reaction: null, ackCooldown: 0, emitTimer: 0, listening: false, admiring: false,
    hovered: false, phase: spec.phase || 0,
  };
  group.position.set(actor.x, terrainHeight(actor.x, actor.z), actor.z);
  residentBeginBeat(actor);
  hillResidents.push(actor);
  return actor;
}

// Real 3D residents: a static GLB (no rig) standing on the terrain at its own
// origin, scaled to the resident's world height and animated as a whole figure.
function prepareResidentModel(root, id, clips = []) {
  root.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(root);
  const nativeHeight = Math.max(.5, box.max.y - Math.min(0, box.min.y));
  const pickMeshes = [];
  root.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = false; o.receiveShadow = false;
    o.userData.residentId = id;
    pickMeshes.push(o);
  });
  return { kind: 'model', root, nativeHeight, pickMeshes, clips };
}

// Clip library mapping for the rigged residents (clips baked into the GLBs).
const RESIDENT_CLIPS = {
  jay: { music: 'Guitar', rest: 'Idle', warm: 'Warm', view: 'View' },
  sunghoon: { staff: 'StaffFlourish', rest: 'Idle', look: 'Idle', view: 'View' },
};
const RESIDENT_GESTURES = {
  jay: ['Nod', 'Shrug', 'Laugh', 'Talk', 'ShakeHead'],
  sunghoon: ['Nod', 'Shrug', 'Laugh', 'Talk', 'ShakeHead', 'Surprise'],
};

function playResidentClip(a, name, opts = {}) {
  const next = a.actions && a.actions[name];
  if (!next) return;
  if (a.currentClip === name) {
    if (opts.timeScale != null) next.timeScale = opts.timeScale;
    return;
  }
  const prev = a.currentAction;
  const loop = opts.loop !== false;
  const fade = opts.fade ?? .28;
  next.reset();
  next.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, loop ? Infinity : 1);
  next.clampWhenFinished = !!opts.clamp;
  next.timeScale = opts.timeScale ?? 1;
  next.enabled = true;
  next.setEffectiveWeight(1);
  next.play();
  if (prev && prev !== next) {
    prev.fadeOut(fade);
    next.fadeIn(fade);
  }
  a.currentClip = name;
  a.currentAction = next;
}

function createResident(spec, asset) {
  if (asset.kind === 'cutout') return createCutoutResident(spec, asset.texture);
  const group = new THREE.Group();
  const shadow = new THREE.Mesh(
    new THREE.PlaneGeometry(spec.h * .92, spec.h * .46),
    new THREE.MeshBasicMaterial({ map: residentShadowTex, transparent: true, opacity: .72, depthWrite: false, fog: false })
  );
  shadow.rotation.x = -Math.PI / 2; shadow.position.y = .03; shadow.renderOrder = 2;
  group.add(shadow);
  const holder = new THREE.Group();
  asset.root.scale.setScalar(spec.h / asset.nativeHeight);
  asset.root.position.y = .02;
  holder.add(asset.root);
  group.add(holder);
  scene.add(group);
  const fireHeading = Math.atan2(FIRE_SITE.x - spec.x, FIRE_SITE.z - spec.z);
  let mixer = null, actions = null;
  if (asset.clips && asset.clips.length) {
    mixer = new THREE.AnimationMixer(asset.root);
    actions = {};
    for (const clip of asset.clips) actions[clip.name] = mixer.clipAction(clip);
  }
  const actor = {
    ...spec, group, holder, shadow, model: asset.root, pickMeshes: asset.pickMeshes,
    mixer, actions, currentClip: null, currentAction: null, gesture: null, gestureTimer: 3 + Math.random() * 6,
    x: spec.x, z: spec.z, facing: 1, heading: fireHeading,
    planIndex: 0, state: 'act', action: null, beatElapsed: 0, beatDuration: 1,
    tx: spec.x, tz: spec.z, speed: .68,
    reaction: null, ackCooldown: 0, emitTimer: 0, listening: false, admiring: false,
    hovered: false, hoverMix: 0, phase: spec.phase || 0,
  };
  group.position.set(actor.x, terrainHeight(actor.x, actor.z), actor.z);
  group.rotation.y = actor.heading;
  residentBeginBeat(actor);
  hillResidents.push(actor);
  return actor;
}

// Residents are kept to ground-level routes. At startup each walk is checked
// against terrain grade and every solid collider with a 0.78 m body clearance;
// an excursion that cannot clear everything is simply left out of the day.
function residentSpotClear(x, z, radius = .78) {
  const y = terrainHeight(x, z);
  for (const c of colliders) {
    if (y + 2.65 <= c.yMin || y + .05 >= c.yMax) continue;
    if (c.type === 'circle') {
      if (Math.hypot(x - c.x, z - c.z) < c.r + radius) return false;
    } else {
      const cs = Math.cos(c.rot), sn = Math.sin(c.rot);
      const dx = x - c.x, dz = z - c.z;
      const lx = cs * dx - sn * dz, lz = sn * dx + cs * dz;
      const qx = Math.max(-c.hx, Math.min(c.hx, lx));
      const qz = Math.max(-c.hz, Math.min(c.hz, lz));
      if (Math.hypot(lx - qx, lz - qz) < radius) return false;
    }
  }
  return true;
}

function residentRouteClear(points, radius = .78) {
  for (let i = 0; i < points.length - 1; i++) {
    const a = points[i], b = points[i + 1];
    const dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
    if (len < .02) continue;
    const steps = Math.max(1, Math.ceil(len / .3));
    let prevY = terrainHeight(a[0], a[1]);
    for (let k = 0; k <= steps; k++) {
      const t = k / steps, x = a[0] + dx * t, z = a[1] + dz * t;
      const y = terrainHeight(x, z);
      if (k > 0 && Math.abs(y - prevY) / (len / steps) > .22) return false;
      if (!residentSpotClear(x, z, radius)) return false;
      prevY = y;
    }
  }
  return true;
}

function residentExcursionClear(home, outer) {
  return residentRouteClear([home, ...outer, ...outer.slice(0, -1).reverse(), home]);
}

async function buildResidents() {
  const params = new URLSearchParams(location.search);
  if (params.get('residents') === '0' || params.get('duo') === '0') return;
  const gltfLoader = new GLTFLoader();
  // Runtime GLBs use EXT_meshopt_compression + KHR_mesh_quantization.
  gltfLoader.setMeshoptDecoder(MeshoptDecoder);
  let jayAsset, sunAsset;
  try {
    const [jayGltf, sunGltf] = await Promise.all([
      gltfLoader.loadAsync('assets/characters/jay_marshall_v6.glb'),
      gltfLoader.loadAsync('assets/characters/sunghoon_gumball_v47.glb'),
    ]);
    jayAsset = prepareResidentModel(jayGltf.scene, 'jay', jayGltf.animations || []);
    sunAsset = prepareResidentModel(sunGltf.scene, 'sunghoon', sunGltf.animations || []);
  } catch (e) {
    console.warn('Fireside resident 3D models unavailable, falling back to cutouts', e);
    const texLoader = new THREE.TextureLoader();
    try {
      const [jayTex, sunTex] = await Promise.all([
        texLoader.loadAsync('assets/characters/jay.webp'),
        texLoader.loadAsync('assets/characters/sunghoon.webp'),
      ]);
      jayAsset = { kind: 'cutout', texture: jayTex };
      sunAsset = { kind: 'cutout', texture: sunTex };
    } catch (e2) {
      console.warn('Fireside residents unavailable', e2);
      return;
    }
  }
  // Real, unhurried days: music, resting, warming up, practising, taking in the
  // view, and now-and-then a wander out to the edge of the terrace and back.
  // Sunghoon keeps to the right-hand side of the fire, clear of the large logs.
  const jayHome = [-19.3, -28.8];
  const sunHome = [-9.2, -23.2];
  const jayOuter = [[-17.3, -33.2], [-15.3, -34.8], [-13.4, -35.0]];
  const sunOuter = [[-7.0, -25.0], [-5.2, -28.0], [-3.0, -31.0], [-1.5, -33.0]];
  const jayHomeOk = residentRouteClear([jayHome, [-20.2, -30.0], [-18.55, -30.75], [-16.8, -31.15], [-17.75, -29.65], jayHome], .72);
  const sunHomeOk = residentRouteClear([sunHome, [-8.6, -21.7], [-9.6, -22.3], [-8.4, -24.4], sunHome], .72);
  const jayPlan = jayHomeOk ? [
    { do: 'act', action: 'music', dur: 11 },
    { do: 'walk', to: [-20.2, -30.0], speed: .62 },
    { do: 'act', action: 'rest', dur: 8 },
    { do: 'walk', to: [-18.55, -30.75], speed: .68 },
    { do: 'walk', to: [-16.8, -31.15], speed: .7 },
    { do: 'act', action: 'warm', dur: 9 },
    { do: 'walk', to: [-17.75, -29.65], speed: .65 },
    { do: 'act', action: 'music', dur: 10 },
    { do: 'walk', to: jayHome, speed: .65 },
    { do: 'act', action: 'rest', dur: 5 },
  ] : [
    { do: 'act', action: 'music', dur: 11 }, { do: 'act', action: 'rest', dur: 9 }, { do: 'act', action: 'warm', dur: 9 },
  ];
  if (jayHomeOk && residentExcursionClear(jayHome, jayOuter)) {
    jayPlan.push(
      { do: 'walk', to: jayOuter[0], speed: .8 },
      { do: 'walk', to: jayOuter[1], speed: .8 },
      { do: 'walk', to: jayOuter[2], speed: .77 },
      { do: 'act', action: 'view', dur: 8 },
      { do: 'walk', to: jayOuter[1], speed: .77 },
      { do: 'walk', to: jayOuter[0], speed: .8 },
      { do: 'walk', to: jayHome, speed: .8 },
      { do: 'act', action: 'rest', dur: 4 },
    );
  }
  const sunPlan = sunHomeOk ? [
    { do: 'act', action: 'staff', dur: 9 },
    { do: 'walk', to: [-8.6, -21.7], speed: .68 },
    { do: 'act', action: 'rest', dur: 7 },
    { do: 'walk', to: [-9.6, -22.3], speed: .68 },
    { do: 'act', action: 'look', dur: 10 },
    { do: 'walk', to: [-8.4, -24.4], speed: .65 },
    { do: 'act', action: 'rest', dur: 6 },
    { do: 'walk', to: sunHome, speed: .65 },
    { do: 'act', action: 'staff', dur: 7 },
  ] : [
    { do: 'act', action: 'staff', dur: 9 }, { do: 'act', action: 'rest', dur: 8 }, { do: 'act', action: 'look', dur: 9 },
  ];
  if (sunHomeOk && residentExcursionClear(sunHome, sunOuter)) {
    sunPlan.push(
      { do: 'walk', to: sunOuter[0], speed: .77 },
      { do: 'walk', to: sunOuter[1], speed: .77 },
      { do: 'walk', to: sunOuter[2], speed: .74 },
      { do: 'walk', to: sunOuter[3], speed: .74 },
      { do: 'act', action: 'view', dur: 8 },
      { do: 'walk', to: sunOuter[2], speed: .74 },
      { do: 'walk', to: sunOuter[1], speed: .74 },
      { do: 'walk', to: sunOuter[0], speed: .77 },
      { do: 'walk', to: sunHome, speed: .77 },
      { do: 'act', action: 'look', dur: 5 },
    );
  }
  createResident({
    id: 'jay', h: 2.82, x: jayHome[0], z: jayHome[1], phase: .4, plan: jayPlan,
  }, jayAsset);
  createResident({
    id: 'sunghoon', h: 2.68, x: sunHome[0], z: sunHome[1], phase: 2.1, plan: sunPlan,
  }, sunAsset);
}

function residentBeginBeat(a) {
  const beat = a.plan[a.planIndex % a.plan.length];
  a.reaction = null;
  if (beat.do === 'walk') {
    a.state = 'walk'; a.action = null;
    a.tx = beat.to[0]; a.tz = beat.to[1]; a.speed = beat.speed || .42;
    return;
  }
  a.state = 'act'; a.action = beat.action;
  a.beatElapsed = 0; a.beatDuration = beat.dur || 6;
  a.emitTimer = beat.action === 'music' ? .9 : beat.action === 'staff' ? 1.15 : 99;
}

function residentNextBeat(a) {
  a.planIndex = (a.planIndex + 1) % a.plan.length;
  residentBeginBeat(a);
}

function spawnResidentParticles(kind, actor, count = 1, energy = 1) {
  for (let i = 0; i < count; i++) {
    const mat = new THREE.SpriteMaterial({
      map: residentParticleTexture(kind), transparent: true, depthTest: false, depthWrite: false,
      fog: false, toneMapped: false, opacity: 1,
    });
    const s = new THREE.Sprite(mat);
    const gy = terrainHeight(actor.x, actor.z);
    s.position.set(
      actor.x + (Math.random() - .5) * .7,
      gy + 1.7 + Math.random() * .65,
      actor.z + (Math.random() - .5) * .3
    );
    const sc = .18 + Math.random() * .15;
    s.scale.set(sc, sc, 1); s.renderOrder = 35;
    scene.add(s);
    residentParticles.push({
      sprite: s, age: 0, life: 1.6 + Math.random() * .9,
      vx: (Math.random() - .5) * .65 * energy,
      vy: (.55 + Math.random() * .55) * energy,
      vz: (Math.random() - .5) * .3 * energy,
      spin: (Math.random() - .5) * 1.5,
    });
  }
}

function reactToResident(actor, greeting = false) {
  if (!actor) return;
  const jay = actor.id === 'jay';
  actor.reaction = {
    type: jay ? 'riff' : 'twirl',
    elapsed: 0,
    duration: greeting ? 2.05 : (jay ? 4.4 : 2.05),
    emitTimer: .08,
    greeting,
  };
  actor.emitTimer = .08;
  spawnResidentParticles(jay ? 'note' : 'star', actor, 2, greeting ? .7 : 1);
}

function residentEmit(actor, action, reaction, dt) {
  const kind = action === 'music' || action === 'riff' ? 'note'
    : action === 'staff' || action === 'twirl' ? 'star' : null;
  if (!kind) return;
  actor.emitTimer -= dt;
  if (actor.emitTimer > 0) return;
  spawnResidentParticles(kind, actor, reaction ? 1 : 1, reaction ? 1 : .72);
  if (reaction) actor.emitTimer = kind === 'note' ? .62 : .46;
  else actor.emitTimer = action === 'music' ? 1.55 : 1.95;
}

function updateResidentParticles(dt) {
  for (let i = residentParticles.length - 1; i >= 0; i--) {
    const p = residentParticles[i];
    p.age += dt;
    const k = p.age / p.life;
    if (k >= 1) {
      scene.remove(p.sprite); p.sprite.material.dispose();
      residentParticles.splice(i, 1); continue;
    }
    p.vy -= .2 * dt;
    p.sprite.position.x += p.vx * dt;
    p.sprite.position.y += p.vy * dt;
    p.sprite.position.z += p.vz * dt;
    p.sprite.material.rotation += p.spin * dt;
    p.sprite.material.opacity = Math.min(1, (1 - k) * 2.2);
    const pop = .8 + .2 * Math.sin(Math.min(1, k * 7) * Math.PI * .5);
    p.sprite.scale.setScalar((.17 + .1 * Math.sin(p.life * 2.3) ** 2) * pop);
  }
}

function updateResidents(dt, t) {
  if (!hillResidents.length) return;
  const fwd = new THREE.Vector3();
  camera.getWorldDirection(fwd);
  const rx = -fwd.z, rz = fwd.x;
  const jay = hillResidents.find((a) => a.id === 'jay');
  const sun = hillResidents.find((a) => a.id === 'sunghoon');
  const apart = jay && sun ? Math.hypot(jay.x - sun.x, jay.z - sun.z) : 99;
  const jayMakingMusic = !!(jay && (jay.action === 'music' || jay.reaction?.type === 'riff'));
  const sunFlourishing = !!(sun && (sun.action === 'staff' || sun.reaction?.type === 'twirl'));
  if (jay) jay.admiring = apart < 9.5 && sunFlourishing && !jay.reaction && jay.state === 'act';
  if (sun) sun.listening = apart < 9.5 && jayMakingMusic && !sun.reaction && sun.state === 'act';

  for (const a of hillResidents) {
    a.ackCooldown = Math.max(0, a.ackCooldown - dt);
    // A visitor walking right up to a resident gets a quiet, in-world hello.
    if (walk.on && !a.reaction && a.ackCooldown <= 0
        && Math.hypot(walk.pos.x - a.x, walk.pos.z - a.z) < 4.6) {
      reactToResident(a, true);
      a.ackCooldown = 24;
    }

    let action = null, react = null, moved = false, mx = 0, mz = 0;
    if (a.reaction) {
      react = a.reaction;
      react.elapsed += dt;
      action = react.type;
      residentEmit(a, action, true, dt);
      if (react.elapsed >= react.duration) a.reaction = null;
    } else if (a.state === 'act') {
      action = a.action;
      a.beatElapsed += dt;
      residentEmit(a, action, false, dt);
      if (a.beatElapsed >= a.beatDuration) {
        residentNextBeat(a);
        if (a.state === 'act') action = a.action; else action = null;
      }
    }
    if (!a.reaction && a.state === 'walk') {
      action = null;
      const dx = a.tx - a.x, dz = a.tz - a.z, d = Math.hypot(dx, dz);
      if (d < .065) {
        residentNextBeat(a);
        if (a.state === 'act') action = a.action;
      } else {
        const step = Math.min(d, a.speed * dt);
        mx = dx / d * step; mz = dz / d * step;
        a.x += mx; a.z += mz; moved = true;
        const screenMove = mx * rx + mz * rz;
        if (screenMove < -.0005) a.facing = -1;
        else if (screenMove > .0005) a.facing = 1;
      }
    }

    const gy = terrainHeight(a.x, a.z);
    a.group.position.set(a.x, gy, a.z);
    let bounce = .014 + Math.sin(t * 1.35 + a.phase) * .009;
    let sx = 1, sy = 1, rot = 0, spinX = 1;

    if (react) {
      const u = Math.min(1, react.elapsed / react.duration);
      const fade = 1 - u * .28;
      if (action === 'riff') {
        const beat = Math.abs(Math.sin(react.elapsed * Math.PI * 4));
        bounce = beat * (react.greeting ? .13 : .22) * fade;
        rot = Math.sin(react.elapsed * Math.PI * 8) * .035;
        sy = 1 - beat * .032;
      } else {
        const wave = Math.abs(Math.sin(react.elapsed * Math.PI * 2.4));
        bounce = wave * (react.greeting ? .08 : .14) * fade;
        const turn = Math.cos(react.elapsed * Math.PI * 3.2);
        spinX = .28 + .72 * (.5 + .5 * turn);
        sx = .86 + .14 * Math.abs(turn);
        rot = Math.sin(react.elapsed * Math.PI * 3.2) * .025;
      }
    } else if (action === 'music') {
      bounce = Math.abs(Math.sin(t * 2.7 + a.phase)) * .035;
      rot = Math.sin(t * 1.8 + a.phase) * .022;
      sx = 1 + Math.sin(t * 5.4 + a.phase) * .012;
      sy = 1 - Math.abs(Math.sin(t * 2.7 + a.phase)) * .012;
    } else if (action === 'staff') {
      const e = a.beatElapsed;
      bounce = Math.abs(Math.sin(e * 1.7)) * .045;
      const turn = Math.cos(e * 1.9);
      spinX = .4 + .6 * (.5 + .5 * turn);
      rot = Math.sin(e * 1.55) * .03;
    } else if (action === 'look') {
      rot = Math.sin(t * .65 + a.phase) * .013;
      bounce = .012 + Math.sin(t * 1.1 + a.phase) * .008;
    } else if (action === 'view') {
      rot = Math.sin(t * .48 + a.phase) * .02;
      bounce = .012 + Math.sin(t * .9 + a.phase) * .007;
    } else if (action === 'warm') {
      rot = Math.sin(t * .85 + a.phase) * .016;
      bounce = .015 + Math.sin(t * 1.5 + a.phase) * .01;
    } else if (action === 'rest') {
      sy = 1 + Math.sin(t * 1.25 + a.phase) * .007;
    } else if (moved) {
      bounce = Math.abs(Math.sin(t * 5.4 + a.phase)) * .06;
      sy = 1 + Math.sin(t * 10.8 + a.phase) * .012;
    }

    // Company: Sunghoon gently keeps time when Jay plays; Jay can't help but
    // tap along when Sunghoon practises with the staff. Walks are never canned.
    if (!react && action && a.listening) {
      bounce += Math.abs(Math.sin(t * 3.25 + a.phase)) * .034;
      rot += Math.sin(t * 3.25 + a.phase) * .022;
    }
    if (!react && action && a.admiring) {
      bounce += Math.abs(Math.sin(t * 2.35 + a.phase)) * .022;
      rot += Math.sin(t * 2.35 + a.phase) * .012;
    }

    if (a.holder) {
      // Real 3D resident: face the campfire while acting (or the walker when
      // greeting, or the other resident when listening/admiring) and face the
      // direction of travel while walking.
      const other = a.id === 'jay' ? sun : jay;
      let targetHeading = a.heading;
      if (react && react.greeting && walk.on) {
        targetHeading = Math.atan2(walk.pos.x - a.x, walk.pos.z - a.z);
      } else if (moved) {
        targetHeading = Math.atan2(mx, mz);
      } else if ((a.listening || a.admiring) && other) {
        targetHeading = Math.atan2(other.x - a.x, other.z - a.z);
      } else {
        targetHeading = Math.atan2(FIRE_SITE.x - a.x, FIRE_SITE.z - a.z);
      }
      let dh = targetHeading - a.heading;
      dh = Math.atan2(Math.sin(dh), Math.cos(dh));
      a.heading += dh * Math.min(1, dt * 5);
      a.group.rotation.y = a.heading;
      a.hoverMix += ((residentState.hover === a.id ? 1 : 0) - a.hoverMix) * Math.min(1, dt * 8);
      const hov = 1 + a.hoverMix * .025;
      if (a.mixer) {
        // Rigged resident: the GLB clips drive the whole body.
        a.holder.position.y = 0;
        a.holder.rotation.z = 0;
        a.holder.scale.setScalar(hov);
        let desired = null, loop = true, clamp = false, ts = 1;
        if (react) {
          if (react.greeting) { desired = 'Wave'; loop = false; clamp = true; }
          else if (action === 'riff') { desired = 'Guitar'; loop = true; }
          else { desired = 'Twirl'; loop = false; clamp = true; }
        } else if (a.state === 'walk') {
          desired = 'Walk'; loop = true; ts = Math.max(.55, Math.min(1.3, a.speed / .95));
        } else if (a.state === 'act') {
          desired = (RESIDENT_CLIPS[a.id] && RESIDENT_CLIPS[a.id][a.action]) || 'Idle';
          // Ambient little gestures while resting / warming / looking / listening
          const calm = a.action === 'rest' || a.action === 'look' || a.action === 'warm' || a.action === 'view' || a.listening || a.admiring;
          if (calm && a.actions) {
            if (a.gesture) {
              a.gesture.elapsed += dt;
              if (a.gesture.elapsed >= a.gesture.dur) { a.gesture = null; a.gestureTimer = 4 + Math.random() * 6; }
              else { desired = a.gesture.name; loop = false; clamp = true; }
            } else {
              a.gestureTimer -= dt;
              if (a.gestureTimer <= 0) {
                const pool = a.listening || a.admiring ? ['Nod', 'Laugh', 'Nod'] : RESIDENT_GESTURES[a.id];
                const pick = pool[Math.floor(Math.random() * pool.length)];
                const clip = a.actions[pick] && a.actions[pick].getClip();
                if (clip) {
                  a.gesture = { name: pick, elapsed: 0, dur: clip.duration };
                  desired = pick; loop = false; clamp = true;
                } else a.gestureTimer = 5;
              }
            }
          }
        }
        if (desired) playResidentClip(a, desired, { loop, clamp, timeScale: ts });
        a.mixer.update(dt);
      } else {
        a.holder.position.y = bounce;
        a.holder.rotation.z = rot;
        a.holder.scale.set(sx * hov, sy * hov, hov);
      }
    } else {
      a.sprite.position.y = .045 + bounce;
      a.sprite.scale.set(a.baseW * sx * a.facing * spinX, a.baseH * sy, 1);
      a.sprite.material.rotation = rot;
      const wantColor = residentState.hover === a.id ? 0xffffff : 0xfff5eb;
      a.sprite.material.color.lerp(new THREE.Color(wantColor), Math.min(1, dt * 8));
    }
  }
  updateResidentParticles(dt);
}

let residentsPromise = null;
function ensureResidents() {
  if (!residentsPromise) residentsPromise = buildResidents().catch(() => {});
  return residentsPromise;
}

// Clicking a resident is a wordless, in-world interaction: a riff or a little
// flourish. No overlays, no cursor hijacking while orbiting or walking away.
const residentRay = new THREE.Raycaster();
const residentNdc = new THREE.Vector2();
let residentPointerDown = null;
function residentPickAt(e) {
  if (!hillResidents.length) return null;
  residentNdc.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  residentRay.setFromCamera(residentNdc, camera);
  const targets = [];
  for (const a of hillResidents) {
    if (a.holder) targets.push(...a.pickMeshes);
    else if (a.sprite) targets.push(a.sprite);
  }
  const hits = residentRay.intersectObjects(targets, false);
  if (!hits.length) return null;
  const id = hits[0].object.userData.residentId;
  if (id) return hillResidents.find((a) => a.id === id) || null;
  return hillResidents.find((a) => a.sprite === hits[0].object) || null;
}

function setupResidentEvents() {
renderer.domElement.addEventListener('pointerdown', (e) => {
  residentPointerDown = e.button === 0 ? { x: e.clientX, y: e.clientY } : null;
});
renderer.domElement.addEventListener('pointermove', (e) => {
  if (walk.on || uiState.photoMode || e.buttons) {
    residentState.hover = null; renderer.domElement.style.cursor = ''; return;
  }
  const hit = residentPickAt(e);
  residentState.hover = hit ? hit.id : null;
  renderer.domElement.style.cursor = hit ? 'pointer' : '';
});
renderer.domElement.addEventListener('pointerleave', () => {
  residentState.hover = null; renderer.domElement.style.cursor = '';
});
renderer.domElement.addEventListener('pointerup', (e) => {
  const down = residentPointerDown; residentPointerDown = null;
  if (!down || walk.on || uiState.photoMode || e.button !== 0) return;
  if (Math.hypot(e.clientX - down.x, e.clientY - down.y) > 7) return;
  const hit = residentPickAt(e);
  if (hit) reactToResident(hit);
});
}


export {
  hillResidents,
  residentParticles,
  residentState,
  ensureResidents,
  reactToResident,
  residentRouteClear,
  residentExcursionClear,
  updateResidents,
  setupResidentEvents,
};
