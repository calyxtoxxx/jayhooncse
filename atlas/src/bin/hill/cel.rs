//! Stylised cel shading pass.
//!
//! Two effects in one fullscreen pass, applied after tonemapping so the whole
//! frame is treated the same way (procedural geometry, Kenney props and the
//! photogrammetry characters):
//!
//! * ink outlines from depth discontinuities — silhouettes and hard creases
//! * banded lighting that keeps hue but flattens the light into steps
//!
//! Based on Bevy's `custom_post_processing` example, with a depth texture added
//! to the bind group for the outline.

use bevy::{
    core_pipeline::prepass::ViewPrepassTextures,
    core_pipeline::{
        core_3d::graph::{Core3d, Node3d},
        fullscreen_vertex_shader::fullscreen_shader_vertex_state,
    },
    ecs::query::QueryItem,
    prelude::*,
    render::{
        extract_component::{
            ComponentUniforms, DynamicUniformIndex, ExtractComponent, ExtractComponentPlugin,
            UniformComponentPlugin,
        },
        render_graph::{
            NodeRunError, RenderGraphApp, RenderGraphContext, RenderLabel, ViewNode, ViewNodeRunner,
        },
        render_resource::{
            binding_types::{sampler, texture_2d, uniform_buffer},
            *,
        },
        renderer::{RenderContext, RenderDevice},
        view::ViewTarget,
        RenderApp,
    },
};

const SHADER_ASSET_PATH: &str = "shaders/cel_post.wgsl";

pub struct CelPlugin;

impl Plugin for CelPlugin {
    fn build(&self, app: &mut App) {
        app.add_plugins((
            ExtractComponentPlugin::<CelSettings>::default(),
            UniformComponentPlugin::<CelSettings>::default(),
        ));

        let Some(render_app) = app.get_sub_app_mut(RenderApp) else {
            return;
        };

        render_app
            .add_render_graph_node::<ViewNodeRunner<CelNode>>(Core3d, CelLabel)
            .add_render_graph_edges(
                Core3d,
                (Node3d::Tonemapping, CelLabel, Node3d::EndMainPassPostProcessing),
            );
    }

    fn finish(&self, app: &mut App) {
        let Some(render_app) = app.get_sub_app_mut(RenderApp) else {
            return;
        };
        render_app.init_resource::<CelPipeline>();
    }
}

/// Ink weight, depth threshold, band count and saturation.
#[derive(Component, Clone, Copy, ExtractComponent, ShaderType)]
pub struct CelSettings {
    /// 0 turns the ink off, 1 is a full dark outline.
    pub ink: f32,
    /// Relative inverse-depth difference that starts an outline.
    pub threshold: f32,
    /// How many light steps the image is flattened into.
    pub bands: f32,
    /// How much of the banded image replaces the original (0..1).
    pub flatten: f32,
    /// Saturation of the flattened result.
    pub saturation: f32,
    /// Extra colour added into the darkest band.
    pub shadow_lift: f32,
    /// Depth where ink starts fading out (normalised).
    pub ink_falloff: f32,
    /// Padding so the uniform stays a multiple of 16 bytes.
    pub pad: f32,
}

impl Default for CelSettings {
    fn default() -> Self {
        Self {
            ink: 0.62,
            threshold: 0.20,
            bands: 4.0,
            flatten: 0.45,
            saturation: 1.06,
            shadow_lift: 1.0,
            ink_falloff: 0.42,
            pad: 0.0,
        }
    }
}

#[derive(Debug, Hash, PartialEq, Eq, Clone, RenderLabel)]
struct CelLabel;

#[derive(Default)]
struct CelNode;

impl ViewNode for CelNode {
    type ViewQuery = (
        &'static ViewTarget,
        &'static CelSettings,
        &'static ViewPrepassTextures,
        &'static DynamicUniformIndex<CelSettings>,
    );

    fn run(
        &self,
        _graph: &mut RenderGraphContext,
        render_context: &mut RenderContext,
        (view_target, _settings, prepass, settings_index): QueryItem<Self::ViewQuery>,
        world: &World,
    ) -> Result<(), NodeRunError> {
        let cel_pipeline = world.resource::<CelPipeline>();
        let pipeline_cache = world.resource::<PipelineCache>();

        let Some(pipeline) = pipeline_cache
            .get_render_pipeline(cel_pipeline.pipeline_for(view_target.main_texture_format()))
        else {
            return Ok(());
        };

        let settings_uniforms = world.resource::<ComponentUniforms<CelSettings>>();
        let Some(settings_binding) = settings_uniforms.uniforms().binding() else {
            return Ok(());
        };

        // Ink lines need the depth the prepass wrote; without DepthPrepass on
        // the camera this texture does not exist.
        let Some(depth) = prepass.depth.as_ref() else {
            return Ok(());
        };

        let post_process = view_target.post_process_write();

        let bind_group = render_context.render_device().create_bind_group(
            "cel_bind_group",
            &cel_pipeline.layout,
            &BindGroupEntries::sequential((
                post_process.source,
                &cel_pipeline.sampler,
                &depth.texture.default_view,
                settings_binding.clone(),
            )),
        );

        let mut render_pass = render_context.begin_tracked_render_pass(RenderPassDescriptor {
            label: Some("cel_pass"),
            color_attachments: &[Some(RenderPassColorAttachment {
                view: post_process.destination,
                resolve_target: None,
                ops: Operations::default(),
            })],
            depth_stencil_attachment: None,
            timestamp_writes: None,
            occlusion_query_set: None,
        });

        render_pass.set_render_pipeline(pipeline);
        render_pass.set_bind_group(0, &bind_group, &[settings_index.index()]);
        render_pass.draw(0..3, 0..1);

        Ok(())
    }
}

#[derive(Resource)]
struct CelPipeline {
    layout: BindGroupLayout,
    sampler: Sampler,
    /// One pipeline per main-texture format. The HDR path renders to
    /// `Rgba16Float` and the non-HDR path to the default sRGB format; a render
    /// pipeline is only valid for the exact format it was built for.
    pipelines: std::collections::HashMap<TextureFormat, CachedRenderPipelineId>,
}

impl CelPipeline {
    fn pipeline_for(&self, format: TextureFormat) -> CachedRenderPipelineId {
        self.pipelines[&format]
    }
}

impl FromWorld for CelPipeline {
    fn from_world(world: &mut World) -> Self {
        let render_device = world.resource::<RenderDevice>();

        let layout = render_device.create_bind_group_layout(
            "cel_bind_group_layout",
            &BindGroupLayoutEntries::sequential(
                ShaderStages::FRAGMENT,
                (
                    texture_2d(TextureSampleType::Float { filterable: true }),
                    sampler(SamplerBindingType::Filtering),
                    texture_2d(TextureSampleType::Float { filterable: false }),
                    uniform_buffer::<CelSettings>(true),
                ),
            ),
        );

        let sampler = render_device.create_sampler(&SamplerDescriptor::default());
        let shader = world.load_asset(SHADER_ASSET_PATH);

        let mut pipelines = std::collections::HashMap::new();
        for format in [TextureFormat::bevy_default(), ViewTarget::TEXTURE_FORMAT_HDR] {
            let descriptor = RenderPipelineDescriptor {
                label: Some("cel_pipeline".into()),
                layout: vec![layout.clone()],
                vertex: fullscreen_shader_vertex_state(),
                fragment: Some(FragmentState {
                    shader: shader.clone(),
                    shader_defs: vec![],
                    entry_point: "fragment".into(),
                    targets: vec![Some(ColorTargetState {
                        format,
                        blend: None,
                        write_mask: ColorWrites::ALL,
                    })],
                }),
                primitive: PrimitiveState::default(),
                depth_stencil: None,
                multisample: MultisampleState::default(),
                push_constant_ranges: vec![],
                zero_initialize_workgroup_memory: false,
            };
            let id = world
                .resource_mut::<PipelineCache>()
                .queue_render_pipeline(descriptor);
            pipelines.insert(format, id);
        }

        Self {
            layout,
            sampler,
            pipelines,
        }
    }
}