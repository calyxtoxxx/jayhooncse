// Stylised cel pass: ink outlines from the depth buffer + banded lighting.
//
// Runs after tonemapping, so it colours the finished frame. That means it
// applies to everything equally — the procedural primitives, the Kenney props
// and the photogrammetry characters — which is the point: one shading language
// instead of three.
//
// Three things keep it from turning into noise: the sky is never banded,
// banding is blended rather than replacing texture detail, and the ink only
// fires on real depth discontinuities above a distance-weighted threshold.

struct CelSettings {
    // Ink darkness, 0 disables.
    ink: f32,
    // Relative inverse-depth difference that starts an outline.
    threshold: f32,
    // How many light steps the image is flattened into.
    bands: f32,
    // How much of the banded image replaces the original (0..1).
    flatten: f32,
    // Saturation multiplier applied to the flattened result.
    saturation: f32,
    // Extra fill light added into the darkest band so shadows read as colour.
    shadow_lift: f32,
    // Depth beyond which ink fades out (normalised depth, 0..1).
    ink_falloff: f32,
    // Padding: keeps the uniform a multiple of 16 bytes.
    pad: f32,
};

@group(0) @binding(0) var screen_texture: texture_2d<f32>;
@group(0) @binding(1) var screen_sampler: sampler;
@group(0) @binding(2) var depth_texture: texture_2d<f32>;
@group(0) @binding(3) var<uniform> settings: CelSettings;

struct VertexOutput {
    @builtin(position) position: vec4<f32>,
    @location(0) uv: vec2<f32>,
};

@vertex
fn vertex(@builtin(vertex_index) index: u32) -> VertexOutput {
    var positions = array<vec2<f32>, 3>(
        vec2<f32>(-1.0, -1.0),
        vec2<f32>(3.0, -1.0),
        vec2<f32>(-1.0, 3.0),
    );
    let p = positions[index];
    var out: VertexOutput;
    out.position = vec4<f32>(p, 0.0, 1.0);
    out.uv = vec2<f32>(p.x * 0.5 + 0.5, 0.5 - p.y * 0.5);
    return out;
}

// Inverse depth is linear across the screen, so differences of it give a
// scale-independent edge measure.
fn inv_depth(coords: vec2<i32>, limit: vec2<i32>) -> f32 {
    let c = clamp(coords, vec2<i32>(0, 0), limit - vec2<i32>(1, 1));
    let d = textureLoad(depth_texture, c, 0).r;
    return 1.0 / max(d, 0.000001);
}

fn raw_depth(coords: vec2<i32>, limit: vec2<i32>) -> f32 {
    let c = clamp(coords, vec2<i32>(0, 0), limit - vec2<i32>(1, 1));
    return textureLoad(depth_texture, c, 0).r;
}

fn ink_mask(coords: vec2<i32>, limit: vec2<i32>) -> f32 {
    let centre = inv_depth(coords, limit);
    // Four neighbours: cheaper and less noisy than a full 3x3 on grass cards.
    var acc = 0.0;
    acc = acc + abs(centre - inv_depth(coords + vec2<i32>(1, 0), limit));
    acc = acc + abs(centre - inv_depth(coords + vec2<i32>(-1, 0), limit));
    acc = acc + abs(centre - inv_depth(coords + vec2<i32>(0, 1), limit));
    acc = acc + abs(centre - inv_depth(coords + vec2<i32>(0, -1), limit));
    let relative = acc / max(centre, 0.000001);
    return smoothstep(settings.threshold, settings.threshold * 2.5, relative);
}

fn luma(c: vec3<f32>) -> f32 {
    return dot(c, vec3<f32>(0.2126, 0.7152, 0.0722));
}

@fragment
fn fragment(in: VertexOutput) -> @location(0) vec4<f32> {
    let colour = textureSample(screen_texture, screen_sampler, in.uv);
    let dims = vec2<i32>(textureDimensions(screen_texture));
    let coords = vec2<i32>(in.position.xy);

    var c = colour.rgb;

    // The sky keeps its gradient: banding it flattens the only depth cue the
    // horizon has.
    let depth = raw_depth(coords, dims);
    let is_sky = depth >= 0.99999;

    if (!is_sky) {
        // --- banded light --------------------------------------------------
        // Quantise in perceptual space (sqrt), then restore hue by scaling.
        let l = max(luma(c), 0.0001);
        let bands = max(settings.bands, 2.0);
        let perceptual = sqrt(clamp(l, 0.0, 1.0));
        let stepped = floor(perceptual * bands + 0.5) / bands;
        let step_level = stepped * stepped;
        let banded = c * (step_level / l);

        // Lift the darkest band towards colour so shadow is not mud.
        let lifted = banded + vec3<f32>(0.055, 0.045, 0.085) * settings.shadow_lift;

        let inflated = mix(vec3<f32>(luma(lifted)), lifted, settings.saturation);
        c = mix(c, inflated, clamp(settings.flatten, 0.0, 1.0));

        // --- ink -----------------------------------------------------------
        let distance_fade = 1.0 - smoothstep(settings.ink_falloff, 1.0, depth);
        let mask = ink_mask(coords, dims) * distance_fade;
        let ink_colour = vec3<f32>(0.075, 0.048, 0.105);
        c = mix(c, ink_colour, mask * settings.ink);
    }

    return vec4<f32>(clamp(c, vec3<f32>(0.0), vec3<f32>(1.0)), 1.0);
}
