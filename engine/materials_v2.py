"""Procedural PBR material library for Blender 5.3 (EEVEE).

Every material uses Object texture coordinates (ShaderNodeTexCoord.outputs['Object'])
so primitive boxes and planes receive crisp world-scale tiling with no UVs required
and zero flat solid-color surfaces.
"""

from __future__ import annotations

import bpy

_CACHE: dict[str, bpy.types.Material] = {}


def clear_cache() -> None:
    """Clear the module-level material cache."""
    _CACHE.clear()


def _get_cached(name: str) -> bpy.types.Material | None:
    mat = _CACHE.get(name)
    if mat is not None:
        try:
            if mat.name in bpy.data.materials:
                return mat
        except ReferenceError:
            pass
        _CACHE.pop(name, None)
    existing = bpy.data.materials.get(name)
    if existing is not None:
        _CACHE[name] = existing
        return existing
    return None


def _rgba(color: tuple[float, ...]) -> tuple[float, float, float, float]:
    if len(color) == 4:
        return (float(color[0]), float(color[1]), float(color[2]), float(color[3]))
    return (float(color[0]), float(color[1]), float(color[2]), 1.0)


def _scale_color(
    color: tuple[float, ...], factor: float
) -> tuple[float, float, float, float]:
    r, g, b, a = _rgba(color)
    return (
        max(0.0, min(1.0, r * factor)),
        max(0.0, min(1.0, g * factor)),
        max(0.0, min(1.0, b * factor)),
        a,
    )


def _enabled_socket(sockets, name: str):
    for sock in sockets:
        if sock.name == name and sock.enabled:
            return sock
    return sockets[name]


def _mix_rgba(
    nt: bpy.types.NodeTree,
    a: tuple[float, ...] | None = None,
    b: tuple[float, ...] | None = None,
    factor: float = 0.5,
    blend_type: str = "MIX",
    clamp: bool = True,
):
    """Create a Blender 5.3 ShaderNodeMix configured for RGBA."""
    node = nt.nodes.new("ShaderNodeMix")
    node.data_type = "RGBA"
    node.blend_type = blend_type
    node.clamp_factor = clamp

    fac_in = _enabled_socket(node.inputs, "Factor")
    a_in = _enabled_socket(node.inputs, "A")
    b_in = _enabled_socket(node.inputs, "B")
    res_out = _enabled_socket(node.outputs, "Result")

    fac_in.default_value = factor
    if a is not None:
        a_in.default_value = _rgba(a)
    if b is not None:
        b_in.default_value = _rgba(b)
    return node, fac_in, a_in, b_in, res_out


def _mix_vec(nt: bpy.types.NodeTree, factor: float = 0.5):
    """Create a Blender 5.3 ShaderNodeMix configured for VECTOR."""
    node = nt.nodes.new("ShaderNodeMix")
    node.data_type = "VECTOR"
    node.clamp_factor = True

    fac_in = _enabled_socket(node.inputs, "Factor")
    a_in = _enabled_socket(node.inputs, "A")
    b_in = _enabled_socket(node.inputs, "B")
    res_out = _enabled_socket(node.outputs, "Result")

    fac_in.default_value = factor
    return node, fac_in, a_in, b_in, res_out


def _map_range(
    nt: bpy.types.NodeTree,
    src_socket,
    from_min: float = 0.0,
    from_max: float = 1.0,
    to_min: float = 0.0,
    to_max: float = 1.0,
    clamp: bool = True,
):
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = clamp
    mr.inputs["From Min"].default_value = from_min
    mr.inputs["From Max"].default_value = from_max
    mr.inputs["To Min"].default_value = to_min
    mr.inputs["To Max"].default_value = to_max
    nt.links.new(src_socket, mr.inputs["Value"])
    return mr.outputs["Result"]


def _math(nt: bpy.types.NodeTree, op: str, a=None, b=None):
    node = nt.nodes.new("ShaderNodeMath")
    node.operation = op
    if a is not None:
        if isinstance(a, (int, float)):
            node.inputs[0].default_value = float(a)
        else:
            nt.links.new(a, node.inputs[0])
    if b is not None:
        if isinstance(b, (int, float)):
            node.inputs[1].default_value = float(b)
        else:
            nt.links.new(b, node.inputs[1])
    return node.outputs["Value"]


def _add_bump(
    nt: bpy.types.NodeTree,
    height_socket,
    bsdf: bpy.types.Node,
    strength: float = 0.25,
    distance: float = 0.02,
):
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    nt.links.new(height_socket, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return bump


def _box_2d_coords(nt: bpy.types.NodeTree, obj_vec):
    """Project 3D Object coords cleanly onto X, Y, and Z faces for 2D textures.

    Horizontal/pitched faces (|Nz| > 0.55) use (X, Y, Z).
    Y-facing walls use (X, Z, Y) and X-facing walls use (Y, Z, X), so horizontal
    courses (brick, clapboard, tile, shingles, planks) never stretch vertically.
    """
    sep_pos = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(obj_vec, sep_pos.inputs["Vector"])

    # Y-facing wall: (X, Z, Y)
    xz_vec = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep_pos.outputs["X"], xz_vec.inputs["X"])
    nt.links.new(sep_pos.outputs["Z"], xz_vec.inputs["Y"])
    nt.links.new(sep_pos.outputs["Y"], xz_vec.inputs["Z"])

    # X-facing wall: (Y, Z, X)
    yz_vec = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep_pos.outputs["Y"], yz_vec.inputs["X"])
    nt.links.new(sep_pos.outputs["Z"], yz_vec.inputs["Y"])
    nt.links.new(sep_pos.outputs["X"], yz_vec.inputs["Z"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])

    abs_nx = _math(nt, "ABSOLUTE", sep_n.outputs["X"])
    abs_ny = _math(nt, "ABSOLUTE", sep_n.outputs["Y"])
    abs_nz = _math(nt, "ABSOLUTE", sep_n.outputs["Z"])

    is_x_wall = _math(nt, "GREATER_THAN", abs_nx, abs_ny)
    is_horiz = _math(nt, "GREATER_THAN", abs_nz, 0.55)

    _, wall_fac, wall_a, wall_b, wall_out = _mix_vec(nt)
    nt.links.new(is_x_wall, wall_fac)
    nt.links.new(xz_vec.outputs["Vector"], wall_a)
    nt.links.new(yz_vec.outputs["Vector"], wall_b)

    _, final_fac, final_a, final_b, final_out = _mix_vec(nt)
    nt.links.new(is_horiz, final_fac)
    nt.links.new(wall_out, final_a)
    nt.links.new(obj_vec, final_b)
    return final_out


def _new_mat(name: str):
    mat = bpy.data.materials.new(name=name)
    if not mat.use_nodes:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (300, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    tex_coord.location = (-800, 0)

    _CACHE[name] = mat
    return mat, nt, bsdf, tex_coord


def mat_solid(
    name: str,
    rgb: tuple[float, ...],
    rough: float = 0.55,
    metal: float = 0.0,
    emit: tuple[float, ...] | None = None,
    es: float = 0.0,
) -> bpy.types.Material:
    """Clean trim/frame/sign material with subtle micro-grain (never flat)."""
    cached = _get_cached(name)
    if cached is not None:
        return cached

    mat, nt, bsdf, tex_coord = _new_mat(name)
    obj_vec = tex_coord.outputs["Object"]

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.6
    nt.links.new(obj_vec, noise.inputs["Vector"])

    _, col_fac, _, _, col_out = _mix_rgba(
        nt,
        a=_scale_color(rgb, 0.93),
        b=_scale_color(rgb, 1.05),
    )
    nt.links.new(noise.outputs["Fac"], col_fac)
    nt.links.new(col_out, bsdf.inputs["Base Color"])

    rough_out = _map_range(
        nt,
        noise.outputs["Fac"],
        0.2,
        0.8,
        max(0.02, rough - 0.04),
        min(0.98, rough + 0.04),
    )
    nt.links.new(rough_out, bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = float(metal)

    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = _rgba(emit)
        bsdf.inputs["Emission Strength"].default_value = float(es)
    elif es > 0.0:
        bsdf.inputs["Emission Color"].default_value = _rgba(rgb)
        bsdf.inputs["Emission Strength"].default_value = float(es)

    _add_bump(nt, noise.outputs["Fac"], bsdf, strength=0.025, distance=0.004)
    return mat


def mat_brick(
    name: str,
    color: tuple[float, ...] = (0.58, 0.16, 0.10),
    mortar: tuple[float, ...] = (0.76, 0.72, 0.66),
    scale: float = 2.2,
    rough: float = 0.74,
) -> bpy.types.Material:
    """Procedural running-bond brick with noise weathering and recessed mortar bump."""
    cached = _get_cached(name)
    if cached is not None:
        return cached

    mat, nt, bsdf, tex_coord = _new_mat(name)
    obj_vec = tex_coord.outputs["Object"]
    box_vec = _box_2d_coords(nt, obj_vec)

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.offset_frequency = 2
    brick.squash = 1.0
    brick.squash_frequency = 2
    brick.inputs["Color1"].default_value = _rgba(color)
    brick.inputs["Color2"].default_value = _scale_color(color, 0.76)
    brick.inputs["Mortar"].default_value = _rgba(mortar)
    brick.inputs["Scale"].default_value = scale
    brick.inputs["Mortar Size"].default_value = 0.022
    brick.inputs["Mortar Smooth"].default_value = 0.14
    brick.inputs["Bias"].default_value = -0.15
    brick.inputs["Brick Width"].default_value = 0.50
    brick.inputs["Row Height"].default_value = 0.25
    nt.links.new(box_vec, brick.inputs["Vector"])

    weather = nt.nodes.new("ShaderNodeTexNoise")
    weather.inputs["Scale"].default_value = scale * 1.4
    weather.inputs["Detail"].default_value = 6.0
    weather.inputs["Roughness"].default_value = 0.65
    nt.links.new(obj_vec, weather.inputs["Vector"])

    # Subtle tonal variation across bricks
    _, tint_fac, _, _, tint_out = _mix_rgba(
        nt,
        a=(0.82, 0.80, 0.78, 1.0),
        b=(1.08, 1.05, 1.02, 1.0),
    )
    nt.links.new(weather.outputs["Fac"], tint_fac)

    _, mul_fac, mul_a, mul_b, mul_out = _mix_rgba(
        nt, factor=0.35, blend_type="MULTIPLY"
    )
    nt.links.new(brick.outputs["Color"], mul_a)
    nt.links.new(tint_out, mul_b)
    nt.links.new(mul_out, bsdf.inputs["Base Color"])

    # Mortar is slightly rougher than brick face (Fac: 0 = brick, 1 = mortar in Brick node)
    # Use Brick Fac mapped cleanly to roughness
    rough_out = _map_range(
        nt,
        brick.outputs["Fac"],
        0.0,
        1.0,
        rough,
        min(0.96, rough + 0.14),
    )
    nt.links.new(rough_out, bsdf.inputs["Roughness"])

    # Recessed mortar + fine clay grain bump
    inv_mortar = _math(nt, "SUBTRACT", 1.0, brick.outputs["Fac"])
    grain = _math(nt, "MULTIPLY", weather.outputs["Fac"], 0.18)
    height = _math(nt, "ADD", inv_mortar, grain)
    _add_bump(nt, height, bsdf, strength=0.38, distance=0.025)
    return mat


def mat_cobble(
    name: str,
    c1: tuple[float, ...] = (0.44, 0.40, 0.36),
    c2: tuple[float, ...] = (0.28, 0.25, 0.23),
    scale: float = 2.8,
    rough: float = 0.78,
) -> bpy.types.Material:
    """Cobblestone using Voronoi DISTANCE_TO_EDGE mortar + F1 per-stone color + bump."""
    cached = _get_cached(name)
    if cached is not None:
        return cached

    mat, nt, bsdf, tex_coord = _new_mat(name)
    obj_vec = tex_coord.outputs["Object"]

    vor_edge = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_edge.feature = "DISTANCE_TO_EDGE"
    vor_edge.inputs["Scale"].default_value = scale
    vor_edge.inputs["Randomness"].default_value = 0.85
    nt.links.new(obj_vec, vor_edge.inputs["Vector"])

    vor_f1 = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_f1.feature = "F1"
    vor_f1.inputs["Scale"].default_value = scale
    vor_f1.inputs["Randomness"].default_value = 0.85
    nt.links.new(obj_vec, vor_f1.inputs["Vector"])

    grain_noise = nt.nodes.new("ShaderNodeTexNoise")
    grain_noise.inputs["Scale"].default_value = scale * 4.5
    grain_noise.inputs["Detail"].default_value = 6.0
    grain_noise.inputs["Roughness"].default_value = 0.7
    nt.links.new(obj_vec, grain_noise.inputs["Vector"])

    # Per-stone color variation from F1 Color red channel
    sep_col = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor_f1.outputs["Color"], sep_col.inputs["Color"])

    _, stone_fac, _, _, stone_col = _mix_rgba(nt, a=c1, b=c2)
    nt.links.new(sep_col.outputs["Red"], stone_fac)

    # Mineral speckle on stone faces
    _, speck_fac, speck_a, _, speck_col = _mix_rgba(
        nt,
        b=_scale_color(c2, 0.75),
    )
    speck_amt = _map_range(nt, grain_noise.outputs["Fac"], 0.25, 0.80, 0.0, 0.30)
    nt.links.new(speck_amt, speck_fac)
    nt.links.new(stone_col, speck_a)

    # Dark mortar mask from DISTANCE_TO_EDGE (0 = mortar, 1 = stone)
    stone_mask = _map_range(nt, vor_edge.outputs["Distance"], 0.02, 0.085, 0.0, 1.0)
    _, final_fac, _, final_b, final_col = _mix_rgba(
        nt,
        a=_scale_color(c2, 0.38),
    )
    nt.links.new(stone_mask, final_fac)
    nt.links.new(speck_col, final_b)
    nt.links.new(final_col, bsdf.inputs["Base Color"])

    rough_out = _map_range(
        nt,
        stone_mask,
        0.0,
        1.0,
        min(0.96, rough + 0.14),
        max(0.25, rough - 0.06),
    )
    nt.links.new(rough_out, bsdf.inputs["Roughness"])

    # Rounded cobble dome + mineral grit bump
    dome = _map_range(nt, vor_edge.outputs["Distance"], 0.0, 0.22, 0.0, 1.0)
    grit = _math(nt, "MULTIPLY", grain_noise.outputs["Fac"], 0.15)
    height = _math(nt, "ADD", dome, grit)
    _add_bump(nt, height, bsdf, strength=0.45, distance=0.03)
    return mat


def mat_wood_planks(
    name: str,
    c1: tuple[float, ...] = (0.48, 0.25, 0.10),
    c2: tuple[float, ...] = (0.33, 0.16, 0.06),
    scale: float = 2.5,
    rough: float = 0.50,
) -> bpy.types.Material:
    """Wood planks with Wave grain, Brick plank seams, and grain/seam bump."""
    cached = _get_cached(name)
    if cached is not None:
        return cached

    mat, nt, bsdf, tex_coord = _new_mat(name)
    obj_vec = tex_coord.outputs["Object"]
    box_vec = _box_2d_coords(nt, obj_vec)

    # Stretched coordinates for elongated wood grain
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (0.35, 2.6, 1.0)
    nt.links.new(box_vec, mapping.inputs["Vector"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = scale * 1.6
    wave.inputs["Distortion"].default_value = 6.5
    wave.inputs["Detail"].default_value = 5.0
    wave.inputs["Detail Scale"].default_value = 1.6
    nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])

    # Plank seams via Brick node
    planks = nt.nodes.new("ShaderNodeTexBrick")
    planks.offset = 0.5
    planks.offset_frequency = 2
    planks.inputs["Color1"].default_value = (1.0, 1.0, 1.0, 1.0)
    planks.inputs["Color2"].default_value = (0.84, 0.80, 0.76, 1.0)
    planks.inputs["Mortar"].default_value = (0.18, 0.10, 0.05, 1.0)
    planks.inputs["Scale"].default_value = scale
    planks.inputs["Mortar Size"].default_value = 0.010
    planks.inputs["Mortar Smooth"].default_value = 0.12
    planks.inputs["Brick Width"].default_value = 1.60
    planks.inputs["Row Height"].default_value = 0.20
    nt.links.new(box_vec, planks.inputs["Vector"])

    # Grain color
    _, grain_fac, _, _, grain_col = _mix_rgba(nt, a=c1, b=c2)
    nt.links.new(wave.outputs["Fac"], grain_fac)

    # Plank-to-plank variation + dark seams
    _, plank_fac, plank_a, plank_b, plank_col = _mix_rgba(
        nt, factor=0.85, blend_type="MULTIPLY"
    )
    nt.links.new(grain_col, plank_a)
    nt.links.new(planks.outputs["Color"], plank_b)
    nt.links.new(plank_col, bsdf.inputs["Base Color"])

    rough_out = _map_range(
        nt,
        wave.outputs["Fac"],
        0.0,
        1.0,
        max(0.10, rough - 0.08),
        min(0.95, rough + 0.08),
    )
    nt.links.new(rough_out, bsdf.inputs["Roughness"])

    inv_seam = _math(nt, "SUBTRACT", 1.0, planks.outputs["Fac"])
    grain_h = _math(nt, "MULTIPLY", wave.outputs["Fac"], 0.22)
    height = _math(nt, "ADD", inv_seam, grain_h)
    _add_bump(nt, height, bsdf, strength=0.22, distance=0.015)
    return mat


def mat_clapboard(
    name: str,
    color: tuple[float, ...] = (0.92, 0.90, 0.84),
    scale: float = 4.5,
    rough: float = 0.60,
) -> bpy.types.Material:
    """Horizontal clapboard siding strips with beveled shadow lines and bump."""
    cached = _get_cached(name)
    if cached is not None:
        return cached

    mat, nt, bsdf, tex_coord = _new_mat(name)
    obj_vec = tex_coord.outputs["Object"]
    box_vec = _box_2d_coords(nt, obj_vec)

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(box_vec, sep.inputs["Vector"])

    # Sawtooth profile per horizontal siding board (0 at bottom shadow lip -> 1 at top)
    scaled_v = _math(nt, "MULTIPLY", sep.outputs["Y"], scale)
    saw = _math(nt, "FRACT", scaled_v)

    paint_noise = nt.nodes.new("ShaderNodeTexNoise")
    paint_noise.inputs["Scale"].default_value = scale * 2.8
    paint_noise.inputs["Detail"].default_value = 5.0
    paint_noise.inputs["Roughness"].default_value = 0.6
    nt.links.new(obj_vec, paint_noise.inputs["Vector"])

    # Crisp dark overlap shadow line near saw == 0
    shadow_mask = _map_range(nt, saw, 0.0, 0.11, 0.0, 1.0)
    _, base_fac, _, _, base_col = _mix_rgba(
        nt,
        a=_scale_color(color, 0.58),
        b=color,
    )
    nt.links.new(shadow_mask, base_fac)

    # Subtle painted wood weathering
    _, paint_fac, paint_a, _, paint_out = _mix_rgba(
        nt,
        b=_scale_color(color, 0.90),
    )
    paint_amt = _map_range(nt, paint_noise.outputs["Fac"], 0.25, 0.75, 0.0, 0.25)
    nt.links.new(paint_amt, paint_fac)
    nt.links.new(base_col, paint_a)
    nt.links.new(paint_out, bsdf.inputs["Base Color"])

    rough_out = _map_range(
        nt,
        paint_noise.outputs["Fac"],
        0.2,
        0.8,
        max(0.15, rough - 0.06),
        min(0.95, rough + 0.06),
    )
    nt.links.new(rough_out, bsdf.inputs["Roughness"])

    # Beveled siding slope + fine paint texture bump
    fine = _math(nt, "MULTIPLY", paint_noise.outputs["Fac"], 0.06)
    height = _math(nt, "ADD", saw, fine)
    _add_bump(nt, height, bsdf, strength=0.34, distance=0.022)
    return mat


def mat_terrazzo(
    name: str,
    base: tuple[float, ...] = (0.86, 0.84, 0.80),
    rough: float = 0.18,
) -> bpy.types.Material:
    """Speckled school hallway terrazzo tile with Voronoi colored aggregate chips."""
    cached = _get_cached(name)
    if cached is not None:
        return cached

    mat, nt, bsdf, tex_coord = _new_mat(name)
    obj_vec = tex_coord.outputs["Object"]

    # Medium aggregate chips
    vor_med = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_med.feature = "F1"
    vor_med.inputs["Scale"].default_value = 18.0
    vor_med.inputs["Randomness"].default_value = 1.0
    nt.links.new(obj_vec, vor_med.inputs["Vector"])

    # Fine speckles
    vor_fine = nt.nodes.new("ShaderNodeTexVoronoi")
    vor_fine.feature = "F1"
    vor_fine.inputs["Scale"].default_value = 42.0
    vor_fine.inputs["Randomness"].default_value = 1.0
    nt.links.new(obj_vec, vor_fine.inputs["Vector"])

    # Natural stone chip palette from Voronoi Color
    sep_med = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor_med.outputs["Color"], sep_med.inputs["Color"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    elems = ramp.color_ramp.elements
    elems[0].position = 0.0
    elems[0].color = (0.34, 0.36, 0.40, 1.0)  # slate grey
    elems[1].position = 0.42
    elems[1].color = (0.68, 0.56, 0.42, 1.0)  # warm tan
    e2 = ramp.color_ramp.elements.new(0.75)
    e2.color = (0.56, 0.34, 0.28, 1.0)  # muted terracotta
    e3 = ramp.color_ramp.elements.new(1.0)
    e3.color = (0.94, 0.92, 0.88, 1.0)  # light marble
    nt.links.new(sep_med.outputs["Red"], ramp.inputs["Fac"])

    med_mask = _map_range(nt, vor_med.outputs["Distance"], 0.26, 0.34, 1.0, 0.0)
    fine_mask = _map_range(nt, vor_fine.outputs["Distance"], 0.20, 0.28, 1.0, 0.0)

    _, m1_fac, _, m1_b, m1_out = _mix_rgba(nt, a=base)
    nt.links.new(med_mask, m1_fac)
    nt.links.new(ramp.outputs["Color"], m1_b)

    _, m2_fac, m2_a, _, m2_out = _mix_rgba(
        nt,
        b=_scale_color(base, 0.45),
    )
    nt.links.new(fine_mask, m2_fac)
    nt.links.new(m1_out, m2_a)
    nt.links.new(m2_out, bsdf.inputs["Base Color"])

    # Subtle floor polish variation
    polish = nt.nodes.new("ShaderNodeTexNoise")
    polish.inputs["Scale"].default_value = 2.2
    polish.inputs["Detail"].default_value = 4.0
    nt.links.new(obj_vec, polish.inputs["Vector"])

    rough_out = _map_range(
        nt,
        polish.outputs["Fac"],
        0.2,
        0.8,
        max(0.05, rough - 0.05),
        min(0.65, rough + 0.07),
    )
    nt.links.new(rough_out, bsdf.inputs["Roughness"])
    bsdf.inputs["Coat Weight"].default_value = 0.28
    bsdf.inputs["Coat Roughness"].default_value = 0.08

    _add_bump(nt, polish.outputs["Fac"], bsdf, strength=0.035, distance=0.004)
    return mat


def mat_gloss_tile(
    name: str,
    color: tuple[float, ...] = (0.78, 0.81, 0.84),
    scale: float = 1.5,
    rough: float = 0.14,
) -> bpy.types.Material:
    """Glossy reflective school hallway tile with subtle aligned grid grout + bump."""
    cached = _get_cached(name)
    if cached is not None:
        return cached

    mat, nt, bsdf, tex_coord = _new_mat(name)
    obj_vec = tex_coord.outputs["Object"]
    box_vec = _box_2d_coords(nt, obj_vec)

    grid = nt.nodes.new("ShaderNodeTexBrick")
    grid.offset = 0.0
    grid.inputs["Color1"].default_value = _rgba(color)
    grid.inputs["Color2"].default_value = _scale_color(color, 0.93)
    grid.inputs["Mortar"].default_value = _scale_color(color, 0.56)
    grid.inputs["Scale"].default_value = scale
    grid.inputs["Mortar Size"].default_value = 0.012
    grid.inputs["Mortar Smooth"].default_value = 0.10
    grid.inputs["Brick Width"].default_value = 0.50
    grid.inputs["Row Height"].default_value = 0.50
    nt.links.new(box_vec, grid.inputs["Vector"])

    scuff = nt.nodes.new("ShaderNodeTexNoise")
    scuff.inputs["Scale"].default_value = scale * 2.4
    scuff.inputs["Detail"].default_value = 5.0
    nt.links.new(obj_vec, scuff.inputs["Vector"])

    _, col_fac, col_a, _, col_out = _mix_rgba(
        nt,
        b=_scale_color(color, 0.88),
    )
    scuff_amt = _map_range(nt, scuff.outputs["Fac"], 0.3, 0.75, 0.0, 0.12)
    nt.links.new(scuff_amt, col_fac)
    nt.links.new(grid.outputs["Color"], col_a)
    nt.links.new(col_out, bsdf.inputs["Base Color"])

    # Glossy tile face, matte grout lines
    tile_rough = _map_range(
        nt,
        scuff.outputs["Fac"],
        0.2,
        0.8,
        max(0.04, rough - 0.04),
        min(0.45, rough + 0.06),
    )
    grout_mix = nt.nodes.new("ShaderNodeMix")
    grout_mix.data_type = "FLOAT"
    nt.links.new(grid.outputs["Fac"], grout_mix.inputs[0])
    nt.links.new(tile_rough, grout_mix.inputs[2])
    grout_mix.inputs[3].default_value = 0.74
    nt.links.new(grout_mix.outputs[0], bsdf.inputs["Roughness"])

    bsdf.inputs["Coat Weight"].default_value = 0.35
    bsdf.inputs["Coat Roughness"].default_value = 0.06

    inv_grout = _math(nt, "SUBTRACT", 1.0, grid.outputs["Fac"])
    _add_bump(nt, inv_grout, bsdf, strength=0.18, distance=0.01)
    return mat


def mat_grass_rich(
    name: str,
    c1: tuple[float, ...] = (0.11, 0.42, 0.07),
    c2: tuple[float, ...] = (0.24, 0.58, 0.10),
    scale: float = 3.5,
    rough: float = 0.82,
) -> bpy.types.Material:
    """Rich saturated multi-tone grass with macro patches and fine blade micro-bump."""
    cached = _get_cached(name)
    if cached is not None:
        return cached

    mat, nt, bsdf, tex_coord = _new_mat(name)
    obj_vec = tex_coord.outputs["Object"]

    macro = nt.nodes.new("ShaderNodeTexNoise")
    macro.inputs["Scale"].default_value = scale * 0.45
    macro.inputs["Detail"].default_value = 6.0
    macro.inputs["Roughness"].default_value = 0.65
    nt.links.new(obj_vec, macro.inputs["Vector"])

    blades = nt.nodes.new("ShaderNodeTexNoise")
    blades.inputs["Scale"].default_value = scale * 8.0
    blades.inputs["Detail"].default_value = 10.0
    blades.inputs["Roughness"].default_value = 0.78
    nt.links.new(obj_vec, blades.inputs["Vector"])

    _, m1_fac, _, _, m1_out = _mix_rgba(nt, a=c1, b=c2)
    patch_fac = _map_range(nt, macro.outputs["Fac"], 0.25, 0.75, 0.0, 1.0)
    nt.links.new(patch_fac, m1_fac)

    # Sunlit blade highlights mixed with fine blade noise
    _, m2_fac, m2_a, _, m2_out = _mix_rgba(
        nt,
        b=_scale_color(c2, 1.18),
    )
    blade_amt = _map_range(nt, blades.outputs["Fac"], 0.35, 0.80, 0.0, 0.38)
    nt.links.new(blade_amt, m2_fac)
    nt.links.new(m1_out, m2_a)
    nt.links.new(m2_out, bsdf.inputs["Base Color"])

    rough_out = _map_range(
        nt,
        blades.outputs["Fac"],
        0.2,
        0.8,
        max(0.45, rough - 0.08),
        min(0.98, rough + 0.10),
    )
    nt.links.new(rough_out, bsdf.inputs["Roughness"])

    _add_bump(nt, blades.outputs["Fac"], bsdf, strength=0.30, distance=0.02)
    return mat


def mat_asphalt(
    name: str,
    color: tuple[float, ...] = (0.13, 0.14, 0.16),
    scale: float = 12.0,
    rough: float = 0.86,
) -> bpy.types.Material:
    """Pebbled dark road asphalt with fine aggregate noise and bump."""
    cached = _get_cached(name)
    if cached is not None:
        return cached

    mat, nt, bsdf, tex_coord = _new_mat(name)
    obj_vec = tex_coord.outputs["Object"]

    agg = nt.nodes.new("ShaderNodeTexNoise")
    agg.inputs["Scale"].default_value = scale * 2.2
    agg.inputs["Detail"].default_value = 10.0
    agg.inputs["Roughness"].default_value = 0.78
    nt.links.new(obj_vec, agg.inputs["Vector"])

    pebble = nt.nodes.new("ShaderNodeTexVoronoi")
    pebble.feature = "F1"
    pebble.inputs["Scale"].default_value = scale * 3.0
    nt.links.new(obj_vec, pebble.inputs["Vector"])

    wear = nt.nodes.new("ShaderNodeTexNoise")
    wear.inputs["Scale"].default_value = max(0.3, scale * 0.07)
    wear.inputs["Detail"].default_value = 4.0
    nt.links.new(obj_vec, wear.inputs["Vector"])

    _, w_fac, _, _, w_col = _mix_rgba(
        nt,
        a=_scale_color(color, 0.76),
        b=_scale_color(color, 1.32),
    )
    nt.links.new(wear.outputs["Fac"], w_fac)

    # Mineral aggregate speckles
    _, p_fac, p_a, _, p_col = _mix_rgba(
        nt,
        b=_scale_color(color, 1.85),
    )
    pebble_amt = _map_range(nt, pebble.outputs["Distance"], 0.12, 0.30, 0.28, 0.0)
    nt.links.new(pebble_amt, p_fac)
    nt.links.new(w_col, p_a)
    nt.links.new(p_col, bsdf.inputs["Base Color"])

    rough_out = _map_range(
        nt,
        agg.outputs["Fac"],
        0.2,
        0.8,
        max(0.55, rough - 0.10),
        min(0.98, rough + 0.08),
    )
    nt.links.new(rough_out, bsdf.inputs["Roughness"])

    pebble_h = _math(nt, "MULTIPLY", pebble.outputs["Distance"], 0.55)
    height = _math(nt, "ADD", agg.outputs["Fac"], pebble_h)
    _add_bump(nt, height, bsdf, strength=0.38, distance=0.015)
    return mat


def mat_shingles(
    name: str,
    color: tuple[float, ...] = (0.20, 0.22, 0.27),
    scale: float = 3.0,
    rough: float = 0.76,
) -> bpy.types.Material:
    """Pitched roof shingles using staggered Brick pattern, granular noise, and bump."""
    cached = _get_cached(name)
    if cached is not None:
        return cached

    mat, nt, bsdf, tex_coord = _new_mat(name)
    obj_vec = tex_coord.outputs["Object"]
    box_vec = _box_2d_coords(nt, obj_vec)

    shingle = nt.nodes.new("ShaderNodeTexBrick")
    shingle.offset = 0.5
    shingle.offset_frequency = 2
    shingle.inputs["Color1"].default_value = _rgba(color)
    shingle.inputs["Color2"].default_value = _scale_color(color, 0.76)
    shingle.inputs["Mortar"].default_value = _scale_color(color, 0.35)
    shingle.inputs["Scale"].default_value = scale
    shingle.inputs["Mortar Size"].default_value = 0.018
    shingle.inputs["Mortar Smooth"].default_value = 0.12
    shingle.inputs["Bias"].default_value = -0.10
    shingle.inputs["Brick Width"].default_value = 0.42
    shingle.inputs["Row Height"].default_value = 0.22
    nt.links.new(box_vec, shingle.inputs["Vector"])

    granule = nt.nodes.new("ShaderNodeTexNoise")
    granule.inputs["Scale"].default_value = scale * 6.5
    granule.inputs["Detail"].default_value = 8.0
    granule.inputs["Roughness"].default_value = 0.75
    nt.links.new(obj_vec, granule.inputs["Vector"])

    _, g_fac, g_a, _, g_out = _mix_rgba(
        nt,
        b=_scale_color(color, 1.25),
    )
    g_amt = _map_range(nt, granule.outputs["Fac"], 0.3, 0.78, 0.0, 0.22)
    nt.links.new(g_amt, g_fac)
    nt.links.new(shingle.outputs["Color"], g_a)
    nt.links.new(g_out, bsdf.inputs["Base Color"])

    rough_out = _map_range(
        nt,
        granule.outputs["Fac"],
        0.2,
        0.8,
        max(0.40, rough - 0.06),
        min(0.96, rough + 0.10),
    )
    nt.links.new(rough_out, bsdf.inputs["Roughness"])

    inv_seam = _math(nt, "SUBTRACT", 1.0, shingle.outputs["Fac"])
    gran_h = _math(nt, "MULTIPLY", granule.outputs["Fac"], 0.20)
    height = _math(nt, "ADD", inv_seam, gran_h)
    _add_bump(nt, height, bsdf, strength=0.36, distance=0.025)
    return mat


def mat_window_glass(name: str, warm_glow: bool = False) -> bpy.types.Material:
    """Reflective dark-blue day glass OR warm golden interior window glow."""
    cached = _get_cached(name)
    if cached is not None:
        return cached

    mat, nt, bsdf, tex_coord = _new_mat(name)
    obj_vec = tex_coord.outputs["Object"]

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.4
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.55
    nt.links.new(obj_vec, noise.inputs["Vector"])

    if warm_glow:
        _, base_fac, _, _, base_col = _mix_rgba(
            nt,
            a=(0.86, 0.66, 0.34, 1.0),
            b=(1.00, 0.82, 0.46, 1.0),
        )
        nt.links.new(noise.outputs["Fac"], base_fac)
        nt.links.new(base_col, bsdf.inputs["Base Color"])

        _, emit_fac, _, _, emit_col = _mix_rgba(
            nt,
            a=(0.90, 0.68, 0.32, 1.0),
            b=(1.00, 0.78, 0.40, 1.0),
        )
        nt.links.new(noise.outputs["Fac"], emit_fac)
        nt.links.new(emit_col, bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 2.0

        bsdf.inputs["Roughness"].default_value = 0.08
        bsdf.inputs["Coat Weight"].default_value = 0.60
        bsdf.inputs["Coat Roughness"].default_value = 0.04
    else:
        _, base_fac, _, _, base_col = _mix_rgba(
            nt,
            a=(0.04, 0.09, 0.18, 1.0),
            b=(0.10, 0.20, 0.34, 1.0),
        )
        nt.links.new(noise.outputs["Fac"], base_fac)
        nt.links.new(base_col, bsdf.inputs["Base Color"])

        rough_out = _map_range(nt, noise.outputs["Fac"], 0.2, 0.8, 0.04, 0.09)
        nt.links.new(rough_out, bsdf.inputs["Roughness"])
        bsdf.inputs["Metallic"].default_value = 0.15
        bsdf.inputs["Specular IOR Level"].default_value = 0.90
        bsdf.inputs["Coat Weight"].default_value = 0.85
        bsdf.inputs["Coat Roughness"].default_value = 0.03

    _add_bump(nt, noise.outputs["Fac"], bsdf, strength=0.015, distance=0.005)
    return mat
