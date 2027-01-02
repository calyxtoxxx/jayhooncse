import { keys, uiState, walk } from '../core/scene.js';
import { life } from '../world/environment.js';

// ---------------------------------------------------------------------------
// UI, destinations, photo mode and help
// ---------------------------------------------------------------------------
const ui = {
  location: document.getElementById('location-name'),
  mode: document.getElementById('mode-name'),
  brandTitle: document.querySelector('#brand .title'),
  hudName: document.querySelector('#hud .name'),
  toolbar: document.getElementById('toolbar'),
  btnWalk: document.querySelector('#toolbar [data-action="walk"]'),
  btnPhoto: document.querySelector('#toolbar [data-action="photo"]'),
  btnHelp: document.querySelector('#toolbar [data-action="help"]'),
  toast: document.getElementById('toast'),
  help: document.getElementById('help'),
  photoExit: document.getElementById('photoExit'),
  compass: document.getElementById('compassDial'),
};
let toastTimer = 0;
function showToast(message, ms = 2400) {
  if (!ui.toast) return;
  ui.toast.textContent = message;
  ui.toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => ui.toast.classList.remove('show'), ms);
}

const PLACE_META = {
  world: { label: 'World overview', title: 'The whole world', heading: 'The Whole World', hud: 'World overview', blurb: 'Three kingdoms and a treehouse hill, held together by one long golden hour.' },
  hill: { label: 'The Hill', title: 'The Hill & treehouse', heading: 'The Hill Above', hud: 'The treehouse, the hamlet and the open meadow', blurb: 'Home: a crooked treehouse above the meadow, ringed by a cottage hamlet and conifer woods.' },
  candy: { label: 'Candy Kingdom', title: 'Candy Kingdom', heading: 'Candy Kingdom', hud: 'Sugarspire, the frosted town and the busy market', blurb: 'Sugarspire palace, striped towers and the frosted town at the heart of the east.' },
  ice: { label: 'Ice Kingdom', title: 'Ice Kingdom', heading: 'Ice Kingdom', hud: 'Rimecourt Palace above the frozen marsh', blurb: 'Rimecourt Palace rises from the snowfield, guarded by crystal spires and a frozen stair.' },
  fireside: { label: 'The Fireside', title: 'The fireside', heading: 'The Fireside', hud: 'The campfire in the evening grass', blurb: 'The campfire, with sparks, fireflies and butterflies in the grass.' },
  lake: { label: 'The Frozen Lake', title: 'The frozen lake', heading: 'The Frozen Lake', hud: 'Open water between shelves of blue ice', blurb: 'Open leads of dark, rippling water between shelves of blue ice and snow-capped floes.' },
  market: { label: 'Candy Main Street', title: 'Candy main street', heading: 'Candy Main Street', hud: 'Bunting, balloons and market stalls below Sugarspire', blurb: 'Market stalls, carriages and bunting beneath the clock tower and Sugarspire palace.' },
};
function setLocation(label, clearZone = false, prefix = '') {
  if (ui.location && ui.location.textContent !== label) ui.location.textContent = label;
  if (!clearZone && prefix) showToast(prefix + label, 1700);
  if (clearZone && walk.on) walk.zoneName = label.replace('Entering ', '');
}
function setHeading(title, hud) {
  if (ui.brandTitle) ui.brandTitle.textContent = title;
  if (ui.hudName) ui.hudName.textContent = hud;
}
function syncModeUI() {
  document.body.classList.toggle('walking', walk.on);
  document.body.classList.toggle('photo-mode', uiState.photoMode);
  ui.btnWalk?.setAttribute('aria-pressed', String(walk.on));
  ui.btnPhoto?.setAttribute('aria-pressed', String(uiState.photoMode));
  ui.btnHelp?.setAttribute('aria-pressed', String(uiState.helpOpen));
  if (ui.mode) ui.mode.textContent = uiState.photoMode ? 'Photo' : walk.on ? 'Walk' :  'Orbit';
}
function setPhoto(on) {
  uiState.photoMode = !!on;
  syncModeUI();
  if (uiState.photoMode) {
    if (uiState.helpOpen) setHelp(false);
    showToast('Photo mode · press P to bring the interface back', 1800);
  } else {
    showToast('Interface restored');
  }
}
function setHelp(on) {
  uiState.helpOpen = !!on;
  ui.help?.classList.toggle('hidden', !uiState.helpOpen);
  ui.help?.setAttribute('aria-hidden', String(!uiState.helpOpen));
  ui.btnHelp?.setAttribute('aria-pressed', String(uiState.helpOpen));
  if (uiState.helpOpen) document.getElementById('helpClose')?.focus();
}
function updateHud() {
  const el = document.querySelector('#hud .keys');
  if (!el) return;
  el.innerHTML = walk.on
    ? '<kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> walk · <kbd>Shift</kbd> run · <kbd>Space</kbd> jump · click to capture mouse · <kbd>E</kbd> light / smother fire · <kbd>R</kbd> hill · <kbd>V</kbd> orbit'
    : 'drag to orbit · scroll to zoom · <kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> glide · <kbd>V</kbd> walk · <kbd>E</kbd> light / smother fire · <kbd>P</kbd> photo · <kbd>H</kbd> help';
}

function setupKeyboard(goTo) {
addEventListener('keydown', (e) => {
  const k = e.key.toLowerCase();
  keys.add(k);
  if (k === 'e' && !e.repeat) {
    life.fireOn = !life.fireOn;
    if (life.flames) life.flames.visible = life.fireOn;
    if (life.smoke) life.smoke.visible = life.fireOn;
    showToast(life.fireOn ? 'Campfire lit' : 'Campfire out', 1500);
    updateHud();
  }
  const placeKeys = { '1': 'world', '2': 'hill', '3': 'candy', '4': 'ice' };
  if (placeKeys[k] && !e.repeat) {
    if (walk.on) walk.exit(true);
    goTo(placeKeys[k]);
  }
  if (k === 'p' && !e.repeat) setPhoto(!uiState.photoMode);
  if ((k === 'h' || k === '?') && !e.repeat) setHelp(!uiState.helpOpen);
  if (k === 'escape' && !e.repeat) {
    if (uiState.helpOpen) { setHelp(false); return; }
    if (uiState.photoMode) { setPhoto(false); return; }
  }
});
addEventListener('keyup', (e) => keys.delete(e.key.toLowerCase()));
addEventListener('blur', () => keys.clear());
}


export {
  ui,
  PLACE_META,
  showToast,
  setLocation,
  setHeading,
  syncModeUI,
  setPhoto,
  setHelp,
  updateHud,
  setupKeyboard,
};
