use bevy::{
    image::ImageLoaderSettings,
    math::Affine2,
    pbr::{CascadeShadowConfigBuilder, NotShadowCaster},
    prelude::*,
    render::{
        mesh::{Indices, VertexAttributeValues},
        render_asset::RenderAssetUsages,
        render_resource::PrimitiveTopology,
    },
};
use std::f32::consts::{PI, TAU};

// -----------------------------------------------------------------------------
// Layout
// -----------------------------------------------------------------------------

pub const TREE_X: f32 = -7.0;
pub const TREE_Z: f32 = -9.0;

const DECK_X0: f32 = TREE_X - 3.2;
const DECK_X1: f32 = TREE_X + 6.8;
const DECK_Z0: f32 = TREE_Z - 3.2;
const DECK_Z1: f32 = TREE_Z + 3.2;
const DECK_THICK: f32 = 0.24;

const CABIN_X0: f32 = TREE_X + 2.2;
const CABIN_X1: f32 = TREE_X + 6.5;
const CABIN_Z0: f32 = TREE_Z - 2.4;
const CABIN_Z1: f32 = TREE_Z + 2.4;
const CABIN_H: f32 = 3.0;
const WALL_T: f32 = 0.06;

const STAIR_X: f32 = TREE_X + 4.4;
const STAIR_HALF: f32 = 0.75;
const STAIR_Z_TOP: f32 = DECK_Z1;
const STAIR_RUN: f32 = 5.0;
const STAIR_STEPS: i32 = 12;

const DOOR_X: f32 = STAIR_X;
const DOOR_W: f32 = 1.0;
const DOOR_H: f32 = 2.05;

const BRIDGE_Z: f32 = TREE_Z - 1.2;
const BRIDGE_HALF: f32 = 0.8;

const LOOK_X0: f32 = -28.0;
const LOOK_X1: f32 = -23.4;
const LOOK_Z0: f32 = TREE_Z - 3.4;
const LOOK_Z1: f32 = TREE_Z + 2.6;
const LOOK_TREE: Vec2 = Vec2::new(-25.7, -10.2);

const FIRE_X: f32 = 7.8;
const FIRE_Z: f32 = 2.4;

// The Tree Fort yard pond. The terrain blends down to POND_LEVEL here.
const POND_X: f32 = 7.6;
const POND_Z: f32 = -13.2;
const POND_RX: f32 = 2.45;
const POND_RZ: f32 = 1.70;
const POND_LEVEL: f32 = 4.02;

pub const PLAYER_START: Vec2 = Vec2::new(2.0, 11.5);

/// Dev/test start at the foot of the treehouse stairs, facing straight uphill.
pub fn stairs_start() -> Vec3 {
    let x = STAIR_X;
    let z = STAIR_Z_TOP + STAIR_RUN - 0.15;
    Vec3::new(x, terrain_height(x, z), z)
}

/// Dev/test start on the deck, just outside the front door, facing into the cabin.
pub fn door_start() -> Vec3 {
    Vec3::new(DOOR_X, deck_y(), CABIN_Z1 + 0.8)
}

/// Dev/test start on the deck at the bridge entrance, facing toward the lookout.
pub fn bridge_start() -> Vec3 {
    Vec3::new(DECK_X0 + 0.9, deck_y(), BRIDGE_Z)
}

/// Dev/test start at the lookout, face-on to the pair at the rail.
pub fn lookout_start() -> Vec3 {
    Vec3::new(-23.50, deck_y(), -8.55)
}

/// Dev/test start on the front porch beside BMO and the charging dock.
pub fn porch_start() -> Vec3 {
    Vec3::new(-2.6, deck_y(), -6.05)
}

/// Dev/test start in the yard, looking toward the coop and Tree Fort.
pub fn yard_start() -> Vec3 {
    let x = 4.7;
    let z = -5.4;
    Vec3::new(x, terrain_height(x, z), z)
}

/// Dev/test start facing the Tree Fort front, stairs and yard.
pub fn fort_start() -> Vec3 {
    let x = 4.2;
    let z = 1.2;
    Vec3::new(x, terrain_height(x, z), z)
}

/// Dev/test start beside the Tree Fort yard pond.
pub fn pond_start() -> Vec3 {
    let x = 4.7;
    let z = -10.4;
    Vec3::new(x, terrain_height(x, z), z)
}

/// Dev/test start in the wildflower meadow, looking toward the pair.
pub fn meadow_start() -> Vec3 {
    let x = 11.7;
    let z = 14.0;
    Vec3::new(x, terrain_height(x, z), z)
}

/// True when the visitor is close enough to tend the firepit.
pub fn near_fire(pos: Vec3) -> bool {
    let d = Vec2::new(pos.x - FIRE_X, pos.z - FIRE_Z);
    d.length() < 3.2
}

/// Dev/test start beside the firepit, facing the fire.
pub fn fire_start() -> Vec3 {
    let x = FIRE_X - 3.4;
    let z = FIRE_Z + 3.2;
    Vec3::new(x, terrain_height(x, z), z)
}

pub const PATH: &[(f32, f32)] = &[
    (2.0, 14.0),
    (1.4, 11.4),
    (0.2, 8.6),
    (-1.2, 5.8),
    (-2.3, 2.8),
    (-2.6, -0.5),
];
const PATH_TO_FIRE: &[(f32, f32)] = &[
    (-1.2, 5.8),
    (2.0, 4.7),
    (5.3, 3.5),
    (7.2, 2.7),
];

fn deck_y() -> f32 {
    terrain_height(TREE_X, TREE_Z) + 2.7
}

fn cabin_top() -> f32 {
    deck_y() + CABIN_H
}

fn stair_bottom_y() -> f32 {
    terrain_height(STAIR_X, STAIR_Z_TOP + STAIR_RUN)
}

// -----------------------------------------------------------------------------
// Terrain
// -----------------------------------------------------------------------------

pub fn terrain_height(x: f32, z: f32) -> f32 {
    let r = (x * x + z * z).sqrt();
    let mut h = 5.0 * (-(r / 26.0).powi(2)).exp();
    h += 14.0 * (-(((x + 58.0) / 40.0).powi(2) + ((z + 76.0) / 30.0).powi(2))).exp();
    h += 18.0 * (-(((x - 72.0) / 46.0).powi(2) + ((z + 92.0) / 38.0).powi(2))).exp();
    h += 11.0 * (-(((x + 95.0) / 45.0).powi(2) + ((z - 5.0) / 40.0).powi(2))).exp();
    h += 12.0 * (-(((x - 95.0) / 50.0).powi(2) + ((z - 10.0) / 40.0).powi(2))).exp();
    h += 8.0 * (-(((x + 20.0) / 50.0).powi(2) + ((z + 160.0) / 35.0).powi(2))).exp();
    h += 0.035 * (x * 0.17).sin() * (z * 0.15).cos();

    // Flatten a shallow basin for the yard pond. The influence ellipse is wider
    // than the water so the banks blend into the hill without a seam.
    let dx = (x - POND_X) / 3.65;
    let dz = (z - POND_Z) / 2.95;
    let d2 = dx * dx + dz * dz;
    if d2 < 1.0 {
        let t = 1.0 - d2;
        let t = t * t * (3.0 - 2.0 * t);
        h = h * (1.0 - t) + POND_LEVEL * t;
    }
    h
}

fn terrain_mesh() -> Mesh {
    let cells = 300usize;
    let size = 320.0f32;
    let mut positions = Vec::with_capacity((cells + 1) * (cells + 1));
    let mut normals = Vec::with_capacity((cells + 1) * (cells + 1));
    let mut uvs = Vec::with_capacity((cells + 1) * (cells + 1));
    let mut indices = Vec::new();

    for iz in 0..=cells {
        for ix in 0..=cells {
            let x = (ix as f32 / cells as f32 - 0.5) * size;
            let z = (iz as f32 / cells as f32 - 0.5) * size;
            let y = terrain_height(x, z);
            positions.push([x, y, z]);
            let e = 0.4;
            let n = Vec3::new(
                terrain_height(x - e, z) - terrain_height(x + e, z),
                2.0 * e,
                terrain_height(x, z - e) - terrain_height(x, z + e),
            )
            .normalize();
            normals.push([n.x, n.y, n.z]);
            uvs.push([x / size + 0.5, z / size + 0.5]);
        }
    }

    let strip = cells + 1;
    for iz in 0..cells {
        for ix in 0..cells {
            let i0 = (iz * strip + ix) as u32;
            let i1 = i0 + 1;
            let i2 = i0 + strip as u32;
            let i3 = i2 + 1;
            indices.extend_from_slice(&[i0, i2, i1, i1, i2, i3]);
        }
    }

    Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, normals)
    .with_inserted_attribute(Mesh::ATTRIBUTE_UV_0, uvs)
    .with_inserted_indices(Indices::U32(indices))
    .with_generated_tangents()
    .unwrap()
}

// -----------------------------------------------------------------------------
// Collision world
// -----------------------------------------------------------------------------

#[derive(Clone, Copy)]
pub struct Aabb {
    pub min: Vec3,
    pub max: Vec3,
}

#[derive(Clone, Copy)]
pub struct Circle {
    pub x: f32,
    pub z: f32,
    pub r: f32,
    pub min_y: f32,
    pub max_y: f32,
}

#[derive(Clone, Copy)]
enum Surface {
    Rect {
        x0: f32,
        x1: f32,
        z0: f32,
        z1: f32,
        y: f32,
    },
    Ramp {
        x0: f32,
        x1: f32,
        z_top: f32,
        z_bottom: f32,
        y_top: f32,
        y_bottom: f32,
    },
}

#[derive(Resource, Default)]
pub struct CollisionWorld {
    boxes: Vec<Aabb>,
    circles: Vec<Circle>,
    surfaces: Vec<Surface>,
}

impl CollisionWorld {
    fn add_box(&mut self, min: Vec3, max: Vec3) {
        self.boxes.push(Aabb { min, max });
    }

    fn add_circle(&mut self, x: f32, z: f32, r: f32, min_y: f32, max_y: f32) {
        self.circles.push(Circle {
            x,
            z,
            r,
            min_y,
            max_y,
        });
    }

    fn add_surface(&mut self, surface: Surface) {
        self.surfaces.push(surface);
    }

    fn surface_height(&self, x: f32, z: f32, feet_y: f32) -> Option<f32> {
        let mut chosen: Option<f32> = None;
        for surface in &self.surfaces {
            let h = match *surface {
                Surface::Rect { x0, x1, z0, z1, y } => {
                    if x >= x0 && x <= x1 && z >= z0 && z <= z1 {
                        Some(y)
                    } else {
                        None
                    }
                }
                Surface::Ramp {
                    x0,
                    x1,
                    z_top,
                    z_bottom,
                    y_top,
                    y_bottom,
                } => {
                    if x >= x0 && x <= x1 && z >= z_top && z <= z_bottom {
                        let t = ((z - z_top) / (z_bottom - z_top)).clamp(0.0, 1.0);
                        Some(y_top + (y_bottom - y_top) * t)
                    } else {
                        None
                    }
                }
            };
            if let Some(h) = h {
                if feet_y + 0.72 >= h - 0.02 {
                    chosen = Some(chosen.map_or(h, |old| old.max(h)));
                }
            }
        }
        chosen
    }

    pub fn ground(&self, feet: Vec3) -> f32 {
        let terrain = terrain_height(feet.x, feet.z);
        match self.surface_height(feet.x, feet.z, feet.y) {
            Some(platform) => terrain.max(platform),
            None => terrain,
        }
    }

    /// Highest walkable surface at or below `ceiling_y`, for landing from a jump.
    pub fn floor_below(&self, x: f32, z: f32, ceiling_y: f32) -> f32 {
        let mut chosen = terrain_height(x, z);
        for surface in &self.surfaces {
            let h = match *surface {
                Surface::Rect { x0, x1, z0, z1, y } => {
                    if x >= x0 && x <= x1 && z >= z0 && z <= z1 {
                        Some(y)
                    } else {
                        None
                    }
                }
                Surface::Ramp {
                    x0,
                    x1,
                    z_top,
                    z_bottom,
                    y_top,
                    y_bottom,
                } => {
                    if x >= x0 && x <= x1 && z >= z_top && z <= z_bottom {
                        let t = ((z - z_top) / (z_bottom - z_top)).clamp(0.0, 1.0);
                        Some(y_top + (y_bottom - y_top) * t)
                    } else {
                        None
                    }
                }
            };
            if let Some(h) = h {
                if h <= ceiling_y {
                    chosen = chosen.max(h);
                }
            }
        }
        chosen
    }

    pub fn resolve(&self, pos: &mut Vec3, radius: f32) {
        let feet = pos.y;
        let head = feet + 1.7;

        for circle in &self.circles {
            if head < circle.min_y || feet > circle.max_y {
                continue;
            }
            let dx = pos.x - circle.x;
            let dz = pos.z - circle.z;
            let dist = (dx * dx + dz * dz).sqrt();
            let min_dist = circle.r + radius;
            if dist < min_dist {
                if dist < 0.0001 {
                    pos.x += min_dist;
                } else {
                    let push = (min_dist - dist) / dist;
                    pos.x += dx * push;
                    pos.z += dz * push;
                }
            }
        }

        for aabb in &self.boxes {
            if head < aabb.min.y || feet > aabb.max.y {
                continue;
            }
            let cx = pos.x.clamp(aabb.min.x, aabb.max.x);
            let cz = pos.z.clamp(aabb.min.z, aabb.max.z);
            let dx = pos.x - cx;
            let dz = pos.z - cz;
            let dist_sq = dx * dx + dz * dz;
            if dist_sq >= radius * radius {
                continue;
            }
            if dist_sq > 0.000001 {
                let dist = dist_sq.sqrt();
                let push = (radius - dist) / dist;
                pos.x += dx * push;
                pos.z += dz * push;
            } else {
                let left = (pos.x - aabb.min.x).abs();
                let right = (aabb.max.x - pos.x).abs();
                let front = (pos.z - aabb.min.z).abs();
                let back = (aabb.max.z - pos.z).abs();
                let m = left.min(right).min(front).min(back);
                if m == left {
                    pos.x = aabb.min.x - radius;
                } else if m == right {
                    pos.x = aabb.max.x + radius;
                } else if m == front {
                    pos.z = aabb.min.z - radius;
                } else {
                    pos.z = aabb.max.z + radius;
                }
            }
        }
    }
}

// -----------------------------------------------------------------------------
// Materials
// -----------------------------------------------------------------------------

struct Mats {
    bark: Handle<StandardMaterial>,
    bark_cyl: Handle<StandardMaterial>,
    wall: Handle<StandardMaterial>,
    plaster: Handle<StandardMaterial>,
    deck: Handle<StandardMaterial>,
    green: Handle<StandardMaterial>,
    stone: Handle<StandardMaterial>,
    ground: Handle<StandardMaterial>,
    dirt: Handle<StandardMaterial>,
    iron: Handle<StandardMaterial>,
    rope: Handle<StandardMaterial>,
    window: Handle<StandardMaterial>,
    lantern: Handle<StandardMaterial>,
    flame: Handle<StandardMaterial>,
    cloth: [Handle<StandardMaterial>; 4],
    leaf: [Handle<StandardMaterial>; 3],
    grass: [Handle<StandardMaterial>; 3],
    flower: [Handle<StandardMaterial>; 3],
    sky: Handle<StandardMaterial>,
}

fn load_normal(asset_server: &AssetServer, path: &str) -> Handle<Image> {
    asset_server.load_with_settings(path, |s: &mut ImageLoaderSettings| {
        s.is_srgb = false;
    })
}

fn load_linear(asset_server: &AssetServer, path: &str) -> Handle<Image> {
    asset_server.load_with_settings(path, |s: &mut ImageLoaderSettings| {
        s.is_srgb = false;
    })
}

fn pbr(
    asset_server: &AssetServer,
    materials: &mut Assets<StandardMaterial>,
    folder: &str,
    uv_transform: Affine2,
) -> Handle<StandardMaterial> {
    let diffuse = asset_server.load(format!("textures/adventure/{folder}/diffuse.jpg"));
    let normal = load_normal(
        asset_server,
        &format!("textures/adventure/{folder}/normal.jpg"),
    );
    let arm = load_linear(
        asset_server,
        &format!("textures/adventure/{folder}/arm.jpg"),
    );
    materials.add(StandardMaterial {
        base_color: Color::WHITE,
        base_color_texture: Some(diffuse),
        normal_map_texture: Some(normal),
        metallic_roughness_texture: Some(arm.clone()),
        occlusion_texture: Some(arm),
        perceptual_roughness: 1.0,
        metallic: 0.0,
        uv_transform,
        ..default()
    })
}

fn solid(
    materials: &mut Assets<StandardMaterial>,
    color: Color,
    roughness: f32,
) -> Handle<StandardMaterial> {
    materials.add(StandardMaterial {
        base_color: color,
        perceptual_roughness: roughness,
        metallic: 0.0,
        ..default()
    })
}

fn glow(
    materials: &mut Assets<StandardMaterial>,
    base: Color,
    emissive: LinearRgba,
    roughness: f32,
) -> Handle<StandardMaterial> {
    materials.add(StandardMaterial {
        base_color: base,
        emissive,
        perceptual_roughness: roughness,
        metallic: 0.0,
        ..default()
    })
}

fn card_material(
    asset_server: &AssetServer,
    materials: &mut Assets<StandardMaterial>,
    texture: &str,
    double_sided: bool,
    unlit: bool,
) -> Handle<StandardMaterial> {
    materials.add(StandardMaterial {
        base_color: Color::WHITE,
        base_color_texture: Some(asset_server.load(texture)),
        alpha_mode: AlphaMode::Mask(0.42),
        cull_mode: if double_sided { None } else { Some(bevy::render::render_resource::Face::Back) },
        perceptual_roughness: 0.9,
        metallic: 0.0,
        unlit,
        ..default()
    })
}

fn load_mats(
    asset_server: &AssetServer,
    materials: &mut Assets<StandardMaterial>,
) -> Mats {
    let bark = pbr(asset_server, materials, "bark_brown_02", Affine2::IDENTITY);
    let bark_cyl = pbr(
        asset_server,
        materials,
        "bark_brown_02",
        Affine2::from_scale(Vec2::new(2.0, 3.0)),
    );
    let wall = pbr(asset_server, materials, "brown_planks_05", Affine2::IDENTITY);
    let plaster = materials.add(StandardMaterial {
        base_color: Color::WHITE,
        base_color_texture: Some(asset_server.load("textures/adventure/generated/plaster.jpg")),
        perceptual_roughness: 0.96,
        ..default()
    });
    let deck = pbr(asset_server, materials, "old_planks_02", Affine2::IDENTITY);
    let green = pbr(asset_server, materials, "green_rough_planks", Affine2::IDENTITY);
    let stone = pbr(asset_server, materials, "rock_pitted_mossy", Affine2::IDENTITY);
    let ground = materials.add(StandardMaterial {
        // Lift the olive macro map toward lush green so thin grass does not
        // expose brown terrain under the warm key light.
        base_color: Color::srgb(0.72, 0.90, 0.62),
        base_color_texture: Some(asset_server.load("textures/adventure/generated/ground_macro.jpg")),
        perceptual_roughness: 1.0,
        ..default()
    });
    let dirt = materials.add(StandardMaterial {
        base_color: Color::srgb(0.33, 0.24, 0.16),
        perceptual_roughness: 0.95,
        ..default()
    });

    let iron = solid(materials, Color::srgb(0.055, 0.05, 0.045), 0.55);
    let rope = pbr(
        asset_server,
        materials,
        "rough_linen",
        Affine2::from_scale(Vec2::new(2.6, 2.6)),
    );
    let window = glow(
        materials,
        Color::srgb(1.0, 0.68, 0.31),
        LinearRgba::new(5.0, 2.3, 0.65, 1.0),
        0.28,
    );
    let lantern = glow(
        materials,
        Color::srgb(1.0, 0.63, 0.27),
        LinearRgba::new(6.0, 2.8, 0.8, 1.0),
        0.5,
    );
    let flame = materials.add(StandardMaterial {
        base_color: Color::srgb(1.0, 0.46, 0.09),
        unlit: true,
        cull_mode: None,
        ..default()
    });

    let cloth = [
        Color::srgb(0.90, 0.78, 0.47),
        Color::srgb(0.69, 0.25, 0.16),
        Color::srgb(0.25, 0.46, 0.50),
        Color::srgb(0.66, 0.75, 0.38),
    ]
    .map(|color| {
        materials.add(StandardMaterial {
            base_color: color,
            perceptual_roughness: 0.98,
            cull_mode: None,
            ..default()
        })
    });

    let leaf = std::array::from_fn(|i| {
        let handle = card_material(
            asset_server,
            materials,
            &format!("textures/adventure/foliage/leaf_cluster_{}.png", i + 1),
            true,
            false,
        );
        // The card normals all point up, so PBR lighting turns the canopies grey
        // under the low sun and blue ambient. Unlit keeps the painted leaf colour
        // readable at every angle, with a warm tint for the golden hour.
        if let Some(material) = materials.get_mut(&handle) {
            material.unlit = true;
            material.base_color = Color::srgb(0.88, 0.86, 0.64);
        }
        handle
    });
    let grass = std::array::from_fn(|i| {
        card_material(
            asset_server,
            materials,
            &format!("textures/adventure/foliage/grass_tuft_{}.png", i + 1),
            true,
            false,
        )
    });
    let flower = std::array::from_fn(|i| {
        card_material(
            asset_server,
            materials,
            &format!("textures/adventure/foliage/flower_tuft_{}.png", i + 1),
            true,
            false,
        )
    });

    let sky = materials.add(StandardMaterial {
        base_color_texture: Some(asset_server.load("sky/sky-sunset3-seamless.jpg")),
        unlit: true,
        fog_enabled: false,
        cull_mode: None,
        ..default()
    });

    Mats {
        bark,
        bark_cyl,
        wall,
        plaster,
        deck,
        green,
        stone,
        ground,
        dirt,
        iron,
        rope,
        window,
        lantern,
        flame,
        cloth,
        leaf,
        grass,
        flower,
        sky,
    }
}

// -----------------------------------------------------------------------------
// Small mesh helpers
// -----------------------------------------------------------------------------

fn box_mesh(meshes: &mut Assets<Mesh>, size: Vec3, uv_scale: f32) -> Handle<Mesh> {
    let mut mesh = Mesh::from(Cuboid::new(size.x, size.y, size.z));
    if let Some(VertexAttributeValues::Float32x2(uvs)) = mesh.attribute_mut(Mesh::ATTRIBUTE_UV_0) {
        for uv in uvs.iter_mut() {
            uv[0] *= size.x * uv_scale;
            uv[1] *= size.y * uv_scale;
        }
    }
    let mesh = mesh.with_generated_tangents().unwrap();
    meshes.add(mesh)
}

fn collide_box(
    _commands: &mut Commands,
    collisions: &mut CollisionWorld,
    min: Vec3,
    max: Vec3,
) {
    collisions.add_box(min, max);
}

fn add_box(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    material: &Handle<StandardMaterial>,
    size: Vec3,
    center: Vec3,
    rotation: Quat,
    uv_scale: f32,
) -> Entity {
    let mesh = box_mesh(meshes, size, uv_scale);
    let child = commands
        .spawn((
            Mesh3d(mesh),
            MeshMaterial3d(material.clone()),
            Transform {
                translation: center,
                rotation,
                ..default()
            },
        ))
        .id();
    commands.entity(root).add_child(child);
    child
}

fn add_unit_cyl(
    commands: &mut Commands,
    mesh: &Handle<Mesh>,
    root: Entity,
    material: &Handle<StandardMaterial>,
    center: Vec3,
    rotation: Quat,
    scale: Vec3,
    parent: Option<Entity>,
) -> Entity {
    let child = commands
        .spawn((
            Mesh3d(mesh.clone()),
            MeshMaterial3d(material.clone()),
            Transform {
                translation: center,
                rotation,
                scale,
            },
        ))
        .id();
    commands.entity(parent.unwrap_or(root)).add_child(child);
    child
}

fn add_cyl_between(
    commands: &mut Commands,
    mesh: &Handle<Mesh>,
    root: Entity,
    material: &Handle<StandardMaterial>,
    start: Vec3,
    end: Vec3,
    radius: f32,
    parent: Option<Entity>,
) -> Entity {
    let dir = end - start;
    let len = dir.length().max(0.001);
    let rotation = Quat::from_rotation_arc(Vec3::Y, dir.normalize());
    add_unit_cyl(
        commands,
        mesh,
        root,
        material,
        (start + end) * 0.5,
        rotation,
        Vec3::new(radius * 2.0, len, radius * 2.0),
        parent,
    )
}

fn add_trunk(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    material: &Handle<StandardMaterial>,
    base: Vec3,
    rings: &[(f32, f32)],
    segments: usize,
) -> Entity {
    let mut positions = Vec::new();
    let mut normals = Vec::new();
    let mut uvs = Vec::new();
    let mut indices = Vec::new();

    for &(y, r) in rings {
        for s in 0..=segments {
            let a = s as f32 / segments as f32 * TAU;
            positions.push([a.cos() * r, y, a.sin() * r]);
            normals.push([a.cos(), 0.0, a.sin()]);
            uvs.push([s as f32 / segments as f32 * 4.0, y * 0.5]);
        }
    }
    let ring_len = segments + 1;
    for ring in 0..rings.len() - 1 {
        for s in 0..segments {
            let p0 = (ring * ring_len + s) as u32;
            let p1 = p0 + 1;
            let p2 = p0 + ring_len as u32;
            let p3 = p2 + 1;
            indices.extend_from_slice(&[p0, p2, p1, p1, p2, p3]);
        }
    }

    let mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, normals)
    .with_inserted_attribute(Mesh::ATTRIBUTE_UV_0, uvs)
    .with_inserted_indices(Indices::U32(indices))
    .with_generated_tangents()
    .unwrap();

    let child = commands
        .spawn((
            Mesh3d(meshes.add(mesh)),
            MeshMaterial3d(material.clone()),
            Transform::from_translation(base),
        ))
        .id();
    commands.entity(root).add_child(child);
    child
}

// -----------------------------------------------------------------------------
// Foliage cards
// -----------------------------------------------------------------------------

#[derive(Default)]
struct Cards {
    positions: Vec<[f32; 3]>,
    normals: Vec<[f32; 3]>,
    uvs: Vec<[f32; 2]>,
    colors: Vec<[f32; 4]>,
    indices: Vec<u32>,
}

impl Cards {
    fn add(&mut self, center: Vec3, w: f32, h: f32, rotation: Quat, shade: [f32; 3]) {
        let base = self.positions.len() as u32;
        let corners = [
            Vec3::new(-w * 0.5, -h * 0.5, 0.0),
            Vec3::new(w * 0.5, -h * 0.5, 0.0),
            Vec3::new(w * 0.5, h * 0.5, 0.0),
            Vec3::new(-w * 0.5, h * 0.5, 0.0),
        ];
        for corner in corners {
            let p = center + rotation * corner;
            self.positions.push([p.x, p.y, p.z]);
            self.normals.push([0.0, 1.0, 0.0]);
            self.colors.push([shade[0], shade[1], shade[2], 1.0]);
        }
        self.uvs.extend_from_slice(&[[0.0, 1.0], [1.0, 1.0], [1.0, 0.0], [0.0, 0.0]]);
        self.indices
            .extend_from_slice(&[base, base + 1, base + 2, base, base + 2, base + 3]);
    }

    fn mesh(&self) -> Mesh {
        Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
        )
        .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, self.positions.clone())
        .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, self.normals.clone())
        .with_inserted_attribute(Mesh::ATTRIBUTE_UV_0, self.uvs.clone())
        .with_inserted_attribute(Mesh::ATTRIBUTE_COLOR, self.colors.clone())
        .with_inserted_indices(Indices::U32(self.indices.clone()))
    }

    fn is_empty(&self) -> bool {
        self.positions.is_empty()
    }
}

struct Rng(u32);

impl Rng {
    fn next(&mut self) -> f32 {
        self.0 = self.0.wrapping_mul(1664525).wrapping_add(1013904223);
        ((self.0 >> 8) & 0x00ff_ffff) as f32 / 16_777_215.0
    }

    fn range(&mut self, a: f32, b: f32) -> f32 {
        a + (b - a) * self.next()
    }
}

fn scatter_leaves(
    centers: &[(Vec3, Vec3, usize)],
    seed: u32,
    cards: &mut [Cards; 3],
) {
    let mut rng = Rng(seed);
    for &(center, radii, count) in centers {
        for _ in 0..count {
            let u = (rng.next() * 2.0 - 1.0).acos() / PI;
            let theta = rng.next() * TAU;
            let r = rng.range(0.35, 1.0).cbrt();
            let p = Vec3::new(
                center.x + theta.sin() * u.sin() * radii.x * r,
                center.y + u.cos() * radii.y * r,
                center.z + theta.cos() * u.sin() * radii.z * r,
            );
            let yaw = rng.range(0.0, TAU);
            let tilt = rng.range(-0.85, 0.85);
            let roll = rng.range(-0.6, 0.6);
            let rotation = Quat::from_euler(EulerRot::YXZ, yaw, tilt, roll);
            let size = rng.range(1.2, 2.35);
            let shade = rng.range(0.78, 1.12);
            let variant = (rng.next() * 3.0).floor() as usize % 3;
            cards[variant].add(
                p,
                size,
                size * rng.range(0.86, 1.15),
                rotation,
                [shade, shade * rng.range(0.92, 1.04), shade * 0.9],
            );
        }
    }
}

fn add_card_entity(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    cards: &[Cards; 3],
    materials: &[Handle<StandardMaterial>; 3],
    shadow_caster: bool,
) -> Vec<Entity> {
    let mut ids = Vec::new();
    for (i, cards) in cards.iter().enumerate() {
        if cards.is_empty() {
            continue;
        }
        let mut entity = commands.spawn((
            Mesh3d(meshes.add(cards.mesh())),
            MeshMaterial3d(materials[i].clone()),
        ));
        if !shadow_caster {
            entity.insert(NotShadowCaster);
        }
        let id = entity.id();
        commands.entity(root).add_child(id);
        ids.push(id);
    }
    ids
}

fn quad_mesh() -> Mesh {
    Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    )
    .with_inserted_attribute(
        Mesh::ATTRIBUTE_POSITION,
        vec![
            [-0.5, -0.5, 0.0],
            [0.5, -0.5, 0.0],
            [0.5, 0.5, 0.0],
            [-0.5, 0.5, 0.0],
        ],
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, vec![[0.0, 0.0, 1.0]; 4])
    .with_inserted_attribute(
        Mesh::ATTRIBUTE_UV_0,
        vec![[0.0, 1.0], [1.0, 1.0], [1.0, 0.0], [0.0, 0.0]],
    )
    .with_inserted_indices(Indices::U32(vec![0, 1, 2, 0, 2, 3]))
}

fn flame_mesh() -> Mesh {
    let rings: [(f32, f32); 8] = [
        (0.00, 0.16),
        (0.10, 0.30),
        (0.24, 0.38),
        (0.40, 0.34),
        (0.56, 0.24),
        (0.72, 0.14),
        (0.88, 0.055),
        (1.00, 0.00),
    ];
    let segments = 12usize;
    let mut positions = Vec::with_capacity(rings.len() * segments);
    for (y, radius) in rings {
        for s in 0..segments {
            let a = s as f32 / segments as f32 * TAU;
            positions.push([
                a.cos() * radius + 0.055 * y * y,
                y,
                a.sin() * radius * 0.92,
            ]);
        }
    }
    let mut indices = Vec::new();
    for r in 0..rings.len() - 1 {
        for s in 0..segments {
            let s2 = (s + 1) % segments;
            let a = (r * segments + s) as u32;
            let b = (r * segments + s2) as u32;
            let c = ((r + 1) * segments + s) as u32;
            let d = ((r + 1) * segments + s2) as u32;
            indices.extend_from_slice(&[a, c, b, b, c, d]);
        }
    }
    Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, vec![[0.0, 1.0, 0.0]; rings.len() * segments])
    .with_inserted_indices(Indices::U32(indices))
}

fn spawn_chimney_smoke(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    asset_server: &AssetServer,
    root: Entity,
    base: Vec3,
) {
    let quad = meshes.add(quad_mesh());
    let texture = asset_server.load("textures/adventure/generated/smoke_puff.png");
    let mut rng = Rng(0x51A0);
    for i in 0..16 {
        let material = materials.add(StandardMaterial {
            base_color: Color::srgba(1.0, 0.93, 0.84, 0.0),
            base_color_texture: Some(texture.clone()),
            unlit: true,
            alpha_mode: AlphaMode::Blend,
            cull_mode: None,
            fog_enabled: true,
            ..default()
        });
        let puff = commands
            .spawn((
                Mesh3d(quad.clone()),
                MeshMaterial3d(material),
                Transform::from_translation(base),
                Visibility::Visible,
                SmokePuff {
                    base,
                    phase: i as f32 / 16.0 + rng.range(-0.02, 0.02),
                    speed: rng.range(0.055, 0.095),
                    drift: rng.range(-0.6, 0.9),
                },
                NotShadowCaster,
            ))
            .id();
        commands.entity(root).add_child(puff);
    }
}

fn spawn_fireflies(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
) {
    let mesh = meshes.add(Sphere::new(0.036).mesh().uv(8, 6));
    let material = materials.add(StandardMaterial {
        base_color: Color::BLACK,
        emissive: LinearRgba::new(2.4, 2.0, 0.55, 1.0),
        perceptual_roughness: 1.0,
        ..default()
    });
    let mut rng = Rng(0xF1EF);
    let add = |commands: &mut Commands, rng: &mut Rng, x: f32, z: f32, y: f32| {
        let scale = rng.range(0.55, 1.15);
        let id = commands
            .spawn((
                Mesh3d(mesh.clone()),
                MeshMaterial3d(material.clone()),
                Transform::from_xyz(x, y, z).with_scale(Vec3::splat(scale)),
                Visibility::Visible,
                NotShadowCaster,
                Firefly {
                    base: Vec3::new(x, y, z),
                    phase: rng.range(0.0, TAU),
                    amp: rng.range(0.22, 0.9),
                    speed: rng.range(0.25, 0.65),
                    scale,
                },
            ))
            .id();
        commands.entity(root).add_child(id);
    };
    // Around the pond.
    for _ in 0..12 {
        let x = POND_X + rng.range(-3.3, 3.3);
        let z = POND_Z + rng.range(-2.5, 2.5);
        let y = terrain_height(x, z) + rng.range(0.45, 1.9);
        add(commands, &mut rng, x, z, y);
    }
    // Above the wildflower meadow.
    for _ in 0..12 {
        let x = rng.range(12.0, 20.0);
        let z = rng.range(9.0, 16.0);
        let y = terrain_height(x, z) + rng.range(0.35, 1.6);
        add(commands, &mut rng, x, z, y);
    }
    // Under the big tree and along the path.
    for _ in 0..10 {
        let x = rng.range(-11.0, 3.0);
        let z = rng.range(-13.0, 2.0);
        let y = terrain_height(x, z) + rng.range(0.4, 2.6);
        add(commands, &mut rng, x, z, y);
    }
}

fn spawn_embers(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
) {
    let mesh = meshes.add(Sphere::new(0.035).mesh().uv(8, 6));
    let material = materials.add(StandardMaterial {
        base_color: Color::BLACK,
        emissive: LinearRgba::new(6.0, 1.7, 0.25, 1.0),
        perceptual_roughness: 1.0,
        ..default()
    });
    let mut rng = Rng(0xE8BE);
    let base_y = terrain_height(FIRE_X, FIRE_Z) + 0.35;
    for i in 0..22 {
        let a = i as f32 / 22.0 * TAU + rng.range(-0.2, 0.2);
        let r = rng.range(0.15, 0.75);
        let id = commands
            .spawn((
                Mesh3d(mesh.clone()),
                MeshMaterial3d(material.clone()),
                Transform::from_xyz(FIRE_X + a.cos() * r, base_y, FIRE_Z + a.sin() * r),
                Visibility::Visible,
                NotShadowCaster,
                Ember {
                    base: Vec3::new(FIRE_X + a.cos() * r, base_y, FIRE_Z + a.sin() * r),
                    phase: rng.range(0.0, 1.0),
                    speed: rng.range(0.16, 0.34),
                    drift: rng.range(0.25, 0.85),
                },
            ))
            .id();
        commands.entity(root).add_child(id);
    }
}

fn leaf_mesh() -> Mesh {
    let positions = vec![
        [0.0, 0.0, 0.16],
        [0.072, 0.012, 0.02],
        [0.0, 0.0, -0.16],
        [-0.072, 0.012, 0.02],
        [0.0, 0.04, 0.0],
    ];
    let indices = vec![0, 1, 4, 1, 2, 4, 2, 3, 4, 3, 0, 4];
    Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, vec![[0.0, 1.0, 0.0]; 5])
    .with_inserted_indices(Indices::U32(indices))
}

fn spawn_falling_leaves(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
) {
    let mesh = meshes.add(leaf_mesh());
    let autumn: Vec<_> = [
        Color::srgb(0.76, 0.55, 0.18),
        Color::srgb(0.68, 0.32, 0.12),
        Color::srgb(0.55, 0.16, 0.10),
        Color::srgb(0.42, 0.50, 0.18),
    ]
    .into_iter()
    .map(|color| solid(materials, color, 0.88))
    .collect();
    let mut rng = Rng(0x1EAF);
    let centres = [
        (TREE_X, TREE_Z, 11.0, 7.5, 6.5),
        (LOOK_TREE.x, LOOK_TREE.y, 11.5, 4.8, 4.6),
        (-38.0, -35.0, 11.0, 5.5, 5.5),
        (25.0, 24.0, 9.0, 4.0, 4.0),
    ];
    for i in 0..40 {
        let (cx, cz, cy, wx, wz) = centres[i % centres.len()];
        let x = cx + rng.range(-wx, wx);
        let z = cz + rng.range(-wz, wz);
        let ground = terrain_height(x, z);
        let origin_y = ground + cy + rng.range(-1.2, 1.6);
        let fall = origin_y - ground - 0.05;
        let material = autumn[i % autumn.len()].clone();
        let scale = rng.range(0.5, 0.95);
        let id = commands
            .spawn((
                Mesh3d(mesh.clone()),
                MeshMaterial3d(material),
                Transform::from_xyz(x, origin_y, z).with_scale(Vec3::splat(scale)),
                Visibility::Visible,
                NotShadowCaster,
                FallingLeaf {
                    origin: Vec3::new(x, origin_y, z),
                    phase: rng.range(0.0, 1.0),
                    speed: rng.range(0.045, 0.10),
                    fall,
                    drift: rng.range(0.8, 2.4),
                    spin: rng.range(0.6, 2.2),
                    scale,
                },
            ))
            .id();
        commands.entity(root).add_child(id);
    }
}

fn dragonfly_mesh() -> Mesh {
    let positions = vec![
        // long fore wings
        [-0.015, 0.0, -0.02], [-0.46, 0.0, 0.11], [-0.045, 0.0, 0.14],
        [-0.015, 0.0, -0.07], [-0.37, 0.0, -0.21], [-0.035, 0.0, -0.13],
        [0.015, 0.0, -0.02], [0.045, 0.0, 0.14], [0.46, 0.0, 0.11],
        [0.015, 0.0, -0.07], [0.035, 0.0, -0.13], [0.37, 0.0, -0.21],
        // body
        [-0.025, 0.0, -0.42], [0.025, 0.0, -0.42], [0.022, 0.0, 0.12],
        [-0.025, 0.0, -0.42], [0.022, 0.0, 0.12], [-0.022, 0.0, 0.12],
    ];
    Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, vec![[0.0, 1.0, 0.0]; 18])
    .with_inserted_indices(Indices::U32((0..18).collect()))
}

fn add_dragonflies(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
) {
    let mesh = meshes.add(dragonfly_mesh());
    let colors = [
        Color::srgb(0.18, 0.63, 0.64),
        Color::srgb(0.78, 0.58, 0.20),
        Color::srgb(0.22, 0.48, 0.74),
    ];
    let mats: Vec<_> = colors
        .into_iter()
        .map(|color| {
            materials.add(StandardMaterial {
                base_color: color,
                unlit: true,
                cull_mode: None,
                ..default()
            })
        })
        .collect();
    let specs = [
        (POND_X - 0.4, POND_Z, 1.55, 1.8, 0.85, 0.0),
        (POND_X + 0.8, POND_Z, 1.85, 1.6, 0.70, 1.9),
        (POND_X, POND_Z + 0.4, 1.35, 2.1, 0.95, 3.4),
        (POND_X - 1.2, POND_Z - 0.2, 1.65, 1.4, 0.78, 5.0),
        (15.2, 13.0, 1.25, 2.0, 0.65, 2.6),
    ];
    for (i, (cx, cz, radius, height, speed, phase)) in specs.into_iter().enumerate() {
        let gy = terrain_height(cx, cz);
        let id = commands
            .spawn((
                Mesh3d(mesh.clone()),
                MeshMaterial3d(mats[i % mats.len()].clone()),
                Transform::from_xyz(cx + radius, gy + height, cz),
                Visibility::Visible,
                NotShadowCaster,
                Dragonfly {
                    center: Vec3::new(cx, gy, cz),
                    phase,
                    speed,
                    radius,
                    height,
                },
            ))
            .id();
        commands.entity(root).add_child(id);
    }
}

fn spawn_motes(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
) {
    let mesh = meshes.add(Sphere::new(0.030).mesh().uv(8, 6));
    let material = materials.add(StandardMaterial {
        base_color: Color::BLACK,
        emissive: LinearRgba::new(1.35, 0.80, 0.22, 1.0),
        perceptual_roughness: 1.0,
        ..default()
    });
    let mut rng = Rng(0x30FE);
    let add_mote = |commands: &mut Commands, rng: &mut Rng, x: f32, y: f32, z: f32| {
        let scale = rng.range(0.55, 1.05);
        let phase = rng.range(0.0, TAU);
        let amp = rng.range(0.16, 0.55);
        let speed = rng.range(0.25, 0.7);
        let id = commands
            .spawn((
                Mesh3d(mesh.clone()),
                MeshMaterial3d(material.clone()),
                Transform::from_xyz(x, y, z).with_scale(Vec3::splat(scale)),
                Visibility::Visible,
                NotShadowCaster,
                Mote {
                    base: Vec3::new(x, y, z),
                    phase,
                    amp,
                    speed,
                },
            ))
            .id();
        commands.entity(root).add_child(id);
    };
    // Lower meadow and path: catches the sun just above the grass.
    for _ in 0..22 {
        let x = rng.range(-10.0, 9.0);
        let z = rng.range(-12.0, 16.0);
        let y = terrain_height(x, z) + rng.range(0.40, 2.30);
        add_mote(commands, &mut rng, x, y, z);
    }
    // Around the treehouse / canopy edge.
    for _ in 0..10 {
        let x = rng.range(-11.0, 4.0);
        let z = rng.range(-16.0, -3.0);
        let y = terrain_height(x, z) + rng.range(2.4, 4.8);
        add_mote(commands, &mut rng, x, y, z);
    }
    // A warm cluster near the firepit.
    for _ in 0..6 {
        let x = FIRE_X + rng.range(-3.0, 3.0);
        let z = FIRE_Z + rng.range(-3.0, 3.0);
        let y = terrain_height(x, z) + rng.range(0.5, 2.1);
        add_mote(commands, &mut rng, x, y, z);
    }
}

// -----------------------------------------------------------------------------
// World construction
// -----------------------------------------------------------------------------

pub fn build_world(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    asset_server: &AssetServer,
) -> CollisionWorld {
    let mats = load_mats(asset_server, materials);
    let mut collisions = CollisionWorld::default();
    let root = commands.spawn((Transform::default(), Visibility::Visible)).id();

    let unit_cylinder = meshes.add(Cylinder::new(0.5, 1.0));
    let unit_sphere = meshes.add(Sphere::new(0.5).mesh().uv(20, 12));
    let unit_cube = meshes.add(Cuboid::new(1.0, 1.0, 1.0));

    let tree_ground = terrain_height(TREE_X, TREE_Z);
    let deck = deck_y();
    let ctop = cabin_top();
    let eave_y = ctop - 0.16;
    let stair_bottom = stair_bottom_y();

    // Sky.
    commands.spawn((
        Mesh3d(meshes.add(Sphere::new(360.0).mesh().uv(64, 32))),
        MeshMaterial3d(mats.sky.clone()),
        Transform::from_rotation(Quat::from_rotation_y(0.8) * Quat::from_rotation_x(PI)),
        SkyDome,
        NotShadowCaster,
    ));

    // Terrain. The trail and clearings are baked into the 4K macro map.
    commands.spawn((
        Mesh3d(meshes.add(terrain_mesh())),
        MeshMaterial3d(mats.ground.clone()),
        NotShadowCaster,
    ));

    // Sun and cool bounce.
    commands.spawn((
        DirectionalLight {
            illuminance: 24_500.0,
            color: Color::srgb(1.0, 0.73, 0.47),
            shadows_enabled: true,
            shadow_depth_bias: 0.045,
            shadow_normal_bias: 1.8,
            ..default()
        },
        Transform::from_xyz(-58.0, 29.0, 38.0).looking_at(Vec3::new(0.0, 4.0, -5.0), Vec3::Y),
        CascadeShadowConfigBuilder {
            first_cascade_far_bound: 24.0,
            maximum_distance: 145.0,
            ..default()
        }
        .build(),
    ));
    commands.spawn((
        DirectionalLight {
            illuminance: 4_800.0,
            color: Color::srgb(0.58, 0.70, 0.95),
            shadows_enabled: false,
            ..default()
        },
        Transform::from_xyz(46.0, 24.0, -55.0).looking_at(Vec3::new(0.0, 4.0, -5.0), Vec3::Y),
    ));

    // ---------------- main tree ----------------
    let main_canopy_centers = [
        (Vec3::new(TREE_X + 0.5, tree_ground + 13.2, TREE_Z - 0.4), Vec3::new(7.2, 4.2, 6.8), 330),
        (Vec3::new(TREE_X - 5.0, tree_ground + 11.7, TREE_Z - 1.5), Vec3::new(4.4, 3.3, 4.8), 150),
        (Vec3::new(TREE_X + 5.0, tree_ground + 11.6, TREE_Z + 1.3), Vec3::new(4.6, 3.2, 4.6), 150),
        (Vec3::new(TREE_X + 0.5, tree_ground + 16.0, TREE_Z - 1.5), Vec3::new(5.0, 2.8, 4.8), 120),
        (Vec3::new(TREE_X + 4.6, tree_ground + 10.4, TREE_Z - 2.4), Vec3::new(4.0, 2.5, 3.7), 90),
        (Vec3::new(TREE_X - 4.0, tree_ground + 10.2, TREE_Z - 1.2), Vec3::new(3.8, 2.5, 3.8), 80),
    ];
    let mut leaves = [Cards::default(), Cards::default(), Cards::default()];
    scatter_leaves(&main_canopy_centers, 101, &mut leaves);

    // Blender-built gnarled tree: buttress roots, crooked trunk and limbs.
    commands.spawn((
        SceneRoot(asset_server.load("models/gnarled_tree.glb#Scene0")),
        Transform::from_xyz(TREE_X, tree_ground, TREE_Z),
    ));
    collisions.add_circle(TREE_X, TREE_Z, 2.8, tree_ground - 1.0, tree_ground + 18.0);

    // ---------------- treehouse deck ----------------
    let deck_center = Vec3::new((DECK_X0 + DECK_X1) * 0.5, deck - 0.12, (DECK_Z0 + DECK_Z1) * 0.5);
    let mut x = DECK_X0 + 0.12;
    while x < DECK_X1 {
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(0.232, DECK_THICK, DECK_Z1 - DECK_Z0),
            Vec3::new(x, deck - DECK_THICK * 0.5, (DECK_Z0 + DECK_Z1) * 0.5),
            Quat::IDENTITY,
            0.7,
        );
        x += 0.25;
    }
    for z in [DECK_Z0 + 0.12, DECK_Z1 - 0.12] {
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(DECK_X1 - DECK_X0, 0.22, 0.24),
            Vec3::new((DECK_X0 + DECK_X1) * 0.5, deck - 0.35, z),
            Quat::IDENTITY,
            0.7,
        );
    }
    for x in [DECK_X0 + 0.16, TREE_X + 1.7, TREE_X + 4.8, DECK_X1 - 0.16] {
        for z in [DECK_Z0 + 0.2, DECK_Z1 - 0.2] {
            let gy = terrain_height(x, z);
            add_unit_cyl(
                commands,
                &unit_cylinder,
                root,
                &mats.bark_cyl,
                Vec3::new(x, (gy + deck - 0.35) * 0.5, z),
                Quat::IDENTITY,
                Vec3::new(0.46, deck - 0.35 - gy, 0.46),
                None,
            );
            collisions.add_circle(x, z, 0.25, gy - 0.2, deck - 0.3);
        }
    }

    // ---------------- cabin ----------------
    let board = 0.235;
    let n = ((ctop - deck) / board).ceil() as i32;
    // front wall: boards along X, split around the doorway
    let front_z = CABIN_Z1 - WALL_T * 0.5;
    let back_z = CABIN_Z0 + WALL_T * 0.5;
    let door_left = DOOR_X - DOOR_W * 0.5 - 0.02;
    let door_right = DOOR_X + DOOR_W * 0.5 + 0.02;
    for i in 0..n {
        let y0 = deck + i as f32 * board;
        let h = if i == n - 1 {
            (ctop - deck) - i as f32 * board - 0.005
        } else {
            board - 0.006
        };
        let yc = y0 + h * 0.5;
        if y0 < deck + DOOR_H - 0.02 {
            let left_w = door_left - CABIN_X0;
            if left_w > 0.08 {
                add_box(
                    commands,
                    meshes,
                    root,
                    &mats.wall,
                    Vec3::new(left_w, h, WALL_T),
                    Vec3::new((CABIN_X0 + door_left) * 0.5, yc, front_z),
                    Quat::IDENTITY,
                    0.55,
                );
            }
            let right_w = CABIN_X1 - door_right;
            if right_w > 0.08 {
                add_box(
                    commands,
                    meshes,
                    root,
                    &mats.wall,
                    Vec3::new(right_w, h, WALL_T),
                    Vec3::new((door_right + CABIN_X1) * 0.5, yc, front_z),
                    Quat::IDENTITY,
                    0.55,
                );
            }
        } else {
            add_box(
                commands,
                meshes,
                root,
                &mats.wall,
                Vec3::new(CABIN_X1 - CABIN_X0, h, WALL_T),
                Vec3::new((CABIN_X0 + CABIN_X1) * 0.5, yc, front_z),
                Quat::IDENTITY,
                0.55,
            );
        }
    }
    // back wall: full boards
    for i in 0..n {
        let h = if i == n - 1 {
            (ctop - deck) - i as f32 * board - 0.005
        } else {
            board - 0.006
        };
        add_box(
            commands,
            meshes,
            root,
            &mats.wall,
            Vec3::new(CABIN_X1 - CABIN_X0, h, WALL_T),
            Vec3::new((CABIN_X0 + CABIN_X1) * 0.5, deck + i as f32 * board + h * 0.5, back_z),
            Quat::IDENTITY,
            0.55,
        );
    }
    for z in [front_z, back_z] {
        for x in [CABIN_X0 + 0.13, CABIN_X1 - 0.13] {
            add_box(
                commands,
                meshes,
                root,
                &mats.deck,
                Vec3::new(0.26, CABIN_H + 0.25, 0.28),
                Vec3::new(x, deck + CABIN_H * 0.5, z),
                Quat::IDENTITY,
                0.5,
            );
        }
    }
    // side walls, boards along Z
    for (x, _inside) in [(CABIN_X0 + WALL_T * 0.5, -1.0), (CABIN_X1 - WALL_T * 0.5, 1.0)] {
        for i in 0..n {
            let h = if i == n - 1 { (ctop - deck) - i as f32 * board - 0.005 } else { board - 0.006 };
            add_box(
                commands,
                meshes,
                root,
                &mats.wall,
                Vec3::new(WALL_T, h, CABIN_Z1 - CABIN_Z0),
                Vec3::new(x, deck + i as f32 * board + h * 0.5, (CABIN_Z0 + CABIN_Z1) * 0.5),
                Quat::IDENTITY,
                0.55,
            );
        }
        for z in [CABIN_Z0 + 0.13, CABIN_Z1 - 0.13] {
            add_box(
                commands,
                meshes,
                root,
                &mats.deck,
                Vec3::new(0.28, CABIN_H + 0.25, 0.26),
                Vec3::new(x, deck + CABIN_H * 0.5, z),
                Quat::IDENTITY,
                0.5,
            );
        }
    }
    for x in [CABIN_X0, CABIN_X1] {
        for z in [CABIN_Z0, CABIN_Z1] {
            add_box(
                commands,
                meshes,
                root,
                &mats.deck,
                Vec3::new(0.31, CABIN_H + 0.3, 0.31),
                Vec3::new(x, deck + CABIN_H * 0.5, z),
                Quat::IDENTITY,
                0.5,
            );
        }
    }
    // top plate
    for z in [CABIN_Z0 + 0.1, CABIN_Z1 - 0.1] {
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(CABIN_X1 - CABIN_X0 + 0.35, 0.24, 0.3),
            Vec3::new((CABIN_X0 + CABIN_X1) * 0.5, ctop - 0.05, z),
            Quat::IDENTITY,
            0.5,
        );
    }
    // Exterior cream plaster skin over the board walls, with dark timber framing.
    let plaster_t = 0.045;
    let skin_front_z = CABIN_Z1 + 0.025;
    let skin_back_z = CABIN_Z0 - 0.025;
    let wall_h = ctop - deck;
    let wall_mid_y = (deck + ctop) * 0.5;
    let above_door_y0 = deck + DOOR_H + 0.21;
    add_box(
        commands, meshes, root, &mats.plaster,
        Vec3::new(door_left - CABIN_X0, wall_h, plaster_t),
        Vec3::new((CABIN_X0 + door_left) * 0.5, wall_mid_y, skin_front_z),
        Quat::IDENTITY, 0.42,
    );
    add_box(
        commands, meshes, root, &mats.plaster,
        Vec3::new(CABIN_X1 - door_right, wall_h, plaster_t),
        Vec3::new((door_right + CABIN_X1) * 0.5, wall_mid_y, skin_front_z),
        Quat::IDENTITY, 0.42,
    );
    add_box(
        commands, meshes, root, &mats.plaster,
        Vec3::new(door_right - door_left, ctop - above_door_y0, plaster_t),
        Vec3::new((door_left + door_right) * 0.5, (above_door_y0 + ctop) * 0.5, skin_front_z),
        Quat::IDENTITY, 0.42,
    );
    add_box(
        commands, meshes, root, &mats.plaster,
        Vec3::new(CABIN_X1 - CABIN_X0, wall_h, plaster_t),
        Vec3::new((CABIN_X0 + CABIN_X1) * 0.5, wall_mid_y, skin_back_z),
        Quat::IDENTITY, 0.42,
    );
    for (x, skin_x) in [(CABIN_X0 + WALL_T * 0.5, CABIN_X0 - 0.025), (CABIN_X1 - WALL_T * 0.5, CABIN_X1 + 0.025)] {
        let _ = x;
        add_box(
            commands, meshes, root, &mats.plaster,
            Vec3::new(plaster_t, wall_h, CABIN_Z1 - CABIN_Z0),
            Vec3::new(skin_x, wall_mid_y, (CABIN_Z0 + CABIN_Z1) * 0.5),
            Quat::IDENTITY, 0.42,
        );
    }

    // Timber rails and braces over the plaster.
    let rail_y = deck + 0.96;
    let front_beam_z = CABIN_Z1 + 0.065;
    add_box(
        commands, meshes, root, &mats.deck,
        Vec3::new(door_left - CABIN_X0 - 0.12, 0.09, 0.07),
        Vec3::new((CABIN_X0 + door_left) * 0.5, rail_y, front_beam_z),
        Quat::IDENTITY, 0.6,
    );
    add_box(
        commands, meshes, root, &mats.deck,
        Vec3::new(CABIN_X1 - door_right - 0.12, 0.09, 0.07),
        Vec3::new((door_right + CABIN_X1) * 0.5, rail_y, front_beam_z),
        Quat::IDENTITY, 0.6,
    );

    add_diagonal_beam(
        commands, meshes, root, &mats.deck,
        Vec3::new(door_right + 0.18, deck + 0.22, front_beam_z),
        Vec3::new(CABIN_X1 - 0.16, deck + 0.96, front_beam_z),
        0.085,
    );
    add_box(
        commands, meshes, root, &mats.deck,
        Vec3::new(CABIN_X1 - CABIN_X0 - 0.12, 0.09, 0.07),
        Vec3::new((CABIN_X0 + CABIN_X1) * 0.5, rail_y, CABIN_Z0 - 0.065),
        Quat::IDENTITY, 0.6,
    );
    for (x, beam_x) in [(CABIN_X0, CABIN_X0 - 0.065), (CABIN_X1, CABIN_X1 + 0.065)] {
        let _ = x;
        add_box(
            commands, meshes, root, &mats.deck,
            Vec3::new(0.07, 0.09, CABIN_Z1 - CABIN_Z0 - 0.12),
            Vec3::new(beam_x, rail_y, (CABIN_Z0 + CABIN_Z1) * 0.5),
            Quat::IDENTITY, 0.6,
        );
        add_box(
            commands, meshes, root, &mats.deck,
            Vec3::new(0.07, wall_h - 0.12, 0.09),
            Vec3::new(beam_x, ctop - 0.08, (CABIN_Z0 + CABIN_Z1) * 0.5),
            Quat::IDENTITY, 0.6,
        );
    }

    // Round attic window above the door.
    add_round_window_z(
        commands,
        meshes,
        root,
        &mats,
        &unit_cylinder,
        Vec3::new((CABIN_X0 + CABIN_X1) * 0.5, deck + 2.52, CABIN_Z1),
        0.25,
        1.0,
    );
    // Curved-looking diagonal eave struts at the front corners.
    for x in [CABIN_X0 + 0.55, CABIN_X1 - 0.55] {
        add_cyl_between(
            commands,
            &unit_cylinder,
            root,
            &mats.deck,
            Vec3::new(x, ctop - 0.18, CABIN_Z1 + 0.10),
            Vec3::new(x, ctop - 0.55, CABIN_Z1 + 0.88),
            0.055,
            None,
        );
    }

    // Wall colliders, with a real doorway opening on the front.
    collisions.add_box(
        Vec3::new(CABIN_X0, deck - 0.1, CABIN_Z0),
        Vec3::new(CABIN_X1, ctop, CABIN_Z0 + 0.2),
    );
    collisions.add_box(
        Vec3::new(CABIN_X0, deck - 0.1, CABIN_Z0),
        Vec3::new(CABIN_X0 + 0.2, ctop, CABIN_Z1),
    );
    collisions.add_box(
        Vec3::new(CABIN_X1 - 0.2, deck - 0.1, CABIN_Z0),
        Vec3::new(CABIN_X1, ctop, CABIN_Z1),
    );
    collisions.add_box(
        Vec3::new(CABIN_X0, deck - 0.1, CABIN_Z1 - 0.2),
        Vec3::new(door_left, ctop, CABIN_Z1),
    );
    collisions.add_box(
        Vec3::new(door_right, deck - 0.1, CABIN_Z1 - 0.2),
        Vec3::new(CABIN_X1, ctop, CABIN_Z1),
    );

    // Door frame. The leaf itself is open, hinged inside on the left jamb.
    let door_z = CABIN_Z1 + 0.07;
    for (sx, ox) in [
        (0.14, DOOR_X - DOOR_W * 0.5 - 0.07),
        (0.14, DOOR_X + DOOR_W * 0.5 + 0.07),
    ] {
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(sx, DOOR_H + 0.24, 0.16),
            Vec3::new(ox, deck + DOOR_H * 0.5, door_z),
            Quat::IDENTITY,
            0.6,
        );
    }
    add_box(
        commands,
        meshes,
        root,
        &mats.deck,
        Vec3::new(DOOR_W + 0.32, 0.16, 0.18),
        Vec3::new(DOOR_X, deck + DOOR_H + 0.11, door_z),
        Quat::IDENTITY,
        0.6,
    );
    let hinge_x = door_left + 0.05;
    let hinge_z = CABIN_Z1 - 0.12;
    for i in 0..4 {
        let leaf_z = hinge_z - 0.125 - i as f32 * 0.25;
        add_box(
            commands,
            meshes,
            root,
            &mats.green,
            Vec3::new(0.08, DOOR_H, 0.235),
            Vec3::new(hinge_x, deck + DOOR_H * 0.5, leaf_z),
            Quat::IDENTITY,
            0.6,
        );
    }
    for y in [0.45, 1.55] {
        add_box(
            commands,
            meshes,
            root,
            &mats.iron,
            Vec3::new(0.05, 0.09, 0.4),
            Vec3::new(hinge_x + 0.055, deck + y, hinge_z - 0.22),
            Quat::IDENTITY,
            0.7,
        );
    }
    add_unit_cyl(
        commands,
        &unit_sphere,
        root,
        &mats.iron,
        Vec3::new(hinge_x + 0.095, deck + 1.02, hinge_z - 0.93),
        Quat::IDENTITY,
        Vec3::new(0.14, 0.14, 0.14),
        None,
    );

    // windows
    add_window_z(
        commands, meshes, root, &mats, Vec3::new(CABIN_X1 - 0.95, deck + 1.72, CABIN_Z1), 0.9, 1.05, 1.0,
    );
    add_window_z(
        commands, meshes, root, &mats, Vec3::new(CABIN_X0 + 1.3, deck + 1.72, CABIN_Z0), 0.9, 1.0, -1.0,
    );
    add_window_x(
        commands, meshes, root, &mats, Vec3::new(CABIN_X0, deck + 1.72, CABIN_Z1 - 1.4), 0.95, 1.05, -1.0,
    );
    add_window_x(
        commands, meshes, root, &mats, Vec3::new(CABIN_X1, deck + 1.72, CABIN_Z0 + 1.35), 0.95, 1.05, 1.0,
    );
    // Flower boxes under the exterior windows.
    add_planter(
        commands, meshes, root, &mats,
        Vec3::new(CABIN_X1 - 0.95, deck + 1.10, CABIN_Z1 + 0.17),
        0.96, true,
    );
    add_planter(
        commands, meshes, root, &mats,
        Vec3::new(CABIN_X0 - 0.17, deck + 1.10, CABIN_Z1 - 1.4),
        0.96, false,
    );
    add_planter(
        commands, meshes, root, &mats,
        Vec3::new(CABIN_X1 + 0.17, deck + 1.10, CABIN_Z0 + 1.35),
        0.96, false,
    );

    // Inward faces of the same windows, so the room reads as glazed from inside.
    add_window_z(
        commands, meshes, root, &mats, Vec3::new(CABIN_X1 - 0.95, deck + 1.72, CABIN_Z1 - 0.1), 0.9, 1.05, -1.0,
    );
    add_window_z(
        commands, meshes, root, &mats, Vec3::new(CABIN_X0 + 1.3, deck + 1.72, CABIN_Z0 + 0.1), 0.9, 1.0, 1.0,
    );
    add_window_x(
        commands, meshes, root, &mats, Vec3::new(CABIN_X0 + 0.1, deck + 1.72, CABIN_Z1 - 1.4), 0.95, 1.05, 1.0,
    );
    add_window_x(
        commands, meshes, root, &mats, Vec3::new(CABIN_X1 - 0.1, deck + 1.72, CABIN_Z0 + 1.35), 0.95, 1.05, -1.0,
    );

    // Integrated Baku double-gable roof: two front-facing plaster-and-timber gables.
    let cx = (CABIN_X0 + CABIN_X1) * 0.5;
    let cz = (CABIN_Z0 + CABIN_Z1) * 0.5;
    commands.spawn((
        SceneRoot(asset_server.load("models/treehouse_roof.glb#Scene0")),
        Transform::from_xyz(cx, ctop, cz),
    ));
    // Flat timber ceiling under the new roof; the roof itself is now exterior-only.
    add_box(
        commands,
        meshes,
        root,
        &mats.deck,
        Vec3::new(CABIN_X1 - CABIN_X0 - 0.10, 0.10, CABIN_Z1 - CABIN_Z0 - 0.10),
        Vec3::new(cx, ctop - 0.06, cz),
        Quat::IDENTITY,
        0.5,
    );
    // Projecting bay window on the left front wall. Its base sits above the deck
    // and it is supported by the wall; the interior front wall stays unchanged.
    // Mounted above head height so the front-left deck route to the bridge
    // remains walkable under it; the collider only engages when jumping.
    let bay_x = CABIN_X0 + 0.90;
    commands.spawn((
        SceneRoot(asset_server.load("models/treehouse_bay.glb#Scene0")),
        Transform {
            translation: Vec3::new(bay_x, deck + 1.85, CABIN_Z1),
            scale: Vec3::splat(0.75),
            ..default()
        },
    ));
    collisions.add_box(
        Vec3::new(bay_x - 0.58, deck + 1.78, CABIN_Z1 - 0.08),
        Vec3::new(bay_x + 0.58, deck + 2.92, CABIN_Z1 + 0.62),
    );
    let bay_light = commands
        .spawn((
            PointLight {
                color: Color::srgb(1.0, 0.58, 0.26),
                intensity: 18_000.0,
                range: 6.5,
                shadows_enabled: false,
                ..default()
            },
            Transform::from_xyz(bay_x, deck + 2.22, CABIN_Z1 + 0.65),
        ))
        .id();
    commands.entity(root).add_child(bay_light);
    // chimney
    let chimney_x = cx + 1.35;
    let chimney_z = cz - 1.2;
    for i in 0..7 {
        add_box(
            commands,
            meshes,
            root,
            &mats.stone,
            Vec3::new(0.62 - (i % 2) as f32 * 0.04, 0.34, 0.58),
            Vec3::new(chimney_x, eave_y + 0.25 + i as f32 * 0.31, chimney_z),
            Quat::IDENTITY,
            0.65,
        );
    }
    add_box(
        commands,
        meshes,
        root,
        &mats.stone,
        Vec3::new(0.85, 0.16, 0.8),
        Vec3::new(chimney_x, eave_y + 2.4, chimney_z),
        Quat::IDENTITY,
        0.65,
    );
    add_unit_cyl(
        commands,
        &unit_cylinder,
        root,
        &mats.iron,
        Vec3::new(chimney_x, eave_y + 2.72, chimney_z),
        Quat::IDENTITY,
        Vec3::new(0.34, 0.5, 0.34),
        None,
    );

    spawn_chimney_smoke(
        commands,
        meshes,
        materials,
        asset_server,
        root,
        Vec3::new(chimney_x, eave_y + 2.95, chimney_z),
    );

    // ---------------- enterable room ----------------
    let room_x = cx;
    let room_z = cz;

    // woven rug
    add_box(
        commands,
        meshes,
        root,
        &mats.cloth[1],
        Vec3::new(2.0, 0.02, 1.45),
        Vec3::new(room_x, deck + 0.018, room_z - 0.15),
        Quat::IDENTITY,
        1.0,
    );

    // bed against the right wall
    let bed_x = room_x + 1.05;
    let bed_z = room_z - 0.65;
    add_box(
        commands, meshes, root, &mats.deck,
        Vec3::new(1.18, 0.28, 2.1),
        Vec3::new(bed_x, deck + 0.15, bed_z),
        Quat::IDENTITY, 0.6,
    );
    add_box(
        commands, meshes, root, &mats.cloth[0],
        Vec3::new(1.08, 0.17, 1.95),
        Vec3::new(bed_x, deck + 0.37, bed_z),
        Quat::IDENTITY, 1.0,
    );
    add_box(
        commands, meshes, root, &mats.cloth[2],
        Vec3::new(1.08, 0.055, 1.15),
        Vec3::new(bed_x, deck + 0.49, bed_z + 0.34),
        Quat::IDENTITY, 1.0,
    );
    add_box(
        commands, meshes, root, &mats.cloth[0],
        Vec3::new(0.7, 0.13, 0.42),
        Vec3::new(bed_x, deck + 0.51, bed_z - 0.76),
        Quat::IDENTITY, 1.0,
    );
    collide_box(
        commands,
        &mut collisions,
        Vec3::new(bed_x - 0.62, deck, bed_z - 1.08),
        Vec3::new(bed_x + 0.62, deck + 0.62, bed_z + 1.08),
    );

    // desk against the back wall
    let desk_x = room_x - 0.65;
    let desk_z = CABIN_Z0 + 0.48;
    let desk_top = deck + 0.78;
    add_box(
        commands, meshes, root, &mats.deck,
        Vec3::new(1.5, 0.085, 0.64),
        Vec3::new(desk_x, desk_top, desk_z),
        Quat::IDENTITY, 0.65,
    );
    for lx in [-0.64f32, 0.64] {
        for lz in [-0.24f32, 0.24] {
            add_box(
                commands, meshes, root, &mats.deck,
                Vec3::new(0.1, 0.72, 0.1),
                Vec3::new(desk_x + lx, deck + 0.36, desk_z + lz),
                Quat::IDENTITY, 0.6,
            );
        }
    }
    add_box(
        commands, meshes, root, &mats.cloth[3],
        Vec3::new(0.34, 0.045, 0.25),
        Vec3::new(desk_x + 0.34, desk_top + 0.07, desk_z - 0.05),
        Quat::from_rotation_y(0.22), 1.0,
    );
    add_box(
        commands, meshes, root, &mats.cloth[0],
        Vec3::new(0.3, 0.04, 0.22),
        Vec3::new(desk_x + 0.34, desk_top + 0.115, desk_z - 0.05),
        Quat::from_rotation_y(-0.08), 1.0,
    );
    // a desk candle
    add_unit_cyl(
        commands, &unit_cylinder, root, &mats.lantern,
        Vec3::new(desk_x - 0.45, desk_top + 0.2, desk_z + 0.05),
        Quat::IDENTITY,
        Vec3::new(0.1, 0.26, 0.1),
        None,
    );
    add_enchiridion(
        commands,
        meshes,
        materials,
        root,
        Vec3::new(desk_x - 0.05, desk_top, desk_z - 0.06),
    );
    collide_box(
        commands,
        &mut collisions,
        Vec3::new(desk_x - 0.78, deck, desk_z - 0.36),
        Vec3::new(desk_x + 0.78, deck + 0.82, desk_z + 0.36),
    );

    // bookshelf along the left wall
    let shelf_z = room_z - 0.15;
    add_box(
        commands, meshes, root, &mats.deck,
        Vec3::new(0.06, 2.0, 1.7),
        Vec3::new(CABIN_X0 + 0.12, deck + 1.0, shelf_z),
        Quat::IDENTITY, 0.55,
    );
    for sy in [0.22f32, 0.88, 1.54] {
        add_box(
            commands, meshes, root, &mats.deck,
            Vec3::new(0.34, 0.06, 1.7),
            Vec3::new(CABIN_X0 + 0.27, deck + sy, shelf_z),
            Quat::IDENTITY, 0.6,
        );
        for bi in 0..7 {
            let bh = 0.25 + ((bi * 7 + (sy * 100.0) as i32) % 5) as f32 * 0.025;
            add_box(
                commands, meshes, root, &mats.cloth[(bi % 4) as usize],
                Vec3::new(0.22, bh, 0.085),
                Vec3::new(CABIN_X0 + 0.32, deck + sy + 0.045 + bh * 0.5, shelf_z - 0.65 + bi as f32 * 0.19),
                Quat::IDENTITY, 1.0,
            );
        }
    }
    collide_box(
        commands,
        &mut collisions,
        Vec3::new(CABIN_X0 + 0.08, deck, shelf_z - 0.88),
        Vec3::new(CABIN_X0 + 0.58, deck + 2.1, shelf_z + 0.88),
    );

    // warm hanging lantern in the middle of the room
    add_lantern(commands, meshes, root, &mats, Vec3::new(room_x, ctop - 0.62, room_z), true);
    let interior_light = commands
        .spawn((
            PointLight {
                intensity: 85_000.0,
                range: 10.0,
                color: Color::srgb(1.0, 0.62, 0.33),
                shadows_enabled: false,
                ..default()
            },
            Transform::from_xyz(room_x, deck + 2.15, room_z),
        ))
        .id();
    commands.entity(root).add_child(interior_light);

    // Finn's hat and backpack hang on the inside of the front wall now that the
    // bay window occupies the old exterior peg wall.
    add_finn_gear(
        commands,
        meshes,
        materials,
        root,
        &mats,
        &unit_cylinder,
        &unit_sphere,
        CABIN_Z1 - WALL_T - 0.005,
        -1.0,
    );

    // hanging lanterns under the front eave
    add_lantern(
        commands, meshes, root, &mats, Vec3::new(DOOR_X - 1.15, eave_y - 0.62, CABIN_Z1 + 0.5), true,
    );
    add_lantern(
        commands, meshes, root, &mats, Vec3::new(CABIN_X1 - 0.35, eave_y - 0.62, CABIN_Z1 + 0.5), true,
    );
    add_flag_string(
        commands,
        meshes,
        root,
        &mats,
        Vec3::new(DECK_X0 + 0.35, deck + 2.7, CABIN_Z1 + 0.6),
        Vec3::new(DECK_X1 - 0.35, deck + 2.7, CABIN_Z1 + 0.6),
        14,
        0.28,
    );

    // Porch dressing: a barrel and a crate tucked behind the front rails.
    add_barrel(
        commands, meshes, root, &mats, &unit_cylinder,
        Vec3::new(DECK_X0 + 0.88, deck, DECK_Z1 - 0.9),
        0.34, 0.72,
    );
    add_crate(
        commands, meshes, root, &mats,
        Vec3::new(DECK_X1 - 1.05, deck + 0.31, DECK_Z1 - 0.86),
        0.62,
    );
    collisions.add_circle(DECK_X0 + 0.88, DECK_Z1 - 0.9, 0.38, deck, deck + 0.8);
    collisions.add_box(
        Vec3::new(DECK_X1 - 1.36, deck, DECK_Z1 - 1.17),
        Vec3::new(DECK_X1 - 0.74, deck + 0.62, DECK_Z1 - 0.55),
    );

    // Adventure Time home content: BMO on the crate, Finn/Jake gear by the door,
    // and Tree Trunks' apple pie on the barrel.
    add_bmo(commands, meshes, materials, root, &unit_cylinder, &unit_sphere);
    add_tree_trunks_pie(commands, meshes, materials, root, &unit_cylinder, &unit_sphere);

    // deck rails: left, front, right, back
    let rail_segments = [
        // left edge, divided by bridge opening
        (Vec2::new(DECK_X0, DECK_Z0), Vec2::new(DECK_X0, BRIDGE_Z - BRIDGE_HALF - 0.1)),
        (Vec2::new(DECK_X0, BRIDGE_Z + BRIDGE_HALF + 0.1), Vec2::new(DECK_X0, DECK_Z1)),
        // front edge, divided by stairs
        (Vec2::new(DECK_X0, DECK_Z1), Vec2::new(STAIR_X - STAIR_HALF - 0.1, DECK_Z1)),
        (Vec2::new(STAIR_X + STAIR_HALF + 0.1, DECK_Z1), Vec2::new(DECK_X1, DECK_Z1)),
        // right and back
        (Vec2::new(DECK_X1, DECK_Z0), Vec2::new(DECK_X1, DECK_Z1)),
        (Vec2::new(DECK_X0, DECK_Z0), Vec2::new(DECK_X1, DECK_Z0)),
    ];
    for (a, b) in rail_segments {
        add_deck_rail(commands, meshes, root, &mats.deck, a, b, deck, &mut collisions);
    }

    // support posts for the upper cabin corners
    for (x, z) in [(CABIN_X0 + 0.2, CABIN_Z0 + 0.2), (CABIN_X1 - 0.2, CABIN_Z1 - 0.2)] {
        let gy = terrain_height(x, z);
        add_unit_cyl(
            commands,
            &unit_cylinder,
            root,
            &mats.bark_cyl,
            Vec3::new(x, (gy + deck - 0.3) * 0.5, z),
            Quat::IDENTITY,
            Vec3::new(0.36, deck - 0.3 - gy, 0.36),
            None,
        );
    }

    // ---------------- stairs ----------------
    let step_run = STAIR_RUN / STAIR_STEPS as f32;
    let step_rise = (deck - stair_bottom) / STAIR_STEPS as f32;
    for i in 0..STAIR_STEPS {
        let z = STAIR_Z_TOP + (i as f32 + 0.5) * step_run;
        let top = deck - (i + 1) as f32 * step_rise;
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(STAIR_HALF * 2.0, 0.085, step_run * 1.22),
            Vec3::new(STAIR_X, top - 0.042, z),
            Quat::IDENTITY,
            0.7,
        );
    }
    // stair stringers
    let stair_dir = Vec3::new(0.0, deck - stair_bottom, -STAIR_RUN);
    let stair_len = stair_dir.length();
    let stair_rot = Quat::from_rotation_arc(Vec3::Z, stair_dir.normalize());
    for side in [-1.0f32, 1.0] {
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(0.09, 0.22, stair_len),
            Vec3::new(
                STAIR_X + side * (STAIR_HALF + 0.04),
                (deck + stair_bottom) * 0.5 - 0.26,
                (STAIR_Z_TOP + STAIR_Z_TOP + STAIR_RUN) * 0.5,
            ),
            stair_rot,
            0.6,
        );
    }
    collisions.add_surface(Surface::Ramp {
        x0: STAIR_X - STAIR_HALF,
        x1: STAIR_X + STAIR_HALF,
        z_top: STAIR_Z_TOP,
        z_bottom: STAIR_Z_TOP + STAIR_RUN,
        y_top: deck,
        y_bottom: stair_bottom,
    });

    // ---------------- rope bridge ----------------
    let bridge_start = DECK_X0;
    let bridge_end = LOOK_X1;
    let mut bx = bridge_end + 0.16;
    while bx < bridge_start {
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(0.29, 0.075, BRIDGE_HALF * 2.0),
            Vec3::new(bx, deck - 0.038, BRIDGE_Z),
            Quat::IDENTITY,
            0.75,
        );
        bx += 0.36;
    }
    for side in [-1.0f32, 1.0] {
        let z = BRIDGE_Z + side * (BRIDGE_HALF + 0.12);
        for y_off in [1.12, 0.6] {
            let mut prev = Vec3::new(bridge_end, deck + y_off, z);
            for i in 1..=10 {
                let t = i as f32 / 10.0;
                let x = bridge_end + (bridge_start - bridge_end) * t;
                let sag = 0.18 * (4.0 * t * (1.0 - t));
                let p = Vec3::new(x, deck + y_off - sag, z);
                add_cyl_between(commands, &unit_cylinder, root, &mats.rope, prev, p, 0.029, None);
                prev = p;
            }
        }
        // bridge posts and verticals
        for x in [bridge_end + 0.1, (bridge_end + bridge_start) * 0.5, bridge_start - 0.15] {
            add_box(
                commands,
                meshes,
                root,
                &mats.deck,
                Vec3::new(0.14, 1.35, 0.14),
                Vec3::new(x, deck + 0.66, z),
                Quat::IDENTITY,
                0.6,
            );
            add_cyl_between(
                commands,
                &unit_cylinder,
                root,
                &mats.rope,
                Vec3::new(x, deck + 0.12, z),
                Vec3::new(x, deck + 1.0, z),
                0.03,
                None,
            );
        }
        collisions.add_box(
            Vec3::new(bridge_end, deck + 0.15, z - 0.09),
            Vec3::new(bridge_start, deck + 1.3, z + 0.09),
        );
    }
    collisions.add_surface(Surface::Rect {
        x0: bridge_end,
        x1: bridge_start,
        z0: BRIDGE_Z - BRIDGE_HALF,
        z1: BRIDGE_Z + BRIDGE_HALF,
        y: deck,
    });

    // bridge-end posts at the deck and lookout are part of the rails/posts.
    for x in [bridge_start - 0.12, bridge_end + 0.12] {
        for z in [BRIDGE_Z - BRIDGE_HALF - 0.12, BRIDGE_Z + BRIDGE_HALF + 0.12] {
            add_box(
                commands,
                meshes,
                root,
                &mats.deck,
                Vec3::new(0.20, 1.5, 0.20),
                Vec3::new(x, deck + 0.72, z),
                Quat::IDENTITY,
                0.6,
            );
        }
    }

    // ---------------- lookout ----------------
    let look_cx = (LOOK_X0 + LOOK_X1) * 0.5;
    let look_cz = (LOOK_Z0 + LOOK_Z1) * 0.5;
    let mut lx = LOOK_X0 + 0.13;
    while lx < LOOK_X1 {
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(0.235, DECK_THICK, LOOK_Z1 - LOOK_Z0),
            Vec3::new(lx, deck - DECK_THICK * 0.5, look_cz),
            Quat::IDENTITY,
            0.7,
        );
        lx += 0.25;
    }
    for (x, z) in [
        (LOOK_X0 + 0.25, LOOK_Z0 + 0.25),
        (LOOK_X0 + 0.25, LOOK_Z1 - 0.25),
        (LOOK_X1 - 0.25, LOOK_Z0 + 0.25),
        (LOOK_X1 - 0.25, LOOK_Z1 - 0.25),
    ] {
        let gy = terrain_height(x, z);
        add_unit_cyl(
            commands,
            &unit_cylinder,
            root,
            &mats.bark_cyl,
            Vec3::new(x, (gy + deck - 0.3) * 0.5, z),
            Quat::IDENTITY,
            Vec3::new(0.42, deck - 0.3 - gy, 0.42),
            None,
        );
        collisions.add_circle(x, z, 0.25, gy - 0.2, deck - 0.3);
    }
    for (a, b) in [
        (Vec2::new(LOOK_X0, LOOK_Z0), Vec2::new(LOOK_X0, LOOK_Z1)),
        (Vec2::new(LOOK_X0, LOOK_Z0), Vec2::new(LOOK_X1, LOOK_Z0)),
        (Vec2::new(LOOK_X0, LOOK_Z1), Vec2::new(LOOK_X1, LOOK_Z1)),
        (Vec2::new(LOOK_X1, LOOK_Z0), Vec2::new(LOOK_X1, BRIDGE_Z - BRIDGE_HALF - 0.1)),
        (Vec2::new(LOOK_X1, BRIDGE_Z + BRIDGE_HALF + 0.1), Vec2::new(LOOK_X1, LOOK_Z1)),
    ] {
        add_deck_rail(commands, meshes, root, &mats.deck, a, b, deck, &mut collisions);
    }
    collisions.add_surface(Surface::Rect {
        x0: LOOK_X0,
        x1: LOOK_X1,
        z0: LOOK_Z0,
        z1: LOOK_Z1,
        y: deck,
    });

    // second tree at the lookout
    let look_ground = terrain_height(LOOK_TREE.x, LOOK_TREE.y);
    let look_leaf_centers = [
        (Vec3::new(LOOK_TREE.x, look_ground + 12.0, LOOK_TREE.y), Vec3::new(5.2, 3.5, 5.2), 200),
        (Vec3::new(LOOK_TREE.x - 3.4, look_ground + 10.3, LOOK_TREE.y + 1.2), Vec3::new(3.4, 2.8, 3.4), 85),
        (Vec3::new(LOOK_TREE.x + 3.6, look_ground + 9.9, LOOK_TREE.y - 1.4), Vec3::new(3.2, 2.4, 3.0), 70),
    ];
    scatter_leaves(&look_leaf_centers, 202, &mut leaves);
    add_trunk(
        commands,
        meshes,
        root,
        &mats.bark,
        Vec3::new(LOOK_TREE.x, look_ground, LOOK_TREE.y),
        &[(0.0, 2.3), (1.0, 1.8), (3.0, 1.45), (6.0, 1.2), (10.0, 0.95), (15.0, 0.75)],
        24,
    );
    for (dx, y, dz, len) in [(-0.2, 8.6, 0.2, 7.5), (0.2, 10.2, -0.2, 7.0)] {
        let start = Vec3::new(LOOK_TREE.x + dx, look_ground + y, LOOK_TREE.y + dz);
        let end = Vec3::new(LOOK_TREE.x + dx + len * 0.55, look_ground + y + len * 0.35, LOOK_TREE.y + dz - len * 0.3);
        add_cyl_between(commands, &unit_cylinder, root, &mats.bark_cyl, start, end, 0.38, None);
    }
    collisions.add_circle(LOOK_TREE.x, LOOK_TREE.y, 1.7, look_ground - 1.0, look_ground + 17.0);

    // Baku-built roofed pavilion at the south end of the enlarged lookout.
    let pav_x = LOOK_TREE.x;
    let pav_z = TREE_Z + 1.6;
    commands.spawn((
        SceneRoot(asset_server.load("models/lookout_pavilion.glb#Scene0")),
        Transform::from_xyz(pav_x, deck, pav_z),
    ));
    for dx in [-1.15f32, 1.15] {
        for dz in [-0.95f32, 0.95] {
            collisions.add_circle(pav_x + dx, pav_z + dz, 0.17, deck, deck + 2.5);
        }
    }
    let pav_light = commands
        .spawn((
            PointLight {
                color: Color::srgb(1.0, 0.55, 0.24),
                intensity: 58_000.0,
                range: 9.0,
                shadows_enabled: false,
                ..default()
            },
            Transform::from_xyz(pav_x, deck + 2.25, pav_z),
        ))
        .id();
    commands.entity(root).add_child(pav_light);

    // chair under the pavilion, looking out over the west valley
    add_chair(
        commands,
        meshes,
        root,
        &mats,
        Vec3::new(pav_x + 0.55, deck, pav_z + 0.05),
        -PI * 0.5,
        0.82,
    );

    // ---------------- background trees ----------------
    let mut bg_leaf_centers = Vec::new();
    for (i, &(x, z, size)) in [
        (-38.0, -35.0, 1.05),
        (25.0, 24.0, 0.85),
        (-30.0, 26.0, 0.95),
        (-62.0, -58.0, 1.05),
        (-45.0, -22.0, 0.95),
        (-25.0, -45.0, 1.00),
        (12.0, -40.0, 0.90),
        (40.0, -34.0, 0.95),
        (38.0, -8.0, 0.82),
        (-48.0, -12.0, 0.90),
        (44.0, 20.0, 0.85),
        (-20.0, 40.0, 0.90),
        (50.0, 38.0, 0.85),
        (-58.0, 20.0, 0.85),
        (-38.0, 16.0, 0.78),
        (22.0, 34.0, 0.84),
        (64.0, -48.0, 0.90),
        (-72.0, -40.0, 0.95),
    ]
    .iter()
    .enumerate()
    {
        let gy = terrain_height(x, z);
        collisions.add_circle(x, z, 1.6 * size, gy - 1.0, gy + 18.0 * size);
        add_trunk(
            commands,
            meshes,
            root,
            &mats.bark,
            Vec3::new(x, gy, z),
            &[
                (0.0, 1.28 * size),
                (2.0, 1.02 * size),
                (6.0, 0.84 * size),
                (12.0, 0.64 * size),
                (15.8, 0.46 * size),
            ],
            16,
        );
        for (dx, dy, dz) in [(-3.4f32, 10.8f32, 1.5f32), (3.5, 11.4, -1.3)] {
            add_cyl_between(
                commands,
                &unit_cylinder,
                root,
                &mats.bark_cyl,
                Vec3::new(x, gy + 9.4 * size, z),
                Vec3::new(x + dx * size, gy + dy * size, z + dz * size),
                0.20 * size,
                None,
            );
        }
        for (dx, dy, dz, rx, ry, rz, count) in [
            (0.0f32, 13.4f32, 0.0f32, 6.8f32, 4.4f32, 6.8f32, 340usize),
            (0.0, 15.7, 0.0, 4.2, 2.7, 4.2, 150),
            (-4.0, 11.4, 1.8, 4.6, 3.4, 4.6, 170),
            (4.2, 12.0, -1.5, 4.4, 3.2, 4.4, 160),
            (-3.4, 8.4, 1.2, 3.8, 2.8, 3.8, 130),
            (3.6, 8.9, -1.0, 3.5, 2.6, 3.5, 120),
            (-1.8, 10.2, -2.6, 3.8, 2.8, 3.8, 120),
            (2.0, 10.0, 2.4, 3.6, 2.6, 3.6, 110),
            (0.2, 9.0, 2.8, 3.7, 2.7, 3.7, 110),
            (0.0, 5.6, 0.0, 4.0, 2.9, 4.0, 130),
            (-2.8, 6.6, 1.8, 3.2, 2.3, 3.2, 100),
            (2.6, 6.8, -1.2, 3.0, 2.2, 3.0, 90),
        ] {
            bg_leaf_centers.push((
                Vec3::new(x + dx * size, gy + dy * size, z + dz * size),
                Vec3::new(rx * size, ry * size, rz * size),
                count + i * 4,
            ));
        }
    }
    scatter_leaves(&bg_leaf_centers, 303, &mut leaves);
    scatter_shrubs(&mut leaves, 515);
    scatter_vines(&mut leaves, 616, tree_ground, eave_y);

    // ---------------- grass and flowers ----------------
    let mut grass_cards = [Cards::default(), Cards::default(), Cards::default()];
    let mut flower_cards = [Cards::default(), Cards::default(), Cards::default()];
    scatter_grass(&mut grass_cards, &mut flower_cards, 404);

    // ---------------- firepit and chairs ----------------
    add_firepit(commands, meshes, materials, root, &mats, &unit_sphere, &unit_cylinder, &mut collisions);
    add_chair(
        commands,
        meshes,
        root,
        &mats,
        Vec3::new(FIRE_X - 2.15, terrain_height(FIRE_X - 2.15, FIRE_Z + 0.3), FIRE_Z + 0.3),
        -PI * 0.5,
        1.0,
    );
    add_chair(
        commands,
        meshes,
        root,
        &mats,
        Vec3::new(FIRE_X + 2.15, terrain_height(FIRE_X + 2.15, FIRE_Z + 0.3), FIRE_Z + 0.3),
        PI * 0.5,
        1.0,
    );
    add_pancake_log(commands, meshes, materials, root, &mats, &unit_cylinder, &mut collisions);
    add_snail(commands, materials, root, &unit_cylinder, &unit_sphere);
    add_birds(commands, meshes, materials, root);
    add_butterflies(commands, meshes, materials, root);
    add_mushroom_clusters(commands, materials, root, &unit_cylinder, &unit_sphere);

    // path lanterns
    for (x, z) in [(4.2, 8.8), (-3.4, 4.6)] {
        add_lantern_post(commands, meshes, root, &mats, &unit_cylinder, Vec3::new(x, terrain_height(x, z), z));
    }

    // ---------------- mossy rocks around the roots and meadow ----------------
    add_boulders(commands, meshes, root, &mats, &unit_sphere, &mut collisions);
    add_path_stones(commands, meshes, root, &mats, &unit_sphere);

    // ---------------- traces of Jay and Sunghoon's day ----------------
    add_adventure_dressing(
        commands,
        meshes,
        materials,
        root,
        &mats,
        &unit_cylinder,
        &unit_sphere,
        &mut collisions,
    );
    add_tree_fort_details(
        commands,
        meshes,
        materials,
        root,
        &mats,
        &unit_cylinder,
        &unit_sphere,
        &mut collisions,
    );
    add_pond(commands, meshes, materials, root, &mats, &unit_cylinder, &unit_sphere, &mut collisions);
    add_ooo_horizon(commands, meshes, materials, root);
    spawn_fireflies(commands, meshes, materials, root);
    spawn_embers(commands, meshes, materials, root);
    spawn_falling_leaves(commands, meshes, materials, root);
    add_dragonflies(commands, meshes, materials, root);

    // ---------------- moving motes in the light ----------------
    spawn_motes(commands, meshes, materials, root);

    // ---------------- spawn cards ----------------
    // Alpha-masked leaf cards do not cast correct alpha shadows in Bevy's
    // shadow pass, so they were producing opaque rectangular slabs. Keep the
    // GLB trunk, roofs, rocks and props as shadow casters instead.
    let leaf_entities = add_card_entity(commands, meshes, root, &leaves, &mats.leaf, false);
    for (i, id) in leaf_entities.into_iter().enumerate() {
        commands.entity(id).insert(WindCard {
            phase: i as f32 * 2.1,
            amp: 0.05 + i as f32 * 0.012,
        });
    }
    let grass_entities = add_card_entity(commands, meshes, root, &grass_cards, &mats.grass, false);
    for (i, id) in grass_entities.into_iter().enumerate() {
        commands.entity(id).insert(WindCard {
            phase: 0.9 + i as f32 * 1.7,
            amp: 0.018 + i as f32 * 0.006,
        });
    }
    add_card_entity(commands, meshes, root, &flower_cards, &mats.flower, false);

    // ---------------- collision surfaces ----------------
    collisions.add_surface(Surface::Rect {
        x0: DECK_X0,
        x1: DECK_X1,
        z0: DECK_Z0,
        z1: DECK_Z1,
        y: deck,
    });
    collisions.add_circle(FIRE_X, FIRE_Z, 1.45, terrain_height(FIRE_X, FIRE_Z) - 0.5, terrain_height(FIRE_X, FIRE_Z) + 1.1);

    let _ = (unit_cube, deck_center, eave_y, look_cx);
    collisions
}

// -----------------------------------------------------------------------------
// Sub-builders
// -----------------------------------------------------------------------------

fn add_round_window_z(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    center: Vec3,
    radius: f32,
    outward: f32,
) {
    let frame_z = center.z + outward * 0.075;
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.deck,
        Vec3::new(center.x, center.y, frame_z),
        Quat::from_rotation_x(PI * 0.5),
        Vec3::new((radius + 0.075) * 2.0, 0.075, (radius + 0.075) * 2.0),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.window,
        Vec3::new(center.x, center.y, frame_z + outward * 0.045),
        Quat::from_rotation_x(PI * 0.5),
        Vec3::new(radius * 2.0, 0.045, radius * 2.0),
        None,
    );
    let bar_z = frame_z + outward * 0.085;
    add_box(
        commands, meshes, root, &mats.deck,
        Vec3::new(radius * 1.85, 0.05, 0.05),
        Vec3::new(center.x, center.y, bar_z),
        Quat::IDENTITY, 0.6,
    );
    add_box(
        commands, meshes, root, &mats.deck,
        Vec3::new(0.05, radius * 1.85, 0.05),
        Vec3::new(center.x, center.y, bar_z),
        Quat::IDENTITY, 0.6,
    );
}

fn add_diagonal_beam(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    material: &Handle<StandardMaterial>,
    a: Vec3,
    b: Vec3,
    thickness: f32,
) {
    let dir = b - a;
    let len = dir.length();
    if len < 0.02 {
        return;
    }
    let angle = dir.y.atan2(dir.x);
    add_box(
        commands,
        meshes,
        root,
        material,
        Vec3::new(len, thickness, 0.065),
        (a + b) * 0.5,
        Quat::from_rotation_z(angle),
        0.6,
    );
}

fn add_window_z(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    center: Vec3,
    width: f32,
    height: f32,
    outward: f32,
) {
    let z = center.z + outward * 0.07;
    add_box(commands, meshes, root, &mats.window, Vec3::new(width, height, 0.035), Vec3::new(center.x, center.y, z), Quat::IDENTITY, 1.0);
    for x in [center.x - width * 0.5 - 0.06, center.x + width * 0.5 + 0.06] {
        add_box(commands, meshes, root, &mats.deck, Vec3::new(0.12, height + 0.24, 0.16), Vec3::new(x, center.y, z), Quat::IDENTITY, 0.6);
    }
    for y in [center.y - height * 0.5 - 0.06, center.y + height * 0.5 + 0.06] {
        add_box(commands, meshes, root, &mats.deck, Vec3::new(width + 0.34, 0.12, 0.16), Vec3::new(center.x, y, z), Quat::IDENTITY, 0.6);
    }
    add_box(commands, meshes, root, &mats.deck, Vec3::new(0.055, height, 0.09), Vec3::new(center.x, center.y, z + 0.03), Quat::IDENTITY, 0.6);
    add_box(commands, meshes, root, &mats.deck, Vec3::new(width, 0.055, 0.09), Vec3::new(center.x, center.y, z + 0.03), Quat::IDENTITY, 0.6);
    add_box(commands, meshes, root, &mats.deck, Vec3::new(width + 0.45, 0.1, 0.28), Vec3::new(center.x, center.y - height * 0.5 - 0.17, z + outward * 0.03), Quat::IDENTITY, 0.6);
}

fn add_window_x(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    center: Vec3,
    width: f32,
    height: f32,
    outward: f32,
) {
    let x = center.x + outward * 0.07;
    add_box(commands, meshes, root, &mats.window, Vec3::new(0.035, height, width), Vec3::new(x, center.y, center.z), Quat::IDENTITY, 1.0);
    for z in [center.z - width * 0.5 - 0.06, center.z + width * 0.5 + 0.06] {
        add_box(commands, meshes, root, &mats.deck, Vec3::new(0.16, height + 0.24, 0.12), Vec3::new(x, center.y, z), Quat::IDENTITY, 0.6);
    }
    for y in [center.y - height * 0.5 - 0.06, center.y + height * 0.5 + 0.06] {
        add_box(commands, meshes, root, &mats.deck, Vec3::new(0.16, 0.12, width + 0.34), Vec3::new(x, y, center.z), Quat::IDENTITY, 0.6);
    }
    add_box(commands, meshes, root, &mats.deck, Vec3::new(0.09, height, 0.055), Vec3::new(x + 0.03, center.y, center.z), Quat::IDENTITY, 0.6);
    add_box(commands, meshes, root, &mats.deck, Vec3::new(0.09, 0.055, width), Vec3::new(x + 0.03, center.y, center.z), Quat::IDENTITY, 0.6);
    add_box(commands, meshes, root, &mats.deck, Vec3::new(0.28, 0.1, width + 0.45), Vec3::new(x + outward * 0.03, center.y - height * 0.5 - 0.17, center.z), Quat::IDENTITY, 0.6);
}

fn add_deck_rail(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    material: &Handle<StandardMaterial>,
    a: Vec2,
    b: Vec2,
    y: f32,
    collisions: &mut CollisionWorld,
) {
    let len = (b - a).length();
    if len < 0.05 {
        return;
    }
    let dir = (b - a) / len;
    let count = (len / 1.45).ceil() as i32;
    for i in 0..=count {
        let t = i as f32 / count as f32;
        let p = a.lerp(b, t);
        add_box(
            commands,
            meshes,
            root,
            material,
            Vec3::new(0.16, 1.2, 0.16),
            Vec3::new(p.x, y + 0.58, p.y),
            Quat::IDENTITY,
            0.6,
        );
    }
    let center = (a + b) * 0.5;
    if dir.x.abs() > dir.y.abs() {
        add_box(
            commands,
            meshes,
            root,
            material,
            Vec3::new(len, 0.12, 0.16),
            Vec3::new(center.x, y + 1.1, center.y),
            Quat::IDENTITY,
            0.6,
        );
        add_box(
            commands,
            meshes,
            root,
            material,
            Vec3::new(len, 0.09, 0.12),
            Vec3::new(center.x, y + 0.55, center.y),
            Quat::IDENTITY,
            0.6,
        );
    } else {
        add_box(
            commands,
            meshes,
            root,
            material,
            Vec3::new(0.16, 0.12, len),
            Vec3::new(center.x, y + 1.1, center.y),
            Quat::IDENTITY,
            0.6,
        );
        add_box(
            commands,
            meshes,
            root,
            material,
            Vec3::new(0.12, 0.09, len),
            Vec3::new(center.x, y + 0.55, center.y),
            Quat::IDENTITY,
            0.6,
        );
    }
    let thickness = 0.16;
    collisions.add_box(
        Vec3::new(a.x.min(b.x) - thickness * 0.5, y + 0.1, a.y.min(b.y) - thickness * 0.5),
        Vec3::new(a.x.max(b.x) + thickness * 0.5, y + 1.25, a.y.max(b.y) + thickness * 0.5),
    );
}

fn add_planter(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    center: Vec3,
    width: f32,
    along_x: bool,
) {
    let box_size = if along_x {
        Vec3::new(width, 0.2, 0.29)
    } else {
        Vec3::new(0.29, 0.2, width)
    };
    add_box(
        commands, meshes, root, &mats.deck, box_size, center, Quat::IDENTITY, 0.6,
    );
    let soil_size = if along_x {
        Vec3::new(width * 0.9, 0.035, 0.22)
    } else {
        Vec3::new(0.22, 0.035, width * 0.9)
    };
    add_box(
        commands,
        meshes,
        root,
        &mats.dirt,
        soil_size,
        center + Vec3::new(0.0, 0.115, 0.0),
        Quat::IDENTITY,
        1.0,
    );

    let mut leaf_cards = [Cards::default(), Cards::default(), Cards::default()];
    let mut flower_cards = [Cards::default(), Cards::default(), Cards::default()];
    let mut rng = Rng(0xB100 + (center.x * 31.0).abs() as u32);
    let face = if along_x { 0.0 } else { PI * 0.5 };
    let n = 5;
    for i in 0..n {
        let t = (i as f32 + 0.5) / n as f32 - 0.5;
        let (bx, bz) = if along_x {
            (center.x + t * width * 0.86, center.z)
        } else {
            (center.x, center.z + t * width * 0.86)
        };
        let leaf_rot = Quat::from_euler(
            EulerRot::YXZ,
            face + rng.range(-0.32, 0.32),
            rng.range(-0.12, 0.12),
            rng.range(-0.18, 0.18),
        );
        leaf_cards[i % 3].add(
            Vec3::new(bx, center.y + 0.28, bz),
            rng.range(0.34, 0.48),
            rng.range(0.34, 0.46),
            leaf_rot,
            [0.82, 0.98, 0.68],
        );
        let flower_rot = Quat::from_euler(
            EulerRot::YXZ,
            face + rng.range(-0.3, 0.3),
            rng.range(-0.12, 0.12),
            rng.range(-0.15, 0.15),
        );
        flower_cards[i % 3].add(
            Vec3::new(
                bx + rng.range(-0.08, 0.08),
                center.y + 0.38,
                bz + rng.range(-0.06, 0.06),
            ),
            rng.range(0.2, 0.29),
            rng.range(0.24, 0.32),
            flower_rot,
            [1.0, 1.0, 1.0],
        );
    }
    add_card_entity(commands, meshes, root, &leaf_cards, &mats.leaf, false);
    add_card_entity(commands, meshes, root, &flower_cards, &mats.flower, false);
}

fn add_boulders(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    unit_sphere: &Handle<Mesh>,
    collisions: &mut CollisionWorld,
) {
    let _ = meshes;
    let mut rng = Rng(0xB01D);
    let mut rock = |commands: &mut Commands, rng: &mut Rng, x: f32, z: f32, size: f32| {
        let sy = size * rng.range(0.42, 0.62);
        let y = terrain_height(x, z) + sy * 0.5;
        let rot = Quat::from_euler(
            EulerRot::YXZ,
            rng.range(0.0, TAU),
            rng.range(-0.3, 0.3),
            rng.range(-0.2, 0.2),
        );
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &mats.stone,
            Vec3::new(x, y, z),
            rot,
            Vec3::new(size * rng.range(0.85, 1.3), sy, size * rng.range(0.8, 1.2)),
            None,
        );
        // Add a smaller companion stone to break the perfect ellipsoid.
        if rng.next() > 0.45 {
            let ox = x + rng.range(-0.35, 0.35) * size;
            let oz = z + rng.range(-0.35, 0.35) * size;
            add_unit_cyl(
                commands,
                unit_sphere,
                root,
                &mats.stone,
                Vec3::new(
                    ox,
                    terrain_height(ox, oz) + sy * 0.38,
                    oz,
                ),
                Quat::from_rotation_y(rng.range(0.0, TAU)),
                Vec3::new(size * 0.58, sy * 0.72, size * 0.52),
                None,
            );
        }
        collisions.add_circle(x, z, size * 0.46, y - 0.1, y + sy * 0.5);
    };

    // rocks hugging the giant tree base and the lookout tree
    for _ in 0..10 {
        let angle = rng.range(0.0, TAU);
        let radius = rng.range(4.4, 6.1);
        let size = rng.range(0.55, 1.15);
        rock(
            commands,
            &mut rng,
            TREE_X + angle.cos() * radius,
            TREE_Z + angle.sin() * radius,
            size,
        );
    }
    for _ in 0..7 {
        let angle = rng.range(0.0, TAU);
        let radius = rng.range(3.5, 4.8);
        let size = rng.range(0.45, 1.0);
        rock(
            commands,
            &mut rng,
            LOOK_TREE.x + angle.cos() * radius,
            LOOK_TREE.y + angle.sin() * radius,
            size,
        );
    }
    // loose stones in the meadow
    for _ in 0..18 {
        let x = rng.range(-17.0, 16.0);
        let z = rng.range(-18.0, 18.0);
        if near_path(x, z) || near_structure(x, z) {
            continue;
        }
        let size = rng.range(0.22, 0.5);
        rock(commands, &mut rng, x, z, size);
    }
}

fn add_path_stones(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    unit_sphere: &Handle<Mesh>,
) {
    let _ = meshes;
    let mut rng = Rng(0x570E);
    for path in [PATH, PATH_TO_FIRE] {
        for pair in path.windows(2) {
            let a = Vec2::new(pair[0].0, pair[0].1);
            let b = Vec2::new(pair[1].0, pair[1].1);
            let dir = b - a;
            let len = dir.length();
            let n = (len / 1.35).floor().max(1.0) as usize;
            let perp = Vec2::new(-dir.y, dir.x) / len.max(0.001);
            for i in 0..n {
                let t = (i as f32 + 0.35 + rng.range(-0.12, 0.12)) / n as f32;
                let p = a + dir * t + perp * rng.range(-0.25, 0.25);
                let sx = rng.range(0.36, 0.72);
                let sz = rng.range(0.3, 0.58);
                let sy = rng.range(0.045, 0.11);
                let y = terrain_height(p.x, p.y) + sy * 0.35 + 0.025;
                add_unit_cyl(
                    commands,
                    unit_sphere,
                    root,
                    &mats.stone,
                    Vec3::new(p.x, y, p.y),
                    Quat::from_rotation_y(rng.range(0.0, TAU)),
                    Vec3::new(sx, sy, sz),
                    None,
                );
            }
        }
    }
}

fn add_barrel(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    base: Vec3,
    radius: f32,
    height: f32,
) {
    let _ = meshes;
    let center = Vec3::new(base.x, base.y + height * 0.5, base.z);
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.wall,
        center,
        Quat::IDENTITY,
        Vec3::new(radius * 2.0, height, radius * 2.0),
        None,
    );
    for frac in [0.18f32, 0.5, 0.82] {
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            &mats.iron,
            Vec3::new(base.x, base.y + height * frac, base.z),
            Quat::IDENTITY,
            Vec3::new(radius * 2.08, 0.055, radius * 2.08),
            None,
        );
    }
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.deck,
        Vec3::new(base.x, base.y + height + 0.015, base.z),
        Quat::IDENTITY,
        Vec3::new(radius * 1.72, 0.045, radius * 1.72),
        None,
    );
}

fn add_crate(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    center: Vec3,
    size: f32,
) {
    add_box(
        commands, meshes, root, &mats.deck,
        Vec3::new(size, size, size),
        center,
        Quat::from_rotation_y(0.12),
        0.6,
    );
    for sx in [-0.5f32, 0.5] {
        for sz in [-0.5f32, 0.5] {
            let offset = Quat::from_rotation_y(0.12) * Vec3::new(sx * size, 0.0, sz * size);
            add_box(
                commands, meshes, root, &mats.deck,
                Vec3::new(0.07, size + 0.03, 0.07),
                center + offset,
                Quat::from_rotation_y(0.12),
                0.6,
            );
        }
    }
    for y in [-0.28f32, 0.28] {
        add_box(
            commands, meshes, root, &mats.iron,
            Vec3::new(size + 0.03, 0.055, size + 0.03),
            center + Vec3::new(0.0, y * size, 0.0),
            Quat::from_rotation_y(0.12),
            0.8,
        );
    }
}

fn add_flag_string(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    a: Vec3,
    b: Vec3,
    count: usize,
    sag: f32,
) {
    let point = |t: f32| -> Vec3 {
        a.lerp(b, t) + Vec3::new(0.0, -4.0 * sag * t * (1.0 - t), 0.0)
    };
    let mut prev = point(0.0);
    for i in 1..=12 {
        let p = point(i as f32 / 12.0);
        add_cyl_between(
            commands,
            &meshes.add(Cylinder::new(0.5, 1.0)),
            root,
            &mats.rope,
            prev,
            p,
            0.016,
            None,
        );
        prev = p;
    }
    for i in 0..count {
        let t0 = (i as f32 + 0.12) / count as f32;
        let t1 = (i as f32 + 0.88) / count as f32;
        let p0 = point(t0);
        let p1 = point(t1);
        let tip = (p0 + p1) * 0.5 - Vec3::new(0.0, 0.38, 0.0);
        let top = (p0 + p1) * 0.5;
        let lp0 = p0 - top;
        let lp1 = p1 - top;
        let ltip = tip - top;
        let normal = (lp1 - lp0).cross(ltip - lp0).normalize_or_zero();
        let verts = vec![[lp0.x, lp0.y, lp0.z], [lp1.x, lp1.y, lp1.z], [ltip.x, ltip.y, ltip.z]];
        let normals = vec![[normal.x, normal.y, normal.z]; 3];
        let mesh = Mesh::new(
            PrimitiveTopology::TriangleList,
            RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
        )
        .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, verts)
        .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, normals)
        .with_inserted_indices(Indices::U32(vec![0, 1, 2]));
        let flag = commands
            .spawn((
                Mesh3d(meshes.add(mesh)),
                MeshMaterial3d(mats.cloth[i % mats.cloth.len()].clone()),
                Transform::from_translation(top),
                WindFlag { phase: i as f32 * 0.73 },
            ))
            .id();
        commands.entity(root).add_child(flag);
    }
}

fn add_lantern(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    center: Vec3,
    hanging: bool,
) {
    let unit = meshes.add(Cuboid::new(1.0, 1.0, 1.0));
    let frame = [
        (Vec3::new(0.05, 0.48, 0.05), Vec3::new(-0.15, 0.0, -0.15)),
        (Vec3::new(0.05, 0.48, 0.05), Vec3::new(0.15, 0.0, -0.15)),
        (Vec3::new(0.05, 0.48, 0.05), Vec3::new(-0.15, 0.0, 0.15)),
        (Vec3::new(0.05, 0.48, 0.05), Vec3::new(0.15, 0.0, 0.15)),
    ]
    .into_iter()
    .collect::<Vec<_>>();
    for (size, off) in frame {
        add_box(commands, meshes, root, &mats.iron, size, center + off, Quat::IDENTITY, 0.7);
    }
    add_box(commands, meshes, root, &mats.lantern, Vec3::new(0.28, 0.42, 0.28), center, Quat::IDENTITY, 1.0);
    add_box(commands, meshes, root, &mats.deck, Vec3::new(0.34, 0.08, 0.34), center + Vec3::new(0.0, 0.25, 0.0), Quat::IDENTITY, 0.6);
    add_box(commands, meshes, root, &mats.deck, Vec3::new(0.34, 0.08, 0.34), center + Vec3::new(0.0, -0.25, 0.0), Quat::IDENTITY, 0.6);
    if hanging {
        add_unit_cyl(commands, &unit, root, &mats.rope, center + Vec3::new(0.0, 0.52, 0.0), Quat::IDENTITY, Vec3::new(0.025, 0.45, 0.025), None);
    }
    let light = commands
        .spawn((
            PointLight {
                intensity: 68_000.0,
                range: 10.0,
                color: Color::srgb(1.0, 0.56, 0.24),
                shadows_enabled: false,
                ..default()
            },
            Transform::from_translation(center + Vec3::new(0.0, -0.05, 0.0)),
        ))
        .id();
    commands.entity(root).add_child(light);
}

fn add_lantern_post(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    unit_cyl: &Handle<Mesh>,
    base: Vec3,
) {
    add_unit_cyl(commands, unit_cyl, root, &mats.bark_cyl, base + Vec3::new(0.0, 1.3, 0.0), Quat::IDENTITY, Vec3::new(0.22, 2.6, 0.22), None);
    add_box(commands, meshes, root, &mats.deck, Vec3::new(1.0, 0.12, 0.12), base + Vec3::new(0.4, 2.45, 0.0), Quat::IDENTITY, 0.6);
    add_lantern(commands, meshes, root, mats, base + Vec3::new(0.88, 2.0, 0.0), true);
}

fn add_chair(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    base: Vec3,
    yaw: f32,
    size: f32,
) {
    let rot = Quat::from_rotation_y(yaw);
    let seat_h = 0.5 * size;
    for x in [-0.28 * size, 0.28 * size] {
        for z in [-0.25 * size, 0.25 * size] {
            add_box(
                commands,
                meshes,
                root,
                &mats.deck,
                Vec3::new(0.09, seat_h, 0.09),
                base + rot * Vec3::new(x, seat_h * 0.5, z),
                rot,
                0.6,
            );
        }
    }
    add_box(commands, meshes, root, &mats.deck, Vec3::new(0.74 * size, 0.1, 0.62 * size), base + rot * Vec3::new(0.0, seat_h, 0.0), rot, 0.6);
    for x in [-0.27 * size, 0.0, 0.27 * size] {
        add_box(commands, meshes, root, &mats.deck, Vec3::new(0.16 * size, 0.95 * size, 0.08), base + rot * Vec3::new(x, seat_h + 0.47 * size, -0.28 * size), rot, 0.6);
    }
    add_box(commands, meshes, root, &mats.deck, Vec3::new(0.86 * size, 0.11, 0.1), base + rot * Vec3::new(0.0, seat_h + 0.95 * size, -0.28 * size), rot, 0.6);
}

fn add_firepit(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mats: &Mats,
    unit_sphere: &Handle<Mesh>,
    unit_cyl: &Handle<Mesh>,
    collisions: &mut CollisionWorld,
) {
    let gy = terrain_height(FIRE_X, FIRE_Z);
    let center = Vec3::new(FIRE_X, gy, FIRE_Z);

    // Ash bed under the logs.
    let ash = solid(materials, Color::srgb(0.09, 0.075, 0.065), 0.98);
    add_unit_cyl(
        commands,
        unit_cyl,
        root,
        &ash,
        center + Vec3::new(0.0, 0.07, 0.0),
        Quat::IDENTITY,
        Vec3::new(1.55, 0.08, 1.55),
        None,
    );

    // Low charcoal ring; the stones sit on the ground now, not burying the fire.
    for i in 0..13 {
        let a = i as f32 / 13.0 * TAU + 0.11;
        let r = 1.00 + if i % 3 == 0 { 0.07 } else { 0.0 };
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &mats.stone,
            center + Vec3::new(a.cos() * r, 0.105, a.sin() * r),
            Quat::from_rotation_y(a),
            Vec3::new(
                0.54 + (i % 2) as f32 * 0.08,
                0.34 + (i % 3) as f32 * 0.045,
                0.46,
            ),
            None,
        );
    }

    // Charred logs crossing over the coals.
    for i in 0..5 {
        let a = i as f32 / 5.0 * PI;
        add_cyl_between(
            commands,
            unit_cyl,
            root,
            &mats.bark_cyl,
            center + Vec3::new(-0.68 * a.cos(), 0.16, -0.28),
            center + Vec3::new(0.68 * a.cos(), 0.34, 0.28),
            0.105,
            None,
        );
    }

    // Glowing coals.
    let coal_glow = glow(
        materials,
        Color::srgb(0.62, 0.13, 0.035),
        LinearRgba::new(2.6, 0.62, 0.08, 1.0),
        0.85,
    );
    let coal_dark = solid(materials, Color::srgb(0.045, 0.038, 0.034), 0.96);
    for i in 0..9 {
        let a = i as f32 * 2.4;
        let r = 0.16 + (i % 3) as f32 * 0.14;
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            if i % 2 == 0 { &coal_glow } else { &coal_dark },
            center + Vec3::new(a.cos() * r, 0.15 + (i % 2) as f32 * 0.025, a.sin() * r),
            Quat::from_rotation_y(a),
            Vec3::new(0.27 + (i % 3) as f32 * 0.04, 0.11, 0.20 + (i % 2) as f32 * 0.05),
            None,
        );
    }

    // Teardrop flame shells: broad orange outer tongues, tighter yellow cores.
    let flame_core = materials.add(StandardMaterial {
        base_color: Color::srgb(1.0, 0.84, 0.38),
        unlit: true,
        cull_mode: None,
        ..default()
    });
    let flame_mesh = meshes.add(flame_mesh());
    for (i, (dx, dy, dz, sx, sy, sz)) in [
        (0.0f32, 0.24f32, 0.0f32, 0.62f32, 1.34f32, 0.62f32),
        (0.23, 0.22, 0.10, 0.40, 0.94, 0.40),
        (-0.23, 0.22, -0.10, 0.38, 0.88, 0.38),
        (0.05, 0.25, 0.02, 0.30, 0.86, 0.30),
        (0.20, 0.22, 0.08, 0.20, 0.58, 0.20),
        (-0.18, 0.22, -0.06, 0.18, 0.52, 0.18),
    ]
    .into_iter()
    .enumerate()
    {
        let base = center + Vec3::new(dx, dy, dz);
        let base_scale = Vec3::new(sx, sy, sz);
        let flame = commands
            .spawn((
                Mesh3d(flame_mesh.clone()),
                MeshMaterial3d(if i < 3 {
                    mats.flame.clone()
                } else {
                    flame_core.clone()
                }),
                Transform {
                    translation: base,
                    scale: base_scale,
                    ..default()
                },
                Visibility::Visible,
                NotShadowCaster,
                Flame {
                    base,
                    base_scale,
                    phase: i as f32 * 1.37,
                },
            ))
            .id();
        commands.entity(root).add_child(flame);
    }
    let light = commands
        .spawn((
            PointLight {
                intensity: 180_000.0,
                range: 14.5,
                color: Color::srgb(1.0, 0.40, 0.11),
                shadows_enabled: false,
                ..default()
            },
            Transform::from_translation(center + Vec3::new(0.0, 0.95, 0.0)),
            FireLight,
        ))
        .id();
    commands.entity(root).add_child(light);
    collisions.add_circle(FIRE_X, FIRE_Z, 1.35, gy - 0.2, gy + 1.0);
}

// -----------------------------------------------------------------------------
// Adventure Time home content
// -----------------------------------------------------------------------------

fn add_bmo(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
) {
    let teal = solid(materials, Color::srgb(0.06, 0.58, 0.57), 0.55);
    let teal_light = solid(materials, Color::srgb(0.15, 0.72, 0.68), 0.5);
    let dark = solid(materials, Color::srgb(0.018, 0.035, 0.035), 0.45);
    let screen = glow(
        materials,
        Color::srgb(0.03, 0.22, 0.27),
        LinearRgba::new(0.35, 2.0, 2.3, 1.0),
        0.22,
    );
    let base = Vec3::new(DECK_X1 - 1.05, deck_y() + 0.62, DECK_Z1 - 0.86);

    add_box(
        commands, meshes, root, &teal,
        Vec3::new(0.42, 0.48, 0.28),
        base + Vec3::new(0.0, 0.24, 0.0),
        Quat::IDENTITY, 0.8,
    );
    add_box(
        commands, meshes, root, &dark,
        Vec3::new(0.35, 0.30, 0.035),
        base + Vec3::new(0.0, 0.31, 0.15),
        Quat::IDENTITY, 0.8,
    );
    add_box(
        commands, meshes, root, &screen,
        Vec3::new(0.29, 0.24, 0.022),
        base + Vec3::new(0.0, 0.31, 0.172),
        Quat::IDENTITY, 1.0,
    );
    for x in [-0.075f32, 0.075] {
        let eye = add_box(
            commands, meshes, root, &dark,
            Vec3::new(0.042, 0.06, 0.02),
            base + Vec3::new(x, 0.355, 0.186),
            Quat::IDENTITY, 0.8,
        );
        commands.entity(eye).insert((BmoFace, Visibility::Visible));
    }
    add_box(
        commands, meshes, root, &dark,
        Vec3::new(0.11, 0.024, 0.02),
        base + Vec3::new(0.0, 0.265, 0.186),
        Quat::IDENTITY, 0.8,
    );
    // stubby feet
    for x in [-0.13f32, 0.13] {
        add_box(
            commands, meshes, root, &dark,
            Vec3::new(0.14, 0.05, 0.19),
            base + Vec3::new(x, 0.025, 0.04),
            Quat::IDENTITY, 0.8,
        );
    }
    add_unit_cyl(
        commands, unit_cylinder, root, &teal_light,
        base + Vec3::new(0.03, 0.65, -0.02),
        Quat::from_rotation_z(0.16),
        Vec3::new(0.045, 0.22, 0.045),
        None,
    );
    add_unit_cyl(
        commands, unit_sphere, root, &teal_light,
        base + Vec3::new(0.0, 0.77, -0.02),
        Quat::IDENTITY,
        Vec3::new(0.09, 0.09, 0.09),
        None,
    );
    let light = commands
        .spawn((
            PointLight {
                color: Color::srgb(0.25, 0.8, 0.95),
                intensity: 7_000.0,
                range: 3.2,
                shadows_enabled: false,
                ..default()
            },
            Transform::from_xyz(base.x, base.y + 0.36, base.z + 0.45),
        ))
        .id();
    commands.entity(root).add_child(light);
}

fn add_finn_gear(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
    wall_face_z: f32,
    outward: f32,
) {
    let white = solid(materials, Color::srgb(0.94, 0.92, 0.85), 0.92);
    let ink = solid(materials, Color::srgb(0.035, 0.03, 0.025), 0.6);
    let bag = solid(materials, Color::srgb(0.20, 0.48, 0.27), 0.88);
    let bag_dark = solid(materials, Color::srgb(0.10, 0.28, 0.15), 0.9);
    let leather = solid(materials, Color::srgb(0.28, 0.17, 0.09), 0.85);
    let deck = deck_y();
    let door_left = DOOR_X - DOOR_W * 0.5 - 0.02;
    let x_a = CABIN_X0 + 0.38;
    let x_b = door_left - 0.25;
    let rail_y = deck + 1.92;
    let wall_z = wall_face_z + outward * 0.14;
    add_box(
        commands, meshes, root, &mats.deck,
        Vec3::new(x_b - x_a, 0.08, 0.08),
        Vec3::new((x_a + x_b) * 0.5, rail_y, wall_z),
        Quat::IDENTITY, 0.6,
    );
    let peg_a = x_a + 0.18;
    let peg_b = x_b - 0.18;
    for px in [peg_a, peg_b] {
        add_unit_cyl(
            commands, unit_cylinder, root, &mats.deck,
            Vec3::new(px, rail_y, wall_z + outward * 0.10),
            Quat::from_rotation_x(PI * 0.5),
            Vec3::new(0.055, 0.18, 0.055),
            None,
        );
    }

    // Finn's white hat with two bear ears and a face opening.
    let hat_c = Vec3::new(peg_a, deck + 1.58, wall_face_z + outward * 0.36);
    add_unit_cyl(
        commands, unit_sphere, root, &white, hat_c,
        Quat::from_rotation_z(0.08),
        Vec3::new(0.42, 0.30, 0.34),
        None,
    );
    for dx in [-0.11f32, 0.11] {
        add_unit_cyl(
            commands, unit_sphere, root, &white,
            hat_c + Vec3::new(dx, 0.17, 0.0),
            Quat::IDENTITY,
            Vec3::new(0.14, 0.18, 0.15),
            None,
        );
    }
    add_unit_cyl(
        commands, unit_sphere, root, &ink,
        hat_c + Vec3::new(0.0, -0.01, outward * 0.165),
        Quat::IDENTITY,
        Vec3::new(0.19, 0.13, 0.035),
        None,
    );
    add_cyl_between(
        commands, unit_cylinder, root, &leather,
        Vec3::new(peg_a, rail_y, wall_z + outward * 0.12),
        Vec3::new(peg_a, deck + 1.78, wall_face_z + outward * 0.35),
        0.012, None,
    );

    // Jake-green backpack with flap, pocket and shoulder straps.
    let bag_c = Vec3::new(peg_b, deck + 1.43, wall_face_z + outward * 0.36);
    add_unit_cyl(
        commands, unit_sphere, root, &bag, bag_c,
        Quat::from_rotation_z(-0.06),
        Vec3::new(0.38, 0.44, 0.28),
        None,
    );
    add_box(
        commands, meshes, root, &bag_dark,
        Vec3::new(0.28, 0.15, 0.035),
        bag_c + Vec3::new(0.0, 0.12, outward * 0.145),
        Quat::IDENTITY, 0.8,
    );
    add_box(
        commands, meshes, root, &bag_dark,
        Vec3::new(0.20, 0.12, 0.045),
        bag_c + Vec3::new(0.0, -0.08, outward * 0.145),
        Quat::IDENTITY, 0.8,
    );
    for dx in [-0.09f32, 0.09] {
        add_cyl_between(
            commands, unit_cylinder, root, &leather,
            Vec3::new(peg_b + dx, rail_y, wall_z + outward * 0.12),
            Vec3::new(peg_b + dx * 0.8, deck + 1.64, wall_face_z + outward * 0.34),
            0.012, None,
        );
    }
}

fn add_tree_trunks_pie(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
) {
    let plate = solid(materials, Color::srgb(0.91, 0.88, 0.80), 0.55);
    let crust = solid(materials, Color::srgb(0.79, 0.53, 0.24), 0.86);
    let filling = solid(materials, Color::srgb(0.52, 0.16, 0.12), 0.68);
    let apple = solid(materials, Color::srgb(0.72, 0.14, 0.08), 0.55);
    let base = Vec3::new(DECK_X0 + 0.88, deck_y() + 0.775, DECK_Z1 - 0.9);

    add_unit_cyl(
        commands, unit_cylinder, root, &plate,
        base + Vec3::new(0.0, 0.012, 0.0),
        Quat::IDENTITY,
        Vec3::new(0.46, 0.025, 0.46),
        None,
    );
    add_unit_cyl(
        commands, unit_cylinder, root, &crust,
        base + Vec3::new(0.0, 0.065, 0.0),
        Quat::IDENTITY,
        Vec3::new(0.36, 0.07, 0.36),
        None,
    );
    add_unit_cyl(
        commands, unit_cylinder, root, &filling,
        base + Vec3::new(0.0, 0.105, 0.0),
        Quat::IDENTITY,
        Vec3::new(0.30, 0.025, 0.30),
        None,
    );
    for i in [-0.10f32, 0.0, 0.10] {
        add_box(
            commands, meshes, root, &crust,
            Vec3::new(0.31, 0.012, 0.032),
            base + Vec3::new(0.0, 0.125, i),
            Quat::from_rotation_y(0.0), 0.8,
        );
        add_box(
            commands, meshes, root, &crust,
            Vec3::new(0.032, 0.012, 0.31),
            base + Vec3::new(i, 0.128, 0.0),
            Quat::from_rotation_y(0.0), 0.8,
        );
    }
    for (dx, dz) in [(0.29, 0.06f32), (-0.29, 0.05)] {
        add_unit_cyl(
            commands, unit_sphere, root, &apple,
            base + Vec3::new(dx, 0.055, dz),
            Quat::IDENTITY,
            Vec3::new(0.11, 0.11, 0.11),
            None,
        );
    }
}

fn add_enchiridion(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    base: Vec3,
) {
    let cover = solid(materials, Color::srgb(0.30, 0.12, 0.43), 0.62);
    let gold = solid(materials, Color::srgb(0.84, 0.64, 0.20), 0.34);
    let pages = solid(materials, Color::srgb(0.88, 0.82, 0.66), 0.9);
    let ribbon = solid(materials, Color::srgb(0.58, 0.10, 0.09), 0.8);
    let tilt = Quat::from_rotation_z(-0.09) * Quat::from_rotation_x(-0.10);
    let center = base + Vec3::new(0.0, 0.21, 0.0);
    add_box(
        commands, meshes, root, &cover,
        Vec3::new(0.32, 0.42, 0.075),
        center, tilt, 0.9,
    );
    add_box(
        commands, meshes, root, &pages,
        Vec3::new(0.29, 0.385, 0.065),
        center + Vec3::new(0.004, 0.0, 0.004), tilt, 0.9,
    );
    add_box(
        commands, meshes, root, &gold,
        Vec3::new(0.050, 0.40, 0.085),
        center + Vec3::new(-0.145, 0.0, 0.0), tilt, 0.9,
    );
    for dy in [-0.185f32, 0.185] {
        add_box(
            commands, meshes, root, &gold,
            Vec3::new(0.31, 0.028, 0.085),
            center + Vec3::new(0.0, dy, 0.0), tilt, 0.9,
        );
    }
    // Gold diamond emblem on the front cover.
    add_box(
        commands, meshes, root, &gold,
        Vec3::new(0.12, 0.12, 0.02),
        center + Vec3::new(0.03, 0.045, 0.050),
        tilt * Quat::from_rotation_z(PI * 0.25), 0.9,
    );
    add_box(
        commands, meshes, root, &ribbon,
        Vec3::new(0.035, 0.22, 0.018),
        center + Vec3::new(0.02, -0.16, 0.047), tilt, 0.9,
    );
}

fn add_pancake_log(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    collisions: &mut CollisionWorld,
) {
    let gx = FIRE_X + 1.0;
    let gz = FIRE_Z + 1.7;
    let gy = terrain_height(gx, gz);
    let y = gy + 0.30;
    let cut = solid(materials, Color::srgb(0.74, 0.56, 0.34), 0.85);
    let plate = solid(materials, Color::srgb(0.91, 0.89, 0.82), 0.55);
    let cake = solid(materials, Color::srgb(0.76, 0.55, 0.28), 0.82);
    let syrup = solid(materials, Color::srgb(0.48, 0.24, 0.08), 0.45);
    let bacon = solid(materials, Color::srgb(0.55, 0.14, 0.09), 0.7);
    let butter = solid(materials, Color::srgb(0.95, 0.80, 0.32), 0.6);
    let coffee = solid(materials, Color::srgb(0.16, 0.09, 0.05), 0.45);
    let mug = solid(materials, Color::srgb(0.93, 0.71, 0.20), 0.55);
    let mug_band = solid(materials, Color::srgb(0.43, 0.25, 0.08), 0.62);

    add_cyl_between(
        commands, unit_cylinder, root, &mats.bark_cyl,
        Vec3::new(gx - 0.75, y, gz),
        Vec3::new(gx + 0.75, y, gz),
        0.28, None,
    );
    for dx in [-0.755f32, 0.755] {
        add_unit_cyl(
            commands, unit_cylinder, root, &cut,
            Vec3::new(gx + dx, y, gz),
            Quat::from_rotation_z(PI * 0.5),
            Vec3::new(0.56, 0.035, 0.56),
            None,
        );
    }
    collisions.add_circle(gx, gz, 0.55, gy, gy + 0.85);

    let food_y = y + 0.30;
    add_unit_cyl(
        commands, unit_cylinder, root, &plate,
        Vec3::new(gx, food_y + 0.015, gz),
        Quat::IDENTITY,
        Vec3::new(0.48, 0.03, 0.48),
        None,
    );
    for (i, dy) in [0.06f32, 0.086, 0.112].iter().enumerate() {
        add_unit_cyl(
            commands, unit_cylinder, root, &cake,
            Vec3::new(gx + (i as f32 - 1.0) * 0.008, food_y + dy, gz),
            Quat::IDENTITY,
            Vec3::new(0.26, 0.025, 0.26),
            None,
        );
    }
    add_box(
        commands, meshes, root, &syrup,
        Vec3::new(0.15, 0.018, 0.12),
        Vec3::new(gx + 0.01, food_y + 0.13, gz),
        Quat::IDENTITY, 0.8,
    );
    add_box(
        commands, meshes, root, &butter,
        Vec3::new(0.055, 0.035, 0.055),
        Vec3::new(gx - 0.01, food_y + 0.155, gz),
        Quat::from_rotation_y(0.3), 0.8,
    );
    for (i, (rx, rz)) in [(-0.045, 0.03), (0.02, -0.04), (0.06, 0.02)].iter().enumerate() {
        add_box(
            commands, meshes, root, &bacon,
            Vec3::new(0.26, 0.018, 0.035),
            Vec3::new(gx + (i as f32 - 1.0) * 0.035, food_y + 0.142, gz + *rz),
            Quat::from_rotation_y(*rx), 0.8,
        );
    }
    // Jake-yellow coffee mug
    add_unit_cyl(
        commands, unit_cylinder, root, &mug,
        Vec3::new(gx - 0.50, food_y + 0.07, gz),
        Quat::IDENTITY,
        Vec3::new(0.12, 0.12, 0.12),
        None,
    );
    add_unit_cyl(
        commands, unit_cylinder, root, &mug_band,
        Vec3::new(gx - 0.50, food_y + 0.118, gz),
        Quat::IDENTITY,
        Vec3::new(0.126, 0.022, 0.126),
        None,
    );
    add_unit_cyl(
        commands, unit_cylinder, root, &coffee,
        Vec3::new(gx - 0.50, food_y + 0.132, gz),
        Quat::IDENTITY,
        Vec3::new(0.095, 0.012, 0.095),
        None,
    );
}

fn add_big_wildflower(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    material: &Handle<StandardMaterial>,
    centre_material: &Handle<StandardMaterial>,
    stem_material: &Handle<StandardMaterial>,
    x: f32,
    z: f32,
    height: f32,
) {
    let gy = terrain_height(x, z);
    add_unit_cyl(
        commands,
        &meshes.add(Cylinder::new(0.5, 1.0)),
        root,
        stem_material,
        Vec3::new(x, gy + height * 0.5, z),
        Quat::IDENTITY,
        Vec3::new(0.045, height, 0.045),
        None,
    );
    let head = gy + height + 0.02;
    for i in 0..6 {
        let a = i as f32 / 6.0 * TAU;
        add_unit_cyl(
            commands,
            &meshes.add(Sphere::new(0.5).mesh().uv(16, 10)),
            root,
            material,
            Vec3::new(x + a.cos() * 0.18, head, z + a.sin() * 0.18),
            Quat::from_rotation_y(a),
            Vec3::new(0.26, 0.085, 0.17),
            None,
        );
    }
    add_unit_cyl(
        commands,
        &meshes.add(Sphere::new(0.5).mesh().uv(16, 10)),
        root,
        centre_material,
        Vec3::new(x, head + 0.035, z),
        Quat::IDENTITY,
        Vec3::new(0.18, 0.13, 0.18),
        None,
    );
    // two leaves on the stem
    for (side, y_off) in [(-1.0f32, 0.34), (1.0, 0.54)] {
        add_unit_cyl(
            commands,
            &meshes.add(Sphere::new(0.5).mesh().uv(12, 8)),
            root,
            stem_material,
            Vec3::new(x + side * 0.13, gy + height * y_off, z + 0.03),
            Quat::from_rotation_z(side * 0.55),
            Vec3::new(0.30, 0.055, 0.14),
            None,
        );
    }
}

fn add_adventure_dressing(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
    collisions: &mut CollisionWorld,
) {
    let quilt_cream = solid(materials, Color::srgb(0.93, 0.86, 0.68), 0.96);
    let quilt_pink = solid(materials, Color::srgb(0.80, 0.34, 0.43), 0.95);
    let quilt_blue = solid(materials, Color::srgb(0.27, 0.49, 0.58), 0.95);
    let quilt_gold = solid(materials, Color::srgb(0.86, 0.66, 0.31), 0.95);
    let flower_pink = solid(materials, Color::srgb(0.94, 0.48, 0.62), 0.78);
    let flower_blue = solid(materials, Color::srgb(0.40, 0.62, 0.80), 0.78);
    let flower_gold = solid(materials, Color::srgb(0.96, 0.76, 0.32), 0.78);
    let flower_white = solid(materials, Color::srgb(0.95, 0.91, 0.82), 0.82);
    let stem_green = solid(materials, Color::srgb(0.24, 0.42, 0.16), 0.9);
    let basket_weave = solid(materials, Color::srgb(0.46, 0.30, 0.15), 0.92);
    let basket_dark = solid(materials, Color::srgb(0.26, 0.16, 0.08), 0.92);
    let apple_red = solid(materials, Color::srgb(0.62, 0.09, 0.08), 0.55);
    let bread = solid(materials, Color::srgb(0.77, 0.53, 0.27), 0.9);
    let tortilla = solid(materials, Color::srgb(0.88, 0.72, 0.44), 0.9);
    let burrito_green = solid(materials, Color::srgb(0.28, 0.48, 0.18), 0.8);
    let burrito_red = solid(materials, Color::srgb(0.66, 0.16, 0.11), 0.72);
    let burrito_yellow = solid(materials, Color::srgb(0.90, 0.72, 0.24), 0.72);
    let porcelain = solid(materials, Color::srgb(0.91, 0.88, 0.80), 0.42);
    let dark_paint = solid(materials, Color::srgb(0.08, 0.06, 0.05), 0.55);
    let brass = materials.add(StandardMaterial {
        base_color: Color::srgb(0.73, 0.52, 0.20),
        perceptual_roughness: 0.30,
        metallic: 0.78,
        ..default()
    });
    let jar_glass = materials.add(StandardMaterial {
        base_color: Color::srgba(0.58, 0.82, 0.79, 0.42),
        emissive: LinearRgba::new(0.03, 0.10, 0.09, 1.0),
        alpha_mode: AlphaMode::Blend,
        perceptual_roughness: 0.08,
        ..default()
    });

    // -------------------------------------------------------------------------
    // The meadow: quilt, basket, gramophone, maypole, and giant wildflowers.
    // -------------------------------------------------------------------------
    let qx = 16.55;
    let qz = 13.20;
    let qrot = Quat::from_rotation_y(-0.08);
    let qg = terrain_height(qx - 1.5, qz - 1.0)
        .max(terrain_height(qx + 1.5, qz - 1.0))
        .max(terrain_height(qx - 1.5, qz + 1.0))
        .max(terrain_height(qx + 1.5, qz + 1.0));
    let quilt_y = qg + 0.045;
    let qpoint = |lx: f32, lz: f32| -> Vec3 {
        Vec3::new(qx, quilt_y, qz) + qrot * Vec3::new(lx, 0.0, lz)
    };

    add_box(
        commands,
        meshes,
        root,
        &quilt_cream,
        Vec3::new(3.35, 0.045, 2.30),
        Vec3::new(qx, quilt_y, qz),
        qrot,
        1.0,
    );
    let patch_colours = [
        quilt_pink.clone(),
        quilt_cream.clone(),
        quilt_blue.clone(),
        quilt_gold.clone(),
        mats.cloth[3].clone(),
    ];
    for row in 0..3 {
        for col in 0..5 {
            let lx = -1.24 + col as f32 * 0.62;
            let lz = -0.69 + row as f32 * 0.69;
            let p = qpoint(lx, lz);
            add_box(
                commands,
                meshes,
                root,
                &patch_colours[(row * 2 + col) % patch_colours.len()],
                Vec3::new(0.57, 0.022, 0.63),
                Vec3::new(p.x, p.y + 0.018, p.z),
                qrot,
                1.0,
            );
        }
    }
    // A cream fringe line around the quilt edge.
    for (lx, lz, sx, sz) in [
        (0.0, 1.17, 3.4, 0.05),
        (0.0, -1.17, 3.4, 0.05),
        (1.70, 0.0, 0.05, 2.4),
        (-1.70, 0.0, 0.05, 2.4),
    ] {
        let p = qpoint(lx, lz);
        add_box(
            commands,
            meshes,
            root,
            &porcelain,
            Vec3::new(sx, 0.025, sz),
            Vec3::new(p.x, p.y + 0.01, p.z),
            qrot,
            1.0,
        );
    }

    // Woven picnic basket, apples, and a loaf.
    let basket = qpoint(1.05, 0.62);
    let bgy = terrain_height(basket.x, basket.z) + 0.045;
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &basket_weave,
        Vec3::new(basket.x, bgy + 0.19, basket.z),
        Quat::IDENTITY,
        Vec3::new(0.48, 0.38, 0.40),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &basket_dark,
        Vec3::new(basket.x, bgy + 0.34, basket.z),
        Quat::IDENTITY,
        Vec3::new(0.52, 0.055, 0.44),
        None,
    );
    for (dx, dz) in [(-0.08f32, 0.02), (0.10, 0.08), (0.02, -0.10)] {
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &apple_red,
            Vec3::new(basket.x + dx, bgy + 0.42, basket.z + dz),
            Quat::IDENTITY,
            Vec3::new(0.16, 0.16, 0.16),
            None,
        );
    }
    for side in [-1.0f32, 1.0] {
        add_cyl_between(
            commands,
            unit_cylinder,
            root,
            &basket_dark,
            Vec3::new(basket.x + side * 0.22, bgy + 0.35, basket.z),
            Vec3::new(basket.x + side * 0.18, bgy + 0.72, basket.z),
            0.022,
            None,
        );
    }
    add_cyl_between(
        commands,
        unit_cylinder,
        root,
        &basket_dark,
        Vec3::new(basket.x - 0.18, bgy + 0.72, basket.z),
        Vec3::new(basket.x + 0.18, bgy + 0.72, basket.z),
        0.022,
        None,
    );
    collisions.add_circle(basket.x, basket.z, 0.36, bgy, bgy + 0.82);

    let bread_p = qpoint(0.40, 0.96);
    let bread_y = terrain_height(bread_p.x, bread_p.z) + 0.13;
    add_unit_cyl(
        commands,
        unit_sphere,
        root,
        &bread,
        Vec3::new(bread_p.x, bread_y, bread_p.z),
        Quat::from_rotation_y(0.35),
        Vec3::new(0.38, 0.22, 0.20),
        None,
    );
    for i in 0..3 {
        add_cyl_between(
            commands,
            unit_cylinder,
            root,
            &basket_dark,
            Vec3::new(bread_p.x - 0.10 + i as f32 * 0.10, bread_y + 0.10, bread_p.z - 0.04),
            Vec3::new(bread_p.x - 0.08 + i as f32 * 0.10, bread_y + 0.10, bread_p.z + 0.04),
            0.012,
            None,
        );
    }

    // Jake's Everything Burrito on a plate, next to the bread.
    let burrito = qpoint(0.08, 0.22);
    let by = terrain_height(burrito.x, burrito.z) + 0.085;
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &porcelain,
        Vec3::new(burrito.x, by, burrito.z),
        Quat::IDENTITY,
        Vec3::new(0.60, 0.045, 0.44),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &tortilla,
        Vec3::new(burrito.x, by + 0.12, burrito.z),
        Quat::from_rotation_z(std::f32::consts::FRAC_PI_2),
        Vec3::new(0.22, 0.52, 0.22),
        None,
    );
    for (dx, mat) in [
        (-0.245f32, &burrito_green),
        (-0.235, &burrito_red),
        (-0.225, &burrito_yellow),
        (0.245, &burrito_green),
        (0.235, &burrito_red),
    ] {
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            mat,
            Vec3::new(burrito.x + dx, by + 0.125 + (dx.abs() * 0.8), burrito.z + dx * 0.45),
            Quat::IDENTITY,
            Vec3::new(0.105, 0.09, 0.09),
            None,
        );
    }

    // Portable wind-up gramophone, with its horn aimed at the dancers.
    let gram = qpoint(-0.95, 0.55);
    let ggy = terrain_height(gram.x, gram.z) + 0.09;
    add_box(
        commands,
        meshes,
        root,
        &mats.deck,
        Vec3::new(0.55, 0.30, 0.44),
        Vec3::new(gram.x, ggy + 0.15, gram.z),
        qrot,
        0.8,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &dark_paint,
        Vec3::new(gram.x, ggy + 0.31, gram.z),
        Quat::IDENTITY,
        Vec3::new(0.42, 0.025, 0.35),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &brass,
        Vec3::new(gram.x + 0.37, ggy + 0.48, gram.z + 0.02),
        Quat::from_rotation_z(-0.68),
        Vec3::new(0.26, 0.28, 0.26),
        None,
    );
    let horn_mesh = meshes.add(Cone::new(0.27, 0.40));
    let horn = commands
        .spawn((
            Mesh3d(horn_mesh),
            MeshMaterial3d(brass.clone()),
            Transform::from_xyz(gram.x + 0.55, ggy + 0.65, gram.z + 0.02)
                .with_rotation(Quat::from_rotation_z(-1.05)),
        ))
        .id();
    commands.entity(root).add_child(horn);
    add_box(
        commands,
        meshes,
        root,
        &brass,
        Vec3::new(0.045, 0.10, 0.045),
        Vec3::new(gram.x - 0.34, ggy + 0.24, gram.z + 0.05),
        Quat::from_rotation_z(0.35),
        1.0,
    );
    collisions.add_circle(gram.x, gram.z, 0.34, ggy, ggy + 0.8);

    // A jar of cut wildflowers and a folded blanket on the quilt.
    let jar = qpoint(0.52, -0.68);
    let jgy = terrain_height(jar.x, jar.z) + 0.10;
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &jar_glass,
        Vec3::new(jar.x, jgy + 0.16, jar.z),
        Quat::IDENTITY,
        Vec3::new(0.24, 0.34, 0.24),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &brass,
        Vec3::new(jar.x, jgy + 0.35, jar.z),
        Quat::IDENTITY,
        Vec3::new(0.26, 0.055, 0.26),
        None,
    );
    for (dx, dz, h, petal) in [
        (-0.06f32, 0.0, 0.55, &flower_pink),
        (0.05, 0.04, 0.63, &flower_blue),
        (0.0, -0.05, 0.48, &flower_gold),
    ] {
        add_cyl_between(
            commands,
            unit_cylinder,
            root,
            &stem_green,
            Vec3::new(jar.x + dx * 0.4, jgy + 0.18, jar.z + dz * 0.4),
            Vec3::new(jar.x + dx, jgy + h, jar.z + dz),
            0.012,
            None,
        );
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            petal,
            Vec3::new(jar.x + dx, jgy + h, jar.z + dz),
            Quat::from_rotation_y(dx * 20.0),
            Vec3::new(0.15, 0.06, 0.12),
            None,
        );
    }
    let blanket = qpoint(-1.05, -0.80);
    let bly = terrain_height(blanket.x, blanket.z) + 0.09;
    for (i, mat) in [&quilt_pink, &quilt_gold, &quilt_cream].iter().enumerate() {
        add_box(
            commands,
            meshes,
            root,
            mat,
            Vec3::new(0.56, 0.055, 0.34),
            Vec3::new(
                blanket.x + i as f32 * 0.012,
                bly + i as f32 * 0.062,
                blanket.z,
            ),
            Quat::from_rotation_y(-0.25 + i as f32 * 0.05),
            1.0,
        );
    }

    // A maypole in the flowers behind the dancers.
    let pole_x = 15.0;
    let pole_z = 14.45;
    let pgy = terrain_height(pole_x, pole_z);
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.deck,
        Vec3::new(pole_x, pgy + 1.25, pole_z),
        Quat::IDENTITY,
        Vec3::new(0.13, 2.5, 0.13),
        None,
    );
    collisions.add_circle(pole_x, pole_z, 0.17, pgy, pgy + 2.5);
    let ribbon_mats = [
        &quilt_pink,
        &quilt_gold,
        &mats.cloth[2],
        &mats.cloth[3],
        &quilt_cream,
    ];
    for (i, mat) in ribbon_mats.iter().enumerate() {
        let a = i as f32 / ribbon_mats.len() as f32 * TAU + 0.4;
        let end = Vec3::new(
            pole_x + a.cos() * 1.06,
            pgy + 0.10,
            pole_z + a.sin() * 1.06,
        );
        add_cyl_between(
            commands,
            unit_cylinder,
            root,
            mat,
            Vec3::new(pole_x, pgy + 2.42, pole_z),
            end,
            0.024,
            None,
        );
    }
    for i in 0..8 {
        let a = i as f32 / 8.0 * TAU;
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            if i % 2 == 0 { &quilt_pink } else { &quilt_gold },
            Vec3::new(pole_x + a.cos() * 0.14, pgy + 2.53, pole_z + a.sin() * 0.14),
            Quat::from_rotation_y(a),
            Vec3::new(0.23, 0.09, 0.17),
            None,
        );
    }
    add_unit_cyl(
        commands,
        unit_sphere,
        root,
        &quilt_gold,
        Vec3::new(pole_x, pgy + 2.59, pole_z),
        Quat::IDENTITY,
        Vec3::new(0.20, 0.16, 0.20),
        None,
    );

    for (x, z, h, petal, centre) in [
        (13.6, 13.0, 1.05, &flower_pink, &flower_gold),
        (13.9, 15.2, 1.25, &flower_blue, &flower_white),
        (15.9, 15.35, 0.95, &flower_white, &flower_gold),
        (18.0, 15.0, 1.15, &flower_gold, &flower_pink),
        (18.9, 12.4, 0.90, &flower_blue, &flower_white),
        (17.2, 11.2, 1.10, &flower_pink, &flower_gold),
        (14.2, 11.45, 0.95, &flower_gold, &flower_pink),
    ] {
        add_big_wildflower(
            commands,
            meshes,
            root,
            petal,
            centre,
            &stem_green,
            x,
            z,
            h,
        );
    }
    // Loose petals scattered across the quilt.
    for (lx, lz, mat) in [
        (0.2f32, 0.1f32, &flower_pink),
        (-0.5, -0.4, &flower_gold),
        (0.9, -0.2, &flower_blue),
        (-0.2, 0.7, &flower_white),
        (0.6, 0.35, &flower_pink),
        (-1.2, 0.15, &flower_blue),
        (1.25, 0.05, &flower_gold),
        (0.15, -1.0, &flower_white),
    ] {
        let p = qpoint(lx, lz);
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            mat,
            Vec3::new(p.x, p.y + 0.035, p.z),
            Quat::from_rotation_y(lx * 3.0),
            Vec3::new(0.12, 0.022, 0.08),
            None,
        );
    }

    // -------------------------------------------------------------------------
    // The lookout nook: bench, folded blanket, mugs, wind chimes, telescope.
    // -------------------------------------------------------------------------
    let deck = deck_y();
    let bench_x = -24.95;
    let bench_z = -12.02;
    for (z_off, mat) in [
        (-0.16f32, &mats.deck),
        (-0.02, &mats.deck),
        (0.12, &mats.deck),
    ] {
        add_box(
            commands,
            meshes,
            root,
            mat,
            Vec3::new(1.36, 0.075, 0.115),
            Vec3::new(bench_x, deck + 0.43, bench_z + z_off),
            Quat::IDENTITY,
            0.7,
        );
    }
    for y_off in [0.66f32, 0.84, 1.02] {
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(1.36, 0.105, 0.065),
            Vec3::new(bench_x, deck + y_off, bench_z - 0.24),
            Quat::from_rotation_x(-0.08),
            0.7,
        );
    }
    for side in [-1.0f32, 1.0] {
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(0.105, 1.08, 0.10),
            Vec3::new(bench_x + side * 0.60, deck + 0.54, bench_z - 0.20),
            Quat::IDENTITY,
            0.7,
        );
        for z_off in [-0.14f32, 0.14] {
            add_box(
                commands,
                meshes,
                root,
                &mats.deck,
                Vec3::new(0.095, 0.43, 0.095),
                Vec3::new(bench_x + side * 0.58, deck + 0.215, bench_z + z_off),
                Quat::IDENTITY,
                0.7,
            );
        }
    }
    collisions.add_box(
        Vec3::new(bench_x - 0.70, deck, bench_z - 0.31),
        Vec3::new(bench_x + 0.70, deck + 1.16, bench_z + 0.20),
    );

    // Folded blanket on the left half of the bench.
    for (i, mat) in [&quilt_pink, &quilt_cream, &quilt_gold].iter().enumerate() {
        add_box(
            commands,
            meshes,
            root,
            mat,
            Vec3::new(0.52, 0.058, 0.33),
            Vec3::new(
                bench_x - 0.36,
                deck + 0.50 + i as f32 * 0.06,
                bench_z + 0.005,
            ),
            Quat::from_rotation_y(0.06 + i as f32 * 0.04),
            1.0,
        );
    }
    // Paired mugs and a little plate on the right half.
    for (dx, mat) in [(-0.05f32, &mats.cloth[2]), (0.16, &porcelain)] {
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            mat,
            Vec3::new(bench_x + 0.32 + dx, deck + 0.53, bench_z + 0.01),
            Quat::IDENTITY,
            Vec3::new(0.14, 0.17, 0.14),
            None,
        );
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            &dark_paint,
            Vec3::new(bench_x + 0.32 + dx, deck + 0.617, bench_z + 0.01),
            Quat::IDENTITY,
            Vec3::new(0.105, 0.012, 0.105),
            None,
        );
        add_box(
            commands,
            meshes,
            root,
            mat,
            Vec3::new(0.05, 0.11, 0.045),
            Vec3::new(bench_x + 0.32 + dx + 0.08, deck + 0.535, bench_z + 0.01),
            Quat::IDENTITY,
            1.0,
        );
    }
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &porcelain,
        Vec3::new(bench_x + 0.22, deck + 0.485, bench_z + 0.03),
        Quat::IDENTITY,
        Vec3::new(0.28, 0.03, 0.28),
        None,
    );
    for (dx, dz) in [(-0.06f32, 0.00), (0.01, 0.05), (0.06, -0.03)] {
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &apple_red,
            Vec3::new(bench_x + 0.22 + dx, deck + 0.525, bench_z + 0.03 + dz),
            Quat::IDENTITY,
            Vec3::new(0.075, 0.075, 0.075),
            None,
        );
    }

    // A little timber arch that carries the wind chimes.
    let arch_x = bench_x - 0.78;
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.deck,
        Vec3::new(arch_x, deck + 1.0, bench_z - 0.06),
        Quat::IDENTITY,
        Vec3::new(0.10, 2.0, 0.10),
        None,
    );
    add_box(
        commands,
        meshes,
        root,
        &mats.deck,
        Vec3::new(1.2, 0.085, 0.09),
        Vec3::new(arch_x + 0.58, deck + 2.03, bench_z - 0.06),
        Quat::IDENTITY,
        0.7,
    );
    collisions.add_circle(arch_x, bench_z - 0.06, 0.10, deck, deck + 2.0);
    add_box(
        commands,
        meshes,
        root,
        &mats.deck,
        Vec3::new(0.42, 0.045, 0.065),
        Vec3::new(bench_x, deck + 1.94, bench_z - 0.04),
        Quat::IDENTITY,
        0.8,
    );
    for (dx, len) in [(-0.15f32, 0.28), (0.0, 0.38), (0.15, 0.31)] {
        add_cyl_between(
            commands,
            unit_cylinder,
            root,
            &brass,
            Vec3::new(bench_x + dx, deck + 1.91, bench_z - 0.04),
            Vec3::new(bench_x + dx, deck + 1.91 - len, bench_z - 0.04),
            0.018,
            None,
        );
    }
    add_cyl_between(
        commands,
        unit_cylinder,
        root,
        &brass,
        Vec3::new(bench_x, deck + 1.90, bench_z - 0.04),
        Vec3::new(bench_x, deck + 1.70, bench_z - 0.04),
        0.008,
        None,
    );

    // A brass telescope on a short tripod in the corner.
    let tele_x = -23.72;
    let tele_z = -12.02;
    let apex = Vec3::new(tele_x, deck + 1.02, tele_z);
    for (dx, dz) in [(-0.20f32, 0.10), (0.20, 0.10), (0.0, -0.22)] {
        add_cyl_between(
            commands,
            unit_cylinder,
            root,
            &mats.deck,
            Vec3::new(tele_x + dx, deck + 0.02, tele_z + dz),
            apex,
            0.026,
            None,
        );
    }
    let tube_end = apex + Vec3::new(-0.58, 0.18, 0.10);
    add_cyl_between(
        commands,
        unit_cylinder,
        root,
        &brass,
        apex + Vec3::new(-0.12, 0.04, 0.02),
        tube_end,
        0.075,
        None,
    );
    add_cyl_between(
        commands,
        unit_cylinder,
        root,
        &dark_paint,
        apex + Vec3::new(-0.14, 0.04, 0.02),
        apex + Vec3::new(0.12, 0.02, 0.02),
        0.085,
        None,
    );
    collisions.add_circle(tele_x, tele_z, 0.24, deck, deck + 1.15);

    // -------------------------------------------------------------------------
    // The rope bridge: ribbons tied to the posts and bunting along the rail.
    // -------------------------------------------------------------------------
    for (i, post_x) in [-23.3f32, -16.8, -10.35].iter().enumerate() {
        for side in [-1.0f32, 1.0] {
            let z = BRIDGE_Z + side * (BRIDGE_HALF + 0.13);
            let mat = &ribbon_mats[i % ribbon_mats.len()];
            add_box(
                commands,
                meshes,
                root,
                mat,
                Vec3::new(0.055, 0.46, 0.016),
                Vec3::new(post_x + 0.05, deck + 0.91, z + side * 0.03),
                Quat::from_rotation_z(if i % 2 == 0 { 0.18 } else { -0.16 }),
                1.0,
            );
            add_unit_cyl(
                commands,
                unit_sphere,
                root,
                mat,
                Vec3::new(post_x + 0.02, deck + 1.14, z + side * 0.025),
                Quat::IDENTITY,
                Vec3::new(0.10, 0.09, 0.08),
                None,
            );
        }
    }
    for (i, x) in [-21.5f32, -19.6, -17.8, -15.9, -14.0, -12.2].iter().enumerate() {
        let z = BRIDGE_Z + BRIDGE_HALF + 0.16;
        add_box(
            commands,
            meshes,
            root,
            &ribbon_mats[(i + 2) % ribbon_mats.len()],
            Vec3::new(0.20, 0.26, 0.018),
            Vec3::new(*x, deck + 0.98 - (i % 2) as f32 * 0.05, z),
            Quat::from_rotation_x(0.10),
            1.0,
        );
    }

    // -------------------------------------------------------------------------
    // The fire clearing: an open guitar case, a folded blanket, and a spare mug.
    // -------------------------------------------------------------------------
    let case_x = 5.48;
    let case_z = 3.64;
    let cgy = terrain_height(case_x, case_z);
    add_box(
        commands,
        meshes,
        root,
        &basket_dark,
        Vec3::new(0.34, 0.92, 0.13),
        Vec3::new(case_x, cgy + 0.46, case_z),
        Quat::from_euler(EulerRot::XYZ, 0.15, 0.35, -0.28),
        0.8,
    );
    add_box(
        commands,
        meshes,
        root,
        &quilt_cream,
        Vec3::new(0.28, 0.80, 0.045),
        Vec3::new(case_x + 0.035, cgy + 0.47, case_z - 0.07),
        Quat::from_euler(EulerRot::XYZ, 0.15, 0.35, -0.28),
        0.8,
    );
    add_box(
        commands,
        meshes,
        root,
        &basket_dark,
        Vec3::new(0.16, 0.05, 0.08),
        Vec3::new(case_x - 0.02, cgy + 0.92, case_z),
        Quat::IDENTITY,
        1.0,
    );
    let log_x = 9.32;
    let log_z = 4.12;
    let log_y = terrain_height(log_x, log_z) + 0.60;
    for (i, mat) in [&quilt_cream, &quilt_pink].iter().enumerate() {
        add_box(
            commands,
            meshes,
            root,
            mat,
            Vec3::new(0.43, 0.045, 0.56),
            Vec3::new(log_x, log_y + i as f32 * 0.05, log_z),
            Quat::from_rotation_y(0.10 + i as f32 * 0.03),
            1.0,
        );
    }
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.cloth[2],
        Vec3::new(7.98, terrain_height(7.98, 4.0) + 0.66, 4.0),
        Quat::IDENTITY,
        Vec3::new(0.14, 0.17, 0.14),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &dark_paint,
        Vec3::new(7.98, terrain_height(7.98, 4.0) + 0.75, 4.0),
        Quat::IDENTITY,
        Vec3::new(0.105, 0.012, 0.105),
        None,
    );
    let _ = (unit_sphere, unit_cylinder);
}

fn add_tree_fort_details(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
    collisions: &mut CollisionWorld,
) {
    let deck = deck_y();
    let cream = solid(materials, Color::srgb(0.92, 0.86, 0.72), 0.92);
    let dark = solid(materials, Color::srgb(0.085, 0.06, 0.05), 0.6);
    let steel = materials.add(StandardMaterial {
        base_color: Color::srgb(0.76, 0.79, 0.82),
        metallic: 0.82,
        perceptual_roughness: 0.28,
        ..default()
    });
    let gold = materials.add(StandardMaterial {
        base_color: Color::srgb(0.87, 0.65, 0.22),
        metallic: 0.86,
        perceptual_roughness: 0.24,
        ..default()
    });
    let finn_blue = materials.add(StandardMaterial {
        base_color: Color::srgb(0.25, 0.50, 0.78),
        metallic: 0.74,
        perceptual_roughness: 0.22,
        emissive: LinearRgba::new(0.010, 0.028, 0.060, 1.0),
        ..default()
    });
    let finn_gem = materials.add(StandardMaterial {
        base_color: Color::srgb(0.20, 0.62, 0.88),
        metallic: 0.30,
        perceptual_roughness: 0.12,
        emissive: LinearRgba::new(0.04, 0.24, 0.36, 1.0),
        ..default()
    });
    let coop_wood = solid(materials, Color::srgb(0.53, 0.36, 0.20), 0.92);
    let coop_trim = solid(materials, Color::srgb(0.25, 0.15, 0.08), 0.9);
    let chicken_white = solid(materials, Color::srgb(0.94, 0.92, 0.84), 0.85);
    let chicken_red = solid(materials, Color::srgb(0.72, 0.12, 0.10), 0.7);
    let chicken_beak = solid(materials, Color::srgb(0.94, 0.64, 0.18), 0.7);
    let cyan = glow(
        materials,
        Color::srgb(0.05, 0.30, 0.32),
        LinearRgba::new(0.25, 1.5, 1.7, 1.0),
        0.3,
    );
    let gem_blue = materials.add(StandardMaterial {
        base_color: Color::srgb(0.10, 0.36, 0.62),
        metallic: 0.55,
        perceptual_roughness: 0.16,
        ..default()
    });
    let gem_pink = solid(materials, Color::srgb(0.88, 0.30, 0.50), 0.2);
    let _ = mats;

    // BMO's charging corner: a little deck dock, glowing ring and a cable.
    let dock = Vec3::new(-0.58, deck + 0.10, -6.95);
    add_box(
        commands,
        meshes,
        root,
        &dark,
        Vec3::new(0.34, 0.11, 0.27),
        dock,
        Quat::from_rotation_y(0.12),
        1.0,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &cyan,
        dock + Vec3::new(0.0, 0.065, 0.0),
        Quat::IDENTITY,
        Vec3::new(0.23, 0.025, 0.17),
        None,
    );
    for (a, b) in [
        (
            dock + Vec3::new(-0.08, 0.05, 0.10),
            Vec3::new(-0.80, deck + 0.26, -6.88),
        ),
        (
            Vec3::new(-0.80, deck + 0.26, -6.88),
            Vec3::new(-0.98, deck + 0.58, -6.76),
        ),
        (
            Vec3::new(-0.98, deck + 0.58, -6.76),
            Vec3::new(-1.18, deck + 0.82, -6.68),
        ),
    ] {
        add_cyl_between(commands, unit_cylinder, root, &dark, a, b, 0.018, None);
    }
    add_unit_cyl(
        commands,
        unit_sphere,
        root,
        &cyan,
        Vec3::new(-1.12, deck + 0.80, -6.69),
        Quat::IDENTITY,
        Vec3::new(0.055, 0.055, 0.055),
        None,
    );

    // Marceline's old carved "M" over the front door, a Tree Fort deep cut.
    let plaque = Vec3::new(DOOR_X, deck + 2.35, CABIN_Z1 + 0.052);
    add_box(
        commands,
        meshes,
        root,
        &coop_trim,
        Vec3::new(0.40, 0.27, 0.05),
        plaque,
        Quat::IDENTITY,
        0.8,
    );
    for side in [-1.0f32, 1.0] {
        add_box(
            commands,
            meshes,
            root,
            &cream,
            Vec3::new(0.035, 0.18, 0.025),
            plaque + Vec3::new(side * 0.085, 0.0, 0.036),
            Quat::IDENTITY,
            1.0,
        );
        add_box(
            commands,
            meshes,
            root,
            &cream,
            Vec3::new(0.033, 0.18, 0.025),
            plaque + Vec3::new(side * 0.040, 0.0, 0.037),
            Quat::from_rotation_z(side * 0.62),
            1.0,
        );
    }

    // Weapon rack on the porch, just left of the cabin.
    let rack_x = -7.45;
    let rack_z = -6.17;
    for side in [-1.0f32, 1.0] {
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(0.10, 1.30, 0.10),
            Vec3::new(rack_x + side * 0.58, deck + 0.65, rack_z),
            Quat::IDENTITY,
            0.7,
        );
    }
    add_box(
        commands,
        meshes,
        root,
        &mats.deck,
        Vec3::new(1.28, 0.10, 0.11),
        Vec3::new(rack_x, deck + 1.28, rack_z),
        Quat::IDENTITY,
        0.7,
    );
    add_box(
        commands,
        meshes,
        root,
        &mats.deck,
        Vec3::new(1.28, 0.08, 0.10),
        Vec3::new(rack_x, deck + 0.38, rack_z),
        Quat::IDENTITY,
        0.7,
    );
    for (dx, tilt, blade_mat) in [
        (-0.30f32, 0.10f32, &finn_blue),
        (0.02, -0.06, &steel),
        (0.31, 0.04, &steel),
    ] {
        let x = rack_x + dx;
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            &coop_trim,
            Vec3::new(x, deck + 0.98, rack_z - 0.07),
            Quat::from_rotation_z(tilt),
            Vec3::new(0.075, 0.28, 0.075),
            None,
        );
        add_box(
            commands,
            meshes,
            root,
            &gold,
            Vec3::new(0.28, 0.045, 0.07),
            Vec3::new(x, deck + 1.13, rack_z - 0.07),
            Quat::from_rotation_z(tilt),
            1.0,
        );
        add_box(
            commands,
            meshes,
            root,
            blade_mat,
            Vec3::new(0.065, 0.82, 0.025),
            Vec3::new(x - tilt * 0.22, deck + 1.56, rack_z - 0.07),
            Quat::from_rotation_z(tilt),
            1.0,
        );
        if dx < -0.1 {
            // Finn's sword: blue blade, gold guard, blue pommel gem.
            add_unit_cyl(
                commands,
                unit_sphere,
                root,
                &finn_gem,
                Vec3::new(x + tilt * 0.14, deck + 0.86, rack_z - 0.07),
                Quat::IDENTITY,
                Vec3::new(0.105, 0.105, 0.075),
                None,
            );
        }
    }
    // A small axe on the right end of the rack.
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &coop_trim,
        Vec3::new(rack_x + 0.48, deck + 0.78, rack_z - 0.07),
        Quat::from_rotation_z(-0.24),
        Vec3::new(0.07, 0.94, 0.07),
        None,
    );
    add_box(
        commands,
        meshes,
        root,
        &steel,
        Vec3::new(0.26, 0.22, 0.035),
        Vec3::new(rack_x + 0.57, deck + 1.18, rack_z - 0.07),
        Quat::from_rotation_z(-0.48),
        1.0,
    );
    collisions.add_box(
        Vec3::new(rack_x - 0.72, deck, rack_z - 0.22),
        Vec3::new(rack_x + 0.72, deck + 1.72, rack_z + 0.18),
    );

    // Rope ladder hanging from the front deck rail to the yard.
    let ladder_x = -9.05;
    let ladder_top_z = DECK_Z1 + 0.10;
    let ladder_bottom_z = DECK_Z1 + 0.42;
    let ladder_ground = terrain_height(ladder_x, ladder_bottom_z);
    for side in [-1.0f32, 1.0] {
        add_cyl_between(
            commands,
            unit_cylinder,
            root,
            &mats.rope,
            Vec3::new(ladder_x + side * 0.24, deck + 0.92, ladder_top_z),
            Vec3::new(ladder_x + side * 0.24, ladder_ground + 0.08, ladder_bottom_z),
            0.026,
            None,
        );
    }
    let rung_count = 11;
    for i in 0..rung_count {
        let t = (i as f32 + 0.7) / (rung_count as f32 + 0.3);
        let y = ladder_ground + 0.22 + t * (deck + 0.74 - ladder_ground - 0.22);
        let z = ladder_bottom_z + (ladder_top_z - ladder_bottom_z) * t;
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(0.56, 0.055, 0.085),
            Vec3::new(ladder_x, y, z),
            Quat::IDENTITY,
            0.8,
        );
    }

    // Treasure chest at the back-left of the deck.
    let chest = Vec3::new(-9.38, deck, -11.52);
    add_box(
        commands,
        meshes,
        root,
        &coop_wood,
        Vec3::new(0.86, 0.43, 0.50),
        chest + Vec3::new(0.0, 0.215, 0.0),
        Quat::IDENTITY,
        0.8,
    );
    add_box(
        commands,
        meshes,
        root,
        &coop_trim,
        Vec3::new(0.88, 0.055, 0.52),
        chest + Vec3::new(0.0, 0.43, 0.0),
        Quat::IDENTITY,
        0.8,
    );
    add_box(
        commands,
        meshes,
        root,
        &coop_wood,
        Vec3::new(0.88, 0.18, 0.52),
        chest + Vec3::new(0.0, 0.56, -0.05),
        Quat::from_rotation_x(-0.28),
        0.8,
    );
    add_box(
        commands,
        meshes,
        root,
        &gold,
        Vec3::new(0.12, 0.14, 0.055),
        chest + Vec3::new(0.0, 0.34, 0.27),
        Quat::IDENTITY,
        1.0,
    );
    add_box(
        commands,
        meshes,
        root,
        &gold,
        Vec3::new(0.88, 0.045, 0.52),
        chest + Vec3::new(0.0, 0.63, 0.02),
        Quat::IDENTITY,
        1.0,
    );
    for (i, (dx, dz, mat)) in [
        (-0.26f32, 0.42f32, &gold),
        (-0.12, 0.46, &gold),
        (0.04, 0.43, &gem_blue),
        (0.20, 0.45, &gold),
        (0.31, 0.40, &gem_pink),
        (0.10, 0.37, &gem_pink),
    ]
    .iter()
    .enumerate()
    {
        let p = chest + Vec3::new(*dx, 0.06 + (i % 3) as f32 * 0.035, *dz);
        if i % 3 == 0 {
            add_unit_cyl(
                commands,
                unit_sphere,
                root,
                mat,
                p,
                Quat::from_rotation_z(0.4),
                Vec3::new(0.13, 0.10, 0.13),
                None,
            );
        } else {
            add_box(
                commands,
                meshes,
                root,
                mat,
                Vec3::new(0.10, 0.055, 0.10),
                p,
                Quat::from_rotation_y(i as f32 * 0.8),
                1.0,
            );
        }
    }
    collisions.add_box(
        chest + Vec3::new(-0.46, 0.0, -0.29),
        chest + Vec3::new(0.47, 0.72, 0.30),
    );

    // Chicken coop in the yard: Lorraine's little house and two chickens.
    let cx = 3.1;
    let cz = -10.5;
    let cgy = terrain_height(cx, cz);
    add_box(
        commands,
        meshes,
        root,
        &mats.wall,
        Vec3::new(1.18, 0.86, 0.96),
        Vec3::new(cx, cgy + 0.50, cz),
        Quat::IDENTITY,
        0.75,
    );
    for side in [-1.0f32, 1.0] {
        add_box(
            commands,
            meshes,
            root,
            &coop_trim,
            Vec3::new(0.98, 0.075, 1.08),
            Vec3::new(cx + side * 0.29, cgy + 1.08, cz),
            Quat::from_rotation_z(-side * 0.50),
            0.8,
        );
        add_box(
            commands,
            meshes,
            root,
            &coop_trim,
            Vec3::new(0.075, 0.90, 0.10),
            Vec3::new(cx + side * 0.60, cgy + 0.50, cz + 0.46),
            Quat::IDENTITY,
            0.8,
        );
    }
    add_box(
        commands,
        meshes,
        root,
        &coop_trim,
        Vec3::new(1.30, 0.075, 0.10),
        Vec3::new(cx, cgy + 1.25, cz),
        Quat::IDENTITY,
        0.8,
    );
    add_box(
        commands,
        meshes,
        root,
        &dark,
        Vec3::new(0.30, 0.46, 0.03),
        Vec3::new(cx, cgy + 0.38, cz + 0.495),
        Quat::IDENTITY,
        1.0,
    );
    for dx in [-0.10f32, 0.0, 0.10] {
        add_box(
            commands,
            meshes,
            root,
            &coop_trim,
            Vec3::new(0.025, 0.40, 0.025),
            Vec3::new(cx + dx, cgy + 0.38, cz + 0.52),
            Quat::IDENTITY,
            1.0,
        );
    }
    add_box(
        commands,
        meshes,
        root,
        &mats.deck,
        Vec3::new(0.34, 0.055, 0.62),
        Vec3::new(cx, cgy + 0.28, cz + 0.80),
        Quat::from_rotation_x(0.72),
        0.8,
    );
    collisions.add_box(
        Vec3::new(cx - 0.70, cgy, cz - 0.56),
        Vec3::new(cx + 0.70, cgy + 1.33, cz + 1.10),
    );
    for (dx, dz, yaw, main_mat) in [
        (cx - 0.30f32, cz + 1.35f32, 0.35f32, &chicken_white),
        (cx + 0.28, cz + 1.05, -0.55, &chicken_white),
    ] {
        let y = terrain_height(dx, dz);
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            main_mat,
            Vec3::new(dx, y + 0.24, dz),
            Quat::from_rotation_y(yaw),
            Vec3::new(0.34, 0.30, 0.27),
            None,
        );
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            main_mat,
            Vec3::new(dx + yaw.sin() * 0.15, y + 0.44, dz + yaw.cos() * 0.15),
            Quat::from_rotation_y(yaw),
            Vec3::new(0.20, 0.20, 0.20),
            None,
        );
        for i in 0..3 {
            add_unit_cyl(
                commands,
                unit_sphere,
                root,
                &chicken_red,
                Vec3::new(
                    dx + yaw.sin() * 0.15,
                    y + 0.55 + i as f32 * 0.015,
                    dz + yaw.cos() * 0.15 - 0.02 + i as f32 * 0.018,
                ),
                Quat::IDENTITY,
                Vec3::new(0.075, 0.055, 0.065),
                None,
            );
        }
        add_box(
            commands,
            meshes,
            root,
            &chicken_beak,
            Vec3::new(0.07, 0.055, 0.13),
            Vec3::new(
                dx + yaw.sin() * 0.25,
                y + 0.44,
                dz + yaw.cos() * 0.25,
            ),
            Quat::from_rotation_y(yaw),
            1.0,
        );
    }

    // Well in the yard, north-west of the coop, with a bucket and little roof.
    let wx = -11.8;
    let wz = -5.4;
    let wgy = terrain_height(wx, wz);
    for i in 0..10 {
        let a = i as f32 / 10.0 * TAU;
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &mats.stone,
            Vec3::new(wx + a.cos() * 0.62, wgy + 0.26, wz + a.sin() * 0.62),
            Quat::from_rotation_y(a),
            Vec3::new(0.55, 0.40, 0.50),
            None,
        );
    }
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &dark,
        Vec3::new(wx, wgy + 0.21, wz),
        Quat::IDENTITY,
        Vec3::new(0.72, 0.06, 0.72),
        None,
    );
    for side in [-1.0f32, 1.0] {
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            &mats.deck,
            Vec3::new(wx + side * 0.55, wgy + 1.10, wz),
            Quat::IDENTITY,
            Vec3::new(0.12, 1.65, 0.12),
            None,
        );
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(0.86, 0.06, 0.92),
            Vec3::new(wx + side * 0.27, wgy + 2.02, wz),
            Quat::from_rotation_z(-side * 0.55),
            0.7,
        );
    }
    add_box(
        commands,
        meshes,
        root,
        &mats.deck,
        Vec3::new(1.30, 0.09, 0.10),
        Vec3::new(wx, wgy + 1.82, wz),
        Quat::IDENTITY,
        0.7,
    );
    add_cyl_between(
        commands,
        unit_cylinder,
        root,
        &mats.rope,
        Vec3::new(wx, wgy + 1.78, wz),
        Vec3::new(wx, wgy + 1.43, wz),
        0.018,
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.deck,
        Vec3::new(wx, wgy + 1.32, wz),
        Quat::IDENTITY,
        Vec3::new(0.28, 0.25, 0.28),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &dark,
        Vec3::new(wx, wgy + 1.36, wz),
        Quat::IDENTITY,
        Vec3::new(0.20, 0.04, 0.20),
        None,
    );
    collisions.add_circle(wx, wz, 0.88, wgy, wgy + 2.1);
}

fn pond_mesh(rings: usize, segments: usize, rx: f32, rz: f32) -> Mesh {
    let mut positions = Vec::with_capacity(1 + rings * segments);
    let mut normals = Vec::with_capacity(1 + rings * segments);
    let mut indices: Vec<u32> = Vec::new();
    positions.push([0.0, 0.0, 0.0]);
    normals.push([0.0, 1.0, 0.0]);
    for r in 1..=rings {
        let rad = r as f32 / rings as f32;
        for s in 0..segments {
            let a = s as f32 / segments as f32 * TAU;
            positions.push([a.cos() * rx * rad, 0.0, a.sin() * rz * rad]);
            normals.push([0.0, 1.0, 0.0]);
        }
    }
    for s in 0..segments {
        let s2 = (s + 1) % segments;
        indices.extend_from_slice(&[0, (1 + s2) as u32, (1 + s) as u32]);
    }
    for r in 0..rings - 1 {
        let inner = 1 + r * segments;
        let outer = 1 + (r + 1) * segments;
        for s in 0..segments {
            let s2 = (s + 1) % segments;
            indices.extend_from_slice(&[
                (inner + s) as u32,
                (outer + s) as u32,
                (inner + s2) as u32,
                (inner + s2) as u32,
                (outer + s) as u32,
                (outer + s2) as u32,
            ]);
        }
    }
    Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, normals)
    .with_inserted_indices(Indices::U32(indices))
}

fn add_pond(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
    collisions: &mut CollisionWorld,
) {
    let water_y = POND_LEVEL + 0.085;

    let water_material = materials.add(StandardMaterial {
        base_color: Color::srgba(0.12, 0.42, 0.45, 0.68),
        alpha_mode: AlphaMode::Blend,
        perceptual_roughness: 0.11,
        metallic: 0.05,
        emissive: LinearRgba::new(0.015, 0.072, 0.082, 1.0),
        cull_mode: None,
        ..default()
    });
    let water_mesh = meshes.add(pond_mesh(8, 40, POND_RX, POND_RZ));
    let water = commands
        .spawn((
            Mesh3d(water_mesh.clone()),
            MeshMaterial3d(water_material),
            Transform::from_xyz(POND_X, water_y, POND_Z),
            NotShadowCaster,
            PondWater {
                mesh: water_mesh,
                rings: 8,
                segments: 40,
                rx: POND_RX,
                rz: POND_RZ,
                phase: 0.0,
            },
        ))
        .id();
    commands.entity(root).add_child(water);

    let basin = solid(materials, Color::srgb(0.085, 0.14, 0.10), 0.96);
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &basin,
        Vec3::new(POND_X, POND_LEVEL + 0.025, POND_Z),
        Quat::IDENTITY,
        Vec3::new(POND_RX * 2.02, 0.09, POND_RZ * 2.02),
        None,
    );

    let lily = solid(materials, Color::srgb(0.34, 0.58, 0.24), 0.76);
    let lily_light = solid(materials, Color::srgb(0.48, 0.69, 0.30), 0.76);
    let lotus = solid(materials, Color::srgb(0.98, 0.68, 0.78), 0.72);
    let lotus_centre = solid(materials, Color::srgb(0.98, 0.82, 0.34), 0.7);
    let reed = solid(materials, Color::srgb(0.20, 0.36, 0.14), 0.9);
    let cattail = solid(materials, Color::srgb(0.30, 0.19, 0.10), 0.92);
    let frog = solid(materials, Color::srgb(0.34, 0.60, 0.22), 0.66);
    let frog_belly = solid(materials, Color::srgb(0.78, 0.82, 0.46), 0.74);
    let frog_eye = solid(materials, Color::srgb(0.96, 0.86, 0.42), 0.4);
    let koi = solid(materials, Color::srgb(0.93, 0.42, 0.17), 0.48);
    let koi_white = solid(materials, Color::srgb(0.95, 0.90, 0.80), 0.52);
    let koi_dark = solid(materials, Color::srgb(0.12, 0.08, 0.06), 0.5);
    let _ = lily_light;

    // Stone rim around the pond.
    let rim_count = 20;
    for i in 0..rim_count {
        let a = i as f32 / rim_count as f32 * TAU + 0.08;
        let wobble = 1.0 + ((i * 7) % 5) as f32 * 0.012;
        let x = POND_X + a.cos() * POND_RX * 1.03 * wobble;
        let z = POND_Z + a.sin() * POND_RZ * 1.03 * wobble;
        let gy = terrain_height(x, z);
        let big = if i % 3 == 0 { 1.12 } else { 0.9 };
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &mats.stone,
            Vec3::new(x, gy + 0.12, z),
            Quat::from_rotation_y(a),
            Vec3::new(0.62 * big, 0.34 * big, 0.52 * big),
            None,
        );
    }

    // Lily pads.
    for (dx, dz, sx, sz, rot, mat) in [
        (0.28f32, 0.18f32, 0.44f32, 0.36f32, 0.4f32, &lily),
        (-0.86, 0.34, 0.40, 0.34, -0.5, &lily_light),
        (0.92, -0.52, 0.42, 0.35, 0.8, &lily),
        (-0.50, -0.62, 0.38, 0.33, 0.2, &lily),
        (1.34, 0.34, 0.34, 0.30, -0.7, &lily_light),
        (-1.36, 0.08, 0.35, 0.30, 1.0, &lily),
        (0.08, -0.94, 0.32, 0.28, 0.5, &lily_light),
    ] {
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            mat,
            Vec3::new(POND_X + dx, water_y + 0.012, POND_Z + dz),
            Quat::from_rotation_y(rot),
            Vec3::new(sx, 0.022, sz),
            None,
        );
    }

    // Lotus on one pad.
    let lotus_pos = Vec3::new(POND_X + 0.92, water_y + 0.055, POND_Z - 0.52);
    for i in 0..6 {
        let a = i as f32 / 6.0 * TAU;
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &lotus,
            lotus_pos + Vec3::new(a.cos() * 0.085, 0.0, a.sin() * 0.085),
            Quat::from_rotation_y(-a),
            Vec3::new(0.16, 0.07, 0.11),
            None,
        );
    }
    add_unit_cyl(
        commands,
        unit_sphere,
        root,
        &lotus_centre,
        lotus_pos + Vec3::new(0.0, 0.035, 0.0),
        Quat::IDENTITY,
        Vec3::new(0.10, 0.08, 0.10),
        None,
    );

    // Loose petals drifting on the surface.
    let petal_pink = solid(materials, Color::srgb(0.96, 0.66, 0.76), 0.74);
    let petal_cream = solid(materials, Color::srgb(0.98, 0.90, 0.78), 0.74);
    for (dx, dz, rot, mat) in [
        (-0.10f32, 0.55f32, 0.4f32, &petal_pink),
        (0.62, -0.92, -0.5, &petal_cream),
        (1.72, 0.52, 1.0, &petal_pink),
        (-1.62, 0.72, 0.2, &petal_cream),
        (-0.92, -0.88, -0.8, &petal_pink),
        (0.32, 0.96, 1.4, &petal_cream),
        (1.42, -0.10, 0.1, &petal_pink),
    ] {
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            mat,
            Vec3::new(POND_X + dx, water_y + 0.024, POND_Z + dz),
            Quat::from_rotation_y(rot),
            Vec3::new(0.11, 0.018, 0.075),
            None,
        );
    }

    // Reeds and cattails in three clusters.
    for (cx, cz) in [(5.55, -11.95), (9.55, -12.05), (9.20, -14.55)] {
        let base_y = terrain_height(cx, cz);
        for (i, (dx, dz)) in [(-0.14f32, 0.06f32), (0.02, -0.10), (0.16, 0.05), (0.02, 0.12)]
            .iter()
            .enumerate()
        {
            let x = cx + dx;
            let z = cz + dz;
            let height = 0.88 + (i as f32 * 0.13) % 0.45;
            let top = Vec3::new(x + dx * 0.4, base_y + height, z + dz * 0.4);
            add_cyl_between(
                commands,
                unit_cylinder,
                root,
                &reed,
                Vec3::new(x, base_y - 0.02, z),
                top,
                0.018,
                None,
            );
            add_unit_cyl(
                commands,
                unit_cylinder,
                root,
                &cattail,
                top + Vec3::new(0.0, 0.08, 0.0),
                Quat::IDENTITY,
                Vec3::new(0.065, 0.22, 0.065),
                None,
            );
        }
    }

    // A frog on the left pad.
    let frog_p = Vec3::new(POND_X - 0.84, water_y + 0.10, POND_Z + 0.32);
    add_unit_cyl(
        commands,
        unit_sphere,
        root,
        &frog,
        frog_p,
        Quat::from_rotation_y(0.35),
        Vec3::new(0.34, 0.25, 0.30),
        None,
    );
    add_unit_cyl(
        commands,
        unit_sphere,
        root,
        &frog_belly,
        frog_p + Vec3::new(0.05, -0.075, 0.10),
        Quat::IDENTITY,
        Vec3::new(0.22, 0.12, 0.14),
        None,
    );
    for side in [-1.0f32, 1.0] {
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &frog_eye,
            frog_p + Vec3::new(side * 0.095, 0.115, 0.085),
            Quat::IDENTITY,
            Vec3::new(0.105, 0.10, 0.085),
            None,
        );
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &koi_dark,
            frog_p + Vec3::new(side * 0.095, 0.125, 0.12),
            Quat::IDENTITY,
            Vec3::new(0.042, 0.055, 0.035),
            None,
        );
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &frog,
            frog_p + Vec3::new(side * 0.21, -0.05, -0.07),
            Quat::IDENTITY,
            Vec3::new(0.16, 0.10, 0.20),
            None,
        );
    }

    // Two koi just under the surface.
    for (dx, dz, yaw, len) in [
        (-0.42f32, -0.42f32, 0.55f32, 0.44f32),
        (0.62, 0.26, -0.85, 0.38),
    ] {
        let p = Vec3::new(POND_X + dx, water_y - 0.015, POND_Z + dz);
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &koi,
            p,
            Quat::from_rotation_y(yaw),
            Vec3::new(len, 0.10, 0.17),
            None,
        );
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &koi_white,
            p + Vec3::new(dx * 0.04, 0.02, 0.0),
            Quat::from_rotation_y(yaw),
            Vec3::new(len * 0.45, 0.085, 0.12),
            None,
        );
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &koi,
            p + Vec3::new(yaw.cos() * len * 0.52, 0.0, -yaw.sin() * len * 0.52),
            Quat::from_rotation_y(yaw),
            Vec3::new(0.16, 0.06, 0.22),
            None,
        );
    }

    collisions.add_circle(
        POND_X,
        POND_Z,
        POND_RX + 0.08,
        POND_LEVEL - 1.0,
        POND_LEVEL + 1.2,
    );
}

/// Three far-off Ooo landmarks: the Candy Kingdom on the eastern ridge and the
/// Ice Kingdom's spires beyond the western valley. They are painted silhouettes
/// only; no new walkable land is added for them.
fn add_ooo_horizon(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
) {
    let candy_pink = solid(materials, Color::srgb(0.93, 0.56, 0.68), 0.8);
    let candy_cream = solid(materials, Color::srgb(0.97, 0.88, 0.73), 0.82);
    let candy_mint = solid(materials, Color::srgb(0.60, 0.85, 0.78), 0.82);
    let candy_berry = solid(materials, Color::srgb(0.60, 0.26, 0.50), 0.82);
    let ice_blue = solid(materials, Color::srgb(0.66, 0.82, 0.94), 0.35);
    let ice_white = solid(materials, Color::srgb(0.88, 0.95, 0.98), 0.30);
    let candy_glow = glow(
        materials,
        Color::srgb(0.95, 0.72, 0.34),
        LinearRgba::new(2.0, 1.25, 0.42, 1.0),
        0.4,
    );
    let ice_glow = glow(
        materials,
        Color::srgb(0.35, 0.62, 0.78),
        LinearRgba::new(0.35, 1.1, 1.6, 1.0),
        0.2,
    );

    // Candy Kingdom Ã¢â‚¬â€ candy-cane towers and gumdrop roofs, far to the east.
    let kx = 88.0;
    let kz = -28.0;
    let kg = terrain_height(kx, kz);
    for (dx, dz, radius, height, body_mat, roof_mat) in [
        (0.0f32, 0.0f32, 2.6f32, 12.0f32, &candy_pink, &candy_cream),
        (-7.0, 2.0, 1.7, 8.5, &candy_cream, &candy_pink),
        (6.4, 1.0, 1.9, 9.0, &candy_mint, &candy_pink),
        (-3.8, -5.4, 1.5, 7.0, &candy_pink, &candy_cream),
        (4.0, -5.0, 1.4, 6.4, &candy_cream, &candy_berry),
        (1.8, 5.4, 1.6, 7.2, &candy_berry, &candy_cream),
    ] {
        add_unit_cyl(
            commands,
            &meshes.add(Cylinder::new(0.5, 1.0)),
            root,
            body_mat,
            Vec3::new(kx + dx, kg + height * 0.5, kz + dz),
            Quat::IDENTITY,
            Vec3::new(radius * 2.0, height, radius * 2.0),
            None,
        );
        let roof = commands
            .spawn((
                Mesh3d(meshes.add(Cone::new(radius * 1.22, radius * 1.8))),
                MeshMaterial3d(roof_mat.clone()),
                Transform::from_xyz(kx + dx, kg + height + radius * 0.85, kz + dz),
            ))
            .id();
        commands.entity(root).add_child(roof);
        // a bright band around the tower
        add_unit_cyl(
            commands,
            &meshes.add(Cylinder::new(0.5, 1.0)),
            root,
            &candy_cream,
            Vec3::new(kx + dx, kg + height * 0.68, kz + dz),
            Quat::IDENTITY,
            Vec3::new(radius * 2.06, 0.36, radius * 2.06),
            None,
        );
    }
    // gumdrop dome over the central hall
    add_unit_cyl(
        commands,
        &meshes.add(Sphere::new(0.5).mesh().uv(24, 16)),
        root,
        &candy_berry,
        Vec3::new(kx - 1.5, kg + 3.6, kz + 3.0),
        Quat::IDENTITY,
        Vec3::new(4.6, 3.2, 4.6),
        None,
    );
    // a giant candy cane leaning against the castle
    let cane = commands
        .spawn((
            Mesh3d(meshes.add(Cylinder::new(0.16, 9.0))),
            MeshMaterial3d(candy_cream.clone()),
            Transform::from_xyz(kx + 9.2, kg + 4.3, kz + 4.8)
                .with_rotation(Quat::from_rotation_z(0.30)),
        ))
        .id();
    commands.entity(root).add_child(cane);
    for i in 0..5 {
        add_unit_cyl(
            commands,
            &meshes.add(Cylinder::new(0.18, 0.50)),
            root,
            &candy_pink,
            Vec3::new(
                kx + 9.2 - (i as f32 - 2.0) * 0.42,
                kg + 4.3 + (i as f32 - 2.0) * 1.25,
                kz + 4.8,
            ),
            Quat::from_rotation_z(0.30),
            Vec3::new(0.36, 0.7, 0.36),
            None,
        );
    }

    // Ice Kingdom Ã¢â‚¬â€ a cluster of pale spires across the western valley.
    // Glowing windows on the west/south faces, visible from the meadow.
    for (dx, dz, radius, height) in [
        (0.0f32, 0.0f32, 2.6f32, 12.0f32),
        (-7.0, 2.0, 1.7, 8.5),
        (6.4, 1.0, 1.9, 9.0),
        (-3.8, -5.4, 1.5, 7.0),
        (4.0, -5.0, 1.4, 6.4),
    ] {
        for (a, hf) in [(2.25f32, 0.42f32), (2.75, 0.62), (3.15, 0.36)] {
            let wx = kx + dx + a.cos() * radius * 1.02;
            let wz = kz + dz + a.sin() * radius * 1.02;
            add_unit_cyl(
                commands,
                &meshes.add(Sphere::new(0.5).mesh().uv(12, 8)),
                root,
                &candy_glow,
                Vec3::new(wx, kg + height * hf, wz),
                Quat::from_rotation_y(-a),
                Vec3::new(0.52, 0.72, 0.22),
                None,
            );
        }
    }
    // Lollipop trees around the walls.
    for (dx, dz, stick_h, radius, mat) in [
        (-10.5f32, 6.5f32, 5.2f32, 1.6f32, &candy_mint),
        (11.0, 8.0, 6.0, 1.9, &candy_pink),
        (-12.0, -2.0, 4.0, 1.3, &candy_cream),
        (13.0, -6.0, 4.8, 1.5, &candy_berry),
    ] {
        let gy = terrain_height(kx + dx, kz + dz);
        add_unit_cyl(
            commands,
            &meshes.add(Cylinder::new(0.5, 1.0)),
            root,
            &candy_cream,
            Vec3::new(kx + dx, gy + stick_h * 0.5, kz + dz),
            Quat::IDENTITY,
            Vec3::new(0.22, stick_h, 0.22),
            None,
        );
        add_unit_cyl(
            commands,
            &meshes.add(Sphere::new(0.5).mesh().uv(20, 14)),
            root,
            mat,
            Vec3::new(kx + dx, gy + stick_h + radius * 0.6, kz + dz),
            Quat::IDENTITY,
            Vec3::new(radius * 2.0, radius * 2.0, radius * 2.0),
            None,
        );
        add_unit_cyl(
            commands,
            &meshes.add(Sphere::new(0.5).mesh().uv(20, 14)),
            root,
            &candy_cream,
            Vec3::new(
                kx + dx + radius * 0.35,
                gy + stick_h + radius * 1.05,
                kz + dz + radius * 0.2,
            ),
            Quat::from_rotation_z(0.6),
            Vec3::new(radius * 1.7, 0.25, radius * 0.7),
            None,
        );
    }

    let ix = -102.0;
    let iz = -16.0;
    let ig = terrain_height(ix, iz);
    for (dx, dz, radius, height, mat) in [
        (0.0f32, 0.0f32, 2.4f32, 17.0f32, &ice_white),
        (-6.2, 2.8, 1.8, 12.0, &ice_blue),
        (5.3, 1.4, 2.0, 13.0, &ice_white),
        (-2.6, -5.0, 1.5, 9.0, &ice_blue),
        (3.0, -4.0, 1.4, 8.0, &ice_white),
        (8.0, -2.0, 1.2, 7.0, &ice_blue),
    ] {
        let body = commands
            .spawn((
                Mesh3d(meshes.add(Cone::new(radius, height))),
                MeshMaterial3d(mat.clone()),
                Transform::from_xyz(ix + dx, ig + height * 0.5, iz + dz),
            ))
            .id();
        commands.entity(root).add_child(body);
    }
    // A frozen arch, the Ice King's favourite silhouette.
    for side in [-1.0f32, 1.0] {
        let leg = commands
            .spawn((
                Mesh3d(meshes.add(Cylinder::new(0.55, 7.0))),
                MeshMaterial3d(ice_blue.clone()),
                Transform::from_xyz(ix + 2.8 + side * 2.1, ig + 3.5, iz + 7.5)
                    .with_rotation(Quat::from_rotation_z(side * 0.10)),
            ))
            .id();
        commands.entity(root).add_child(leg);
    }
    add_unit_cyl(
        commands,
        &meshes.add(Sphere::new(0.5).mesh().uv(20, 12)),
        root,
        &ice_white,
        Vec3::new(ix + 2.8, ig + 7.0, iz + 7.5),
        Quat::IDENTITY,
        Vec3::new(5.0, 2.0, 1.8),
        None,
    );
    // Cold-lit windows in the main spire.
    for (dx, dy, sx, sy) in [
        (-0.55f32, 5.2f32, 0.95f32, 1.5f32),
        (0.55, 6.9, 0.85, 1.4),
        (0.0, 8.7, 0.8, 1.3),
        (-0.25, 10.4, 0.62, 1.1),
    ] {
        add_unit_cyl(
            commands,
            &meshes.add(Sphere::new(0.5).mesh().uv(12, 8)),
            root,
            &ice_glow,
            Vec3::new(ix + dx, ig + dy, iz + 1.05),
            Quat::IDENTITY,
            Vec3::new(sx, sy, 0.35),
            None,
        );
    }
}

fn add_snail(
    commands: &mut Commands,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
) {
    let shell = solid(materials, Color::srgb(0.68, 0.33, 0.43), 0.72);
    let shell_light = solid(materials, Color::srgb(0.84, 0.58, 0.56), 0.72);
    let body = solid(materials, Color::srgb(0.68, 0.78, 0.42), 0.86);
    let ink = solid(materials, Color::srgb(0.035, 0.03, 0.025), 0.6);
    let start = Vec3::new(-4.15, 0.0, 6.65);
    let end = Vec3::new(-2.85, 0.0, 7.55);
    let snail_root = commands
        .spawn((
            Transform::from_xyz(start.x, terrain_height(start.x, start.z) + 0.02, start.z),
            Visibility::Visible,
            Snail {
                start,
                end,
                speed: 0.36,
                phase: 0.4,
            },
        ))
        .id();
    commands.entity(root).add_child(snail_root);

    add_unit_cyl(
        commands, unit_sphere, root, &body,
        Vec3::new(0.0, 0.09, 0.0),
        Quat::IDENTITY,
        Vec3::new(0.24, 0.16, 0.52),
        Some(snail_root),
    );
    add_unit_cyl(
        commands, unit_sphere, root, &shell,
        Vec3::new(0.0, 0.27, -0.05),
        Quat::IDENTITY,
        Vec3::new(0.32, 0.34, 0.30),
        Some(snail_root),
    );
    add_unit_cyl(
        commands, unit_sphere, root, &shell_light,
        Vec3::new(0.11, 0.30, -0.09),
        Quat::IDENTITY,
        Vec3::new(0.11, 0.13, 0.11),
        Some(snail_root),
    );
    add_unit_cyl(
        commands, unit_sphere, root, &body,
        Vec3::new(0.0, 0.15, 0.25),
        Quat::IDENTITY,
        Vec3::new(0.20, 0.18, 0.18),
        Some(snail_root),
    );
    for dx in [-0.055f32, 0.055] {
        add_unit_cyl(
            commands, unit_cylinder, root, &body,
            Vec3::new(dx, 0.31, 0.29),
            Quat::IDENTITY,
            Vec3::new(0.026, 0.18, 0.026),
            Some(snail_root),
        );
        add_unit_cyl(
            commands, unit_sphere, root, &ink,
            Vec3::new(dx, 0.41, 0.29),
            Quat::IDENTITY,
            Vec3::new(0.07, 0.07, 0.07),
            Some(snail_root),
        );
    }
}

fn bird_mesh() -> Mesh {
    let positions = vec![
        [-0.75, 0.03, 0.10],
        [0.0, 0.0, 0.28],
        [0.0, 0.0, -0.16],
        [0.0, 0.0, -0.16],
        [0.0, 0.0, 0.28],
        [0.75, 0.03, 0.10],
    ];
    Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, vec![[0.0, 1.0, 0.0]; 6])
    .with_inserted_indices(Indices::U32(vec![0, 1, 2, 3, 4, 5]))
}

fn add_birds(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
) {
    let bird = materials.add(StandardMaterial {
        base_color: Color::srgb(0.12, 0.075, 0.05),
        perceptual_roughness: 0.9,
        cull_mode: None,
        ..default()
    });
    let mesh = meshes.add(bird_mesh());
    let specs = [
        (Vec3::new(-5.0, 0.0, -6.0), 14.0, 12.0, 0.11, 0.0),
        (Vec3::new(-5.0, 0.0, -6.0), 18.0, 14.0, -0.085, 2.1),
        (Vec3::new(-5.0, 0.0, -6.0), 21.0, 16.0, 0.07, 4.0),
        (Vec3::new(-8.0, 0.0, -5.0), 10.0, 10.5, 0.15, 5.0),
    ];
    for (center, radius, height, speed, phase) in specs {
        let id = commands
            .spawn((
                Mesh3d(mesh.clone()),
                MeshMaterial3d(bird.clone()),
                Transform {
                    translation: Vec3::new(center.x + radius, height, center.z),
                    scale: Vec3::splat(0.55),
                    ..default()
                },
                Visibility::Visible,
                NotShadowCaster,
                Bird {
                    center,
                    radius,
                    height,
                    speed,
                    phase,
                },
            ))
            .id();
        commands.entity(root).add_child(id);
    }
}

fn butterfly_mesh() -> Mesh {
    let positions = vec![
        // left upper and lower wings
        [-0.02, 0.0, -0.06], [-0.30, 0.0, 0.08], [-0.06, 0.0, 0.13],
        [-0.02, 0.0, -0.06], [-0.22, 0.0, -0.22], [-0.08, 0.0, -0.20],
        // right upper and lower wings
        [0.02, 0.0, -0.06], [0.06, 0.0, 0.13], [0.30, 0.0, 0.08],
        [0.02, 0.0, -0.06], [0.08, 0.0, -0.20], [0.22, 0.0, -0.22],
    ];
    Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, vec![[0.0, 1.0, 0.0]; 12])
    .with_inserted_indices(Indices::U32(vec![
        0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11,
    ]))
}

fn add_butterflies(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
) {
    let mesh = meshes.add(butterfly_mesh());
    let colors = [
        Color::srgb(0.92, 0.47, 0.12),
        Color::srgb(0.92, 0.78, 0.30),
        Color::srgb(0.35, 0.62, 0.88),
        Color::srgb(0.88, 0.55, 0.67),
    ];
    let mats: Vec<_> = colors
        .into_iter()
        .map(|color| {
            materials.add(StandardMaterial {
                base_color: color,
                unlit: true,
                cull_mode: None,
                ..default()
            })
        })
        .collect();
    let specs = [
        (Vec2::new(-3.0, 5.3), 1.15, 1.45, 0.55, 0.0),
        (Vec2::new(-1.0, 8.0), 0.95, 1.15, 0.65, 1.7),
        (Vec2::new(3.8, 5.9), 1.35, 1.30, 0.48, 3.1),
        (Vec2::new(-8.5, 4.0), 1.50, 1.50, 0.43, 4.6),
        (Vec2::new(6.2, 1.4), 1.60, 1.45, 0.51, 2.3),
        (Vec2::new(-14.5, -4.0), 1.90, 1.60, 0.40, 5.5),
    ];
    for (i, (center, radius, height, speed, phase)) in specs.into_iter().enumerate() {
        let id = commands
            .spawn((
                Mesh3d(mesh.clone()),
                MeshMaterial3d(mats[i % mats.len()].clone()),
                Transform::from_xyz(
                    center.x + radius,
                    terrain_height(center.x + radius, center.y) + height,
                    center.y,
                ),
                Visibility::Visible,
                NotShadowCaster,
                Butterfly {
                    center,
                    radius,
                    height,
                    speed,
                    phase,
                },
            ))
            .id();
        commands.entity(root).add_child(id);
    }
}

fn add_mushroom_clusters(
    commands: &mut Commands,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
) {
    let stem = solid(materials, Color::srgb(0.84, 0.78, 0.64), 0.92);
    let cap = solid(materials, Color::srgb(0.62, 0.15, 0.11), 0.78);
    let spots = solid(materials, Color::srgb(0.95, 0.90, 0.82), 0.8);
    let clusters = [
        (-4.25f32, 2.25f32, 1.0f32),
        (-3.65, 1.85, 0.62),
        (3.95, 5.05, 0.9),
        (4.55, 5.35, 0.52),
        (TREE_X - 3.8, TREE_Z + 3.55, 0.92),
        (TREE_X - 4.35, TREE_Z + 3.05, 0.58),
        (-9.30, -2.00, 0.72),
        (LOOK_TREE.x + 2.9, LOOK_TREE.y + 3.1, 0.8),
    ];
    for (x, z, s) in clusters {
        let y = terrain_height(x, z);
        add_unit_cyl(
            commands, unit_cylinder, root, &stem,
            Vec3::new(x, y + 0.09 * s, z),
            Quat::IDENTITY,
            Vec3::new(0.08 * s, 0.18 * s, 0.08 * s),
            None,
        );
        add_unit_cyl(
            commands, unit_sphere, root, &cap,
            Vec3::new(x, y + 0.20 * s, z),
            Quat::IDENTITY,
            Vec3::new(0.27 * s, 0.14 * s, 0.27 * s),
            None,
        );
        for (dx, dz) in [(0.06f32, 0.03f32), (-0.07, -0.02), (0.0, 0.08)] {
            add_unit_cyl(
                commands, unit_sphere, root, &spots,
                Vec3::new(x + dx * s, y + 0.245 * s, z + dz * s),
                Quat::IDENTITY,
                Vec3::new(0.05 * s, 0.026 * s, 0.05 * s),
                None,
            );
        }
    }
}

#[derive(Component)]
pub struct Firefly {
    pub base: Vec3,
    pub phase: f32,
    pub amp: f32,
    pub speed: f32,
    pub scale: f32,
}

#[derive(Component)]
pub struct FallingLeaf {
    pub origin: Vec3,
    pub phase: f32,
    pub speed: f32,
    pub fall: f32,
    pub drift: f32,
    pub spin: f32,
    pub scale: f32,
}

#[derive(Component)]
pub struct Ember {
    pub base: Vec3,
    pub phase: f32,
    pub speed: f32,
    pub drift: f32,
}

#[derive(Component)]
pub struct Dragonfly {
    pub center: Vec3,
    pub phase: f32,
    pub speed: f32,
    pub radius: f32,
    pub height: f32,
}

#[derive(Component)]
pub struct PondWater {
    pub mesh: Handle<Mesh>,
    pub rings: usize,
    pub segments: usize,
    pub rx: f32,
    pub rz: f32,
    pub phase: f32,
}

#[derive(Component)]
pub struct Snail {
    pub start: Vec3,
    pub end: Vec3,
    pub speed: f32,
    pub phase: f32,
}

#[derive(Component)]
pub struct BmoFace;

#[derive(Component)]
pub struct Bird {
    pub center: Vec3,
    pub radius: f32,
    pub height: f32,
    pub speed: f32,
    pub phase: f32,
}

#[derive(Component)]
pub struct Butterfly {
    pub center: Vec2,
    pub radius: f32,
    pub height: f32,
    pub speed: f32,
    pub phase: f32,
}

#[derive(Component)]
pub struct SkyDome;

#[derive(Component)]
pub struct WindFlag {
    pub phase: f32,
}

#[derive(Component)]
pub struct SmokePuff {
    pub base: Vec3,
    pub phase: f32,
    pub speed: f32,
    pub drift: f32,
}

#[derive(Component)]
pub struct WindCard {
    pub phase: f32,
    pub amp: f32,
}

#[derive(Component)]
pub struct Mote {
    pub base: Vec3,
    pub phase: f32,
    pub amp: f32,
    pub speed: f32,
}

#[derive(Component)]
pub struct Flame {
    pub base: Vec3,
    pub base_scale: Vec3,
    pub phase: f32,
}

#[derive(Component)]
pub struct FireLight;

fn trunk_radius_at(height: f32) -> f32 {
    let rings = [
        (0.0, 3.2),
        (0.8, 2.7),
        (2.0, 2.35),
        (4.0, 2.05),
        (7.0, 1.75),
        (11.0, 1.45),
        (15.0, 1.15),
        (20.0, 0.85),
    ];
    for pair in rings.windows(2) {
        let (y0, r0) = pair[0];
        let (y1, r1) = pair[1];
        if height <= y1 {
            let t = ((height - y0) / (y1 - y0)).clamp(0.0, 1.0);
            return r0 + (r1 - r0) * t;
        }
    }
    0.75
}

fn scatter_vines(leaves: &mut [Cards; 3], seed: u32, tree_ground: f32, eave_y: f32) {
    let mut rng = Rng(seed);
    let angles = [-1.25f32, -0.72, -0.15, 0.42, 0.98, 2.25, 3.75];
    for &angle in angles.iter() {
        let y0 = tree_ground + rng.range(0.9, 2.4);
        let mut y = y0;
        while y < tree_ground + 10.6 {
            let h = y - tree_ground;
            let radius = trunk_radius_at(h) + 0.04;
            let theta = angle + (y * 0.26).sin() * 0.28 + rng.range(-0.08, 0.08);
            let x = TREE_X + theta.sin() * radius;
            let z = TREE_Z + theta.cos() * radius;
            let rotation = Quat::from_euler(
                EulerRot::YXZ,
                theta + PI + rng.range(-0.5, 0.5),
                rng.range(-0.4, 0.4),
                rng.range(-0.45, 0.45),
            );
            let shade = rng.range(0.64, 0.92);
            leaves[(rng.next() * 3.0) as usize % 3].add(
                Vec3::new(x, y, z),
                rng.range(0.42, 0.78),
                rng.range(0.36, 0.68),
                rotation,
                [shade * 0.9, shade, shade * 0.78],
            );
            y += rng.range(0.42, 0.62);
        }
    }

    // A few strands spilling off the front and side eaves.
    for (x, z) in [
        (CABIN_X0 + 0.5, CABIN_Z1 + 0.52),
        (CABIN_X1 - 0.45, CABIN_Z1 + 0.52),
        (CABIN_X0 - 0.42, CABIN_Z1 - 1.1),
    ] {
        for i in 0..4 {
            let y = eave_y - 0.12 - i as f32 * 0.38 + rng.range(-0.08, 0.08);
            let rotation = Quat::from_euler(
                EulerRot::YXZ,
                rng.range(0.0, TAU),
                rng.range(-0.5, 0.5),
                rng.range(-0.5, 0.5),
            );
            let shade = rng.range(0.66, 0.94);
            leaves[(rng.next() * 3.0) as usize % 3].add(
                Vec3::new(
                    x + rng.range(-0.18, 0.18),
                    y,
                    z + rng.range(-0.15, 0.15),
                ),
                rng.range(0.38, 0.65),
                rng.range(0.38, 0.62),
                rotation,
                [shade * 0.88, shade, shade * 0.76],
            );
        }
    }
}

fn scatter_shrubs(leaves: &mut [Cards; 3], seed: u32) {
    let mut rng = Rng(seed);
    for _ in 0..150 {
        let x = rng.range(-26.0, 26.0);
        let z = rng.range(-26.0, 22.0);
        if near_path(x, z) || near_structure(x, z) {
            continue;
        }
        let cards = 3 + (rng.next() * 3.0) as usize;
        for _ in 0..cards {
            let px = x + rng.range(-0.45, 0.45);
            let pz = z + rng.range(-0.45, 0.45);
            let py = terrain_height(px, pz) + rng.range(0.22, 0.58);
            let w = rng.range(0.7, 1.35);
            let h = rng.range(0.4, 0.85);
            let rotation = Quat::from_euler(
                EulerRot::YXZ,
                rng.range(0.0, TAU),
                rng.range(-0.35, 0.35),
                rng.range(-0.25, 0.25),
            );
            let shade = rng.range(0.7, 1.0);
            leaves[(rng.next() * 3.0) as usize % 3].add(
                Vec3::new(px, py, pz),
                w,
                h,
                rotation,
                [shade, shade * 0.96, shade * 0.82],
            );
        }
    }
}

// -----------------------------------------------------------------------------
// Scattering
// -----------------------------------------------------------------------------

fn near_path(x: f32, z: f32) -> bool {
    for path in [PATH, PATH_TO_FIRE] {
        for pair in path.windows(2) {
            let a = Vec2::new(pair[0].0, pair[0].1);
            let b = Vec2::new(pair[1].0, pair[1].1);
            let p = Vec2::new(x, z);
            let ab = b - a;
            let t = ((p - a).dot(ab) / ab.length_squared()).clamp(0.0, 1.0);
            let q = a + ab * t;
            if (p - q).length() < 0.86 {
                return true;
            }
        }
    }
    false
}

fn near_structure(x: f32, z: f32) -> bool {
    if x > DECK_X0 - 0.5 && x < DECK_X1 + 0.5 && z > DECK_Z0 - 0.5 && z < DECK_Z1 + 0.5 {
        return true;
    }
    if x > STAIR_X - STAIR_HALF - 0.4 && x < STAIR_X + STAIR_HALF + 0.4 && z > STAIR_Z_TOP - 0.3 && z < STAIR_Z_TOP + STAIR_RUN + 0.5 {
        return true;
    }
    if x > LOOK_X0 - 0.4 && x < LOOK_X1 + 0.4 && z > LOOK_Z0 - 0.4 && z < LOOK_Z1 + 0.4 {
        return true;
    }
    if x > LOOK_X1 - 0.4 && x < DECK_X0 + 0.4 && (z - BRIDGE_Z).abs() < BRIDGE_HALF + 0.4 {
        return true;
    }
    if (Vec2::new(x, z) - Vec2::new(FIRE_X, FIRE_Z)).length() < 2.2 {
        return true;
    }
    if (Vec2::new(x, z) - Vec2::new(TREE_X, TREE_Z)).length() < 3.3 {
        return true;
    }
    // Keep grass cards and underbrush out of the pond basin.
    let pdx = (x - POND_X) / (POND_RX * 1.12);
    let pdz = (z - POND_Z) / (POND_RZ * 1.14);
    if pdx * pdx + pdz * pdz < 1.0 {
        return true;
    }
    false
}

fn scatter_grass(grass: &mut [Cards; 3], flowers: &mut [Cards; 3], seed: u32) {
    let mut rng = Rng(seed);
    for _ in 0..4600 {
        let x = rng.range(-32.0, 32.0);
        let z = rng.range(-34.0, 28.0);
        if near_path(x, z) || near_structure(x, z) {
            continue;
        }
        let y = terrain_height(x, z);
        let w = rng.range(0.8, 1.35);
        let h = rng.range(0.45, 0.95);
        let yaw = rng.range(0.0, TAU);
        let shade = rng.range(0.78, 1.12);
        let variant = (rng.next() * 3.0) as usize % 3;
        for extra in [0.0, PI * 0.5] {
            grass[variant].add(
                Vec3::new(x, y + h * 0.5, z),
                w,
                h,
                Quat::from_rotation_y(yaw + extra),
                [shade, shade * rng.range(0.92, 1.04), shade * 0.86],
            );
        }
    }
    for _ in 0..760 {
        let x = rng.range(-24.0, 26.0);
        let z = rng.range(-4.0, 22.0);
        if near_path(x, z) || near_structure(x, z) {
            continue;
        }
        let y = terrain_height(x, z);
        let h = rng.range(0.32, 0.68);
        let w = h * rng.range(0.75, 1.05);
        let variant = (rng.next() * 3.0) as usize % 3;
        flowers[variant].add(
            Vec3::new(x, y + h * 0.5, z),
            w,
            h,
            Quat::from_rotation_y(rng.range(0.0, TAU)),
            [1.0, 1.0, 1.0],
        );
    }
}
