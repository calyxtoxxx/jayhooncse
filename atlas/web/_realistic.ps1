$ErrorActionPreference = 'Stop'
$f = 'E:\jayhoon cse\atlas\web\app.js'
$t = Get-Content $f -Raw

# 1) texture loader + ground texture helper, inserted after the GLTF loader
$anchor = 'const loader = new GLTFLoader();'
$helper = @'
const loader = new GLTFLoader();
const textureLoader = new THREE.TextureLoader();

function groundTextures() {
  const load = (file, srgb) => {
    const tex = textureLoader.load('assets/textures/' + file);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(220, 220);
    tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
    if (srgb) tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  };
  return {
    map: load('grass_ground/diffuse.jpg', true),
    normalMap: load('grass_ground/normal.jpg', false),
    roughnessMap: load('grass_ground/arm.jpg', false),
  };
}
'@
if (-not $t.Contains($anchor)) { throw 'loader anchor missing' }
$t = $t.Replace($anchor, $helper)

# 2) terrain: textured standard material
$oldTerrain = @'
  const mesh = new THREE.Mesh(
    geo,
    new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: gradient })
  );
  mesh.receiveShadow = true;
  scene.add(mesh);
'@
$newTerrain = @'
  const gt = groundTextures();
  const mesh = new THREE.Mesh(
    geo,
    new THREE.MeshStandardMaterial({
      vertexColors: true,
      map: gt.map,
      normalMap: gt.normalMap,
      normalScale: new THREE.Vector2(0.9, 0.9),
      roughnessMap: gt.roughnessMap,
      roughness: 0.95,
      metalness: 0.0,
    })
  );
  mesh.receiveShadow = true;
  scene.add(mesh);
'@
if ($t.Contains($oldTerrain)) { $t = $t.Replace($oldTerrain, $newTerrain) } else { Write-Output 'WARN terrain block not found' }

# 3) loaded models: standard material with the full map set
$oldCel = @'
    const toonMat = new THREE.MeshToonMaterial({
      map: src.map || null,
      color: src.color ? src.color.clone() : new THREE.Color(0xffffff),
      gradientMap: gradient,
      transparent: src.transparent === true,
      opacity: src.opacity ?? 1,
      side: src.side ?? THREE.FrontSide,
    });
'@
$newCel = @'
    const toonMat = new THREE.MeshStandardMaterial({
      map: src.map || null,
      normalMap: src.normalMap || null,
      roughnessMap: src.roughnessMap || null,
      metalnessMap: src.metalnessMap || null,
      aoMap: src.aoMap || null,
      color: src.color ? src.color.clone() : new THREE.Color(0xffffff),
      roughness: src.roughness ?? 0.85,
      metalness: src.metalness ?? 0.0,
      transparent: src.transparent === true,
      opacity: src.opacity ?? 1,
      side: src.side ?? THREE.FrontSide,
    });
'@
if ($t.Contains($oldCel)) { $t = $t.Replace($oldCel, $newCel) } else { Write-Output 'WARN celify block not found' }

# 4) grass cards: textured standard material
$oldGrass = @'
  const mats = [0x86b04d, 0x6f9a41, 0x9cc258].map((c) =>
    new THREE.MeshToonMaterial({
      color: c,
      gradientMap: gradient,
      side: THREE.DoubleSide,
    })
  );
'@
$newGrass = @'
  const bladeTex = textureLoader.load('assets/textures/leafy_grass/diffuse.jpg');
  bladeTex.wrapS = bladeTex.wrapT = THREE.RepeatWrapping;
  bladeTex.colorSpace = THREE.SRGBColorSpace;
  const mats = [0x9dbf63, 0x86b04d, 0xb0cf72].map((c) =>
    new THREE.MeshStandardMaterial({
      color: c,
      map: bladeTex,
      roughness: 0.9,
      metalness: 0,
      side: THREE.DoubleSide,
    })
  );
'@
if ($t.Contains($oldGrass)) { $t = $t.Replace($oldGrass, $newGrass) } else { Write-Output 'WARN grass block not found' }

Set-Content -LiteralPath $f -Value $t -NoNewline
Write-Output 'applied'
