# 5-Layer Sound Design, Thai/Veo Dialogue & Post-Production Realism Polish (`SOUND_DESIGN_AND_POST_POLISH.md`)

Synthesized from *Vinc.ai*, *Jacob Nordin*, *Google Veo 3 Documentation*, *ScreenWeaver*, *Loopdesk*, and *Invideo AI* workflows.

---

## 1. Dialogue Framing & Thai Audio Workflow (Google Flow / Veo 3)

### 1.1 Dialogue Blocking Rule
- **Keep two talking faces OUT of the same close-up frame** (AI confuses which mouth should move).
- Use **Over-the-Shoulder (OTS)** showing the back of the listener's head, then cut cleanly to dedicated **Reaction Shots** so editors can craft natural J-cuts and L-cuts.

### 1.2 Veo 3 Native Audio 5-Part Formula
Limit to **1 crisp sentence per 5–8s clip**:
```text
[Speaker ID] + [Short spoken line] + [Tone & emotion delivery] + [Timing cue] + [Negative audio: quiet room, no background music]
```

### 1.3 Thai Dialogue Best Practices (Two Tiers)
- **Tier 1 — Native Thai inside Veo 3 (Short punchy lines):**
  - Prefix explicitly with `Thai dialogue: "..."` plus phonetic romanization in parentheses, e.g.:
    `Thai dialogue: "วันนี้อากาศดีนะ" (wan-nee aa-gat dee na)`
  - **NEVER mix English words inside a Thai sentence** — spell every loanword strictly in Thai script (`คอมพิวเตอร์`, not `computer`) so Veo does not switch to an English accent mid-sentence!
- **Tier 2 — Serious Drama / 100% Exact Thai Emotion (3-Step Directed Voice Performance):**
  1. Record human cadence baseline (real pauses, breath, emotional timing).
  2. Convert/clone voice timbre cleanly (ElevenLabs / Voice Clone) if needed.
  3. Block scenes with OTS, reaction shots, and atmospheric coverage, then lay clean Thai dialogue + continuous Room Tone in post-production.

---

## 2. The 5-Layer Cinematic Sound Architecture (50% of Film Realism!)

AI video lacks physical **Weight, Friction, and Space**. Treat AI-generated clip audio as a **scratch track** (or base foley foundation) and layer/master properly in post-production (`FFmpeg` / `CapCut` / `DaVinci Resolve`):

| Layer | Role | Concrete Execution |
| :-: | :--- | :--- |
| **1. Room Tone** | *"Invisible Glue"* that hides jump cuts | Lay 1 continuous ambient room/street tone track across the entire scene — NEVER allow digital absolute zero silence (`-inf dB`) between cuts! |
| **2. Foley** | Adds physical **Weight & Friction** | Three sub-groups: **Feet** (paws/boots matching surface: asphalt, metal hood, gravel), **Moves** (cloth rustle, fur wind), **Props** (metal crunch, glass shatter, spark crackle). |
| **3. Ambience** | Builds the world outside the frame | Distant traffic hum, fading car alarms, rain on glass, wind through city alleys. |
| **4. Dialogue / VO** | Primary mix anchor | Mix dialogue first, then duck/EQ music around vocal frequencies (`300Hz–3kHz`). |
| **5. Score + SFX + Intentional Silence** | Emotional punch & transition glue | Add score LAST. Use **Risers**, **Whooshes**, and **Sub-Bass Impacts** directly on cut frames, plus **0.5–1.0s Intentional Silence** right before a twist/climax! |

### J-Cuts, L-Cuts & Loudness Standards
- **J-Cut (Audio leads video by `0.5–2.0s`):** Next scene's sound (e.g., electric spark hum, distant roar, door slam) starts BEFORE the picture cuts — erases abrupt cut shock!
- **L-Cut (Audio lingers over next shot by `0.5–2.0s`):** Current dialogue or impact tail carries smoothly over the listener's reaction shot.
- **Mix Order:** `Room Tone -> Ambience -> Foley -> Dialogue -> Score -> Intentional Silence`
- **Dynamic Range Tip:** Let intense action beats hit `-13.5 LUFS` and quiet aftermath/tension scenes breathe at `-18 LUFS` (overall social export loudness **`-14 LUFS`**; cinema **`-24 LUFS`**). Always check on **both headphones AND phone speakers**!

---

## 3. Seamless Editing & Realism Polish Pipeline (Remove the "AI Plastic Look")

### 3.1 Editing Techniques That Hide AI Cuts
- **Cut on Action:** Trim static 0.5–1.0s lead-ins and trailing freezes! Cut right in the middle of motion (mid-leap, mid-impact, mid-head-turn) so kinetic momentum carries the viewer seamlessly across the cut.
- **Match Cut (50% Opacity Alignment):** Stack Clip B over Clip A at `50% opacity` in CapCut/DaVinci to align silhouettes, horizons, or motion vectors pixel-for-pixel before restoring `100%`.
- **Invisible Cut & Micro-Movement:** Hide cuts behind whip-pans or foreground pass-bys; add subtle `100% -> 104%` smooth-ease zoom to any static shot so frames stay alive.

### 3.2 Strict 5-Step Post-Production Polish Order
1. **Clean Artifacts First:** Remove stray AI subtitles/watermarks (`CapCut > Video > AI Remove > Quick Brush`) and strip unwanted baked music (`Vocal/Music Separation`).
2. **Upscale BEFORE Grading (MANDATORY!):** Upscale `720p -> 1080p/2K/4K` (`Lanczos` or AI upscale) FIRST — grading compressed 720p footage amplifies banding and macroblocking!
3. **Color Match Across Cuts:** Normalize exposure, black levels, and white balance across all shots so Clip 1, 2, 3, and 4 share one identical camera sensor look.
4. **Apply Cinematic LUT / Grade at `50–70%` Intensity ONLY (NEVER `100%`!):** AI clips already have baked contrast (not flat Log). Gently pull back synthetic oversaturation, deepen milky blacks slightly, and protect highlight roll-off.
5. **Final Unifying Layer (`Micro-Blur + 35mm Film Grain / Halation`):** Apply tiny optical softening (`0.3–0.5px` blur or mild film weave) + subtle **35mm Film Grain** across the entire master timeline so every separate AI clip fuses into ONE continuous reel of real film!

### 3.3 Mandatory Director's Pre-Publish Audit
- **1-FPS Motion Strip (`qa_1fps_motion.png`) + Cut-Boundary Strip (`qa_cut_boundaries.png`):** Inspect first, middle, last frames AND exact `cut - 0.1s | cut + 0.1s` frames for every transition (verify 180° screen direction, damage persistence, paws/fingers/eyes, zero gibberish text).
- **Mute Test:** Watch the full edit on MUTE first — if story, spatial geography, and emotional payoff are 100% crystal clear without sound, picture editing passes!
