"""POST: frames + voice + BGM + sparse SFX + 1-word pop captions -> finished 1080p Short in "Final Videos".

Runs via Blender's Python or system Python:
    python post.py
Reads <VNAME>_post.json from the workspace (VNAME comes from post_target.txt):
{
  "vname": "myvid",
  "title": "My_Short_Title",                        # output file name stem
  "src":   "C:\\Projects\\ROBLOX-SHORT-STORIES\\myvid_src.mp3",
  "cuts":  null,                                    # null/omit = use src voice AS-IS (no pause cutting / no speed change)
  "frames": 1800,                                   # NF of the render (DUR * 30)
  "captions": "myvid_captions.ass",                 # optional 1-word pop captions from tools/captions.py
  "sfx_dir": "sfx",                                 # folder of .mp3/.wav sound effects
  "cues": [["whoosh", 2.42, 0.5, 0.35], ...],       # [file stem in sfx_dir, start s, length s, gain]
  "make_4k": false                                  # 1080p only by default
}
"""
import subprocess, glob, os, time, traceback, json, shutil

D = os.path.dirname(os.path.abspath(__file__))
VN = open(os.path.join(D, 'post_target.txt')).read().strip()
CFG_PATH = os.path.join(D, 'videos', VN, VN + '_post.json')
if not os.path.exists(CFG_PATH): CFG_PATH = os.path.join(D, VN + '_post.json')
CFG = json.load(open(CFG_PATH, encoding='utf-8'))
WD = os.path.join(D, CFG.get('work_dir', '')) if CFG.get('work_dir') else os.path.dirname(CFG_PATH)
OUT = os.path.join(D, 'Final Videos'); os.makedirs(OUT, exist_ok=True)
PROG = os.path.join(WD, VN + '_post_progress.txt'); LOG = os.path.join(WD, VN + '_post_log.txt')
def lg(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
def pr(n): open(PROG, 'w').write('%d 4' % n)
try:
    import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001 | 0x00000040)
except Exception: pass

def find_ffmpeg():
    p = os.path.join(D, 'ffmpeg_path.txt')
    if os.path.exists(p):
        q = open(p).read().strip()
        if os.path.exists(q): return q
    for pat in (os.path.join(D, 'ffmpeg', '**', 'ffmpeg.exe'), r"C:\ffmpeg\**\ffmpeg.exe",
                os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\**\ffmpeg.exe"),
                os.path.expandvars(r"%LOCALAPPDATA%\CapCut\Apps\*\ffmpeg.exe")):
        g = sorted(glob.glob(pat, recursive=True))
        if g: return g[-1]
    return shutil.which('ffmpeg') or 'ffmpeg'

FF = find_ffmpeg()
NF = int(CFG['frames']); DUR = NF / 30.
CUTS_PATH = CFG.get('cuts')
SEGS = json.load(open(os.path.join(WD, CUTS_PATH)))['cuts'] if (CUTS_PATH and os.path.exists(os.path.join(WD, CUTS_PATH))) else None
SRC = CFG['src']; VO = os.path.join(WD, VN + '_vo_final.wav'); S = os.path.join(D, CFG.get('sfx_dir', 'sfx'))
FR = os.path.join(WD, CFG.get('frames_dir', VN + 'frames'))

def run(a, to=3600):
    p = subprocess.run([FF, '-y'] + a, capture_output=True, text=True, timeout=to, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    return p.returncode, p.stderr[-600:]

def sfx_file(stem):
    for ext in ('.mp3', '.wav', '.ogg', '.m4a'):
        f = os.path.join(S, stem + ext)
        if os.path.exists(f): return f
    return None

def find_bgm():
    b = CFG.get('bgm', 'music/bgm.mp3')
    if not b: return None
    for cand in (b, os.path.join(D, b), os.path.join(D, 'music', os.path.basename(b)), os.path.join(D, os.path.basename(b))):
        if os.path.exists(cand): return cand
    return None

try:
    lg('ffmpeg', FF); pr(0)
    frames = glob.glob(os.path.join(FR, 'f_*.png')); lg('frames', len(frames))
    if len(frames) < NF: raise RuntimeError('missing frames %d of %d' % (len(frames), NF))

    # 1) Voice: use raw recording AS-IS when cuts is null/omitted, or rebuild from cutmap if provided
    if SEGS:
        fc = []
        for i, (a, b) in enumerate(SEGS):
            fc.append('[0:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st=%.3f:d=0.004[s%d]' % (a, b, max(0.001, b - a - .004), i))
        fc.append(''.join('[s%d]' % i for i in range(len(SEGS))) + 'concat=n=%d:v=0:a=1[vo]' % len(SEGS))
        rc = run(['-i', SRC, '-filter_complex', ';'.join(fc), '-map', '[vo]', '-ac', '1', '-ar', '48000', '-c:a', 'pcm_s24le', VO])
    else:
        rc = run(['-i', SRC, '-vn', '-ac', '1', '-ar', '48000', '-c:a', 'pcm_s24le', VO])
    lg('vo', rc)
    if rc[0] != 0: raise RuntimeError('vo failed ' + rc[1])
    pr(1)

    # 2) Frames -> high-quality silent master
    SIL = os.path.join(WD, VN + '_silent.mp4'); ok = False
    for enc, opts in (('h264_nvenc', ['-preset', 'p5', '-rc', 'vbr', '-cq', '12', '-b:v', '40M', '-maxrate', '60M']),
                      ('h264_amf', ['-quality', 'quality', '-rc', 'vbr_peak', '-b:v', '40M', '-maxrate', '60M']),
                      ('h264_qsv', ['-global_quality', '14']), ('libx264', ['-preset', 'medium', '-crf', '14']),
                      ('h264_mf', ['-b:v', '40M']), ('mpeg4', ['-q:v', '1'])):
        rc = run(['-framerate', '30', '-i', os.path.join(FR, 'f_%05d.png'), '-c:v', enc] + opts + ['-pix_fmt', 'yuv420p', SIL]); lg('join', enc, rc[0])
        if rc[0] == 0 and os.path.getsize(SIL) > 100000: ok = True; break
    if not ok: raise RuntimeError('join failed ' + rc[1])
    pr(2)

    # 3) Mix: voice (-14 LUFS) + BGM (looped & trimmed to exact DUR) + sparse SFX + 1-word pop captions
    CUES = [c for c in CFG.get('cues', []) if sfx_file(c[0])]
    miss = [c[0] for c in CFG.get('cues', []) if not sfx_file(c[0])]
    if miss: lg('sfx not found, skipped:', miss)
    BGM = find_bgm()
    BGM_GAIN = float(CFG.get('bgm_gain', 0.16))
    lg('bgm', BGM, 'gain', BGM_GAIN)

    def mix(out, w, h):
        br, br2 = ('14M', '20M') if w == 1080 else ('45M', '60M')
        args = ['-i', SIL, '-i', VO]
        idx = 2
        bgm_idx = None
        if BGM:
            args += ['-stream_loop', '-1', '-i', BGM]
            bgm_idx = idx; idx += 1
        cue_idxs = []
        for n, t, d, g in CUES:
            args += ['-i', sfx_file(n)]
            cue_idxs.append((idx, n, t, d, g)); idx += 1

        vflt = '[0:v]setpts=PTS-STARTPTS' + (',scale=%d:%d:flags=lanczos' % (w, h) if w != 1080 else '')
        cap = CFG.get('captions')
        if cap:
            cap_full = cap if os.path.exists(cap) else os.path.join(WD, cap)
            if os.path.exists(cap_full):
                rel = os.path.relpath(cap_full, D).replace('\\', '/')
                vflt += ',ass=' + rel
        fc = [vflt + '[vout]',
              '[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11[vo]']
        mix_ins = ['[vo]']
        if bgm_idx is not None:
            fade_st = max(0.0, DUR - 1.5)
            fc.append('[%d:a]atrim=0:%.3f,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume=%.3f,afade=t=out:st=%.3f:d=1.5[bgm]' % (bgm_idx, DUR, BGM_GAIN, fade_st))
            mix_ins.append('[bgm]')
        for k, (ci, n, t, d, g) in enumerate(cue_idxs):
            fc.append('[%d:a]atrim=0:%.2f,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5,volume=%.2f,afade=t=out:st=%.2f:d=0.12,adelay=%d|%d[a%d]' % (ci, d, g, max(0, d - .12), int(t * 1000), int(t * 1000), k))
            mix_ins.append('[a%d]' % k)
        fc.append(''.join(mix_ins) + 'amix=inputs=%d:normalize=0,alimiter=limit=0.95,apad,atrim=0:%.3f[aout]' % (len(mix_ins), DUR))

        last = None
        for enc, opts in (('h264_nvenc', ['-preset', 'p5', '-rc', 'vbr', '-cq', '19', '-b:v', br, '-maxrate', br2]),
                          ('h264_amf', ['-quality', 'quality', '-rc', 'vbr_peak', '-b:v', br, '-maxrate', br2]),
                          ('h264_qsv', ['-global_quality', '20']), ('libx264', ['-preset', 'medium', '-crf', '18']),
                          ('h264_mf', ['-b:v', br]), ('mpeg4', ['-q:v', '2', '-b:v', br2])):
            rc = run(args + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]', '-c:v', enc] + opts + ['-pix_fmt', 'yuv420p', '-r', '30', '-t', '%.3f' % DUR, '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
            last = (enc, rc)
            if rc[0] == 0 and os.path.exists(out) and os.path.getsize(out) > 100000: return last
        raise RuntimeError('mix failed %r' % (last,))

    T = CFG.get('title', VN)
    lg('mix1080', mix(os.path.join(OUT, T + '_1080p.mp4'), 1080, 1920)[0]); pr(3)
    if CFG.get('make_4k', False): lg('mix4k', mix(os.path.join(OUT, T + '_4K.mp4'), 2160, 3840)[0])
    pr(4); open(PROG, 'w').write('DONE'); lg('POST DONE')
except Exception:
    lg('ERROR', traceback.format_exc()); open(PROG, 'w').write('ERROR')
