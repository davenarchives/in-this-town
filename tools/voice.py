"""100% Free Viral Roblox Narrator Voice Generator (Zero API Keys, Zero ElevenLabs!).

Default engine: Kokoro-82M (`am_adam`) — 100% offline, Apache-2.0 open-source neural TTS!
Automatically applies the exact CapCut 1.25x + "Change audio pitch" ON recipe via FFmpeg.

Usage:
    python tools/voice.py "In this town..." out.mp3
    python tools/voice.py --file script.txt out.mp3 --voice am_adam --speed 1.25
"""
import argparse, os, re, subprocess, tempfile, urllib.request
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(ROOT, "models", "kokoro")

def _ensure_kokoro_models():
    os.makedirs(MODEL_DIR, exist_ok=True)
    m = os.path.join(MODEL_DIR, "kokoro-v1.0.onnx")
    v = os.path.join(MODEL_DIR, "voices-v1.0.bin")
    for path, url in (
        (m, "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx"),
        (v, "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"),
    ):
        if not os.path.exists(path) or os.path.getsize(path) < 100000:
            print(f"Downloading {os.path.basename(path)}...", flush=True)
            urllib.request.urlretrieve(url, path)
    return m, v

def _split_chunks(text):
    # Split by lines/sentences so Kokoro stays crisp and natural on 500-700 word scripts
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    chunks = []
    for ln in lines:
        # Keep short sentences intact; split only very long paragraphs
        if len(ln) <= 220:
            chunks.append(ln)
        else:
            parts = re.split(r'(?<=[.!?])\s+', ln)
            chunks.extend([p.strip() for p in parts if p.strip()])
    return chunks

def generate_kokoro(text, out_path, voice="am_adam", speed=1.25, change_pitch=True, pause_s=0.14):
    from kokoro_onnx import Kokoro
    model_p, voices_p = _ensure_kokoro_models()
    kokoro = Kokoro(model_p, voices_p)
    chunks = _split_chunks(text)

    audio_parts = []
    sr_out = 24000
    for i, ch in enumerate(chunks):
        samples, sr = kokoro.create(ch, voice=voice, speed=1.0, lang="en-us")
        sr_out = sr
        # Trim tiny leading/trailing dead silence inside each chunk for snappy viral pacing
        nz = np.where(np.abs(samples) > 0.008)[0]
        if len(nz) > 0:
            samples = samples[max(0, nz[0] - 400):min(len(samples), nz[-1] + 600)]
        audio_parts.append(samples.astype(np.float32))
        if i < len(chunks) - 1 and pause_s > 0:
            audio_parts.append(np.zeros(int(sr * pause_s), dtype=np.float32))

    full_audio = np.concatenate(audio_parts)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        raw_wav = os.path.join(td, "raw.wav")
        sf.write(raw_wav, full_audio, sr_out)

        if change_pitch:
            af = (
                f"aresample=44100,"
                f"asetrate=44100*{speed:.4f},"
                f"aresample=44100,"
                f"loudnorm=I=-15:TP=-1.5:LRA=7"
            )
        else:
            af = f"aresample=44100,atempo={speed:.4f},loudnorm=I=-15:TP=-1.5:LRA=7"

        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", raw_wav, "-af", af,
             "-c:a", "libmp3lame", "-b:a", "192k", out_path],
            check=True
        )
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", out_path], text=True
    ).strip())
    print(f"SAVED {out_path} (kokoro:{voice}, speed={speed}x, pitch={change_pitch}, dur={dur:.2f}s, chunks={len(chunks)})")
    return dur

def main():
    p = argparse.ArgumentParser()
    p.add_argument("text", nargs="?", help="Script text (or use --file)")
    p.add_argument("out", help="Output .mp3 path")
    p.add_argument("--file", help="Path to text file containing script")
    p.add_argument("--voice", default="am_adam", help="Kokoro voice (default: am_adam; also am_fenrir, am_onyx)")
    p.add_argument("--speed", type=float, default=1.25, help="Speed multiplier (default 1.25)")
    p.add_argument("--keep-pitch", action="store_true", help="Keep original pitch instead of CapCut pitch shift")
    a = p.parse_args()
    txt = open(a.file, encoding="utf-8").read().strip() if a.file else a.text
    if not txt:
        raise SystemExit("Provide text or --file")
    generate_kokoro(txt, a.out, voice=a.voice, speed=a.speed, change_pitch=not a.keep_pitch)

if __name__ == "__main__":
    main()
