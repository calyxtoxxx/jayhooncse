use bevy::{
    core_pipeline::tonemapping::Tonemapping,
    input::mouse::{MouseMotion, MouseWheel},
    prelude::*,
    render::camera::ScalingMode,
    window::{PrimaryWindow, WindowResolution},
};

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let mut atlas = AtlasState::default();
    if args.iter().any(|arg| arg == "--3d") {
        atlas.mode = ViewMode::Explore;
    }
    if args.iter().any(|arg| arg == "--woodsboro") {
        atlas.scene = SceneId::Woodsboro;
        atlas.reset_view();
    }

    App::new()
        .add_plugins(
            DefaultPlugins
                .set(WindowPlugin {
                    primary_window: Some(Window {
                        title: "JAYHOON ATLAS — 2.5D / 3D prebuild".into(),
                        resolution: WindowResolution::new(1440.0, 900.0),
                        ..default()
                    }),
                    ..default()
                })
                .set(AssetPlugin {
                    file_path: "assets".into(),
                    ..default()
                }),
        )
        .insert_resource(ClearColor(Color::BLACK))
        .insert_resource(AmbientLight {
            color: Color::srgb(0.66, 0.76, 0.95),
            brightness: 700.0,
        })
        .insert_resource(atlas)
        .add_systems(Startup, setup)
        .add_systems(
            Update,
            (
                handle_keys,
                handle_mouse,
                apply_camera,
                show_plates,
                show_dioramas,
                apply_look,
                update_title,
                update_subtitle,
                update_mode,
                update_controls,
                update_footer,
            ),
        )
        .run();
}

// ---------------------------------------------------------------------------
// State
// ---------------------------------------------------------------------------

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
enum SceneId {
    Ashidori,
    Woodsboro,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
enum ViewMode {
    Plate,
    Explore,
}

#[derive(Resource)]
struct AtlasState {
    scene: SceneId,
    mode: ViewMode,
    plate_offset: Vec2,
    plate_zoom: f32,
    target: Vec3,
    yaw: f32,
    pitch: f32,
    distance: f32,
}

impl Default for AtlasState {
    fn default() -> Self {
        let mut state = Self {
            scene: SceneId::Ashidori,
            mode: ViewMode::Plate,
            plate_offset: Vec2::ZERO,
            plate_zoom: 10.0,
            target: Vec3::ZERO,
            yaw: 0.0,
            pitch: 0.4,
            distance: 55.0,
        };
        state.reset_view();
        state
    }
}

impl AtlasState {
    fn reset_view(&mut self) {
        self.plate_offset = Vec2::ZERO;
        self.plate_zoom = 10.0;
        let (target, yaw, pitch, distance) = self.scene.orbit();
        self.target = target;
        self.yaw = yaw;
        self.pitch = pitch;
        self.distance = distance;
    }
}

impl SceneId {
    fn title(self) -> &'static str {
        match self {
            Self::Ashidori => "Ashidori, August",
            Self::Woodsboro => "Woodsboro, 1996",
        }
    }

    fn subtitle(self) -> &'static str {
        match self {
            Self::Ashidori => "a rural summer that came back wrong",
            Self::Woodsboro => "an ordinary house. an ordinary night.",
        }
    }

    fn footer(self) -> &'static str {
        match self {
            Self::Ashidori => "4:17 PM  ·  31°C  ·  cicadas",
            Self::Woodsboro => "7:42 PM  ·  64°F  ·  no cars",
        }
    }

    fn sky(self) -> Color {
        match self {
            Self::Ashidori => Color::srgb(0.35, 0.55, 0.80),
            Self::Woodsboro => Color::srgb(0.035, 0.055, 0.105),
        }
    }

    fn ambient(self) -> (f32, Color) {
        match self {
            Self::Ashidori => (220.0, Color::srgb(0.68, 0.78, 0.95)),
            Self::Woodsboro => (950.0, Color::srgb(0.45, 0.55, 0.80)),
        }
    }

    fn orbit(self) -> (Vec3, f32, f32, f32) {
        match self {
            Self::Ashidori => (Vec3::new(0.0, 1.5, -12.0), 0.28, 0.42, 55.0),
            Self::Woodsboro => (Vec3::new(4.0, 1.3, -8.5), -0.28, 0.26, 36.0),
        }
    }
}

// ---------------------------------------------------------------------------
// Components
// ---------------------------------------------------------------------------

#[derive(Component)]
struct SceneCamera;

#[derive(Component)]
struct Plate(SceneId);

#[derive(Component)]
struct DioramaRoot(SceneId);

#[derive(Component)]
struct TitleText;

#[derive(Component)]
struct SubtitleText;

#[derive(Component)]
struct ModeText;

#[derive(Component)]
struct ControlsText;

#[derive(Component)]
struct FooterText;

// ---------------------------------------------------------------------------
// Setup
// ---------------------------------------------------------------------------

struct Kit {
    cube: Handle<Mesh>,
    sphere: Handle<Mesh>,
    cylinder: Handle<Mesh>,
    cone: Handle<Mesh>,
    plane: Handle<Mesh>,
}

fn setup(
    mut commands: Commands,
    mut meshes: ResMut<Assets<Mesh>>,
    mut materials: ResMut<Assets<StandardMaterial>>,
    asset_server: Res<AssetServer>,
) {
    let kit = Kit {
        cube: meshes.add(Cuboid::new(1.0, 1.0, 1.0)),
        sphere: meshes.add(Sphere::new(0.5).mesh().uv(20, 12)),
        cylinder: meshes.add(Cylinder::new(0.5, 1.0)),
        cone: meshes.add(Cone::new(0.5, 1.0)),
        plane: meshes.add(Plane3d::default().mesh().size(1.0, 1.0)),
    };

    // The two 2.5D art plates. They are unlit and sit behind the 3D massing.
    for (scene, file) in [
        (SceneId::Ashidori, "stages/asidori.jpg"),
        (SceneId::Woodsboro, "stages/woodsboro.jpg"),
    ] {
        let material = materials.add(StandardMaterial {
            base_color_texture: Some(asset_server.load(file)),
            unlit: true,
            cull_mode: None,
            ..default()
        });
        commands.spawn((
            Mesh3d(meshes.add(Rectangle::new(16.0, 9.0))),
            MeshMaterial3d(material),
            Transform::from_xyz(0.0, 0.0, 0.0),
            Visibility::Hidden,
            Plate(scene),
        ));
    }

    commands.spawn((
        Camera3d::default(),
        IsDefaultUiCamera,
        SceneCamera,
        Tonemapping::AcesFitted,
        Projection::Perspective(PerspectiveProjection::default()),
        Transform::from_xyz(0.0, 0.0, 10.0),
    ));

    let kominka: Handle<Scene> = asset_server.load(
        GltfAssetLabel::Scene(0).from_asset("models/kominka.glb"),
    );
    let suburban: Handle<Scene> = asset_server.load(
        GltfAssetLabel::Scene(0).from_asset("models/woodsboro-house.glb"),
    );

    build_asidori(&mut commands, &mut materials, &kit, kominka);
    build_woodsboro(&mut commands, &mut materials, &kit, suburban);
    build_ui(&mut commands, &asset_server);
}

fn material(materials: &mut Assets<StandardMaterial>, color: Color) -> Handle<StandardMaterial> {
    materials.add(StandardMaterial {
        base_color: color,
        perceptual_roughness: 0.95,
        ..default()
    })
}

fn add_part(
    commands: &mut Commands,
    parent: Entity,
    mesh: &Handle<Mesh>,
    material: &Handle<StandardMaterial>,
    translation: Vec3,
    scale: Vec3,
    rotation: Quat,
) {
    let child = commands
        .spawn((
            Mesh3d(mesh.clone()),
            MeshMaterial3d(material.clone()),
            Transform {
                translation,
                rotation,
                scale,
            },
        ))
        .id();
    commands.entity(parent).add_child(child);
}

fn add_glb(
    commands: &mut Commands,
    parent: Entity,
    scene: Handle<Scene>,
    translation: Vec3,
    yaw: f32,
    scale: f32,
) {
    let child = commands
        .spawn((
            SceneRoot(scene),
            Transform {
                translation,
                rotation: Quat::from_rotation_y(yaw),
                scale: Vec3::splat(scale),
            },
        ))
        .id();
    commands.entity(parent).add_child(child);
}

fn add_tree(
    commands: &mut Commands,
    parent: Entity,
    kit: &Kit,
    trunk: &Handle<StandardMaterial>,
    leaves: &Handle<StandardMaterial>,
    position: Vec3,
    height: f32,
) {
    add_part(
        commands,
        parent,
        &kit.cylinder,
        trunk,
        position + Vec3::new(0.0, height * 0.5, 0.0),
        Vec3::new(0.45, height, 0.45),
        Quat::IDENTITY,
    );
    for (i, (y, radius, cone_height)) in [
        (height * 0.72, 2.2, 4.2),
        (height * 0.95, 1.7, 3.6),
        (height * 1.17, 1.15, 2.8),
    ]
    .into_iter()
    .enumerate()
    {
        let _ = i;
        add_part(
            commands,
            parent,
            &kit.cone,
            leaves,
            position + Vec3::new(0.0, y, 0.0),
            Vec3::new(radius, cone_height, radius),
            Quat::IDENTITY,
        );
    }
}

fn add_pole(
    commands: &mut Commands,
    parent: Entity,
    kit: &Kit,
    wood: &Handle<StandardMaterial>,
    wire: &Handle<StandardMaterial>,
    soot: &Handle<StandardMaterial>,
    position: Vec3,
) {
    add_part(
        commands,
        parent,
        &kit.cylinder,
        wood,
        position + Vec3::new(0.0, 5.5, 0.0),
        Vec3::new(0.36, 11.0, 0.36),
        Quat::IDENTITY,
    );
    add_part(
        commands,
        parent,
        &kit.cube,
        wood,
        position + Vec3::new(0.0, 9.9, 0.0),
        Vec3::new(2.1, 0.16, 0.18),
        Quat::IDENTITY,
    );
    add_part(
        commands,
        parent,
        &kit.cube,
        wood,
        position + Vec3::new(0.0, 8.9, 0.0),
        Vec3::new(1.1, 0.14, 0.16),
        Quat::IDENTITY,
    );
    for (x, y) in [(-0.95, 9.55), (0.95, 9.55), (0.0, 8.55)] {
        add_part(
            commands,
            parent,
            &kit.sphere,
            soot,
            position + Vec3::new(x, y, 0.0),
            Vec3::splat(0.2),
            Quat::IDENTITY,
        );
    }
    let _ = wire;
}

fn add_person(
    commands: &mut Commands,
    parent: Entity,
    kit: &Kit,
    shirt: &Handle<StandardMaterial>,
    skin: &Handle<StandardMaterial>,
    hair: &Handle<StandardMaterial>,
    trousers: &Handle<StandardMaterial>,
    position: Vec3,
    yaw: f32,
) -> Entity {
    let root = commands
        .spawn((
            Transform {
                translation: position,
                rotation: Quat::from_rotation_y(yaw),
                ..default()
            },
            Visibility::Visible,
        ))
        .id();
    commands.entity(parent).add_child(root);

    // legs
    for x in [-0.16, 0.16] {
        add_part(
            commands,
            root,
            &kit.cube,
            trousers,
            Vec3::new(x, 0.47, 0.0),
            Vec3::new(0.24, 0.94, 0.28),
            Quat::IDENTITY,
        );
    }
    // torso
    add_part(
        commands,
        root,
        &kit.cube,
        shirt,
        Vec3::new(0.0, 1.34, 0.0),
        Vec3::new(0.68, 0.82, 0.36),
        Quat::IDENTITY,
    );
    // arms
    for x in [-0.43, 0.43] {
        add_part(
            commands,
            root,
            &kit.cube,
            shirt,
            Vec3::new(x, 1.33, 0.0),
            Vec3::new(0.18, 0.74, 0.24),
            Quat::IDENTITY,
        );
    }
    // neck and head
    add_part(
        commands,
        root,
        &kit.cylinder,
        skin,
        Vec3::new(0.0, 1.79, 0.0),
        Vec3::new(0.16, 0.18, 0.16),
        Quat::IDENTITY,
    );
    add_part(
        commands,
        root,
        &kit.sphere,
        skin,
        Vec3::new(0.0, 2.05, 0.0),
        Vec3::new(0.38, 0.44, 0.38),
        Quat::IDENTITY,
    );
    // hair
    add_part(
        commands,
        root,
        &kit.sphere,
        hair,
        Vec3::new(0.0, 2.23, -0.02),
        Vec3::new(0.41, 0.27, 0.41),
        Quat::IDENTITY,
    );
    root
}

// ---------------------------------------------------------------------------
// Ashidori, August
// ---------------------------------------------------------------------------

fn build_asidori(
    commands: &mut Commands,
    materials: &mut Assets<StandardMaterial>,
    kit: &Kit,
    house: Handle<Scene>,
) -> Entity {
    let root = commands
        .spawn((Transform::default(), Visibility::Hidden, DioramaRoot(SceneId::Ashidori)))
        .id();

    let ground = material(materials, Color::srgb(0.15, 0.25, 0.10));
    let paddy = material(materials, Color::srgb(0.22, 0.38, 0.11));
    let paddy_row = material(materials, Color::srgb(0.13, 0.27, 0.08));
    let asphalt = material(materials, Color::srgb(0.16, 0.17, 0.18));
    let concrete = material(materials, Color::srgb(0.48, 0.47, 0.41));
    let wood = material(materials, Color::srgb(0.36, 0.25, 0.16));
    let wood_dark = material(materials, Color::srgb(0.21, 0.15, 0.10));
    let cedar = material(materials, Color::srgb(0.10, 0.22, 0.12));
    let mountain = material(materials, Color::srgb(0.16, 0.27, 0.19));
    let wet_black = materials.add(StandardMaterial {
        base_color: Color::srgb(0.015, 0.012, 0.012),
        perceptual_roughness: 0.12,
        ..default()
    });
    let red_eye = materials.add(StandardMaterial {
        base_color: Color::srgb(0.75, 0.02, 0.04),
        emissive: LinearRgba::new(2.5, 0.05, 0.08, 1.0),
        perceptual_roughness: 0.2,
        ..default()
    });
    let shirt_white = material(materials, Color::srgb(0.82, 0.80, 0.73));
    let shirt_blue = material(materials, Color::srgb(0.15, 0.24, 0.42));
    let skin = material(materials, Color::srgb(0.72, 0.53, 0.39));
    let hair = material(materials, Color::srgb(0.035, 0.03, 0.03));
    let trousers = material(materials, Color::srgb(0.075, 0.08, 0.10));

    // land and rice fields
    add_part(commands, root, &kit.plane, &ground, Vec3::ZERO, Vec3::new(260.0, 1.0, 260.0), Quat::IDENTITY);
    for (cx, cz, w, d) in [
        (-19.0, 4.0, 26.0, 34.0),
        (25.0, 11.0, 22.0, 22.0),
        (-35.0, -29.0, 20.0, 28.0),
        (8.0, -43.0, 22.0, 16.0),
    ] {
        add_part(commands, root, &kit.cube, &paddy, Vec3::new(cx, 0.025, cz), Vec3::new(w, 0.05, d), Quat::IDENTITY);
        let rows = 13;
        for row in 0..rows {
            let z = cz - d * 0.46 + d * 0.92 * (row as f32 / (rows - 1) as f32);
            add_part(
                commands,
                root,
                &kit.cube,
                &paddy_row,
                Vec3::new(cx, 0.065, z),
                Vec3::new(w - 1.2, 0.035, 0.24),
                Quat::IDENTITY,
            );
        }
    }

    // narrow road and irrigation channels
    for i in 0..19 {
        let t = i as f32;
        let z = 31.0 - t * 5.1;
        let x = -0.5 + (z * 0.045).sin() * 2.4;
        add_part(commands, root, &kit.cube, &asphalt, Vec3::new(x, 0.055, z), Vec3::new(4.4, 0.08, 5.7), Quat::from_rotation_y(-(z * 0.045).cos() * 0.105));
        for side in [-2.55_f32, 2.55_f32] {
            add_part(commands, root, &kit.cube, &concrete, Vec3::new(x + side, 0.025, z), Vec3::new(0.36, 0.07, 5.5), Quat::IDENTITY);
            add_part(commands, root, &kit.cube, &wet_black, Vec3::new(x + side + side.signum() * 0.55, 0.04, z), Vec3::new(0.62, 0.025, 5.4), Quat::IDENTITY);
        }
    }

    // mountain wall and cedar forest
    add_part(commands, root, &kit.sphere, &mountain, Vec3::new(30.0, -10.0, -92.0), Vec3::new(92.0, 34.0, 44.0), Quat::IDENTITY);
    add_part(commands, root, &kit.sphere, &mountain, Vec3::new(-55.0, -14.0, -100.0), Vec3::new(66.0, 28.0, 42.0), Quat::IDENTITY);
    for (i, x) in [27.0_f32, 32.0, 38.0, 44.0, 50.0, 57.0, 64.0, 72.0, 81.0, 91.0, 102.0].into_iter().enumerate() {
        let z = -14.0 - (i as f32) * 3.5;
        add_tree(commands, root, kit, &wood_dark, &cedar, Vec3::new(x, 0.0, z), 10.0 + (i % 3) as f32);
    }
    for (i, (x, z)) in [
        (17.0, -53.0), (23.0, -57.0), (30.0, -61.0), (39.0, -66.0), (49.0, -70.0),
        (60.0, -74.0), (74.0, -78.0), (91.0, -82.0),
    ]
    .into_iter()
    .enumerate()
    {
        add_tree(commands, root, kit, &wood_dark, &cedar, Vec3::new(x, 0.0, z), 10.5 + (i % 3) as f32);
    }

    // the house and bus stop
    add_glb(commands, root, house, Vec3::new(13.0, 0.0, -14.0), -0.18, 1.85);

    let stone = material(materials, Color::srgb(0.55, 0.54, 0.49));
    add_part(commands, root, &kit.cube, &stone, Vec3::new(6.7, 0.08, -0.7), Vec3::new(5.2, 0.16, 3.0), Quat::IDENTITY);
    for x in [4.5, 8.9] {
        for z in [-1.9, 0.5] {
            add_part(commands, root, &kit.cube, &wood, Vec3::new(x, 1.45, z), Vec3::new(0.18, 2.9, 0.18), Quat::IDENTITY);
        }
    }
    add_part(commands, root, &kit.cube, &wood_dark, Vec3::new(6.7, 2.95, -0.7), Vec3::new(5.0, 0.2, 2.7), Quat::IDENTITY);
    add_part(commands, root, &kit.cube, &wood, Vec3::new(6.7, 1.45, -2.0), Vec3::new(4.5, 2.5, 0.14), Quat::IDENTITY);
    add_part(commands, root, &kit.cube, &wood_dark, Vec3::new(6.7, 0.65, 0.25), Vec3::new(3.6, 0.14, 0.56), Quat::IDENTITY);
    for x in [5.0, 8.3] {
        add_part(commands, root, &kit.cube, &wood, Vec3::new(x, 0.32, 0.25), Vec3::new(0.18, 0.64, 0.18), Quat::IDENTITY);
    }
    // a small notice board at the stop
    add_part(commands, root, &kit.cube, &wood_dark, Vec3::new(4.2, 1.5, -0.8), Vec3::new(0.12, 1.4, 1.7), Quat::IDENTITY);

    // utility poles along the road
    let poles = [
        Vec3::new(3.9, 0.0, 17.0),
        Vec3::new(4.9, 0.0, 2.0),
        Vec3::new(5.3, 0.0, -12.0),
        Vec3::new(5.7, 0.0, -27.0),
        Vec3::new(6.1, 0.0, -43.0),
    ];
    for p in poles {
        add_pole(commands, root, kit, &wood_dark, &wet_black, &stone, p);
    }
    for pair in poles.windows(2) {
        let a = pair[0];
        let b = pair[1];
        let mid = (a + b) * 0.5;
        add_part(commands, root, &kit.cube, &wet_black, Vec3::new(mid.x, 9.9, mid.z), Vec3::new(0.035, 0.035, (b.z - a.z).abs()), Quat::IDENTITY);
    }

    // the black seam under the cedars — subtle, not a monster
    let seam = Vec3::new(25.0, 0.25, -33.0);
    for (i, (x, y, z, s)) in [
        (0.0, 0.5, 0.0, 1.1),
        (0.8, 0.35, 0.4, 0.75),
        (-0.8, 0.3, 0.5, 0.7),
        (0.3, 0.9, -0.5, 0.65),
        (-0.4, 0.7, -0.9, 0.6),
        (1.3, 0.18, -0.5, 0.55),
    ]
    .into_iter()
    .enumerate()
    {
        let _ = i;
        add_part(
            commands,
            root,
            &kit.sphere,
            &wet_black,
            seam + Vec3::new(x, y, z),
            Vec3::new(s, s * 0.7, s * 1.2),
            Quat::IDENTITY,
        );
    }
    add_part(commands, root, &kit.sphere, &red_eye, seam + Vec3::new(0.2, 0.8, -0.2), Vec3::new(0.17, 0.13, 0.12), Quat::IDENTITY);

    // the two boys at the bus stop
    add_person(commands, root, kit, &shirt_white, &skin, &hair, &trousers, Vec3::new(5.55, 0.08, 0.45), -0.25);
    add_person(commands, root, kit, &shirt_blue, &skin, &hair, &trousers, Vec3::new(7.35, 0.08, 0.9), 0.15);

    // hard summer sun
    let sun = commands
        .spawn((
            DirectionalLight {
                illuminance: 22_000.0,
                color: Color::srgb(1.0, 0.91, 0.76),
                shadows_enabled: true,
                ..default()
            },
            Transform::from_xyz(-35.0, 62.0, 35.0).looking_at(Vec3::ZERO, Vec3::Y),
        ))
        .id();
    commands.entity(root).add_child(sun);

    root
}

// ---------------------------------------------------------------------------
// Woodsboro, 1996
// ---------------------------------------------------------------------------

fn build_woodsboro(
    commands: &mut Commands,
    materials: &mut Assets<StandardMaterial>,
    kit: &Kit,
    house: Handle<Scene>,
) -> Entity {
    let root = commands
        .spawn((Transform::default(), Visibility::Hidden, DioramaRoot(SceneId::Woodsboro)))
        .id();

    let lawn = material(materials, Color::srgb(0.11, 0.17, 0.09));
    let asphalt = material(materials, Color::srgb(0.11, 0.12, 0.13));
    let sidewalk = material(materials, Color::srgb(0.34, 0.35, 0.34));
    let fence = material(materials, Color::srgb(0.75, 0.74, 0.66));
    let bark = material(materials, Color::srgb(0.11, 0.08, 0.06));
    let oak = material(materials, Color::srgb(0.08, 0.18, 0.09));
    let black = materials.add(StandardMaterial {
        base_color: Color::srgb(0.012, 0.012, 0.015),
        perceptual_roughness: 0.9,
        ..default()
    });
    let bone = materials.add(StandardMaterial {
        base_color: Color::srgb(0.86, 0.84, 0.76),
        perceptual_roughness: 0.3,
        ..default()
    });
    let warm = materials.add(StandardMaterial {
        base_color: Color::srgb(1.0, 0.72, 0.35),
        emissive: LinearRgba::new(3.2, 1.8, 0.55, 1.0),
        perceptual_roughness: 0.55,
        ..default()
    });
    let road_light = materials.add(StandardMaterial {
        base_color: Color::srgb(0.75, 0.85, 1.0),
        emissive: LinearRgba::new(1.3, 1.7, 2.5, 1.0),
        perceptual_roughness: 0.5,
        ..default()
    });

    // lawn and road
    add_part(commands, root, &kit.plane, &lawn, Vec3::ZERO, Vec3::new(240.0, 1.0, 240.0), Quat::IDENTITY);
    for i in 0..17 {
        let t = i as f32;
        let z = 34.0 - t * 4.8;
        let x = -1.0 - (z * 0.035).sin() * 1.3;
        add_part(commands, root, &kit.cube, &asphalt, Vec3::new(x, 0.055, z), Vec3::new(7.5, 0.08, 5.4), Quat::from_rotation_y(-(z * 0.035).cos() * 0.09));
        add_part(commands, root, &kit.cube, &sidewalk, Vec3::new(x - 4.2, 0.045, z), Vec3::new(1.4, 0.09, 5.3), Quat::IDENTITY);
        add_part(commands, root, &kit.cube, &sidewalk, Vec3::new(x + 4.2, 0.045, z), Vec3::new(1.4, 0.09, 5.3), Quat::IDENTITY);
    }

    // the house
    add_glb(commands, root, house, Vec3::new(12.0, 0.0, -17.0), -0.2, 1.7);

    // white picket fence along the front
    for i in 0..38 {
        let x = 0.5 + i as f32 * 0.62;
        add_part(commands, root, &kit.cube, &fence, Vec3::new(x, 0.55, 1.6), Vec3::new(0.16, 1.1, 0.16), Quat::IDENTITY);
    }
    for y in [0.42, 0.8] {
        add_part(commands, root, &kit.cube, &fence, Vec3::new(12.0, y, 1.6), Vec3::new(23.4, 0.12, 0.1), Quat::IDENTITY);
    }

    // oak trees
    for (x, z, h) in [
        (28.0, -4.0, 9.0),
        (-20.0, -2.0, 8.0),
        (5.0, -32.0, 8.0),
        (34.0, -24.0, 10.0),
        (-14.0, -39.0, 9.0),
        (45.0, -46.0, 10.0),
    ] {
        add_oak(commands, root, kit, &bark, &oak, Vec3::new(x, 0.0, z), h);
    }

    // the figure under the oak
    add_ghostface(commands, root, kit, &black, &bone, Vec3::new(26.0, 0.0, -3.8));

    // mailbox and a porch light
    add_part(commands, root, &kit.cube, &bark, Vec3::new(0.2, 0.7, 6.8), Vec3::new(0.14, 1.4, 0.14), Quat::IDENTITY);
    add_part(commands, root, &kit.cube, &fence, Vec3::new(0.2, 1.5, 6.8), Vec3::new(0.5, 0.32, 0.8), Quat::IDENTITY);
    add_part(commands, root, &kit.sphere, &warm, Vec3::new(7.8, 2.9, -12.0), Vec3::new(0.28, 0.42, 0.28), Quat::IDENTITY);
    // street lamp
    add_part(commands, root, &kit.cylinder, &bark, Vec3::new(-7.0, 3.5, 11.0), Vec3::new(0.22, 7.0, 0.22), Quat::IDENTITY);
    add_part(commands, root, &kit.sphere, &road_light, Vec3::new(-7.0, 7.1, 11.0), Vec3::new(0.36, 0.36, 0.36), Quat::IDENTITY);

    // cool moon and two pools of warm practical light
    let moon = commands
        .spawn((
            DirectionalLight {
                illuminance: 18_000.0,
                color: Color::srgb(0.46, 0.58, 0.84),
                shadows_enabled: true,
                ..default()
            },
            Transform::from_xyz(32.0, 55.0, 20.0).looking_at(Vec3::ZERO, Vec3::Y),
        ))
        .id();
    commands.entity(root).add_child(moon);

    let porch = commands
        .spawn((
            PointLight {
                intensity: 85_000.0,
                range: 24.0,
                color: Color::srgb(1.0, 0.56, 0.27),
                shadows_enabled: true,
                ..default()
            },
            Transform::from_xyz(7.8, 2.9, -11.8),
        ))
        .id();
    commands.entity(root).add_child(porch);

    // a little warm spill on the front of the house
    let house_spill = commands
        .spawn((
            PointLight {
                intensity: 80_000.0,
                range: 20.0,
                color: Color::srgb(1.0, 0.66, 0.36),
                shadows_enabled: false,
                ..default()
            },
            Transform::from_xyz(9.0, 3.4, -7.0),
        ))
        .id();
    commands.entity(root).add_child(house_spill);

    let street = commands
        .spawn((
            PointLight {
                intensity: 40_000.0,
                range: 26.0,
                color: Color::srgb(0.62, 0.75, 1.0),
                shadows_enabled: true,
                ..default()
            },
            Transform::from_xyz(-7.0, 7.0, 11.0),
        ))
        .id();
    commands.entity(root).add_child(street);

    root
}

fn add_oak(
    commands: &mut Commands,
    parent: Entity,
    kit: &Kit,
    bark: &Handle<StandardMaterial>,
    leaves: &Handle<StandardMaterial>,
    position: Vec3,
    height: f32,
) {
    add_part(
        commands,
        parent,
        &kit.cylinder,
        bark,
        position + Vec3::new(0.0, height * 0.36, 0.0),
        Vec3::new(0.85, height * 0.72, 0.85),
        Quat::IDENTITY,
    );
    for (x, y, z, sx, sy, sz) in [
        (0.0, height * 0.80, 0.0, 5.6, 3.4, 5.2),
        (-3.0, height * 0.75, 1.0, 4.0, 2.8, 4.2),
        (3.2, height * 0.78, -1.0, 4.4, 2.9, 4.4),
        (0.0, height * 0.93, 0.0, 4.0, 2.8, 3.8),
        (-1.5, height * 0.72, -3.0, 3.3, 2.4, 3.5),
    ] {
        add_part(
            commands,
            parent,
            &kit.sphere,
            leaves,
            position + Vec3::new(x, y, z),
            Vec3::new(sx, sy, sz),
            Quat::IDENTITY,
        );
    }
}

fn add_ghostface(
    commands: &mut Commands,
    parent: Entity,
    kit: &Kit,
    black: &Handle<StandardMaterial>,
    bone: &Handle<StandardMaterial>,
    position: Vec3,
) {
    // robe, hood and the bone-white mask — a small distant shape, not a gore prop
    add_part(commands, parent, &kit.cylinder, black, position + Vec3::new(0.0, 1.15, 0.0), Vec3::new(1.15, 2.3, 0.9), Quat::IDENTITY);
    add_part(commands, parent, &kit.sphere, black, position + Vec3::new(0.0, 2.2, 0.0), Vec3::new(0.8, 1.0, 0.72), Quat::IDENTITY);
    add_part(commands, parent, &kit.sphere, bone, position + Vec3::new(0.0, 2.24, 0.34), Vec3::new(0.37, 0.64, 0.15), Quat::IDENTITY);
    for sx in [-0.11, 0.11] {
        add_part(commands, parent, &kit.sphere, black, position + Vec3::new(sx, 2.35, 0.445), Vec3::new(0.055, 0.10, 0.025), Quat::IDENTITY);
    }
    add_part(commands, parent, &kit.sphere, black, position + Vec3::new(0.0, 2.08, 0.45), Vec3::new(0.08, 0.14, 0.03), Quat::IDENTITY);
}

// ---------------------------------------------------------------------------
// UI
// ---------------------------------------------------------------------------

fn ui_font(asset_server: &AssetServer, file: &str) -> Handle<Font> {
    asset_server.load(file)
}

fn add_ui_text(
    commands: &mut Commands,
    parent: Entity,
    text: &str,
    font: Handle<Font>,
    size: f32,
    color: Color,
) -> Entity {
    let entity = commands
        .spawn((Text::new(text), TextFont { font, font_size: size, ..default() }, TextColor(color)))
        .id();
    commands.entity(parent).add_child(entity);
    entity
}

fn build_ui(commands: &mut Commands, asset_server: &AssetServer) {
    let serif = ui_font(asset_server, "fonts/Georgia.ttf");
    let italic = ui_font(asset_server, "fonts/Georgia-Italic.ttf");
    let sans = ui_font(asset_server, "fonts/SegoeUI.ttf");
    let cream = Color::srgb(0.94, 0.90, 0.81);
    let muted = Color::srgb(0.78, 0.73, 0.64);
    let gold = Color::srgb(0.84, 0.67, 0.42);

    let panel_bg = Color::srgba(0.015, 0.02, 0.035, 0.76);

    let top_left = commands
        .spawn((
            Node {
                position_type: PositionType::Absolute,
                top: Val::Px(28.0),
                left: Val::Px(28.0),
                flex_direction: FlexDirection::Column,
                padding: UiRect::all(Val::Px(16.0)),
                row_gap: Val::Px(1.0),
                ..default()
            },
            BackgroundColor(panel_bg),
            BorderRadius::all(Val::Px(2.0)),
        ))
        .id();
    let label = add_ui_text(commands, top_left, "JAYHOON  /  ATLAS", sans.clone(), 12.0, gold);
    commands.entity(label).insert(UiLabel);

    let title = add_ui_text(commands, top_left, "Ashidori, August", serif.clone(), 46.0, cream);
    commands.entity(title).insert(TitleText);
    let subtitle = add_ui_text(commands, top_left, "a rural summer that came back wrong", italic, 21.0, muted);
    commands.entity(subtitle).insert(SubtitleText);

    let top_right = commands
        .spawn((
            Node {
                position_type: PositionType::Absolute,
                top: Val::Px(28.0),
                right: Val::Px(28.0),
                flex_direction: FlexDirection::Column,
                align_items: AlignItems::FlexEnd,
                padding: UiRect::all(Val::Px(14.0)),
                row_gap: Val::Px(2.0),
                ..default()
            },
            BackgroundColor(panel_bg),
            BorderRadius::all(Val::Px(2.0)),
        ))
        .id();
    let label = add_ui_text(commands, top_right, "VIEW", sans.clone(), 11.0, gold);
    let _ = label;
    let mode = add_ui_text(commands, top_right, "2.5D PLATE", sans.clone(), 17.0, cream);
    commands.entity(mode).insert(ModeText);

    let bottom_left = commands
        .spawn((
            Node {
                position_type: PositionType::Absolute,
                bottom: Val::Px(26.0),
                left: Val::Px(28.0),
                flex_direction: FlexDirection::Column,
                padding: UiRect::all(Val::Px(12.0)),
                ..default()
            },
            BackgroundColor(panel_bg),
            BorderRadius::all(Val::Px(2.0)),
        ))
        .id();
    let controls = add_ui_text(commands, bottom_left, "DRAG pan  ·  SCROLL zoom  ·  TAB enter 3D  ·  1 / 2 worlds", sans.clone(), 14.0, cream);
    commands.entity(controls).insert(ControlsText);

    let bottom_right = commands
        .spawn((
            Node {
                position_type: PositionType::Absolute,
                bottom: Val::Px(26.0),
                right: Val::Px(28.0),
                flex_direction: FlexDirection::Column,
                align_items: AlignItems::FlexEnd,
                padding: UiRect::all(Val::Px(12.0)),
                ..default()
            },
            BackgroundColor(panel_bg),
            BorderRadius::all(Val::Px(2.0)),
        ))
        .id();
    let footer = add_ui_text(commands, bottom_right, "4:17 PM  ·  31°C  ·  cicadas", sans, 14.0, cream);
    commands.entity(footer).insert(FooterText);
}

#[derive(Component)]
struct UiLabel;

// ---------------------------------------------------------------------------
// Interaction
// ---------------------------------------------------------------------------

fn handle_keys(keys: Res<ButtonInput<KeyCode>>, time: Res<Time>, mut state: ResMut<AtlasState>) {
    if keys.just_pressed(KeyCode::Tab) {
        state.mode = match state.mode {
            ViewMode::Plate => ViewMode::Explore,
            ViewMode::Explore => ViewMode::Plate,
        };
    }
    if keys.just_pressed(KeyCode::Digit1) {
        state.scene = SceneId::Ashidori;
        state.reset_view();
    }
    if keys.just_pressed(KeyCode::Digit2) {
        state.scene = SceneId::Woodsboro;
        state.reset_view();
    }

    if state.mode != ViewMode::Explore {
        return;
    }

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
    if keys.pressed(KeyCode::KeyE) {
        axis.y += 1.0;
    }
    if keys.pressed(KeyCode::KeyQ) {
        axis.y -= 1.0;
    }
    if axis == Vec3::ZERO {
        return;
    }

    let forward = Vec3::new(-state.yaw.sin(), 0.0, -state.yaw.cos());
    let right = Vec3::new(state.yaw.cos(), 0.0, -state.yaw.sin());
    let mut movement = forward * axis.z + right * axis.x + Vec3::Y * axis.y;
    if movement.length_squared() > 0.0 {
        movement = movement.normalize();
    }
    let fast = keys.pressed(KeyCode::ShiftLeft) || keys.pressed(KeyCode::ShiftRight);
    let speed = if fast { 42.0 } else { 18.0 } * time.delta_secs();
    state.target += movement * speed;
    state.target.x = state.target.x.clamp(-80.0, 80.0);
    state.target.y = state.target.y.clamp(0.6, 24.0);
    state.target.z = state.target.z.clamp(-95.0, 55.0);
}

fn handle_mouse(
    mut motion: EventReader<MouseMotion>,
    mut wheel: EventReader<MouseWheel>,
    buttons: Res<ButtonInput<MouseButton>>,
    windows: Query<&Window, With<PrimaryWindow>>,
    mut state: ResMut<AtlasState>,
) {
    let delta = motion.read().fold(Vec2::ZERO, |acc, event| acc + event.delta);
    let scroll: f32 = wheel.read().map(|event| event.y).sum();
    let height = windows.single().height().max(1.0);

    match state.mode {
        ViewMode::Plate => {
            if buttons.pressed(MouseButton::Left) {
                let units_per_pixel = state.plate_zoom / height;
                state.plate_offset.x -= delta.x * units_per_pixel;
                state.plate_offset.y += delta.y * units_per_pixel;
                state.plate_offset.x = state.plate_offset.x.clamp(-6.0, 6.0);
                state.plate_offset.y = state.plate_offset.y.clamp(-4.0, 4.0);
            }
            state.plate_zoom = (state.plate_zoom * (1.0 - scroll * 0.08)).clamp(5.0, 14.0);
        }
        ViewMode::Explore => {
            if buttons.pressed(MouseButton::Left) {
                state.yaw -= delta.x * 0.004;
                state.pitch = (state.pitch + delta.y * 0.004).clamp(0.10, 1.35);
            }
            state.distance = (state.distance * (1.0 - scroll * 0.08)).clamp(18.0, 170.0);
        }
    }
}

fn apply_camera(
    state: Res<AtlasState>,
    mut query: Query<(&mut Transform, &mut Projection, &mut Tonemapping), With<SceneCamera>>,
) {
    let (mut transform, mut projection, mut tonemapping) = query.single_mut();

    match state.mode {
        ViewMode::Plate => {
            *projection = Projection::Orthographic(OrthographicProjection {
                scaling_mode: ScalingMode::FixedVertical {
                    viewport_height: state.plate_zoom,
                },
                ..OrthographicProjection::default_3d()
            });
            *transform = Transform::from_xyz(state.plate_offset.x, state.plate_offset.y, 10.0);
            *tonemapping = Tonemapping::None;
        }
        ViewMode::Explore => {
            *projection = Projection::Perspective(PerspectiveProjection {
                fov: 45_f32.to_radians(),
                ..default()
            });
            let dir = Vec3::new(
                state.pitch.cos() * state.yaw.sin(),
                state.pitch.sin(),
                state.pitch.cos() * state.yaw.cos(),
            );
            let position = state.target + dir * state.distance;
            *transform = Transform::from_translation(position).looking_at(state.target, Vec3::Y);
            *tonemapping = Tonemapping::AcesFitted;
        }
    }
}

fn show_plates(state: Res<AtlasState>, mut plates: Query<(&mut Visibility, &Plate)>) {
    for (mut visibility, plate) in &mut plates {
        *visibility = if state.mode == ViewMode::Plate && state.scene == plate.0 {
            Visibility::Visible
        } else {
            Visibility::Hidden
        };
    }
}

fn show_dioramas(
    state: Res<AtlasState>,
    roots: Query<(Entity, &DioramaRoot)>,
    mut all: Query<(&mut Visibility, Option<&Children>)>,
) {
    for (root, scene) in &roots {
        let visible = state.mode == ViewMode::Explore && state.scene == scene.0;
        set_subtree_visibility(root, visible, &mut all);
    }
}

fn set_subtree_visibility(
    entity: Entity,
    visible: bool,
    all: &mut Query<(&mut Visibility, Option<&Children>)>,
) {
    if let Ok((mut visibility, children)) = all.get_mut(entity) {
        *visibility = if visible {
            Visibility::Visible
        } else {
            Visibility::Hidden
        };
        if let Some(children) = children {
            let ids: Vec<Entity> = children.iter().copied().collect();
            for child in ids {
                set_subtree_visibility(child, visible, all);
            }
        }
    }
}

fn apply_look(
    state: Res<AtlasState>,
    mut clear: ResMut<ClearColor>,
    mut ambient: ResMut<AmbientLight>,
) {
    if state.mode == ViewMode::Plate {
        clear.0 = Color::BLACK;
    } else {
        clear.0 = state.scene.sky();
    }
    let (brightness, color) = state.scene.ambient();
    ambient.brightness = brightness;
    ambient.color = color;
}

// ---------------------------------------------------------------------------
// UI binding
// ---------------------------------------------------------------------------

fn update_title(state: Res<AtlasState>, mut query: Query<&mut Text, With<TitleText>>) {
    if let Ok(mut text) = query.get_single_mut() {
        text.0 = state.scene.title().to_string();
    }
}

fn update_subtitle(state: Res<AtlasState>, mut query: Query<&mut Text, With<SubtitleText>>) {
    if let Ok(mut text) = query.get_single_mut() {
        text.0 = state.scene.subtitle().to_string();
    }
}

fn update_mode(
    state: Res<AtlasState>,
    mut query: Query<(&mut Text, &mut TextColor), With<ModeText>>,
) {
    if let Ok((mut text, mut color)) = query.get_single_mut() {
        match state.mode {
            ViewMode::Plate => {
                text.0 = "2.5D PLATE".to_string();
                color.0 = Color::srgb(0.86, 0.78, 0.59);
            }
            ViewMode::Explore => {
                text.0 = "3D EXPLORATION".to_string();
                color.0 = Color::srgb(0.67, 0.88, 0.82);
            }
        }
    }
}

fn update_controls(state: Res<AtlasState>, mut query: Query<&mut Text, With<ControlsText>>) {
    if let Ok(mut text) = query.get_single_mut() {
        text.0 = match state.mode {
            ViewMode::Plate => "DRAG pan  ·  SCROLL zoom  ·  TAB enter 3D  ·  1 / 2 worlds".to_string(),
            ViewMode::Explore => "DRAG orbit  ·  WASD move  ·  Q / E height  ·  SCROLL distance  ·  TAB back".to_string(),
        };
    }
}

fn update_footer(state: Res<AtlasState>, mut query: Query<&mut Text, With<FooterText>>) {
    if let Ok(mut text) = query.get_single_mut() {
        text.0 = state.scene.footer().to_string();
    }
}
