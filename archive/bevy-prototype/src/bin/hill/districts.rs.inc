// World districts, included into world.rs so they share its private helpers.
//
// The hill is the hub. Three real, walkable districts now sit out on the
// 320 m terrain: the Candy Kingdom to the east, the Ice Kingdom to the west
// and the Grass Lands village to the south. Each has buildings, props,
// colliders, a trail back to the hill and its own lights.

pub struct DistrictAnchors {
    pub candy: Vec2,
    pub ice: Vec2,
    pub village: Vec2,
}

// Kept within a 25-40 m walk of the hill so every district is reachable in a
// few seconds. The far-ridge Candy/Ice silhouettes in add_ooo_horizon remain
// as distant backdrop.
pub const DISTRICTS: DistrictAnchors = DistrictAnchors {
    candy: Vec2::new(34.0, -20.0),
    ice: Vec2::new(-36.0, 14.0),
    village: Vec2::new(14.0, 38.0),
};

include!("kenney.rs.inc");
include!("kingdoms.rs.inc");

#[derive(Component)]
pub struct WindmillBlades {
    pub speed: f32,
    pub phase: f32,
}

pub fn district_height(x: f32, z: f32) -> f32 {
    terrain_height(x, z)
}

fn spawn_free_asset(
    commands: &mut Commands,
    asset_server: &AssetServer,
    root: Entity,
    relative: &str,
    pos: Vec3,
    yaw: f32,
    scale: f32,
) -> Entity {
    let child = commands
        .spawn((
            SceneRoot(asset_server.load(format!("free/{relative}#Scene0"))),
            Transform::from_translation(pos)
                .with_rotation(Quat::from_rotation_y(yaw))
                .with_scale(Vec3::splat(scale)),
        ))
        .id();
    commands.entity(root).add_child(child);
    child
}

/// A conforming earth trail ribbon. It follows the terrain instead of
/// floating above it, so districts read as connected rather than pasted in.
fn add_trail(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    material: &Handle<StandardMaterial>,
    points: &[(f32, f32)],
    width: f32,
) {
    let mut samples: Vec<Vec2> = Vec::new();
    for pair in points.windows(2) {
        let a = Vec2::new(pair[0].0, pair[0].1);
        let b = Vec2::new(pair[1].0, pair[1].1);
        let steps = ((a.distance(b) / 1.4).ceil() as usize).max(1);
        for i in 0..steps {
            let p = a.lerp(b, i as f32 / steps as f32);
            if samples.last().map_or(true, |q| q.distance(p) > 0.05) {
                samples.push(p);
            }
        }
    }
    if let Some(last) = points.last() {
        let p = Vec2::new(last.0, last.1);
        if samples.last().map_or(true, |q| q.distance(p) > 0.05) {
            samples.push(p);
        }
    }
    if samples.len() < 2 {
        return;
    }
    let mut positions = Vec::with_capacity(samples.len() * 2);
    let mut normals = Vec::with_capacity(samples.len() * 2);
    let mut uvs = Vec::with_capacity(samples.len() * 2);
    let mut indices = Vec::new();
    let mut walked = 0.0f32;
    for (i, p) in samples.iter().enumerate() {
        let prev = samples[i.saturating_sub(1)];
        let next = samples[(i + 1).min(samples.len() - 1)];
        let tangent = (next - prev).normalize_or_zero();
        let perp = Vec2::new(-tangent.y, tangent.x);
        if i > 0 {
            walked += samples[i - 1].distance(*p);
        }
        for side in [-1.0f32, 1.0] {
            let q = *p + perp * (width * 0.5 * side);
            let y = terrain_height(q.x, q.y) + 0.055;
            positions.push([q.x, y, q.y]);
            normals.push([0.0, 1.0, 0.0]);
            uvs.push([if side < 0.0 { 0.0 } else { 1.0 }, walked / 2.8]);
        }
        if i > 0 {
            let b = (i * 2) as u32;
            indices.extend_from_slice(&[b - 2, b, b - 1, b - 1, b, b + 1]);
        }
    }
    let mesh = Mesh::new(
        PrimitiveTopology::TriangleList,
        RenderAssetUsages::MAIN_WORLD | RenderAssetUsages::RENDER_WORLD,
    )
    .with_inserted_attribute(Mesh::ATTRIBUTE_POSITION, positions)
    .with_inserted_attribute(Mesh::ATTRIBUTE_NORMAL, normals)
    .with_inserted_attribute(Mesh::ATTRIBUTE_UV_0, uvs)
    .with_inserted_indices(Indices::U32(indices));
    let child = commands
        .spawn((
            Mesh3d(meshes.add(mesh)),
            MeshMaterial3d(material.clone()),
            NotShadowCaster,
        ))
        .id();
    commands.entity(root).add_child(child);
}

fn add_village_house(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    mats: &Mats,
    wall_mat: &Handle<StandardMaterial>,
    roof_mat: &Handle<StandardMaterial>,
    x: f32,
    z: f32,
    yaw: f32,
    w: f32,
    d: f32,
    h: f32,
    collisions: &mut CollisionWorld,
) {
    let gy = terrain_height(x, z);
    let base = Vec3::new(x, gy, z);
    let rot = Quat::from_rotation_y(yaw);
    let p = |lx: f32, ly: f32, lz: f32| base + rot * Vec3::new(lx, ly, lz);

    add_box(
        commands,
        meshes,
        root,
        wall_mat,
        Vec3::new(w, h, d),
        p(0.0, h * 0.5, 0.0),
        rot,
        0.5,
    );
    // timber corner posts and base rail
    for sx in [-1.0f32, 1.0] {
        for sz in [-1.0f32, 1.0] {
            add_box(
                commands,
                meshes,
                root,
                &mats.deck,
                Vec3::new(0.18, h + 0.06, 0.18),
                p(sx * (w * 0.5 - 0.04), h * 0.5, sz * (d * 0.5 - 0.04)),
                rot,
                0.5,
            );
        }
    }
    let rise = d * 0.38 + 0.15;
    let half = d * 0.5;
    let angle = rise.atan2(half);
    let slope = (half * half + rise * rise).sqrt() + 0.34;
    for sign in [-1.0f32, 1.0] {
        let slab_rot = rot * Quat::from_rotation_x(sign * angle);
        add_box(
            commands,
            meshes,
            root,
            roof_mat,
            Vec3::new(w + 0.55, 0.13, slope),
            p(0.0, h + rise * 0.5, sign * d * 0.25),
            slab_rot,
            0.8,
        );
        // bargeboard strip under each slope edge
        let edge_rot = rot * Quat::from_rotation_x(sign * angle);
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(w + 0.62, 0.10, 0.16),
            p(0.0, h + rise * 0.5 - 0.08, sign * d * 0.25),
            edge_rot,
            0.6,
        );
    }
    add_box(
        commands,
        meshes,
        root,
        roof_mat,
        Vec3::new(w + 0.68, 0.14, 0.22),
        p(0.0, h + rise + 0.06, 0.0),
        rot,
        0.8,
    );
    // door and lit windows on the front (local +Z)
    let front = d * 0.5 + 0.035;
    add_box(
        commands,
        meshes,
        root,
        &mats.deck,
        Vec3::new(0.78, 1.68, 0.09),
        p(0.0, 0.84, front),
        rot,
        0.6,
    );
    add_box(
        commands,
        meshes,
        root,
        &mats.iron,
        Vec3::new(0.06, 0.06, 0.05),
        p(0.27, 0.92, front + 0.07),
        rot,
        0.6,
    );
    for sx in [-0.30f32, 0.30] {
        add_box(
            commands,
            meshes,
            root,
            &mats.window,
            Vec3::new(0.50, 0.62, 0.05),
            p(sx * w, h * 0.58, front),
            rot,
            0.6,
        );
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(0.60, 0.08, 0.10),
            p(sx * w, h * 0.58 - 0.35, front + 0.02),
            rot,
            0.6,
        );
    }
    // side window
    add_box(
        commands,
        meshes,
        root,
        &mats.window,
        Vec3::new(0.05, 0.56, 0.50),
        p(w * 0.5 + 0.035, h * 0.55, 0.0),
        rot,
        0.6,
    );
    // chimney
    add_box(
        commands,
        meshes,
        root,
        &mats.stone,
        Vec3::new(0.46, 1.25, 0.46),
        p(w * 0.26, h + rise * 0.72, -d * 0.18),
        rot,
        0.7,
    );
    add_box(
        commands,
        meshes,
        root,
        &mats.iron,
        Vec3::new(0.58, 0.12, 0.58),
        p(w * 0.26, h + rise * 0.72 + 0.66, -d * 0.18),
        rot,
        0.7,
    );
    collisions.add_circle(
        x,
        z,
        (w.max(d) * 0.56).min(3.6),
        gy - 0.4,
        gy + h + rise,
    );
}

fn add_windmill(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    x: f32,
    z: f32,
    yaw: f32,
    collisions: &mut CollisionWorld,
) {
    let gy = terrain_height(x, z);
    let base = Vec3::new(x, gy, z);
    let rot = Quat::from_rotation_y(yaw);
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.stone,
        base + Vec3::new(0.0, 1.1, 0.0),
        Quat::IDENTITY,
        Vec3::new(3.4, 2.2, 3.4),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.plaster,
        base + Vec3::new(0.0, 4.6, 0.0),
        Quat::IDENTITY,
        Vec3::new(2.7, 5.2, 2.7),
        None,
    );
    // cap
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.deck,
        base + Vec3::new(0.0, 7.55, 0.0),
        Quat::IDENTITY,
        Vec3::new(3.25, 0.7, 3.25),
        None,
    );
    let hub_pos = base + rot * Vec3::new(0.0, 6.5, 1.55);
    let hub = commands
        .spawn((
            Transform::from_translation(hub_pos).with_rotation(rot),
            Visibility::Visible,
            WindmillBlades {
                speed: 0.55,
                phase: 0.0,
            },
        ))
        .id();
    commands.entity(root).add_child(hub);
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.deck,
        Vec3::new(0.0, 0.0, 0.0),
        Quat::from_rotation_x(PI * 0.5),
        Vec3::new(0.42, 0.8, 0.42),
        Some(hub),
    );
    let sail = materials.add(StandardMaterial {
        base_color: Color::srgb(0.93, 0.86, 0.68),
        perceptual_roughness: 0.95,
        double_sided: true,
        cull_mode: None,
        ..default()
    });
    for i in 0..4 {
        let arm_rot = Quat::from_rotation_z(i as f32 * PI * 0.5 + 0.35);
        let arm = commands
            .spawn((
                Transform::from_rotation(arm_rot),
                Visibility::Visible,
            ))
            .id();
        commands.entity(hub).add_child(arm);
        for (dy, len, wdt, mat) in [
            (1.9f32, 3.8f32, 0.18f32, mats.deck.clone()),
            (1.9f32, 3.2f32, 0.95f32, sail.clone()),
        ] {
            let piece = commands
                .spawn((
                    Mesh3d(meshes.add(Cuboid::new(wdt, len, 0.10))),
                    MeshMaterial3d(mat),
                    Transform::from_xyz(0.0, dy, 0.05),
                ))
                .id();
            commands.entity(arm).add_child(piece);
        }
    }
    collisions.add_circle(x, z, 1.7, gy - 0.5, gy + 8.0);
}

fn add_penguin(
    commands: &mut Commands,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    unit_sphere: &Handle<Mesh>,
    unit_cylinder: &Handle<Mesh>,
    x: f32,
    z: f32,
    yaw: f32,
    scale: f32,
) {
    let gy = terrain_height(x, z);
    let black = solid(materials, Color::srgb(0.055, 0.065, 0.085), 0.55);
    let white = solid(materials, Color::srgb(0.93, 0.94, 0.90), 0.75);
    let orange = solid(materials, Color::srgb(0.96, 0.55, 0.12), 0.6);
    let base = Transform::from_xyz(x, gy, z)
        .with_rotation(Quat::from_rotation_y(yaw))
        .with_scale(Vec3::splat(scale));
    let root_e = commands.spawn((base, Visibility::Visible)).id();
    commands.entity(root).add_child(root_e);
    // body
    add_unit_cyl(
        commands,
        unit_sphere,
        root,
        &black,
        Vec3::new(0.0, 0.55, 0.0),
        Quat::IDENTITY,
        Vec3::new(0.58, 1.05, 0.52),
        Some(root_e),
    );
    add_unit_cyl(
        commands,
        unit_sphere,
        root,
        &white,
        Vec3::new(0.0, 0.50, 0.19),
        Quat::IDENTITY,
        Vec3::new(0.40, 0.82, 0.30),
        Some(root_e),
    );
    add_unit_cyl(
        commands,
        unit_sphere,
        root,
        &black,
        Vec3::new(0.0, 1.12, 0.02),
        Quat::IDENTITY,
        Vec3::new(0.42, 0.40, 0.40),
        Some(root_e),
    );
    // eyes
    for sx in [-1.0f32, 1.0] {
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &white,
            Vec3::new(sx * 0.12, 1.16, 0.19),
            Quat::IDENTITY,
            Vec3::new(0.09, 0.11, 0.07),
            Some(root_e),
        );
    }
    // beak
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &orange,
        Vec3::new(0.0, 1.08, 0.28),
        Quat::from_rotation_x(PI * 0.5),
        Vec3::new(0.11, 0.24, 0.11),
        Some(root_e),
    );
    // wings and feet
    for sx in [-1.0f32, 1.0] {
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &black,
            Vec3::new(sx * 0.30, 0.62, 0.02),
            Quat::from_rotation_z(sx * 0.35),
            Vec3::new(0.13, 0.62, 0.28),
            Some(root_e),
        );
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            &orange,
            Vec3::new(sx * 0.16, 0.045, 0.14),
            Quat::IDENTITY,
            Vec3::new(0.20, 0.09, 0.32),
            Some(root_e),
        );
    }
}

fn add_candy_stall(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
    x: f32,
    z: f32,
    yaw: f32,
    stripe_a: &Handle<StandardMaterial>,
    stripe_b: &Handle<StandardMaterial>,
    goods: &Handle<StandardMaterial>,
    collisions: &mut CollisionWorld,
) {
    let gy = terrain_height(x, z);
    let base = Vec3::new(x, gy, z);
    let rot = Quat::from_rotation_y(yaw);
    let p = |lx: f32, ly: f32, lz: f32| base + rot * Vec3::new(lx, ly, lz);
    for sx in [-1.0f32, 1.0] {
        for sz in [-1.0f32, 1.0] {
            add_box(
                commands,
                meshes,
                root,
                &mats.deck,
                Vec3::new(0.12, 2.5, 0.12),
                p(sx * 1.25, 1.25, sz * 0.75),
                rot,
                0.6,
            );
        }
    }
    // counter
    add_box(
        commands,
        meshes,
        root,
        &mats.deck,
        Vec3::new(2.75, 0.95, 1.35),
        p(0.0, 0.48, 0.0),
        rot,
        0.7,
    );
    // striped awning: two layers of strips
    let strips = 7;
    for i in 0..strips {
        let t = (i as f32 + 0.5) / strips as f32 - 0.5;
        let mat = if i % 2 == 0 { stripe_a.clone() } else { stripe_b.clone() };
        add_box(
            commands,
            meshes,
            root,
            &mat,
            Vec3::new(0.40, 0.10, 1.95),
            p(t * 2.85, 2.52, 0.10),
            rot * Quat::from_rotation_x(-0.18),
            0.6,
        );
    }
    add_box(
        commands,
        meshes,
        root,
        stripe_a,
        Vec3::new(2.9, 0.16, 0.18),
        p(0.0, 2.66, -0.85),
        rot,
        0.6,
    );
    // goods on the counter
    for i in 0..6 {
        let t = i as f32 / 5.0 - 0.5;
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            goods,
            p(t * 2.0, 1.12, 0.18),
            Quat::IDENTITY,
            Vec3::new(0.26, 0.24, 0.26),
            None,
        );
    }
    for i in 0..3 {
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            stripe_b,
            p(-0.9 + i as f32 * 0.9, 1.35, -0.55),
            Quat::IDENTITY,
            Vec3::new(0.28, 0.65, 0.28),
            None,
        );
    }
    collisions.add_circle(x, z, 1.65, gy - 0.3, gy + 2.8);
}

fn add_gumdrop_house(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
    x: f32,
    z: f32,
    radius: f32,
    height: f32,
    body: &Handle<StandardMaterial>,
    roof: &Handle<StandardMaterial>,
    window: &Handle<StandardMaterial>,
    collisions: &mut CollisionWorld,
) {
    let gy = terrain_height(x, z);
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        body,
        Vec3::new(x, gy + height * 0.5, z),
        Quat::IDENTITY,
        Vec3::new(radius * 2.0, height, radius * 2.0),
        None,
    );
    let roof_e = commands
        .spawn((
            Mesh3d(meshes.add(Cone::new(radius * 1.25, radius * 1.5))),
            MeshMaterial3d(roof.clone()),
            Transform::from_xyz(x, gy + height + radius * 0.72, z),
        ))
        .id();
    commands.entity(root).add_child(roof_e);
    // icing band and door
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.plaster,
        Vec3::new(x, gy + height * 0.82, z),
        Quat::IDENTITY,
        Vec3::new(radius * 2.06, 0.22, radius * 2.06),
        None,
    );
    add_box(
        commands,
        meshes,
        root,
        &mats.deck,
        Vec3::new(0.72, 1.55, 0.16),
        Vec3::new(x, gy + 0.78, z + radius + 0.02),
        Quat::IDENTITY,
        0.6,
    );
    // windows around the front, facing the path
    for (dx, dy) in [(-0.9f32, 1.9f32), (0.9, 1.9)] {
        add_unit_cyl(
            commands,
            unit_sphere,
            root,
            window,
            Vec3::new(x + dx, gy + dy, z + radius * 0.92),
            Quat::IDENTITY,
            Vec3::new(0.50, 0.62, 0.16),
            None,
        );
    }
    collisions.add_circle(x, z, radius + 0.1, gy - 0.4, gy + height + radius);
}

fn add_lollipop(
    commands: &mut Commands,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
    x: f32,
    z: f32,
    stick_h: f32,
    radius: f32,
    candy: &Handle<StandardMaterial>,
) {
    let gy = terrain_height(x, z);
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.plaster,
        Vec3::new(x, gy + stick_h * 0.5, z),
        Quat::IDENTITY,
        Vec3::new(0.16, stick_h, 0.16),
        None,
    );
    add_unit_cyl(
        commands,
        unit_sphere,
        root,
        candy,
        Vec3::new(x, gy + stick_h + radius * 0.7, z),
        Quat::IDENTITY,
        Vec3::new(radius * 2.0, radius * 2.0, radius * 0.42),
        None,
    );
    add_unit_cyl(
        commands,
        unit_sphere,
        root,
        &mats.plaster,
        Vec3::new(x, gy + stick_h + radius * 0.7, z + radius * 0.18),
        Quat::IDENTITY,
        Vec3::new(radius * 1.25, radius * 1.25, radius * 0.20),
        None,
    );
}

pub fn add_world_districts(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    asset_server: &AssetServer,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
    collisions: &mut CollisionWorld,
) {
    // ---------------------------------------------------------------- trails
    let road = materials.add(StandardMaterial {
        base_color: Color::srgb(0.74, 0.62, 0.45),
        base_color_texture: Some(asset_server.load("textures/adventure/generated/earth_path.jpg")),
        perceptual_roughness: 0.98,
        cull_mode: None,
        ..default()
    });
    add_trail(
        commands,
        meshes,
        root,
        &road,
        &[(2.0, 14.0), (4.0, 21.0), (7.0, 27.0), (10.0, 32.0), (13.0, 36.0), (14.0, 38.0)],
        1.5,
    );
    add_trail(
        commands,
        meshes,
        root,
        &road,
        &[(0.0, -3.5), (8.0, -7.0), (16.0, -11.0), (24.0, -15.0), (30.0, -18.0), (34.0, -20.0)],
        1.5,
    );
    add_trail(
        commands,
        meshes,
        root,
        &road,
        &[(-3.0, -3.5), (-10.0, -1.0), (-18.0, 3.0), (-26.0, 8.0), (-32.0, 12.0), (-36.0, 14.0)],
        1.5,
    );

    // ---------------------------------------------------- shared candy palette
    let pink = solid(materials, Color::srgb(0.93, 0.54, 0.66), 0.78);
    let cream = solid(materials, Color::srgb(0.97, 0.88, 0.72), 0.8);
    let mint = solid(materials, Color::srgb(0.58, 0.84, 0.76), 0.8);
    let berry = solid(materials, Color::srgb(0.57, 0.25, 0.48), 0.8);
    let choc = solid(materials, Color::srgb(0.31, 0.18, 0.11), 0.82);
    let yellow = solid(materials, Color::srgb(0.96, 0.78, 0.30), 0.8);
    let candy_glow = glow(
        materials,
        Color::srgb(0.98, 0.74, 0.36),
        LinearRgba::new(2.2, 1.35, 0.45, 1.0),
        0.38,
    );
    let ice_blue = solid(materials, Color::srgb(0.64, 0.81, 0.94), 0.34);
    let ice_white = solid(materials, Color::srgb(0.89, 0.96, 0.99), 0.3);
    let ice_glow = glow(
        materials,
        Color::srgb(0.38, 0.66, 0.82),
        LinearRgba::new(0.35, 1.1, 1.6, 1.0),
        0.2,
    );
    let snow = solid(materials, Color::srgb(0.88, 0.93, 0.96), 0.9);
    let wheat = solid(materials, Color::srgb(0.79, 0.62, 0.25), 0.9);
    let soil = solid(materials, Color::srgb(0.28, 0.19, 0.12), 0.98);

    // ==================================================== CANDY KINGDOM
    // Kingdom-scale rebuild: cake walls, candy-cane gate, pretzel portcullis,
    // syrup moat, toast drawbridge, Gumball Guardians, cream castle with bent
    // towers and one straight central tower, town, market, cotton-candy edge and
    // the Rock Candy ridge. See kingdoms.rs.inc.
    build_candy_kingdom(
        commands,
        meshes,
        materials,
        root,
        mats,
        unit_cylinder,
        unit_sphere,
        collisions,
    );

    // ====================================================== ICE KINGDOM
    // Mountain-face castle with glowing eyes and a mouth entrance, spire ridge,
    // ice curtain wall, gatehouse, frozen lake with a jetty, penguin colony,
    // snow golems, igloo camp and snow pines.
    build_ice_kingdom(
        commands,
        meshes,
        materials,
        root,
        mats,
        unit_cylinder,
        unit_sphere,
        collisions,
    );
    // Locals the village and trailhead code still uses for cross-district
    // coordinates (the candy/ice bodies now live in kingdoms.rs.inc).
    let c = DISTRICTS.candy;
    let i = DISTRICTS.ice;
    let cy = terrain_height(c.x, c.y);
    let iy = terrain_height(i.x, i.y);
    // ======================================================== GRASS LANDS VILLAGE
    let v = DISTRICTS.village;
    let vy = terrain_height(v.x, v.y);
    // houses, a loose ring facing the green
    for (dx, dz, yaw, w, d, h, roof_mat) in [
        (-10.5f32, 1.0f32, 0.0f32, 4.2f32, 3.4f32, 2.8f32, &mats.green),
        (8.2, -9.2, 0.0, 4.6, 3.5, 3.0, &mats.deck),
        (11.8, 5.6, 0.0, 3.8, 3.2, 2.6, &mats.green),
        (-3.2, 12.8, 0.0, 4.8, 3.6, 3.0, &mats.deck),
        (-12.6, 11.0, 0.0, 3.6, 3.0, 2.4, &mats.green),
        (1.6, -13.0, 0.0, 4.4, 3.4, 2.8, &mats.deck),
    ] {
        add_village_house(
            commands,
            meshes,
            root,
            mats,
            &mats.plaster,
            roof_mat,
            v.x + dx,
            v.y + dz,
            yaw,
            w,
            d,
            h,
            collisions,
        );
    }
    // a couple of timber cottages, so the village is not all cream plaster
    for (dx, dz, w, d, h, roof_mat) in [
        (14.0f32, -2.0f32, 3.6f32, 3.0f32, 2.5f32, &mats.deck),
        (-14.0, 3.0, 3.4, 2.9, 2.4, &mats.green),
    ] {
        add_village_house(
            commands,
            meshes,
            root,
            mats,
            &mats.wall,
            roof_mat,
            v.x + dx,
            v.y + dz,
            0.0,
            w,
            d,
            h,
            collisions,
        );
    }

    // village well at the centre
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.stone,
        Vec3::new(v.x, vy + 0.45, v.y),
        Quat::IDENTITY,
        Vec3::new(2.0, 0.9, 2.0),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.dirt,
        Vec3::new(v.x, vy + 0.92, v.y),
        Quat::IDENTITY,
        Vec3::new(1.5, 0.08, 1.5),
        None,
    );
    for sx in [-0.8f32, 0.8] {
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(0.14, 2.8, 0.14),
            Vec3::new(v.x + sx, vy + 1.4, v.y),
            Quat::IDENTITY,
            0.6,
        );
    }
    add_box(
        commands,
        meshes,
        root,
        &mats.green,
        Vec3::new(2.6, 0.14, 1.6),
        Vec3::new(v.x, vy + 2.85, v.y),
        Quat::from_rotation_x(0.0),
        0.7,
    );
    add_box(
        commands,
        meshes,
        root,
        &mats.green,
        Vec3::new(2.4, 0.14, 1.5),
        Vec3::new(v.x + 0.0, vy + 2.35, v.y + 0.75),
        Quat::from_rotation_x(-0.9),
        0.7,
    );
    add_box(
        commands,
        meshes,
        root,
        &mats.green,
        Vec3::new(2.4, 0.14, 1.5),
        Vec3::new(v.x + 0.0, vy + 2.35, v.y - 0.75),
        Quat::from_rotation_x(0.9),
        0.7,
    );
    collisions.add_circle(v.x, v.y, 1.25, vy - 0.2, vy + 1.2);

    // windmill on the east edge
    add_windmill(
        commands,
        meshes,
        materials,
        root,
        mats,
        unit_cylinder,
        v.x + 14.0,
        v.y + 13.0,
        -0.7,
        collisions,
    );

    // wheat field west-south of the village
    for (fx, fz, fw, fd) in [(v.x - 17.0, v.y + 17.0, 11.0, 7.0), (v.x + 3.0, v.y + 19.0, 9.0, 6.0)] {
        let gy = terrain_height(fx, fz);
        add_box(
            commands,
            meshes,
            root,
            &soil,
            Vec3::new(fw, 0.16, fd),
            Vec3::new(fx, gy + 0.04, fz),
            Quat::IDENTITY,
            0.5,
        );
        let rows = (fw / 1.1) as i32;
        let cols = (fd / 0.9) as i32;
        for r in 0..rows {
            for c in 0..cols {
                let wx = fx - fw * 0.5 + 0.5 + r as f32 * 1.1;
                let wz = fz - fd * 0.5 + 0.45 + c as f32 * 0.9;
                let wy = terrain_height(wx, wz);
                add_box(
                    commands,
                    meshes,
                    root,
                    &wheat,
                    Vec3::new(0.10, 0.85 + ((r + c) % 3) as f32 * 0.07, 0.10),
                    Vec3::new(wx, wy + 0.50, wz),
                    Quat::from_rotation_z(((r * 7 + c * 3) % 5) as f32 * 0.04 - 0.08),
                    0.6,
                );
            }
        }
        // fence around the field
        let gy = terrain_height(fx, fz);
        for side in [-1.0f32, 1.0] {
            for k in 0..6 {
                let t = k as f32 / 5.0 - 0.5;
                add_box(
                    commands,
                    meshes,
                    root,
                    &mats.deck,
                    Vec3::new(0.14, 1.2, 0.14),
                    Vec3::new(fx + t * fw, gy + 0.6, fz + side * fd * 0.5),
                    Quat::IDENTITY,
                    0.6,
                );
                add_box(
                    commands,
                    meshes,
                    root,
                    &mats.deck,
                    Vec3::new(0.14, 1.2, 0.14),
                    Vec3::new(fx + side * fw * 0.5, gy + 0.6, fz + t * fd),
                    Quat::IDENTITY,
                    0.6,
                );
            }
            add_box(
                commands,
                meshes,
                root,
                &mats.deck,
                Vec3::new(fw, 0.10, 0.10),
                Vec3::new(fx, gy + 0.8, fz + side * fd * 0.5),
                Quat::IDENTITY,
                0.6,
            );
            add_box(
                commands,
                meshes,
                root,
                &mats.deck,
                Vec3::new(0.10, 0.10, fd),
                Vec3::new(fx + side * fw * 0.5, gy + 0.8, fz),
                Quat::IDENTITY,
                0.6,
            );
        }
    }

    // haystacks
    for (dx, dz) in [(-4.0f32, 16.0f32), (8.0, 14.0), (-19.0, 6.0)] {
        let x = v.x + dx;
        let z = v.y + dz;
        let gy = terrain_height(x, z);
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            &wheat,
            Vec3::new(x, gy + 0.75, z),
            Quat::IDENTITY,
            Vec3::new(2.2, 1.5, 2.2),
            None,
        );
        collisions.add_circle(x, z, 1.2, gy - 0.2, gy + 1.5);
    }

    // trail signpost at the village entry
    for (sx, sz, yaw) in [
        (v.x - 4.6, v.y - 8.6, 0.0),
        (c.x - 18.5, c.y - 4.2, 0.0),
        (i.x + 17.5, i.y - 4.4, 0.0),
    ] {
        let gy = terrain_height(sx, sz);
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(0.16, 2.4, 0.16),
            Vec3::new(sx, gy + 1.2, sz),
            Quat::IDENTITY,
            0.6,
        );
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(1.1, 0.42, 0.08),
            Vec3::new(sx + 0.35, gy + 2.1, sz + 0.10),
            Quat::from_rotation_y(yaw + 0.2),
            0.6,
        );
    }

    // ============================================================ free assets
    // CC0 Poly Haven models. Each is scaled to the scene.
    // lanterns along village, candy approach and ice gate
    for (x, z, scale) in [
        (v.x + 5.2, v.y - 7.8, 3.4f32),
        (v.x - 5.0, v.y - 7.6, 3.4),
        (v.x + 6.0, v.y + 7.6, 3.4),
        (v.x - 6.4, v.y + 7.0, 3.4),
        (c.x - 15.8, c.y - 4.6, 3.8),
        (c.x - 15.8, c.y + 4.6, 3.8),
        (c.x - 9.0, c.y - 12.0, 3.8),
        (i.x + 10.6, i.y - 4.6, 3.6),
        (i.x + 10.6, i.y + 4.6, 3.6),
    ] {
        let gy = terrain_height(x, z);
        spawn_free_asset(
            commands,
            asset_server,
            root,
            "Lantern_01/Lantern_01_1k.gltf",
            Vec3::new(x, gy, z),
            0.4 + x * 0.13,
            scale,
        );
    }
    // barrels at the village well and market
    for (x, z, yaw) in [
        (v.x + 2.0, v.y + 2.2, 0.3f32),
        (v.x - 2.5, v.y + 2.0, 1.1),
        (v.x + 2.6, v.y - 2.4, 2.0),
        (c.x - 11.8, c.y + 6.0, 0.8),
        (c.x - 12.2, c.y - 6.4, 2.4),
    ] {
        let gy = terrain_height(x, z);
        spawn_free_asset(
            commands,
            asset_server,
            root,
            "Barrel_01/Barrel_01_1k.gltf",
            Vec3::new(x, gy, z),
            yaw,
            1.0,
        );
    }
    // wildflower clumps from the CC0 pack
    for (x, z, yaw, scale) in [
        (v.x + 3.8, v.y + 5.2, 0.3f32, 0.9f32),
        (v.x - 4.0, v.y - 4.6, 1.2, 0.85),
        (v.x + 7.2, v.y - 2.0, 2.1, 1.0),
        (v.x - 8.6, v.y + 5.6, 0.7, 0.9),
        (c.x - 7.4, c.y - 2.0, 1.4, 1.0),
        (c.x - 6.0, c.y + 2.4, 2.6, 0.9),
        (c.x + 0.4, c.y - 6.0, 0.2, 1.1),
        (i.x + 5.5, i.y + 2.0, 0.9, 0.9),
        (i.x + 4.8, i.y - 3.0, 2.2, 0.8),
        (14.0, 46.0, 0.4, 0.8),
        (30.0, -14.0, 1.2, 0.8),
        (-36.0, -9.0, 2.1, 0.8),
    ] {
        let gy = terrain_height(x, z);
        spawn_free_asset(
            commands,
            asset_server,
            root,
            "flower_gazania/flower_gazania_1k.gltf",
            Vec3::new(x, gy, z),
            yaw,
            scale,
        );
    }
    // fallen trunks at the woodland edge of the village
    for (x, z, yaw, scale) in [
        (v.x - 20.0, v.y - 2.0, 0.7f32, 1.0f32),
        (v.x - 22.0, v.y + 6.0, 2.2, 0.9),
        (v.x + 10.0, v.y + 18.0, 1.4, 0.8),
    ] {
        let gy = terrain_height(x, z);
        spawn_free_asset(
            commands,
            asset_server,
            root,
            "dead_tree_trunk/dead_tree_trunk_1k.gltf",
            Vec3::new(x, gy + 0.12, z),
            yaw,
            scale,
        );
    }
    // a small Poly Haven pier section sits in the Tree Fort yard pond
    spawn_free_asset(
        commands,
        asset_server,
        root,
        "modular_wooden_pier/modular_wooden_pier_1k.gltf",
        Vec3::new(POND_X, POND_LEVEL + 0.05, POND_Z + 0.15),
        0.18,
        0.16,
    );
    // (the old deck-to-crown ladder was retired with the crown)

    // ====================================================== CC0 Kenney props
    add_free_content(commands, asset_server, root, collisions);

    // ============================================================= colliders
    for (dx, dz, radius, height) in [
        (0.0f32, 0.0f32, 2.6f32, 12.0f32),
        (-7.0, 2.0, 1.7, 8.5),
        (6.4, 1.0, 1.9, 9.0),
        (-3.8, -5.4, 1.5, 7.0),
        (4.0, -5.0, 1.4, 6.4),
        (1.8, 5.4, 1.6, 7.2),
    ] {
        collisions.add_circle(c.x + dx, c.y + dz, radius + 0.1, cy - 0.5, cy + height);
    }
}
