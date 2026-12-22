// Browser-side world audit. Evaluated by run-world-audit.mjs inside the live page.
// It deliberately recomputes contact and intersections from current transforms,
// rather than trusting the placement-time QA flags.
(() => {
  const d = window.__atlasDebug;
  const T = d.THREE;
  const env = d.env;
  const out = { generatedAt: new Date().toISOString(), sections: {}, failures: [] };
  const round = (n, k = 3) => Number.isFinite(n) ? +n.toFixed(k) : n;
  const cap = (arr, n = 40) => arr.slice(0, n);
  const fail = (section, message, detail) => out.failures.push({ section, message, ...(detail ? { detail } : {}) });
  const recordRows = () => env.records.map((r) => ({
    id: r.id, kind: r.kind, zone: r.zone, physics: r.physics,
    bounds: { min: r.bounds.min.toArray().map((v) => round(v)), max: r.bounds.max.toArray().map((v) => round(v)) },
    support: { type: r.support?.type, mode: r.support?.mode, supportY: round(r.support?.supportY) },
    colliders: r.colliderIds?.length || 0,
    placement: r.placement,
  }));

  // ---------------------------------------------------------------- models --
  const models = {};
  const manifestKeys = (d.manifest || []).map(([k]) => k);
  const missing = [];
  for (const [key, info] of Object.entries({})) { /* no-op */ }
  for (const key of manifestKeys) {
    const m = d.MODELS[key];
    if (!m) { missing.push(key); continue; }
    const info = d.getAssetInfo(key);
    let meshes = 0, tris = 0, verts = 0;
    m.traverse((o) => {
      if (!o.isMesh || !o.geometry) return;
      meshes++;
      const g = o.geometry;
      tris += (g.index ? g.index.count : g.attributes.position.count) / 3;
      verts += g.attributes.position?.count || 0;
    });
    models[key] = {
      localMin: info.min.toArray().map((v) => round(v)), localMax: info.max.toArray().map((v) => round(v)),
      size: info.size.toArray().map((v) => round(v)), pivotToCenter: [round(info.cx), round(info.center.y), round(info.cz)],
      originAtBase: Math.abs(info.min.y) <= 0.06, originAboveBase: info.min.y < -0.06,
      meshes, tris: Math.round(tris), verts,
    };
  }
  const usedAssets = new Set(env.records.map((r) => r.assetKey).filter(Boolean));
  for (const a of ['jay', 'sunghoon']) usedAssets.add(a);
  const unusedModels = manifestKeys.filter((k) => d.MODELS[k] && !usedAssets.has(k));
  out.sections.models = {
    manifestCount: manifestKeys.length, loadedCount: manifestKeys.filter((k) => d.MODELS[k]).length,
    missing, reportedAssetFailures: window.__assetFailures || [], unusedModels, models,
  };
  if (missing.length || (window.__assetFailures || []).length) fail('missing-assets', 'Manifest assets failed to load', { missing, reported: window.__assetFailures || [] });

  // --------------------------------------------------------- registry stats --
  const classes = {}, kinds = {}, zones = {}, physicsErrors = [];
  for (const r of env.records) {
    classes[r.physics] = (classes[r.physics] || 0) + 1;
    kinds[r.kind] = (kinds[r.kind] || 0) + 1;
    zones[r.zone] = (zones[r.zone] || 0) + 1;
    if (!d.physicsClasses.has(r.physics)) physicsErrors.push(r.id);
    if (!r.bounds || !r.footprint || !r.support || !r.root || !r.kind || !r.zone) physicsErrors.push(r.id + ':incomplete');
  }
  out.sections.inventory = {
    records: env.records.length, classes, zones, kinds, colliders: d.colliders.length, ringColliders: d.ringColliders.length,
    walkables: env.walkables.length, assetSurfaces: env.surfaces.length, placementStats: env.stats,
    invalidClassifications: physicsErrors,
  };
  if (physicsErrors.length) fail('classification', 'Records with invalid physical class or missing registry fields', { count: physicsErrors.length, sample: cap(physicsErrors) });

  // -------------------------------------------------------- invalid transforms --
  const badTransforms = [];
  let sceneMeshes = 0, sceneTris = 0, instancedMeshes = 0;
  d.scene.traverse((o) => {
    if (o.isMesh) {
      sceneMeshes++;
      const g = o.geometry;
      if (g) sceneTris += ((g.index ? g.index.count : g.attributes.position.count) / 3) * (o.isInstancedMesh ? o.count : 1);
    }
    if (o.isInstancedMesh) {
      instancedMeshes++;
      const a = o.instanceMatrix.array;
      for (let i = 0; i < a.length; i++) if (!Number.isFinite(a[i])) { badTransforms.push({ uuid: o.uuid, type: 'instancedMatrix', index: i }); break; }
    }
    const vals = [...o.position.toArray(), ...o.quaternion.toArray(), ...o.scale.toArray()];
    if (vals.some((v) => !Number.isFinite(v))) badTransforms.push({ uuid: o.uuid, name: o.name, type: o.type, issue: 'non-finite local transform' });
    if (Math.abs(o.scale.x) < 1e-7 || Math.abs(o.scale.y) < 1e-7 || Math.abs(o.scale.z) < 1e-7) badTransforms.push({ uuid: o.uuid, name: o.name, type: o.type, issue: 'zero scale' });
  });
  for (const r of env.records) {
    const b = r.bounds;
    if (![b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z].every(Number.isFinite) || b.min.x > b.max.x || b.min.y > b.max.y || b.min.z > b.max.z) {
      badTransforms.push({ envId: r.id, issue: 'invalid world bounds' });
    }
  }
  out.sections.transforms = { checkedObjects: d.scene.children.length, sceneMeshes, instancedMeshes, sceneTriangles: Math.round(sceneTris), invalidCount: badTransforms.length, invalidSample: cap(badTransforms, 20) };
  if (badTransforms.length) fail('invalid-transform', 'Non-finite, zero-scale or invalid world bounds', { count: badTransforms.length, sample: cap(badTransforms, 10) });

  // ------------------------------------------------------------ ground/support --
  const sampleFootprint = (fp, sampleRadius, sampler = d.terrainHeight) => {
    if (fp.shape === 'circle') {
      const r = sampleRadius ?? fp.r;
      const info = { min: { x: -r, z: -r }, max: { x: r, z: r }, cx: 0, cz: 0, hx: r, hz: r };
      return d.sampleTerrainFootprint(fp.x, fp.z, 0, info, 'circle', 1, sampler);
    }
    const info = { min: { x: -fp.hx, z: -fp.hz }, max: { x: fp.hx, z: fp.hz }, cx: 0, cz: 0, hx: fp.hx, hz: fp.hz };
    return d.sampleTerrainFootprint(fp.x, fp.z, fp.rot, info, 'rect', 1, sampler);
  };
  const groundFails = [];
  const groundPass = [];
  let groundChecked = 0;
  for (const r of env.records) {
    const g = r.qa?.ground;
    if (!g || r.support?.type === 'asset-surface') continue;
    // District floors and complex hand-authored shells are validated by their
    // own systems below; they are not terrain-seated props.
    if (r.support?.type === 'district-floor' || r.physics === 'walkable-surface' || r.complex) continue;
    groundChecked++;
    const candyBase = d.terrainHeight(d.world.candy.x, d.world.candy.z);
    const isCandyFloor = r.support?.type === 'candy-floor';
    const isIceLake = r.support?.type === 'ice-lake';
    const iceBase = d.terrainHeight(d.world.ice.x, d.world.ice.z);
    const sampler = isCandyFloor
      ? (wx, wz) => candyBase + d.candyFloorLocal(wx - d.world.candy.x, wz - d.world.candy.z)
      : (isIceLake ? () => iceBase + 0.14 : d.terrainHeight);
    const stats = sampleFootprint(r.footprint, g.sampleRadius, sampler);
    const gap = Math.max(...stats.values.map((v) => g.contactPlaneY - v));
    const pen = Math.max(...stats.values.map((v) => v - g.contactPlaneY));
    const allowedGap = g.allowedGap ?? 0;
    const allowedPen = g.allowedPenetration ?? 0;
    const gapOk = gap <= allowedGap + 0.025;
    const penOk = pen <= allowedPen + 0.035;
    const row = {
      id: r.id, kind: r.kind,
      at: [round(r.footprint.x, 1), round(r.footprint.z, 1)],
      method: g.sampleRadius ? `dense-disk(r=${round(g.sampleRadius)})` : (isCandyFloor ? 'candy-floor-tier' : (isIceLake ? 'ice-sheet' : 'dense-footprint')),
      samples: stats.count, contactPlaneY: round(g.contactPlaneY), terrainMin: round(stats.min), terrainMax: round(stats.max),
      gapMax: round(gap), allowedGap: round(allowedGap), penetrationMax: round(pen), allowedPenetration: round(allowedPen),
      relief: round(stats.relief), pass: gapOk && penOk,
    };
    if (!gapOk) row.issue = 'floating (contact plane above terrain)';
    else if (!penOk) row.issue = 'excessive terrain penetration';
    if (gapOk && penOk) groundPass.push(row); else groundFails.push(row);
  }
  // Cottages use levelled stone foundations: check that coping stays at/above
  // grade, footing reaches below grade, and no gap opens under any wall.
  const foundationFails = [];
  for (const r of env.records) {
    if (r.kind !== 'cottage') continue;
    const f = r.qa?.foundation;
    const stats = sampleFootprint(r.footprint);
    const ok = f.footingBottomY <= stats.min + 0.06
      && f.footingTopY >= stats.max - 0.04
      && f.wallBaseY <= stats.max + 0.20
      && f.terrainSamples >= 100;
    const row = {
      id: r.id, sampleCount: stats.count, terrainMin: round(stats.min), terrainMax: round(stats.max), relief: round(stats.relief),
      at: [round(r.footprint.x, 1), round(r.footprint.z, 1)],
      wallBaseY: round(f.wallBaseY), footingTopY: round(f.footingTopY), footingBottomY: round(f.footingBottomY),
      footerReachesBelowGrade: f.footingBottomY <= stats.min + 0.06,
      plinthCoversGrade: f.footingTopY >= stats.max - 0.04,
      doorAtGrade: f.wallBaseY <= stats.max + 0.20, pass: ok,
    };
    if (!ok) foundationFails.push(row);
  }
  // Items seated on asset-local surfaces (market counters, log tops).
  const surfaceFails = [];
  const surfacePass = [];
  const foodByParent = {};
  for (const r of env.records) {
    if (r.support?.type !== 'asset-surface') continue;
    const parent = env.byId.get(r.support.assetId);
    const surface = parent?.surfaces?.[r.support.surface];
    const info = d.getAssetInfo(r.assetKey);
    if (!parent || !surface || !info) { surfaceFails.push({ id: r.id, issue: 'missing parent surface or asset info' }); continue; }
    const scale = r.root.scale.x;
    const actualSurfaceY = parent.root.position.y + surface.localY * parent.root.scale.x;
    const bottomY = r.bounds.min.y;
    const seat = bottomY - actualSurfaceY;
    const localX = r.placement?.localX, localZ = r.placement?.localZ;
    const fits = localX - info.hx * scale >= surface.minX - 0.025 && localX + info.hx * scale <= surface.maxX + 0.025
      && localZ - info.hz * scale >= surface.minZ - 0.025 && localZ + info.hz * scale <= surface.maxZ + 0.025;
    const seatOk = seat >= -0.02 && seat <= 0.045;
    const row = {
      id: r.id, kind: r.kind, supportAsset: parent.id, surface: r.support.surface,
      at: [round(r.footprint.x, 1), round(r.footprint.z, 1)],
      bottomY: round(bottomY), surfaceY: round(actualSurfaceY), seatError: round(seat), fitsCounter: fits, pass: fits && seatOk,
    };
    if (!(fits && seatOk)) surfaceFails.push({ ...row, issue: !seatOk ? 'not seated on counter' : 'overhangs counter' });
    else surfacePass.push(row);
    foodByParent[parent.id] = (foodByParent[parent.id] || 0) + 1;
  }
  // Elevated/dependent items: every wall-mounted lantern needs its wall + bracket.
  const attachmentFails = [];
  for (const r of env.records) {
    if (r.kind !== 'ice-hanging-lantern') continue;
    const wall = env.byId.get(r.support?.assetId);
    const ok = !!wall && wall.kind === 'ice-wall' && r.qa?.support?.attachedTo === wall.id
      && r.bounds.min.y >= r.support.bracketY - 2.6 && r.bounds.min.y <= r.support.bracketY;
    if (!ok) attachmentFails.push({ id: r.id, support: r.support, boundsMinY: round(r.bounds.min.y) });
  }
  out.sections.grounding = {
    terrainSeatedChecked: groundChecked, terrainSeatedPassed: groundPass.length, terrainSeatedFailed: groundFails.length,
    groundFails: cap(groundFails, 35), foundationsChecked: env.records.filter((r) => r.kind === 'cottage').length,
    foundationFails, assetSurfaceItemsChecked: surfacePass.length + surfaceFails.length, assetSurfaceFails: cap(surfaceFails, 20),
    foodsPerStall: foodByParent, attachmentFails,
  };
  const groundFailCount = groundFails.length + foundationFails.length + surfaceFails.length + attachmentFails.length;
  if (groundFailCount) fail('grounding', 'Objects floating, buried, off-surface or detached', { terrain: groundFails.length, foundations: foundationFails.length, surfaces: surfaceFails.length, attachments: attachmentFails.length });

  // -------------------------------------------------------- collider quality --
  const colliderIssues = [];
  const colById = new Map(d.colliders.map((c) => [c.id, c]));
  for (const c of d.colliders) {
    const vals = [c.x, c.z, c.yMin, c.yMax];
    if (vals.some((v) => !Number.isFinite(v))) colliderIssues.push({ id: c.id, issue: 'non-finite' });
    if (!(c.yMin < c.yMax)) colliderIssues.push({ id: c.id, issue: 'yMin >= yMax' });
    if (c.type === 'circle' && !(c.r > 0)) colliderIssues.push({ id: c.id, issue: 'radius <= 0', c });
    if (c.type === 'box' && (!(c.hx > 0) || !(c.hz > 0))) colliderIssues.push({ id: c.id, issue: 'half extent <= 0', c });
    if (!c.envId || !env.byId.has(c.envId)) colliderIssues.push({ id: c.id, issue: 'orphan collider (no env record)', label: c.label });
  }
  for (const c of d.ringColliders) {
    const vals = [c.x, c.z, c.r, c.thick, c.yMin, c.yMax, c.gateAngle, c.gateHalf];
    if (vals.some((v) => !Number.isFinite(v))) colliderIssues.push({ id: c.id, issue: 'ring non-finite' });
    if (!(c.r > c.thick / 2)) colliderIssues.push({ id: c.id, issue: 'ring radius <= half thickness' });
    if (!(c.gateHalf > 0 && c.gateHalf < Math.PI)) colliderIssues.push({ id: c.id, issue: 'invalid gate half-angle' });
    if (!c.envId || !env.byId.has(c.envId)) colliderIssues.push({ id: c.id, issue: 'orphan ring collider', label: c.label });
  }
  const missingCollider = [];
  const footprintMismatch = [];
  let solidRecords = 0, solidWithCollider = 0, interactiveRecords = 0, interactiveWithCollider = 0;
  for (const r of env.records) {
    const own = (r.colliderIds || []).map((id) => colById.get(id)).filter(Boolean);
    if (r.physics === 'interactive') {
      interactiveRecords++;
      if (own.length) interactiveWithCollider++;
      if (!r.complex && !own.length) missingCollider.push({ id: r.id, kind: r.kind, physics: r.physics });
      continue;
    }
    if (r.physics !== 'static-solid') continue;
    solidRecords++;
    if (own.length) solidWithCollider++;
    if (!r.complex && !own.length) missingCollider.push({ id: r.id, kind: r.kind, physics: r.physics });
    if (r.complex) continue;
    if (own.length) {
      const fp = r.footprint;
      let covered = false;
      for (const c of own) {
        const cx = c.x, cz = c.z;
        const cExt = c.type === 'circle' ? c.r : Math.max(c.hx, c.hz);
        const fExt = fp.shape === 'circle' ? fp.r : Math.hypot(fp.hx, fp.hz);
        const centerDist = Math.hypot(cx - fp.x, cz - fp.z);
        const yTouches = c.yMin <= (r.support?.supportY ?? r.bounds.min.y) + 0.9 && c.yMax >= Math.min(r.bounds.max.y, (r.support?.supportY ?? r.bounds.min.y) + 0.8) - 0.1;
        const yInside = c.yMin >= r.bounds.min.y - 4.2 && c.yMax <= r.bounds.max.y + 1.6;
        if (centerDist <= fExt + cExt + 1.2 && yTouches && yInside) covered = true;
      }
      if (!covered) footprintMismatch.push({ id: r.id, kind: r.kind, footprint: fp, colliders: own.map((c) => ({ type: c.type, x: round(c.x), z: round(c.z), r: c.r, hx: c.hx, hz: c.hz, yMin: round(c.yMin), yMax: round(c.yMax) })) });
    }
  }
  out.sections.colliders = {
    checked: d.colliders.length, invalidIssues: colliderIssues.length, issuesSample: cap(colliderIssues, 30),
    staticSolidRecords: solidRecords, staticSolidWithCollider: solidWithCollider, missingCollider: cap(missingCollider, 40),
    interactiveRecords, interactiveWithCollider,
    horizontalOrVerticalMismatch: cap(footprintMismatch, 30), mismatchCount: footprintMismatch.length,
  };
  if (colliderIssues.length || missingCollider.length || footprintMismatch.length) fail('colliders', 'Invalid, missing or mismatched collision geometry', { issues: colliderIssues.length, missing: missingCollider.length, mismatch: footprintMismatch.length });

  // ------------------------------------------------ unintended intersections --
  const parentChild = (a, b) => a.parentId === b.id || b.parentId === a.id || a.support?.assetId === b.id || b.support?.assetId === a.id;
  const solidPairs = [], softPairs = [];
  const consider = env.records.filter((r) => !r.complex && r.physics !== 'walkable-surface');
  for (let i = 0; i < consider.length; i++) {
    for (let j = i + 1; j < consider.length; j++) {
      const a = consider[i], b = consider[j];
      if (parentChild(a, b)) continue;
      if (a.overlapGroup && a.overlapGroup === b.overlapGroup) continue;
      if (!d.footprintsOverlap(a.footprint, b.footprint, 0.03)) continue;
      if (a.bounds.min.y >= b.bounds.max.y - 0.18 || b.bounds.min.y >= a.bounds.max.y - 0.18) continue;
      const row = { a: a.id, aKind: a.kind, b: b.id, bKind: b.kind, aCenter: [round(a.footprint.x, 2), round(a.footprint.z, 2)], bCenter: [round(b.footprint.x, 2), round(b.footprint.z, 2)] };
      const sa = a.physics === 'static-solid' || a.physics === 'interactive';
      const sb = b.physics === 'static-solid' || b.physics === 'interactive';
      if (sa && sb) solidPairs.push(row);
      else softPairs.push(row);
    }
  }
  out.sections.intersections = {
    checkedPairs: consider.length * (consider.length - 1) / 2,
    solidOverlapCount: solidPairs.length, solidOverlapSample: cap(solidPairs, 40),
    decorativeOverlapCount: softPairs.length, decorativeOverlapSample: cap(softPairs, 25),
  };
  if (solidPairs.length) fail('geometry-intersections', 'Solid records with overlapping footprints and vertical ranges', { count: solidPairs.length, sample: cap(solidPairs, 12) });

  // ------------------------------------------------------- navigation audits --
  const blockedPoint = (x, z, feetY) => {
    const p = { x, z };
    d.resolveHorizontal(p, feetY);
    return Math.hypot(p.x - x, p.z - z) > 0.03;
  };
  const samplePolyline = (points, step = 1.2) => {
    const outPts = [];
    for (let s = 0; s < points.length - 1; s++) {
      const a = points[s], b = points[s + 1];
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
      const n = Math.max(1, Math.ceil(l / step));
      for (let k = 0; k < n; k++) {
        const t = k / n;
        outPts.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, l / n]);
      }
    }
    outPts.push([points[points.length - 1][0], points[points.length - 1][1], 0]);
    return outPts;
  };
  const trailChecks = [];
  let trailSamples = 0, trailBlocked = 0;
  for (const tr of d.trails) {
    const pts = samplePolyline(tr.points, 1.2);
    const blocked = [];
    for (let i = 0; i < pts.length; i++) {
      const [x, z] = pts[i];
      const prev = pts[Math.max(0, i - 1)], next = pts[Math.min(pts.length - 1, i + 1)];
      let tx = next[0] - prev[0], tz = next[1] - prev[1];
      const tl = Math.hypot(tx, tz) || 1; tx /= tl; tz /= tl;
      for (const off of [-1.8, 0, 1.8]) {
        const px = x - tz * off, pz = z + tx * off;
        trailSamples++;
        const th = d.terrainHeight(px, pz);
        const wy = d.walkGroundAt(px, pz, th + 5.0);
        if (!Number.isFinite(wy) || blockedPoint(px, pz, wy)) { trailBlocked++; if (blocked.length < 25) blocked.push({ x: round(px, 1), z: round(pz, 1), offset: off, wy: round(wy) }); }
      }
    }
    trailChecks.push({ id: tr.id, label: tr.label, samples: pts.length * 3, blocked: blocked.length, blockedSample: blocked, routeLength: round(pts.reduce((s, p) => s + p[2], 0), 1) });
  }
  const gateChecks = [];
  const probeGrid = (name, points) => {
    const blocked = [], samples = [];
    for (const [x, z] of points) {
      const th = d.terrainHeight(x, z);
      const wy = d.walkGroundAt(x, z, th + 4.0);
      const b = blockedPoint(x, z, wy);
      samples.push({ x: round(x, 1), z: round(z, 1), wy: round(wy), blocked: b });
      if (b) blocked.push([round(x, 1), round(z, 1)]);
    }
    gateChecks.push({ name, tested: points.length, blocked: blocked.length, blockedSample: cap(blocked, 12), samples: cap(samples, 40) });
    return blocked.length;
  };
  // Candy gate: opening axis runs along world X; z across the street.
  const cg = [];
  for (const dx of [-7, -4, 0, 4, 7]) for (const dz of [-4.5, -3, -1.5, 0, 1.5, 3, 4.5]) cg.push([d.world.candy.x - 100 + dx, d.world.candy.z + dz]);
  let navFail = probeGrid('Candy gate opening', cg);
  const ig = [];
  for (const dx of [-7, -4, 0, 4, 7]) for (const dz of [-2.6, -1.3, 0, 1.3, 2.6]) ig.push([d.world.ice.x + 112 + dx, d.world.ice.z + dz]);
  navFail += probeGrid('Ice gate opening', ig);
  // Candy main street: gate threshold to the castle forecourt along local z=0.
  const cs = [];
  for (let lx = -100; lx <= -39; lx += 2) for (const dz of [-1.5, 0, 1.5]) cs.push([d.world.candy.x + lx, d.world.candy.z + dz]);
  navFail += probeGrid('Candy main street (gate -> castle forecourt)', cs);

  // Registered walkable surfaces: verify the support service returns the
  // intended height and that the route is not blocked by a stray collider.
  const walkableChecks = [];
  for (const w of env.walkables) {
    if (w.ramp) {
      const samples = [];
      for (let k = 0; k <= 20; k++) {
        const t = k / 20;
        const x = w.ramp.ax + (w.ramp.bx - w.ramp.ax) * t, z = w.ramp.az + (w.ramp.bz - w.ramp.az) * t;
        const expected = w.ramp.y0 + (w.ramp.y1 - w.ramp.y0) * t;
        const actual = d.iceSurfaceAt(x, z, expected + 0.2);
        const feet = d.walkGroundAt(x, z, expected + 0.3);
        const blocked = blockedPoint(x, z, feet);
        samples.push({ x: round(x, 1), z: round(z, 1), expected: round(expected), actual: round(actual), feet: round(feet), blocked, pass: actual !== null && Math.abs(actual - expected) <= 0.06 && Math.abs(feet - expected) <= 0.06 && !blocked });
      }
      walkableChecks.push({ id: w.id, kind: w.kind, samples: samples.length, failed: samples.filter((s) => !s.pass).length, sample: cap(samples.filter((s) => !s.pass), 12) });
    } else if (w.rect) {
      const samples = [];
      const cx = (w.rect.x0 + w.rect.x1) / 2, cz = (w.rect.z0 + w.rect.z1) / 2;
      const pts = [[cx, cz], [w.rect.x0 + 1, cz], [w.rect.x1 - 1, cz], [cx, w.rect.z0 + 0.6], [cx, w.rect.z1 - 0.6]];
      for (const [x, z] of pts) {
        const expected = w.rect.baseY + w.rect.localY;
        const feet = d.walkGroundAt(x, z, expected + 0.3);
        const blocked = blockedPoint(x, z, feet);
        samples.push({ x: round(x, 1), z: round(z, 1), expected: round(expected), feet: round(feet), blocked, pass: Math.abs(feet - expected) <= 0.08 && !blocked });
      }
      walkableChecks.push({ id: w.id, kind: w.kind, samples: samples.length, failed: samples.filter((s) => !s.pass).length, sample: cap(samples.filter((s) => !s.pass), 12) });
    } else if (w.disc) {
      const samples = [];
      const base = d.terrainHeight(d.world.candy.x, d.world.candy.z);
      // Support heights along the open main street cross all three tiers.
      // Collision on the street is verified separately by the gate/street probe.
      for (const lx of [-94, -89, -84, -78, -68, -55, -42]) {
        const x = d.world.candy.x + lx, z = d.world.candy.z;
        const expected = base + d.candyFloorLocal(lx, 0);
        const feet = d.walkGroundAt(x, z, base + 1.2);
        const blocked = blockedPoint(x, z, feet);
        samples.push({ x: round(x, 1), z: round(z, 1), expected: round(expected), feet: round(feet), blocked, pass: Math.abs(feet - expected) <= 0.06 });
      }
      walkableChecks.push({ id: w.id, kind: w.kind, samples: samples.length, failed: samples.filter((s) => !s.pass).length, sample: cap(samples.filter((s) => !s.pass), 12) });
    } else if (w.ellipse) {
      const samples = [];
      for (const [fx, fz] of [[0, 0], [0.5, 0], [-0.5, 0], [0, 0.5], [0, -0.5], [0.35, 0.35]]) {
        const x = w.ellipse.cx + w.ellipse.rx * fx, z = w.ellipse.cz + w.ellipse.rz * fz;
        const expected = w.ellipse.baseY + w.ellipse.localY;
        const feet = d.walkGroundAt(x, z, expected + 0.3);
        const blocked = blockedPoint(x, z, feet);
        samples.push({ x: round(x, 1), z: round(z, 1), expected: round(expected), feet: round(feet), blocked, pass: Math.abs(feet - expected) <= 0.08 && !blocked });
      }
      walkableChecks.push({ id: w.id, kind: w.kind, samples: samples.length, failed: samples.filter((s) => !s.pass).length, sample: cap(samples.filter((s) => !s.pass), 12) });
    } else if (w.type === 'walkable-surface' && w.a && w.b) {
      const samples = [];
      for (let k = 1; k < 8; k++) {
        const t = k / 8;
        const x = w.a[0] + (w.b[0] - w.a[0]) * t, z = w.a[1] + (w.b[1] - w.a[1]) * t;
        const expected = w.yStart + (w.yEnd - w.yStart) * t;
        if (w.family === 'phase2-bridge') {
          // Phase 2 authored arch bridges use the general ice/walk surface
          // service (cosine crystal arch / parabolic timber deck), not the
          // treehouse-only support lookup below.
          const actual = d.iceSurfaceAt(x, z, expected + 0.35);
          const feet = d.walkGroundAt(x, z, expected + 0.45);
          const blocked = blockedPoint(x, z, feet);
          const tolerance = 0.12;
          samples.push({ x: round(x, 1), z: round(z, 1), expected: round(expected), actual: round(actual), feet: round(feet), blocked, pass: actual !== null && Math.abs(actual - expected) <= tolerance && Math.abs(feet - expected) <= tolerance && !blocked });
          continue;
        }
        const surfaceMaxY = expected + (w.kind === 'rope-bridge' ? 0.85 : 0.45);
        const surf = d.treehouseSurfaceAt(x, z, surfaceMaxY);
        const blocked = surf !== null && blockedPoint(x, z, surf + 0.02);
        const tolerance = w.kind === 'rope-bridge' ? 0.85 : (w.kind === 'ramp' ? 0.45 : 0.35);
        samples.push({ x: round(x, 1), z: round(z, 1), expected: round(expected), surface: surf === null ? null : round(surf), blocked, pass: surf !== null && !blocked && Math.abs(surf - expected) <= tolerance });
      }
      walkableChecks.push({ id: w.id, kind: w.kind, samples: samples.length, failed: samples.filter((s) => !s.pass).length, sample: cap(samples.filter((s) => !s.pass), 12) });
    }
  }
  const walkFail = walkableChecks.reduce((s, w) => s + w.failed, 0);
  navFail += walkFail + trailBlocked;
  out.sections.navigation = {
    trailSamples, trailBlocked, trailChecks,
    gateAndStreetChecks: gateChecks,
    walkableChecks,
    walkableFailed: walkFail,
  };
  if (trailBlocked || gateChecks.some((g) => g.blocked) || walkFail) fail('navigation', 'Blocked trail samples, gate/street probes or broken walkable surfaces', { trailBlocked, gateBlocked: gateChecks.map((g) => [g.name, g.blocked]), walkableFailed: walkFail });

  // -------------------------------------------------- hero geometry presence --
  const heroKinds = ['treehouse', 'firepit', 'candy-castle', 'candy-tower', 'candy-wall', 'candy-floor', 'ice-mountain', 'ice-stair', 'ice-lake', 'ice-jetty', 'ice-wall', 'candy-gate', 'ice-gatehouse'];
  const hero = {};
  for (const k of heroKinds) {
    const recs = env.records.filter((r) => r.kind === k);
    hero[k] = {
      count: recs.length,
      triangles: recs.reduce((s, r) => { let t = 0; r.root.traverse((o) => { if (o.isMesh && o.geometry) { const g = o.geometry; t += (g.index ? g.index.count : g.attributes.position.count) / 3 * (o.isInstancedMesh ? o.count : 1); } }); return s + t; }, 0),
      boundsMin: recs[0] ? recs[0].bounds.min.toArray().map((v) => round(v, 1)) : null,
      boundsMax: recs[0] ? recs[0].bounds.max.toArray().map((v) => round(v, 1)) : null,
    };
  }
  out.sections.heroGeometry = hero;
  // Full placement report: one row per registered object (id, zone, class,
  // world bounds, support datum, collider count, placement inputs).
  out.sections.records = recordRows();

  // --------------------------------------------------------- summary totals --
  out.summary = {
    environmentObjects: env.records.length,
    environmentObjectsPassed: env.records.length - new Set(out.failures.flatMap((f) => (f.detail?.sample || []).map((r) => r.id).filter(Boolean))).size,
    failureCount: out.failures.length,
    failureSections: out.failures.map((f) => f.section),
    recordsByClass: classes,
    colliders: d.colliders.length, ringColliders: d.ringColliders.length,
    sceneMeshes, sceneTriangles: Math.round(sceneTris),
  };
  return out;
})()
