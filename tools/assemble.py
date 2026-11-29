"""Glue the engine + one video section into the runnable Blender script.

    python tools/assemble.py <VNAME> <section.py> [--dur 43.11 | --vo <VNAME>_vo_clean.wav] [--out <VNAME>_v1.py]

* <VNAME>  short lowercase prefix for every file of this video (food, baby, uncle ...)
* DUR      the cleaned voice-over length in seconds (read from the wav when --vo is given)
The output file goes next to base_rig.blend on the PC (the RobloxAnim folder) and is what the queue job runs.
"""
import os, re, sys, wave, hashlib

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAIL = """
except Exception:
    log('ERROR:\\n' + traceback.format_exc())
    try: open(os.path.join(HERE, VNAME + '_progress.txt'), 'w').write('DONE')
    except Exception: pass
"""

def main():
    a = sys.argv[1:]
    if len(a) < 2: print(__doc__); sys.exit(1)
    vname, sec = a[0], a[1]
    dur = None; out = None
    if '--dur' in a: dur = float(a[a.index('--dur') + 1])
    if '--vo' in a:
        w = wave.open(a[a.index('--vo') + 1]); dur = round(w.getnframes() / w.getframerate(), 3); w.close()
    if '--out' in a: out = a[a.index('--out') + 1]
    if dur is None: print('need --dur or --vo'); sys.exit(1)
    lib = open(os.path.join(KIT, 'engine', 'anim_kit.py'), encoding='utf-8').read()
    lib = lib.replace('__VNAME__', vname).replace('__DUR__', '%.3f' % dur)
    body = open(sec, encoding='utf-8').read()
    bl = body.split('\n')
    k = next((i for i, l in enumerate(bl) if 'bpy.ops.render.render(' in l or 'save_as_mainfile(' in l), None)
    if k is None:
        print('no render call found in the section (bpy.ops.render.render / save_as_mainfile)'); sys.exit(1)
    # Ensure Daven's subtle background in-world channel PFP mark is present in every assembled video
    _BRAND_KEYS = ('brand_billboard', 'brand_poster', 'brand_newspaper', 'brand_magazine', 'brand_phone', 'daven_mark')
    if not any(bk in body for bk in _BRAND_KEYS):
        while k > 0 and (not bl[k].strip() or bl[k][0] in ' \t'):
            k -= 1
        bl.insert(k, (
            "try:\n"
            "    import sys as _sys\n"
            "    if os.path.join(HERE, 'engine') not in _sys.path: _sys.path.insert(0, os.path.join(HERE, 'engine'))\n"
            "    import studio_sets as _SS\n"
            "    _SS.daven_mark(dict(box=box, empty=empty, mat=mat, label=label, COL=COL), style='billboard', loc=(16., 28., 9.0), scale=0.8)\n"
            "except Exception: pass"
        ))
    body = '\n'.join(bl)
    ind = '\n'.join(('    ' + l) if l.strip() else '' for l in body.split('\n'))
    src = lib + '\n    # ===================================================== VIDEO SECTION: %s\n' % vname + ind + '\n' + TAIL
    compile(src, vname + '_v1.py', 'exec')            # syntax check before it ever reaches the PC
    out = out or os.path.join(os.getcwd(), vname + '_v1.py')
    open(out, 'w', encoding='utf-8').write(src)
    print('wrote', out, 'DUR', dur, 'lines', src.count('\n'), 'md5', hashlib.md5(src.encode('utf-8')).hexdigest())

if __name__ == '__main__':
    main()
