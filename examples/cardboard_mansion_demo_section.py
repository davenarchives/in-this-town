# ===================================================== VIDEO SECTION: BOXDEMO — 7.89s Website Demo!
# 3 Reference-Accurate Roblox Mansions (Modern Glass/Pool, Grand White Estate, Victorian Navy)
# + 100% V1 Characters (scale=1.0), Natural V1 Colors & Original Faces, ZERO floating 3D text!
import sys
if os.path.join(HERE, 'engine') not in sys.path:
    sys.path.insert(0, os.path.join(HERE, 'engine'))
import studio_sets as SS
import materials_v2 as M2

VDIR = os.path.join(HERE, 'videos', VNAME)
os.makedirs(VDIR, exist_ok=True)
RUNMODE = 'stills'; RROUND = 'r3'; ONLY = None
try:
    _m = open(os.path.join(VDIR, VNAME + '_mode.txt')).read().strip().split(':')
    RUNMODE = _m[0]; RROUND = _m[1] if len(_m) > 1 else 'r3'
    ONLY = set(_m[2].split(',')) if len(_m) > 2 and _m[2] else None
except Exception: pass
log('RUNMODE', RUNMODE, RROUND, 'VDIR', VDIR)

K = dict(box=box, empty=empty, mat=mat, wood_mat=wood_mat, checker_mat=checker_mat,
         emit_mat=emit_mat, label=label, obj=obj, mesh_cyl=mesh_cyl, light=light, COL=COL)

# ===================================================== MATERIALS (V2 PROCEDURAL TEXTURES + REFLECTIVE GLASS)
ASPHALT = M2.mat_asphalt('bd_asph', color=(0.14, 0.15, 0.18), scale=4.0)
GRASS   = M2.mat_grass_rich('bd_grass', c1=(0.14, 0.42, 0.10), c2=(0.24, 0.56, 0.14), scale=2.0)
PAVER   = M2.mat_cobble('bd_sw', c1=(0.62, 0.64, 0.68), c2=(0.50, 0.52, 0.56), scale=1.6, rough=0.72)
STUCCOW = mat('bd_stucw', (.94, .94, .93), .55)
CREAMM  = mat('bd_cr',    (.93, .91, .85), .58)
CONCDRK = M2.mat_asphalt('bd_cdrk', color=(0.26, 0.27, 0.29), scale=2.2, rough=0.78)
SOFFIT  = M2.mat_wood_planks('bd_sof', c1=(0.22, 0.11, 0.05), c2=(0.14, 0.07, 0.03), scale=2.0, rough=0.55)
NAVYM   = M2.mat_clapboard('bd_navy', color=(0.10, 0.15, 0.28), scale=1.6, rough=0.62)
SLATEM  = M2.mat_shingles('bd_slate', color=(0.16, 0.18, 0.22), scale=1.4, rough=0.70)
SHINGW  = M2.mat_shingles('bd_shgw', color=(0.56, 0.52, 0.48), scale=1.6, rough=0.72)
BLACKM  = mat('bd_blk',   (.06, .07, .09), .32, .35)
WHITEM  = mat('bd_wh',    (.96, .96, .97), .45)
STONEM  = mat('bd_st',    (.82, .81, .78), .70)
SKYGLS  = mat('bd_sgls',  (.34, .58, .76), .08, .22)   # crisp sky-blue reflective window glass!
BALGLS  = mat('bd_bgls',  (.36, .64, .82), .10, .15, alpha=0.58)
WATERM  = mat('bd_wat',   (.14, .68, .92), .08, .10)
LEDW    = emit_mat('bd_ledw', (1.0, .96, .88), 3.2)
LEDWARM = emit_mat('bd_ledg', (1.0, .72, .28), 3.6)
CARDB   = M2.mat_wood_planks('bd_cardb', c1=(0.62, 0.44, 0.24), c2=(0.54, 0.38, 0.20), scale=2.2, rough=0.88)
CARDBD  = mat('bd_cardbd', (.42, .28, .15), .92)
TAPE_M  = mat('bd_tape',   (.84, .76, .58), .55)
WOODM   = M2.mat_wood_planks('bd_wood', c1=(0.48, 0.25, 0.10), c2=(0.35, 0.17, 0.06), scale=2.0)
HEDGEM  = M2.mat_grass_rich('bd_hdg', c1=(0.10, 0.34, 0.08), c2=(0.18, 0.46, 0.12), scale=3.5)
TREEM   = M2.mat_grass_rich('bd_tr',  c1=(0.12, 0.40, 0.10), c2=(0.26, 0.56, 0.14), scale=3.0)
TRUNKM  = M2.mat_wood_planks('bd_trk', c1=(0.34, 0.20, 0.10), c2=(0.24, 0.14, 0.07), scale=2.5)

# Ground: Lush grass + wide asphalt avenue + paved sidewalks + crosswalk
box('nb_grass', (260, 220, 0.4), (0, 28, -0.2), GRASS)
box('nb_road',  (200, 14.0, 0.10), (0, 0, 0.05), ASPHALT)
for sy in (-1, 1):
    box('nb_curb_%d' % sy, (200, 0.6, 0.28), (0, sy * 7.3, 0.14), STONEM)
    box('nb_sw_%d' % sy,   (200, 5.0, 0.22), (0, sy * 10.1, 0.11), PAVER)
for dx_ in range(-60, 66, 9):
    box('nb_dash_%d' % (dx_ + 100), (4.2, 0.36, 0.04), (dx_, 0, 0.11), WHITEM)
for cz_ in (-4.8, -2.4, 0.0, 2.4, 4.8):
    box('nb_zb_%d' % int((cz_ + 10) * 10), (3.6, 1.3, 0.04), (-2.0, cz_, 0.115), WHITEM)

# Helper: pitched triangular gable prism using bmesh
def gable_roof(name, loc, w, d, h, m, rot_z=0.0):
    me = bpy.data.meshes.new(name + '_m')
    hw, hd = w / 2.0, d / 2.0
    verts = [(-hw, -hd, 0), (hw, -hd, 0), (0, -hd, h), (-hw, hd, 0), (hw, hd, 0), (0, hd, h)]
    faces = [(0, 1, 2), (5, 4, 3), (0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)]
    me.from_pydata(verts, [], faces); me.materials.append(None)
    return obj(name, me, loc, (1, 1, 1), (0, 0, rot_z), m)

# ===================================================== MANSION 1 (Ref Image 1): MODERN CONCRETE, GLASS & POOL MANSION!
def build_modern_mansion(tag, mx, my):
    # Concrete patio apron + glowing-rim front swimming pool
    box(tag + '_pat', (24.0, 18.0, 0.24), (mx, my - 2.0, 0.12), PAVER)
    box(tag + '_pl_rim', (10.5, 5.2, 0.28), (mx + 3.2, my - 7.2, 0.16), LEDW)
    box(tag + '_pl_wat', (9.8,  4.5, 0.32), (mx + 3.2, my - 7.2, 0.18), WATERM)
    # Left concrete piers + LED-outlined garage bay + giant upper glass wall
    box(tag + '_pL', (1.8, 9.0, 10.5), (mx - 9.8, my + 2.5, 5.25), CONCDRK)
    box(tag + '_pR', (1.8, 9.0, 10.5), (mx - 1.2, my + 2.5, 5.25), CONCDRK)
    box(tag + '_gar_bg', (7.2, 0.5, 3.6), (mx - 5.5, my - 0.8, 2.0), STONEM)
    box(tag + '_gar_led', (7.4, 0.2, 0.18), (mx - 5.5, my - 1.05, 3.9), LEDW)
    box(tag + '_gl_mid', (7.2, 0.3, 4.8), (mx - 5.5, my - 1.0, 6.8), SKYGLS)
    # Iconic cantilevered white frame box on 2nd floor + glass balcony railing + dark soffit!
    box(tag + '_c_bot', (12.4, 10.2, 1.0), (mx - 5.5, my + 2.0, 9.8), STUCCOW)
    box(tag + '_c_top', (12.4, 10.2, 1.0), (mx - 5.5, my + 2.0, 15.2), STUCCOW)
    box(tag + '_c_lft', (1.0,  10.2, 6.4), (mx - 11.2, my + 2.0, 12.5), STUCCOW)
    box(tag + '_c_bk',  (10.8, 0.6,  4.8), (mx - 5.5, my + 4.5, 12.5), SOFFIT)
    box(tag + '_c_win', (7.8,  0.3,  3.6), (mx - 5.5, my + 2.8, 12.2), SKYGLS)
    box(tag + '_c_bal', (11.2, 0.18, 1.4), (mx - 5.5, my - 2.9, 10.9), BALGLS)
    # Right main white volume + floor-to-ceiling black-mullioned glass walls + dark overhang with warm LEDs!
    box(tag + '_rmain', (11.6, 10.0, 11.8), (mx + 4.8, my + 3.0, 6.0), STUCCOW)
    box(tag + '_roof',  (13.8, 11.8, 0.65), (mx + 5.2, my + 2.4, 12.1), BLACKM)
    for lx_ in (-0.2, 2.0, 4.2, 6.4, 8.6, 10.6):
        box(tag + '_dl_%d' % int((lx_ + 5) * 10), (.45, .45, .12), (mx + lx_, my - 2.8, 11.75), LEDWARM)
    # 2 huge black-mullioned glass walls (1st & 2nd floor)
    for wz_ in (3.0, 8.6):
        box(tag + '_gf_%d' % int(wz_), (8.4, 0.25, 4.2), (mx + 4.8, my - 2.05, wz_), BLACKM)
        box(tag + '_gg_%d' % int(wz_), (7.9, 0.30, 3.8), (mx + 4.8, my - 2.08, wz_), SKYGLS)
        for mx_ in (-2.0, 0.0, 2.0):
            box(tag + '_mv_%d_%d' % (int(wz_), int(mx_ + 5)), (0.16, 0.34, 4.0), (mx + 4.8 + mx_, my - 2.10, wz_), BLACKM)
        box(tag + '_mh_%d' % int(wz_), (8.0, 0.34, 0.16), (mx + 4.8, my - 2.10, wz_ + 0.6), BLACKM)
    # Side concrete carport + round white planters!
    box(tag + '_cp1', (1.2, 7.5, 5.8), (mx + 11.2, my + 2.0, 3.0), CONCDRK)
    box(tag + '_cp2', (1.2, 7.5, 5.8), (mx + 15.8, my + 2.0, 3.0), CONCDRK)
    box(tag + '_cpt', (5.8, 7.8, 0.9), (mx + 13.5, my + 2.0, 6.1), CONCDRK)
    for px_ in (-9.6, -6.8, -4.0, -1.4):
        obj(tag + '_pl_%d' % int(abs(px_) * 10), SPH, (mx + px_, my - 2.6, 0.65), (.65, .65, .55), m=WHITEM)
        obj(tag + '_pb_%d' % int(abs(px_) * 10), SPH, (mx + px_, my - 2.6, 1.25), (.72, .72, .45), m=HEDGEM)

# ===================================================== MANSION 2 (Ref Image 2): GRAND WHITE ESTATE MANOR!
def build_estate_manor(tag, mx, my):
    box(tag + '_drv', (24.0, 14.0, 0.22), (mx, my - 4.0, 0.11), PAVER)
    # Main 2-story cream manor body + projecting gabled center bay + slate pitched roofs!
    box(tag + '_body', (22.0, 11.5, 11.2), (mx, my + 3.0, 5.7), CREAMM)
    box(tag + '_cent', (8.2,  12.6, 11.6), (mx, my + 2.5, 5.9), CREAMM)
    gable_roof(tag + '_mrf', (mx, my + 3.0, 11.3), 23.4, 12.6, 4.6, SLATEM)
    gable_roof(tag + '_crf', (mx, my + 2.2, 11.7), 9.0,  13.2, 4.4, SLATEM)
    # Stacked corner quoins on center bay
    for qx_ in (-4.1, 4.1):
        for qz_ in range(1, 11):
            box(tag + '_q_%d_%d' % (int(qx_ + 10), qz_), (.75, .45, .62), (mx + qx_, my - 3.8, 0.7 + qz_ * 1.02), STONEM)
    # Grand double-columned front portico + dark double entry doors
    for cx_ in (-2.6, 2.6):
        obj(tag + '_col_%d' % int(cx_ + 5), CYL, (mx + cx_, my - 5.4, 3.2), (.38, .38, 6.2), m=STONEM)
    box(tag + '_prt', (7.2, 3.2, 0.85), (mx, my - 4.8, 6.5), STONEM)
    box(tag + '_door', (3.4, 0.3, 4.8), (mx, my - 3.75, 2.6), BLACKM)
    # Tall reflective windows with black Juliet balconies (2 floors)
    for wx_ in (-8.2, -5.6, 5.6, 8.2):
        for wz_ in (3.2, 8.4):
            box(tag + '_wf_%d_%d' % (int(wx_ + 15), int(wz_)), (2.0, 0.25, 3.2), (mx + wx_, my - 2.75, wz_), STONEM)
            box(tag + '_wg_%d_%d' % (int(wx_ + 15), int(wz_)), (1.6, 0.30, 2.8), (mx + wx_, my - 2.78, wz_), SKYGLS)
            if wz_ > 6:
                box(tag + '_jb_%d' % int(wx_ + 15), (2.2, 0.45, 0.9), (mx + wx_, my - 2.95, wz_ - 1.1), BLACKM)
    # Center 2nd-floor grand arched window
    box(tag + '_cw', (2.6, 0.3, 3.6), (mx, my - 3.82, 9.2), SKYGLS)
    # Side garage wing with dark paneled garage door
    box(tag + '_gw', (10.0, 9.0, 7.2), (mx - 15.5, my + 2.5, 3.7), CREAMM)
    gable_roof(tag + '_grf', (mx - 15.5, my + 2.5, 7.3), 10.8, 9.8, 3.2, SLATEM)
    box(tag + '_gd', (6.8, 0.3, 4.2), (mx - 15.5, my - 2.02, 2.2), CONCDRK)

# ===================================================== MANSION 3 (Ref Image 3): VICTORIAN NAVY & WHITE MANSION!
def build_victorian_mansion(tag, mx, my):
    box(tag + '_base', (19.0, 12.0, 2.2), (mx, my + 3.0, 1.1), NAVYM)
    box(tag + '_body', (18.4, 11.4, 10.8), (mx, my + 3.0, 7.6), NAVYM)
    # Steep Mansard roof + 2 dormer windows!
    box(tag + '_mrf1', (19.6, 12.6, 2.2), (mx, my + 3.0, 14.0), SHINGW)
    box(tag + '_mrf2', (16.0,  9.4, 2.4), (mx, my + 3.0, 16.0), SHINGW)
    for dx_ in (-4.2, 4.2):
        box(tag + '_dm_%d' % int(dx_ + 10), (2.8, 2.2, 2.6), (mx + dx_, my - 2.8, 14.8), WHITEM)
        box(tag + '_dg_%d' % int(dx_ + 10), (1.8, 0.25, 1.8), (mx + dx_, my - 3.85, 14.8), SKYGLS)
    # Crisp white cornice + vertical pilasters
    box(tag + '_corn', (19.4, 12.2, 0.65), (mx, my + 3.0, 13.0), WHITEM)
    for vx_ in (-9.1, -3.2, 3.2, 9.1):
        box(tag + '_vp_%d' % int(vx_ + 15), (0.55, 0.35, 10.8), (mx + vx_, my - 2.75, 7.6), WHITEM)
    # Wrap-around white front porch with slender white columns + grand stairs!
    box(tag + '_prfl', (19.8, 4.2, 0.45), (mx, my - 4.6, 2.2), WHITEM)
    box(tag + '_prrf', (20.2, 4.6, 1.1),  (mx, my - 4.6, 7.2), SHINGW)
    gable_roof(tag + '_prgb', (mx, my - 4.6, 7.7), 6.2, 4.8, 2.2, WHITEM)
    for cx_ in (-9.2, -6.2, -3.0, 3.0, 6.2, 9.2):
        obj(tag + '_pc_%d' % int(cx_ + 15), CYL, (mx + cx_, my - 6.4, 4.7), (.24, .24, 4.8), m=WHITEM)
    # Grand front staircase
    for si in range(5):
        box(tag + '_st_%d' % si, (5.2, 0.75, 0.44), (mx, my - 6.8 - si * 0.65, 2.0 - si * 0.42), WHITEM)
    # Tall sky-reflective windows
    for wx_ in (-6.2, 0.0, 6.2):
        box(tag + '_vw_%d' % int(wx_ + 10), (2.4, 0.25, 3.8), (mx + wx_, my - 2.75, 10.2), WHITEM)
        box(tag + '_vg_%d' % int(wx_ + 10), (1.9, 0.30, 3.3), (mx + wx_, my - 2.78, 10.2), SKYGLS)

# Place ALL THREE Reference Mansions along Mansion Row (leaving X=-11..-2 as Hero's empty grass lot!)
build_modern_mansion('m1_modern',   14.0, 26.0)
build_estate_manor('m2_estate',     48.0, 27.0)
build_victorian_mansion('m3_vict', -26.0, 26.0)

# Trees & Rolling Hills on Horizon
for ti, (tx_, ty_) in enumerate(((-40, 20), (-13, 30), (1.0, 28), (31, 22), (65, 22))):
    obj('tr_k_%d' % ti, CYL, (tx_, ty_, 2.4), (.55, .55, 4.8), m=TRUNKM)
    obj('tr_c1_%d' % ti, SPH, (tx_, ty_, 6.2), (2.8, 2.8, 2.5), m=TREEM)
    obj('tr_c2_%d' % ti, SPH, (tx_ - 1.3, ty_ + .6, 5.4), (2.0, 2.0, 1.8), m=TREEM)
for hi, (hx_, hy_, hw_, hh_) in enumerate(((-50, 88, 60, 18), (15, 95, 75, 22), (75, 88, 60, 19))):
    obj('hill_%d' % hi, SPH, (hx_, hy_, -2.0), (hw_, 30.0, hh_), m=GRASS)

# Subtle grounded wooden neighborhood notice board with channel PFP (zero floating!)
box('nb_post1', (.22, .22, 4.2), (-12.4, 12.6, 2.1), WOODM)
box('nb_post2', (.22, .22, 4.2), (-10.0, 12.6, 2.1), WOODM)
box('nb_board', (2.8, .22, 2.2), (-11.2, 12.6, 3.2), CARDB)
SS.brand_poster(K, 'bd_brand', (-11.2, 12.46, 3.2), w=1.05, h=1.18)

# Hero's Cardboard Box "Mansion" (grounded on Hero's empty grass lot at X=-6.0, Y=16.5, Z=0!)
OFFV = Vector((0, 0, -300))
CBOX = empty('cardboard_mansion', OFFV)
box('cb_main',  (4.4, 3.8, 3.6), (0, 0, 1.8), CARDB, parent=CBOX)
box('cb_door',  (1.5, 0.14, 2.5), (0, -1.92, 1.25), CARDBD, parent=CBOX)
box('cb_flapL', (2.3, 3.8, 0.14), (-1.4, 0, 3.85), CARDB, rot=(0, -28, 0), parent=CBOX)
box('cb_flapR', (2.3, 3.8, 0.14), ( 1.4, 0, 3.85), CARDB, rot=(0,  28, 0), parent=CBOX)
box('cb_tape',  (4.46, 0.45, 0.10), (0, -1.72, 3.55), TAPE_M, parent=CBOX)
label('MANSION', (0, -1.98, 2.95), 0.58, (.12, .08, .05), (90, 0, 0), parent=CBOX)

HAMMER = empty('hero_hammer', OFFV)
box('hm_h', (.16, .16, 1.6), (0, 0, 0.8), WOODM, parent=HAMMER)
box('hm_t', (.85, .36, .38), (0, 0, 1.55), BLACKM, parent=HAMMER)

# ===================================================== NATIVE V1 CAST (SCALE=1.0, ORIGINAL FACES & SKIN!)
make_side('ch_bro', '12', 1.00)
make_side('ch_n1',  '15', 0.96)
make_side('ch_n2',  '9',  1.00)

# ===================================================== 5 SHOTS SYNCED TO 7.889s VO
SHOTS = [
    ('01_mansion_row',   0.00),
    ('02_except_me',     2.10),
    ('03_built_my_own',  3.10),
    ('04_huss_montage',  4.45),
    ('05_cardboard_box', 5.75),
]
shots = [(n, a, (SHOTS[i + 1][1] if i + 1 < len(SHOTS) else DUR + .01)) for i, (n, a) in enumerate(SHOTS)]
S = {n: (a, b) for n, a, b in shots}
def shot_at(t):
    for n, a, b in shots:
        if a <= t < b: return n, t - a
    return shots[-1][0], t - shots[-1][1]

TALK = [('hero', 0.05, 5.55)]
HIDE_   = (0., -900., -80., 0., {}, None, 0.)
HAM_P   = lambda t: add(alive(t), {'uaRX': -110 + 55 * math.sin(t * 22), 'laRX': -35, 'uaLX': -55, 'hdX': -4 + 6 * math.sin(t * 22)})
PROUD_P = lambda t: add(alive(t), {'uaRX': -42, 'laRX': -78, 'uaLX': -42, 'laLX': -78, 'hdX': -5})
POINT_P = lambda t: add(talk(t),  {'uaRX': -85, 'laRX': -8, 'uaRZ': -18, 'hdY': 12})

def st_hero(t):
    n, lt = shot_at(t)
    if n == '01_mansion_row':   return ST(-6.0, 10.5, 180., alive(t), 'neutral')
    if n == '02_except_me':     return ST(-6.0, 10.5, 180., add(alive(t, 0.5), {'spX': 12, 'hdX': 18}), 'sad')
    if n == '03_built_my_own':  return ST(-6.0, 10.5, 180., PROUD_P(t), 'smirk' if lt < 0.7 else 'happy')
    if n == '04_huss_montage':  return ST(-3.5, 13.8, 145., HAM_P(t), 'fierce')
    if n == '05_cardboard_box': return ST(-2.2, 14.5, 195., PROUD_P(t) if lt < 1.1 else add(alive(t), {'hdX': 12}), 'happy' if lt < 1.1 else 'nervous')
    return HIDE_

def st_bro(t):
    n, lt = shot_at(t)
    if n == '01_mansion_row':   return ST(8.5, 11.8, 165., alive(t, 0.8), None)
    if n == '05_cardboard_box':
        x = lerp(2.8, 0.8, sm(clamp(lt / 0.7)))
        return ST(x, 13.5, 130., walk(t, 1.0) if lt < 0.65 else POINT_P(t), None)
    return HIDE_

def st_n1(t):
    n, lt = shot_at(t)
    return ST(11.5, 11.8, 200., alive(t, 0.7, 2.), None) if n == '01_mansion_row' else HIDE_

def st_n2(t):
    n, lt = shot_at(t)
    return ST(15.0, 12.2, 185., alive(t, 0.8, 5.), None) if n == '01_mansion_row' else HIDE_

FN = {'hero': st_hero, 'ch_bro': st_bro, 'ch_n1': st_n1, 'ch_n2': st_n2}
STATES = {nm: [] for nm in CH}
for f in FRAMES:
    t = tsec(f)
    for nm in CH: STATES[nm].append(FN[nm](t) if nm in FN else HIDE_)
for nm in CH: bake_states(CH[nm], STATES[nm])

VO_WAV = os.path.join(VDIR, VNAME + '_vo_clean.wav')
ENV = vo_envelope(VO_WAV) if os.path.exists(VO_WAV) else None
for nm, ch in CH.items():
    if isinstance(ch, ImpChar): continue
    seq = [s_[5] or (FAMI[nm] + '_neutral') for s_ in STATES[nm]]
    tr = face_track2(nm, FAMI[nm], seq, ENV, TALK, sum(map(ord, nm)) % 97)
    m_, WE, WM = face_material2(nm + '_face2', ch.skin, FAMI[nm], tr)
    set_obj_mat(ch.parts['Head'], m_); ch.facemat = m_; ch.WE = WE; ch.WM = WM
    bake_faces2(ch, tr)

HEADP = {nm: [] for nm in CH}
for f in FRAMES:
    sc.frame_set(f)
    for nm, ch in CH.items():
        HEADP[nm].append((ch.arm.matrix_world @ ch.arm.pose.bones['Head'].head).copy())

def anim_obj(o, locs):
    for c in range(3): bake(o, 'location', c, FRAMES, [p[c] for p in locs], 'LINEAR')

cb_l, hm_l = [], []
for i, f in enumerate(FRAMES):
    t = tsec(f); n, lt = shot_at(t)
    cb_l.append(Vector((-6.0, 16.5, 0.0)) if n in ('04_huss_montage', '05_cardboard_box') else OFFV)
    hm_l.append(Vector((-4.2, 14.3, 2.5 + 0.65 * math.sin(t * 22))) if n == '04_huss_montage' else OFFV)
anim_obj(CBOX, cb_l); anim_obj(HAMMER, hm_l)

# V1 NATURAL LIGHTING + V2 CLOUD SKY
SUN = light('sun', 'SUN', (15, -25, 35), 2.7, (1.0, .94, .82), rot=(46, 0, 28))
light('sky_fill', 'AREA', (0, -8, 28), 1500, (.88, .94, 1.0), 32.)
SS.lighting_v2.apply_viral_world(sc, mood='golden_day')
_vs = bpy.data.objects.get('ViralSun')
if _vs: bpy.data.objects.remove(_vs, do_unlink=True)

camd = bpy.data.cameras.new('BoxCam'); camd.clip_start = 0.1; camd.clip_end = 600.0
cam = bpy.data.objects.new('BoxCam', camd); COL.objects.link(cam)
cam.rotation_mode = 'QUATERNION'; sc.camera = cam

V = lambda x, y, z: Vector((x, y, z))
L2 = lambda a, b, u: V(*a).lerp(V(*b), u)

def cam_state(i):
    f = FRAMES[i]; t = tsec(f); n, lt = shot_at(t); a, b = S[n]
    u = clamp((t - a) / max(b - a, .01)); e = eio(u)
    shake = 0.0; roll = 0.0
    if n == '01_mansion_row':
        # Wide panoramic sweep showing Modern Glass/Pool Mansion + Estate Manor + Victorian Mansion!
        pos = L2((-18.0, -14.0, 8.8), (18.0, -13.0, 9.2), e)
        tgt = L2((  4.0,  26.0, 7.2), (24.0,  26.0, 7.4), e); lens = 24
    elif n == '02_except_me':
        hp = HEADP['hero'][i]
        pos = hp + L2((-0.5, -5.8, -0.1), (0.3, -5.5, -0.1), e)
        tgt = hp + V(0, 0, -0.2); lens = 38
    elif n == '03_built_my_own':
        hp = HEADP['hero'][i]
        pos = hp + L2((-2.2, -5.2, -1.3), (-1.4, -4.6, -1.1), e)
        tgt = hp + V(0, 0, -0.1); lens = 34; roll = -3.5
    elif n == '04_huss_montage':
        ang = lerp(-0.40, 0.30, e); c_ = V(-4.6, 15.2, 3.0)
        pos = c_ + V(math.sin(ang) * 9.5, -math.cos(ang) * 9.5, 1.4)
        tgt = c_ + V(0, 0, 0.4); lens = 30; shake = 0.14; roll = 2.5
    else:  # 05_cardboard_box
        pos = L2((-0.6, 3.2, 3.6), (-2.2, -2.5, 4.2), e)
        tgt = L2((-2.2, 14.5, 3.0), (-2.6, 15.5, 2.8), e); lens = 26
    if shake: pos = pos + V(noise1(t * 28, 1.) * shake, 0., noise1(t * 26, 4.) * shake)
    return pos, tgt, lens, roll

CP = [cam_state(i) for i in range(len(FRAMES))]
Q_ = []
for p, tg, l, rl in CP:
    q = (tg - p).to_track_quat('-Z', 'Y')
    if rl: q = q @ Quaternion((0, 0, 1), rl * D2R)
    Q_.append(q)
for c in range(1, len(Q_)):
    if Q_[c].dot(Q_[c - 1]) < 0: Q_[c].negate()
for c in range(3): bake(cam, 'location', c, FRAMES, [p[c] for p, tg, l, rl in CP], 'LINEAR')
for c in range(4): bake(cam, 'rotation_quaternion', c, FRAMES, [q[c] for q in Q_], 'LINEAR')
bake(camd, 'lens', 0, FRAMES, [l for p, tg, l, rl in CP], 'LINEAR')

r = sc.render
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: r.engine = eng; break
    except Exception: pass
r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = 100; r.fps = FPS
try: sc.eevee.taa_render_samples = 16
except Exception: pass
for attr, val in (('use_shadows', True), ('use_raytracing', False), ('use_gtao', True), ('use_bloom', False)):
    try: setattr(sc.eevee, attr, val)
    except Exception: pass
try: sc.view_settings.view_transform = 'Standard'
except Exception: pass
try: sc.view_settings.look = 'None'
except Exception: pass
sc.view_settings.exposure = -0.62
try: r.use_motion_blur = False
except Exception: pass

PROG = os.path.join(VDIR, VNAME + '_progress.txt')
if RUNMODE == 'stills':
    r.resolution_percentage = 50
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
    SD = os.path.join(VDIR, VNAME + '_stills', RROUND); os.makedirs(SD, exist_ok=True)
    for k, (n, a, b) in enumerate(shots):
        if ONLY and n not in ONLY: continue
        f = int((a + (min(b, DUR) - a) * .55) * FPS) + 1
        sc.frame_set(f); r.filepath = os.path.join(SD, '%s.jpg' % n); bpy.ops.render.render(write_still=True)
    open(PROG, 'w').write('DONE'); log('STILLS DONE', round(time.time() - T0, 1), 's')
else:
    FRDIR = os.path.join(VDIR, VNAME + '_frames'); os.makedirs(FRDIR, exist_ok=True)
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 15
    r.use_overwrite = True; r.use_file_extension = True
    r.filepath = os.path.join(FRDIR, 'f_#####'); sc.frame_start, sc.frame_end = 1, NF
    bpy.ops.render.render(animation=True)
    open(PROG, 'w').write('DONE'); log('FRAMES DONE', round(time.time() - T0, 1), 's')
