"""Lighting, procedural sky+clouds, color management, compositor, and DOF for Blender 5.3 (EEVEE).

Calibrated to match measured viral Roblox reference targets (ref-1..5):
- Saturation Mean: 0.48-0.55 (p90 0.80+)
- Luma Mean:       0.42-0.46
- Contrast p95-05: 0.70-0.74
- Black Floor p01: 0.03-0.05 (rich deep shadows, not milky pale blue)
- Highlight Tint:  Warm golden sunlight (R > G > B)
"""

import math
import bpy
from mathutils import Vector


def _hex_to_linear_rgba(hex_str: str) -> tuple[float, float, float, float]:
    """Convert an sRGB hex color string (e.g. '#9FD8FF') to linear RGBA."""
    h = hex_str.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def _srgb_to_lin(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (_srgb_to_lin(r), _srgb_to_lin(g), _srgb_to_lin(b), 1.0)


def _rgba_socket(sockets, name: str):
    """Return the enabled RGBA socket matching `name` on ShaderNodeMix."""
    for sock in sockets:
        if sock.name == name and sock.type == "RGBA":
            return sock
    return sockets[name]


def _build_sky_world(
    sc: bpy.types.Scene,
    horizon_hex: str,
    zenith_hex: str,
    cloud_color: tuple[float, float, float, float],
    cloud_opacity: float,
    camera_strength: float,
    fill_strength: float,
    world_name: str,
) -> bpy.types.World:
    """Create/rebuild a procedural sky+clouds world with split camera/fill strength."""
    world = sc.world
    if world is None:
        world = bpy.data.worlds.new(world_name)
        sc.world = world
    else:
        world.name = world_name

    # Blender 5.3 still exposes World.node_tree; use_nodes is deprecated in 5.x/6.0
    if hasattr(world, "use_nodes") and world.node_tree is None:
        world.use_nodes = True

    nt = world.node_tree
    nt.nodes.clear()
    nodes = nt.nodes
    links = nt.links

    # Generated texture coordinates -> Separate XYZ for vertical gradient & sky dome
    tex_coord = nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-1100, 120)

    sep_xyz = nodes.new("ShaderNodeSeparateXYZ")
    sep_xyz.location = (-900, 200)
    links.new(tex_coord.outputs["Generated"], sep_xyz.inputs["Vector"])

    # Vertical sky gradient: horizon (#9FD8FF) -> zenith (#2E86F5)
    sky_ramp = nodes.new("ShaderNodeValToRGB")
    sky_ramp.location = (-660, 260)
    sky_ramp.color_ramp.interpolation = "EASE"
    e0 = sky_ramp.color_ramp.elements[0]
    e0.position = 0.0
    e0.color = _hex_to_linear_rgba(horizon_hex)
    e1 = sky_ramp.color_ramp.elements[1]
    e1.position = 0.52
    e1.color = _hex_to_linear_rgba(zenith_hex)
    links.new(sep_xyz.outputs["Z"], sky_ramp.inputs["Fac"])

    # Fluffy procedural clouds (stretched horizontally on upper hemisphere)
    mapping = nodes.new("ShaderNodeMapping")
    mapping.location = (-900, -100)
    mapping.inputs["Scale"].default_value = (1.6, 1.6, 4.2)
    links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])

    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-680, -100)
    noise.inputs["Scale"].default_value = 3.2
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.58
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])

    cloud_ramp = nodes.new("ShaderNodeValToRGB")
    cloud_ramp.location = (-460, -100)
    cloud_ramp.color_ramp.interpolation = "EASE"
    c0 = cloud_ramp.color_ramp.elements[0]
    c0.position = 0.50
    c0.color = (0.0, 0.0, 0.0, 1.0)
    c1 = cloud_ramp.color_ramp.elements[1]
    c1.position = 0.72
    c1.color = (1.0, 1.0, 1.0, 1.0)
    links.new(noise.outputs["Fac"], cloud_ramp.inputs["Fac"])

    # Keep clouds above horizon (fade in cleanly from Z=0.04..0.18)
    horizon_mask = nodes.new("ShaderNodeMapRange")
    horizon_mask.location = (-460, 120)
    horizon_mask.clamp = True
    horizon_mask.inputs["From Min"].default_value = 0.04
    horizon_mask.inputs["From Max"].default_value = 0.18
    horizon_mask.inputs["To Min"].default_value = 0.0
    horizon_mask.inputs["To Max"].default_value = cloud_opacity
    links.new(sep_xyz.outputs["Z"], horizon_mask.inputs["Value"])

    cloud_fac = nodes.new("ShaderNodeMath")
    cloud_fac.operation = "MULTIPLY"
    cloud_fac.location = (-240, 20)
    links.new(cloud_ramp.outputs["Color"], cloud_fac.inputs[0])
    links.new(horizon_mask.outputs["Result"], cloud_fac.inputs[1])

    # Mix sky gradient + fluffy white clouds using ShaderNodeMix (RGBA)
    sky_mix = nodes.new("ShaderNodeMix")
    sky_mix.data_type = "RGBA"
    sky_mix.clamp_factor = True
    sky_mix.location = (-40, 180)
    _rgba_socket(sky_mix.inputs, "B").default_value = cloud_color
    links.new(cloud_fac.outputs["Value"], sky_mix.inputs["Factor"])
    links.new(sky_ramp.outputs["Color"], _rgba_socket(sky_mix.inputs, "A"))

    # Split camera background (vivid sky) vs scene ambient fill (controlled deep shadows)
    bg_camera = nodes.new("ShaderNodeBackground")
    bg_camera.location = (200, 220)
    bg_camera.inputs["Strength"].default_value = camera_strength
    links.new(_rgba_socket(sky_mix.outputs, "Result"), bg_camera.inputs["Color"])

    bg_fill = nodes.new("ShaderNodeBackground")
    bg_fill.location = (200, 60)
    bg_fill.inputs["Strength"].default_value = fill_strength
    links.new(_rgba_socket(sky_mix.outputs, "Result"), bg_fill.inputs["Color"])

    light_path = nodes.new("ShaderNodeLightPath")
    light_path.location = (200, 380)

    mix_shader = nodes.new("ShaderNodeMixShader")
    mix_shader.location = (440, 180)
    links.new(light_path.outputs["Is Camera Ray"], mix_shader.inputs["Fac"])
    links.new(bg_fill.outputs["Background"], mix_shader.inputs[1])
    links.new(bg_camera.outputs["Background"], mix_shader.inputs[2])

    out = nodes.new("ShaderNodeOutputWorld")
    out.location = (660, 180)
    links.new(mix_shader.outputs["Shader"], out.inputs["Surface"])

    return world


def _get_or_create_sun(
    sc: bpy.types.Scene,
    name: str,
    energy: float,
    color: tuple[float, float, float],
    rot_deg: tuple[float, float, float] = (48.0, 0.0, 32.0),
    angle_deg: float = 1.2,
) -> bpy.types.Object:
    """Create or update the directional SUN light in `sc`."""
    sun_obj = sc.objects.get(name)
    if sun_obj is None or sun_obj.type != "LIGHT":
        sun_data = bpy.data.lights.new(name=name, type="SUN")
        sun_obj = bpy.data.objects.new(name=name, object_data=sun_data)
        sc.collection.objects.link(sun_obj)
    else:
        sun_data = sun_obj.data
        sun_data.type = "SUN"

    sun_data.energy = energy
    sun_data.color = color
    sun_data.angle = math.radians(angle_deg)
    sun_obj.location = (0.0, 0.0, 20.0)
    sun_obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return sun_obj


def apply_viral_world(sc: bpy.types.Scene, mood: str = "day") -> bpy.types.Object:
    """Configure procedural sky+clouds world and directional SUN/MOON for the given time-of-day mood.

    Distinct Moods:
    - 'day' / 'morning' / 'golden_day': vivid cyan-blue sky (#9FD8FF -> #2E86F5), fluffy white clouds,
      warm angled morning/day sun (42° tilt, energy=4.6, warm gold).
    - 'noon': intense overhead midday sun (16° from zenith -> tight shadows directly beneath characters),
      bright crisp cyan-white sky (#D6F0FF -> #1E75F0), pure daylight (energy=5.6).
    - 'sunset' / 'dusk': glowing orange-violet horizon (#FF8C42 -> #4A3B8C), warm amber clouds,
      low dramatic 72° sun casting long orange shadows.
    - 'night': deep midnight-indigo sky (#0B1530 -> #030712), dim night clouds, cool silver-blue
      moonlight (energy=1.35), low ambient fill=0.06 so lamps & windows glow.
    - 'school_interior': clean neutral exterior daylight sky, controlled interior fill=0.15.

    Returns the directional SUN/MOON light object.
    """
    m = (mood or "day").strip().lower()

    if m == "noon":
        _build_sky_world(
            sc=sc,
            horizon_hex="#D6F0FF",
            zenith_hex="#1E75F0",
            cloud_color=(1.0, 1.0, 1.0, 1.0),
            cloud_opacity=0.65,
            camera_strength=1.28,
            fill_strength=0.46,
            world_name="ViralWorld_Noon",
        )
        return _get_or_create_sun(
            sc=sc,
            name="ViralSun",
            energy=5.6,
            color=(1.0, 0.99, 0.96),
            rot_deg=(16.0, 0.0, 20.0),
            angle_deg=0.8,
        )

    if m in ("sunset", "dusk", "evening"):
        _build_sky_world(
            sc=sc,
            horizon_hex="#FF8C42",
            zenith_hex="#3B2F6E",
            cloud_color=(1.0, 0.72, 0.50, 1.0),
            cloud_opacity=0.88,
            camera_strength=1.10,
            fill_strength=0.22,
            world_name="ViralWorld_Sunset",
        )
        return _get_or_create_sun(
            sc=sc,
            name="ViralSun",
            energy=3.8,
            color=(1.0, 0.58, 0.28),
            rot_deg=(72.0, 0.0, 48.0),
            angle_deg=2.0,
        )

    if m == "night":
        _build_sky_world(
            sc=sc,
            horizon_hex="#0B1530",
            zenith_hex="#030712",
            cloud_color=(0.14, 0.19, 0.30, 1.0),
            cloud_opacity=0.45,
            camera_strength=0.85,
            fill_strength=0.06,
            world_name="ViralWorld_Night",
        )
        return _get_or_create_sun(
            sc=sc,
            name="ViralSun",
            energy=1.35,
            color=(0.48, 0.66, 1.0),
            rot_deg=(36.0, 0.0, -40.0),
            angle_deg=2.2,
        )

    if m == "school_interior":
        _build_sky_world(
            sc=sc,
            horizon_hex="#DCEEFF",
            zenith_hex="#7EB8F5",
            cloud_color=(1.0, 0.99, 0.97, 1.0),
            cloud_opacity=0.65,
            camera_strength=1.0,
            fill_strength=0.15,
            world_name="ViralWorld_SchoolInterior",
        )
        return _get_or_create_sun(
            sc=sc,
            name="ViralSun",
            energy=3.2,
            color=(1.0, 0.95, 0.88),
            rot_deg=(48.0, 0.0, 32.0),
            angle_deg=1.8,
        )

    # Default: 'day' / 'morning' / 'golden_day'
    _build_sky_world(
        sc=sc,
        horizon_hex="#9FD8FF",
        zenith_hex="#2E86F5",
        cloud_color=(1.0, 0.99, 0.96, 1.0),
        cloud_opacity=0.92,
        camera_strength=1.15,
        fill_strength=0.38,
        world_name="ViralWorld_Day",
    )
    return _get_or_create_sun(
        sc=sc,
        name="ViralSun",
        energy=4.6,
        color=(1.0, 0.87, 0.68),
        rot_deg=(48.0, 0.0, 32.0),
        angle_deg=1.2,
    )


def _setup_compositor_saturation(sc: bpy.types.Scene, sat: float) -> bool:
    """Attach a Hue/Saturation node in the compositor safely across Blender 5.3 / 4.x."""
    if abs(sat - 1.0) < 1e-4:
        return False

    try:
        sc.render.use_compositing = True
    except Exception:
        pass

    # Blender 5.x compositing_node_group API (NodeGroupOutput instead of CompositorNodeComposite)
    try:
        if hasattr(sc, "compositing_node_group"):
            ng = sc.compositing_node_group
            if ng is None:
                ng = bpy.data.node_groups.new("ViralCompositor", "CompositorNodeTree")
                sc.compositing_node_group = ng
            ng.nodes.clear()

            # Ensure an Image output socket exists on the compositor node group interface
            has_img_out = any(
                item.item_type == "SOCKET" and item.in_out == "OUTPUT" and item.name == "Image"
                for item in ng.interface.items_tree
            )
            if not has_img_out:
                ng.interface.new_socket(
                    name="Image", in_out="OUTPUT", socket_type="NodeSocketColor"
                )

            rl = ng.nodes.new("CompositorNodeRLayers")
            rl.location = (-300, 0)

            hs = ng.nodes.new("CompositorNodeHueSat")
            hs.location = (0, 0)
            hs.inputs["Hue"].default_value = 0.5
            hs.inputs["Saturation"].default_value = float(sat)
            hs.inputs["Value"].default_value = 1.0

            out = ng.nodes.new("NodeGroupOutput")
            out.location = (280, 0)

            ng.links.new(rl.outputs["Image"], hs.inputs["Image"])
            ng.links.new(hs.outputs["Image"], out.inputs["Image"])
            return True
    except Exception:
        pass

    # Fallback for Blender 4.x legacy scene.node_tree compositor
    try:
        sc.use_nodes = True
        nt = sc.node_tree
        if nt is not None:
            nt.nodes.clear()
            rl = nt.nodes.new("CompositorNodeRLayers")
            rl.location = (-300, 0)

            hs = nt.nodes.new("CompositorNodeHueSat")
            hs.location = (0, 0)
            hs.inputs["Hue"].default_value = 0.5
            hs.inputs["Saturation"].default_value = float(sat)
            hs.inputs["Value"].default_value = 1.0

            comp = nt.nodes.new("CompositorNodeComposite")
            comp.location = (280, 0)

            nt.links.new(rl.outputs["Image"], hs.inputs["Image"])
            nt.links.new(hs.outputs["Image"], comp.inputs["Image"])
            return True
    except Exception:
        pass

    return False


def apply_viral_color_grade(
    sc: bpy.types.Scene,
    sat: float = 1.28,
    contrast_look: str = "AgX - Medium High Contrast",
) -> None:
    """Configure EEVEE, AgX color management, and subtle compositor saturation boost."""
    # Set EEVEE render engine cleanly (Blender 5.3 uses BLENDER_EEVEE; 4.x uses BLENDER_EEVEE_NEXT)
    for engine_id in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = engine_id
            break
        except Exception:
            continue

    # Enable EEVEE raytracing & shadows when available
    eevee = getattr(sc, "eevee", None)
    if eevee is not None:
        for attr, val in (
            ("use_shadows", True),
            ("use_raytracing", True),
            ("taa_render_samples", 64),
        ):
            try:
                if hasattr(eevee, attr):
                    setattr(eevee, attr, val)
            except Exception:
                pass

    # AgX color management
    vs = sc.view_settings
    try:
        vs.view_transform = "AgX"
    except Exception:
        pass

    for candidate_look in (
        contrast_look,
        "AgX - High Contrast",
        "Medium High Contrast",
        "None",
    ):
        try:
            vs.look = candidate_look
            break
        except Exception:
            continue

    vs.exposure = 0.0
    vs.gamma = 1.0

    # Subtle compositor saturation boost
    _setup_compositor_saturation(sc, sat)


def apply_cam_dof(
    cam_obj: bpy.types.Object,
    target_pt,
    fstop: float = 2.2,
) -> None:
    """Enable camera depth-of-field focused on `target_pt` at the given f-stop."""
    dof = cam_obj.data.dof
    dof.use_dof = True
    dof.focus_object = None
    dof.focus_distance = (Vector(cam_obj.location) - Vector(target_pt)).length
    dof.aperture_fstop = float(fstop)


def disable_cam_dof(cam_obj: bpy.types.Object) -> None:
    """Disable camera depth-of-field (e.g. for wide establishing shots)."""
    cam_obj.data.dof.use_dof = False
