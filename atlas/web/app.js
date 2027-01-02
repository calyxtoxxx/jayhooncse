// The Hill Above — a Three.js remake of the Atlas world.
//
// WORLD scale, not district scale: the hill sits at the origin, the Candy
// Kingdom is ~450 m east, the Ice Kingdom ~470 m west, each a walled city with a
// castle, a town of dozens of buildings, groves, fields, colonies and outlying
// hamlets. Distant mountain rings close the horizon so the map reads as a place
// with edges, not a diorama.
//
// Golden-hour realism pass: PBR surfaces with procedural detail maps, image-
// based lighting, a painted dusk sky, HDR bloom and a filmic final grade.
import * as THREE from 'three';
import { installScannedWorldAssets } from './scanned-upgrade.js';
import {
  WATER_MATS, bloomPass, camera, cameraState, composer, controls, gradePass, keys,
  renderer, scene, shadowState, sky, sun, sunDir, uiState, walk,
} from './core/scene.js';
import {
  MANIFEST, MODELS, getAssetInfo, loadModels, missingAssets,
} from './core/assets.js';
import {
  ENV, FIRE_SITE, PHYSICS, TRAILS, WORLD, buildTerrain, candyFloorAt, candyFloorLocal,
  colliders, footprintsOverlap, groundUnder, iceStairState, iceSurfaceAt, mulberry32,
  nearestOnPolyline, polylinePoint, resolveHorizontal, ringColliders, sampleTerrainFootprint,
  scatterGrass, smooth, terrainHeight, treehouseState, treehouseSurfaceAt, walkGroundAt,
} from './world/terrain.js';
import { buildPhase2Grass, buildTreehouseReal } from './world/hill.js';
import { buildCandy } from './world/candy.js';
import { buildIce } from './world/ice.js';
import {
  buildAmbientDressing, buildHorizon, buildLife, clearMeadowVegetationFromWater,
  dressWorld, life, updateAmbient,
} from './world/environment.js';
import {
  ensureResidents, hillResidents, reactToResident, residentExcursionClear, residentParticles,
  residentRouteClear, residentState, setupResidentEvents, updateResidents,
} from './characters/residents.js';
import { VIEWS, cancelScriptedCamera, goTo, setupCameraControls } from './controls/camera.js';
import { GRAVITY, JUMP_SPEED, setupWalk, updateWalk } from './controls/walking.js';
import { setHelp, setPhoto, setupKeyboard, syncModeUI, ui, updateHud } from './interface/ui.js';

// ---------------------------------------------------------------------------
// Build
// ---------------------------------------------------------------------------
await loadModels();
await buildTerrain();
scatterGrass();
buildTreehouseReal();
buildPhase2Grass();
clearMeadowVegetationFromWater();
buildCandy();
buildIce();
buildHorizon();
buildLife();
dressWorld();
buildAmbientDressing();
await installScannedWorldAssets({ scene, terrainHeight, WORLD, mulberry32, renderer, env: ENV });
setupResidentEvents();
setupCameraControls();
setupKeyboard(goTo);

// ---------------------------------------------------------------------------
// Animate
// ---------------------------------------------------------------------------
const clock = new THREE.Clock();
const tmp = new THREE.Vector3();
const camDirTmp = new THREE.Vector3();
const focusTmp = new THREE.Vector3();

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  const t = clock.elapsedTime;

  

  if (cameraState.flying) {
    cameraState.flying.t = Math.min(1, cameraState.flying.t + dt / cameraState.flying.dur);
    const k = smooth(cameraState.flying.t);
    camera.position.lerpVectors(cameraState.flying.fromPos, cameraState.flying.toPos, k);
    camera.position.y += Math.sin(Math.PI * k) * cameraState.flying.lift;
    controls.target.lerpVectors(cameraState.flying.fromTarget, cameraState.flying.toTarget, k);
    camera.fov = cameraState.flying.fromFov + (cameraState.flying.toFov - cameraState.flying.fromFov) * k;
    camera.updateProjectionMatrix();
    if (cameraState.flying.t >= 1) {
      camera.position.copy(cameraState.flying.toPos);
      controls.target.copy(cameraState.flying.toTarget);
      camera.fov = cameraState.flying.toFov;
      camera.updateProjectionMatrix();
      cameraState.flying = null;
    }
  }

  if (walk.on) {
    updateWalk(dt);
  } else {
    // Orbit-mode keyboard controls: WASD glides along the ground, arrows orbit
    // around the look-at point, +/- zooms. All are additive with the mouse.
    let mapChanged = false;
    const speed = 240 * dt;
    const fwd = tmp.copy(controls.target).sub(camera.position).setY(0).normalize();
    const right = new THREE.Vector3(-fwd.z, 0, fwd.x);
    const move = new THREE.Vector3();
    if (keys.has('w')) move.add(fwd);
    if (keys.has('s')) move.sub(fwd);
    if (keys.has('d')) move.add(right);
    if (keys.has('a')) move.sub(right);
    if (move.lengthSq() > 0) {
      move.normalize().multiplyScalar(speed * (keys.has('shift') ? 2.2 : 1));
      controls.target.add(move);
      camera.position.add(move);
      mapChanged = true;
    }
    const orbitKeys = keys.has('arrowleft') || keys.has('arrowright') || keys.has('arrowup') || keys.has('arrowdown');
    if (orbitKeys && !cameraState.flying) {
      const offset = new THREE.Vector3().subVectors(camera.position, controls.target);
      const sph = new THREE.Spherical().setFromVector3(offset);
      if (keys.has('arrowleft')) sph.theta -= dt * 1.25;
      if (keys.has('arrowright')) sph.theta += dt * 1.25;
      if (keys.has('arrowup')) sph.phi -= dt * 0.8;
      if (keys.has('arrowdown')) sph.phi += dt * 0.8;
      sph.phi = Math.max(0.12, Math.min(controls.maxPolarAngle - 0.01, sph.phi));
      offset.setFromSpherical(sph);
      camera.position.copy(controls.target).add(offset);
      mapChanged = true;
    }
    if ((keys.has('+') || keys.has('=') || keys.has('-') || keys.has('_')) && !cameraState.flying) {
      const offset = new THREE.Vector3().subVectors(camera.position, controls.target);
      const d = offset.length();
      const nd = Math.max(controls.minDistance, Math.min(controls.maxDistance, d * (keys.has('-') || keys.has('_') ? 1.025 : 0.975)));
      offset.setLength(nd);
      camera.position.copy(controls.target).add(offset);
      mapChanged = true;
    }
    if (mapChanged) cancelScriptedCamera();
  }

  // painted sky follows the eye, and the key light stays low and warm from
  // the sunward side so the shadow frustum stays on what we are looking at
  sky.position.copy(camera.position);
  sky.material.uniforms.uTime.value = t;
  // In walk mode the shadow focus follows the walker instead of the old orbit
  // target, so late-afternoon shadows stay crisp wherever the visitor roams.
  if (walk.on) focusTmp.set(
    walk.pos.x - Math.sin(walk.yaw) * Math.cos(walk.pitch) * 26,
    walk.pos.y + 1.5 + Math.sin(walk.pitch) * 26,
    walk.pos.z - Math.cos(walk.yaw) * Math.cos(walk.pitch) * 26
  );
  else focusTmp.copy(controls.target);
  sun.position.copy(focusTmp).addScaledVector(sunDir, 600);
  sun.target.position.copy(focusTmp);
  sun.target.updateMatrixWorld();
  const wantSpan = Math.max(88, Math.min(360, camera.position.distanceTo(focusTmp) * 0.95 + 24));
  if (Math.abs(wantSpan - shadowState.span) > 0.5) {
    shadowState.span = wantSpan;
    const sc = sun.shadow.camera;
    sc.left = -wantSpan; sc.right = wantSpan; sc.top = wantSpan; sc.bottom = -wantSpan;
    sc.updateProjectionMatrix();
  }

  for (const wm of WATER_MATS) wm.uniforms.uTime.value = t;
  updateAmbient(dt, t);
  updateResidents(dt, t);

  for (const b of life.birds) {
    const d = b.userData;
    const a = t * d.speed + d.phase;
    b.position.set(Math.cos(a) * d.radius, d.height + Math.sin(a * 2) * 8, Math.sin(a) * d.radius);
    b.rotation.y = -a; // nose along the tangent of the circling flight
    const flap = Math.sin(t * 3.2 + d.phase) * 0.38;
    d.l.rotation.z = -(0.12 + flap);
    d.r.rotation.z = 0.12 + flap;
  }

  if (life.fireLight) {
    life.fireLight.intensity = life.fireOn ? 27 + Math.sin(t * 10.4) * 4.6 + Math.sin(t * 23.3) * 2.2 + Math.sin(t * 37.1) * 1.1 : 0;
  }
  if (life.flames) {
    life.flames.visible = life.fireOn;
    life.flames.children.forEach((m, i) => {
      const ph = m.userData.phase;
      const pulse = 0.9 + 0.1 * Math.sin(t * (5.7 + i * 0.31) + ph) + 0.045 * Math.sin(t * 12.9 + i * 1.9);
      m.scale.y = pulse;
      m.scale.x = 0.92 + 0.09 * Math.sin(t * 4.0 + ph * 1.7);
      m.position.x = m.userData.baseX + Math.sin(t * 2.7 + ph) * 0.07;
      m.position.y = m.userData.baseY + Math.sin(t * 3.4 + ph * 2.1) * 0.035;
      m.material.uniforms.uTime.value = t;
    });
  }
  if (life.smoke) {
    life.smoke.visible = life.fireOn;
    life.smoke.children.forEach((sm, i) => {
      const d = sm.userData;
      const age = (t * 0.075 + d.phase + 1) % 1;
      const rise = age * 5.6;
      sm.position.set(
        Math.sin(age * 6.2 + i * 1.7) * d.swirl * (0.25 + age) + d.drift * age * 1.7,
        1.72 + rise,
        Math.cos(age * 5.1 + i * 2.3) * d.swirl * (0.2 + age) + 0.14 * age
      );
      const s = 0.48 + age * 1.9;
      sm.scale.set(s * (0.92 + 0.14 * Math.sin(i * 2.1)), s, 1);
      sm.material.rotation = Math.sin(i * 1.9) * 0.6 + age * 0.35 * (i % 2 ? 1 : -1);
      // Ease in above the flame tips, then thin out as the plume disperses.
      sm.material.opacity = Math.pow(Math.sin(Math.PI * Math.min(1, age * 1.04)), 1.15) * (0.255 + 0.055 * Math.sin(t * 1.3 + i));
    });
  }

  // Compass dial: rotate the card so the heading always sits at the pointer.
  if (ui.compass) {
    camera.getWorldDirection(camDirTmp);
    const heading = Math.atan2(camDirTmp.x, -camDirTmp.z);
    ui.compass.style.transform = `rotate(${-heading}rad)`;
  }

  if (!walk.on) controls.update();
  gradePass.uniforms.uTime.value = t;
  composer.render();
}

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
  composer.setPixelRatio(renderer.getPixelRatio());
  composer.setSize(innerWidth, innerHeight);
});

setupWalk();
updateHud();
syncModeUI();

goTo('hill', true);

// Small handle for local inspection / regression checks in the console.
window.__atlasDebug = {
  THREE, scene, camera, renderer, controls, walk, VIEWS, MODELS, terrainHeight, goTo,
  composer, gradePass, bloomPass, setPhoto, setHelp,
  get photoMode() { return uiState.photoMode; }, get helpOpen() { return uiState.helpOpen; },
  waterMats: WATER_MATS, ambient: life.ambient,
  life,
  hillResidents, residentState, reactToResident, residentParticles, residentRouteClear, residentExcursionClear,
  get flying() { return cameraState.flying; },
  stepResidents: updateResidents,
  env: ENV, trails: TRAILS, physicsClasses: PHYSICS, getAssetInfo, footprintsOverlap,
  candyFloorAt, candyFloorLocal, nearestOnPolyline, polylinePoint, sampleTerrainFootprint, groundUnder,
  manifest: MANIFEST, missingAssets, fireSite: FIRE_SITE, world: WORLD,
  colliders, ringColliders, keys, walkGroundAt, resolveHorizontal, treehouseSurfaceAt,
  get treehouseInfo() { return treehouseState.info; },
  iceSurfaceAt, get iceStairInfo() { return iceStairState.info; },
  GRAVITY, JUMP_SPEED,
};

// ?cam=x,y,z,tx,ty,tz overrides the view, for inspection shots
{
  const q = new URLSearchParams(location.search).get('cam');
  if (q) {
    const v = q.split(',').map(Number);
    if (v.length >= 6 && v.every((n) => Number.isFinite(n))) {
      camera.position.set(v[0], v[1], v[2]);
      controls.target.set(v[3], v[4], v[5]);
      controls.update();
    }
  }
}

animate();
document.getElementById('loading').classList.add('gone');
