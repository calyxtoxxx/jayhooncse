import * as THREE from 'three';
import {
  camera, cameraState, controls, keys, renderer, uiState, walk,
} from '../core/scene.js';
import {
  FIRE_SITE, PLAYER_EYE, resolveHorizontal, terrainHeight, treehouseSurfaceAt,
  walkGroundAt, zoneAt,
} from '../world/terrain.js';
import {
  PLACE_META, setHeading, setLocation, setPhoto, showToast, syncModeUI, updateHud,
} from '../interface/ui.js';

const GRAVITY = 22;
const JUMP_SPEED = 8.4;

function setupWalk() {
  const canvas = renderer.domElement;
  // First-person entry points for each orbit view. Dropping the walker at the
  // aerial camera's nadir used to strand visitors in the low meadow beneath
  // the hill postcard; each preset now steps onto its own path or threshold.
  const WALK_STARTS = {
    hill: { x: 34, z: 60, yaw: Math.atan2(34, 60), pitch: -0.02 },
    world: { x: 34, z: 60, yaw: Math.atan2(34, 60), pitch: -0.02 },
    candy: { x: 367, z: -325, yaw: -Math.PI / 2, pitch: -0.04 },
    market: { x: 367, z: -325, yaw: -Math.PI / 2, pitch: -0.04 },
    ice: { x: -368, z: 190, yaw: Math.PI / 2, pitch: -0.03 },
    lake: { x: -383, z: 130, yaw: -Math.PI / 2, pitch: -0.06 },
    fireside: { x: -29, z: -20, yaw: Math.atan2(-13, 6), pitch: -0.08 },
  };
  const requestLook = () => {
    try {
      const p = canvas.requestPointerLock?.();
      if (p && typeof p.catch === 'function') p.catch(() => {});
    } catch {}
  };
  const startWalk = () => {
    camera.fov = walk.baseFov;
    camera.updateProjectionMatrix();
    const start = WALK_STARTS[uiState.currentPlace] || WALK_STARTS.hill;
    const gx = start.x, gz = start.z;
    let gy = terrainHeight(gx, gz);
    const th = treehouseSurfaceAt(gx, gz, gy + 0.6);
    if (th !== null && th > gy) gy = th;
    walk.pos.set(gx, gy, gz);
    walk.vel.set(0, 0, 0);
    walk.vy = 0;
    walk.onGround = true;
    walk.jumpBuffer = 0;
    walk.bob = 0;
    walk.yaw = start.yaw;
    walk.pitch = start.pitch;
    resolveHorizontal(walk.pos, walk.pos.y);
    walk.pos.y = walkGroundAt(walk.pos.x, walk.pos.z, walk.pos.y + 0.6);
    requestLook();
  };
  const stopWalk = () => {
    if (document.pointerLockElement) document.exitPointerLock();
    walk.vel.set(0, 0, 0);
    walk.vy = 0;
    walk.bob = 0;
    camera.fov = walk.baseFov;
    camera.updateProjectionMatrix();
    camera.position.set(walk.pos.x, walk.pos.y + PLAYER_EYE, walk.pos.z);
    const d = new THREE.Vector3(
      -Math.sin(walk.yaw) * Math.cos(walk.pitch),
      Math.sin(walk.pitch),
      -Math.cos(walk.yaw) * Math.cos(walk.pitch)
    );
    controls.target.copy(camera.position).addScaledVector(d, 28);
    controls.update();
  };
  const enterWalk = (quiet = false) => {
    if (walk.on) return;
    if (uiState.photoMode) setPhoto(false);
    cameraState.flying = null;
    walk.on = true;
    controls.enabled = false;
    startWalk();
    syncModeUI();
    updateHud();
    walk.zoneName = walkLocationName(walk.pos.x, walk.pos.z);
    setLocation(walk.zoneName, true);
    setHeading(walk.zoneName, 'On foot - W A S D to walk, Shift to run, V to orbit');
    if (!quiet) showToast('Walk mode · click the world to look around · V returns to orbit');
  };
  const exitWalk = (quiet = false) => {
    if (!walk.on) return;
    walk.on = false;
    controls.enabled = true;
    stopWalk();
    syncModeUI();
    updateHud();
    const meta = PLACE_META[uiState.currentPlace];
    if (meta) setLocation(meta.label, true); else setLocation('Exploring', true);
    if (meta) setHeading(meta.heading, meta.hud); else setHeading('The Hill Above', 'World overview');
    if (!quiet) showToast('Orbit view · drag to look around');
  };
  walk.enter = enterWalk;
  walk.exit = exitWalk;
  walk.toggle = () => { if (walk.on) exitWalk(); else enterWalk(); };

  addEventListener('keydown', (e) => {
    const k = e.key.toLowerCase();
    if ((k === 'v' || k === 'f') && !e.repeat) {
      if (walk.on) exitWalk(); else enterWalk();
    }
    if (k === 'escape' && walk.on) {
      exitWalk();
    }
    if (k === 'r' && walk.on) {
      resetWalkToHill();
    }
    if (k === ' ' && walk.on && !e.repeat) {
      walk.jumpBuffer = 0.15;
      e.preventDefault();
    }
    if (walk.on && (k === '[' || k === ']')) {
      walk.sens = Math.max(0.0008, Math.min(0.006, walk.sens + (k === ']' ? 0.00035 : -0.00035)));
      showToast(`Mouse sensitivity ${Math.round(walk.sens / 0.0022 * 100)}%`);
    }
  });

  canvas.addEventListener('click', () => {
    if (walk.on) requestLook();
  });

  document.addEventListener('pointerlockchange', () => {
    if (!document.pointerLockElement && walk.on) {
      // Keep walk mode active; a fresh click recaptures the mouse.
      updateHud();
    }
  });

  addEventListener('mousemove', (e) => {
    if (!walk.on || document.pointerLockElement !== canvas) return;
    walk.yaw -= e.movementX * walk.sens;
    walk.pitch = Math.max(-1.2, Math.min(1.2, walk.pitch - e.movementY * walk.sens * 0.9));
  });
}

function resetWalkToHill() {
  walk.pos.set(34, terrainHeight(34, 60), 60);
  walk.vel.set(0, 0, 0);
  walk.vy = 0;
  walk.onGround = true;
  walk.yaw = Math.atan2(34, 60);
  walk.pitch = -0.02;
  walk.jumpBuffer = 0;
  walk.bob = 0;
  updateHud();
  setLocation('The Hill', true);
  setHeading('The Hill Above', PLACE_META.hill.hud);
  showToast('Back on the hill path');
}

function walkLocationName(x, z) {
  if (Math.hypot(x - FIRE_SITE.x, z - FIRE_SITE.z) < 15) return 'The Fireside';
  const zd = zoneAt(x, z);
  if (zd === 'candy') return 'Candy Kingdom';
  if (zd === 'ice') return 'Ice Kingdom';
  if (Math.hypot(x, z) < 44) return 'The Hill';
  return 'Grass Lands meadow';
}

function updateWalk(dt) {
  walk.lastDt = dt;
  // Arrow keys offer keyboard-only looking alongside pointer lock.
  const lookSpeed = 1.55;
  if (keys.has('arrowleft')) walk.yaw += lookSpeed * dt;
  if (keys.has('arrowright')) walk.yaw -= lookSpeed * dt;
  if (keys.has('arrowup')) walk.pitch = Math.min(1.2, walk.pitch + lookSpeed * 0.72 * dt);
  if (keys.has('arrowdown')) walk.pitch = Math.max(-1.2, walk.pitch - lookSpeed * 0.72 * dt);

  const fwd = new THREE.Vector3(-Math.sin(walk.yaw), 0, -Math.cos(walk.yaw));
  const right = new THREE.Vector3(-fwd.z, 0, fwd.x);
  const wish = new THREE.Vector3();
  if (keys.has('w')) wish.add(fwd);
  if (keys.has('s')) wish.sub(fwd);
  if (keys.has('d')) wish.add(right);
  if (keys.has('a')) wish.sub(right);
  const running = keys.has('shift');
  if (wish.lengthSq() > 0) wish.normalize().multiplyScalar(walk.speed * (running ? 2.1 : 1));
  // Accelerate toward the wish velocity; in the air there is little steering,
  // so a running jump keeps its forward momentum instead of stopping dead.
  const resp = walk.onGround ? 16 : 3.8;
  const k = 1 - Math.exp(-resp * dt);
  walk.vel.x += (wish.x - walk.vel.x) * k;
  walk.vel.z += (wish.z - walk.vel.z) * k;
  if (walk.onGround && wish.lengthSq() === 0 && Math.hypot(walk.vel.x, walk.vel.z) < 0.02) {
    walk.vel.x = 0;
    walk.vel.z = 0;
  }

  // Horizontal move, then solid/ring resolution. Re-derive velocity from the
  // corrected displacement, which naturally slides along walls and lets us
  // keep moving along the unblocked axis.
  const oldX = walk.pos.x, oldZ = walk.pos.z;
  let nx = oldX + walk.vel.x * dt;
  let nz = oldZ + walk.vel.z * dt;
  if (walk.onGround) {
    // never let a walker ghost up a near-vertical terrain wall
    const ahead = terrainHeight(nx, nz);
    if (ahead - walk.pos.y > 0.65 && ahead > terrainHeight(oldX, oldZ) + 0.1) {
      nx = oldX;
      nz = oldZ;
    }
  }
  walk.pos.x = nx;
  walk.pos.z = nz;
  resolveHorizontal(walk.pos, walk.pos.y);
  if (dt > 0) {
    walk.vel.x = (walk.pos.x - oldX) / dt;
    walk.vel.z = (walk.pos.z - oldZ) / dt;
  }

  // Buffered, edge-triggered jump (holding Space no longer auto-bunny-hops).
  walk.jumpBuffer = Math.max(0, walk.jumpBuffer - dt);
  if (walk.jumpBuffer > 0 && walk.onGround) {
    walk.vy = JUMP_SPEED;
    walk.onGround = false;
    walk.pos.y += 0.035;
    walk.jumpBuffer = 0;
  }

  // Gravity + ground/platform follow.
  walk.vy -= GRAVITY * dt;
  walk.pos.y += walk.vy * dt;
  const ground = walkGroundAt(walk.pos.x, walk.pos.z, walk.pos.y + 0.58);
  if (walk.vy <= 0 && (walk.pos.y <= ground || (walk.onGround && walk.pos.y - ground <= 0.58))) {
    walk.pos.y = ground;
    walk.vy = 0;
    walk.onGround = true;
  } else {
    walk.onGround = false;
  }

  // Subtle head bob and a small sprint FOV kick make movement feel grounded
  // without touching the physical walk state used by the traversal audit.
  const moving = Math.hypot(walk.vel.x, walk.vel.z);
  let bob = 0;
  if (walk.onGround && moving > 0.45) {
    walk.bob += dt * moving * (running ? 0.9 : 1.05);
    bob = Math.sin(walk.bob * 2.1) * 0.042 + Math.abs(Math.sin(walk.bob)) * 0.025;
  }
  const targetFov = walk.baseFov + (running && moving > 4.5 ? 6.5 : 0);
  camera.fov += (targetFov - camera.fov) * (1 - Math.exp(-6 * dt));
  camera.updateProjectionMatrix();
  camera.position.set(walk.pos.x, walk.pos.y + PLAYER_EYE + bob, walk.pos.z);
  const dir = new THREE.Vector3(
    -Math.sin(walk.yaw) * Math.cos(walk.pitch),
    Math.sin(walk.pitch),
    -Math.cos(walk.yaw) * Math.cos(walk.pitch)
  );
  camera.lookAt(camera.position.clone().add(dir));

  const zoneName = walkLocationName(walk.pos.x, walk.pos.z);
  if (zoneName !== walk.zoneName) {
    walk.zoneName = zoneName;
    setLocation(zoneName, false, 'Entering ');
    setHeading(zoneName, 'On foot - W A S D to walk, Shift to run, V to orbit');
  }
}


export {
  GRAVITY,
  JUMP_SPEED,
  setupWalk,
  resetWalkToHill,
  walkLocationName,
  updateWalk,
};
