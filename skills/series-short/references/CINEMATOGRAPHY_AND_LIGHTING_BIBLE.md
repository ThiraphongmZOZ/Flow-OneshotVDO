# Cinematography, Lighting Bible & Continuity Blocking (`CINEMATOGRAPHY_AND_LIGHTING_BIBLE.md`)

Synthesized from *ScreenWeaver*, *Youri van Hofwegen*, *LTX Studio*, *Prompt Architects*, and *AI Shot Studio* craft standards.

---

## 1. Art Direction DNA & Reference Sheet Engineering (Step 3)

Lock visual assets ONCE before generating video clips:

### 1.1 Art Direction DNA (60:30:10 Rule)
- **60% Dominant Palette:** Environment walls, sky, street concrete, ambient atmosphere.
- **30% Secondary Palette:** Characters, vehicles, wardrobe, foreground props.
- **10% Accent Color:** Story focal points (e.g., bright green-yellow taxi, blue electrical sparks, warm candle glow, glowing palm).
- **Realism Micro-Prompts (Kill AI Plastic Look):** `natural 180-degree shutter motion blur, cinematic 24fps cadence, visible skin pores / individual fur strands, wet living eyes with natural catch-lights, subtle micro-pauses before reactions, authentic contact shadows`.

### 1.2 3-Panel Character Turnaround Sheet (Flat Lighting + Neutral Gray)
- **Layout:** `16:9` 3-panel split: **Left = Full Body Front** | **Center = Full Body Back** | **Right = Tight Straight-On Portrait** (gives the model ONE crystal-clear front face to copy without multi-face confusion).
- **Lighting & Background Lock:** Strictly **flat, even studio lighting** on a **solid neutral medium-gray background** — NEVER bake orange sunset or harsh dramatic shadows into a character sheet, or those baked colors corrupt night/daylight scenes later!
- **Micro Anchor Details:** Embed 1–2 tiny auditable anchor traits (mole on cheekbone, silver ring, lip scar, black-tipped ringed tail, pale cream-silver mane) used to verify identity across every cut.
- **Google Flow Character Avatar Tip:** When uploading to Google Flow's square `ตัวละคร` avatar slot, upload a **single full-frame portrait** (not a wide multi-pose sheet that gets cropped into two tiny subjects!). Keep the 3-panel turnaround sheet for local Nano Banana Keyframe generation & Ingredients.

### 1.3 Clean Location Plate (Empty Set)
- Generate an **empty location establishing plate (ZERO characters)** locking exact road width, left/right building geometry, curb placement, vehicle positions, and motivated lighting contrast so the set never morphs or flips across shots!

---

## 2. The 4-Part Fixed Lighting Sentence (NEVER Write Vague "Cinematic Lighting")

Write **ONE literal 4-part lighting sentence per scene** and paste it **verbatim** into EVERY shot prompt of that scene (keeping light direction locked to the same side!):

```text
[1. Physical Source] + [2. Exact Direction] + [3. Hard/Soft Quality] + [4. What Stays Dark]
```

| Lighting Style | Physical Characteristics | Ready-to-Use 4-Part Sentence |
| :--- | :--- | :--- |
| **Overcast Street Realism** | Even diffused sky light, soft grounded contact shadows | `Natural bright overcast Bangkok sky light from directly overhead, soft diffused daylight illuminating concrete and wet metal, deep grounded dark contact shadows tucked tightly beneath tires, paws, and shophouse awnings.` |
| **Rembrandt Lighting** | 45-degree key light creating cheek triangle on shadow side | `Single warm key light from high upper-left 45 degrees, soft directional falloff leaving a small triangle of light on the shadow cheek, deep moody shadows consuming the right half of the face and background.` |
| **Chiaroscuro / Low-Key** | High-contrast single lamp, pitch-black background | `Single harsh overhead tungsten bulb from top-right, hard crisp shadow edges, extreme contrast letting the entire background drop into near pitch black.` |
| **Split Lighting** | 90-degree side key splitting face half bright / half dark | `Hard key light entering strictly from 90 degrees screen-left, sharp shadow boundary bisecting the face, opposite right side completely submerged in dark shadow.` |
| **Rim / Backlight** | Edge glow separating silhouette from dark set | `Strong cool backlight from behind the subject's shoulders, crisp glowing rim along hair and fur edges, moody underexposed foreground and dark background.` |
| **Practical Motivated** | Visible in-frame lamp/screen/sparks casting real spill | `Warm amber tungsten desk lamp practical on screen-left casting localized soft glow across foreground hands, contrasting cold dark blue ambient spill in the dim room behind.` |

---

## 3. Focal Length by Emotion & Verified Camera Vocabulary (Step 4)

| Focal Length | Visual Behavior | Emotional Effect | Prompt Phrase |
| :---: | :--- | :--- | :--- |
| **14–24mm (Wide)** | Expansive space, slight edge distortion | Scale, threat, isolation, unease | `wide 18mm lens, deep depth of field, expansive spatial tension` |
| **35mm (Story Standard)** | Balanced subject + environment relationship | Grounded documentary cinema | `35mm lens, environmental medium shot, natural film perspective` |
| **50mm (Human Eye)** | Honest facial proportions, zero distortion | Sincerity, neutral truth | `50mm prime lens, natural human-eye perspective` |
| **85–135mm (Telephoto)** | Compresses background closer, creamy bokeh | High tension, eyewitness zoom, intimacy | `85mm-135mm telephoto lens, compressed background, shallow depth of field` |

### Camera Movement Vocabulary & The 2–3 Modifier Rule
- **Hard Cap:** Combine at most **2–3 camera modifiers per shot** (e.g., `low-angle, 85mm telephoto lens, slow optical push-in`). Never put conflicting movements in one shot!
- **Approved Cinema Moves:** `slow dolly push-in`, `slow dolly pull-back`, `dolly zoom (vertigo)`, `rack focus foreground to background`, `lateral truck left/right`, `slow 180-degree arc`, `over-the-shoulder tracking`, `whip pan`, `15-degree Dutch tilt`, `subtle organic handheld tremor on impact`.
- **Anti-Hallucination Rule:** Never write `"a cameraman holding a handheld camera"` (AI draws hands holding a DSLR inside the frame!).

---

## 4. 180-Degree Axis, Active Eyeline Match & Damage Persistence

Every Storyboard Table MUST lock these 4 continuity fields across every single cut:

1. **180-Degree Axis Lock:** Explicitly declare side-of-screen placement in EVERY shot and reverse-angle prompt:
   - Example: `180-degree axis locked: Cats always on screen-left looking/moving screen-right; T-Rex always on screen-right facing screen-left; green-yellow taxi parked screen-right behind the silver sedan.`
2. **Active Battle Eyeline Rule:** During active confrontation or dialogue, characters MUST lock eyelines onto each other (or the threat) — NEVER turn backs on an active threat to stare at the camera! (Save camera-facing gaze strictly for post-victory/comedic endings or deliberate fourth-wall formats.)
3. **Causal Eyeline Order:** `Look -> Object` | `Action -> Impact` | `Strike -> Stumble -> Full Knockdown Fall -> Aftermath` (NEVER skip the climax knockdown beat!).
4. **Damage & Prop State Carry-Over:** Track physical set changes in the storyboard table (e.g., `S1: Silver sedan intact -> S1 end: Silver sedan hood crushed & smoking -> S2–S4: Silver sedan MUST stay crushed & smoking whenever visible!`).
