# In This Town — 3D Roblox Short Stories Studio

Automated 3D Roblox **"In This Town"** short-story studio in **Blender 5** — attach the folder to **Claude, ChatGPT, or Gemini**, drop your voiceover **or** just paste a script (built-in free **Kokoro `am_adam` `1.25x` + pitch shift** voice generator!), approve preview stills, and render 1080p MP4s with 1-word pop captions and background music.

> **Creator Website & Setup Guide:** Open [website/index.html](website/index.html) locally (or view live via GitHub Pages at `https://davenarchives.github.io/in-this-town/`).

### Follow Daven
- **YouTube:** https://www.youtube.com/@davenrblx
- **TikTok:** https://www.tiktok.com/@davnrblx
- **Instagram:** https://www.instagram.com/davenrblx/
- **Facebook:** https://www.facebook.com/profile.php?id=61596929073932

---

## How It Works (Zero Coding)

1. **Install once:** Free **Blender 5.0+**, **FFmpeg**, and **Python 3.10+** (`pip install faster-whisper pillow numpy kokoro-onnx soundfile`).
2. **Download & unzip** the kit (`Download .zip` — no Git commands needed).
3. **Attach to Claude, ChatGPT, or Gemini** and paste:
   ```
   Set up my In This Town Roblox Stories studio from this kit. Read SKILL.md, WORKFLOW_RULES.md, CINEMATOGRAPHY_PLAYBOOK.md, and skills/worldbuilding-environment.md and follow them.
   ```
4. **Send your voiceover MP3 — OR just send your script:**
   - Already have a voiceover? Drop the `.mp3` straight into the chat.
   - Only have a script? Built-in [tools/voice.py](tools/voice.py) generates the exact sped-up `1.25x` + pitch-shifted **Adam-style narrator** 100% free & offline via **Kokoro-82M (`am_adam`)**:
     ```bash
     python tools/voice.py --file script.txt voice.mp3 --voice am_adam --speed 1.25
     ```
5. **Preview & Approve Stills:** The AI builds lore-accurate 3D scenes for every line and sends you a contact sheet of preview stills to inspect and approve before rendering.
6. **Render 1080p + Auto Captions & BGM:** Blender renders `1080×1920 @ 30fps`, burns 1-word pop captions (`tools/captions.py`), and mixes `music/bgm.mp3` automatically. Track live progress with `.\watch_render.ps1`.

---

## Clean Folder Structure

| Folder / File | Purpose |
|---|---|
| `START_HERE.txt`, `SKILL.md`, `WORKFLOW_RULES.md` | Master AI instructions & studio rules |
| `CINEMATOGRAPHY_PLAYBOOK.md`, `storyscript.md` | Camera playbook & 8-act viral story prompt |
| `skills/` | Modular worldbuilding (`worldbuilding-environment.md`) & transcript directing (`transcript-director.md`) |
| `engine/` | Core Blender 5 animation engine (`anim_kit.py`), reusable sets (`studio_sets.py`), and V2 procedural PBR shaders & sky (`materials_v2.py`, `lighting_v2.py`, `sets_v2.py`, `camera_v2.py`) |
| `tools/` | `voice.py` (free Kokoro `am_adam` `1.25x` + pitch), `captions.py` (1-word pop captions), `assemble.py`, `sheets.py`, `run_local.py` |
| `packs/` | 16 rigged Roblox avatars (`c1`–`c7`, `c9`–`c17`) |
| `faces2/` | 262 animated emotion faces & lip-sync mouths |
| `examples/` | Ready-to-read example story scripts (`cardboard_mansion_demo_section.py`, `whatever_you_eat_section.py`) |
| `music/` & `assets/` | Default background music (`music/bgm.mp3`) & subtle in-world trademark (`assets/channel_pfp.jpg`) |
| `website/` | Landing page (`index.html`), stills preview, 9:16 demo video, and cast lineup |

---

## License
© 2026 Daven. Free to use for personal and monetised videos; **not for sale**. Do not remove the subtle in-world channel profile picture trademark (`assets/channel_pfp.jpg`) without permission.
