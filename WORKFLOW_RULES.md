# Studio Workflow Rules (Custom Channel Pipeline)

Read this alongside `SKILL.md`, `CINEMATOGRAPHY_PLAYBOOK.md`, `skills/transcript-director.md`, and `skills/worldbuilding-environment.md` before starting any new video in `c:\Projects\ROBLOX-SHORT-STORIES`.

1. **Resolution:** Always render **1080p only** (`1080×1920`, 30 fps). Never render 4K (`"make_4k": false` in `<vname>_post.json` and default in `post.py`).
2. **1-Word Pop Captions:** Always generate word-synced 1-word pop captions (`python tools/captions.py <vo_src> <vname>_captions.ass`) and set `"captions": "<vname>_captions.ass"` in `<vname>_post.json` so `post.py` burns them in automatically.
3. **Main Hero (`c17`):** Always use the creator's approved avatar in `packs/c17/17.obj` (`hero.json` / `hero_approved.json` with `"import_id": "17"`, `"import_faces": "emotion"`).
4. **Expressive Cast & Facial Expressions (CRITICAL):**
   - **Speaking / featured characters:** Use procedural non-`.obj` **`mkr(...)`** characters (built from `base_rig.blend`, full 262 emotion faces + lip-sync natively) or `HeroImp` (`c17` with `"import_faces": "emotion"`). If using an imported `.obj` side character (`packs/c1`–`c15`, no `c8`) for a speaking role, pass `make_side(..., emotion_faces=True)`.
   - **Never leave faces stuck on `'neutral'`:** Change every active character's `fc` expression per beat (`'happy'`, `'shock'`, `'angry'`, `'sad'`, `'cry'`, `'scared'`, `'smug'`, `'think'`, `'laugh'`, `'hollow'`).
   - **Zero Static Sliding:** Use `walk2(d * 1.35)` whenever a character walks (`bake_states` also auto-blends `walk2` on horizontal movement so characters never slide like statues).
   - **Distinct Time-of-Day Lighting:** Always match the story's time of day with `apply_viral_world(sc, mood='day' | 'noon' | 'sunset' | 'night')` — never render a night or sunset scene in default daylight.
   - **No Blender / Phone Fallback (`web-studio/`):** If the creator does not have Blender (e.g. on phone/browser), generate `web-studio/src/story.json` for the included **Remotion + Three.js** renderer (`1080×1920 @ 30fps`), preview stills first, then render once approved.
5. **Voiceover (Own MP3 OR Built-In Free Kokoro `am_adam`):**
   - If the creator sends an already-edited voiceover MP3, use it **as-is** (`"cuts": null` — do NOT cut pauses or change speed/pitch).
   - If the creator sends **only a script**, generate the free offline Adam-style narrator (`1.25x` speed + CapCut audio pitch shift ON) using `python tools/voice.py --file <script.txt> <out.mp3> --voice am_adam --speed 1.25`.
   - Always generate a clean WAV (`ffmpeg -y -i <src> -vn -ac 1 -ar 44100 <vname>_vo_clean.wav`) for lip-sync `ENV` and `tools/captions.py`.
6. **Background Music (`music/bgm.mp3`):** Always include `music/bgm.mp3` (`"bgm": "music/bgm.mp3"`, `"bgm_gain": 0.16` — also the default in `post.py` if omitted). `post.py` automatically loops or trims it to the exact video duration (`DUR`) with a smooth 1.5s fade-out at the end so it sits softly under the voiceover. (Set `"bgm": null` only if a specific video should have no BGM.)
7. **No Text Watermark:** Never add any text watermark or screen overlay.
8. **Upgraded Sceneries, Real Photos & In-World Channel Branding (`engine/studio_sets.py`):**
   - **Real Photos:** Whenever a character holds or looks at a photograph/poster/screen, use `make_photo_prop()` with an **actual rendered/composited character image** — never plain colored boxes.
   - **Full Town + Opening Pan:** For `"In this town..."` openings, build a rich multi-building town (`build_roblox_town()`) with roads, crosswalks, streetlights, detailed shops, and a colorful distant skyline, and open with an **elevated sweeping camera pan** across the town down onto the hero. Use `build_roblox_school_ext()` / `build_roblox_hospital_ext()` for full exterior establishing shots when the story visits a school or hospital.
   - **In-World Channel Picture Trademark (Image Only, Subtle Background):** Place ONLY the channel profile picture (`assets/channel_pfp.jpg`) — **NO visible text watermark** — subtly in the background of the 3D world (side rooftop billboard, off-center wall poster, desk magazine/newspaper, or phone screen), never as the main focus or a screen overlay. `tools/assemble.py` automatically places a subtle background picture-only prop if a section omits it.
