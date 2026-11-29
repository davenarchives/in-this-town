# "In This Town" — 2–3 Minute Viral Roblox Story Prompt (v2)

Upgraded from studying `ref-1`–`ref-4` (98s–179s viral Roblox mini-movies, 420–700 words @ 220–275 WPM) and tailored for our upgraded Blender 5.3 pipeline (`engine/studio_sets.py` + `CINEMATOGRAPHY_PLAYBOOK.md` + `WORKFLOW_RULES.md`).

---

## Copy-Paste Script Generator Prompt

```text
Write a high-retention, 2-to-3 minute "In This Town" Roblox mini-movie story script for my hero.

TOPIC / RULE: [insert bizarre town rule, OR say "pick a viral one"]
TARGET LENGTH: 2:15 – 2:50 (~500 – 650 words, read fast at ~240 WPM with zero dead air)
TONE / GENRE: [pick one: Heartwarming Tearjerker | Wholesome + Funny Punchline | Cute Rom-Com | Creepy-to-Chilling Twist]
MAIN CAST: Hero (my avatar) + 1–2 co-stars (e.g. best friend / crush / mysterious stranger / parent) + 2–3 named side characters

Follow this exact 8-ACT MINI-MOVIE STRUCTURE (proven across 2–3 min viral Roblox stories):

1. THE 3-SECOND RULE HOOK (0:00–0:10 | ~30 words):
   - Start literally with "In this town, ..." (or "In this world, ...") + ONE bizarre, visual, concrete rule with a strict catch.
   - Zero throat-clearing, zero "Hey guys", zero "Today I'm gonna tell you..."
   - Designed for a sweeping aerial pan across our full Roblox Town down onto the Hero.

2. 3 RAPID VISUAL EXAMPLES + TOWN LORE (0:10–0:35 | ~85 words):
   - Give 3 specific, funny or vivid examples of how named townspeople live with or abuse the rule (e.g. "My classmate Tyler...", "My granddad...", "Two grandmas...").
   - Drop ONE mysterious town clue/lore detail that makes viewers immediately curious (e.g. a strange 1-letter sign, a 300-year-old receptionist, an old road nobody returns from).

3. THE HERO'S CONTRAST + PERSONAL STAKE (0:35–1:00 | ~90 words):
   - Pivot with "My name is..." / "As for me..." / "Then there's me..."
   - Show why the Hero is the ONE exception or has a deep personal reason to care.
   - Plant 1 concrete visual prop or clue that will pay off in the finale (e.g. a specific hoodie, a Polaroid camera, warm bread & coins, a bell sound, a strange habit).

4. THE INCITING INCIDENT / RISKY CHOICE (1:00–1:25 | ~80 words):
   - Either the town's rule suddenly breaks (instant visual chaos!) OR the Hero makes a bold/risky choice with a strict warning/rule attached.

5. THE RISING MONTAGE / EMOTIONAL BONDING (1:25–1:55 | ~110 words):
   - Give a crisp 3-to-5 beat visual montage (e.g. Monday / Tuesday / Wednesday / Thursday, OR a summer bonding montage, OR a frantic countdown/backstory reveal).
   - This is what makes a 2+ minute story hit 10x harder than a 60s Short — make the viewer genuinely care about the characters before the twist!
   - Include 2–3 short spoken dialogue lines for expressive close-ups + lip-sync.

6. THE BIG TWIST / HUMAN REVEAL (1:55–2:20 | ~85 words):
   - Re-contextualize the clue from Act 2 & Act 3 so everything suddenly clicks!
   - Deliver the twist through a visual prop (a real Polaroid photo, a hidden room/drawing, a physical transformation) + 1–2 punchy spoken lines.

7. THE CLIMAX ACTION + RESOLUTION (2:20–2:40 | ~65 words):
   - The Hero takes decisive physical action (rallies the town, hugs first in front of everyone, snaps one final photo & steps through the glowing door, walks down the forbidden road).
   - Show the visual payoff (crowd cheering, physical hug, emotional laugh, or eerie realization).

8. THE KILLER CALLBACK ENDING (2:40–2:55 | ~45 words):
   - Show the new normal in 1–2 sentences, then end on a killer callback line to Act 1 or Act 3 (heartwarming tearjerker, laugh-out-loud punchline, or chilling final line that makes viewers comment & rewatch).

WRITING & 3D ANIMATION RULES:
- Short, punchy spoken sentences (5–14 words each). Simple, conversational English that flows fast at ~240 WPM.
- Visual-first: every sentence must describe something visible we can animate in 3D (props, faces, hugs, sprinting, weather shifts — no abstract inner monologues).
- Weather & lighting arc: design the story to shift moods across acts (e.g. Sunny Day -> Pouring Rain / Dusk -> Warm Golden Interior / Night Party Lights).
- Real story props: include at least ONE hero prop we can render with real artwork/photos (a Polaroid photo of characters, a hand-drawn picture, a shop sign, a newspaper).
- Keep locations to 3–5 rich, distinct sets (e.g. Full Roblox Town, School Locker Hallway, Cozy Stocked Shop, Rainy Main Street, Warm Night Room/Hospital). Never reuse sets from USED_ENVIRONMENTS.txt unless styled completely differently.

OUTPUT TWO THINGS:
A) CLEAN VOICEOVER SCRIPT — plain spoken text ONLY (no stage directions, no bold labels, no timestamps), ready to record or paste straight into TTS. Include exact word count at the bottom.
B) SCENE & SHOT BEAT SHEET — a compact table listing each act/beat with: Set & Time-of-Day/Weather, Camera Angle (Aerial Pan / Low-Angle Sprint / OTS / High-Angle / ECU), Characters & Acting/Emotions, Key Prop/Photo, and Spoken Dialogue lines.
```

---

## Quick Channel Production Checklist (`WORKFLOW_RULES.md`)
- **Duration:** `2:00 – 2:55` (~`480 – 650` words @ ~`240 WPM`, voiceover used as-is, no pause cutting).
- **Resolution & Captions:** `1080×1920`, `30 fps`, 1-word bold white pop captions (`tools/captions.py`), auto-trimmed `music/bgm.mp3` (`bgm_gain: 0.16`), **no flat watermark**.
- **In-World Branding:** Place `assets/channel_pfp.jpg` naturally once per video via `brand_billboard()`, `brand_poster()`, or `brand_newspaper()` (`engine/studio_sets.py`).
- **Cast:** Main Hero always `c17`, Yuna/co-star `c16` (pure white head + `mom` eyes), boy+girl background couples (`c5`+`c11`, `c12`+`c13`, `c14`+`c15`, `c7`+`c9`).
