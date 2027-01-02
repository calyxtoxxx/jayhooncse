// CC0 Kenney kit props, placed across the hill and all three districts.
//
// Included into districts.rs.inc (and therefore world.rs), so it shares the
// private helpers: spawn_free_asset, add_box, add_unit_cyl, solid, glow and
// terrain_height.
//
// The models are staged under `assets/free/kenney/<pack>/<name>.glb` with the
// pack's shared `Textures/colormap.png` beside them. Every model's pivot sits
// on its own base, so a placement height of terrain_height(x, z) stands it on
// the ground.
//
// Kenney kits are CC0 (https://kenney.nl/assets). The selected files and their
// licenses are recorded in `assets/free/kenney/manifest.json`.

/// Scale helpers. A Kenney prop is authored around 1 unit; the characters are
/// 1.8 m tall, so most props read correctly between 1.0 and 2.0.
const K_SCALE_PROP: f32 = 1.6;

fn kenney_asset(relative: &str) -> String {
    format!("kenney/{relative}")
}

fn spawn_kenney(
    commands: &mut Commands,
    asset_server: &AssetServer,
    root: Entity,
    pack: &str,
    name: &str,
    x: f32,
    z: f32,
    yaw: f32,
    scale: f32,
    lift: f32,
) -> Entity {
    let y = terrain_height(x, z) + lift;
    spawn_free_asset(
        commands,
        asset_server,
        root,
        &kenney_asset(&format!("{pack}/{name}.glb")),
        Vec3::new(x, y, z),
        yaw,
        scale,
    )
}

/// Row of small food props on a stall counter, in the stall's local frame.
fn stall_goods(
    commands: &mut Commands,
    asset_server: &AssetServer,
    root: Entity,
    x: f32,
    z: f32,
    yaw: f32,
    goods: &[(&str, &str, f32, f32, f32)],
) {
    let base = Vec3::new(x, terrain_height(x, z), z);
    let rot = Quat::from_rotation_y(yaw);
    for (pack, name, lx, lz, scale) in goods {
        let p = base + rot * Vec3::new(*lx, 0.98, *lz);
        spawn_kenney(
            commands,
            asset_server,
            root,
            pack,
            name,
            p.x,
            p.z,
            yaw,
            *scale,
            0.98,
        );
    }
}

pub fn add_free_content(
    commands: &mut Commands,
    asset_server: &AssetServer,
    root: Entity,
    collisions: &mut CollisionWorld,
) {
    let c = DISTRICTS.candy;
    let i = DISTRICTS.ice;
    let v = DISTRICTS.village;

    // ========================================================= CANDY KINGDOM
    // Candy canes flanking the gate approach, clear of the gate pillars.
    let gate_x = c.x - 13.6;
    for sz in [-3.9f32, -3.1, 3.1, 3.9] {
        spawn_kenney(
            commands,
            asset_server,
            root,
            "holiday-kit",
            if sz < 0.0 { "candy-cane-red" } else { "candy-cane-green" },
            gate_x - 1.2,
            c.y + sz,
            0.5 + sz * 0.4,
            4.2,
            0.0,
        );
    }
    // Gingerbread figures at the gumdrop houses.
    for (dx, dz, name, yaw) in [
        (-8.0f32, -5.6f32, "gingerbread-man", 0.3f32),
        (-9.6, 5.4, "gingerbread-woman", -0.4),
        (1.0, 11.6, "gingerbread-man", 2.6),
        (9.2, 4.0, "gingerbread-woman", 1.1),
    ] {
        spawn_kenney(
            commands,
            asset_server,
            root,
            "holiday-kit",
            name,
            c.x + dx,
            c.y + dz,
            yaw,
            2.6,
            0.0,
        );
    }
    // Carts at the market approach.
    for (dx, dz, name, yaw) in [
        (-12.4f32, -8.6f32, "cart", 0.9f32),
        (7.6, 12.4, "cart-high", -1.2),
        (-2.0, -13.4, "cart", 2.2),
    ] {
        let x = c.x + dx;
        let z = c.y + dz;
        spawn_kenney(commands, asset_server, root, "fantasy-town-kit", name, x, z, yaw, 1.7, 0.0);
        collisions.add_circle(x, z, 1.0, terrain_height(x, z) - 0.3, terrain_height(x, z) + 1.6);
    }
    // Sweets laid out on the four market stalls.
    for (dx, dz, yaw) in [
        (-10.6f32, -4.4f32, 0.35f32),
        (-10.4, 4.0, -0.35),
        (-6.0, 8.0, -1.0),
        (-4.0, -11.2, 1.0),
    ] {
        let x = c.x + dx;
        let z = c.y + dz;
        stall_goods(
            commands,
            asset_server,
            root,
            x,
            z,
            yaw,
            &[
                ("food-kit", "cake", -0.9, 0.15, 0.55),
                ("food-kit", "cupcake", -0.3, -0.15, 0.6),
                ("food-kit", "candy-bar", 0.25, 0.2, 0.55),
                ("holiday-kit", "gingerbread-man", 0.8, 0.0, 0.7),
            ],
        );
    }
    // Picnic benches around the plaza and a round fountain off the main axis.
    for (dx, dz, yaw) in [
        (-6.4f32, -0.6f32, 0.2f32),
        (4.6, 4.2, -1.2),
        (-3.2, 6.8, 1.4),
    ] {
        let x = c.x + dx;
        let z = c.y + dz;
        spawn_kenney(commands, asset_server, root, "holiday-kit", "bench", x, z, yaw, 1.5, 0.0);
        collisions.add_circle(x, z, 0.7, terrain_height(x, z) - 0.2, terrain_height(x, z) + 0.8);
    }
    let fx = c.x + 5.2;
    let fz = c.y - 1.4;
    spawn_kenney(
        commands,
        asset_server,
        root,
        "fantasy-town-kit",
        "fountain-round",
        fx,
        fz,
        0.0,
        1.35,
        0.0,
    );
    collisions.add_circle(fx, fz, 1.6, terrain_height(fx, fz) - 0.2, terrain_height(fx, fz) + 0.7);

    // ========================================================== ICE KINGDOM
    // Snow trees ringing the frozen courtyard.
    for (dx, dz, name, scale) in [
        (-13.0f32, -9.0f32, "tree-snow-a", 2.1f32),
        (11.0, 11.6, "tree-snow-b", 2.3),
        (-11.4, 10.2, "tree-snow-a", 1.9),
        (14.4, -1.2, "tree-snow-b", 2.0),
        (2.0, 15.4, "tree-snow-a", 2.2),
    ] {
        let x = i.x + dx;
        let z = i.y + dz;
        spawn_kenney(commands, asset_server, root, "holiday-kit", name, x, z, dx, scale, 0.0);
        collisions.add_circle(x, z, 0.7, terrain_height(x, z) - 0.3, terrain_height(x, z) + 2.4);
    }
    // Snow drifts and boulders on the court edge.
    for (dx, dz, name, pack, scale) in [
        (-8.6f32, -4.2f32, "snow-pile", "holiday-kit", 2.0f32),
        (6.4, -6.8, "snow-pile", "holiday-kit", 1.6),
        (-4.2, 8.4, "snow-pile", "holiday-kit", 1.8),
        (8.8, 7.2, "rocks-large", "castle-kit", 1.2),
        (-10.6, 1.0, "rocks-small", "castle-kit", 1.0),
    ] {
        spawn_kenney(
            commands,
            asset_server,
            root,
            pack,
            name,
            i.x + dx,
            i.y + dz,
            dx * 0.3,
            scale,
            0.0,
        );
    }
    // Snowmen beside the igloo.
    for (dx, dz, scale) in [(-9.4f32, 8.2f32, 1.5f32), (-4.6, 12.4, 1.2)] {
        let x = i.x + dx;
        let z = i.y + dz;
        spawn_kenney(commands, asset_server, root, "holiday-kit", "snowman", x, z, dx, scale, 0.0);
        collisions.add_circle(x, z, 0.6, terrain_height(x, z) - 0.2, terrain_height(x, z) + 1.7);
    }
    // A bench facing the frozen pool, and lanterns hanging from the gate lintel.
    for (dx, dz, yaw) in [(-1.5f32, 3.4f32, 0.0f32), (2.6, 8.6, 3.0)] {
        spawn_kenney(
            commands,
            asset_server,
            root,
            "holiday-kit",
            "bench-short",
            i.x + dx,
            i.y + dz,
            yaw,
            1.5,
            0.0,
        );
    }
    for sz in [-1.8f32, 1.8] {
        spawn_kenney(
            commands,
            asset_server,
            root,
            "holiday-kit",
            "lantern-hanging",
            i.x + 14.2,
            i.y + sz,
            0.0,
            1.5,
            6.1,
        );
    }

    // ==================================================== GRASS LANDS VILLAGE
    // Benches round the green, set back from the well's sightline.
    for (dx, dz, yaw) in [
        (-4.6f32, -3.2f32, 0.9f32),
        (4.6, -2.6, -0.9),
        (1.8, 4.6, PI),
        (-5.2, 3.6, 0.4),
    ] {
        let x = v.x + dx;
        let z = v.y + dz;
        spawn_kenney(commands, asset_server, root, "holiday-kit", "bench", x, z, yaw, 1.25, 0.0);
        collisions.add_circle(x, z, 0.7, terrain_height(x, z) - 0.2, terrain_height(x, z) + 0.8);
    }
    // Carts and split wood at the market edge.
    for (dx, dz, name, pack, yaw, scale) in [
        (-8.6f32, -5.4f32, "cart", "fantasy-town-kit", 0.6f32, 1.7f32),
        (10.4, 10.2, "cart-high", "fantasy-town-kit", -1.4, 1.6),
        (5.2, -6.4, "log_stack", "nature-kit", 0.0, 1.4),
        (-2.4, -5.8, "log_large", "nature-kit", 1.1, 1.1),
    ] {
        let x = v.x + dx;
        let z = v.y + dz;
        spawn_kenney(commands, asset_server, root, pack, name, x, z, yaw, scale, 0.0);
        collisions.add_circle(x, z, 0.8, terrain_height(x, z) - 0.2, terrain_height(x, z) + 1.2);
    }
    // Pumpkins by the cottages and a fountain on the green.
    for (dx, dz, scale) in [
        (-11.8f32, 6.4f32, 0.9f32),
        (7.0, -11.2, 0.8),
        (13.2, 3.2, 0.85),
        (-15.0, 8.2, 0.7),
    ] {
        spawn_kenney(
            commands,
            asset_server,
            root,
            "nature-kit",
            "crop_pumpkin",
            v.x + dx,
            v.y + dz,
            dx,
            scale,
            0.0,
        );
    }
    let vfx = v.x + 6.4;
    let vfz = v.y - 5.6;
    spawn_kenney(
        commands,
        asset_server,
        root,
        "fantasy-town-kit",
        "fountain-round",
        vfx,
        vfz,
        0.2,
        1.2,
        0.0,
    );
    collisions.add_circle(vfx, vfz, 1.4, terrain_height(vfx, vfz) - 0.2, terrain_height(vfx, vfz) + 0.7);

    // ======================================================== HILL AND CLEARING
    // Split firewood and mushroom clumps around the fire clearing and roots.
    for (x, z, name, pack, yaw, scale) in [
        (6.4f32, 3.6f32, "log_stack", "nature-kit", 0.5f32, 1.5f32),
        (9.2, 3.9, "log_large", "nature-kit", 1.1, 1.2),
        (-1.2, 2.0, "mushroom_redGroup", "nature-kit", 0.0, 1.4),
        (2.6, -1.4, "mushroom_tanGroup", "nature-kit", 0.8, 1.3),
        (-3.4, 5.2, "mushroom_redGroup", "nature-kit", 1.9, 1.2),
        (4.4, -4.6, "flower_redA", "nature-kit", 0.0, 1.5),
        (5.2, -5.4, "flower_yellowA", "nature-kit", 0.7, 1.4),
    ] {
        spawn_kenney(commands, asset_server, root, pack, name, x, z, yaw, scale, 0.0);
    }
    // Pancakes, mugs and pie by the fire log.
    for (x, z, name, scale, lift) in [
        (7.05f32, 2.86f32, "pancakes", 0.75f32, 0.62f32),
        (7.7, 2.72, "mug", 0.7, 0.62),
        (6.7, 2.35, "pie", 0.4, 0.05),
    ] {
        spawn_kenney(commands, asset_server, root, "food-kit", name, x, z, 0.4, scale, lift);
    }

    // ================================================================== MEADOW
    // The picnic: pie, pancakes, mugs and a keg laid on the quilt.
    let qx = 15.0;
    let qz = 12.9;
    let qg = terrain_height(qx, qz);
    for (dx, dz, name, scale) in [
        (-0.5f32, 0.2f32, "pie", 0.40f32),
        (0.15, -0.35, "pancakes", 0.60),
        (0.55, 0.3, "mug", 0.60),
        (-0.15, 0.55, "apple", 0.70),
        (0.75, -0.4, "banana", 0.70),
    ] {
        spawn_kenney(
            commands,
            asset_server,
            root,
            "food-kit",
            name,
            qx + dx,
            qz + dz,
            0.7,
            scale,
            0.14,
        );
    }
    let _ = qg;
    // Wildflower clumps through the meadow.
    for (dx, dz, name) in [
        (-3.2f32, -1.6f32, "flower_purpleA"),
        (2.4, -2.4, "flower_yellowA"),
        (-1.4, 2.8, "flower_redA"),
        (4.2, 1.2, "flower_purpleA"),
        (-4.6, 2.2, "flower_yellowA"),
        (1.2, 4.4, "flower_redA"),
        (-2.2, -4.2, "flower_yellowA"),
        (5.0, -1.0, "flower_purpleA"),
    ] {
        spawn_kenney(
            commands,
            asset_server,
            root,
            "nature-kit",
            name,
            qx + dx,
            qz + dz,
            dx * 0.7,
            1.6,
            0.0,
        );
    }
    // A pumpkin patch on the meadow edge.
    for (dx, dz, scale) in [(-6.2f32, 3.6f32, 0.9f32), (-5.0, 4.6, 0.7), (-7.0, 4.2, 0.8)] {
        spawn_kenney(
            commands,
            asset_server,
            root,
            "nature-kit",
            "crop_pumpkin",
            qx + dx,
            qz + dz,
            dx,
            scale,
            0.0,
        );
    }

    // ==================================================================== POND
    // A canoe drawn up on the Tree Fort pond, with its paddle and a drift log.
    let canoe_x = POND_X + 0.55;
    let canoe_z = POND_Z + 1.15;
    spawn_kenney(
        commands,
        asset_server,
        root,
        "nature-kit",
        "canoe",
        canoe_x,
        canoe_z,
        2.05,
        1.7,
        POND_LEVEL + 0.03 - terrain_height(canoe_x, canoe_z),
    );
    let paddle_x = POND_X - 0.95;
    let paddle_z = POND_Z + 1.75;
    spawn_kenney(
        commands,
        asset_server,
        root,
        "nature-kit",
        "canoe_paddle",
        paddle_x,
        paddle_z,
        0.55,
        1.4,
        0.02,
    );
    spawn_kenney(
        commands,
        asset_server,
        root,
        "nature-kit",
        "log_large",
        POND_X - 3.3,
        POND_Z + 1.5,
        0.8,
        1.3,
        0.0,
    );
    for (dx, dz, name) in [
        (2.9f32, -1.9f32, "flower_redA"),
        (3.4, 0.4, "flower_yellowA"),
        (-2.6, -1.6, "mushroom_redGroup"),
        (1.6, 2.6, "flower_purpleA"),
    ] {
        spawn_kenney(
            commands,
            asset_server,
            root,
            "nature-kit",
            name,
            POND_X + dx,
            POND_Z + dz,
            dx,
            1.4,
            0.0,
        );
    }

    // =============================================================== TRAILHEADS
    // Benches and signs where the trails leave the hill, so the routes read.
    for (x, z, yaw) in [
        (11.4f32, 25.6f32, -0.6f32),
        (19.6, -12.4, 0.9),
        (-19.6, 6.8, 2.4),
    ] {
        spawn_kenney(commands, asset_server, root, "holiday-kit", "bench", x, z, yaw, 1.4, 0.0);
        collisions.add_circle(x, z, 0.7, terrain_height(x, z) - 0.2, terrain_height(x, z) + 0.8);
    }
    // Flag pennants on the district approaches.
    for (x, z, yaw) in [
        (c.x - 15.4f32, c.y - 5.2f32, 0.6f32),
        (i.x + 16.4, i.y + 5.0, -0.5),
        (v.x - 6.4, v.y - 9.6, 2.2),
    ] {
        spawn_kenney(commands, asset_server, root, "castle-kit", "flag", x, z, yaw, 2.4, 0.0);
    }
}
