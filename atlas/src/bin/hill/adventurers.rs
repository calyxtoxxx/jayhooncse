//! Jay and Sunghoon's own day on the hill.
//!
//! They are deliberately not companions: no dialogue trees, no prompts, no
//! following. They run one long affectionate adventure loop together while the
//! visitor is left to watch, follow at a distance, or ignore them entirely.
//!
//! The visible bodies are the rebuilt game-ready characters in
//! `assets/models/game/` (three LODs each, full arm/hand rig, facial
//! blendshapes, baked textures), not stand-in geometry.

use bevy::animation::prelude::*;
use bevy::prelude::*;
use std::f32::consts::{PI, TAU};

const LOD_COUNT: usize = 3;
const LOD0_DISTANCE: f32 = 9.0;
const LOD1_DISTANCE: f32 = 22.0;

use crate::world::{terrain_height, CollisionWorld};

const FIRE: Vec2 = Vec2::new(7.8, 2.4);
const FIRE_JAY: Vec2 = Vec2::new(6.55, 4.05);
const FIRE_SUNGHOON: Vec2 = Vec2::new(7.36, 4.24);
const FLOWER_LEG: usize = 6;

// -----------------------------------------------------------------------------
// Public state
// -----------------------------------------------------------------------------

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Who {
    Jay,
    Sunghoon,
}

impl Who {
    fn index(self) -> usize {
        match self {
            Who::Jay => 0,
            Who::Sunghoon => 1,
        }
    }

    fn slug(self) -> &'static str {
        match self {
            Who::Jay => "jay",
            Who::Sunghoon => "sunghoon",
        }
    }

    fn asset_lod(self, lod: usize) -> String {
        format!("models/game/{}-lod{}.glb#Scene0", self.slug(), lod)
    }

    fn glb_lod(self, lod: usize) -> String {
        format!("models/game/{}-lod{}.glb#Animation", self.slug(), lod)
    }
}

#[derive(Component)]
pub struct Adventurer {
    pub who: Who,
    /// Name of the limb animation the day loop wants right now.
    pub clip: &'static str,
    /// Graph node for each clip in the GLB's alphabetical order, per LOD.
    pub clip_nodes: [[AnimationNodeIndex; 7]; LOD_COUNT],
    /// LOD currently selected by camera distance.
    pub active_lod: usize,
}

/// Marks one of the three loaded LOD scene roots under an adventurer.
#[derive(Component)]
pub struct AdventurerLod {
    pub who: Who,
    pub lod: usize,
}

#[derive(Resource)]
pub struct AdventurerClipState {
    /// (clip index, active lod) last played per character.
    current: [[usize; 2]; 2],
}

impl Default for AdventurerClipState {
    fn default() -> Self {
        Self {
            current: [[usize::MAX, usize::MAX]; 2],
        }
    }
}

#[derive(Component)]
pub struct FlowerLink;

#[derive(Component)]
pub struct Motion {
    /// Walkable floor height, without the walk-cycle bob.
    y: f32,
    yaw: f32,
    initialized: bool,
}

/// The story clock. `offset` is a dev aid for jumping straight to a later beat:
/// `cargo run --bin hill -- --walk --story=56`.
#[derive(Resource)]
pub struct AdventureClock {
    pub offset: f32,
}

/// A one-line field note for the visitor, mirrored into the small UI card.
#[derive(Resource)]
pub struct AdventureStatus {
    pub chapter: usize,
    pub chapters: usize,
    pub title: &'static str,
    pub detail: &'static str,
}

impl Default for AdventureStatus {
    fn default() -> Self {
        Self {
            chapter: 0,
            chapters: 0,
            title: "Bacon pancakes, again",
            detail: "Jay plays guitar at the fire. Sunghoon eats pancakes and leans on him.",
        }
    }
}

#[derive(Resource)]
pub struct AdventureDay {
    legs: Vec<Leg>,
    total: f32,
}

struct Leg {
    start: f32,
    duration: f32,
    travel: f32,
    action: Act,
    title: &'static str,
    detail: &'static str,
    jay: Path,
    sunghoon: Path,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Act {
    Walk,
    Fireside,
    Race,
    Stairs,
    Bridge,
    Hug,
    Flower,
    Dance,
}

struct Path {
    points: Vec<Vec2>,
    cumulative: Vec<f32>,
    total: f32,
}

impl Path {
    fn new(points: Vec<Vec2>) -> Self {
        let mut cumulative = Vec::with_capacity(points.len());
        let mut total = 0.0;
        for (i, p) in points.iter().enumerate() {
            if i > 0 {
                total += points[i - 1].distance(*p);
            }
            cumulative.push(total);
        }
        Self {
            points,
            cumulative,
            total,
        }
    }

    fn position(&self, s: f32) -> Vec2 {
        if self.points.is_empty() {
            return Vec2::ZERO;
        }
        if self.points.len() == 1 || self.total <= 0.0001 {
            return self.points[self.points.len() - 1];
        }
        let target = s.clamp(0.0, 1.0) * self.total;
        for i in 1..self.points.len() {
            if target <= self.cumulative[i] {
                let span = (self.cumulative[i] - self.cumulative[i - 1]).max(0.0001);
                let t = ((target - self.cumulative[i - 1]) / span).clamp(0.0, 1.0);
                return self.points[i - 1].lerp(self.points[i], t);
            }
        }
        self.points[self.points.len() - 1]
    }

    fn tangent(&self, s: f32) -> Vec2 {
        let a = self.position((s - 0.015).clamp(0.0, 1.0));
        let b = self.position((s + 0.015).clamp(0.0, 1.0));
        let d = b - a;
        if d.length_squared() < 0.000001 {
            Vec2::new(0.0, 1.0)
        } else {
            d.normalize()
        }
    }
}

fn side_by_side(center: &[(f32, f32)], half_width: f32) -> (Vec<Vec2>, Vec<Vec2>) {
    let n = center.len();
    let mut jay = Vec::with_capacity(n);
    let mut sunghoon = Vec::with_capacity(n);
    for i in 0..n {
        let prev = center[i.saturating_sub(1)];
        let next = center[(i + 1).min(n - 1)];
        let dx = next.0 - prev.0;
        let dz = next.1 - prev.1;
        let len = (dx * dx + dz * dz).sqrt().max(0.0001);
        let lx = -dz / len;
        let lz = dx / len;
        let p = Vec2::new(center[i].0, center[i].1);
        let left = Vec2::new(lx, lz) * half_width;
        jay.push(p + left);
        sunghoon.push(p - left);
    }
    (jay, sunghoon)
}

fn prepend(mut path: Vec<Vec2>, first: Vec2) -> Vec<Vec2> {
    path.insert(0, first);
    path
}

fn pair_with_starts(
    center: &[(f32, f32)],
    half_width: f32,
    jay_start: Vec2,
    sunghoon_start: Vec2,
) -> (Path, Path) {
    let (j, s) = side_by_side(center, half_width);
    (
        Path::new(prepend(j, jay_start)),
        Path::new(prepend(s, sunghoon_start)),
    )
}

fn single_path(p: Vec2) -> Path {
    Path::new(vec![p])
}

fn two_point_path(a: Vec2, b: Vec2) -> Path {
    Path::new(vec![a, b])
}

fn make_leg(
    start: f32,
    duration: f32,
    travel: f32,
    action: Act,
    title: &'static str,
    detail: &'static str,
    jay: Path,
    sunghoon: Path,
) -> Leg {
    Leg {
        start,
        duration,
        travel: travel.clamp(0.0, 1.0),
        action,
        title,
        detail,
        jay,
        sunghoon,
    }
}

fn build_day() -> AdventureDay {
    let mut legs = Vec::new();
    let mut cursor = 0.0;

    macro_rules! push_leg {
        ($duration:expr, $travel:expr, $action:expr, $title:expr, $detail:expr, $jay:expr, $sunghoon:expr) => {{
            let duration: f32 = $duration;
            legs.push(make_leg(
                cursor,
                duration,
                $travel,
                $action,
                $title,
                $detail,
                $jay,
                $sunghoon,
            ));
            cursor += duration;
        }};
    }

    // 0 - Fireside, late afternoon. Both are standing close together north of
    // the fire so the visitor arriving on the hill sees them straight away.
    push_leg!(
        18.0,
        0.0,
        Act::Fireside,
        "Bacon pancakes, again",
        "Jay plays guitar at the fire. Sunghoon eats pancakes and leans on him.",

        single_path(FIRE_JAY),
        single_path(FIRE_SUNGHOON)
    );

    // 1 - Race to the foot of the switchback stair on the tree's right front.
    let (jay, sunghoon) = pair_with_starts(
        &[
            (6.96, 4.15),
            (6.60, 5.60),
            (4.6, 6.0),
            (1.8, 5.2),
            (-0.6, 4.0),
            (-2.0, 1.6),
            (-2.9, -1.2),
            (-3.22, -3.58),
        ],
        0.34,
        FIRE_JAY,
        FIRE_SUNGHOON,
    );
    let race_end_j = jay.position(1.0);
    let race_end_s = sunghoon.position(1.0);
    push_leg!(
        9.0,
        1.0,
        Act::Race,
        "The long way round",
        "They run to the treehouse, side by side.",
        jay,
        sunghoon
    );

    // 2 - Up the switchback stair: bottom -> landing 1 -> landing 2 -> balcony ->
    // across the balcony to the bridge.
    let (jay, sunghoon) = pair_with_starts(
        &[
            (-3.22, -3.58),
            (-3.95, -4.55),
            (-4.98, -5.20),
            (-6.20, -5.34),
            (-7.80, -5.44),
            (-9.72, -5.52),
            (-9.20, -5.80),
            (-8.20, -6.05),
            (-7.48, -6.20),
            (-5.60, -6.28),
            (-3.78, -6.22),
        ],
        0.28,
        race_end_j,
        race_end_s,
    );
    let stairs_end_j = jay.position(1.0);
    let stairs_end_s = sunghoon.position(1.0);
    push_leg!(
        7.0,
        1.0,
        Act::Stairs,
        "Up, up, up",
        "They climb the switchback stair to the balcony.",
        jay,
        sunghoon
    );

    // 3 - The rope bridge to the lookout on the big right bough.
    let (jay, sunghoon) = pair_with_starts(
        &[
            (-3.78, -6.22),
            (-2.38, -6.70),
            (-0.98, -7.18),
            (0.42, -7.66),
            (1.82, -8.14),
        ],
        0.25,
        stairs_end_j,
        stairs_end_s,
    );
    let bridge_end_j = jay.position(1.0);
    let bridge_end_s = sunghoon.position(1.0);
    push_leg!(
        9.0,
        1.0,
        Act::Bridge,
        "The rope bridge",
        "They walk across the rope bridge to the lookout.",
        jay,
        sunghoon
    );

    // 4 - Turn toward each other on the lookout platform and stay a while.
    let hug_j = Vec2::new(2.02, -8.46);
    let hug_s = Vec2::new(2.02, -7.96);
    push_leg!(
        15.0,
        0.16,
        Act::Hug,
        "The long view",
        "They stop at the lookout and hug.",
        two_point_path(bridge_end_j, hug_j),
        two_point_path(bridge_end_s, hug_s)
    );

    // 5 - Back over the bridge, across the balcony, down the stair, and over
    // the hill to the wildflower meadow.
    let (jay, sunghoon) = pair_with_starts(
        &[
            (1.82, -8.14),
            (0.42, -7.66),
            (-0.98, -7.18),
            (-2.38, -6.70),
            (-3.78, -6.22),
            (-5.60, -6.28),
            (-7.48, -6.20),
            (-8.20, -6.05),
            (-9.20, -5.80),
            (-9.72, -5.52),
            (-7.80, -5.44),
            (-6.20, -5.34),
            (-4.98, -5.20),
            (-3.95, -4.55),
            (-3.22, -3.58),
            (-2.0, -1.4),
            (0.0, 1.0),
            (2.6, 3.8),
            (5.2, 6.0),
            (8.0, 8.2),
            (11.0, 10.2),
            (13.6, 11.6),
            (15.0, 12.2),
        ],
        0.30,
        hug_j,
        hug_s,
    );
    let downhill_end_j = jay.position(1.0);
    let downhill_end_s = sunghoon.position(1.0);
    push_leg!(
        28.0,
        1.0,
        Act::Walk,
        "Downhill, side by side",
        "They head back across the bridge and down to the meadow.",
        jay,
        sunghoon
    );

    // 6 - A flower, very carefully.
    let flower_j = Vec2::new(15.0, 12.32);
    let flower_s = Vec2::new(15.0, 12.96);
    push_leg!(
        13.0,
        0.22,
        Act::Flower,
        "A flower for Jay",
        "Sunghoon tucks a wildflower behind Jay's ear.",
        two_point_path(downhill_end_j, flower_j),
        two_point_path(downhill_end_s, flower_s)
    );

    // 7 - Dancing in the tall grass.
    push_leg!(
        16.0,
        0.0,
        Act::Dance,
        "Dancing in the grass",
        "They dance in the meadow.",
        single_path(flower_j),
        single_path(flower_s)
    );

    // 8 - The last race, home to the fire.
    let (jay, sunghoon) = pair_with_starts(
        &[
            (15.0, 12.64),
            (14.7, 11.0),
            (13.2, 8.4),
            (11.0, 5.8),
            (9.0, 5.8),
            (7.6, 5.4),
            (6.96, 4.15),
        ],
        0.36,
        flower_j,
        flower_s,
    );
    let race_home_end_j = jay.position(1.0);
    let race_home_end_s = sunghoon.position(1.0);
    push_leg!(
        10.0,
        1.0,
        Act::Race,
        "One more race",
        "They run back to the fire.",
        jay,
        sunghoon
    );

    // 9 - Back by the fire as the light turns honey-coloured.
    push_leg!(
        18.0,
        0.18,
        Act::Fireside,
        "Back at the fire",
        "Jay plays guitar. Sunghoon leans on him and finishes the pancakes.",
        two_point_path(race_home_end_j, FIRE_JAY),
        two_point_path(race_home_end_s, FIRE_SUNGHOON)
    );

    AdventureDay {
        legs,
        total: cursor,
    }
}

impl AdventureDay {
    fn current(&self, time: f32) -> (usize, &Leg, f32) {
        let wrapped = time.rem_euclid(self.total);
        for (i, leg) in self.legs.iter().enumerate() {
            if wrapped < leg.start + leg.duration {
                return (i, leg, wrapped - leg.start);
            }
        }
        let last = self.legs.len() - 1;
        (last, &self.legs[last], self.legs[last].duration)
    }
}

// -----------------------------------------------------------------------------
// Construction
// -----------------------------------------------------------------------------

pub fn spawn_adventurers(
    commands: &mut Commands,
    asset_server: &AssetServer,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    graphs: &mut Assets<AnimationGraph>,
) -> AdventureDay {
    let petal_mesh = meshes.add(Sphere::new(0.5).mesh().uv(16, 10));
    let stem_mesh = meshes.add(Cylinder::new(0.5, 1.0));
    let petal = materials.add(StandardMaterial {
        base_color: Color::srgb(0.97, 0.58, 0.72),
        perceptual_roughness: 0.72,
        ..default()
    });
    let centre = materials.add(StandardMaterial {
        base_color: Color::srgb(0.98, 0.81, 0.30),
        perceptual_roughness: 0.7,
        ..default()
    });
    let stem = materials.add(StandardMaterial {
        base_color: Color::srgb(0.26, 0.45, 0.16),
        perceptual_roughness: 0.9,
        ..default()
    });

    for who in [Who::Jay, Who::Sunghoon] {
        let pos = if who == Who::Jay {
            FIRE_JAY
        } else {
            FIRE_SUNGHOON
        };
        let y = terrain_height(pos.x, pos.y);
        // Every LOD carries the same seven clips in alphabetical order:
        // Dance, Flower, Guitar, Hug, Idle, Run, Walk. Build one graph over
        // all three LODs so a distance switch can cross-fade without
        // reconstructing the player.
        let clips: Vec<Handle<AnimationClip>> = (0..LOD_COUNT)
            .flat_map(|lod| (0..7).map(move |index| asset_server.load(format!("{}{}", who.glb_lod(lod), index))))
            .collect();
        let (graph, indices) = AnimationGraph::from_clips(clips);
        let mut clip_nodes = [[AnimationNodeIndex::default(); 7]; LOD_COUNT];
        let mut node_cursor = indices.into_iter();
        for lod_nodes in &mut clip_nodes {
            for node in lod_nodes {
                *node = node_cursor
                    .next()
                    .expect("the rig exports exactly seven clips per LOD");
            }
        }
        let graph_handle = graphs.add(graph);
        let root = commands
            .spawn((
                Transform::from_translation(Vec3::new(pos.x, y, pos.y)),
                Visibility::Visible,
                Adventurer {
                    who,
                    clip: "Idle",
                    clip_nodes,
                    active_lod: 0,
                },
                Motion {
                    y,
                    yaw: 0.0,
                    initialized: false,
                },
                AnimationPlayer::default(),
                AnimationTransitions::new(),
                AnimationGraphHandle(graph_handle),
            ))
            .id();
        for lod in 0..LOD_COUNT {
            let scene = commands
                .spawn((
                    SceneRoot(asset_server.load(who.asset_lod(lod))),
                    Transform::from_xyz(0.0, 0.0, 0.0),
                    Visibility::Hidden,
                    AdventurerLod { who, lod },
                ))
                .id();
            commands.entity(root).add_child(scene);
        }

        if who == Who::Jay {
            // A small wildflower accessory. It is not part of the reconstructed
            // body; it appears only after Sunghoon tucks it in during the
            // meadow beat. Sized and placed for the 1.8 m pass-2 model.
            let flower = commands
                .spawn((
                    Transform::from_xyz(0.125, 1.60, 0.135),
                    Visibility::Hidden,
                    FlowerLink,
                ))
                .id();
            commands.entity(root).add_child(flower);
            let stem_entity = commands
                .spawn((
                    Mesh3d(stem_mesh.clone()),
                    MeshMaterial3d(stem.clone()),
                    Transform::from_xyz(0.0, -0.065, 0.0)
                        .with_rotation(Quat::from_rotation_z(-0.35))
                        .with_scale(Vec3::new(0.024, 0.12, 0.024)),
                ))
                .id();
            commands.entity(flower).add_child(stem_entity);
            for i in 0..5 {
                let a = i as f32 / 5.0 * TAU;
                let petal_entity = commands
                    .spawn((
                        Mesh3d(petal_mesh.clone()),
                        MeshMaterial3d(petal.clone()),
                        Transform::from_xyz(a.cos() * 0.042, 0.0, a.sin() * 0.042)
                            .with_scale(Vec3::new(0.075, 0.035, 0.075)),
                    ))
                    .id();
                commands.entity(flower).add_child(petal_entity);
            }
            let centre_entity = commands
                .spawn((
                    Mesh3d(petal_mesh.clone()),
                    MeshMaterial3d(centre.clone()),
                    Transform::from_xyz(0.0, 0.015, 0.0)
                        .with_scale(Vec3::new(0.055, 0.04, 0.055)),
                ))
                .id();
            commands.entity(flower).add_child(centre_entity);
        }
    }

    build_day()
}

// -----------------------------------------------------------------------------
// Per-frame animation
// -----------------------------------------------------------------------------

fn floor_at(collisions: &CollisionWorld, x: f32, z: f32, _current_y: f32) -> f32 {
    // Their route never passes underneath a high platform, so the highest
    // walkable surface is always the right floor. This also makes the dev story
    // jump land on the deck/bridge instead of underneath it.
    let floor = collisions.floor_below(x, z, 10_000.0);
    floor.max(terrain_height(x, z))
}

pub fn animate_adventurers(
    time: Res<Time>,
    clock: Res<AdventureClock>,
    day: Res<AdventureDay>,
    collisions: Res<CollisionWorld>,
    mut status: ResMut<AdventureStatus>,
    mut roots: Query<(&mut Adventurer, &mut Transform, &mut Motion)>,
    mut flowers: Query<&mut Visibility, With<FlowerLink>>,
) {
    let t = time.elapsed_secs() + clock.offset;
    let (index, leg, local_t) = day.current(t);
    let moving = local_t < leg.duration * leg.travel;

    if status.chapter != index || status.chapters != day.legs.len() {
        status.chapter = index;
        status.chapters = day.legs.len();
        status.title = leg.title;
        status.detail = leg.detail;
    }

    let mut poses: [(Vec3, Quat); 2] = [(Vec3::ZERO, Quat::IDENTITY); 2];
    let dt = time.delta_secs();

    for (mut adventurer, mut transform, mut motion) in &mut roots {
        let who = adventurer.who;
        // Limb clips chosen from the beat and whether they are travelling.
        // Indices follow the exporter's alphabetical order in the GLB:
        // 0 Dance, 1 Flower, 2 Guitar, 3 Hug, 4 Idle, 5 Run, 6 Walk.
        adventurer.clip = if moving {
            match leg.action {
                Act::Race => "Run",
                _ => "Walk",
            }
        } else {
            match leg.action {
                Act::Fireside => {
                    if who == Who::Jay {
                        "Guitar"
                    } else {
                        "Idle"
                    }
                }
                Act::Hug => "Hug",
                Act::Flower => {
                    if who == Who::Sunghoon {
                        "Flower"
                    } else {
                        "Idle"
                    }
                }
                Act::Dance => "Dance",
                _ => "Idle",
            }
        };
        let path = if who == Who::Jay {
            &leg.jay
        } else {
            &leg.sunghoon
        };
        let travel_u = if leg.travel > 0.0001 {
            (local_t / (leg.duration * leg.travel)).clamp(0.0, 1.0)
        } else {
            1.0
        };
        let path_s = if moving { travel_u } else { 1.0 };
        let p = path.position(path_s);
        let tangent = path.tangent(path_s);
        let y = floor_at(&collisions, p.x, p.y, motion.y);

        let partner = if who == Who::Jay {
            leg.sunghoon.position(1.0)
        } else {
            leg.jay.position(1.0)
        };

        let target_yaw = if moving {
            tangent.x.atan2(tangent.y)
        } else {
            match leg.action {
                Act::Fireside => {
                    let to_fire = FIRE - p;
                    to_fire.x.atan2(to_fire.y)
                }
                Act::Hug | Act::Flower | Act::Dance => {
                    let d = partner - p;
                    if d.length_squared() > 0.0001 {
                        d.x.atan2(d.y)
                    } else {
                        motion.yaw
                    }
                }
                _ => motion.yaw,
            }
        };

        if !motion.initialized {
            motion.yaw = target_yaw;
            motion.y = y;
            motion.initialized = true;
        } else {
            let mut diff = target_yaw - motion.yaw;
            while diff > PI {
                diff -= TAU;
            }
            while diff < -PI {
                diff += TAU;
            }
            motion.yaw += diff * (dt * 6.0).clamp(0.0, 1.0);
            motion.y = y;
        }

        // A little whole-body life: bob on the run, sway on the dance, and a
        // very small breathing motion at rest.
        let (bob, roll, pitch) = if moving {
            let amp = match leg.action {
                Act::Race => 0.090,
                Act::Stairs => 0.065,
                Act::Bridge => 0.035,
                _ => 0.055,
            };
            let phase = t * 8.0 + if who == Who::Jay { 0.0 } else { 1.1 };
            (phase.sin().abs() * amp, phase.sin() * 0.045, match leg.action {
                Act::Race => 0.155,
                Act::Stairs => 0.075,
                _ => 0.035,
            })
        } else {
            // Which side of the character the partner is on, in local space.
            let local_x = Vec2::new(motion.yaw.cos(), -motion.yaw.sin());
            let side = if local_x.dot(partner - p) >= 0.0 {
                1.0
            } else {
                -1.0
            };
            match leg.action {
                Act::Fireside => {
                    if who == Who::Sunghoon {
                        ((t * 1.4).sin() * 0.014, -side * 0.165, 0.045)
                    } else {
                        ((t * 1.4 + 0.8).sin() * 0.014, -side * 0.050, 0.028)
                    }
                }
                Act::Hug => {
                    let sway = (t * 1.5).sin() * 0.032;
                    (
                        0.022 * (t * 1.5).sin().abs(),
                        -side * 0.215 + sway,
                        0.085,
                    )
                }
                Act::Flower => {
                    if who == Who::Sunghoon {
                        (0.012, -side * 0.175, 0.065)
                    } else {
                        (0.010, -side * 0.055, 0.018)
                    }
                }
                Act::Dance => {
                    let beat = t * 4.2;
                    (
                        beat.sin().abs() * 0.075,
                        beat.sin() * 0.21,
                        0.060,
                    )
                }
                _ => ((t * 1.2).sin() * 0.010, -side * 0.045, 0.022),
            }
        };

        let base_yaw = motion.yaw
            + if !moving && leg.action == Act::Dance {
                (t * 4.2 + if who == Who::Jay { 0.0 } else { 0.7 }).sin() * 0.32
            } else {
                0.0
            };

        transform.translation = Vec3::new(p.x, y + bob, p.y);
        transform.rotation = Quat::from_rotation_y(base_yaw)
            * Quat::from_euler(EulerRot::XYZ, pitch, 0.0, roll);
        poses[who.index()] = (transform.translation, transform.rotation);
    }

    let flower_visible = index > FLOWER_LEG
        || (index == FLOWER_LEG && local_t > leg.duration * 0.46);
    for mut visibility in &mut flowers {
        *visibility = if flower_visible {
            Visibility::Visible
        } else {
            Visibility::Hidden
        };
    }

    // Keep the pair's spacing readable while they are close: during the hug the
    // two bodies lean in, during the flower beat Sunghoon leans toward Jay.
    let _ = poses;
}

// -----------------------------------------------------------------------------
// Limb animation playback
// -----------------------------------------------------------------------------

fn clip_animation_index(clip: &str) -> usize {
    match clip {
        "Dance" => 0,
        "Flower" => 1,
        "Guitar" => 2,
        "Hug" => 3,
        "Run" => 5,
        "Walk" => 6,
        _ => 4, // Idle, the resting clip
    }
}

/// Pick an LOD from camera distance and show only that scene under each
/// adventurer. Runs after the day loop has moved the roots and before clip
/// playback so a distance switch can cross-fade to the matching graph node.
pub fn update_adventurer_lods(
    camera: Query<&GlobalTransform, With<Camera>>,
    mut roots: Query<(&mut Adventurer, &Transform)>,
    mut scenes: Query<(&AdventurerLod, &mut Visibility)>,
) {
    let Some(camera) = camera.iter().next() else {
        return;
    };
    let camera_pos = camera.translation();
    let mut chosen = [0usize; 2];
    for (mut adv, transform) in &mut roots {
        let distance = transform.translation.distance(camera_pos);
        let lod = if distance < LOD0_DISTANCE {
            0
        } else if distance < LOD1_DISTANCE {
            1
        } else {
            2
        };
        adv.active_lod = lod;
        chosen[adv.who.index()] = lod;
    }
    for (marker, mut visibility) in &mut scenes {
        let active = marker.lod == chosen[marker.who.index()];
        *visibility = if active {
            Visibility::Visible
        } else {
            Visibility::Hidden
        };
    }
}

pub fn animate_adventurer_clips(
    mut state: ResMut<AdventurerClipState>,
    mut players: Query<(
        &Adventurer,
        &mut AnimationPlayer,
        &mut AnimationTransitions,
    )>,
) {
    for (adv, mut player, mut transitions) in &mut players {
        let who = adv.who.index();
        let clip = clip_animation_index(adv.clip);
        let lod = adv.active_lod.min(LOD_COUNT - 1);
        if state.current[who] == [clip, lod] {
            continue;
        }
        state.current[who] = [clip, lod];
        let node = adv.clip_nodes[lod][clip];
        transitions
            .play(&mut player, node, std::time::Duration::from_millis(220))
            .repeat();
    }
}
