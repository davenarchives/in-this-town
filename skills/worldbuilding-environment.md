---
name: worldbuilding-environment
description: Build lively, grounded, lore-accurate 3D Roblox worlds (towns, schools, plazas, shops, hospitals, neighborhoods) in Blender 5. Distilled from scenario-labs/skills (scenario-roblox-environment) and arjun988/blender-skills (lighting, environment, set dressing).
---

# Worldbuilding & Environment Skill (Lively Roblox Worlds in Blender 5)

Never build flat untextured boxes floating in an empty blue void. Every exterior and interior set MUST pass these 6 environment gates before rendering stills:

## 1. Three-Layer Depth Composition (Zero Bare Horizons!)
Every exterior camera view must show **three distinct depth layers**:
- **Foreground (0–12 units):** Raised sidewalks with curbs (`Z=0.10–0.24`), zebra crosswalks, streetlamps, benches, trash cans, hedges, flower beds, parked blocky cars, and **walking/reacting background Roblox NPCs** (`c1`–`c16`) so the town feels alive.
- **Midground Hero Architecture (12–45 units):** Never plain 1-box cubes! Every building needs:
  - Foundation plinth (`+0.8` wide, `1.0` tall) + horizontal belt trim between floors
  - **Stepped / pitched roofs** (terracotta, slate, or roof railings) — never bare flat slabs
  - **Depth on doors & windows:** recessed/framed double doors, window sills, awnings, portico columns, 2nd-floor balconies, and readable 3D signs (`HIGH SCHOOL`, `+ HOSPITAL +`, `MANSION STORE`, `LEMONADE $1`)
  - **Perimeter dressing:** stone-pillar gates with glowing lanterns, trimmed boxwood hedges, trees flanking driveways.
- **Background Horizon (50–110 units):** Rolling green hills + colorful distant city skyline towers with window bands so the horizon is never an empty sky cutoff.

## 2. Lively Town Rule (Towns Must Feel Alive!)
A town is NOT empty buildings:
- Always include **1 central landmark** visible in the opening aerial pan (marble roundabout fountain, clock tower, town plaza statue, or school entrance).
- Always populate streets with **2–5 animated background NPCs** (walking sidewalks, chatting in boy+girl pairs, shopping, or reacting) and **1–3 vehicles** (parked cars on driveways/curbs or moving down the lane).
- Match the town's architecture to the **exact story lore** (e.g., *Billionaire Row* = white/gold mansions + fountains + sports cars; *High School* = tan brick + clock + locker hallway; *Cozy Village* = warm wood shops + cobblestone + glowing lanterns).

## 3. Grounding & Zero-Floating Audit (CRITICAL!)
- **Every single prop, billboard, poster, tree, car, and character MUST rest solidly on a real surface (`Z=0` or exact parent roof/table top).**
- Never place a rooftop billboard at `(X, Y)` without verifying `X` and `Y` lie strictly inside the supporting roof's footprint — or better yet, mount a **grounded sidewalk poster stand** (`Z=0`, twin steel posts into concrete) or flush interior **wall poster / desk magazine**.
- Never let grass/ground poke through floors (`floor top Z >= 0.08` above ground `Z=0`).

## 4. Warm Light, Cool Shadow (Aim the Sun First!)
Inspired by `scenario-roblox-environment` & `arjun988/blender-skills/lighting`:
- **Daytime Exterior:** Aim a **warm golden `SUN`** (`energy ~ 2.6–2.8`, RGB `(1.0, 0.93, 0.80)`, sharp `angle = 3.5°`) at a 3/4 front-side angle so facades catch warm highlights and porticos/columns cast crisp shadows. Balance with **cool sky-tinted `AREA` fills** (`RGB (0.88, 0.94, 1.0)`, lower energy `1400–1600`) so shadows stay cool and readable — never flat grey.
- **Interiors:** Never overexpose small rooms (keep `AREA` fill `800–1400` in small rooms, `2000–2600` in large halls). Use warm hanging lamps (`(1.0, 0.86, 0.52)`) for cozy shops/bedrooms and bright white ceiling strips (`(1.0, 0.99, 0.95)`) for school hallways & hospitals.
- **Mood Shifts Across Acts:** Shift lighting energy/color across the story's emotional arc (Sunny Day → Sunset / Rainy Dusk → Midnight / Warm Golden Finale).

## 5. Dressed Interiors (Zero Empty Rooms!)
- **School Hallway:** Rows of teal lockers on both walls, ceiling fluorescent strips, tiled floor, backlit exit doors (`build_school_locker_hallway()`).
- **Showrooms / Shops:** Checkered marble or wood floor, service counter + bell/cash, stocked colorful wall shelves, gold/wood pillars (`build_cozy_shop_interior()`).
- **Bedrooms / Nurseries / Hospitals:** Bed/crib + pillow + blanket, nightstand with lamp/vase/magazine, framed wall art, glowing window.

## 6. Subtle In-World Channel Trademark
Place ONLY `assets/channel_pfp.jpg` (image-only, **zero visible text**) once per video on a grounded background prop (`brand_poster`, `brand_magazine`, `brand_newspaper`, `brand_phone`, or flush-mounted `brand_billboard`) — never floating, never center-stage.

## 7. Upgraded V2 Backgrounds + Original Proven Character Pipeline (NEVER Break Characters!)
- **Keep Original Character, Color & Motion Workflow Untouched:**
  - Always keep `anim_kit.py` characters at **native `scale = 1.0`** (never shrink characters to `0.44` — scale V2 sets instead via `studio_sets.build_town_v2_native()` / `build_school_v2_native()`!).
  - Always keep `view_transform = 'Standard'`, `look = 'None'`, `exposure = -0.62` (proven natural skin tones & clothing colors — never force `AgX` + heavy compositor saturation that bleaches faces and shifts shadows blue!).
  - **Cast faces:** Keep `c1`–`c15` on their **native original Roblox faces & skin tones (`ImpChar`)**; keep **`c17` Hero** on `anim_kit.py`'s auto-sampled linear skin + `emotion` faces, and **`c16` Isa** on her original `mom` eyes. Never overwrite `c1`–`c15` with raw sRGB tuples!
- **Upgrade ONLY the Backgrounds & Sets (NEVER Hardcode the Same Set!):**
  - **NO hardcoded `"DINER"` / one-size-fits-all town!** Build the **exact neighborhood/location described word-for-word in the script** (e.g. a Mansion Neighborhood Row for *"everyone has a mansion"*, a School Campus for school stories, a Market Village for village stories) using `engine/materials_v2.py` (`mat_brick`, `mat_cobble`, `mat_wood_planks`, `mat_clapboard`, `mat_terrazzo`, `mat_grass_rich`, `mat_asphalt`, `mat_shingles`).
  - **ZERO floating 3D words/text in the animation** (no floating `"HUSS!"`, `"?"`, `"$1,000!"`, etc. in 3D space — only grounded real-world signs like building/box labels; let the 1-word pop captions carry all spoken text!).

## 7. Roblox Stud-Scale Proportions & Reusable World Builders (`engine/studio_sets.py`)
Grounded in Brookhaven / Bloxburg architectural proportions (`1` Roblox stud ≈ `1.27` Blender units at native `anim_kit.py` avatar height `~7.0` BU):
- **Standard Residential / Classroom Floor:** `10–12` BU (`8–9` studs), doorway min `5.5` BU tall × `3.0` BU wide, recessed windows (`0.25–0.35` BU depth with sills & mullions — never flush flat walls!).
- **Town Square (`build_town_square(k, loc)`):** Wide cobblestone plaza (`64×54` BU), central stone fountain, Clocktower Town Hall focal point (`~34` BU tall, `1.8×` taller than flanking 2-story `18` BU recessed storefronts), lamp posts, and benches.
- **Luxury Mansion Row (`build_mansion_row(k, loc)`):** `13–18` BU luxury floors (`10–14` studs), Cantilevered Modern Glass & Infinity Pool Mansion (protruding 2nd floor, thin `0.3` BU charcoal aluminum mullions, stepping stones), Grand Columned Estate Manor, Victorian Navy Mansion, and `18` BU wide asphalt road with crosswalks.
- **School (`build_school_v2_native(col, loc)`):** Wide `8`-stud locker hallway + classroom rhythm with recessed windows and vertical pillar accents.
- **Cozy Interior (`build_cozy_interior(k, loc)`):** Wood plank floor, wainscot lower walls, recessed daylight window, dining table + chairs, woven rug, and warm pendant lamp.
