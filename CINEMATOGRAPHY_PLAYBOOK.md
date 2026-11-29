# Cinematography & Worldbuilding Playbook (Learned from Reference Videos 1–4)

Read this alongside `WORKFLOW_RULES.md` and `SKILL.md` before building **Video #4 and all future stories**.

---

## 1. Camera Grammar & Shot Variety (Never Flat Eye-Level All The Way!)
Mix these 5 shot types across every 60–90 s story so the eye never gets bored:
1. **Sweeping Opening Establisher ("In this town..."):** Elevated aerial pan across a full multi-building town/street (`build_roblox_town()` in `engine/studio_sets.py`) with colorful skyline, crosswalks, streetlights, and moving background characters — swooping down onto the Hero.
2. **Low-Angle Dynamic Action:** Low camera (`z = 1.6–2.4`, wide lens `20–22 mm`) tracking a character **sprinting** down a locker-lined school hallway or pouring-rain main street (e.g., `ref-4` 11.6s, 36.2s, 56.0s).
3. **Over-the-Shoulder (OTS) Dialogue:** Place camera slightly behind/beside Character A's shoulder (`lens = 26–28 mm`) looking past them at Character B across a counter, desk, or doorway (`ref-1` 21s/30s, `ref-2` 46s, `ref-4` 41s) — **never** let Character A's head block Character B's face.
4. **High-Angle / Overhead Story Beats:** Looking down at a crowd gathered outside a building, a character running in the rain, or two characters in a small room (`ref-1` 65s, `ref-2` 133s, `ref-3` 11s).
5. **Punchy Extreme Close-Ups (ECU) on Twists & Emotions:** Tight `30–34 mm` lens with subtle `±3°–5°` Dutch roll + micro-shake on shock/horror/betrayal reveals (`ref-2` 141s, `ref-3` 86s/95s, `ref-4` 51s/60s/75s).

---

## 2. Worldbuilding Density & Lighting (Zero Empty Grey Rooms!)
- **Layered Backgrounds:** Every exterior must have **foreground props** (sidewalk, fence, streetlights, benches, parked cars, trees), **midground hero buildings** (brick/wood/tan facades with window mullions, doors, awnings, signs), and **distant skyline/hills** so the horizon is never bare.
- **Dressed Interiors:**
  - **School Hallways:** Rows of teal/blue **lockers** on both walls, bright overhead ceiling light strips, terrazzo/tiled floors, bulletin boards, classrooms doors (`ref-4` 21s/36s).
  - **Shops / Cafes / Counters:** Wooden counters with service bell/register, **stocked wall shelves** with colorful boxes/jars/bottles, warm hanging lamps (`ref-1` 21s/38s).
  - **Bedrooms / Cozy Rooms:** Warm golden lamp glow (`(1.0, .86, .58)`), brick/wood walls, framed pictures, bed with real blanket & pillow (`ref-1` 101s/164s, `ref-3` 120s/161s).
- **Mood & Time-of-Day Contrast:** Shift sky & lighting across acts (e.g. **bright sunny day** for setup → **cool rainy dusk** for conflict/twist → **warm golden interior / party string lights / sunset** for emotional climax, like `ref-4`).

---

## 3. Real Story Props (Never Abstract Colored Boxes!)
- **Photos / Polaroids / Framed Pictures:** Always use `make_photo_prop()` from `engine/studio_sets.py` with an **actual rendered character image or illustrated PNG** UV-mapped onto the card (`ref-2` 126s treehouse photo, `ref-3` 145s drawing).
- **In-World Text & Signs:** Readable 3D/emissive signs (`HIGH SCHOOL`, `+ HOSPITAL +`, shop signs, `CLOSED` boards, sticky notes) facing the camera cleanly.
- **Diegetic Channel Watermark:** Place `assets/channel_pfp.jpg` naturally inside the world once per video via `brand_billboard()`, `brand_poster()`, or `brand_newspaper()` — never as a flat screen overlay.

---

## 4. Physical Character Acting
Go beyond standing & waving:
- **Hugs / Comfort:** Both arms wrapped forward (`uaRX/uaLX ~ -65`, `uaRZ/uaLZ` inward) with characters standing close (`ref-4` 6s/16s/80s).
- **Sprinting / Chasing:** Fast `run()` cycle + forward torso lean (`tX ~ 18–24`) moving down a street or hallway (`ref-4` 11s/36s/56s).
- **Doorway Reveals:** Character stepping through a brightly backlit open door (`ref-2` 119s).
- **Lying in Bed / Hospital:** Always **`heading = 180., tilt = +85.`** (face UP toward `+Z`, head on pillow at `+Y`, `z = 2.45`) and track `HEADP['hero']` for close-ups!

---

## 5. Pacing & Captions
- **Cut rhythm:** 1.5 s – 3.5 s per shot (tighter `0.8 s – 1.5 s` cuts on fast reveals & emotional punches).
- **Captions:** Bold white 1-word pop captions with thick black outline centered in the lower-middle third (`tools/captions.py`), matching `ref-1`–`ref-4`.
