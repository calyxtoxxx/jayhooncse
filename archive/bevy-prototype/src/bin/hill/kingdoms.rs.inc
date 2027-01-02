// Kingdom-scale Candy Kingdom and Ice Kingdom.
//
// Included into districts.rs.inc (and therefore world.rs), so it shares the
// private helpers. This replaces the earlier "gate + a few cylinders + a ring of
// blue cones" build, which was far too small to read as a kingdom next to the
// treehouse.
//
// Built to the brief in DISTRICT-RESEARCH.md §2.1 and §2.2:
//   Candy — cake wall ring, candy-cane gate, pretzel portcullis, syrup moat,
//           toast drawbridge, Gumball Guardians, cream castle with bent towers
//           and one straight central tower, icing, lit windows, red carpet,
//           cotton-candy trees, lollipop avenue, Rock Candy ridge, town + market.
//   Ice   — hollow snow-capped mountain castle with a face (two glowing eyes and
//           a mouth entrance with icicle teeth), spire ridge, frozen waterfall,
//           ice curtain wall, iceberg lake with a jetty, penguin colony, snow
//           golems, igloo camp, snow pines.

// ---------------------------------------------------------------------------
// Small shared builders
// ---------------------------------------------------------------------------

fn kingdom_anchor(
    commands: &mut Commands,
    root: Entity,
    x: f32,
    z: f32,
    yaw: f32,
) -> Entity {
    let gy = terrain_height(x, z);
    let anchor = commands
        .spawn((
            Transform::from_xyz(x, gy, z).with_rotation(Quat::from_rotation_y(yaw)),
            Visibility::Visible,
        ))
        .id();
    commands.entity(root).add_child(anchor);
    anchor
}

#[allow(clippy::too_many_arguments)]
fn cone_at(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    root: Entity,
    material: &Handle<StandardMaterial>,
    center: Vec3,
    radius: f32,
    height: f32,
    yaw: f32,
) -> Entity {
    let child = commands
        .spawn((
            Mesh3d(meshes.add(Cone::new(radius, height))),
            MeshMaterial3d(material.clone()),
            Transform::from_translation(center)
                .with_rotation(Quat::from_rotation_y(yaw)),
        ))
        .id();
    commands.entity(root).add_child(child);
    child
}

#[allow(clippy::too_many_arguments)]
fn ball_at(
    commands: &mut Commands,
    root: Entity,
    mesh: &Handle<Mesh>,
    material: &Handle<StandardMaterial>,
    center: Vec3,
    scale: Vec3,
) -> Entity {
    add_unit_cyl(commands, mesh, root, material, center, Quat::IDENTITY, scale, None)
}

/// A lit window pressed into a round tower: an emissive blob just proud of the
/// surface, so it reads from a distance without a texture.
#[allow(clippy::too_many_arguments)]
fn round_window(
    commands: &mut Commands,
    root: Entity,
    mesh: &Handle<Mesh>,
    glass: &Handle<StandardMaterial>,
    center_xz: Vec2,
    radius: f32,
    angle: f32,
    height: f32,
    scale: f32,
) {
    let x = center_xz.x + angle.cos() * radius;
    let z = center_xz.y + angle.sin() * radius;
    ball_at(
        commands,
        root,
        mesh,
        glass,
        Vec3::new(x, height, z),
        Vec3::new(scale, scale * 1.25, scale),
    );
}

// ---------------------------------------------------------------------------
// CANDY KINGDOM
// ---------------------------------------------------------------------------

#[allow(clippy::too_many_arguments)]
fn candy_tower(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    cylinder: &Handle<Mesh>,
    sphere: &Handle<Mesh>,
    base: Vec3,
    body: &Handle<StandardMaterial>,
    roof: &Handle<StandardMaterial>,
    orb: &Handle<StandardMaterial>,
    height: f32,
    radius: f32,
    bend: f32,
    segments: usize,
) {
    // Stacked drums with a lateral drift give the canon "bent tower" silhouette.
    let seg_h = height / segments as f32;
    for i in 0..segments {
        let t = i as f32 / segments as f32;
        let drift = bend * t * t;
        let r = radius * (1.0 - 0.22 * t);
        add_unit_cyl(
            commands,
            cylinder,
            root,
            body,
            Vec3::new(base.x + drift, base.y + seg_h * (i as f32 + 0.5), base.z),
            Quat::IDENTITY,
            Vec3::new(r * 2.0, seg_h, r * 2.0),
            None,
        );
        // icing ring at every joint
        add_unit_cyl(
            commands,
            cylinder,
            root,
            body,
            Vec3::new(base.x + drift, base.y + seg_h * (i as f32 + 1.0), base.z),
            Quat::IDENTITY,
            Vec3::new(r * 2.06, 0.16, r * 2.06),
            None,
        );
    }
    let top = Vec3::new(base.x + bend, base.y + height, base.z);
    let roof_h = radius * 2.2;
    cone_at(commands, meshes, root, roof, top + Vec3::Y * roof_h * 0.5, radius * 1.15, roof_h, 0.0);
    ball_at(
        commands,
        root,
        sphere,
        orb,
        top + Vec3::Y * (roof_h + radius * 0.35),
        Vec3::splat(radius * 0.55),
    );
}

#[allow(clippy::too_many_arguments)]
fn gumball_guardian(
    commands: &mut Commands,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mesh: &Handle<Mesh>,
    x: f32,
    z: f32,
    yaw: f32,
    scale: f32,
) {
    let gy = terrain_height(x, z);
    let pink = solid(materials, Color::srgb(0.95, 0.62, 0.72), 0.62);
    let cream = solid(materials, Color::srgb(0.98, 0.92, 0.82), 0.66);
    let base = Vec3::new(x, gy, z);
    let rot = Quat::from_rotation_y(yaw);
    let p = |lx: f32, ly: f32, lz: f32| base + rot * (Vec3::new(lx, ly, lz) * scale);
    // plinth
    add_unit_cyl(commands, mesh, root, &cream, p(0.0, 0.25, 0.0), rot, Vec3::new(3.0, 0.5, 3.0) * scale, None);
    // body / head / arms: a big round sentinel
    ball_at(commands, root, mesh, &pink, p(0.0, 1.9, 0.0), Vec3::splat(2.3 * scale));
    ball_at(commands, root, mesh, &cream, p(0.0, 3.05, 0.0), Vec3::splat(1.56 * scale));
    for side in [-1.0f32, 1.0] {
        ball_at(
            commands,
            root,
            mesh,
            &pink,
            p(side * 1.1, 1.55, 0.1),
            Vec3::new(0.84, 1.24, 0.84) * scale,
        );
        // bubble wand
        add_cyl_between(
            commands,
            mesh,
            root,
            &cream,
            p(side * 1.25, 1.9, 0.15),
            p(side * 1.25, 3.0, 0.55),
            0.09 * scale,
            None,
        );
        ball_at(
            commands,
            root,
            mesh,
            &cream,
            p(side * 1.25, 3.15, 0.62),
            Vec3::splat(0.60 * scale),
        );
    }
}

#[allow(clippy::too_many_arguments)]
fn cotton_candy_tree(
    commands: &mut Commands,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mesh: &Handle<Mesh>,
    unit_cylinder: &Handle<Mesh>,
    x: f32,
    z: f32,
    scale: f32,
    pink: bool,
) {
    let gy = terrain_height(x, z);
    let trunk = solid(materials, Color::srgb(0.42, 0.28, 0.20), 0.9);
    let floss = if pink {
        solid(materials, Color::srgb(0.98, 0.68, 0.80), 0.95)
    } else {
        solid(materials, Color::srgb(0.74, 0.84, 0.98), 0.95)
    };
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &trunk,
        Vec3::new(x, gy + 0.9 * scale, z),
        Quat::from_rotation_x(0.12),
        Vec3::new(0.44, 1.8, 0.44) * scale,
        None,
    );
    for (dx, dy, dz, s) in [
        (0.0f32, 2.35f32, 0.0f32, 1.35f32),
        (-0.55, 2.0, 0.25, 0.95),
        (0.62, 2.15, -0.2, 1.0),
        (0.05, 2.95, 0.12, 0.85),
    ] {
        ball_at(
            commands,
            root,
            mesh,
            &floss,
            Vec3::new(x + dx * scale, gy + dy * scale, z + dz * scale),
            Vec3::splat(0.92 * s * scale),
        );
    }
}

#[allow(clippy::too_many_arguments)]
fn candy_house(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mesh: &Handle<Mesh>,
    unit_cylinder: &Handle<Mesh>,
    x: f32,
    z: f32,
    yaw: f32,
    body: &Handle<StandardMaterial>,
    trim: &Handle<StandardMaterial>,
    lit: &Handle<StandardMaterial>,
    scale: f32,
    variant: u8,
) {
    let gy = terrain_height(x, z);
    let base = Vec3::new(x, gy, z);
    if variant == 0 {
        // gumdrop dome
        ball_at(commands, root, mesh, body, base + Vec3::Y * (1.5 * scale), Vec3::new(1.7, 1.6, 1.7) * scale);
        cone_at(commands, meshes, root, trim, base + Vec3::Y * (3.4 * scale), 1.75 * scale, 2.0 * scale, yaw);
    } else if variant == 1 {
        // peppermint striped cylinder
        for i in 0..5 {
            let m = if i % 2 == 0 { body } else { trim };
            add_unit_cyl(
                commands,
                unit_cylinder,
                root,
                m,
                base + Vec3::Y * ((0.9 + i as f32 * 0.9) * scale),
                Quat::IDENTITY,
                Vec3::new(1.35, 0.45, 1.35) * scale,
                None,
            );
        }
        cone_at(commands, meshes, root, trim, base + Vec3::Y * (4.9 * scale), 1.6 * scale, 1.9 * scale, yaw);
    } else {
        // wafer-roll cottage: a squat box with a rolled roof
        add_box(
            commands,
            meshes,
            root,
            body,
            Vec3::new(3.0, 2.4, 2.6) * scale,
            base + Vec3::Y * (1.2 * scale),
            Quat::from_rotation_y(yaw),
            0.8,
        );
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            trim,
            base + Vec3::Y * (2.9 * scale),
            Quat::from_rotation_z(PI * 0.5) * Quat::from_rotation_y(yaw),
            Vec3::new(1.35, 3.1, 1.35) * scale,
            None,
        );
    }
    // lit round window facing the plaza
    round_window(
        commands,
        root,
        mesh,
        lit,
        Vec2::new(x, z),
        1.25 * scale,
        yaw,
        gy + 2.0 * scale,
        0.72 * scale,
    );
}

#[allow(clippy::too_many_arguments)]
fn candy_lollipop(
    commands: &mut Commands,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mesh: &Handle<Mesh>,
    unit_cylinder: &Handle<Mesh>,
    x: f32,
    z: f32,
    height: f32,
    head: &Handle<StandardMaterial>,
) {
    let gy = terrain_height(x, z);
    let stick = solid(materials, Color::srgb(0.94, 0.92, 0.86), 0.7);
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &stick,
        Vec3::new(x, gy + height * 0.5, z),
        Quat::IDENTITY,
        Vec3::new(0.18, height, 0.18),
        None,
    );
    ball_at(commands, root, mesh, head, Vec3::new(x, gy + height, z), Vec3::new(1.5, 1.5, 0.55));
}

#[allow(clippy::too_many_arguments)]
pub fn build_candy_kingdom(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
    collisions: &mut CollisionWorld,
) {
    let c = DISTRICTS.candy;
    let cy = terrain_height(c.x, c.y);
    let centre = Vec3::new(c.x, cy, c.y);

    // palette ---------------------------------------------------------------
    let cream = solid(materials, Color::srgb(0.98, 0.90, 0.78), 0.72);
    let vanilla = solid(materials, Color::srgb(0.99, 0.95, 0.88), 0.66);
    let pink = solid(materials, Color::srgb(0.95, 0.58, 0.70), 0.70);
    let rose = solid(materials, Color::srgb(0.88, 0.42, 0.56), 0.70);
    let mint = solid(materials, Color::srgb(0.62, 0.86, 0.78), 0.72);
    let berry = solid(materials, Color::srgb(0.58, 0.26, 0.50), 0.72);
    let choc = solid(materials, Color::srgb(0.33, 0.20, 0.13), 0.85);
    let sugar = solid(materials, Color::srgb(0.99, 0.96, 0.90), 0.55);
    let syrup = solid(materials, Color::srgb(0.62, 0.36, 0.14), 0.30);
    let carpet = solid(materials, Color::srgb(0.72, 0.12, 0.20), 0.80);
    let lit = glow(
        materials,
        Color::srgb(1.0, 0.86, 0.58),
        LinearRgba::new(3.2, 2.0, 0.85, 1.0),
        0.35,
    );
    let orb = glow(
        materials,
        Color::srgb(1.0, 0.80, 0.92),
        LinearRgba::new(2.4, 1.1, 1.6, 1.0),
        0.40,
    );

    // --- peanut-brittle plaza, syrup moat and drawbridge -------------------
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &mats.dirt,
        centre + Vec3::Y * 0.04,
        Quat::IDENTITY,
        Vec3::new(19.5, 0.08, 19.5),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &syrup,
        centre + Vec3::Y * 0.10,
        Quat::IDENTITY,
        Vec3::new(17.4, 0.10, 17.4),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &vanilla,
        centre + Vec3::Y * 0.16,
        Quat::IDENTITY,
        Vec3::new(14.0, 0.12, 14.0),
        None,
    );
    // toast drawbridge on the western approach
    let gate_x = c.x - 18.6;
    add_box(
        commands,
        meshes,
        root,
        &choc,
        Vec3::new(8.4, 0.34, 4.6),
        Vec3::new(gate_x + 1.2, cy + 0.20, c.y),
        Quat::IDENTITY,
        0.7,
    );
    add_box(
        commands,
        meshes,
        root,
        &carpet,
        Vec3::new(8.2, 0.06, 1.8),
        Vec3::new(gate_x + 1.2, cy + 0.40, c.y),
        Quat::IDENTITY,
        0.7,
    );

    // --- candy-cane gate + pretzel portcullis ------------------------------
    for side in [-1.0f32, 1.0] {
        let gz = c.y + side * 3.6;
        for i in 0..11 {
            let m = if i % 2 == 0 { &cream } else { &pink };
            add_unit_cyl(
                commands,
                unit_cylinder,
                root,
                m,
                Vec3::new(gate_x, cy + 0.4 + i as f32 * 0.92, gz),
                Quat::IDENTITY,
                Vec3::new(0.85, 0.5, 0.85),
                None,
            );
        }
        ball_at(
            commands,
            root,
            unit_sphere,
            &rose,
            Vec3::new(gate_x, cy + 10.7, gz),
            Vec3::splat(1.0),
        );
        collisions.add_circle(gate_x, gz, 1.0, cy - 0.4, cy + 10.5);
    }
    // sugar arch
    for i in 0..13 {
        let t = i as f32 / 12.0;
        let a = PI * t;
        let z = c.y - 3.6 * a.cos();
        let y = cy + 9.6 + 1.5 * a.sin();
        let m = if i % 2 == 0 { &cream } else { &pink };
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            m,
            Vec3::new(gate_x, y, z),
            Quat::from_rotation_x(PI * 0.5),
            Vec3::new(0.52, 0.72, 0.52),
            None,
        );
    }
    // pretzel bars across the opening
    for i in 0..6 {
        let y = cy + 1.4 + i as f32 * 1.5;
        add_cyl_between(
            commands,
            unit_cylinder,
            root,
            &choc,
            Vec3::new(gate_x, y, c.y - 2.9),
            Vec3::new(gate_x, y, c.y + 2.9),
            0.11,
            None,
        );
    }
    // Gumball Guardians flanking the gate
    for side in [-1.0f32, 1.0] {
        gumball_guardian(
            commands,
            materials,
            root,
            unit_sphere,
            gate_x - 3.4,
            c.y + side * 6.2,
            if side < 0.0 { 1.2 } else { -1.2 },
            1.35,
        );
        collisions.add_circle(gate_x - 3.4, c.y + side * 6.2, 1.6, cy - 0.4, cy + 5.0);
    }

    // --- cake wall ring ----------------------------------------------------
    let wall_segments = 18;
    for i in 0..wall_segments {
        let a = i as f32 / wall_segments as f32 * std::f32::consts::TAU;
        // leave the western arc open for the gate
        if (a - PI).abs() < 0.55 {
            continue;
        }
        let wx = c.x + a.cos() * 15.9;
        let wz = c.y + a.sin() * 15.9;
        let gy = terrain_height(wx, wz);
        let m = if i % 2 == 0 { &cream } else { &vanilla };
        add_box(
            commands,
            meshes,
            root,
            m,
            Vec3::new(4.4, 3.6, 1.1),
            Vec3::new(wx, gy + 1.8, wz),
            Quat::from_rotation_y(-a + PI * 0.5),
            0.8,
        );
        // icing trim + gumdrop post
        add_box(
            commands,
            meshes,
            root,
            &sugar,
            Vec3::new(4.7, 0.32, 1.3),
            Vec3::new(wx, gy + 3.7, wz),
            Quat::from_rotation_y(-a + PI * 0.5),
            0.7,
        );
        ball_at(
            commands,
            root,
            unit_sphere,
            if i % 2 == 0 { &rose } else { &mint },
            Vec3::new(wx, gy + 4.2, wz),
            Vec3::splat(0.55),
        );
        collisions.add_box(
            Vec3::new(wx - 2.2, gy - 0.4, wz - 0.6),
            Vec3::new(wx + 2.2, gy + 4.0, wz + 0.6),
        );
    }

    // --- the castle --------------------------------------------------------
    // cream cake body in two tiers
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &vanilla,
        centre + Vec3::Y * 2.6,
        Quat::IDENTITY,
        Vec3::new(15.0, 5.6, 15.0),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &cream,
        centre + Vec3::Y * 6.2,
        Quat::IDENTITY,
        Vec3::new(11.4, 2.2, 11.4),
        None,
    );
    // icing drips around the tier edge
    for i in 0..22 {
        let a = i as f32 / 22.0 * std::f32::consts::TAU;
        ball_at(
            commands,
            root,
            unit_sphere,
            &sugar,
            Vec3::new(
                centre.x + a.cos() * 8.6,
                cy + 4.9,
                centre.z + a.sin() * 8.6,
            ),
            Vec3::new(0.95, 1.5, 0.95),
        );
    }
    // one straight wide central tower
    let tower_h = 30.0;
    for i in 0..10 {
        let t = i as f32 / 10.0;
        let r = 4.0 - 1.1 * t;
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            if i % 3 == 0 { &cream } else { &vanilla },
            Vec3::new(centre.x, cy + 7.2 + t * tower_h, centre.z),
            Quat::IDENTITY,
            Vec3::new(r * 2.0, tower_h / 10.0, r * 2.0),
            None,
        );
    }
    cone_at(
        commands,
        meshes,
        root,
        &rose,
        Vec3::new(centre.x, cy + 7.2 + tower_h + 4.0, centre.z),
        3.4,
        8.0,
        0.0,
    );
    ball_at(
        commands,
        root,
        unit_sphere,
        &orb,
        Vec3::new(centre.x, cy + 7.2 + tower_h + 8.6, centre.z),
        Vec3::splat(1.6),
    );
    // lit windows up the central tower
    for i in 0..9 {
        let a = i as f32 * 1.9;
        round_window(
            commands,
            root,
            unit_sphere,
            &lit,
            Vec2::new(centre.x, centre.z),
            2.6,
            a,
            cy + 9.0 + i as f32 * 2.6,
            0.46,
        );
    }
    // bent towers ringing it
    let bent = [
        (-9.8f32, -5.0f32, 24.0f32, 2.4f32, 3.2f32),
        (8.6, -6.6, 21.0, 2.2, -2.6),
        (0.6, 10.2, 27.0, 2.6, -1.6),
        (-7.8, 6.8, 19.0, 2.0, 2.2),
        (9.4, 5.0, 22.5, 2.3, 2.8),
    ];
    for (dx, dz, h, r, bend) in bent {
        let base = Vec3::new(centre.x + dx, cy + 4.6, centre.z + dz);
        let body = if dx < 0.0 { &pink } else { &cream };
        candy_tower(
            commands,
            meshes,
            materials,
            root,
            unit_cylinder,
            unit_sphere,
            base,
            body,
            &rose,
            &orb,
            h,
            r,
            bend,
            14,
        );
        collisions.add_circle(centre.x + dx, centre.z + dz, r + 0.5, cy - 0.5, cy + h);
    }
    collisions.add_circle(centre.x, centre.z, 8.0, cy - 0.6, cy + 7.0);
    collisions.add_circle(centre.x, centre.z, 3.0, cy - 0.6, cy + 40.0);

    // --- town inside the walls --------------------------------------------
    for (dx, dz, yaw, variant, body, trim) in [
        (-8.4f32, -7.2f32, 0.4f32, 0u8, &mint, &pink),
        (-9.4, 2.2, -0.3, 1, &cream, &rose),
        (-2.4, -9.2, 0.9, 2, &vanilla, &mint),
        (7.2, -6.6, 2.2, 0, &pink, &cream),
        (8.2, 2.4, 1.1, 1, &cream, &mint),
        (3.2, 8.4, -0.8, 2, &mint, &berry),
        (-6.4, 8.0, 0.2, 0, &vanilla, &pink),
    ] {
        candy_house(
            commands,
            meshes,
            materials,
            root,
            unit_sphere,
            unit_cylinder,
            c.x + dx,
            c.y + dz,
            yaw,
            body,
            trim,
            &lit,
            0.95,
            variant,
        );
    }
    // market stalls just inside the gate
    for (dx, dz, yaw) in [(-9.8f32, -4.0f32, -0.5f32), (-9.8, 3.2, 0.5), (-6.0, -7.4, 0.9)] {
        let sx = c.x + dx;
        let sz = c.y + dz;
        let gy = terrain_height(sx, sz);
        for px in [-1.2f32, 1.2] {
            add_box(
                commands,
                meshes,
                root,
                &mats.deck,
                Vec3::new(0.14, 2.2, 0.14),
                Vec3::new(sx, gy + 1.1, sz + px),
                Quat::from_rotation_y(yaw),
                0.6,
            );
        }
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(2.6, 0.9, 1.3),
            Vec3::new(sx, gy + 0.45, sz),
            Quat::from_rotation_y(yaw),
            0.7,
        );
        // striped awning
        for i in 0..5 {
            let t = (i as f32 + 0.5) / 5.0 - 0.5;
            let m = if i % 2 == 0 { &rose } else { &cream };
            add_box(
                commands,
                meshes,
                root,
                m,
                Vec3::new(0.56, 0.12, 1.9),
                Vec3::new(sx + t * 2.6, gy + 2.35, sz),
                Quat::from_rotation_y(yaw) * Quat::from_rotation_x(-0.16),
                0.6,
            );
        }
        collisions.add_circle(sx, sz, 1.5, gy - 0.3, gy + 2.4);
    }
    // juice fountain on the plaza
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &rose,
        Vec3::new(c.x - 4.6, cy + 0.5, c.y + 5.6),
        Quat::IDENTITY,
        Vec3::new(4.4, 0.9, 4.4),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &sugar,
        Vec3::new(c.x - 4.6, cy + 1.0, c.y + 5.6),
        Quat::IDENTITY,
        Vec3::new(5.0, 0.16, 5.0),
        None,
    );
    ball_at(
        commands,
        root,
        unit_sphere,
        &orb,
        Vec3::new(c.x - 4.6, cy + 2.1, c.y + 5.6),
        Vec3::splat(1.8),
    );

    // --- red carpet from the gate to the castle ----------------------------
    add_box(
        commands,
        meshes,
        root,
        &carpet,
        Vec3::new(10.4, 0.06, 2.2),
        Vec3::new(c.x - 9.0, cy + 0.30, c.y),
        Quat::IDENTITY,
        0.7,
    );

    // --- cotton-candy edge, lollipop avenue, Rock Candy ridge -------------
    for (dx, dz, scale, is_pink) in [
        (-17.5f32, -9.0f32, 0.95f32, true),
        (-18.2, 7.4, 0.9, false),
        (12.4, -15.6, 0.9, true),
        (15.6, 10.2, 1.0, false),
        (-8.0, -17.4, 0.85, true),
        (16.2, -2.4, 0.95, true),
    ] {
        cotton_candy_tree(
            commands,
            materials,
            root,
            unit_sphere,
            unit_cylinder,
            c.x + dx,
            c.y + dz,
            scale,
            is_pink,
        );
    }
    for (dx, dz, h, head) in [
        (-15.0f32, -2.2f32, 5.4f32, &pink),
        (-15.4, 1.8, 4.8, &mint),
        (-14.6, 5.0, 6.0, &rose),
        (-11.8, -6.4, 5.0, &cream),
    ] {
        candy_lollipop(
            commands,
            materials,
            root,
            unit_sphere,
            unit_cylinder,
            c.x + dx,
            c.y + dz,
            h,
            head,
        );
    }
    // Rock Candy ridge behind the kingdom
    for (dx, dz, r, h, m) in [
        (20.0f32, -6.0f32, 6.0f32, 16.0f32, &berry),
        (24.0, 4.0, 7.0, 21.0, &pink),
        (19.0, 12.0, 5.5, 14.0, &mint),
        (27.0, -12.0, 6.5, 18.0, &rose),
    ] {
        let x = c.x + dx;
        let z = c.y + dz;
        let gy = terrain_height(x, z);
        cone_at(commands, meshes, root, m, Vec3::new(x, gy + h * 0.5, z), r, h, dx);
    }
}

// ---------------------------------------------------------------------------
// ICE KINGDOM
// ---------------------------------------------------------------------------

#[allow(clippy::too_many_arguments)]
fn snow_pine(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    unit_cylinder: &Handle<Mesh>,
    x: f32,
    z: f32,
    scale: f32,
) {
    let gy = terrain_height(x, z);
    let trunk = solid(materials, Color::srgb(0.28, 0.22, 0.19), 0.9);
    let needle = solid(materials, Color::srgb(0.20, 0.35, 0.30), 0.85);
    let snow = solid(materials, Color::srgb(0.94, 0.97, 1.0), 0.7);
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &trunk,
        Vec3::new(x, gy + 0.8 * scale, z),
        Quat::IDENTITY,
        Vec3::new(0.20, 1.6, 0.20) * scale,
        None,
    );
    for (i, (h, r)) in [(2.6f32, 1.9f32), (3.9, 1.45), (5.0, 0.95)].iter().enumerate() {
        cone_at(
            commands,
            meshes,
            root,
            &needle,
            Vec3::new(x, gy + h * scale, z),
            r * scale,
            2.1 * scale,
            i as f32,
        );
        cone_at(
            commands,
            meshes,
            root,
            &snow,
            Vec3::new(x, gy + (h + 0.55) * scale, z),
            r * 0.82 * scale,
            1.1 * scale,
            i as f32,
        );
    }
}

#[allow(clippy::too_many_arguments)]
fn snow_golem(
    commands: &mut Commands,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mesh: &Handle<Mesh>,
    x: f32,
    z: f32,
    yaw: f32,
    scale: f32,
) {
    let gy = terrain_height(x, z);
    let snow = solid(materials, Color::srgb(0.93, 0.96, 1.0), 0.72);
    let eye = glow(
        materials,
        Color::srgb(0.45, 0.85, 1.0),
        LinearRgba::new(0.5, 2.2, 3.0, 1.0),
        0.3,
    );
    let base = Vec3::new(x, gy, z);
    let rot = Quat::from_rotation_y(yaw);
    let p = |lx: f32, ly: f32, lz: f32| base + rot * Vec3::new(lx * scale, ly * scale, lz * scale);
    // three packed-snow masses stacked into a body\n    ball_at(commands, root, mesh, &snow, p(0.0, 0.9, 0.0), Vec3::new(1.9, 1.7, 1.7) * scale);
    ball_at(commands, root, mesh, &snow, p(0.0, 1.85, 0.0), Vec3::new(1.36, 1.24, 1.24) * scale);
    ball_at(commands, root, mesh, &snow, p(0.0, 2.45, 0.0), Vec3::new(1.0, 0.9, 1.0) * scale);
    for side in [-1.0f32, 1.0] {
        ball_at(
            commands,
            root,
            mesh,
            &eye,
            p(side * 0.2, 2.5, 0.42),
            Vec3::splat(0.20 * scale),
        );
    }
}

#[allow(clippy::too_many_arguments)]
fn ice_penguin(
    commands: &mut Commands,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mesh: &Handle<Mesh>,
    unit_cylinder: &Handle<Mesh>,
    x: f32,
    z: f32,
    yaw: f32,
    scale: f32,
    crown: bool,
) {
    let gy = terrain_height(x, z);
    let black = solid(materials, Color::srgb(0.06, 0.07, 0.10), 0.55);
    let white = solid(materials, Color::srgb(0.94, 0.95, 0.92), 0.75);
    let orange = solid(materials, Color::srgb(0.96, 0.55, 0.12), 0.6);
    let gold = solid(materials, Color::srgb(0.92, 0.76, 0.28), 0.4);
    let base = Vec3::new(x, gy, z);
    let rot = Quat::from_rotation_y(yaw);
    let p = |lx: f32, ly: f32, lz: f32| base + rot * Vec3::new(lx * scale, ly * scale, lz * scale);
    ball_at(commands, root, mesh, &black, p(0.0, 0.42, 0.0), Vec3::new(0.68, 0.92, 0.64) * scale);
    ball_at(commands, root, mesh, &white, p(0.0, 0.40, 0.10), Vec3::new(0.52, 0.68, 0.52) * scale);
    ball_at(commands, root, mesh, &black, p(0.0, 0.84, 0.02), Vec3::splat(0.48 * scale));
    ball_at(
        commands,
        root,
        mesh,
        &orange,
        p(0.0, 0.82, 0.26),
        Vec3::new(0.18, 0.14, 0.28) * scale,
    );
    for side in [-1.0f32, 1.0] {
        ball_at(
            commands,
            root,
            mesh,
            &orange,
            p(side * 0.14, 0.02, 0.16),
            Vec3::new(0.20, 0.10, 0.32) * scale,
        );
    }
    if crown {
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            &gold,
            p(0.0, 1.04, 0.0),
            Quat::IDENTITY,
            Vec3::new(0.32, 0.10, 0.32) * scale,
            None,
        );
    }
}

#[allow(clippy::too_many_arguments)]
pub fn build_ice_kingdom(
    commands: &mut Commands,
    meshes: &mut Assets<Mesh>,
    materials: &mut Assets<StandardMaterial>,
    root: Entity,
    mats: &Mats,
    unit_cylinder: &Handle<Mesh>,
    unit_sphere: &Handle<Mesh>,
    collisions: &mut CollisionWorld,
) {
    let i = DISTRICTS.ice;
    let iy = terrain_height(i.x, i.y);

    let snow = solid(materials, Color::srgb(0.93, 0.96, 1.0), 0.75);
    let ice = solid(materials, Color::srgb(0.62, 0.80, 0.94), 0.16);
    let deep_ice = solid(materials, Color::srgb(0.30, 0.52, 0.78), 0.12);
    let ice_white = solid(materials, Color::srgb(0.90, 0.96, 1.0), 0.28);
    let cave = solid(materials, Color::srgb(0.05, 0.10, 0.18), 0.55);
    let eye_glow = glow(
        materials,
        Color::srgb(0.40, 0.86, 1.0),
        LinearRgba::new(0.6, 2.6, 3.4, 1.0),
        0.25,
    );
    let warm_glow = glow(
        materials,
        Color::srgb(1.0, 0.72, 0.36),
        LinearRgba::new(2.6, 1.3, 0.4, 1.0),
        0.4,
    );

    // --- snow ground and frozen lake --------------------------------------
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &snow,
        Vec3::new(i.x, iy + 0.05, i.y),
        Quat::IDENTITY,
        Vec3::new(42.0, 0.10, 42.0),
        None,
    );
    let lake_x = i.x + 13.0;
    let lake_z = i.y - 11.0;
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &deep_ice,
        Vec3::new(lake_x, iy + 0.10, lake_z),
        Quat::IDENTITY,
        Vec3::new(20.0, 0.16, 16.0),
        None,
    );
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &ice,
        Vec3::new(lake_x, iy + 0.18, lake_z),
        Quat::IDENTITY,
        Vec3::new(18.0, 0.12, 14.4),
        None,
    );
    // jetty out onto the lake
    for k in 0..5 {
        add_box(
            commands,
            meshes,
            root,
            &mats.deck,
            Vec3::new(1.6, 0.16, 0.9),
            Vec3::new(lake_x - 7.4 + k as f32 * 1.5, iy + 0.34, lake_z + 2.0),
            Quat::IDENTITY,
            0.6,
        );
    }
    // icebergs
    for (dx, dz, r, h) in [
        (2.0f32, -1.0f32, 1.9f32, 2.6f32),
        (-3.4, 2.6, 1.4, 1.9),
        (5.2, 3.0, 1.1, 1.5),
        (-1.2, -3.2, 1.6, 2.2),
    ] {
        cone_at(
            commands,
            meshes,
            root,
            &ice_white,
            Vec3::new(lake_x + dx, iy + 0.2 + h * 0.4, lake_z + dz),
            r,
            h,
            dx,
        );
    }

    // --- the mountain castle: hollow snow-capped peak with a face ---------
    let peak_x = i.x - 3.0;
    let peak_z = i.y - 1.5;
    let peak_h = 27.0;
    cone_at(
        commands,
        meshes,
        root,
        &ice,
        Vec3::new(peak_x, iy + peak_h * 0.5, peak_z),
        11.0,
        peak_h,
        0.0,
    );
    cone_at(
        commands,
        meshes,
        root,
        &snow,
        Vec3::new(peak_x, iy + peak_h - 6.2, peak_z),
        7.4,
        13.0,
        0.0,
    );
    // the face: two glowing eyes and a mouth entrance, high on the eastern side
    let face_x = peak_x + 5.9;
    let face_y = iy + 17.0;
    for dz in [-2.3f32, 2.3] {
        ball_at(
            commands,
            root,
            unit_sphere,
            &eye_glow,
            Vec3::new(face_x, face_y, peak_z + dz),
            Vec3::new(1.9, 1.5, 1.1),
        );
    }
    // mouth: a dark arch with icicle teeth, the way into the castle
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &cave,
        Vec3::new(face_x - 0.2, face_y - 5.4, peak_z),
        Quat::from_rotation_z(PI * 0.5),
        Vec3::new(6.0, 1.1, 8.4),
        None,
    );
    for k in 0..7 {
        let dz = -2.6 + k as f32 * 0.86;
        let h = 1.1 + (k % 3) as f32 * 0.45;
        cone_at(
            commands,
            meshes,
            root,
            &ice_white,
            Vec3::new(face_x - 0.1, face_y - 4.2 - h * 0.5, peak_z + dz),
            0.26,
            h,
            0.0,
        );
    }
    // a frozen stair up to the mouth
    for k in 0..6 {
        add_box(
            commands,
            meshes,
            root,
            &ice_white,
            Vec3::new(1.7, 0.34, 3.6),
            Vec3::new(face_x + 2.2 + k as f32 * 1.5, iy + 0.4 + k as f32 * 1.9, peak_z),
            Quat::IDENTITY,
            0.5,
        );
    }
    // warm window: one warm light against all the cold, the canon contrast
    ball_at(
        commands,
        root,
        unit_sphere,
        &warm_glow,
        Vec3::new(face_x - 1.0, face_y - 9.6, peak_z + 1.4),
        Vec3::new(0.55, 0.7, 0.4),
    );
    collisions.add_circle(peak_x, peak_z, 11.0, iy - 1.0, iy + peak_h);

    // secondary spire ridge behind and around the peak
    for (dx, dz, r, h) in [
        (-11.0f32, -6.0f32, 5.5f32, 20.0f32),
        (-8.0, 7.5, 4.6, 15.5),
        (1.5, -10.5, 5.0, 18.0),
        (6.5, 8.5, 4.2, 13.5),
        (-14.5, 2.0, 4.0, 12.0),
        (9.0, -4.0, 4.4, 16.0),
    ] {
        let x = i.x + dx;
        let z = i.y + dz;
        let gy = terrain_height(x, z);
        cone_at(commands, meshes, root, &ice, Vec3::new(x, gy + h * 0.5, z), r, h, dx);
        cone_at(
            commands,
            meshes,
            root,
            &snow,
            Vec3::new(x, gy + h - h * 0.22, z),
            r * 0.78,
            h * 0.42,
            dx,
        );
        collisions.add_circle(x, z, r * 0.7, gy - 0.5, gy + h);
    }

    // --- ice curtain wall with spikes -------------------------------------
    let wall_segments = 14;
    for k in 0..wall_segments {
        let a = k as f32 / wall_segments as f32 * std::f32::consts::TAU;
        // open the eastern side for the gate approach
        if a.abs() < 0.5 {
            continue;
        }
        let wx = i.x + a.cos() * 17.6;
        let wz = i.y + a.sin() * 17.6;
        let gy = terrain_height(wx, wz);
        add_box(
            commands,
            meshes,
            root,
            &ice_white,
            Vec3::new(5.0, 4.6, 1.2),
            Vec3::new(wx, gy + 2.3, wz),
            Quat::from_rotation_y(-a + PI * 0.5),
            0.4,
        );
        cone_at(
            commands,
            meshes,
            root,
            &ice,
            Vec3::new(wx, gy + 5.6, wz),
            0.9,
            2.0,
            a,
        );
        collisions.add_box(
            Vec3::new(wx - 2.5, gy - 0.4, wz - 0.7),
            Vec3::new(wx + 2.5, gy + 4.8, wz + 0.7),
        );
    }

    // --- gatehouse on the eastern approach --------------------------------
    let gate_x = i.x + 18.6;
    for (dz, h, r) in [(-3.4f32, 11.0f32, 0.9f32), (3.4, 11.0, 0.9), (-1.8, 7.0, 0.6), (1.8, 7.0, 0.6)] {
        cone_at(
            commands,
            meshes,
            root,
            &ice,
            Vec3::new(gate_x, iy + h * 0.5, i.y + dz),
            r,
            h,
            dz,
        );
        collisions.add_circle(gate_x, i.y + dz, r + 0.2, iy - 0.4, iy + h);
    }
    add_box(
        commands,
        meshes,
        root,
        &ice_white,
        Vec3::new(1.6, 0.7, 7.6),
        Vec3::new(gate_x, iy + 9.4, i.y),
        Quat::IDENTITY,
        0.5,
    );
    for post_z in [-3.6f32, 3.6] {
        add_box(
            commands,
            meshes,
            root,
            &ice_white,
            Vec3::new(0.9, 9.4, 0.9),
            Vec3::new(gate_x, iy + 4.7, i.y + post_z),
            Quat::IDENTITY,
            0.5,
        );
    }
    for k in 0..9 {
        let z = i.y - 3.2 + k as f32 * 0.8;
        let h = 1.0 + (k % 3) as f32 * 0.5;
        cone_at(
            commands,
            meshes,
            root,
            &ice_white,
            Vec3::new(gate_x, iy + 9.0 - h * 0.5, z),
            0.18,
            h,
            0.0,
        );
    }

    // --- penguin colony, golems, igloos, pines ----------------------------
    for (dx, dz, scale, crown) in [
        (7.6f32, -6.2f32, 1.5f32, true),
        (9.0, -7.4, 1.05, false),
        (6.4, -8.2, 0.95, false),
        (8.2, -9.4, 0.9, false),
        (10.0, -5.4, 0.85, false),
        (-8.2, 6.4, 1.3, false),
        (-9.4, 7.6, 1.0, false),
        (-7.2, 8.4, 0.9, false),
        (2.4, 11.0, 1.15, false),
        (3.6, 12.2, 0.95, false),
        (-12.4, -2.6, 1.05, false),
        (-11.2, -4.0, 0.9, false),
    ] {
        ice_penguin(
            commands,
            materials,
            root,
            unit_sphere,
            unit_cylinder,
            i.x + dx,
            i.y + dz,
            dx,
            scale,
            crown,
        );
    }
    for (dx, dz, scale) in [(-5.6f32, -8.4f32, 1.6f32), (4.4, 7.4, 1.4), (-13.0, 9.0, 1.2)] {
        snow_golem(
            commands,
            materials,
            root,
            unit_sphere,
            i.x + dx,
            i.y + dz,
            dx,
            scale,
        );
        collisions.add_circle(i.x + dx, i.y + dz, 0.9, iy - 0.3, iy + 2.6);
    }
    for (dx, dz, scale) in [(-7.0f32, 10.6f32, 1.0f32), (5.0, 13.2, 0.8), (-12.0, 6.0, 0.9)] {
        let x = i.x + dx;
        let z = i.y + dz;
        let gy = terrain_height(x, z);
        ball_at(
            commands,
            root,
            unit_sphere,
            &snow,
            Vec3::new(x, gy + 1.0 * scale, z),
            Vec3::new(5.2, 4.2, 4.8) * scale,
        );
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            &cave,
            Vec3::new(x, gy + 0.8 * scale, z - 2.2 * scale),
            Quat::from_rotation_x(PI * 0.5),
            Vec3::new(1.8, 1.8, 1.8) * scale,
            None,
        );
        collisions.add_circle(x, z, 2.2 * scale, gy - 0.4, gy + 2.2 * scale);
    }
    for (dx, dz, scale) in [
        (-17.0f32, -8.0f32, 1.2f32),
        (12.0, 12.0, 1.35),
        (-6.0, 16.0, 1.1),
        (10.0, -14.0, 1.25),
        (-16.0, 12.0, 1.0),
        (16.0, 4.0, 1.15),
        (2.0, -16.0, 1.3),
        (-13.0, -13.0, 1.1),
    ] {
        snow_pine(
            commands,
            meshes,
            materials,
            root,
            unit_cylinder,
            i.x + dx,
            i.y + dz,
            scale,
        );
    }
    // frozen pool and lanterns inside the wall
    add_unit_cyl(
        commands,
        unit_cylinder,
        root,
        &ice_white,
        Vec3::new(i.x - 1.5, iy + 0.22, i.y + 7.8),
        Quat::IDENTITY,
        Vec3::new(10.0, 0.16, 8.0),
        None,
    );
    for (dx, dz) in [
        (10.4f32, -4.0f32), (10.4, 4.0), (-6.0, -8.0), (-6.0, 8.0), (0.0, -12.0), (0.0, 12.0),
    ] {
        let x = i.x + dx;
        let z = i.y + dz;
        let gy = terrain_height(x, z);
        add_unit_cyl(
            commands,
            unit_cylinder,
            root,
            &ice,
            Vec3::new(x, gy + 1.3, z),
            Quat::IDENTITY,
            Vec3::new(0.32, 2.6, 0.32),
            None,
        );
        ball_at(
            commands,
            root,
            unit_sphere,
            &eye_glow,
            Vec3::new(x, gy + 2.8, z),
            Vec3::new(0.84, 1.1, 0.84),
        );
    }
}
