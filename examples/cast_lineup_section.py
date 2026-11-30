# ===================================================== CAST LINEUP — every shipped avatar in packs/ side by side, labelled with its id
# assemble:  python tools/assemble.py lineup examples/cast_lineup_section.py --dur 1      then run it (any mode) -> cast_lineup.jpg
# Use in a video section: make_side('kid_b', '6', .9) puts avatar packs/c6 in the cast (scale ~.85 kid, 1.0 teen, 1.1 adult).
IDS = sorted([d[1:] for d in os.listdir(CHARDIR) if d.startswith('c') and os.path.exists(os.path.join(CHARDIR, d, d[1:] + '.obj'))], key=lambda x: int(x) if x.isdigit() else 999)
SP = 4.2
for k, cid in enumerate(IDS):
    if cid == '16':
        c = make_side('p16', '16', 1.0, emotion_faces=True, fam='mom')
        c.skin = (.95, .95, .96)
    elif cid == '17':
        c = make_side('p17', '17', 1.0, emotion_faces=True, fam='npc')
    else:
        c = make_side('p' + cid, cid, 1.0)
    x = -(k - (len(IDS) - 1) / 2) * SP      # camera looks along -Y, so negate to read left -> right
    bake_states(c, [ST(x, 0, 0., alive(tsec(f), .5, k), 'happy' if cid in ('16', '17') else None) for f in FRAMES])
    if cid in ('16', '17'):
        fam = 'mom' if cid == '16' else 'npc'
        tr = face_track2('p' + cid, fam, ['happy' for _ in FRAMES], [0.0] * len(FRAMES), [], 3)
        m_, WE, WM = face_material2('p' + cid + '_face2', c.skin, fam, tr)
        set_obj_mat(c.parts['Head'], m_); c.facemat = m_; c.WE = WE; c.WM = WM
        bake_faces2(c, tr)
    label(cid, (x, 1.0, 6.75), .9, (.1, .15, .3), rot=(90, 0, 180))
bake_states(CH['hero'], [(0., -900., -80., 0., {}, None, 0.) for f in FRAMES])
box('lu_floor', (200, 60, .2), (0, 0, -.1), mat('lu_floor', (.86, .88, .92), .7))
box('lu_wall', (200, .4, 40), (0, -6, 20), mat('lu_wall', (.6, .76, .98), .9))
SUN = light('sun', 'SUN', (0, 0, 40), 2.2, (1, .95, .86), 1); SUN.rotation_mode = 'QUATERNION'
SUN.rotation_quaternion = Vector((.4, -.6, -.7)).normalized().to_track_quat('-Z', 'Y')
light('key', 'AREA', (0, 14, 12), 9000, (1, .97, .92), 40., (-55, 0, 180))
camd = bpy.data.cameras.new('Cam'); camd.type = 'ORTHO'; camd.ortho_scale = len(IDS) * SP + 2
cam = bpy.data.objects.new('Cam', camd); COL.objects.link(cam); sc.camera = cam
cam.location = (0, 30, 3.6); cam.rotation_euler = (math.radians(90), 0, math.radians(180))
r = sc.render
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try: r.engine = eng; break
    except Exception: pass
r.resolution_x = 2800; r.resolution_y = int(2800 * 8.0 / camd.ortho_scale); r.resolution_percentage = 100
try: sc.view_settings.view_transform = 'Standard'
except Exception: pass
sc.view_settings.exposure = -.62
try: r.image_settings.media_type = 'IMAGE'
except Exception: pass
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
sc.frame_set(1); r.filepath = os.path.join(HERE, 'cast_lineup.jpg'); bpy.ops.render.render(write_still=True)
open(os.path.join(HERE, VNAME + '_progress.txt'), 'w').write('DONE'); log('LINEUP DONE', IDS)
