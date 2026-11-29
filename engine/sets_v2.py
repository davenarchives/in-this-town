"""Next-gen Roblox environments (v2) for Blender 5.3.

Builds two rich, grounded, zero-floating environments modeled on our ref-1..5 audits:
1. build_town_street_v2(col)               — Golden town street around origin (Z = 0)
2. build_school_hallway_v2(col, offset)    — Sunlit glossy-terrazzo school hallway (default X = 60)
"""
import math
import bpy
import bmesh
from mathutils import Vector

try:
    from . import materials_v2 as M
except ImportError:
    import materials_v2 as M


# ---------------------------------------------------------------------------
# Material helpers (use materials_v2 first, with safe signature adaptation)
# ---------------------------------------------------------------------------

def _solid_fallback(name, color=(0.8, 0.8, 0.8), rough=0.5, metallic=0.0,
                    emit_color=None, emit_strength=0.0, coat=0.0):
    existing = bpy.data.materials.get(name)
    if existing is not None:
        return existing
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        rgba = (color[0], color[1], color[2], 1.0) if len(color) == 3 else tuple(color)
        bsdf.inputs['Base Color'].default_value = rgba
        bsdf.inputs['Roughness'].default_value = rough
        if 'Metallic' in bsdf.inputs:
            bsdf.inputs['Metallic'].default_value = metallic
        if coat > 0.0 and 'Coat Weight' in bsdf.inputs:
            bsdf.inputs['Coat Weight'].default_value = coat
        if emit_strength > 0.0 and 'Emission Color' in bsdf.inputs:
            ec = emit_color or color
            ergba = (ec[0], ec[1], ec[2], 1.0) if len(ec) == 3 else tuple(ec)
            bsdf.inputs['Emission Color'].default_value = ergba
            bsdf.inputs['Emission Strength'].default_value = emit_strength
    return m


def _m(fn_name, fallback_color, *args, rough=0.6, metallic=0.0, **kwargs):
    """Call M.<fn_name> if present, adapting gracefully to signature differences."""
    fn = getattr(M, fn_name, None)
    if fn is not None:
        for attempt in (
            lambda: fn(*args, **kwargs),
            lambda: fn(*args),
            lambda: fn(args[0]) if args else fn(),
            lambda: fn(),
        ):
            try:
                res = attempt()
                if res is not None:
                    return res
            except TypeError:
                continue
    mat_name = args[0] if args and isinstance(args[0], str) else f'v2_{fn_name}'
    return _solid_fallback(mat_name, fallback_color, rough=rough, metallic=metallic)


def _ensure_gloss(mat, rough=0.18, coat=0.35):
    """Ensure terrazzo / hallway floor has a crisp reflective sheen for overhead lights."""
    if mat is None or not getattr(mat, 'use_nodes', False):
        return mat
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        if not bsdf.inputs['Roughness'].is_linked:
            bsdf.inputs['Roughness'].default_value = rough
        if 'Coat Weight' in bsdf.inputs:
            bsdf.inputs['Coat Weight'].default_value = coat
        if 'Coat Roughness' in bsdf.inputs:
            bsdf.inputs['Coat Roughness'].default_value = 0.08
    return mat


# ---------------------------------------------------------------------------
# Fast shared unit primitives (pure bmesh, zero heavy subdivisions)
# ---------------------------------------------------------------------------

def _get_unit_cube():
    name = '_v2_unit_cube'
    me = bpy.data.meshes.get(name)
    if me is None:
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me)
        bm.free()
    return me


def _get_unit_cyl(segs=12):
    name = f'_v2_unit_cyl_{segs}'
    me = bpy.data.meshes.get(name)
    if me is None:
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=segs,
            radius1=0.5, radius2=0.5, depth=1.0,
        )
        bm.to_mesh(me)
        bm.free()
    return me


def _get_unit_cone(segs=10):
    name = f'_v2_unit_cone_{segs}'
    me = bpy.data.meshes.get(name)
    if me is None:
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm, cap_ends=True, cap_tris=False, segments=segs,
            radius1=0.5, radius2=0.02, depth=1.0,
        )
        bm.to_mesh(me)
        bm.free()
    return me


def _get_unit_sph(segs=12, rings=8):
    name = f'_v2_unit_sph_{segs}_{rings}'
    me = bpy.data.meshes.get(name)
    if me is None:
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=0.5)
        for p in bm.faces:
            p.smooth = True
        bm.to_mesh(me)
        bm.free()
    return me


def _get_pennant_mesh():
    """Triangular bunting flag: top edge at Z=0, width 1 along X, tip down at Z=-1."""
    name = '_v2_unit_pennant'
    me = bpy.data.meshes.get(name)
    if me is None:
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        t = 0.015
        v0 = bm.verts.new((-0.5, -t, 0.0))
        v1 = bm.verts.new(( 0.5, -t, 0.0))
        v2 = bm.verts.new(( 0.0, -t, -1.0))
        v3 = bm.verts.new((-0.5,  t, 0.0))
        v4 = bm.verts.new(( 0.5,  t, 0.0))
        v5 = bm.verts.new(( 0.0,  t, -1.0))
        bm.faces.new((v0, v1, v2))
        bm.faces.new((v5, v4, v3))
        bm.faces.new((v0, v3, v4, v1))
        bm.faces.new((v1, v4, v5, v2))
        bm.faces.new((v2, v5, v3, v0))
        bm.to_mesh(me)
        bm.free()
    return me


def _link(col, obj):
    (col or bpy.context.scene.collection).objects.link(obj)
    return obj


def _assign_mat(obj, mat):
    if mat is None:
        return
    # Use object-level material slot so shared unit meshes can have per-object materials!
    if len(obj.data.materials) == 0:
        obj.data.materials.append(mat)
    if len(obj.material_slots) == 0:
        obj.data.materials.append(mat)
    obj.material_slots[0].link = 'OBJECT'
    obj.material_slots[0].material = mat


def _prim(col, name, mesh, loc, scale, mat, rot=(0.0, 0.0, 0.0)):
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc
    obj.scale = scale
    obj.rotation_euler = rot
    _assign_mat(obj, mat)
    return _link(col, obj)


def _box(col, name, loc, size, mat, rot=(0.0, 0.0, 0.0)):
    return _prim(col, name, _get_unit_cube(), loc, size, mat, rot)


def _box_z0(col, name, cx, cy, z_bottom, sx, sy, sz, mat, rot=(0.0, 0.0, 0.0)):
    """Place a box whose bottom sits strictly at z_bottom."""
    return _box(col, name, (cx, cy, z_bottom + sz * 0.5), (sx, sy, sz), mat, rot)


def _cyl_z0(col, name, cx, cy, z_bottom, diam_x, diam_y, height, mat, segs=12, rot=(0.0, 0.0, 0.0)):
    return _prim(col, name, _get_unit_cyl(segs), (cx, cy, z_bottom + height * 0.5),
                 (diam_x, diam_y, height), mat, rot)


def _cone_z0(col, name, cx, cy, z_bottom, diam, height, mat, segs=10):
    return _prim(col, name, _get_unit_cone(segs), (cx, cy, z_bottom + height * 0.5),
                 (diam, diam, height), mat)


def _sph(col, name, loc, scale, mat, segs=12, rings=8):
    return _prim(col, name, _get_unit_sph(segs, rings), loc, scale, mat)


def _text3d(col, name, body, loc, size, mat, rot_deg=(90.0, 0.0, 0.0), extrude=0.025):
    cu = bpy.data.curves.new(name + '_cu', type='FONT')
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.materials.append(mat)
    obj = bpy.data.objects.new(name, cu)
    obj.location = loc
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    return _link(col, obj)


def _rod_between(col, name, p1, p2, radius, mat, segs=8):
    """Connect two 3D points with a clean cylinder segment (zero floating cables/supports)."""
    v1, v2 = Vector(p1), Vector(p2)
    diff = v2 - v1
    length = diff.length
    if length < 1e-4:
        return None
    mid = (v1 + v2) * 0.5
    quat = diff.normalized().to_track_quat('Z', 'Y')
    obj = bpy.data.objects.new(name, _get_unit_cyl(segs))
    obj.location = mid
    obj.scale = (radius * 2.0, radius * 2.0, length)
    obj.rotation_euler = quat.to_euler()
    _assign_mat(obj, mat)
    return _link(col, obj)


# ---------------------------------------------------------------------------
# Architectural builders (Town Street v2)
# ---------------------------------------------------------------------------

def _build_mullioned_window(col, prefix, cx, y_face, cz, w, h, mats,
                            shutters_mat=None, awning_mats=None, warm_glow=True):
    """Recessed multi-pane mullioned window facing -Y with frame, crossbars, sill, optional shutters/awning."""
    # Recessed dark cavity + glowing interior glass
    glass_mat = mats['win_warm'] if warm_glow else mats['win_cool']
    _box(col, f'{prefix}_glass', (cx, y_face + 0.04, cz), (w - 0.12, 0.06, h - 0.12), glass_mat)

    # Crisp white outer frame (protruding in front of wall face)
    ft = 0.085
    fd = 0.14
    _box(col, f'{prefix}_fr_t', (cx, y_face - 0.03, cz + h * 0.5 - ft * 0.5), (w + 0.06, fd, ft), mats['trim'])
    _box(col, f'{prefix}_fr_b', (cx, y_face - 0.03, cz - h * 0.5 + ft * 0.5), (w + 0.06, fd, ft), mats['trim'])
    _box(col, f'{prefix}_fr_l', (cx - w * 0.5 + ft * 0.5, y_face - 0.03, cz), (ft, fd, h), mats['trim'])
    _box(col, f'{prefix}_fr_r', (cx + w * 0.5 - ft * 0.5, y_face - 0.03, cz), (ft, fd, h), mats['trim'])

    # Horizontal + vertical crossbars (mullions)
    mt = 0.048
    _box(col, f'{prefix}_mh', (cx, y_face - 0.015, cz), (w - 0.10, 0.07, mt), mats['trim'])
    if w >= 2.1:
        for ox in (-w * 0.18, w * 0.18):
            _box(col, f'{prefix}_mv_{ox:+.1f}', (cx + ox, y_face - 0.015, cz), (mt, 0.07, h - 0.10), mats['trim'])
    else:
        _box(col, f'{prefix}_mv', (cx, y_face - 0.015, cz), (mt, 0.07, h - 0.10), mats['trim'])

    # Protruding window sill
    _box(col, f'{prefix}_sill', (cx, y_face - 0.09, cz - h * 0.5 - 0.04), (w + 0.22, 0.24, 0.09), mats['stone'])

    # Optional side shutters
    if shutters_mat is not None:
        sw = min(0.46, w * 0.34)
        for side, tag in ((-1, 'l'), (1, 'r')):
            sx = cx + side * (w * 0.5 + sw * 0.5 + 0.05)
            _box(col, f'{prefix}_sh_{tag}', (sx, y_face - 0.045, cz), (sw, 0.06, h + 0.02), shutters_mat)
            # Subtle shutter crossbar accent
            _box(col, f'{prefix}_shb_{tag}', (sx, y_face - 0.068, cz), (sw * 0.82, 0.03, 0.06), mats['dark_iron'])

    # Optional sloped red/white striped awning anchored to wall
    if awning_mats is not None:
        aw_w = w + 0.36
        aw_d = 0.85
        aw_z = cz + h * 0.5 + 0.22
        n_stripes = 7
        sw = aw_w / n_stripes
        slope_rad = math.radians(24.0)
        for i in range(n_stripes):
            sx = cx - aw_w * 0.5 + (i + 0.5) * sw
            sm = awning_mats[i % len(awning_mats)]
            _box(col, f'{prefix}_aw_{i}',
                 (sx, y_face - aw_d * 0.45, aw_z - 0.12),
                 (sw + 0.004, aw_d, 0.07), sm, rot=(slope_rad, 0.0, 0.0))
            # Front valance flap
            _box(col, f'{prefix}_val_{i}',
                 (sx, y_face - aw_d * 0.86, aw_z - 0.38),
                 (sw + 0.004, 0.05, 0.22), sm)
        # Side support rods anchored into wall
        for side, tag in ((-1, 'l'), (1, 'r')):
            rx = cx + side * (aw_w * 0.46)
            _rod_between(col, f'{prefix}_awrod_{tag}',
                         (rx, y_face, aw_z - 0.62),
                         (rx, y_face - aw_d * 0.84, aw_z - 0.30),
                         0.022, mats['dark_iron'])


def _build_front_door(col, prefix, cx, y_face, w, h, mats,
                      step_z=0.32, awning_mats=None, canopy_mat=None):
    """Recessed wooden front door with brass knob, transom glass, grounded stone steps from Z=0."""
    # Grounded stone stoop / steps from Z = 0.0 up to step_z
    _box_z0(col, f'{prefix}_stoop', cx, y_face - 0.45, 0.0, w + 0.65, 0.95, step_z, mats['stone'])
    _box_z0(col, f'{prefix}_step1', cx, y_face - 1.05, 0.0, w + 0.45, 0.42, step_z * 0.52, mats['stone'])

    door_z0 = step_z
    # Outer white casing
    ft = 0.10
    _box_z0(col, f'{prefix}_fr_l', cx - w * 0.5 - ft * 0.4, y_face - 0.03, door_z0, ft, 0.16, h + ft, mats['trim'])
    _box_z0(col, f'{prefix}_fr_r', cx + w * 0.5 + ft * 0.4, y_face - 0.03, door_z0, ft, 0.16, h + ft, mats['trim'])
    _box_z0(col, f'{prefix}_fr_t', cx, y_face - 0.03, door_z0 + h, w + ft * 2.0, 0.18, ft + 0.04, mats['trim'])

    # Recessed wooden door slab
    _box_z0(col, f'{prefix}_slab', cx, y_face + 0.04, door_z0, w, 0.10, h, mats['wood_door'])
    # Upper door glass pane + crossbar
    gz = door_z0 + h * 0.68
    _box(col, f'{prefix}_glass', (cx, y_face + 0.01, gz), (w * 0.62, 0.06, h * 0.32), mats['win_warm'])
    _box(col, f'{prefix}_gm_h', (cx, y_face - 0.015, gz), (w * 0.64, 0.04, 0.035), mats['trim'])
    _box(col, f'{prefix}_gm_v', (cx, y_face - 0.015, gz), (0.035, 0.04, h * 0.34), mats['trim'])

    # Brass doorknob
    _sph(col, f'{prefix}_knob', (cx + w * 0.36, y_face - 0.05, door_z0 + h * 0.44),
         (0.11, 0.11, 0.11), mats['brass'], segs=10, rings=6)

    # Optional small canopy or striped awning above door
    if awning_mats is not None:
        aw_w = w + 0.55
        aw_d = 0.78
        aw_z = door_z0 + h + 0.34
        n_s = 5
        sw = aw_w / n_s
        for i in range(n_s):
            sx = cx - aw_w * 0.5 + (i + 0.5) * sw
            sm = awning_mats[i % len(awning_mats)]
            _box(col, f'{prefix}_daw_{i}',
                 (sx, y_face - aw_d * 0.45, aw_z - 0.10),
                 (sw + 0.004, aw_d, 0.065), sm, rot=(math.radians(22.0), 0.0, 0.0))
            _box(col, f'{prefix}_dval_{i}',
                 (sx, y_face - aw_d * 0.84, aw_z - 0.33),
                 (sw + 0.004, 0.05, 0.20), sm)
    elif canopy_mat is not None:
        cz = door_z0 + h + 0.22
        _box(col, f'{prefix}_canopy', (cx, y_face - 0.52, cz), (w + 0.75, 1.15, 0.12),
             canopy_mat, rot=(math.radians(14.0), 0.0, 0.0))
        for side, tag in ((-1, 'l'), (1, 'r')):
            _rod_between(col, f'{prefix}_cbr_{tag}',
                         (cx + side * (w * 0.5 + 0.24), y_face, cz - 0.52),
                         (cx + side * (w * 0.5 + 0.24), y_face - 0.92, cz - 0.14),
                         0.035, mats['wood_dark'])


def _build_pitched_roof(col, prefix, cx, cy, z_eave, w, d, ridge_h,
                        roof_mat, wall_mat, trim_mat, brick_mat, stone_mat,
                        chimney=True, chimney_side=1):
    """Pitched overhanging gable roof (ridge along X) with solid gable triangles, fascia trim & chimney."""
    # 1. Solid triangular gable end walls (bmesh prism along X) so zero gaps exist under roof
    me = bpy.data.meshes.new(f'{prefix}_gable_m')
    bm = bmesh.new()
    hw, hd = w * 0.5, d * 0.5
    v_fl = bm.verts.new((-hw, -hd, 0.0))
    v_fr = bm.verts.new(( hw, -hd, 0.0))
    v_bl = bm.verts.new((-hw,  hd, 0.0))
    v_br = bm.verts.new(( hw,  hd, 0.0))
    v_tl = bm.verts.new((-hw, 0.0, ridge_h))
    v_tr = bm.verts.new(( hw, 0.0, ridge_h))
    bm.faces.new((v_fl, v_bl, v_tl))
    bm.faces.new((v_fr, v_tr, v_br))
    bm.faces.new((v_fl, v_fr, v_tr, v_tl))
    bm.faces.new((v_bl, v_tl, v_tr, v_br))
    bm.faces.new((v_fl, v_bl, v_br, v_fr))
    bm.to_mesh(me)
    bm.free()
    me.materials.append(wall_mat)
    gable_obj = bpy.data.objects.new(f'{prefix}_gable', me)
    gable_obj.location = (cx, cy, z_eave)
    _link(col, gable_obj)

    # 2. Two thick overhanging sloped roof planes (front -Y slope and back +Y slope)
    oh_x = 0.55
    oh_y = 0.52
    half_span = hd + oh_y
    slope_len = math.hypot(half_span, ridge_h + (oh_y * ridge_h / hd))
    slope_ang = math.atan2(ridge_h, hd)
    roof_thick = 0.20

    # Front slope (-Y)
    mid_y = (half_span * 0.5)
    mid_z = z_eave + ridge_h - (mid_y * ridge_h / hd) + 0.08
    _box(col, f'{prefix}_slope_f',
         (cx, cy - mid_y, mid_z),
         (w + oh_x * 2.0, slope_len, roof_thick),
         roof_mat, rot=(slope_ang, 0.0, 0.0))
    # Back slope (+Y)
    _box(col, f'{prefix}_slope_b',
         (cx, cy + mid_y, mid_z),
         (w + oh_x * 2.0, slope_len, roof_thick),
         roof_mat, rot=(-slope_ang, 0.0, 0.0))

    # 3. Ridge beam + front/back fascia trim boards
    _box(col, f'{prefix}_ridge', (cx, cy, z_eave + ridge_h + 0.14),
         (w + oh_x * 2.04, 0.24, 0.22), trim_mat)
    eave_drop = oh_y * (ridge_h / hd)
    _box(col, f'{prefix}_fascia_f', (cx, cy - hd - oh_y, z_eave - eave_drop + 0.06),
         (w + oh_x * 2.04, 0.10, 0.24), trim_mat)
    _box(col, f'{prefix}_fascia_b', (cx, cy + hd + oh_y, z_eave - eave_drop + 0.06),
         (w + oh_x * 2.04, 0.10, 0.24), trim_mat)

    # 4. Brick chimney anchored solidly through roof slope
    if chimney:
        ch_x = cx + chimney_side * (w * 0.30)
        ch_y = cy + hd * 0.22
        ch_z0 = z_eave + 0.2
        ch_h = ridge_h + 1.15
        _box_z0(col, f'{prefix}_chimney', ch_x, ch_y, ch_z0, 0.88, 0.88, ch_h, brick_mat)
        _box_z0(col, f'{prefix}_chim_cap', ch_x, ch_y, ch_z0 + ch_h, 1.06, 1.06, 0.14, stone_mat)
        _cyl_z0(col, f'{prefix}_chim_pot', ch_x, ch_y, ch_z0 + ch_h + 0.12, 0.36, 0.36, 0.30, mats_terracotta_pot(brick_mat), segs=10)


def mats_terracotta_pot(fallback):
    return _solid_fallback('v2_chimney_pot', (0.48, 0.22, 0.14), rough=0.72) or fallback


def _build_bunting_span(col, prefix, p1, p2, sag, n_flags, flag_mats, cable_mat):
    """Overhead colorful pennant bunting strung cleanly between two exact anchor points."""
    v1, v2 = Vector(p1), Vector(p2)
    pts = []
    for i in range(n_flags + 1):
        t = i / n_flags
        p = v1.lerp(v2, t)
        p.z -= sag * 4.0 * t * (1.0 - t)
        pts.append(p)

    # Continuous cable segments
    for i in range(n_flags):
        _rod_between(col, f'{prefix}_cab_{i}', pts[i], pts[i + 1], 0.018, cable_mat, segs=6)

    # Hanging triangular pennants attached directly to cable midpoint
    span_vec = v2 - v1
    yaw = math.atan2(span_vec.y, span_vec.x)
    p_mesh = _get_pennant_mesh()
    for i in range(n_flags):
        mid = (pts[i] + pts[i + 1]) * 0.5
        seg_len = (pts[i + 1] - pts[i]).length
        fw = min(0.46, seg_len * 0.78)
        fh = 0.56
        _prim(col, f'{prefix}_flag_{i}', p_mesh,
              (mid.x, mid.y, mid.z - 0.01),
              (fw, 1.0, fh),
              flag_mats[i % len(flag_mats)],
              rot=(0.0, 0.0, yaw))


def _build_streetlamp(col, prefix, x, y, pole_h, arm_dir_y, mats, add_light=True):
    """Grounded curved black streetlamp at Z=0 with warm glowing lantern globe."""
    iron = mats['dark_iron']
    # Grounded cast-iron plinth & base (Z = 0.0)
    _cyl_z0(col, f'{prefix}_base', x, y, 0.0, 0.44, 0.44, 0.36, iron, segs=8)
    _cyl_z0(col, f'{prefix}_collar', x, y, 0.34, 0.28, 0.28, 0.38, iron, segs=10)
    _cyl_z0(col, f'{prefix}_pole', x, y, 0.70, 0.14, 0.14, pole_h - 0.70, iron, segs=10)
    _sph(col, f'{prefix}_finial', (x, y, pole_h + 0.06), (0.20, 0.20, 0.24), iron, segs=10, rings=6)

    # Curved gooseneck arm extending toward street
    ay = 1.0 if arm_dir_y >= 0 else -1.0
    p0 = (x, y, pole_h - 0.25)
    p1 = (x, y + ay * 0.35, pole_h + 0.12)
    p2 = (x, y + ay * 0.82, pole_h + 0.16)
    p3 = (x, y + ay * 1.05, pole_h - 0.08)
    _rod_between(col, f'{prefix}_arm1', p0, p1, 0.045, iron, segs=8)
    _rod_between(col, f'{prefix}_arm2', p1, p2, 0.042, iron, segs=8)
    _rod_between(col, f'{prefix}_arm3', p2, p3, 0.038, iron, segs=8)

    # Lantern cap + warm glowing globe
    lx, ly, lz = p3[0], p3[1], p3[2] - 0.18
    _cone_z0(col, f'{prefix}_cap', lx, ly, lz + 0.14, 0.44, 0.18, iron, segs=8)
    _sph(col, f'{prefix}_globe', (lx, ly, lz), (0.34, 0.34, 0.38), mats['lamp_glow'], segs=12, rings=8)

    if add_light:
        ld = bpy.data.lights.new(f'{prefix}_pt_d', type='POINT')
        ld.energy = 65.0
        ld.color = (1.0, 0.78, 0.44)
        ld.shadow_soft_size = 0.25
        lo = bpy.data.objects.new(f'{prefix}_pt', ld)
        lo.location = (lx, ly, lz - 0.10)
        _link(col, lo)


def _build_tree(col, prefix, x, y, scale, canopy_mats, trunk_mat):
    """Layered lush green or golden-orange autumn tree grounded strictly at Z=0."""
    th = 2.55 * scale
    _cyl_z0(col, f'{prefix}_trunk', x, y, 0.0, 0.52 * scale, 0.52 * scale, th, trunk_mat, segs=10)
    # Root flare at Z = 0
    _cone_z0(col, f'{prefix}_root', x, y, 0.0, 0.78 * scale, 0.48 * scale, trunk_mat, segs=8)
    # Multi-cluster layered foliage
    clusters = (
        (0.0,  0.0,  th + 0.85 * scale, 2.25 * scale, 2.15 * scale, 1.85 * scale, 0),
        (-0.72 * scale, -0.32 * scale, th + 0.45 * scale, 1.55 * scale, 1.50 * scale, 1.35 * scale, 1),
        ( 0.76 * scale,  0.24 * scale, th + 0.55 * scale, 1.60 * scale, 1.55 * scale, 1.40 * scale, 2),
        ( 0.12 * scale, -0.58 * scale, th + 1.35 * scale, 1.50 * scale, 1.45 * scale, 1.30 * scale, 1),
        (-0.22 * scale,  0.55 * scale, th + 1.55 * scale, 1.35 * scale, 1.35 * scale, 1.20 * scale, 0),
    )
    for i, (ox, oy, oz, sx, sy, sz, mi) in enumerate(clusters):
        _sph(col, f'{prefix}_leaf_{i}', (x + ox, y + oy, oz), (sx, sy, sz),
             canopy_mats[mi % len(canopy_mats)], segs=12, rings=8)


def _build_pine(col, prefix, x, y, z0, scale, pine_mat, trunk_mat):
    """Layered conical pine silhouette for horizon framing, grounded into z0."""
    _cyl_z0(col, f'{prefix}_tr', x, y, z0, 0.55 * scale, 0.55 * scale, 1.6 * scale, trunk_mat, segs=8)
    tiers = (
        (1.1 * scale, 3.0 * scale, 2.7 * scale),
        (2.5 * scale, 2.4 * scale, 2.5 * scale),
        (3.8 * scale, 1.7 * scale, 2.2 * scale),
    )
    for i, (tz, d, h) in enumerate(tiers):
        _cone_z0(col, f'{prefix}_t{i}', x, y, z0 + tz, d, h, pine_mat, segs=9)


def _build_bench(col, prefix, x, y, yaw_deg, mats):
    """Grounded wooden park bench at Z=0."""
    # Place bench facing -Y (or rotated)
    rot = (0.0, 0.0, math.radians(yaw_deg))
    # Legs grounded at Z=0
    for sx in (-0.72, 0.72):
        _box_z0(col, f'{prefix}_legf_{sx:+.1f}', x + sx, y - 0.18, 0.0, 0.09, 0.09, 0.50, mats['dark_iron'])
        _box_z0(col, f'{prefix}_legb_{sx:+.1f}', x + sx, y + 0.22, 0.0, 0.09, 0.09, 0.96, mats['dark_iron'])
    # Seat slats
    _box_z0(col, f'{prefix}_seat1', x, y - 0.06, 0.48, 1.78, 0.24, 0.06, mats['wood_bench'], rot=rot)
    _box_z0(col, f'{prefix}_seat2', x, y + 0.16, 0.48, 1.78, 0.20, 0.06, mats['wood_bench'], rot=rot)
    # Backrest slats
    _box_z0(col, f'{prefix}_back1', x, y + 0.26, 0.68, 1.78, 0.06, 0.14, mats['wood_bench'], rot=rot)
    _box_z0(col, f'{prefix}_back2', x, y + 0.26, 0.85, 1.78, 0.06, 0.14, mats['wood_bench'], rot=rot)


def _build_garden_wall_segment(col, prefix, x1, x2, y, mats, add_end_pillars=True):
    """Ref-5 style red-brick garden wall with stone coping, stone pillars & white picket fence (grounded Z=0)."""
    length = abs(x2 - x1)
    if length < 0.35:
        return
    cx = (x1 + x2) * 0.5
    # Low red-brick wall from Z=0..0.72 + stone cap Z=0.72..0.82
    _box_z0(col, f'{prefix}_wall', cx, y, 0.0, length, 0.34, 0.72, mats['brick_red'])
    _box_z0(col, f'{prefix}_cap', cx, y, 0.72, length + 0.06, 0.42, 0.10, mats['stone'])

    # White picket fence mounted cleanly on top of stone coping (Z=0.82..1.32)
    _box_z0(col, f'{prefix}_rail_b', cx, y, 0.92, length, 0.06, 0.06, mats['trim'])
    _box_z0(col, f'{prefix}_rail_t', cx, y, 1.18, length, 0.06, 0.06, mats['trim'])
    n_pickets = max(2, int(length / 0.22))
    step = length / n_pickets
    x_min = min(x1, x2)
    for i in range(n_pickets):
        px = x_min + (i + 0.5) * step
        _box_z0(col, f'{prefix}_pk_{i}', px, y, 0.82, 0.10, 0.04, 0.48, mats['trim'])

    # Grounded stone pillars at ends & every ~5.5m
    if add_end_pillars:
        n_spans = max(1, int(round(length / 5.5)))
        for i in range(n_spans + 1):
            px = x_min + (i / n_spans) * length
            _box_z0(col, f'{prefix}_pil_{i}', px, y, 0.0, 0.52, 0.52, 1.38, mats['stone'])
            _box_z0(col, f'{prefix}_pcap_{i}', px, y, 1.38, 0.62, 0.62, 0.12, mats['trim'])


def _build_bulletin_board(col, x, y, mats):
    """Grounded wooden Town Rules bulletin board at Z=0 with 4 pinned paper flyers (ref-3 style)."""
    prefix = 'TownBulletin'
    # Two sturdy wood posts grounded at Z=0.0 up to Z=2.30
    for side, tag in ((-1, 'l'), (1, 'r')):
        _box_z0(col, f'{prefix}_post_{tag}', x + side * 0.92, y, 0.0, 0.15, 0.15, 2.32, mats['wood_dark'])
        # Grounded base foot collar at Z=0
        _box_z0(col, f'{prefix}_foot_{tag}', x + side * 0.92, y, 0.0, 0.24, 0.24, 0.22, mats['stone'])

    # Outer wooden frame + recessed corkboard backing
    _box_z0(col, f'{prefix}_frame', x, y, 0.92, 1.86, 0.14, 1.24, mats['wood_door'])
    _box(col, f'{prefix}_cork', (x, y - 0.06, 1.54), (1.66, 0.06, 1.04), mats['cork'])

    # Pitched wooden rain hood roof on top (attached directly to posts)
    _box(col, f'{prefix}_roof_f', (x, y - 0.18, 2.34), (2.22, 0.52, 0.09),
         mats['shingles_dark'], rot=(math.radians(24.0), 0.0, 0.0))
    _box(col, f'{prefix}_roof_b', (x, y + 0.18, 2.34), (2.22, 0.52, 0.09),
         mats['shingles_dark'], rot=(math.radians(-24.0), 0.0, 0.0))
    _box(col, f'{prefix}_ridge', (x, y, 2.46), (2.24, 0.10, 0.10), mats['wood_dark'])

    # "TOWN RULES" header plaque
    _box(col, f'{prefix}_hdr', (x, y - 0.09, 2.18), (1.36, 0.07, 0.24), mats['wood_dark'])
    _text3d(col, f'{prefix}_hdr_txt', 'TOWN RULES', (x, y - 0.135, 2.18), 0.16, mats['gold_text'])

    # 4 pinned paper flyers with subtle tilts, red/gold pushpins & text ink lines
    flyers = (
        (-0.56, 1.74, 0.36, 0.42,  0.04, mats['paper_w'], mats['pin_red']),
        (-0.08, 1.76, 0.38, 0.40, -0.03, mats['paper_y'], mats['pin_gold']),
        ( 0.46, 1.72, 0.40, 0.44,  0.02, mats['paper_w'], mats['pin_red']),
        (-0.18, 1.26, 0.44, 0.38, -0.02, mats['paper_c'], mats['pin_blue']),
    )
    for idx, (fx, fz, fw, fh, tilt, pmat, pinmat) in enumerate(flyers):
        _box(col, f'{prefix}_fly_{idx}', (x + fx, y - 0.095, fz), (fw, 0.015, fh),
             pmat, rot=(0.0, tilt, 0.0))
        _sph(col, f'{prefix}_pin_{idx}', (x + fx, y - 0.112, fz + fh * 0.38),
             (0.045, 0.045, 0.045), pinmat, segs=8, rings=6)
        # Tiny ink lines representing readable notices
        for li in range(3):
            _box(col, f'{prefix}_ink_{idx}_{li}',
                 (x + fx, y - 0.106, fz + fh * 0.14 - li * 0.08),
                 (fw * 0.72, 0.008, 0.022), mats['dark_iron'], rot=(0.0, tilt, 0.0))


# ---------------------------------------------------------------------------
# PUBLIC SET 1: build_town_street_v2
# ---------------------------------------------------------------------------

def build_town_street_v2(col):
    """Build the next-gen golden Roblox town street grounded strictly at Z=0."""
    # --- Materials (using materials_v2 procedural PBR library) ---
    mats = {
        'asphalt':       _m('mat_asphalt', (0.14, 0.15, 0.17), 'v2_Asphalt', rough=0.82),
        'concrete':      _m('mat_concrete', (0.66, 0.65, 0.62), 'v2_Sidewalk', rough=0.78),
        'curb':          _m('mat_concrete', (0.56, 0.56, 0.54), 'v2_Curb', rough=0.82),
        'grass':         _m('mat_grass_rich', (0.16, 0.48, 0.13), 'v2_GrassRich', rough=0.88),
        'grass_hill':    _m('mat_grass_rich', (0.12, 0.40, 0.12), 'v2_GrassHill', rough=0.90),
        'brick_red':     _m('mat_brick', (0.58, 0.18, 0.13), 'v2_BrickRed', (0.58, 0.18, 0.13), (0.78, 0.75, 0.70), 6.0),
        'brick_warm':    _m('mat_brick', (0.64, 0.30, 0.18), 'v2_BrickWarm', (0.64, 0.30, 0.18), (0.80, 0.77, 0.72), 6.0),
        'cobble':        _m('mat_cobble', (0.52, 0.49, 0.44), 'v2_Cobble', (0.55, 0.52, 0.46), (0.36, 0.34, 0.31), 5.0),
        'clap_cream':    _m('mat_clapboard', (0.94, 0.85, 0.58), 'v2_ClapDiner', (0.94, 0.85, 0.58)),
        'clap_white':    _m('mat_clapboard', (0.93, 0.94, 0.92), 'v2_ClapWhite', (0.93, 0.94, 0.92)),
        'stucco':        _m('mat_clapboard', (0.92, 0.86, 0.74), 'v2_StuccoCottage', (0.92, 0.86, 0.74)),
        'wood_door':     _m('mat_wood_planks', (0.36, 0.19, 0.09), 'v2_WoodDoor', (0.38, 0.21, 0.10), (0.24, 0.12, 0.05), 5.0),
        'wood_dark':     _m('mat_wood_planks', (0.22, 0.12, 0.06), 'v2_WoodDark', (0.24, 0.13, 0.07), (0.14, 0.07, 0.03), 5.0),
        'wood_bench':    _m('mat_wood_planks', (0.48, 0.27, 0.12), 'v2_WoodBench', (0.50, 0.28, 0.13), (0.34, 0.18, 0.08), 6.0),
        'shingles_dark': _m('mat_shingles', (0.20, 0.22, 0.26), 'v2_ShinglesDark', (0.20, 0.22, 0.26)),
        'shingles_terra':_m('mat_shingles', (0.68, 0.26, 0.14), 'v2_ShinglesTerra', (0.68, 0.26, 0.14)),
        'shingles_slate':_m('mat_shingles', (0.24, 0.28, 0.34), 'v2_ShinglesSlate', (0.24, 0.28, 0.34)),
        'trim':          _solid_fallback('v2_WhiteTrim', (0.96, 0.96, 0.94), rough=0.45),
        'road_paint':    _solid_fallback('v2_RoadPaint', (0.95, 0.95, 0.92), rough=0.55),
        'stone':         _solid_fallback('v2_StoneTrim', (0.64, 0.62, 0.58), rough=0.72),
        'dark_iron':     _solid_fallback('v2_DarkIron', (0.10, 0.11, 0.13), rough=0.35, metallic=0.80),
        'brass':         _solid_fallback('v2_Brass', (0.85, 0.65, 0.22), rough=0.25, metallic=0.90),
        'shutter_grn':   _solid_fallback('v2_ShutterGreen', (0.10, 0.28, 0.16), rough=0.52),
        'shutter_wood':  _solid_fallback('v2_ShutterWood', (0.32, 0.18, 0.09), rough=0.58),
        'awning_red':    _solid_fallback('v2_AwningRed', (0.78, 0.11, 0.11), rough=0.62),
        'awning_white':  _solid_fallback('v2_AwningWhite', (0.96, 0.95, 0.92), rough=0.62),
        'diner_red':     _solid_fallback('v2_DinerRed', (0.76, 0.12, 0.12), rough=0.36),
        'win_warm':      _solid_fallback('v2_WinWarm', (1.0, 0.80, 0.42), rough=0.14,
                                         emit_color=(1.0, 0.76, 0.36), emit_strength=1.45, coat=0.6),
        'win_cool':      _solid_fallback('v2_WinCool', (0.18, 0.32, 0.46), rough=0.10,
                                         emit_color=(0.35, 0.55, 0.75), emit_strength=0.25, coat=0.7),
        'lamp_glow':     _solid_fallback('v2_LampGlow', (1.0, 0.86, 0.52), rough=0.18,
                                         emit_color=(1.0, 0.80, 0.42), emit_strength=4.5),
        'cork':          _solid_fallback('v2_Cork', (0.58, 0.40, 0.22), rough=0.88),
        'paper_w':       _solid_fallback('v2_PaperW', (0.96, 0.95, 0.90), rough=0.80),
        'paper_y':       _solid_fallback('v2_PaperY', (0.98, 0.92, 0.68), rough=0.80),
        'paper_c':       _solid_fallback('v2_PaperC', (0.86, 0.94, 0.98), rough=0.80),
        'pin_red':       _solid_fallback('v2_PinRed', (0.85, 0.10, 0.10), rough=0.30),
        'pin_gold':      _solid_fallback('v2_PinGold', (0.92, 0.74, 0.14), rough=0.30),
        'pin_blue':      _solid_fallback('v2_PinBlue', (0.14, 0.45, 0.88), rough=0.30),
        'gold_text':     _solid_fallback('v2_GoldText', (1.0, 0.86, 0.32), rough=0.35,
                                         emit_color=(1.0, 0.84, 0.30), emit_strength=0.35),
        'sign_cream':    _solid_fallback('v2_SignCream', (0.98, 0.95, 0.86), rough=0.38,
                                         emit_color=(1.0, 0.96, 0.86), emit_strength=0.25),
    }

    flag_mats = [
        _solid_fallback('v2_FlagRed',    (0.86, 0.14, 0.14), rough=0.55),
        _solid_fallback('v2_FlagGold',   (0.95, 0.72, 0.10), rough=0.55),
        _solid_fallback('v2_FlagSky',    (0.12, 0.56, 0.92), rough=0.55),
        _solid_fallback('v2_FlagGreen',  (0.14, 0.68, 0.28), rough=0.55),
        _solid_fallback('v2_FlagCoral',  (0.96, 0.42, 0.18), rough=0.55),
    ]
    green_leaves = [
        _solid_fallback('v2_LeafEmerald', (0.14, 0.48, 0.14), rough=0.75),
        _solid_fallback('v2_LeafLush',    (0.22, 0.58, 0.16), rough=0.75),
        _solid_fallback('v2_LeafDeep',    (0.09, 0.36, 0.12), rough=0.78),
    ]
    autumn_leaves = [
        _solid_fallback('v2_LeafGold',    (0.90, 0.56, 0.08), rough=0.72),
        _solid_fallback('v2_LeafOrange',  (0.84, 0.34, 0.08), rough=0.72),
        _solid_fallback('v2_LeafAmber',   (0.94, 0.68, 0.14), rough=0.70),
    ]
    pine_mat = _solid_fallback('v2_PineDark', (0.07, 0.24, 0.14), rough=0.85)
    awning_rw = (mats['awning_red'], mats['awning_white'])

    # =========================================================================
    # 1. GROUND PLANE, ASPHALT STREET, CROSSWALK, SIDEWALKS & GRASS YARDS
    # =========================================================================
    # Wide textured asphalt street: X = -26..26, Y = -3.2..3.2, top strictly at Z = 0.0
    _box(col, 'Town_Asphalt', (0.0, 0.0, -0.10), (52.0, 6.4, 0.20), mats['asphalt'])

    # Crisp white center dashes (skipping crosswalk zone |X| < 2.3)
    for xi in range(-24, 25, 3):
        if abs(xi) < 2.3:
            continue
        _box(col, f'Town_Dash_{xi:+d}', (float(xi), 0.0, 0.006), (1.55, 0.18, 0.012), mats['road_paint'])

    # Painted crosswalk at X = 0 (7 crisp stripes across Y = -2.7..2.7)
    for i in range(-3, 4):
        _box(col, f'Town_XWalk_{i:+d}', (0.0, i * 0.82, 0.006), (2.8, 0.44, 0.012), mats['road_paint'])

    # Raised concrete sidewalks (Y = 3.2..6.5 and Y = -6.5..-3.2, top at Z = 0.14)
    for side, tag in ((1, 'N'), (-1, 'S')):
        _box(col, f'Town_Sidewalk_{tag}', (0.0, side * 4.85, 0.02), (52.0, 3.3, 0.24), mats['concrete'])
        _box(col, f'Town_Curb_{tag}', (0.0, side * 3.30, 0.03), (52.0, 0.22, 0.26), mats['curb'])

    # Rich textured grass yards behind sidewalks & beyond road ends (top at Z = 0.0)
    _box(col, 'Town_Grass_North', (0.0, 27.5, -0.15), (104.0, 42.0, 0.30), mats['grass'])
    _box(col, 'Town_Grass_South', (0.0, -18.5, -0.15), (104.0, 24.0, 0.30), mats['grass'])
    _box(col, 'Town_Grass_West', (-39.0, 0.0, -0.15), (26.0, 14.0, 0.30), mats['grass'])
    _box(col, 'Town_Grass_East', ( 39.0, 0.0, -0.15), (26.0, 14.0, 0.30), mats['grass'])

    # =========================================================================
    # 2. ROW OF 4 DETAILED ARCHITECTURAL BUILDINGS ALONG Y = 6.5..14 (Z = 0)
    # =========================================================================

    # --- Building A: Terracotta-Roof Cottage (X = -17, Y = 7.4..13.6) ---
    cx, cy, w, d, h = -17.0, 10.5, 6.6, 6.2, 4.4
    yf = cy - d * 0.5
    _box_z0(col, 'Cottage_Plinth', cx, cy, 0.0, w + 0.16, d + 0.16, 1.15, mats['cobble'])
    _box_z0(col, 'Cottage_Body', cx, cy, 1.12, w, d, h - 1.12, mats['stucco'])
    _build_pitched_roof(col, 'Cottage_Roof', cx, cy, h, w, d, 2.25,
                        mats['shingles_terra'], mats['stucco'], mats['trim'],
                        mats['brick_warm'], mats['stone'], chimney=True, chimney_side=-1)
    _build_front_door(col, 'Cottage_Door', cx - 1.35, yf, 1.15, 2.25, mats,
                      step_z=0.30, canopy_mat=mats['shingles_terra'])
    _build_mullioned_window(col, 'Cottage_Win1', cx + 1.25, yf, 2.05, 1.55, 1.35, mats,
                            shutters_mat=mats['shutter_wood'], warm_glow=True)
    _build_mullioned_window(col, 'Cottage_Win2', cx - 1.35, yf, 3.55, 1.10, 0.95, mats,
                            shutters_mat=mats['shutter_wood'], warm_glow=True)
    _build_mullioned_window(col, 'Cottage_Win3', cx + 1.25, yf, 3.55, 1.10, 0.95, mats,
                            shutters_mat=mats['shutter_wood'], warm_glow=True)

    # --- Building B: Red-Brick Bakery (X = -9, Y = 7.0..13.6) ---
    cx, cy, w, d, h = -9.0, 10.3, 7.6, 6.6, 6.1
    yf = cy - d * 0.5
    _box_z0(col, 'Bakery_Plinth', cx, cy, 0.0, w + 0.18, d + 0.18, 0.36, mats['stone'])
    _box_z0(col, 'Bakery_Body', cx, cy, 0.34, w, d, h - 0.34, mats['brick_red'])
    # Cornice stone band between floors
    _box_z0(col, 'Bakery_Band', cx, cy - 0.04, 3.35, w + 0.16, d + 0.12, 0.16, mats['stone'])
    _build_pitched_roof(col, 'Bakery_Roof', cx, cy, h, w, d, 2.40,
                        mats['shingles_slate'], mats['brick_red'], mats['trim'],
                        mats['brick_red'], mats['stone'], chimney=True, chimney_side=1)
    _build_front_door(col, 'Bakery_Door', cx - 2.15, yf, 1.22, 2.35, mats,
                      step_z=0.28, awning_mats=awning_rw)
    _build_mullioned_window(col, 'Bakery_ShopWin', cx + 1.10, yf, 1.85, 3.10, 1.75, mats,
                            awning_mats=awning_rw, warm_glow=True)
    # Bakery wooden fascia sign
    _box(col, 'Bakery_SignBoard', (cx + 0.4, yf - 0.12, 3.68), (4.6, 0.16, 0.72), mats['wood_dark'])
    _text3d(col, 'Bakery_SignTxt', 'BAKERY', (cx + 0.4, yf - 0.22, 3.68), 0.46, mats['gold_text'])
    # 2nd floor mullioned windows with dark-green shutters
    for idx, ox in enumerate((-2.35, 0.0, 2.35)):
        _build_mullioned_window(col, f'Bakery_UWin_{idx}', cx + ox, yf, 4.95, 1.18, 1.32, mats,
                                shutters_mat=mats['shutter_grn'], warm_glow=True)

    # --- Building C: Warm Cream/Yellow Diner (X = 0, Y = 7.0..13.8) ---
    cx, cy, w, d, h = 0.0, 10.4, 8.2, 6.8, 5.95
    yf = cy - d * 0.5
    _box_z0(col, 'Diner_Plinth', cx, cy, 0.0, w + 0.18, d + 0.18, 0.36, mats['brick_warm'])
    _box_z0(col, 'Diner_Body', cx, cy, 0.34, w, d, h - 0.34, mats['clap_cream'])
    # Classic retro red horizontal diner accent stripe
    _box_z0(col, 'Diner_Stripe', cx, cy - 0.04, 3.22, w + 0.14, d + 0.12, 0.24, mats['diner_red'])
    _build_pitched_roof(col, 'Diner_Roof', cx, cy, h, w, d, 2.35,
                        mats['shingles_dark'], mats['clap_cream'], mats['trim'],
                        mats['brick_red'], mats['stone'], chimney=True, chimney_side=-1)
    _build_front_door(col, 'Diner_Door', cx, yf, 1.38, 2.40, mats,
                      step_z=0.28, awning_mats=awning_rw)
    for side, tag in ((-1, 'L'), (1, 'R')):
        _build_mullioned_window(col, f'Diner_Win_{tag}', cx + side * 2.55, yf, 1.82, 2.25, 1.68, mats,
                                awning_mats=awning_rw, warm_glow=True)
    # Retro DINER sign board
    _box(col, 'Diner_SignBack', (cx, yf - 0.14, 3.74), (4.2, 0.18, 0.82), mats['diner_red'])
    _box(col, 'Diner_SignTrim', (cx, yf - 0.11, 3.74), (4.36, 0.12, 0.94), mats['trim'])
    _text3d(col, 'Diner_SignTxt', 'DINER', (cx, yf - 0.25, 3.74), 0.54, mats['sign_cream'])
    # 2nd floor mullioned windows
    for idx, ox in enumerate((-2.55, 0.0, 2.55)):
        _build_mullioned_window(col, f'Diner_UWin_{idx}', cx + ox, yf, 4.92, 1.24, 1.30, mats,
                                shutters_mat=mats['diner_red'], warm_glow=True)

    # --- Building D: Colonial White-Clapboard House (X = 9, Y = 7.2..13.8) ---
    cx, cy, w, d, h = 9.0, 10.5, 7.6, 6.6, 6.0
    yf = cy - d * 0.5
    _box_z0(col, 'House_Plinth', cx, cy, 0.0, w + 0.18, d + 0.18, 0.42, mats['brick_red'])
    _box_z0(col, 'House_Body', cx, cy, 0.40, w, d, h - 0.40, mats['clap_white'])
    _build_pitched_roof(col, 'House_Roof', cx, cy, h, w, d, 2.45,
                        mats['shingles_dark'], mats['clap_white'], mats['trim'],
                        mats['brick_red'], mats['stone'], chimney=True, chimney_side=1)
    # Grounded Colonial Front Porch (deck Z=0..0.38, 4 white columns Z=0..3.05, porch roof)
    _box_z0(col, 'House_PorchDeck', cx, yf - 0.85, 0.0, 4.8, 1.75, 0.38, mats['wood_bench'])
    _box_z0(col, 'House_PorchStep', cx, yf - 1.92, 0.0, 1.9, 0.44, 0.20, mats['stone'])
    for px in (-2.15, -0.88, 0.88, 2.15):
        _cyl_z0(col, f'House_Col_{px:+.1f}', cx + px, yf - 1.55, 0.0, 0.20, 0.20, 3.05, mats['trim'], segs=10)
    _box_z0(col, 'House_PorchRoof', cx, yf - 0.90, 3.02, 5.1, 1.95, 0.18, mats['shingles_dark'])
    _box_z0(col, 'House_PorchTrim', cx, yf - 1.85, 2.98, 5.16, 0.10, 0.22, mats['trim'])
    _build_front_door(col, 'House_Door', cx, yf, 1.24, 2.35, mats, step_z=0.38)
    # Ground-floor & 2nd-floor windows with classic dark-green shutters
    for side, tag in ((-1, 'L'), (1, 'R')):
        _build_mullioned_window(col, f'House_LWin_{tag}', cx + side * 2.45, yf, 1.82, 1.24, 1.38, mats,
                                shutters_mat=mats['shutter_grn'], warm_glow=True)
    for idx, ox in enumerate((-2.45, 0.0, 2.45)):
        _build_mullioned_window(col, f'House_UWin_{idx}', cx + ox, yf, 4.85, 1.22, 1.34, mats,
                                shutters_mat=mats['shutter_grn'], warm_glow=True)

    # =========================================================================
    # 3. LIVELY STREET DRESSING (ALL STRICTLY GROUNDED AT Z = 0)
    # =========================================================================

    # Grounded Wooden Town Rules Bulletin Board (X = -3.8, Y = 4.3, Z = 0)
    _build_bulletin_board(col, -3.8, 4.3, mats)

    # Curved Black Streetlamps along both sidewalks (grounded at Z = 0)
    # South poles at X = -12.0, -3.5, 5.5 are 5.65m tall so overhead bunting anchors cleanly at Z = 5.4!
    north_lamps = [(-14.5, 3.65, 4.55), (-4.9, 3.65, 4.55), (4.8, 3.65, 4.55), (14.5, 3.65, 4.55)]
    for i, (lx, ly, lh) in enumerate(north_lamps):
        _build_streetlamp(col, f'Lamp_N{i}', lx, ly, lh, -1.0, mats, add_light=(i in (1, 2)))

    south_lamps = [(-12.0, -3.75, 5.65), (-3.5, -3.75, 5.65), (5.5, -3.75, 5.65), (14.0, -3.75, 4.55)]
    for i, (lx, ly, lh) in enumerate(south_lamps):
        _build_streetlamp(col, f'Lamp_S{i}', lx, ly, lh, 1.0, mats, add_light=(i == 1))

    # Overhead Colorful Pennant/Bunting Flags at Z = 5.4 (anchored directly to eaves & lamp poles — ZERO floating!)
    _build_bunting_span(col, 'Bunt_1', (-12.0, 6.95, 5.40), (-12.0, -3.75, 5.40), 0.55, 14, flag_mats, mats['dark_iron'])
    _build_bunting_span(col, 'Bunt_2', ( -3.5, 6.95, 5.40), ( -3.5, -3.75, 5.40), 0.55, 14, flag_mats, mats['dark_iron'])
    _build_bunting_span(col, 'Bunt_3', (  5.5, 7.15, 5.40), (  5.5, -3.75, 5.40), 0.55, 14, flag_mats, mats['dark_iron'])
    # Sidewalk-parallel festive span between Bakery eave & Diner eave
    _build_bunting_span(col, 'Bunt_N1', (-5.2, 6.95, 5.40), (-4.1, 6.95, 5.40), 0.14, 4, flag_mats, mats['dark_iron'])
    _build_bunting_span(col, 'Bunt_N2', ( 4.1, 6.95, 5.40), ( 5.2, 7.15, 5.40), 0.14, 4, flag_mats, mats['dark_iron'])

    # Brick Garden Wall with White Picket Fence & Stone Pillars (ref-5 style, grounded Z = 0)
    _build_garden_wall_segment(col, 'Wall_NW',  -24.5, -20.5, 6.65, mats)
    _build_garden_wall_segment(col, 'Wall_NB1', -13.6, -12.9, 6.65, mats, add_end_pillars=False)
    _build_garden_wall_segment(col, 'Wall_NB2',  -5.1,  -4.2, 6.65, mats, add_end_pillars=False)
    _build_garden_wall_segment(col, 'Wall_NB3',   4.2,   5.1, 6.65, mats, add_end_pillars=False)
    _build_garden_wall_segment(col, 'Wall_NE',   13.0,  23.5, 6.65, mats)
    _build_garden_wall_segment(col, 'Wall_S',   -22.0,  22.0, -6.55, mats)

    # Grounded Wooden Benches on North Sidewalk
    _build_bench(col, 'Bench_1', 3.4, 5.55, 0.0, mats)
    _build_bench(col, 'Bench_2', -12.5, 5.55, 0.0, mats)

    # Layered Lush Green + Warm Golden-Orange Autumn Trees (ref-5 palette, grounded at Z = 0)
    tree_specs = [
        (-22.2,  9.2, 1.15, autumn_leaves),
        (-13.4, 11.8, 1.05, green_leaves),
        ( -4.6, 12.6, 1.00, autumn_leaves),
        (  4.6, 12.4, 1.10, green_leaves),
        ( 15.2,  9.6, 1.25, autumn_leaves),
        ( 19.6, 10.8, 1.15, green_leaves),
        (-16.5, -8.8, 1.15, green_leaves),
        ( -7.2, -9.2, 1.05, autumn_leaves),
        (  3.8, -9.0, 1.20, green_leaves),
        ( 13.5, -8.8, 1.10, autumn_leaves),
    ]
    for i, (tx, ty, ts, lmats) in enumerate(tree_specs):
        _build_tree(col, f'Tree_{i}', tx, ty, ts, lmats, mats['wood_dark'])

    # Low rounded bushes grounded at Z = 0 along yards & walls
    bush_locs = [
        (-20.4, 6.1, 1.1), (-13.2, 6.2, 0.95), (-4.6, 6.1, 0.9),
        (4.6, 6.1, 0.95), (13.4, 6.2, 1.15), (16.8, 6.2, 1.0),
        (-10.0, -6.0, 1.1), (0.8, -6.0, 1.05), (9.5, -6.0, 1.15),
    ]
    for i, (bx, by, bs) in enumerate(bush_locs):
        _sph(col, f'Bush_{i}', (bx, by, 0.35 * bs), (1.35 * bs, 1.05 * bs, 0.85 * bs),
             green_leaves[i % len(green_leaves)], segs=10, rings=6)

    # =========================================================================
    # 4. ROLLING GREEN HILLS & PINE SILHOUETTES ALONG HORIZON (Y = 22..38)
    # =========================================================================
    # Wide overlapping hills embedded below Z = 0 so zero horizon void exists
    hills = [
        (-34.0, 30.0, -3.5, 36.0, 18.0, 14.0),
        (-12.0, 32.0, -4.0, 38.0, 20.0, 17.0),
        ( 14.0, 33.0, -3.8, 40.0, 20.0, 16.5),
        ( 38.0, 30.0, -3.5, 34.0, 18.0, 14.0),
        (  0.0, 38.0, -4.5, 58.0, 22.0, 21.0),
    ]
    for i, (hx, hy, hz, sx, sy, sz) in enumerate(hills):
        _sph(col, f'Horizon_Hill_{i}', (hx, hy, hz), (sx, sy, sz), mats['grass_hill'], segs=18, rings=10)

    # Pine tree silhouettes framing the ridge behind the buildings (Y = 19..30)
    pines = [
        (-26.0, 20.5, 1.45), (-21.0, 22.5, 1.65), (-14.5, 23.0, 1.50),
        ( -7.5, 24.5, 1.75), ( -1.5, 25.0, 1.60), (  5.5, 24.0, 1.70),
        ( 12.5, 23.0, 1.55), ( 18.5, 21.5, 1.65), ( 25.0, 20.0, 1.50),
    ]
    for i, (px, py, ps) in enumerate(pines):
        _build_pine(col, f'Horizon_Pine_{i}', px, py, -0.2, ps, pine_mat, mats['wood_dark'])

    return {
        'hero_spot':      (0.0, 1.4, 0.0),
        'diner_door':     (0.0, 6.2, 0.14),
        'crosswalk':      (0.0, 0.0, 0.0),
        'bulletin_board': (-3.8, 4.3, 0.0),
        'cam_wide':       (-11.2, -7.2, 3.5),
        'cam_closeup':    (-2.1, -0.8, 1.65),
    }


# ---------------------------------------------------------------------------
# PUBLIC SET 2: build_school_hallway_v2
# ---------------------------------------------------------------------------

def build_school_hallway_v2(col, offset=(60.0, 0.0, 0.0)):
    """Build the 18m x 4.8m x 3.8m sunlit school hallway offset cleanly (default X = 60)."""
    ox, oy, oz = float(offset[0]), float(offset[1]), float(offset[2])
    hall_len = 18.0
    hall_w = 4.8
    hall_h = 3.8
    hw = hall_w * 0.5   # 2.4
    hl = hall_len * 0.5 # 9.0

    # --- Materials ---
    terrazzo = _m('mat_terrazzo', (0.78, 0.77, 0.73), 'v2_SchoolTerrazzo',
                  (0.80, 0.79, 0.75), (0.34, 0.36, 0.38), (0.62, 0.54, 0.44), rough=0.18)
    _ensure_gloss(terrazzo, rough=0.17, coat=0.40)

    mats = {
        'terrazzo':     terrazzo,
        'wall_cream':   _solid_fallback('v2_HallCream', (0.94, 0.91, 0.83), rough=0.68),
        'wainscot':     _solid_fallback('v2_HallWainscot', (0.58, 0.67, 0.69), rough=0.52),
        'baseboard':    _solid_fallback('v2_HallBaseboard', (0.16, 0.22, 0.28), rough=0.45),
        'chair_rail':   _solid_fallback('v2_HallChairRail', (0.96, 0.95, 0.92), rough=0.42),
        'ceiling':      _solid_fallback('v2_HallCeiling', (0.92, 0.93, 0.94), rough=0.72),
        'ceil_grid':    _solid_fallback('v2_HallCeilGrid', (0.74, 0.76, 0.78), rough=0.50),
        'fluor_glow':   _solid_fallback('v2_FluorGlow', (0.96, 0.99, 1.0), rough=0.15,
                                        emit_color=(0.95, 0.98, 1.0), emit_strength=7.5),
        'locker_teal':  _solid_fallback('v2_LockerTeal', (0.09, 0.43, 0.47), rough=0.30, metallic=0.35),
        'locker_kick':  _solid_fallback('v2_LockerKick', (0.14, 0.16, 0.18), rough=0.55),
        'vent_dark':    _solid_fallback('v2_VentDark', (0.04, 0.07, 0.08), rough=0.80),
        'silver':       _solid_fallback('v2_SilverMetal', (0.82, 0.85, 0.88), rough=0.22, metallic=0.92),
        'trim':         _solid_fallback('v2_HallWhiteTrim', (0.96, 0.96, 0.95), rough=0.42),
        'wood_door':    _m('mat_wood_planks', (0.48, 0.29, 0.15), 'v2_ClassDoorWood',
                           (0.50, 0.30, 0.16), (0.34, 0.19, 0.09), 5.0),
        'brass':        _solid_fallback('v2_HallBrass', (0.86, 0.68, 0.24), rough=0.25, metallic=0.90),
        'plaque_bg':    _solid_fallback('v2_PlaqueNavy', (0.11, 0.18, 0.30), rough=0.38),
        'plaque_txt':   _solid_fallback('v2_PlaqueTxt', (0.98, 0.98, 0.96), rough=0.35,
                                        emit_color=(0.98, 0.98, 0.96), emit_strength=0.18),
        'banner_blue':  _solid_fallback('v2_BannerBlue', (0.10, 0.32, 0.72), rough=0.62),
        'banner_gold':  _solid_fallback('v2_BannerGold', (0.96, 0.76, 0.14), rough=0.50),
        'win_sun':      _solid_fallback('v2_HallWinSun', (1.0, 0.93, 0.76), rough=0.10,
                                        emit_color=(1.0, 0.90, 0.68), emit_strength=2.8),
        'exit_red':     _solid_fallback('v2_ExitRed', (0.95, 0.12, 0.10), rough=0.20,
                                        emit_color=(1.0, 0.16, 0.12), emit_strength=3.5),
    }

    # =========================================================================
    # 1. SPECKLED GLOSSY TERRAZZO FLOOR, CEILING GRID & 4 FLUORESCENT PANELS
    # =========================================================================
    # Floor top strictly at Z = oz
    _box(col, 'Hall_Floor', (ox, oy, oz - 0.10), (hall_w + 0.6, hall_len + 0.6, 0.20), mats['terrazzo'])

    # Ceiling slab at Z = oz + hall_h
    _box_z0(col, 'Hall_Ceiling', ox, oy, oz + hall_h, hall_w + 0.6, hall_len + 0.6, 0.18, mats['ceiling'])

    # Acoustic ceiling T-bar grid lines
    for gx in (-1.2, 0.0, 1.2):
        _box(col, f'Hall_GridX_{gx:+.1f}', (ox + gx, oy, oz + hall_h - 0.015), (0.05, hall_len, 0.03), mats['ceil_grid'])
    for gy in range(-8, 9, 2):
        _box(col, f'Hall_GridY_{gy:+d}', (ox, oy + gy, oz + hall_h - 0.015), (hall_w, 0.05, 0.03), mats['ceil_grid'])

    # 4 glowing fluorescent strip panels + 4 overhead AREA lights casting crisp floor reflections
    for idx, ly in enumerate((-6.0, -2.0, 2.0, 6.0)):
        _box(col, f'Hall_FluorFrame_{idx}', (ox, oy + ly, oz + hall_h - 0.03), (1.16, 2.46, 0.06), mats['trim'])
        _box(col, f'Hall_FluorPanel_{idx}', (ox, oy + ly, oz + hall_h - 0.055), (1.02, 2.32, 0.03), mats['fluor_glow'])

        ld = bpy.data.lights.new(f'Hall_AreaLight_{idx}_d', type='AREA')
        ld.shape = 'RECTANGLE'
        ld.size = 1.0
        ld.size_y = 2.25
        ld.energy = 95.0
        ld.color = (0.94, 0.97, 1.0)
        lo = bpy.data.objects.new(f'Hall_AreaLight_{idx}', ld)
        lo.location = (ox, oy + ly, oz + hall_h - 0.14)
        lo.rotation_euler = (0.0, 0.0, 0.0)  # points straight down -Z onto terrazzo
        _link(col, lo)

    # =========================================================================
    # 2. LEFT WALL (X = ox - 2.4): WAINSCOTING, TEAL LOCKERS, PLAQUES ("203", "STORE")
    # =========================================================================
    lx = ox - hw
    _box_z0(col, 'Hall_WallL_Lower', lx - 0.12, oy, oz, 0.24, hall_len + 0.4, 1.25, mats['wainscot'])
    _box_z0(col, 'Hall_WallL_Upper', lx - 0.12, oy, oz + 1.25, 0.24, hall_len + 0.4, hall_h - 1.25, mats['wall_cream'])
    _box_z0(col, 'Hall_RailL', lx + 0.02, oy, oz + 1.22, 0.06, hall_len, 0.08, mats['chair_rail'])
    _box_z0(col, 'Hall_BaseL', lx + 0.02, oy, oz, 0.05, hall_len, 0.14, mats['baseboard'])

    # Helper to build a continuous bank of ref-4 teal lockers grounded at Z = oz
    def _build_locker_bank(bank_tag, y_start, count):
        lw = 0.46
        ldep = 0.42
        lh = 1.94
        kick_h = 0.12
        total_len = count * lw
        cy = y_start + total_len * 0.5
        # Grounded kickplate + solid top cap
        _box_z0(col, f'Lkr_{bank_tag}_Kick', lx + ldep * 0.46, cy, oz, ldep * 0.92, total_len, kick_h, mats['locker_kick'])
        _box_z0(col, f'Lkr_{bank_tag}_Top',  lx + ldep * 0.50, cy, oz + kick_h + lh, ldep + 0.02, total_len + 0.02, 0.06, mats['locker_teal'])
        for i in range(count):
            yc = y_start + (i + 0.5) * lw
            # Individual locker door with crisp gap seam
            _box_z0(col, f'Lkr_{bank_tag}_{i}', lx + ldep * 0.50, yc, oz + kick_h, ldep, lw - 0.02, lh, mats['locker_teal'])
            # Recessed dark louver vents (3 top, 2 bottom)
            for vi, vz in enumerate((1.62, 1.70, 1.78, 0.26, 0.34)):
                _box(col, f'Lkr_{bank_tag}_{i}_v{vi}',
                     (lx + ldep + 0.004, yc, oz + kick_h + vz),
                     (0.015, lw * 0.58, 0.032), mats['vent_dark'])
            # Silver handle + small number plate
            _box(col, f'Lkr_{bank_tag}_{i}_hdl',
                 (lx + ldep + 0.022, yc + lw * 0.28, oz + kick_h + 1.02),
                 (0.036, 0.032, 0.16), mats['silver'])
            _box(col, f'Lkr_{bank_tag}_{i}_num',
                 (lx + ldep + 0.008, yc, oz + kick_h + 1.44),
                 (0.012, 0.10, 0.055), mats['silver'])

    # Two teal locker banks flanking the mid-hallway Room 203 alcove
    _build_locker_bank('South', oy - 7.1, 12)  # Y = -7.1 .. -1.58
    _build_locker_bank('North', oy + 1.5, 12)  # Y = +1.5 .. +7.02

    # Mid-hallway Left Door (Room 203) grounded at Z = oz
    _box_z0(col, 'Hall_Door203_Fr', lx + 0.05, oy, oz, 0.12, 1.32, 2.26, mats['trim'])
    _box_z0(col, 'Hall_Door203_Sl', lx + 0.04, oy, oz, 0.08, 1.14, 2.18, mats['wood_door'])
    _box(col, 'Hall_Door203_Gl', (lx + 0.06, oy, oz + 1.52), (0.06, 0.36, 0.85), mats['win_sun'])
    _sph(col, 'Hall_Door203_Kb', (lx + 0.12, oy - 0.42, oz + 1.02), (0.09, 0.09, 0.09), mats['brass'])

    # Room Plaques on Left Wall: "203" and "STORE"
    for tag, label, py, pz in (
        ('203',   '203',   oy,       oz + 2.48),
        ('STORE', 'STORE', oy - 7.9, oz + 2.42),
    ):
        pw = 0.68 if len(label) <= 3 else 1.05
        _box(col, f'Hall_Plaque_{tag}', (lx + 0.04, py, pz), (0.06, pw, 0.32), mats['plaque_bg'])
        _text3d(col, f'Hall_PlaqueTxt_{tag}', label, (lx + 0.08, py, pz), 0.19,
                mats['plaque_txt'], rot_deg=(90.0, 0.0, 90.0), extrude=0.015)

    # =========================================================================
    # 3. RIGHT WALL (X = ox + 2.4): TALL SUNLIT WINDOWS, CLASSROOM DOORS & SUNBEAMS
    # =========================================================================
    rx = ox + hw
    # Lower spandrel wall across entire length (Z = 0..1.15) & header (Z = 3.30..3.80)
    _box_z0(col, 'Hall_WallR_Low', rx + 0.12, oy, oz, 0.24, hall_len + 0.4, 1.15, mats['wainscot'])
    _box_z0(col, 'Hall_WallR_Top', rx + 0.12, oy, oz + 3.30, 0.24, hall_len + 0.4, hall_h - 3.30, mats['wall_cream'])
    _box_z0(col, 'Hall_BaseR', rx - 0.02, oy, oz, 0.05, hall_len, 0.14, mats['baseboard'])

    # Solid wall piers between the 3 tall window bays (bays at Y = -5.2, 0.0, +5.2, each 2.8m wide)
    piers = [
        (-9.2, -6.6),
        (-3.8, -1.4),
        ( 1.4,  3.8),
        ( 6.6,  9.2),
    ]
    for i, (y0, y1) in enumerate(piers):
        plen = y1 - y0
        yc = oy + (y0 + y1) * 0.5
        _box_z0(col, f'Hall_PierR_{i}', rx + 0.12, yc, oz + 1.15, 0.24, plen, 2.15, mats['wall_cream'])

    # 3 Tall Sunlit Hallway Windows with white mullions + warm golden sunlight streaming in
    for i, wy in enumerate((-5.2, 0.0, 5.2)):
        wc = oy + wy
        ww, wh = 2.80, 2.15
        wz = oz + 1.15 + wh * 0.5
        # Window outer casing & interior sill
        _box(col, f'Hall_Win_{i}_Sill', (rx - 0.06, wc, oz + 1.15), (0.34, ww + 0.16, 0.09), mats['trim'])
        _box(col, f'Hall_Win_{i}_Top',  (rx, wc, oz + 3.30), (0.26, ww + 0.12, 0.09), mats['trim'])
        _box(col, f'Hall_Win_{i}_L',    (rx, wc - ww * 0.5, wz), (0.26, 0.09, wh), mats['trim'])
        _box(col, f'Hall_Win_{i}_R',    (rx, wc + ww * 0.5, wz), (0.26, 0.09, wh), mats['trim'])
        # Crisp white mullions (2 vertical + 1 horizontal)
        for mv in (-0.48, 0.48):
            _box(col, f'Hall_Win_{i}_MV_{mv:+.1f}', (rx + 0.02, wc + mv, wz), (0.09, 0.06, wh), mats['trim'])
        _box(col, f'Hall_Win_{i}_MH', (rx + 0.02, wc, wz + 0.12), (0.09, ww, 0.06), mats['trim'])
        # Bright sunlit sky backdrop plane outside window (doesn't block directional area light)
        sun_back = _box(col, f'Hall_Win_{i}_Sky', (rx + 1.35, wc, wz), (0.06, ww + 0.6, wh + 0.6), mats['win_sun'])
        try:
            sun_back.visible_shadow = False
        except Exception:
            pass
        # Golden sunlight AREA beam streaming diagonally inward across the terrazzo floor
        sld = bpy.data.lights.new(f'Hall_SunBeam_{i}_d', type='AREA')
        sld.shape = 'RECTANGLE'
        sld.size = 1.9
        sld.size_y = 2.5
        sld.energy = 260.0
        sld.color = (1.0, 0.86, 0.62)
        slo = bpy.data.objects.new(f'Hall_SunBeam_{i}', sld)
        slo.location = (rx + 0.65, wc, wz + 0.25)
        # Rotate around Y by -58 deg so local -Z points toward (-X, 0, -Z) into the hallway floor!
        slo.rotation_euler = (0.0, math.radians(-58.0), 0.0)
        _link(col, slo)

    # Classroom doors on the right piers (Y = -2.6 and +2.6) grounded at Z = oz
    for dy, room_num in ((-2.6, '204'), (2.6, '205')):
        yc = oy + dy
        _box_z0(col, f'Hall_Door{room_num}_Fr', rx - 0.04, yc, oz, 0.12, 1.24, 2.24, mats['trim'])
        _box_z0(col, f'Hall_Door{room_num}_Sl', rx - 0.03, yc, oz, 0.08, 1.08, 2.16, mats['wood_door'])
        _box(col, f'Hall_Door{room_num}_Gl', (rx - 0.06, yc, oz + 1.50), (0.05, 0.28, 0.82), mats['win_sun'])
        _sph(col, f'Hall_Door{room_num}_Kb', (rx - 0.11, yc + 0.40, oz + 1.02), (0.09, 0.09, 0.09), mats['brass'])
        _box(col, f'Hall_Plaque_{room_num}', (rx - 0.05, yc, oz + 2.46), (0.05, 0.60, 0.28), mats['plaque_bg'])
        _text3d(col, f'Hall_PlaqueTxt_{room_num}', room_num, (rx - 0.09, yc, oz + 2.46), 0.17,
                mats['plaque_txt'], rot_deg=(90.0, 0.0, -90.0), extrude=0.015)

    # =========================================================================
    # 4. END WALLS (FAR EXIT DOORS + NEAR BACK WALL) & "WELCOME BACK" BANNER
    # =========================================================================
    # Far end wall (Y = oy + 9.0) with double exit doors & glowing EXIT sign
    fy = oy + hl
    _box_z0(col, 'Hall_EndFar_Low', ox, fy + 0.12, oz, hall_w + 0.5, 0.24, 1.25, mats['wainscot'])
    _box_z0(col, 'Hall_EndFar_Top', ox, fy + 0.12, oz + 1.25, hall_w + 0.5, 0.24, hall_h - 1.25, mats['wall_cream'])
    _box_z0(col, 'Hall_ExitFr', ox, fy - 0.04, oz, 2.28, 0.14, 2.30, mats['trim'])
    for side, tag in ((-1, 'L'), (1, 'R')):
        _box_z0(col, f'Hall_ExitDoor_{tag}', ox + side * 0.54, fy - 0.03, oz, 1.02, 0.08, 2.20, mats['wood_door'])
        _box(col, f'Hall_ExitGl_{tag}', (ox + side * 0.54, fy - 0.06, oz + 1.52), (0.48, 0.04, 0.78), mats['win_sun'])
        _box(col, f'Hall_ExitBar_{tag}', (ox + side * 0.54, fy - 0.10, oz + 1.02), (0.76, 0.06, 0.07), mats['silver'])
    _box(col, 'Hall_ExitSign', (ox, fy - 0.10, oz + 2.66), (0.68, 0.10, 0.28), mats['exit_red'])
    _text3d(col, 'Hall_ExitTxt', 'EXIT', (ox, fy - 0.16, oz + 2.66), 0.16, mats['plaque_txt'])

    # Near back wall (Y = oy - 9.0) enclosing corridor for realistic glossy floor reflections
    ny = oy - hl
    _box_z0(col, 'Hall_EndNear_Low', ox, ny - 0.12, oz, hall_w + 0.5, 0.24, 1.25, mats['wainscot'])
    _box_z0(col, 'Hall_EndNear_Top', ox, ny - 0.12, oz + 1.25, hall_w + 0.5, 0.24, hall_h - 1.25, mats['wall_cream'])

    # "WELCOME BACK" Overhead Banner suspended cleanly from ceiling via hanger rods (ZERO floating!)
    by = oy + 1.4
    bz = oz + 3.12
    bw = 4.25
    bh = 0.68
    _box(col, 'Hall_BannerCloth', (ox, by, bz), (bw, 0.05, bh), mats['banner_blue'])
    _box(col, 'Hall_BannerTop',   (ox, by, bz + bh * 0.5), (bw + 0.12, 0.08, 0.07), mats['banner_gold'])
    _box(col, 'Hall_BannerBot',   (ox, by, bz - bh * 0.5), (bw + 0.12, 0.08, 0.07), mats['banner_gold'])
    _text3d(col, 'Hall_BannerTxt', 'WELCOME BACK', (ox, by - 0.045, bz), 0.34,
            mats['plaque_txt'], rot_deg=(90.0, 0.0, 0.0), extrude=0.02)
    # Hanger rods attaching banner directly to ceiling at Z = oz + hall_h
    for sx in (-1.75, 1.75):
        _rod_between(col, f'Hall_BanRod_{sx:+.1f}',
                     (ox + sx, by, bz + bh * 0.5),
                     (ox + sx, by, oz + hall_h),
                     0.022, mats['silver'], segs=8)

    return {
        'hall_center':   (ox, oy, oz),
        'locker_spot':   (ox - 1.35, oy - 2.6, oz),
        'cam_hall_wide': (ox + 0.25, oy - 7.4, oz + 1.55),
        'cam_hall_cu':   (ox - 0.15, oy - 4.4, oz + 1.45),
    }
