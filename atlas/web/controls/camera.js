import * as THREE from 'three';
import { camera, cameraState, controls, renderer, uiState, walk } from '../core/scene.js';
import { FIRE_SITE, WORLD, terrainHeight } from '../world/terrain.js';
import { PLACE_META, setHeading, setLocation, showToast } from '../interface/ui.js';
import { ensureResidents } from '../characters/residents.js';

// ---------------------------------------------------------------------------
// Camera presets
// ---------------------------------------------------------------------------
const candyBase = terrainHeight(WORLD.candy.x, WORLD.candy.z);
const VIEWS = {
  world: {
    pos: new THREE.Vector3(345, 194, 450),
    target: new THREE.Vector3(10, 35, -50),
    fov: 65,
  },
  hill: {
    pos: new THREE.Vector3(54, 38, 70),
    target: new THREE.Vector3(0, 29, 0),
  },
  candy: {
    pos: new THREE.Vector3(WORLD.candy.x + 208, 152, WORLD.candy.z + 226),
    target: new THREE.Vector3(WORLD.candy.x, 58, WORLD.candy.z),
  },
  ice: {
    pos: new THREE.Vector3(WORLD.ice.x + 236, 158, WORLD.ice.z + 232),
    target: new THREE.Vector3(WORLD.ice.x, 54, WORLD.ice.z),
  },
  fireside: {
    pos: new THREE.Vector3(-27.4, terrainHeight(-16, -26) + 4.0, -18.8),
    target: new THREE.Vector3(-15.0, terrainHeight(-16, -26) + 1.65, -25.7),
    fov: 43,
  },
  lake: {
    pos: new THREE.Vector3(WORLD.ice.x + 226, 40, WORLD.ice.z - 62),
    target: new THREE.Vector3(WORLD.ice.x + 158, 24, WORLD.ice.z - 92),
    fov: 48,
  },
  market: {
    pos: new THREE.Vector3(WORLD.candy.x - 101, candyBase + 2.1, WORLD.candy.z + 0.2),
    target: new THREE.Vector3(WORLD.candy.x - 45, candyBase + 3.6, WORLD.candy.z - 0.3),
    fov: 60,
  },
};

function setActivePlace(name) {
  document.querySelectorAll('#places button').forEach((b) => b.classList.toggle('active', b.dataset.place === name));
}
function goTo(name, instant = false) {
  let v = VIEWS[name];
  if (!v) return;
  if (name === 'fireside' && innerWidth / innerHeight < .8) {
    const fy = terrainHeight(FIRE_SITE.x, FIRE_SITE.z);
    v = {
      pos: new THREE.Vector3(-37.5, fy + 5.2, -17.5),
      target: new THREE.Vector3(-14.9, fy + 1.6, -25.7),
      fov: 64,
    };
  }
  const meta = PLACE_META[name];
  const fov = v.fov || 48;
  if (instant) {
    cameraState.flying = null;
    camera.fov = fov;
    camera.updateProjectionMatrix();
    camera.position.copy(v.pos);
    controls.target.copy(v.target);
    controls.update();
  } else {
    const dist = camera.position.distanceTo(v.pos);
    cameraState.flying = {
      t: 0,
      dur: Math.max(0.85, Math.min(2.1, 0.8 + dist / 950)),
      lift: Math.min(58, dist * 0.055),
      fromFov: camera.fov,
      toFov: fov,
      fromPos: camera.position.clone(),
      fromTarget: controls.target.clone(),
      toPos: v.pos.clone(),
      toTarget: v.target.clone(),
    };
  }
  uiState.currentPlace = name;
  if (name === 'hill' || name === 'fireside') ensureResidents();
  setActivePlace(name);
  if (meta) { setLocation(meta.label, true); setHeading(meta.heading, meta.hud); }
  if (!instant) showToast(meta ? `Flying to ${meta.label}` : name);
}

const cancelScriptedCamera = () => {
  if (cameraState.flying) cameraState.flying = null;
};

function setupCameraControls() {
document.querySelectorAll('#places button').forEach((b) =>
  b.addEventListener('click', () => {
    if (walk.on) walk.exit(true);
    goTo(b.dataset.place);
  })
);

renderer.domElement.addEventListener('pointerdown', cancelScriptedCamera);
renderer.domElement.addEventListener('wheel', cancelScriptedCamera, { passive: true });
}


export {
  VIEWS,
  goTo,
  cancelScriptedCamera,
  setupCameraControls,
};
