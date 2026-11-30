"""Reusable upgraded Roblox sceneries, real-image photo props, and diegetic channel branding.

Designed to be exec'd or imported inside any video section script (has access to
Blender bpy/bmesh/Vector plus anim_kit helpers passed via `kit` dict or globals).
"""
import os, math, random
import bpy, bmesh
from mathutils import Vector

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')
PFP_PATH = os.path.join(ASSETS_DIR, 'channel_pfp.jpg')


def img_mat(name, img_path, rough=0.55, emit=0.08):
    """Create a clean UV-mapped image material (Principled BSDF) for photos, billboards, posters."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = rough
    tex = nt.nodes.new('ShaderNodeTexImage')
    if os.path.exists(img_path):
        im = bpy.data.images.load(img_path, check_existing=True)
        try:
            im.colorspace_settings.name = 'sRGB'
        except Exception:
            pass
        tex.image = im
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    if emit > 0 and 'Emission Color' in bsdf.inputs:
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = emit
    return m


def uv_quad(name, w, h, loc, m, rot=(0, 0, 0), parent=None, col=None, shadow=False):
    """Flat quad in the XZ plane facing -Y (front visible from -Y looking +Y) with 0..1 UVs."""
    me = bpy.data.meshes.new(name + '_m')
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    v0 = bm.verts.new((-w / 2, 0, -h / 2))
    v1 = bm.verts.new(( w / 2, 0, -h / 2))
    v2 = bm.verts.new(( w / 2, 0,  h / 2))
    v3 = bm.verts.new((-w / 2, 0,  h / 2))
    f = bm.faces.new((v0, v1, v2, v3))
    for loop, co in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = co
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.location = loc
    o.rotation_euler = tuple(a * math.pi / 180.0 for a in rot)
    if parent:
        o.parent = parent
    if not shadow:
        try:
            o.visible_shadow = False
        except Exception:
            pass
    (col or bpy.context.scene.collection).objects.link(o)
    return o


def make_photo_prop(k, name, img_path, caption='', w=2.0, h=2.4, loc=(0, 0, -300)):
    """Polaroid-style held photograph with an ACTUAL UV-mapped picture (never plain boxes!)."""
    e = k['empty'](name, loc)
    wh = k['mat'](name + '_wh', (.97, .96, .94), .5)
    k['box'](name + '_card', (w, .08, h), (0, 0, 0), wh, parent=e)
    pm = img_mat(name + '_img', img_path, rough=0.45, emit=0.05)
    # Front faces +Y (toward viewer when character holds it facing forward) AND -Y mirror
    uv_quad(name + '_pic_f', w * .86, h * .68, (0, .055, h * .09), pm, rot=(0, 0, 180), parent=e, col=k['COL'])
    uv_quad(name + '_pic_b', w * .86, h * .68, (0, -.055, h * .09), pm, rot=(0, 0, 0), parent=e, col=k['COL'])
    if caption:
        lbl = k['label'](caption, (0, .07, -h * .35), w * .13, (.18, .18, .22), (90, 0, 180))
        lbl.parent = e
    return e


def brand_billboard(k, name, loc, rot=(0, 0, 0), scale=1.0, img_path=PFP_PATH, tagline=''):
    """Diegetic rooftop / roadside billboard featuring the channel's profile picture."""
    e = k['empty'](name, loc, rot=rot)
    e.scale = (scale, scale, scale)
    steel = k['mat'](name + '_st', (.28, .30, .34), .35, .75)
    frame = k['mat'](name + '_fr', (.12, .13, .16), .45)
    # Two support poles + backing frame
    for sx in (-2.4, 2.4):
        k['box'](name + '_p%d' % int(sx), (.35, .35, 3.6), (sx, 0, 1.8), steel, parent=e)
    k['box'](name + '_bk', (6.8, .35, 4.4), (0, 0, 5.4), frame, parent=e)
    pm = img_mat(name + '_pfp', img_path, rough=0.35, emit=0.22)
    # PFP square on left/center or full banner
    if tagline:
        uv_quad(name + '_im', 3.6, 3.6, (-1.2, -.20, 5.4), pm, rot=(0, 0, 0), parent=e, col=k['COL'])
        k['box'](name + '_bg', (2.6, .08, 3.6), (1.9, -.18, 5.4), k['mat'](name + '_bgc', (.08, .55, .95), .4), parent=e)
        lbl = k['label'](tagline, (1.9, -.25, 5.4), .55, (1.0, 1.0, 1.0), (90, 0, 0))
        lbl.parent = e
    else:
        uv_quad(name + '_im', 4.0, 4.0, (0, -.20, 5.4), pm, rot=(0, 0, 0), parent=e, col=k['COL'])
    return e


def brand_poster(k, name, loc, rot=(0, 0, 0), w=2.2, h=2.6, img_path=PFP_PATH):
    """Diegetic wall poster (school hallway/classroom/bedroom) with channel PFP."""
    e = k['empty'](name, loc, rot=rot)
    k['box'](name + '_fr', (w + .18, .08, h + .18), (0, 0, 0), k['mat'](name + '_fm', (.96, .96, .96), .5), parent=e)
    pm = img_mat(name + '_im', img_path, rough=0.45, emit=0.06)
    uv_quad(name + '_q', w, h, (0, -.06, 0), pm, rot=(0, 0, 0), parent=e, col=k['COL'])
    return e


def brand_newspaper(k, name, loc, rot=(0, 0, 0), scale=1.0, img_path=PFP_PATH):
    """Diegetic folded newspaper / magazine on a desk/nightstand featuring Daven's PFP."""
    e = k['empty'](name, loc, rot=rot)
    e.scale = (scale, scale, scale)
    paper = k['mat'](name + '_pp', (.92, .90, .84), .85)
    k['box'](name + '_sh', (1.3, 1.0, .06), (0, 0, .03), paper, parent=e)
    pm = img_mat(name + '_im', img_path, rough=0.75, emit=0.02)
    uv_quad(name + '_q', .58, .58, (-.22, .0, .07), pm, rot=(-90, 0, 0), parent=e, col=k['COL'])
    k['box'](name + '_ln1', (.45, .10, .02), (.32, .22, .07), k['mat'](name + '_ink', (.12, .12, .14), .8), parent=e)
    k['box'](name + '_ln2', (.45, .06, .02), (.32, .02, .07), k['mat'](name + '_ink2', (.22, .22, .25), .8), parent=e)
    k['box'](name + '_ln3', (.45, .06, .02), (.32, -.16, .07), k['mat'](name + '_ink3', (.22, .22, .25), .8), parent=e)
    return e


def brand_magazine(k, name, loc, rot=(0, 0, 0), scale=1.0, img_path=PFP_PATH):
    """Subtle glossy magazine lying on a desk/bench featuring Daven's PFP cover."""
    e = k['empty'](name, loc, rot=rot)
    e.scale = (scale, scale, scale)
    k['box'](name + '_cv', (.95, 1.25, .06), (0, 0, .03), k['mat'](name + '_bg', (.96, .96, .98), .35), parent=e)
    pm = img_mat(name + '_im', img_path, rough=0.35, emit=0.03)
    uv_quad(name + '_q', .82, .82, (0, -.06, .07), pm, rot=(-90, 0, 0), parent=e, col=k['COL'])
    return e


def brand_phone(k, name, loc, rot=(0, 0, 0), scale=1.0, img_path=PFP_PATH):
    """Subtle smartphone on a desk/counter showing Daven's PFP on screen."""
    e = k['empty'](name, loc, rot=rot)
    e.scale = (scale, scale, scale)
    k['box'](name + '_bd', (.52, .96, .06), (0, 0, .03), k['mat'](name + '_dk', (.10, .11, .14), .25, .6), parent=e)
    pm = img_mat(name + '_im', img_path, rough=0.2, emit=0.35)
    uv_quad(name + '_sc', .44, .76, (0, 0, .07), pm, rot=(-90, 0, 0), parent=e, col=k['COL'])
    return e


def daven_mark(k, style='billboard', loc=(14., 26., 9.5), rot=(0, 0, 0), scale=0.85):
    """Place one subtle background Daven channel-PFP prop (never center-stage / main focus)."""
    if style == 'poster':
        return brand_poster(k, 'daven_mark_p', loc, rot=rot, w=1.4 * scale, h=1.6 * scale)
    if style == 'magazine':
        return brand_magazine(k, 'daven_mark_m', loc, rot=rot, scale=scale)
    if style == 'newspaper':
        return brand_newspaper(k, 'daven_mark_n', loc, rot=rot, scale=scale)
    if style == 'phone':
        return brand_phone(k, 'daven_mark_ph', loc, rot=rot, scale=scale)
    return brand_billboard(k, 'daven_mark_bb', loc, rot=rot, scale=scale)


def build_roblox_town(k, cx=0., cy=0., brand=True, tagline=''):
    """Full vibrant Roblox town: road + zebra crosswalks, sidewalks, streetlights, detailed shops,
    trees, colorful distant skyscrapers, and a rooftop channel-PFP billboard!
    Ideal for an elevated aerial pan on 'In this town...'."""
    M = lambda nm, rgb, r=.65: k['mat'](nm, rgb, r)
    box = k['box']; empty = k['empty']
    root = empty('rtown_root', (cx, cy, 0.))

    # Ground + asphalt road + lane dashes + zebra crosswalks
    box('rt_grass', (180, 180, .4), (0, 20, -.2), M('rt_grm', (.32, .68, .32), .85), parent=root)
    box('rt_road',  (15, 130, .08), (0, 15, .04), M('rt_rdm', (.18, .20, .23), .75), parent=root)
    box('rt_cross_rd', (90, 14, .08), (0, 24, .045), M('rt_crdm', (.18, .20, .23), .75), parent=root)
    wh = M('rt_wh', (.96, .96, .96), .6)
    yl = M('rt_yl', (.98, .82, .18), .6)
    for yd in range(-28, 64, 7):
        if 15 <= yd <= 33:
            continue
        box('rt_dash_%d' % yd, (.32, 3.2, .03), (0, yd, .09), yl, parent=root)
    # Zebra crosswalk stripes at Y=15.5 and Y=-6
    for cy_z in (-6.0, 15.5):
        for sx in (-5.0, -3.0, -1.0, 1.0, 3.0, 5.0):
            box('rt_zb_%d_%d' % (int(cy_z), int(sx)), (1.1, 2.6, .03), (sx, cy_z, .095), wh, parent=root)

    # Raised sidewalks on both sides
    swm = M('rt_sw', (.78, .78, .80), .75)
    for sx in (-1, 1):
        box('rt_sw1_%d' % sx, (6.5, 42, .22), (sx * 10.7, -5, .11), swm, parent=root)
        box('rt_sw2_%d' % sx, (6.5, 42, .22), (sx * 10.7, 52, .11), swm, parent=root)

    # Detailed 2-story Roblox shops with glass windows, awnings, doors & trims
    glass = M('rt_gl', (.52, .80, .96), .18)
    wood  = k['wood_mat']('rt_wd', (.52, .34, .18))
    dark  = M('rt_dk', (.16, .18, .22), .5)
    def shop(nm, x, y, rotz, body_c, trim_c, awn_c, h=11.0):
        e = empty(nm, (x, y, 0.), rot=(0, 0, rotz), parent=root)
        box(nm + '_b', (14, 12, h), (0, 0, h / 2), M(nm + '_bm', body_c, .7), parent=e)
        box(nm + '_tr', (14.6, 12.6, .8), (0, 0, h + .3), M(nm + '_tm', trim_c, .6), parent=e)
        box(nm + '_mid', (14.4, 12.4, .45), (0, 0, 5.2), M(nm + '_mm', trim_c, .6), parent=e)
        box(nm + '_awn', (10.5, 2.4, .45), (0, 6.6, 4.9), M(nm + '_am', awn_c, .45), rot=(18, 0, 0), parent=e)
        box(nm + '_dr', (2.8, .3, 4.4), (0, 6.02, 2.2), glass, parent=e)
        for wx in (-4.2, 4.2):
            box(nm + '_w1_%d' % int(wx), (3.0, .25, 2.6), (wx, 6.02, 2.7), glass, parent=e)
            box(nm + '_w2_%d' % int(wx), (3.0, .25, 2.6), (wx, 6.02, 7.8), glass, parent=e)
        box(nm + '_w2c', (3.0, .25, 2.6), (0, 6.02, 7.8), glass, parent=e)
        return e

    shop('sh_l1', -20, -10, -90, (.96, .88, .72), (.82, .36, .34), (.92, .22, .24), 11.0)
    shop('sh_l2', -20,   6, -90, (.72, .90, .86), (.22, .56, .58), (.98, .72, .20), 13.0)
    shop('sh_r1',  20, -10,  90, (.94, .82, .86), (.68, .32, .48), (.32, .62, .95), 12.0)
    shop('sh_r2',  20,   6,  90, (.98, .92, .76), (.84, .54, .22), (.88, .22, .26), 10.5)
    shop('sh_n1', -18,  38, 180, (.82, .86, .96), (.34, .44, .68), (.92, .38, .44), 14.0)
    shop('sh_n2',  18,  38, 180, (.86, .95, .82), (.34, .62, .38), (.96, .74, .22), 12.5)
    shop('sh_nc',   0,  42, 180, (.96, .90, .82), (.76, .34, .36), (.24, .58, .88), 11.5)

    # Subtle background Channel PFP Billboard tucked on the right-side rooftop (never center-stage)
    if brand:
        brand_billboard(k, 'rt_brand_bb', (cx + 18.0, cy + 38.0, 12.6), rot=(0, 0, -14), scale=0.95, tagline=tagline)

    # Streetlights + blocky trees along sidewalks
    warm = k['emit_mat']('rt_lmp', (1.0, .95, .75), 3.2)
    leaf = M('rt_lf', (.24, .66, .28), .8)
    for sx in (-1, 1):
        for ly in (-12, 2, 12):
            box('rt_lp_%d_%d' % (sx, ly), (.32, .32, 6.2), (sx * 8.2, ly, 3.1), dark, parent=root)
            box('rt_la_%d_%d' % (sx, ly), (1.6, .28, .28), (sx * 7.5, ly, 6.1), dark, parent=root)
            box('rt_lg_%d_%d' % (sx, ly), (.85, .55, .35), (sx * 6.9, ly, 5.95), warm, parent=root)
        for ty in (-18, -3, 10):
            box('rt_tr_%d_%d' % (sx, ty), (.7, .7, 3.2), (sx * 11.5, ty, 1.6), wood, parent=root)
            box('rt_tl_%d_%d' % (sx, ty), (3.0, 3.0, 2.8), (sx * 11.5, ty, 4.2), leaf, parent=root)

    # Colorful Distant Roblox City Skyline (just like Tiny Town / Hospital references!)
    skyline = [
        (-42, 68, 14, 14, 42, (.38, .66, .96)),
        (-22, 74, 15, 14, 54, (.72, .38, .88)),
        ( -4, 78, 14, 14, 62, (.94, .78, .28)),
        ( 16, 75, 16, 14, 48, (.28, .74, .88)),
        ( 36, 70, 14, 14, 38, (.92, .44, .52)),
        (-58, 56, 14, 14, 32, (.46, .80, .58)),
        ( 54, 58, 14, 14, 36, (.56, .52, .94)),
    ]
    for idx, (tx, ty, tw, td, th, tc) in enumerate(skyline):
        box('rt_sky_%d' % idx, (tw, td, th), (tx, ty, th / 2), M('rt_skm_%d' % idx, tc, .55), parent=root)
        # Window bands
        for wz in range(6, int(th) - 3, 5):
            box('rt_skw_%d_%d' % (idx, wz), (tw + .25, td + .25, 1.6), (tx, ty, wz), glass, parent=root)
    return root


def build_roblox_school_ext(k, cx=0., cy=0., brand=True):
    """Classic Roblox High School exterior: tan facade, white cornices, central clock face,
    double doors, entry steps, parking lot with zebra crosswalk & blocky cars."""
    M = lambda nm, rgb, r=.65: k['mat'](nm, rgb, r)
    box = k['box']; empty = k['empty']
    root = empty('rsch_ext_root', (cx, cy, 0.))

    box('rse_lot', (70, 50, .3), (0, -8, -.15), M('rse_asp', (.16, .18, .22), .8), parent=root)
    box('rse_grass', (120, 90, .2), (0, 16, -.22), M('rse_gr', (.30, .70, .30), .85), parent=root)
    tan  = M('rse_tan', (.86, .64, .40), .75)
    trim = M('rse_trm', (.94, .92, .80), .65)
    gl   = M('rse_gl',  (.46, .78, .98), .2)
    wh   = M('rse_wh',  (.96, .96, .96), .5)
    dk   = M('rse_dk',  (.14, .16, .18), .5)

    # Main school building + roof cornice + belt course
    box('rse_main', (34, 14, 13), (0, 10, 6.5), tan, parent=root)
    box('rse_top',  (35, 14.8, .9), (0, 10, 13.3), trim, parent=root)
    box('rse_mid',  (34.6, 14.4, .65), (0, 10, 6.6), trim, parent=root)
    box('rse_base', (34.6, 14.4, .75), (0, 10, .38), trim, parent=root)
    # Entry stairs + double glass doors
    box('rse_st1', (8.0, 2.6, .45), (0, 2.0, .22), wh, parent=root)
    box('rse_st2', (7.2, 1.8, .45), (0, 2.4, .65), wh, parent=root)
    box('rse_drf', (4.8, .4, 5.2), (0, 2.95, 3.3), trim, parent=root)
    box('rse_drg', (4.2, .45, 4.6), (0, 2.92, 3.2), gl, parent=root)
    # Windows across facade
    for wx in (-12, -6.5, 6.5, 12):
        box('rse_w1_%d' % int(wx), (3.0, .35, 3.0), (wx, 2.95, 3.4), gl, parent=root)
        box('rse_w2_%d' % int(wx), (3.0, .35, 3.0), (wx, 2.95, 9.8), gl, parent=root)
    # Big Round School Clock above entrance
    me = k['mesh_cyl'](24); me.materials.append(None)
    k['obj']('rse_clk_r', me, (0, 2.9, 9.8), (2.2, 2.2, .35), (90, 0, 0), dk, parent=root)
    k['obj']('rse_clk_f', me, (0, 2.78, 9.8), (1.9, 1.9, .35), (90, 0, 0), wh, parent=root)
    box('rse_ch1', (.16, .16, 1.3), (0, 2.55, 10.35), dk, parent=root)
    box('rse_ch2', (.95, .16, .16), (.42, 2.55, 9.8), dk, parent=root)
    lbl = k['label']('HIGH SCHOOL', (0, 2.55, 12.1), .75, (.18, .20, .24), (90, 0, 0))
    lbl.parent = root
    # Zebra crosswalk + 2 blocky parked cars
    for zy in (-12, -10, -8, -6, -4, -2):
        box('rse_zb_%d' % zy, (3.6, 1.0, .04), (0, zy, .03), wh, parent=root)
    for cx_c, col_c in ((-11, (.96, .82, .16)), (10, (.22, .76, .34))):
        box('rse_cb_%d' % cx_c, (3.2, 6.0, 1.6), (cx_c, -6, 1.0), M('rse_cm_%d' % cx_c, col_c, .35), parent=root)
        box('rse_ct_%d' % cx_c, (2.8, 3.2, 1.2), (cx_c, -6.2, 2.2), gl, parent=root)
    if brand:
        brand_poster(k, 'rse_brand_p', (cx - 4.2, cy + 2.85, 3.8), w=1.7, h=2.0)
    return root


def build_roblox_hospital_ext(k, cx=0., cy=0., brand=True):
    """Classic Roblox Hospital exterior: red brick facade, white canopy portico,
    brick columns, '+ HOSPITAL +' sign, wide glass lobby, colorful city skyline behind."""
    M = lambda nm, rgb, r=.65: k['mat'](nm, rgb, r)
    box = k['box']; empty = k['empty']
    root = empty('rhosp_ext_root', (cx, cy, 0.))

    box('rhe_rd', (90, 30, .3), (0, -14, -.15), M('rhe_rdm', (.16, .26, .38), .75), parent=root)
    box('rhe_sw', (90, 12, .36), (0, 2, -.08), M('rhe_swm', (.86, .86, .88), .75), parent=root)
    brick = M('rhe_brk', (.66, .24, .22), .82)
    wh    = M('rhe_wh',  (.96, .96, .97), .5)
    gl    = M('rhe_gl',  (.62, .86, .98), .18)
    red   = M('rhe_red', (.88, .12, .14), .4)
    gr    = M('rhe_gr',  (.76, .78, .82), .55)

    # Main brick hospital building + wide windows
    box('rhe_main', (38, 16, 9.5), (0, 12, 4.75), brick, parent=root)
    box('rhe_win_l', (11, .35, 3.8), (-11.5, 3.9, 4.8), gl, parent=root)
    box('rhe_win_r', (11, .35, 3.8), ( 11.5, 3.9, 4.8), gl, parent=root)
    box('rhe_lobby', (9.5, .4, 5.8), (0, 3.9, 3.0), gl, parent=root)
    # White canopy + 4 brick pillars
    box('rhe_canopy', (13.5, 5.2, 1.1), (0, 1.6, 6.2), wh, parent=root)
    for px in (-5.6, -2.6, 2.6, 5.6):
        box('rhe_pil_%d' % int(px * 10), (1.1, 1.1, 5.6), (px, -0.4, 2.8), M('rhe_pb', (.86, .48, .48), .8), parent=root)
    # Hospital Sign Board + Red Crosses
    box('rhe_sign', (10.5, .5, 3.2), (0, 2.6, 8.6), gr, parent=root)
    lbl = k['label']('HOSPITAL', (0, 2.28, 8.6), 1.15, (.12, .28, .62), (90, 0, 0))
    lbl.parent = root
    for rx in (-4.2, 4.2):
        box('rhe_crh_%d' % int(rx), (1.3, .2, .42), (rx, 2.30, 8.6), red, parent=root)
        box('rhe_crv_%d' % int(rx), (.42, .2, 1.3), (rx, 2.30, 8.6), red, parent=root)
    # Colorful skyline towers behind hospital
    for idx, (tx, ty, tw, th, tc) in enumerate([
        (-18, 38, 8, 36, (.76, .28, .86)),
        ( -8, 42, 6, 22, (.94, .88, .22)),
        ( 12, 40, 9, 26, (.24, .68, .92)),
        ( 24, 36, 8, 34, (.58, .24, .88)),
    ]):
        box('rhe_tw_%d' % idx, (tw, tw, th), (tx, ty, th / 2), M('rhe_twm_%d' % idx, tc, .5), parent=root)
    if brand:
        brand_billboard(k, 'rhe_brand_bb', (cx + 15.0, cy + 12.0, 9.5), scale=1.0)
    return root


def build_school_locker_hallway(k, cx=0., cy=0., brand=True):
    """Dressed Roblox School Locker Hallway (inspired by ref-4): rows of teal lockers on both walls,
    glowing overhead ceiling light strips, tiled floor, end doorway, and Channel PFP poster."""
    M = lambda nm, rgb, r=.65: k['mat'](nm, rgb, r)
    box = k['box']; empty = k['empty']
    root = empty('slh_root', (cx, cy, 0.))

    W, L, H = 12.0, 44.0, 9.5
    box('slh_flr',  (W, L, .3), (0, 0, -.15), k['checker_mat']('slh_tile', (.86, .84, .80), (.78, .76, .72), 2.2, .45), parent=root)
    box('slh_ceil', (W, L, .3), (0, 0, H), M('slh_cm', (.94, .94, .95), .6), parent=root)
    wall = M('slh_wm', (.90, .92, .94), .7)
    box('slh_wl', (.4, L, H), (-W / 2, 0, H / 2), wall, parent=root)
    box('slh_wr', (.4, L, H), ( W / 2, 0, H / 2), wall, parent=root)
    box('slh_wn', (W, .4, H), (0,  L / 2, H / 2), wall, parent=root)
    box('slh_ws', (W, .4, H), (0, -L / 2, H / 2), wall, parent=root)
    # Bright backlit exit double-doors at far +Y end
    box('slh_df', (4.8, .35, 6.2), (0, L / 2 - .25, 3.1), M('slh_dfm', (.24, .34, .42), .5), parent=root)
    box('slh_dg', (4.0, .40, 5.4), (0, L / 2 - .28, 3.0), k['emit_mat']('slh_exitg', (1.0, .98, .92), 2.8), parent=root)
    # Rows of teal lockers on BOTH walls
    lkr = M('slh_lkr', (.16, .42, .48), .45)
    lkr_d = M('slh_lkd', (.10, .28, .34), .55)
    for sx in (-1, 1):
        for ly in range(-18, 19, 2):
            box('slh_lk_%d_%d' % (sx, ly), (1.3, 1.85, 5.6), (sx * (W / 2 - .85), ly, 2.8), lkr, parent=root)
            box('slh_lv_%d_%d' % (sx, ly), (.08, 1.1, .55), (sx * (W / 2 - 1.52), ly, 4.6), lkr_d, parent=root)
    # Glowing fluorescent ceiling light strips
    fl_m = k['emit_mat']('slh_fl', (1.0, .99, .95), 4.0)
    for ly in (-14, -6, 2, 10, 18):
        box('slh_lt_%d' % ly, (3.2, 1.2, .18), (0, ly, H - .22), fl_m, parent=root)
    if brand:
        brand_poster(k, 'slh_brand_p', (cx - W / 2 + 1.55, cy + 4.0, 6.9), rot=(0, 0, -90), w=1.6, h=1.8)
    k['light']('slh_l1', 'AREA', (cx, cy - 6, H - .8), 1800, (1.0, .98, .95), 14.)
    k['light']('slh_l2', 'AREA', (cx, cy + 10, H - .8), 1800, (1.0, .98, .95), 14.)
    return root


def build_cozy_shop_interior(k, cx=0., cy=0., brand=True):
    """Warm golden-lit shop interior (inspired by ref-1): wood counter with brass bell,
    stocked wall shelves with colorful boxes/jars, hanging warm lamps, Channel PFP poster."""
    M = lambda nm, rgb, r=.65: k['mat'](nm, rgb, r)
    box = k['box']; empty = k['empty']
    root = empty('csh_root', (cx, cy, 0.))

    W, D, H = 20.0, 18.0, 10.5
    wood = k['wood_mat']('csh_wd', (.52, .32, .16))
    wdk  = k['wood_mat']('csh_wdk', (.32, .18, .09))
    wall = M('csh_wm', (.88, .76, .58), .8)
    box('csh_flr',  (W, D, .3), (0, 0, -.15), wood, parent=root)
    box('csh_ceil', (W, D, .3), (0, 0, H), wdk, parent=root)
    box('csh_wn', (W, .4, H), (0,  D / 2, H / 2), wall, parent=root)
    box('csh_ws', (W, .4, H), (0, -D / 2, H / 2), wall, parent=root)
    box('csh_ww', (.4, D, H), (-W / 2, 0, H / 2), wall, parent=root)
    box('csh_we', (.4, D, H), ( W / 2, 0, H / 2), wall, parent=root)
    # Wooden service counter + brass service bell
    box('csh_cnt', (10.5, 2.2, 2.7), (0, 1.8, 1.35), wdk, parent=root)
    box('csh_ctop',(11.0, 2.5, .25), (0, 1.8, 2.78), wood, parent=root)
    me = k['mesh_cyl'](16); me.materials.append(None)
    k['obj']('csh_bell', me, (-1.8, 1.6, 3.05), (.35, .35, .28), (0, 0, 0), k['mat']('csh_br', (.92, .74, .22), .25, .85), parent=root)
    # Back shelves stocked with colorful jars & boxes
    box('csh_shb', (11.5, .8, 7.6), (0, D / 2 - .7, 3.8), wdk, parent=root)
    cols = [(.92, .26, .24), (.98, .78, .20), (.32, .72, .92), (.42, .82, .44), (.94, .52, .72), (.96, .94, .88)]
    rr = random.Random(42)
    for sz in (2.2, 4.0, 5.8):
        box('csh_pl_%d' % int(sz * 10), (11.2, 1.0, .20), (0, D / 2 - .9, sz), wood, parent=root)
        for sx in (-4.4, -3.0, -1.6, -0.2, 1.2, 2.6, 4.0):
            ic = cols[rr.randint(0, len(cols) - 1)]
            ih = rr.uniform(.75, 1.25)
            box('csh_it_%d_%d' % (int(sz * 10), int(sx * 10)), (.85, .65, ih), (sx, D / 2 - 1.0, sz + .1 + ih / 2), M('csh_ic_%d_%d' % (int(sz * 10), int(sx * 10)), ic, .45), parent=root)
    # Warm glowing hanging lamps
    warm = k['emit_mat']('csh_lg', (1.0, .86, .52), 4.5)
    for lx in (-4.5, 0., 4.5):
        box('csh_lp_%d' % int(lx), (.12, .12, 2.0), (lx, 2.0, H - 1.0), wdk, parent=root)
        box('csh_lb_%d' % int(lx), (1.0, 1.0, .65), (lx, 2.0, H - 2.1), warm, parent=root)
    if brand:
        brand_poster(k, 'csh_brand_p', (cx - 7.6, cy + D / 2 - .35, 5.4), w=2.0, h=2.3)
    k['light']('csh_w1', 'AREA', (cx, cy + 1.5, H - 1.2), 2200, (1.0, .86, .62), 12.)
    k['light']('csh_w2', 'AREA', (cx, cy - 3.5, 6.5), 900, (1.0, .92, .78), 10., (45, 0, 0))
    return root


# ==============================================================================
# Next-Gen V2 Modules (Procedural PBR Shaders, Viral Sky+Lighting, V2 Sets, DOF)
# ==============================================================================
import sys as _sys
_ENGINE_DIR = os.path.dirname(os.path.abspath(__file__))
if _ENGINE_DIR not in _sys.path:
    _sys.path.insert(0, _ENGINE_DIR)

import materials_v2
import lighting_v2
import sets_v2
import camera_v2

from lighting_v2 import apply_viral_world, apply_viral_color_grade, apply_cam_dof, disable_cam_dof
from sets_v2 import build_town_street_v2, build_school_hallway_v2
from camera_v2 import aim_cam, bake_shot, ease_io, ease_out


def build_town_v2_native(col, loc=(0, 0, 0)):
    """Build the upgraded procedural V2 Town Street scaled to native anim_kit.py (scale=1.0) characters."""
    before = set(bpy.data.objects)
    anchors = build_town_street_v2(col)
    root = bpy.data.objects.new('V2Town_NativeRoot', None)
    col.objects.link(root)
    for o in bpy.data.objects:
        if o not in before and o != root and o.parent is None:
            o.parent = root
    S = 2.3
    root.scale = (S, S, S)
    root.location = loc
    return {k: (v[0] * S + loc[0], v[1] * S + loc[1], v[2] * S + loc[2]) for k, v in anchors.items()}


def build_school_v2_native(col, loc=(140, 0, 0)):
    """Build the upgraded procedural V2 School Hallway scaled to native anim_kit.py (scale=1.0) characters."""
    before = set(bpy.data.objects)
    anchors = build_school_hallway_v2(col, offset=(0.0, 0.0, 0.0))
    root = bpy.data.objects.new('V2School_NativeRoot', None)
    col.objects.link(root)
    for o in bpy.data.objects:
        if o not in before and o != root and o.parent is None:
            o.parent = root
    S = 2.3
    root.scale = (S, S, S)
    root.location = loc
    return {k: (v[0] * S + loc[0], v[1] * S + loc[1], v[2] * S + loc[2]) for k, v in anchors.items()}


# ==============================================================================
# Roblox-Proportioned Procedural World Builders (Brookhaven / Bloxburg Scale)
# Native anim_kit.py avatar = ~7.0 BU (~5.5 Roblox studs -> ~1.27 BU / stud)
# ==============================================================================

def build_town_square(k, loc=(0.0, 0.0, 0.0), brand=True):
    """Civic-proportioned Roblox Town Square: Clocktower Town Hall focal point,
    cobblestone plaza, central stone fountain, 2-story recessed storefronts, lamps & benches."""
    ox, oy, oz = loc
    root = k['empty']('TownSquare_Root', (ox, oy, oz))
    box = k['box']; M = k['mat']

    cobble = materials_v2.mat_cobble('ts_cobble')
    grass  = materials_v2.mat_grass_rich('ts_grass')
    brick  = materials_v2.mat_brick('ts_brick', (.66, .28, .22))
    brick2 = materials_v2.mat_brick('ts_brick2', (.26, .42, .62))
    wood   = materials_v2.mat_wood_planks('ts_wood', (.46, .28, .15))
    glass  = materials_v2.mat_window_glass('ts_glass')
    stone  = M('ts_stone', (.78, .77, .74), .75)
    cream  = M('ts_cream', (.93, .90, .83), .68)
    slate  = M('ts_slate', (.20, .23, .28), .55)
    gold   = M('ts_gold', (.92, .75, .24), .28, .75)
    water  = M('ts_water', (.18, .66, .92), .12, .05)
    lamp_e = k['emit_mat']('ts_lamp_e', (1.0, .90, .65), 4.0)

    # Ground lawn + wide cobblestone plaza
    box('ts_lawn', (220, 220, .4), (0, 0, -.22), grass, parent=root)
    box('ts_plaza', (64, 54, .18), (0, 0, .09), cobble, parent=root)

    # Central stone fountain (focal point in plaza center)
    box('ts_fnt_b', (9.5, 9.5, 1.2), (0, 0, .6), stone, parent=root)
    box('ts_fnt_w', (8.2, 8.2, .9), (0, 0, .9), water, parent=root)
    box('ts_fnt_p', (2.2, 2.2, 4.4), (0, 0, 2.2), stone, parent=root)
    box('ts_fnt_t', (4.4, 4.4, .55), (0, 0, 4.2), stone, parent=root)

    # Grand Clocktower Town Hall at North end (+Y = 28), ~1.8x taller than flanking shops
    ty = 29.0
    box('ts_th_base', (28, 16, 1.0), (0, ty, .5), stone, parent=root)
    box('ts_th_body', (26, 14, 17.0), (0, ty, 9.5), cream, parent=root)
    box('ts_th_corn', (27.4, 15.4, 1.2), (0, ty, 18.4), stone, parent=root)
    box('ts_th_roof', (26.6, 14.6, 2.4), (0, ty, 20.2), slate, parent=root)
    # Recessed grand doorway + portico columns
    box('ts_th_door', (5.4, .6, 8.0), (0, ty - 6.8, 5.0), wood, parent=root)
    for cx in (-9.5, -5.2, 5.2, 9.5):
        box(f'ts_th_col_{int(cx*10)}', (1.3, 1.3, 16.5), (cx, ty - 7.6, 9.2), stone, parent=root)
        # Recessed upper windows (0.35 BU depth)
        box(f'ts_th_win_{int(cx*10)}', (3.2, .35, 4.4), (cx, ty - 6.95, 13.0), glass, parent=root)
        box(f'ts_th_sil_{int(cx*10)}', (3.6, .55, .35), (cx, ty - 7.15, 10.7), stone, parent=root)
    # Clocktower spire (reaches Z = 34 BU)
    box('ts_clk_shaft', (8.4, 8.4, 12.0), (0, ty, 26.0), cream, parent=root)
    box('ts_clk_face', (5.0, .4, 5.0), (0, ty - 4.25, 27.6), M('ts_clk_w', (.97, .97, .95), .4), parent=root)
    box('ts_clk_rim', (5.5, .3, 5.5), (0, ty - 4.18, 27.6), gold, parent=root)
    box('ts_clk_h1', (.28, .2, 1.8), (0, ty - 4.48, 28.3), slate, parent=root)
    box('ts_clk_h2', (1.5, .2, .28), (.65, ty - 4.48, 27.6), slate, parent=root)
    box('ts_clk_cap', (9.2, 9.2, 2.6), (0, ty, 33.2), slate, parent=root)

    # Flanking 2-story recessed storefronts (18 BU tall) on West (-X) and East (+X)
    for side, s_mat in ((-1, brick), (1, brick2)):
        sx = side * 34.0
        for sy in (-12.0, 8.0):
            tag = f'ts_sh_{side}_{int(sy)}'
            box(tag + '_b', (14, 17, 17.5), (sx, sy, 8.75), s_mat, parent=root)
            box(tag + '_t', (14.8, 17.8, 1.1), (sx, sy, 18.0), stone, parent=root)
            # Recessed shopfront window + awning
            face_x = sx - side * 7.05
            box(tag + '_w1', (.35, 9.0, 5.2), (face_x, sy, 4.2), glass, parent=root)
            box(tag + '_awn', (2.6, 10.0, .5), (face_x - side * 1.2, sy, 7.6), gold if side < 0 else cream, parent=root)
            box(tag + '_w2', (.35, 3.6, 3.8), (face_x, sy - 3.2, 12.6), glass, parent=root)
            box(tag + '_w3', (.35, 3.6, 3.8), (face_x, sy + 3.2, 12.6), glass, parent=root)

    # Lamp posts & benches around the square
    for lx in (-16.0, 16.0):
        for ly in (-14.0, 14.0):
            box(f'ts_lp_{int(lx)}_{int(ly)}', (.45, .45, 9.5), (lx, ly, 4.75), slate, parent=root)
            box(f'ts_lb_{int(lx)}_{int(ly)}', (1.2, 1.2, 1.3), (lx, ly, 10.1), lamp_e, parent=root)
    for bx in (-11.0, 11.0):
        box(f'ts_bn_s_{int(bx)}', (4.8, 1.4, .35), (bx, -9.5, 1.4), wood, parent=root)
        box(f'ts_bn_b_{int(bx)}', (4.8, .3, 1.6), (bx, -10.1, 2.2), wood, parent=root)

    if brand:
        # Subtle grounded wooden noticeboard with channel PFP (zero text)
        nx, ny = -20.5, 16.5
        box('ts_nb_p1', (.28, .28, 4.6), (nx - 1.5, ny, 2.3), wood, parent=root)
        box('ts_nb_p2', (.28, .28, 4.6), (nx + 1.5, ny, 2.3), wood, parent=root)
        box('ts_nb_bk', (3.6, .22, 2.8), (nx, ny, 3.6), wood, parent=root)
        pm = img_mat('ts_nb_pfp', PFP_PATH, rough=0.45, emit=0.05)
        uv_quad('ts_nb_im', 2.2, 2.2, (nx, ny - .15, 3.6), pm, rot=(0, 0, 0), parent=root, col=k['COL'])

    return {'center': (ox, oy, oz), 'town_hall': (ox, oy + ty - 10.0, oz), 'fountain': (ox, oy - 7.5, oz)}


def build_mansion_row(k, loc=(0.0, 0.0, 0.0), brand=True):
    """Luxury Roblox Mansion Row (Brookhaven/Bloxburg proportions):
    Cantilevered Modern Glass & Pool Mansion, Grand Columned Estate, Victorian Navy Mansion, wide road."""
    ox, oy, oz = loc
    root = k['empty']('MansionRow_Root', (ox, oy, oz))
    box = k['box']; M = k['mat']

    grass  = materials_v2.mat_grass_rich('mr_grass')
    asph   = materials_v2.mat_asphalt('mr_asph')
    glass  = materials_v2.mat_window_glass('mr_glass')
    stucco = M('mr_stucco', (.94, .95, .96), .45)
    charc  = M('mr_charc', (.16, .18, .22), .40)
    trim   = M('mr_trim', (.86, .88, .90), .50)
    cream  = M('mr_cream', (.94, .90, .82), .60)
    navy   = M('mr_navy', (.18, .26, .42), .55)
    pool_w = M('mr_pool', (.12, .72, .96), .10)
    road_w = M('mr_line', (.95, .95, .95), .65)
    wood   = materials_v2.mat_wood_planks('mr_wood', (.48, .30, .16))
    leaf   = M('mr_leaf', (.22, .56, .20), .75)

    # Lawn, wide 18-BU asphalt road, sidewalks & crosswalk
    box('mr_lawn', (260, 220, .4), (0, 20, -.22), grass, parent=root)
    box('mr_road', (240, 18.0, .12), (0, -14.0, .06), asph, parent=root)
    box('mr_sw_n', (240, 4.2, .22), (0, -2.9, .11), trim, parent=root)
    box('mr_sw_s', (240, 4.2, .22), (0, -25.1, .11), trim, parent=root)
    for cx in range(-90, 95, 16):
        box(f'mr_dash_{cx}', (6.0, .45, .04), (cx, -14.0, .14), road_w, parent=root)
    for cy in (-20, -17, -14, -11, -8):
        box(f'mr_cw_{cy}', (4.2, 1.3, .04), (0, cy, .14), road_w, parent=root)

    # 1) Modern Glass & Infinity Pool Cantilevered Mansion (center X = 0, Y = 22)
    mx, my = 0.0, 22.0
    box('mr_m1_pad', (34, 24, .35), (mx, my - 2, .18), trim, parent=root)
    box('mr_m1_f1', (28, 16, 11.5), (mx, my, 6.0), stucco, parent=root)
    # Recessed floor-to-ceiling glass + thin aluminum mullions
    box('mr_m1_g1', (16, .35, 9.6), (mx + 3.5, my - 7.85, 5.4), glass, parent=root)
    for gx in (-4.5, -.5, 3.5, 7.5, 11.5):
        box(f'mr_m1_mu_{int(gx*10)}', (.3, .55, 9.8), (mx + gx, my - 8.0, 5.4), charc, parent=root)
    # Cantilevered 2nd floor protruding 5.5 BU forward
    box('mr_m1_f2', (32, 20, 10.5), (mx - 2.0, my - 2.0, 17.0), stucco, parent=root)
    box('mr_m1_ov', (33.5, 21.5, 1.1), (mx - 2.0, my - 2.0, 22.6), charc, parent=root)
    box('mr_m1_g2', (24, .35, 8.2), (mx - 2.0, my - 11.85, 16.8), glass, parent=root)
    box('mr_m1_bal', (25, .25, 2.2), (mx - 2.0, my - 12.2, 12.9), glass, parent=root)
    # Front infinity pool + concrete stepping stones
    box('mr_m1_pool', (15.0, 7.0, .4), (mx + 5.0, my - 13.5, .25), pool_w, parent=root)
    for sy in (-16.5, -13.5, -10.5):
        box(f'mr_m1_st_{int(sy*10)}', (4.4, 1.8, .26), (mx - 8.0, my + sy, .15), trim, parent=root)

    # 2) Grand Columned Estate Manor (left X = -48, Y = 24)
    ex, ey = -48.0, 24.0
    box('mr_m2_b', (34, 18, 19.0), (ex, ey, 9.5), cream, parent=root)
    box('mr_m2_r', (35.5, 19.5, 2.2), (ex, ey, 20.1), charc, parent=root)
    for cx in (-11, -5, 5, 11):
        box(f'mr_m2_c_{cx}', (1.3, 1.3, 18.5), (ex + cx, ey - 9.4, 9.25), trim, parent=root)
    box('mr_m2_g', (22, .35, 13.0), (ex, ey - 8.85, 9.0), glass, parent=root)

    # 3) Victorian Navy Mansion (right X = 48, Y = 24)
    vx, vy = 48.0, 24.0
    box('mr_m3_b', (30, 18, 18.0), (vx, vy, 9.0), navy, parent=root)
    box('mr_m3_t', (10, 10, 25.0), (vx - 11, vy - 2, 12.5), navy, parent=root)
    box('mr_m3_tr', (11, 11, 2.2), (vx - 11, vy - 2, 26.0), charc, parent=root)
    box('mr_m3_g', (18, .35, 11.5), (vx + 2, vy - 8.85, 8.5), glass, parent=root)

    # Manicured trees along the lawns
    for tx in (-24, 24, -72, 72):
        box(f'mr_tr_{tx}', (1.3, 1.3, 5.5), (tx, 8.0, 2.75), wood, parent=root)
        box(f'mr_lf_{tx}', (6.2, 6.2, 5.5), (tx, 8.0, 7.6), leaf, parent=root)

    if brand:
        nx, ny = -17.5, 2.5
        box('mr_nb_p1', (.26, .26, 4.2), (nx - 1.4, ny, 2.1), wood, parent=root)
        box('mr_nb_p2', (.26, .26, 4.2), (nx + 1.4, ny, 2.1), wood, parent=root)
        box('mr_nb_bk', (3.4, .22, 2.6), (nx, ny, 3.4), wood, parent=root)
        pm = img_mat('mr_nb_pfp', PFP_PATH, rough=0.45, emit=0.05)
        uv_quad('mr_nb_im', 2.0, 2.0, (nx, ny - .15, 3.4), pm, rot=(0, 0, 0), parent=root, col=k['COL'])

    return {'sidewalk': (ox, oy - 2.9, oz), 'road': (ox, oy - 14.0, oz), 'modern_mansion': (ox, oy + 6.0, oz)}


def build_cozy_interior(k, loc=(0.0, 0.0, 0.0), w=24.0, d=20.0, h=11.5, brand=True):
    """Warm Roblox residential dining/living interior (~9 studs ceiling) with wainscot trim,
    recessed daylight window, wood dining table, chairs, rug, and pendant lamp."""
    ox, oy, oz = loc
    root = k['empty']('CozyInterior_Root', (ox, oy, oz))
    box = k['box']; M = k['mat']

    wood  = materials_v2.mat_wood_planks('ci_wood', (.50, .32, .18))
    wdk   = materials_v2.mat_wood_planks('ci_wdk', (.30, .18, .10))
    wall  = M('ci_wall', (.94, .91, .84), .75)
    wain  = M('ci_wain', (.84, .80, .72), .65)
    ceil  = M('ci_ceil', (.96, .95, .92), .80)
    rug   = M('ci_rug', (.68, .26, .22), .90)
    glass = materials_v2.mat_window_glass('ci_glass')
    sky_e = k['emit_mat']('ci_sky', (.68, .86, 1.0), 1.8)
    lamp_e = k['emit_mat']('ci_lamp', (1.0, .88, .62), 4.5)

    # Floor, ceiling, 4 walls + wainscot lower trim
    box('ci_flr', (w, d, .3), (0, 0, -.15), wood, parent=root)
    box('ci_ceil', (w, d, .3), (0, 0, h), ceil, parent=root)
    box('ci_wn', (w, .5, h), (0,  d / 2, h / 2), wall, parent=root)
    box('ci_ws', (w, .5, h), (0, -d / 2, h / 2), wall, parent=root)
    box('ci_ww', (.5, d, h), (-w / 2, 0, h / 2), wall, parent=root)
    box('ci_we', (.5, d, h), ( w / 2, 0, h / 2), wall, parent=root)
    box('ci_wain_n', (w - .5, .18, 3.6), (0, d / 2 - .28, 1.8), wain, parent=root)
    box('ci_wain_w', (.18, d - .5, 3.6), (-w / 2 + .28, 0, 1.8), wain, parent=root)
    box('ci_wain_e', (.18, d - .5, 3.6), ( w / 2 - .28, 0, 1.8), wain, parent=root)

    # Recessed daylight window on back wall (+Y)
    box('ci_win_sky', (6.4, .12, 4.6), (0, d / 2 - .22, 6.6), sky_e, parent=root)
    box('ci_win_gl',  (6.4, .08, 4.6), (0, d / 2 - .30, 6.6), glass, parent=root)
    box('ci_win_f1',  (6.8, .35, .30), (0, d / 2 - .35, 8.95), wdk, parent=root)
    box('ci_win_f2',  (6.8, .45, .35), (0, d / 2 - .38, 4.25), wdk, parent=root)
    box('ci_win_m1',  (.22, .35, 4.6), (0, d / 2 - .35, 6.6), wdk, parent=root)

    # Rug + central wood dining table + 4 chairs
    box('ci_rug', (11.5, 8.5, .06), (0, 0, .03), rug, parent=root)
    box('ci_tbl_top', (7.6, 4.4, .32), (0, 0, 2.85), wdk, parent=root)
    for lx in (-3.3, 3.3):
        for ly in (-1.8, 1.8):
            box(f'ci_leg_{int(lx*10)}_{int(ly*10)}', (.32, .32, 2.7), (lx, ly, 1.35), wdk, parent=root)
    for cx, cy, rot_z in ((-2.0, 2.8, 0), (2.0, 2.8, 0), (-2.0, -2.8, 180), (2.0, -2.8, 180)):
        ch = k['empty'](f'ci_ch_{int(cx)}_{int(cy)}', (cx, cy, 0), rot=(0, 0, rot_z), parent=root)
        box(f'ci_chs_{int(cx)}_{int(cy)}', (1.7, 1.7, .24), (0, 0, 1.6), wood, parent=ch)
        box(f'ci_chb_{int(cx)}_{int(cy)}', (1.7, .22, 2.2), (0, .75, 2.7), wood, parent=ch)
        for jx in (-.7, .7):
            for jy in (-.7, .7):
                box(f'ci_chl_{int(cx)}_{int(cy)}_{int(jx*10)}_{int(jy*10)}', (.2, .2, 1.5), (jx, jy, .75), wdk, parent=ch)

    # Warm pendant lamp + area lights
    box('ci_cord', (.12, .12, 2.4), (0, 0, h - 1.2), wdk, parent=root)
    box('ci_shade', (1.6, 1.6, .8), (0, 0, h - 2.5), lamp_e, parent=root)
    k['light']('ci_l1', 'AREA', (ox, oy, oz + h - 1.8), 1800, (1.0, .90, .72), 10.0)
    k['light']('ci_l2', 'AREA', (ox, oy - 4.0, oz + 6.5), 700, (1.0, .95, .86), 8.0, (45, 0, 0))

    if brand:
        brand_poster(k, 'ci_brand_p', (ox - 7.5, oy + d / 2 - .34, 6.2), w=1.9, h=2.1)

    return {'table': (ox, oy, oz), 'window': (ox, oy + d / 2 - 2.0, oz)}




