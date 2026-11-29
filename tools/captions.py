"""Generate 1-word pop captions (.ass) from a cleaned voiceover WAV using faster-whisper.

    python tools/captions.py <vo_wav> <out.ass> [--model base.en]
"""
import os, re, shutil, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Pop,Arial Black,92,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,8,3,2,60,60,380,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def fmt_t(sec):
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def clean_word(w):
    w = w.strip()
    # Keep ! and ? on punchlines, strip trailing commas/periods/quotes
    w = re.sub(r'^["\'“”‘’]+|[,.;:"\'“”‘’]+$', '', w)
    return w

def main():
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__); sys.exit(1)
    wav, out = a[0], a[1]
    model_name = a[a.index('--model') + 1] if '--model' in a else 'base.en'
    model = WhisperModel(model_name, device='cpu', compute_type='int8')
    ff = shutil.which('ffmpeg') or 'ffmpeg'
    raw = subprocess.run([ff, '-v', 'error', '-i', wav, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.float32)
    segments, _ = model.transcribe(audio, word_timestamps=True, vad_filter=False)
    words = []
    for seg in segments:
        if not seg.words:
            continue
        for w in seg.words:
            txt = clean_word(w.word)
            if txt:
                words.append([float(w.start), float(w.end), txt])
    # Prevent overlaps and ensure minimum readability
    lines = [ASS_HEADER]
    pop_tag = r"{\fscx80\fscy80\t(0,55,\fscx108\fscy108)\t(55,110,\fscx100\fscy100)}"
    for i, (s, e, txt) in enumerate(words):
        if i + 1 < len(words):
            nxt = words[i + 1][0]
            e = min(e, nxt)
            if e <= s:
                e = min(s + 0.12, nxt)
        else:
            e = max(e, s + 0.35)
        if e - s < 0.04:
            continue
        lines.append(f"Dialogue: 0,{fmt_t(s)},{fmt_t(e)},Pop,,0,0,0,,{pop_tag}{txt}\n")
    with open(out, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print(f"wrote {out} ({len(words)} words)")

if __name__ == '__main__':
    main()
