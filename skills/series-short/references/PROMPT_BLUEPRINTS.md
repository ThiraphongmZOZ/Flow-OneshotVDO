# Series Short — Cinematic Prompt Blueprints & Anti-Drift Reference

Practical prompt engineering cookbook combining **AI Video School (Google Flow / Veo)** techniques with field-tested identity & physics guardrails.

---

## 1. The 6-Element Cinematic Prompt Formula

Every Google Flow video prompt MUST clearly cover these 6 elements in natural film-director prose:

```text
[1. Cinematography] + [2. Subject] + [3. Action] + [4. Context] + [5. Style, Lighting & Ambiance] + [6. Audio & Dialogue]
```

| # | Element | What to Write | What to AVOID |
| :-: | :--- | :--- | :--- |
| 1 | **Cinematography** | Shot size (`medium close-up`, `low-angle tracking shot`), lens optics (`70-200mm telephoto`, `35mm anamorphic`, `shot on ARRI Alexa`), camera motion (`smooth optical telephoto zoom-in`, `gentle pan left`, `subtle natural micro-tremor on ground impact`) | Writing `"a cameraman holding a handheld camera"` (causes AI to render human hands holding a DSLR inside the frame!) |
| 2 | **Subject** | Paste `Core Character Prompt` (exact muted fur/skin tone, face geometry, eyes, markings, posture) | Writing internal code names (`ChubbyTabby`, `Hero01`) that AI prints onto signs/cars; vague color words like `"golden"` for a cool grey-brown cat! |
| 3 | **Action** | **EXACTLY ONE** physically plausible 5–8s action beat with clear cause-and-effect (e.g., *T-Rex slams foot down → dust kicks up → cat lowers into crouch & other cat hisses*) | Packing 3–4 sequential plot twists into 8 seconds; impossible mid-air hovering or giant scale jumps |
| 4 | **Context** | Exact continuous setting (e.g., *gridlocked Bangkok shophouse avenue, cracked grey asphalt, stopped silver sedan and green-yellow taxi, overhead power lines*) | Changing lighting, road width, or architectural region between consecutive scenes |
| 5 | **Style, Lighting & Ambiance** | Natural overcast daylight, realistic contact shadows under paws/tires, subtle drifting dust haze, authentic film grain, zero CGI gloss | Over-stylized buzzwords (`hyper-glossy 8K Unreal Engine neon HDR`) when aiming for raw eyewitness realism |
| 6 | **Audio & Dialogue** | Exact physical foley (`heavy earth-shaking footstep impact, rattling car suspension, distant car alarms, rushing wind gust, sharp feline hiss — zero music, zero voiceover`) OR `Core Voice Prompt` + emotion verb right before speech | Mixing background music inside raw eyewitness shots; omitting audio cues (causes random unwanted music/chatter) |

---

## 2. Three-Block Modular Prompting Template (`SERIES_BIBLE.md`)

Always save these 3 modular blocks per series so every episode stays 100% visually & sonically cohesive:

```markdown
### Block 1: Core Character Prompt (Physical Identity Only)
- Character A: [exact anatomy, face shape, eye color, fur/hair exact hue + explicit anti-drift exclusion, tail/build — NO temporary wardrobe]
- Character B: [exact anatomy, signature mane/silhouette, expression, markings — NO temporary wardrobe]

### Block 2: Core Style & Camera Prompt
- [Real cinema camera / telephoto lens spec, lighting weather lock, natural shadow & grain rules, zero text/subtitles/camera-hands]

### Block 3: Core Audio / Voice Prompt
- [SFX-only foley palette OR exact Voice Prompt timbre/pace/accent + emotional dialogue cues]
```

---

## 3. Continuity Prompt Patterns (AI Video School 4 Techniques + Keyframe-First)

### Pattern A: Keyframe-First (`Frames` Start Frame — Highest Likeness!)
1. Generate `9:16` Start Keyframe directly from real character reference photos via Nano Banana (`0 video cr`).
2. Verify 100% face & scale match visually with the user.
3. Open prompt with:
   > `Starting directly from the first frame, exact same [subjects] and exact same [location]. In continuous natural real-time motion, [1 clear physical action beat with realistic cause-and-effect]... Smooth optical [zoom-in / pan / pull-back]... Audio: ONLY realistic [specific SFX], zero music, zero voiceover.`

### Pattern B: Last-Frame-to-First-Frame (Seamless Continuous Multi-Shot Action)
1. Extract a crisp non-blurred frame **`0.25s` before the end** of Shot `N` (`ffmpeg -ss <dur-0.25> -i shot_N.mp4 -vframes 1 next_start.jpg`).
2. Inspect `next_start.jpg` to confirm eyes & faces are sharp.
3. Attach as **Start Frame** in `Frames to Video` for Shot `N+1` and describe the **immediate physical continuation**!

### Pattern C: `Jump To` (New Location or New Time of Day)
- **New Location (always put new location FIRST!):**
  > `Inside a dimly lit convenience store at night, [Core Character Prompt] pauses near the snack aisle...`
- **Same Location, New Time:**
  > `Same Bangkok shophouse intersection, but now it's golden late sunset. [Action]...`
- **Hard Rule:** Always branch `Jump To` from the original Opening Hero Shot — never chain `Jump To` → `Jump To` → `Jump To`.

### Pattern D: `Extend` (Continuous Movement / Dramatic Ending Pull-Back)
- Trim the previous shot **while the subject is mid-motion** (never frozen standing still!).
- Outro Pull-Back Prompt (`Veo 2 Fast 10 cr` or `Omni`):
  > `Camera slowly pulls back smoothly down the dusty avenue as [subjects] hold their triumphant stance, drifting smoke and debris settling gently in the wind.`

---

## 4. Content-Filter Safe Rewrites & Post-Production Fixes
- **Avoid accidental filter triggers:** Replace `"intimate camera movement"` → `"gentle camera motion"`; replace `"violent blood/gore"` → `"high-impact cinematic dust shockwave, debris scattering, dramatic knockout stumble"`.
- **Unwanted AI Subtitles:** Never rely solely on `"no subtitles"` — inspect every clip in `qa_1fps_motion.png`; if stray text appears, trim/crop or clean via CapCut `Video > AI Remove (Quick Brush)`.
- **Voice Consistency (when dialogue is used):** Combine >= 10s of best character voice takes → clone via ElevenLabs or replace cleanly in post-production; strip unwanted baked AI music with CapCut Vocal/Music Separation.
