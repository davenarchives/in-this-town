# "In This Town" — 1:30 Viral Roblox Story Prompt

Tailored for our Blender 5.3 pipeline (`engine/studio_sets.py` + `CINEMATOGRAPHY_PLAYBOOK.md` + `WORKFLOW_RULES.md`) at a tight **1:30** viral pacing (~`320 – 360` words @ ~240 WPM).

---

## Copy-Paste Script Generator Prompt

```text
Write a high-retention, 1:30-minute "In This Town" Roblox short story script for my hero.

TOPIC / RULE: [insert bizarre town rule, OR say "pick a viral one"]
TARGET LENGTH: 1:20 – 1:35 (~320 – 360 words, read fast at ~240 WPM with zero dead air)
TONE / GENRE: [pick one: Heartwarming Tearjerker | Wholesome + Funny Punchline | Cute Rom-Com | Creepy-to-Chilling Twist]
MAIN CAST: Hero (my avatar) + 1–2 co-stars (e.g. best friend / crush / mysterious stranger / parent) + 2–3 named side characters

Follow this tight 1:30 STORY STRUCTURE:

1. THE 3-SECOND RULE HOOK (0:00–0:08 | ~25 words):
   - Start literally with "In this town, ..." (or "In this world, ...") + ONE bizarre, visual, concrete rule with a strict catch.
   - Zero throat-clearing, zero "Hey guys", zero "Today I'm gonna tell you..."
   - Designed for a sweeping aerial pan across our Roblox Town down onto the Hero.

2. 2–3 RAPID VISUAL EXAMPLES + TOWN CLUE (0:08–0:24 | ~55 words):
   - Give 2–3 specific, vivid examples of how named townspeople live with or abuse the rule.
   - Drop ONE mysterious town clue/lore detail that makes viewers immediately curious.

3. THE HERO'S CONTRAST + PERSONAL STAKE (0:24–0:40 | ~55 words):
   - Pivot with "My name is..." / "As for me..." / "Then there's me..."
   - Show why the Hero is the ONE exception or has a personal reason to care.
   - Plant 1 concrete visual prop or clue that pays off in the finale.

4. THE INCITING INCIDENT / RISKY CHOICE (0:40–0:55 | ~55 words):
   - Either the town's rule suddenly breaks (instant visual chaos!) OR the Hero makes a bold choice with a strict catch.
   - Include 1–2 short spoken dialogue lines for expressive close-ups + lip-sync.

5. THE BIG TWIST / REVEAL (0:55–1:12 | ~65 words):
   - Re-contextualize the clue from Acts 2 & 3 so everything suddenly clicks.
   - Deliver the twist visually through a concrete prop, face reaction, or physical reveal + 1–2 punchy spoken lines.

6. THE CLIMAX PAYOFF + KILLER CALLBACK ENDING (1:12–1:30 | ~65 words):
   - The Hero takes decisive physical action and shows the visual payoff.
   - End on a killer callback line to Act 1 or Act 3 (heartwarming tearjerker, laugh-out-loud punchline, or chilling final line that drives comments & rewatches).

WRITING & 3D ANIMATION RULES:
- Short, punchy spoken sentences (5–14 words each). Simple, conversational English that flows fast at ~240 WPM.
- Visual-first: every sentence must describe something visible we can animate in 3D (props, expressive faces, walking/running, weather shifts — no abstract inner monologues).
- Time-of-day lighting arc: shift moods cleanly across acts (Day -> Noon / Sunset -> Night) using `apply_viral_world(sc, mood=...)`.
- Keep locations to 2–4 rich, distinct sets (e.g. Town Square, Mansion Row, School, Cozy Interior). Never reuse sets from USED_ENVIRONMENTS.txt unless styled completely differently.

OUTPUT TWO THINGS:
A) CLEAN VOICEOVER SCRIPT — plain spoken text ONLY (no stage directions, no bold labels, no timestamps), ready to record or pass straight into `tools/voice.py`. Include exact word count at the bottom.
B) SCENE & SHOT BEAT SHEET — a compact table listing each beat with: Set & Time-of-Day (`day`/`noon`/`sunset`/`night`), Camera Angle, Characters & Emotions (`faces2/`), Key Prop, and Spoken Dialogue lines.
```

---

## Quick Channel Production Checklist (`WORKFLOW_RULES.md`)
- **Duration:** `1:20 – 1:35` (~`320 – 360` words @ ~`240 WPM`; own MP3 as-is or `tools/voice.py` offline Adam voice).
- **Resolution & Captions:** `1080×1920`, `30 fps`, 1-word bold white pop captions (`tools/captions.py`), auto-trimmed `music/bgm.mp3` (`bgm_gain: 0.16`), **no text watermark**.
- **In-World Branding:** Place `assets/channel_pfp.jpg` subtly once per video via `brand_billboard()`, `brand_poster()`, or `brand_newspaper()` (`engine/studio_sets.py`).
- **Cast:** Main Hero `c14`, custom co-star `c13` (pure white head + `mom` eyes), procedural `mkr()` characters for expressive speaking roles, and `c1`–`c12` side cast.
