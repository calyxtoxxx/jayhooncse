mod adventurers;
mod cel;
mod world;

use adventurers::{AdventureClock, AdventureStatus};
use bevy::{
    animation::{prelude::*, AnimationTarget},
    audio::Volume,
    core_pipeline::{
        bloom::Bloom,
        fxaa::Fxaa,
        prepass::DepthPrepass,
        tonemapping::{DebandDither, Tonemapping},
    },
    input::mouse::{MouseMotion, MouseWheel},
    pbr::{DirectionalLightShadowMap, DistanceFog, FogFalloff, ScreenSpaceAmbientOcclusion},
    prelude::*,
    render::{
        mesh::VertexAttributeValues,
        view::{ColorGrading, ColorGradingGlobal, ColorGradingSection},
    },
    ui::widget::NodeImageMode,
    window::{CursorGrabMode, PrimaryWindow, WindowResolution},
};
use world::{
    Bird, BmoFace, Butterfly, CollisionWorld, Dragonfly, Ember, FallingLeaf, FireLight, Firefly,
    Flame, Mote, PondWater, SkyDome, SmokePuff, Snail, WindCard, WindFlag, WindmillBlades,
};

// -----------------------------------------------------------------------------
// State
// -----------------------------------------------------------------------------

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
enum Mode {
    Plate,
    Walk,
    Orbit,
}

#[derive(Resource)]
struct State {
    mode: Mode,
    fire_on: bool,
    ignore_mouse: bool,
}

/// Audio preference and the firepit source, so the fire crackle follows the
/// `E` lit/unlit state instead of playing over an unlit pit.
#[derive(Resource, Default)]
struct AudioState {
    muted: bool,
    /// `--audiocheck` prints how many live sinks exist, so a headless run can
    /// prove the ambience actually started instead of only "no error".
    check: bool,
}

#[derive(Component)]
struct FireAudio;

#[derive(Component)]
struct AmbienceAudio;

/// Spawn the ambience beds and the spatial firepit loop.
fn spawn_ambience(commands: &mut Commands, asset_server: &AssetServer) {
    // Non-spatial beds: wind over the hill and the evening cicada chorus.
    commands.spawn((
        AudioPlayer::new(asset_server.load("audio/amb_wind.wav")),
        PlaybackSettings::LOOP.with_volume(Volume::new(0.30)),
        AmbienceAudio,
    ));
    commands.spawn((
        AudioPlayer::new(asset_server.load("audio/amb_cicada.wav")),
        PlaybackSettings::LOOP.with_volume(Volume::new(0.20)),
        AmbienceAudio,
    ));
    // The firepit crackle is positional, so it fades as the visitor walks away.
    let fire_y = world::terrain_height(world::FIRE_X, world::FIRE_Z) + 0.35;
    commands.spawn((
        AudioPlayer::new(asset_server.load("audio/amb_fire.wav")),
        PlaybackSettings::LOOP
            .with_volume(Volume::new(0.62))
            .with_spatial(true),
        Transform::from_xyz(world::FIRE_X, fire_y, world::FIRE_Z),
        FireAudio,
    ));
}

/// `--audiocheck`: count live sinks a few frames in and print them.
fn audio_check(
    audio: Res<AudioState>,
    sinks: Query<&AudioSink>,
    spatial: Query<&SpatialAudioSink>,
    mut frame: Local<u32>,
) {
    if !audio.check {
        return;
    }
    *frame += 1;
    let f = *frame;
    if f == 120 || f == 260 {
        let live = sinks.iter().filter(|s| !s.empty()).count();
        let playing = sinks
            .iter()
            .filter(|s| !s.is_paused() && !s.empty())
            .count();
        let spatial_live = spatial.iter().filter(|s| !s.empty()).count();
        let spatial_playing = spatial
            .iter()
            .filter(|s| !s.is_paused() && !s.empty())
            .count();
        println!(
            "AUDIOCHECK frame={f} beds={live}/{playing} playing, spatial={spatial_live}/{spatial_playing} playing"
        );
    }
}

/// Keep every source in sync with the mute key and the lit fire.
fn sync_audio(
    audio: Res<AudioState>,
    state: Res<State>,
    sinks: Query<(&AudioSink, Option<&FireAudio>)>,
    spatial: Query<(&SpatialAudioSink, Option<&FireAudio>)>,
) {
    if !audio.is_changed() && !state.is_changed() {
        return;
    }
    for (sink, fire) in &sinks {
        let wanted = !audio.muted && (fire.is_none() || state.fire_on);
        if wanted && sink.is_paused() {
            sink.play();
        } else if !wanted && !sink.is_paused() {
            sink.pause();
        }
    }
    for (sink, fire) in &spatial {
        let wanted = !audio.muted && (fire.is_none() || state.fire_on);
        if wanted && sink.is_paused() {
            sink.play();
        } else if !wanted && !sink.is_paused() {
            sink.pause();
        }
    }
}

/// Keep every source in sync with the mute key and the lit fire.
const JUMP_SPEED: f32 = 5.6;
const GRAVITY: f32 = 17.0;

#[derive(Resource)]
struct Player {
    pos: Vec3,
    yaw: f32,
    pitch: f32,
    vy: f32,
    on_ground: bool,
}

#[derive(Resource)]
struct Orbit {
    target: Vec3,
    yaw: f32,
    pitch: f32,
    distance: f32,
}

impl Player {
    fn start() -> Self {
        let start = world::PLAYER_START;
        let (x, z) = (start.x, start.y);
        Self {
            pos: Vec3::new(x, world::terrain_height(x, z), z),
            yaw: 0.37,
            pitch: 0.02,
            vy: 0.0,
            on_ground: true,
        }
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let mode = if args
        .iter()
        .any(|arg| matches!(arg.as_str(), "--walk" | "--stairs" | "--door" | "--bridge" | "--fire" | "--lookout" | "--meadow" | "--fort" | "--yard" | "--porch" | "--pond" | "--candy" | "--ice" | "--village" | "--physika"))
    {
        Mode::Walk
    } else if args.iter().any(|arg| arg == "--orbit") {
        Mode::Orbit
    } else {
        Mode::Plate
    };

    let story_offset = args
        .iter()
        .find_map(|arg| arg.strip_prefix("--story="))
        .and_then(|value| value.parse::<f32>().ok())
        .unwrap_or(0.0);

    let mut player = Player::start();
    if args.iter().any(|arg| arg == "--stairs") {
        player.pos = world::stairs_start();
        player.yaw = 0.0;
        player.pitch = 0.0;
    } else if args.iter().any(|arg| arg == "--door") {
        player.pos = world::door_start();
        player.yaw = 0.0;
        player.pitch = 0.0;
    } else if args.iter().any(|arg| arg == "--bridge") {
        player.pos = world::bridge_start();
        player.yaw = -std::f32::consts::FRAC_PI_2;
        player.pitch = 0.0;
    } else if args.iter().any(|arg| arg == "--fire") {
        player.pos = world::fire_start();
        player.yaw = -0.88;
        player.pitch = 0.0;
    } else if args.iter().any(|arg| arg == "--lookout") {
        player.pos = world::lookout_start();
        player.yaw = std::f32::consts::FRAC_PI_2;
        player.pitch = -0.08;
    } else if args.iter().any(|arg| arg == "--meadow") {
        player.pos = world::meadow_start();
        player.yaw = -1.02;
        player.pitch = 0.02;
    } else if args.iter().any(|arg| arg == "--fort") {
        player.pos = world::fort_start();
        player.yaw = 0.62;
        player.pitch = 0.10;
    } else if args.iter().any(|arg| arg == "--yard") {
        player.pos = world::yard_start();
        player.yaw = 0.18;
        player.pitch = -0.18;
    } else if args.iter().any(|arg| arg == "--porch") {
        player.pos = world::porch_start();
        player.yaw = -1.0;
        player.pitch = 0.02;
    } else if args.iter().any(|arg| arg == "--pond") {
        player.pos = world::pond_start();
        player.yaw = -0.92;
        player.pitch = -0.16;
    } else if args.iter().any(|arg| arg == "--candy") {
        // Stand back on the approach so the castle reads as one silhouette.
        let (x, z) = (0.0, -44.0);
        player.pos = Vec3::new(x, world::terrain_height(x, z), z);
        player.yaw = -2.19;
        player.pitch = 0.13;
    } else if args.iter().any(|arg| arg == "--ice") {
        // Stand east of the gatehouse so the mountain face is in view.
        let (x, z) = (6.0, 26.0);
        player.pos = Vec3::new(x, world::terrain_height(x, z), z);
        player.yaw = 1.29;
        player.pitch = 0.12;
    } else if args.iter().any(|arg| arg == "--village") {
        let (x, z) = (7.5, 34.5);
        player.pos = Vec3::new(x, world::terrain_height(x, z), z);
        player.yaw = -2.0;
        player.pitch = 0.02;
    } else if args.iter().any(|arg| arg == "--physika") {
        let (x, z) = (4.9, 9.4);
        player.pos = Vec3::new(x, world::terrain_height(x, z), z);
        player.yaw = 0.0;
        player.pitch = -0.20;
    }

    App::new()
        .add_plugins(
            DefaultPlugins
                .set(WindowPlugin {
                    primary_window: Some(Window {
                        title: "JAYHOON - The Hill Above".into(),
                        resolution: WindowResolution::new(1440.0, 810.0),
                        ..default()
                    }),
                    ..default()
                })
                .set(AssetPlugin {
                    // Absolute so both `cargo run` and a direct exe launch find
                    // the same assets folder.
                    file_path: concat!(env!("CARGO_MANIFEST_DIR"), "/assets").into(),
                    ..default()
                }),
        )
        .add_plugins(cel::CelPlugin)
        .insert_resource(ClearColor(Color::srgb(0.17, 0.25, 0.38)))
        .insert_resource(DirectionalLightShadowMap { size: 4096 })
        .insert_resource(AmbientLight {
            color: Color::srgb(0.58, 0.65, 0.88),
            brightness: 340.0,
        })
        .insert_resource(State {
            mode,
            fire_on: true,
            ignore_mouse: args.iter().any(|arg| arg == "--no-mouse"),
        })
        .insert_resource(player)
        .insert_resource(AdventureClock {
            offset: story_offset,
        })
        .insert_resource(AdventureStatus::default())
        .init_resource::<adventurers::AdventurerClipState>()
        .init_resource::<AudioState>()
        .insert_resource(AudioState {
            muted: false,
            check: args.iter().any(|arg| arg == "--audiocheck"),
        })
        .insert_resource(Orbit {
            target: Vec3::new(-6.0, 7.2, -7.0),
            yaw: 0.35,
            pitch: 0.34,
            distance: 38.0,
        })
        .add_systems(Startup, attach_cel.after(setup))
        .add_systems(Startup, setup)
        .add_systems(
            Update,
            (
                handle_keys,
                handle_mouse,
                update_cursor,
                apply_camera,
                update_overlays,
                update_controls,
                animate_fire,
                animate_flags,
                animate_sky,
                animate_smoke,
                animate_motes,
                animate_foliage,
                animate_snails,
                animate_bmo,
                animate_birds,
                animate_butterflies,
                animate_windmill,
                bind_animation_targets,
                animate_physika_barrel,
            ),
        )
        .add_systems(
            Update,
            (
                animate_pond,
                animate_fireflies,
                animate_falling_leaves,
                animate_embers,
                animate_dragonflies,
                adventurers::animate_adventurers,
                adventurers::update_adventurer_lods,
                adventurers::animate_adventurer_clips,
                sync_audio,
                audio_check,
            )
                .chain(),
        )
        .run();
}

// -----------------------------------------------------------------------------
// Setup
// -----------------------------------------------------------------------------

fn attach_cel(mut commands: Commands, cameras: Query<Entity, With<MainCamera>>) {
    for camera in &cameras {
        // The cel pixel shader reads the depth buffer for ink lines, so the
        // depth texture has to be created as a binding, not only as an
        // attachment. That is what DepthPrepass buys us here.
        commands
            .entity(camera)
            .insert((cel::CelSettings::default(), DepthPrepass));
    }
}

fn setup(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut animation_graphs: ResMut<Assets<AnimationGraph>>,
    asset_server: Res<AssetServer>,
) {
    let collisions = world::build_world(&mut commands, &mut meshes, &mut materials, &asset_server);
    let day = adventurers::spawn_adventurers(
        &mut commands,
        &asset_server,
        &mut meshes,
        &mut materials,
        &mut animation_graphs,
    );

    // Physika-baked breakable barrel beside the trail. It is intact and paused
    // until the visitor walks up to it, then plays the 34 baked shard clips.
    let (bx, bz) = (4.9, 7.6);
    let by = world::terrain_height(bx, bz);
    let clips: Vec<Handle<AnimationClip>> = (0..34)
        .map(|i| asset_server.load(format!("models/physika_barrel.glb#Animation{i}")))
        .collect();
    let (barrel_graph, barrel_nodes) = AnimationGraph::from_clips(clips);
    let barrel_graph = animation_graphs.add(barrel_graph);
    commands
        .spawn((
            Transform::from_xyz(bx, by, bz),
            Visibility::Visible,
            AnimationPlayer::default(),
            AnimationGraphHandle(barrel_graph),
            PhysikaBarrel {
                pos: Vec3::new(bx, by, bz),
                nodes: barrel_nodes,
                started: false,
                broken: false,
            },
        ))
        .with_children(|parent| {
            parent.spawn(SceneRoot(asset_server.load("models/physika_barrel.glb#Scene0")));
        });
    commands.insert_resource(day);
    commands.insert_resource(collisions);
    spawn_ambience(&mut commands, &asset_server);

    commands.spawn((
        Camera3d::default(),
        SpatialListener::new(0.7),
        Camera {
            hdr: true,
            ..default()
        },
        IsDefaultUiCamera,
        Tonemapping::AcesFitted,
        DebandDither::Enabled,
        Bloom {
            intensity: 0.24,
            low_frequency_boost: 0.78,
            high_pass_frequency: 0.9,
            ..Bloom::NATURAL
        },
        ColorGrading {
            global: ColorGradingGlobal {
                exposure: 0.04,
                temperature: 0.020,
                post_saturation: 1.06,
                ..default()
            },
            shadows: ColorGradingSection {
                saturation: 0.96,
                contrast: 1.02,
                lift: 0.012,
                ..default()
            },
            midtones: ColorGradingSection {
                contrast: 1.04,
                ..default()
            },
            highlights: ColorGradingSection {
                saturation: 1.02,
                gain: 1.04,
                ..default()
            },
        },
        DistanceFog {
            color: Color::srgba(0.92, 0.64, 0.47, 0.72),
            directional_light_color: Color::srgba(1.0, 0.70, 0.42, 0.42),
            directional_light_exponent: 26.0,
            falloff: FogFalloff::ExponentialSquared { density: 0.0019 },
        },
        ScreenSpaceAmbientOcclusion::default(),
        Msaa::Off,
        Fxaa::default(),
        Projection::Perspective(PerspectiveProjection {
            fov: 60_f32.to_radians(),
            ..default()
        }),
        Transform::from_xyz(0.0, 10.0, 22.0).looking_at(Vec3::new(-6.0, 7.0, -7.0), Vec3::Y),
        MainCamera,
    ));

    build_ui(&mut commands, &asset_server);
}

#[derive(Component)]
struct MainCamera;

// -----------------------------------------------------------------------------
// UI
// -----------------------------------------------------------------------------

#[derive(Component)]
struct PlateOverlay;

#[derive(Component)]
struct Crosshair;

#[derive(Component)]
struct TitleCard;

#[derive(Component)]
struct ControlsText;

fn add_text(
    commands: &mut Commands,
    parent: Entity,
    text: &str,
    font: Handle<Font>,
    size: f32,
    color: Color,
) -> Entity {
    let id = commands
        .spawn((
            Text::new(text),
            TextFont {
                font,
                font_size: size,
                ..default()
            },
            TextColor(color),
        ))
        .id();
    commands.entity(parent).add_child(id);
    id
}

fn build_ui(commands: &mut Commands, asset_server: &AssetServer) {
    let serif = asset_server.load("fonts/Georgia.ttf");
    let italic = asset_server.load("fonts/Georgia-Italic.ttf");
    let sans = asset_server.load("fonts/SegoeUI.ttf");
    let cream = Color::srgb(0.95, 0.91, 0.82);
    let muted = Color::srgb(0.78, 0.72, 0.62);
    let gold = Color::srgb(0.86, 0.69, 0.43);
    let ink = Color::srgba(0.02, 0.025, 0.04, 0.78);

    commands.spawn((
        ImageNode::new(asset_server.load("stages/hill.jpg")).with_mode(NodeImageMode::Stretch),
        Node {
            position_type: PositionType::Absolute,
            width: Val::Percent(100.0),
            height: Val::Percent(100.0),
            left: Val::Px(0.0),
            top: Val::Px(0.0),
            ..default()
        },
        ZIndex(0),
        PlateOverlay,
    ));

    let top_left = commands
        .spawn((
            Node {
                position_type: PositionType::Absolute,
                top: Val::Px(26.0),
                left: Val::Px(26.0),
                flex_direction: FlexDirection::Column,
                padding: UiRect::all(Val::Px(15.0)),
                row_gap: Val::Px(1.0),
                ..default()
            },
            BackgroundColor(ink),
            BorderRadius::all(Val::Px(2.0)),
            ZIndex(10),
            TitleCard,
        ))
        .id();
    add_text(commands, top_left, "JAYHOON  /  ADVENTURE TIME WORLD", sans.clone(), 11.0, gold);
    add_text(commands, top_left, "The Hill Above", serif.clone(), 46.0, cream);
    add_text(commands, top_left, "late afternoon on the hill", italic.clone(), 21.0, muted);

    let bottom_left = commands
        .spawn((
            Node {
                position_type: PositionType::Absolute,
                bottom: Val::Px(18.0),
                left: Val::Px(18.0),
                padding: UiRect::all(Val::Px(8.0)),
                ..default()
            },
            BackgroundColor(ink),
            BorderRadius::all(Val::Px(2.0)),
            ZIndex(10),
        ))
        .id();
    let controls = add_text(
        commands,
        bottom_left,
        "ENTER / TAB - STEP ONTO THE HILL",
        sans.clone(),
        12.0,
        cream,
    );
    commands.entity(controls).insert(ControlsText);

    commands
        .spawn((
            Node {
                position_type: PositionType::Absolute,
                width: Val::Percent(100.0),
                height: Val::Percent(100.0),
                justify_content: JustifyContent::Center,
                align_items: AlignItems::Center,
                display: Display::None,
                ..default()
            },
            ZIndex(20),
            Crosshair,
        ))
        .with_children(|p| {
            p.spawn((
                Node {
                    width: Val::Px(5.0),
                    height: Val::Px(5.0),
                    ..default()
                },
                BorderRadius::all(Val::Px(3.0)),
                BackgroundColor(Color::srgba(1.0, 0.97, 0.86, 0.7)),
            ));
        });
}

// -----------------------------------------------------------------------------
// Input and camera
// -----------------------------------------------------------------------------

fn handle_keys(
    keys: Res<ButtonInput<KeyCode>>,
    time: Res<Time>,
    mut state: ResMut<State>,
    mut player: ResMut<Player>,
    mut orbit: ResMut<Orbit>,
    mut audio: ResMut<AudioState>,
    collisions: Res<CollisionWorld>,
) {
    if keys.just_pressed(KeyCode::KeyM) {
        audio.muted = !audio.muted;
    }
    match state.mode {
        Mode::Plate => {
            if keys.just_pressed(KeyCode::Enter) || keys.just_pressed(KeyCode::Tab) {
                state.mode = Mode::Walk;
            } else if keys.just_pressed(KeyCode::KeyF) {
                state.mode = Mode::Orbit;
            }
        }
        Mode::Walk => {
            if keys.just_pressed(KeyCode::KeyE) && world::near_fire(player.pos) {
                state.fire_on = !state.fire_on;
            }
            if keys.just_pressed(KeyCode::Tab) || keys.just_pressed(KeyCode::Escape) {
                state.mode = Mode::Plate;
            } else if keys.just_pressed(KeyCode::KeyF) {
                state.mode = Mode::Orbit;
            }
        }
        Mode::Orbit => {
            if keys.just_pressed(KeyCode::Tab) || keys.just_pressed(KeyCode::Escape) {
                state.mode = Mode::Plate;
            } else if keys.just_pressed(KeyCode::KeyF) || keys.just_pressed(KeyCode::Enter) {
                state.mode = Mode::Walk;
            }
        }
    }

    match state.mode {
        Mode::Walk => {
            let turn = 1.6 * time.delta_secs();
            if keys.pressed(KeyCode::ArrowLeft) {
                player.yaw += turn;
            }
            if keys.pressed(KeyCode::ArrowRight) {
                player.yaw -= turn;
            }
            if keys.pressed(KeyCode::ArrowUp) {
                player.pitch = (player.pitch + turn).clamp(-1.15, 1.15);
            }
            if keys.pressed(KeyCode::ArrowDown) {
                player.pitch = (player.pitch - turn).clamp(-1.15, 1.15);
            }
            let mut axis = Vec2::ZERO;
            if keys.pressed(KeyCode::KeyW) {
                axis.y += 1.0;
            }
            if keys.pressed(KeyCode::KeyS) {
                axis.y -= 1.0;
            }
            if keys.pressed(KeyCode::KeyD) {
                axis.x += 1.0;
            }
            if keys.pressed(KeyCode::KeyA) {
                axis.x -= 1.0;
            }
            let dt = time.delta_secs();
            let mut next = player.pos;
            if axis != Vec2::ZERO {
                axis = axis.normalize();
                let forward = Vec3::new(-player.yaw.sin(), 0.0, -player.yaw.cos());
                let right = Vec3::new(player.yaw.cos(), 0.0, -player.yaw.sin());
                let fast = keys.pressed(KeyCode::ShiftLeft) || keys.pressed(KeyCode::ShiftRight);
                let speed = if fast { 5.4 } else { 3.0 } * dt;
                next += (forward * axis.y + right * axis.x) * speed;
                collisions.resolve(&mut next, 0.34);
                next.x = next.x.clamp(-52.0, 52.0);
                next.z = next.z.clamp(-58.0, 48.0);
            }

            // Jump. Space is edge-triggered so holding it does not bunny-hop.
            if keys.just_pressed(KeyCode::Space) && player.on_ground {
                player.vy = JUMP_SPEED;
                player.on_ground = false;
            }

            if player.on_ground {
                let floor = collisions.ground(next);
                if floor + 0.40 < next.y {
                    // Walked off a platform edge; start falling naturally.
                    player.on_ground = false;
                    player.vy = 0.0;
                } else {
                    next.y = floor;
                    player.vy = 0.0;
                }
            }

            if !player.on_ground {
                player.vy -= GRAVITY * dt;
                let previous_y = next.y;
                next.y += player.vy * dt;
                let floor = collisions.floor_below(next.x, next.z, previous_y + 0.08);
                if next.y <= floor && player.vy <= 0.0 {
                    next.y = floor;
                    player.vy = 0.0;
                    player.on_ground = true;
                }
            }

            player.pos = next;
        }
        Mode::Orbit => {
            let mut axis = Vec3::ZERO;
            if keys.pressed(KeyCode::KeyW) {
                axis.z += 1.0;
            }
            if keys.pressed(KeyCode::KeyS) {
                axis.z -= 1.0;
            }
            if keys.pressed(KeyCode::KeyD) {
                axis.x += 1.0;
            }
            if keys.pressed(KeyCode::KeyA) {
                axis.x -= 1.0;
            }
            if axis != Vec3::ZERO {
                axis = axis.normalize();
                let forward = Vec3::new(-orbit.yaw.sin(), 0.0, -orbit.yaw.cos());
                let right = Vec3::new(orbit.yaw.cos(), 0.0, -orbit.yaw.sin());
                let fast = keys.pressed(KeyCode::ShiftLeft) || keys.pressed(KeyCode::ShiftRight);
                let speed = (if fast { 30.0 } else { 12.0 }) * time.delta_secs();
                orbit.target += (forward * axis.z + right * axis.x) * speed;
            }
        }
        Mode::Plate => {}
    }
}

fn handle_mouse(
    mut motion: EventReader<MouseMotion>,
    mut wheel: EventReader<MouseWheel>,
    buttons: Res<ButtonInput<MouseButton>>,
    state: Res<State>,
    mut player: ResMut<Player>,
    mut orbit: ResMut<Orbit>,
) {
    let delta = motion.read().fold(Vec2::ZERO, |acc, event| acc + event.delta);
    let scroll: f32 = wheel.read().map(|event| event.y).sum();
    if state.ignore_mouse {
        return;
    }
    // Ignore the huge bogus delta Windows sometimes reports when the window
    // regains focus or the cursor is recaptured. Without this the camera can
    // whip round before the first frame.
    let delta = if delta.length_squared() > 200.0 * 200.0 {
        Vec2::ZERO
    } else {
        delta
    };

    match state.mode {
        Mode::Walk => {
            player.yaw -= delta.x * 0.0022;
            player.pitch = (player.pitch - delta.y * 0.0020).clamp(-1.15, 1.15);
        }
        Mode::Orbit => {
            if buttons.pressed(MouseButton::Left) {
                orbit.yaw -= delta.x * 0.004;
                orbit.pitch = (orbit.pitch + delta.y * 0.004).clamp(0.08, 1.35);
            }
            orbit.distance = (orbit.distance * (1.0 - scroll * 0.08)).clamp(8.0, 90.0);
        }
        Mode::Plate => {}
    }
}

fn update_cursor(
    state: Res<State>,
    mut windows: Query<&mut Window, With<PrimaryWindow>>,
) {
    let Ok(mut window) = windows.get_single_mut() else {
        return;
    };

    // Walk mode needs a real locked capture on Windows. `Confined` only pins
    // the pointer inside the window, so the moment it reaches an edge the
    // camera stops turning. Re-assert the lock whenever the window regains
    // focus, because the OS releases it after Alt-Tab.
    let walk_captured = state.mode == Mode::Walk && window.focused;
    if walk_captured {
        if !matches!(window.cursor_options.grab_mode, CursorGrabMode::Locked) {
            window.cursor_options.grab_mode = CursorGrabMode::Locked;
        }
        if window.cursor_options.visible {
            window.cursor_options.visible = false;
        }
    } else {
        if !matches!(window.cursor_options.grab_mode, CursorGrabMode::None) {
            window.cursor_options.grab_mode = CursorGrabMode::None;
        }
        if !window.cursor_options.visible {
            window.cursor_options.visible = true;
        }
    }
}

fn apply_camera(
    state: Res<State>,
    player: Res<Player>,
    orbit: Res<Orbit>,
    mut query: Query<(&mut Transform, &mut Projection), With<MainCamera>>,
) {
    let (mut transform, mut projection) = query.single_mut();
    if state.mode == Mode::Walk {
        let eye = player.pos + Vec3::new(0.0, 1.66, 0.0);
        let rotation = Quat::from_rotation_y(player.yaw) * Quat::from_rotation_x(player.pitch);
        *transform = Transform {
            translation: eye,
            rotation,
            scale: Vec3::ONE,
        };
        *projection = Projection::Perspective(PerspectiveProjection {
            fov: 68_f32.to_radians(),
            ..default()
        });
    } else {
        let dir = Vec3::new(
            orbit.pitch.cos() * orbit.yaw.sin(),
            orbit.pitch.sin(),
            orbit.pitch.cos() * orbit.yaw.cos(),
        );
        let position = orbit.target + dir * orbit.distance;
        *transform = Transform::from_translation(position).looking_at(orbit.target, Vec3::Y);
        *projection = Projection::Perspective(PerspectiveProjection {
            fov: 52_f32.to_radians(),
            ..default()
        });
    }
}

fn update_overlays(
    state: Res<State>,
    mut plate: Query<&mut Node, (With<PlateOverlay>, Without<Crosshair>, Without<TitleCard>)>,
    mut crosshair: Query<&mut Node, (With<Crosshair>, Without<PlateOverlay>, Without<TitleCard>)>,
    mut title: Query<&mut Node, (With<TitleCard>, Without<PlateOverlay>, Without<Crosshair>)>,
) {
    let show_plate = state.mode == Mode::Plate;
    let show_crosshair = state.mode == Mode::Walk;
    if let Ok(mut node) = plate.get_single_mut() {
        node.display = if show_plate { Display::Flex } else { Display::None };
    }
    if let Ok(mut node) = crosshair.get_single_mut() {
        node.display = if show_crosshair { Display::Flex } else { Display::None };
    }
    if let Ok(mut node) = title.get_single_mut() {
        node.display = if show_plate { Display::Flex } else { Display::None };
    }
}

fn update_controls(state: Res<State>, mut query: Query<&mut Text, With<ControlsText>>) {
    if let Ok(mut text) = query.get_single_mut() {
        text.0 = match state.mode {
            Mode::Plate => "ENTER / TAB - STEP ONTO THE HILL",
            Mode::Walk => "WASD MOVE  /  MOUSE LOOK  /  F ORBIT  /  TAB POSTCARD",
            Mode::Orbit => "DRAG  /  SCROLL  /  F WALK  /  TAB POSTCARD",
        }
        .to_string();
    }
}

#[derive(Component)]
struct PhysikaBarrel {
    pos: Vec3,
    nodes: Vec<AnimationNodeIndex>,
    started: bool,
    broken: bool,
}

fn animate_physika_barrel(
    player: Res<Player>,
    mut barrels: Query<(&mut PhysikaBarrel, &mut AnimationPlayer)>,
) {
    for (mut barrel, mut player_anim) in &mut barrels {
        if !barrel.started {
            for node in barrel.nodes.iter() {
                let active = player_anim.play(*node);
                // Hold the intact first frame of the Physika bake until the
                // visitor actually walks up to the barrel.
                active.pause();
            }
            barrel.started = true;
        }
        if barrel.broken {
            continue;
        }
        let dx = player.pos.x - barrel.pos.x;
        let dz = player.pos.z - barrel.pos.z;
        if dx * dx + dz * dz < 2.4 * 2.4 {
            for node in barrel.nodes.iter() {
                if let Some(active) = player_anim.animation_mut(*node) {
                    active.resume();
                }
            }
            barrel.broken = true;
        }
    }
}

/// The glTF loader binds every AnimationTarget to the scene's own
/// AnimationPlayer, which has no graph. Rebind each target to the player we
/// created on the character / barrel root so our graph and clips take effect.
fn bind_animation_targets(
    mut targets: Query<(Entity, &mut AnimationTarget)>,
    parents: Query<&Parent>,
    roots: Query<Entity, Or<(With<adventurers::Adventurer>, With<PhysikaBarrel>)>>,
    mut bound: Local<std::collections::HashSet<Entity>>,
) {
    if targets.is_empty() {
        return;
    }
    let roots: std::collections::HashSet<Entity> = roots.iter().collect();
    for (entity, mut target) in &mut targets {
        if bound.contains(&entity) {
            continue;
        }
        if roots.contains(&target.player) {
            bound.insert(entity);
            continue;
        }
        let mut cursor = entity;
        for _ in 0..10 {
            let Ok(parent) = parents.get(cursor) else { break };
            let parent = parent.get();
            if roots.contains(&parent) {
                target.player = parent;
                bound.insert(entity);
                break;
            }
            cursor = parent;
        }
    }
}

fn animate_windmill(time: Res<Time>, mut blades: Query<(&mut Transform, &WindmillBlades)>) {
    for (mut transform, windmill) in &mut blades {
        transform.rotate_local_z(windmill.speed * time.delta_secs());
    }
}

fn animate_pond(
    time: Res<Time>,
    mut meshes: ResMut<Assets<Mesh>>,
    ponds: Query<&PondWater>,
) {
    let t = time.elapsed_secs();
    for pond in &ponds {
        let Some(mesh) = meshes.get_mut(&pond.mesh) else {
            continue;
        };
        let mut positions = Vec::with_capacity(1 + pond.rings * pond.segments);
        let mut normals = Vec::with_capacity(1 + pond.rings * pond.segments);
        let wave = |x: f32, z: f32, rad: f32| -> (f32, Vec3) {
            let edge = (1.0 - rad * rad).max(0.0);
            let a = 2.4 * x + 1.35 * t + pond.phase;
            let b = 4.1 * z - 1.75 * t + 0.8;
            let c = 3.1 * (x + z) + 2.2 * t;
            let y = edge * (0.036 * a.sin() + 0.022 * b.sin() + 0.010 * c.sin());
            let dx = edge * (0.036 * 2.4 * a.cos() + 0.010 * 3.1 * c.cos());
            let dz = edge * (0.022 * 4.1 * b.cos() + 0.010 * 3.1 * c.cos());
            (y, Vec3::new(-dx, 1.0, -dz).normalize())
        };
        let (cy, cn) = wave(0.0, 0.0, 0.0);
        positions.push([0.0, cy, 0.0]);
        normals.push([cn.x, cn.y, cn.z]);
        for r in 1..=pond.rings {
            let rad = r as f32 / pond.rings as f32;
            for s in 0..pond.segments {
                let a = s as f32 / pond.segments as f32 * std::f32::consts::TAU;
                let x = a.cos() * pond.rx * rad;
                let z = a.sin() * pond.rz * rad;
                let (y, n) = wave(x, z, rad);
                positions.push([x, y, z]);
                normals.push([n.x, n.y, n.z]);
            }
        }
        if let Some(VertexAttributeValues::Float32x3(data)) =
            mesh.attribute_mut(Mesh::ATTRIBUTE_POSITION)
        {
            for (dst, src) in data.iter_mut().zip(positions.iter()) {
                *dst = *src;
            }
        }
        if let Some(VertexAttributeValues::Float32x3(data)) =
            mesh.attribute_mut(Mesh::ATTRIBUTE_NORMAL)
        {
            for (dst, src) in data.iter_mut().zip(normals.iter()) {
                *dst = *src;
            }
        }
    }
}

fn animate_fireflies(time: Res<Time>, mut flies: Query<(&mut Transform, &Firefly)>) {
    let t = time.elapsed_secs();
    for (mut transform, fly) in &mut flies {
        let a = t * fly.speed + fly.phase;
        transform.translation = fly.base
            + Vec3::new(
                a.sin() * fly.amp,
                (a * 0.73 + 0.7).sin() * fly.amp * 0.45,
                (a * 0.91 + 1.3).cos() * fly.amp,
            );
        let blink = 0.5 + 0.5 * (t * 2.0 + fly.phase * 5.0).sin();
        transform.scale = Vec3::splat(fly.scale * (0.45 + 0.75 * blink));
    }
}

fn animate_falling_leaves(time: Res<Time>, mut leaves: Query<(&mut Transform, &FallingLeaf)>) {
    let t = time.elapsed_secs();
    for (mut transform, leaf) in &mut leaves {
        let cycle = (t * leaf.speed + leaf.phase).rem_euclid(1.0);
        let sway = (t * 1.1 + leaf.phase * 9.0).sin() * leaf.drift * cycle;
        let cross = (t * 0.8 + leaf.phase * 5.0).cos() * leaf.drift * 0.55 * cycle;
        transform.translation = Vec3::new(
            leaf.origin.x + sway,
            leaf.origin.y - cycle * leaf.fall,
            leaf.origin.z + cross,
        );
        transform.rotation = Quat::from_euler(
            EulerRot::XYZ,
            t * leaf.spin + leaf.phase * 7.0,
            t * leaf.spin * 0.7 + leaf.phase * 4.0,
            (t * leaf.spin * 1.3 + leaf.phase * 11.0).sin() * 0.7,
        );
        let fade_in = (cycle / 0.06).min(1.0);
        let fade_out = ((1.0 - cycle) / 0.10).min(1.0);
        let scale = leaf.scale * fade_in * fade_out;
        transform.scale = Vec3::splat(scale.max(0.001));
    }
}

fn animate_embers(
    time: Res<Time>,
    state: Res<State>,
    mut embers: Query<(&mut Transform, &Ember, &mut Visibility)>,
) {
    let t = time.elapsed_secs();
    for (mut transform, ember, mut visibility) in &mut embers {
        *visibility = if state.fire_on {
            Visibility::Visible
        } else {
            Visibility::Hidden
        };
        if !state.fire_on {
            continue;
        }
        let cycle = (t * ember.speed + ember.phase).rem_euclid(1.0);
        let rise = cycle * 2.2;
        let sway = (t * 2.3 + ember.phase * 8.0).sin() * ember.drift * cycle;
        let side = (t * 1.9 + ember.phase * 5.0).cos() * ember.drift * 0.45 * cycle;
        transform.translation = ember.base + Vec3::new(sway, rise, side);
        let scale = 0.8 * (1.0 - cycle * 0.72);
        transform.scale = Vec3::splat(scale.max(0.15));
    }
}

fn animate_dragonflies(time: Res<Time>, mut flies: Query<(&mut Transform, &Dragonfly)>) {
    let t = time.elapsed_secs();
    for (mut transform, fly) in &mut flies {
        let a = t * fly.speed + fly.phase;
        transform.translation = fly.center
            + Vec3::new(
                a.cos() * fly.radius,
                fly.height + (a * 2.1).sin() * 0.20,
                a.sin() * fly.radius,
            );
        let flap = 0.62 + 0.38 * (a * 17.0).sin().abs();
        transform.rotation = Quat::from_rotation_y(-a)
            * Quat::from_rotation_z((a * 3.4).sin() * 0.16);
        transform.scale = Vec3::new(0.85 * flap, 1.15, 0.9);
    }
}

fn animate_snails(time: Res<Time>, mut snails: Query<(&mut Transform, &Snail)>) {
    let t = time.elapsed_secs();
    for (mut transform, snail) in &mut snails {
        let angle = t * snail.speed + snail.phase;
        let u = angle.sin() * 0.5 + 0.5;
        let p = snail.start.lerp(snail.end, u);
        transform.translation = Vec3::new(p.x, world::terrain_height(p.x, p.z) + 0.02, p.z);
        let dir = snail.end - snail.start;
        let yaw = dir.x.atan2(dir.z) + if angle.cos() < 0.0 { std::f32::consts::PI } else { 0.0 };
        transform.rotation = Quat::from_rotation_y(yaw);
    }
}

fn animate_bmo(time: Res<Time>, mut faces: Query<&mut Visibility, With<BmoFace>>) {
    let blink = (time.elapsed_secs() % 5.2) < 0.13;
    for mut visibility in &mut faces {
        *visibility = if blink {
            Visibility::Hidden
        } else {
            Visibility::Visible
        };
    }
}

fn animate_birds(time: Res<Time>, mut birds: Query<(&mut Transform, &Bird)>) {
    let t = time.elapsed_secs();
    for (mut transform, bird) in &mut birds {
        let angle = t * bird.speed + bird.phase;
        let pos = bird.center
            + Vec3::new(
                angle.cos() * bird.radius,
                bird.height + (angle * 2.0 + bird.phase).sin() * 0.8,
                angle.sin() * bird.radius,
            );
        transform.translation = pos;
        transform.rotation = Quat::from_rotation_y(-angle)
            * Quat::from_rotation_z((angle * 3.0).sin() * 0.16)
            * Quat::from_rotation_x((angle * 2.0 + bird.phase).sin() * 0.10);
        let flap = 0.52 + 0.48 * (angle * 9.0 + bird.phase).sin().abs();
        transform.scale = Vec3::new(0.55 * flap, 0.55, 0.55);
    }
}

fn animate_butterflies(time: Res<Time>, mut butterflies: Query<(&mut Transform, &Butterfly)>) {
    let t = time.elapsed_secs();
    for (mut transform, butterfly) in &mut butterflies {
        let angle = t * butterfly.speed + butterfly.phase;
        let p = Vec2::new(
            butterfly.center.x + angle.cos() * butterfly.radius,
            butterfly.center.y + angle.sin() * butterfly.radius * 0.78,
        );
        transform.translation = Vec3::new(
            p.x,
            world::terrain_height(p.x, p.y) + butterfly.height + (angle * 2.3).sin() * 0.18,
            p.y,
        );
        transform.rotation = Quat::from_rotation_y(-angle)
            * Quat::from_rotation_z((angle * 2.7).sin() * 0.22);
        let flap = 0.55 + 0.45 * (angle * 8.0).sin().abs();
        transform.scale = Vec3::new(0.8 * flap, 0.8, 0.8);
    }
}

fn animate_flags(time: Res<Time>, mut flags: Query<(&mut Transform, &WindFlag)>) {
    let t = time.elapsed_secs();
    for (mut transform, flag) in &mut flags {
        let sway = (t * 2.8 + flag.phase).sin() * 0.17
            + (t * 6.2 + flag.phase * 1.7).sin() * 0.04;
        let flap = (t * 3.6 + flag.phase * 0.8).sin() * 0.08;
        transform.rotation = Quat::from_rotation_z(sway) * Quat::from_rotation_x(flap);
    }
}

fn animate_sky(time: Res<Time>, mut sky: Query<&mut Transform, With<SkyDome>>) {
    for mut transform in &mut sky {
        transform.rotation = Quat::from_rotation_y(0.8 + time.elapsed_secs() * 0.0012)
            * Quat::from_rotation_x(std::f32::consts::PI);
    }
}

fn animate_smoke(
    time: Res<Time>,
    camera: Query<&Transform, (With<MainCamera>, Without<SmokePuff>)>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    mut puffs: Query<(&mut Transform, &SmokePuff, &MeshMaterial3d<StandardMaterial>)>,
) {
    let t = time.elapsed_secs();
    let cam = camera.single().translation;
    for (mut transform, puff, material) in &mut puffs {
        let cycle = (t * puff.speed + puff.phase).rem_euclid(1.0);
        let rise = cycle * 4.1;
        let sway = (cycle * 5.2 + puff.phase * 9.0).sin() * 0.55 * cycle;
        let side = (cycle * 4.1 + puff.phase * 7.0).cos() * 0.38 * cycle;
        let pos = puff.base
            + Vec3::new(
                sway + puff.drift * cycle,
                rise,
                side + puff.drift * 0.35 * cycle,
            );
        transform.translation = pos;
        transform.rotation = Transform::from_translation(pos).looking_at(cam, Vec3::Y).rotation;
        let fade_in = (cycle / 0.12).clamp(0.0, 1.0);
        let fade_out = ((1.0 - cycle) / 0.36).clamp(0.0, 1.0);
        let scale = 0.35 + cycle * 2.15;
        transform.scale = Vec3::splat(scale);
        if let Some(material) = materials.get_mut(&material.0) {
            material.base_color = material.base_color.with_alpha(0.32 * fade_in * fade_out);
        }
    }
}

fn animate_motes(time: Res<Time>, mut motes: Query<(&mut Transform, &Mote)>) {
    let t = time.elapsed_secs();
    for (mut transform, mote) in &mut motes {
        let a = t * mote.speed + mote.phase;
        transform.translation = mote.base
            + Vec3::new(
                a.sin() * mote.amp,
                (a * 0.73 + 1.0).sin() * mote.amp * 0.55,
                (a * 0.87).cos() * mote.amp,
            );
    }
}

fn animate_foliage(time: Res<Time>, mut cards: Query<(&mut Transform, &WindCard)>) {
    let t = time.elapsed_secs();
    for (mut transform, card) in &mut cards {
        let a = t * 0.8 + card.phase;
        let b = t * 1.7 + card.phase * 1.7;
        let c = t * 1.1 + card.phase * 0.6;
        transform.translation = Vec3::new(
            card.amp * (a.sin() * 0.75 + b.sin() * 0.25),
            card.amp * 0.11 * c.sin(),
            card.amp * 0.55 * (t * 0.9 + card.phase * 0.8).cos(),
        );
    }
}

fn animate_fire(
    state: Res<State>,
    time: Res<Time>,
    mut lights: Query<&mut PointLight, With<FireLight>>,
    mut flames: Query<(&mut Transform, &mut Visibility, &Flame)>,
) {
    let t = time.elapsed_secs();
    for (mut transform, mut visibility, flame) in &mut flames {
        *visibility = if state.fire_on {
            Visibility::Visible
        } else {
            Visibility::Hidden
        };
        if !state.fire_on {
            continue;
        }
        let p = flame.phase;
        let stretch = 1.0 + 0.16 * (t * 7.3 + p).sin() + 0.07 * (t * 12.1 + p * 1.7).sin();
        let sway = 0.055 * (t * 5.1 + p * 0.8).sin() + 0.025 * (t * 9.4 + p * 1.3).cos();
        let side = 0.035 * (t * 4.4 + p * 1.5).cos();
        transform.translation = flame.base + Vec3::new(side, 0.015 * (t * 8.0 + p).sin(), sway);
        transform.scale = Vec3::new(
            flame.base_scale.x * (1.0 + 0.10 * (t * 6.2 + p).sin()),
            flame.base_scale.y * stretch,
            flame.base_scale.z * (1.0 + 0.10 * (t * 5.5 + p * 1.2).cos()),
        );
        transform.rotation = Quat::from_rotation_y(t * 1.4 + p)
            * Quat::from_rotation_z(0.08 * (t * 4.8 + p).sin());
    }
    for (i, mut light) in lights.iter_mut().enumerate() {
        if state.fire_on {
            let phase = i as f32 * 1.7;
            light.intensity = 180_000.0
                + 24_000.0 * (t * 11.0 + phase).sin()
                + 9_000.0 * (t * 17.0 + phase).cos();
        } else {
            light.intensity = 0.0;
        }
    }
}
