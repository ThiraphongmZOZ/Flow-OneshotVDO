# Master Video Creation Rules (H.C.B.R. + Shorts Pacing SOP)

Reference standards enforced by `auto-make-short` for high-retention vertical videos on **YouTube Shorts** and **TikTok**.

---

## 1. Idea Selection & Content Pillars (60% Copy & Develop Rule)

- Spend **60% of research effort** selecting proven **Outlier** concepts (3–5x channel average views) from global sources (YouTube, TikTok, Kickstarter, Product Hunt, Reddit) and adapting them cleanly for your target audience.
- Score every topic out of 5 before writing (target **>= 4/5**):
  1. **Strong 3s Hook (+1):** Opens curiosity or challenges a common belief in 1 sentence.
  2. **Clear Visual Proof (+1):** The contrast or mechanism is visually obvious without paragraphs of text.
  3. **Everyday Relevance (+1):** Solves a real pain point (bills, heat, desk setup, productivity, study/work).
  4. **Clear Twist (+1):** Includes a genuine `But` pivot and surprising `Reveal`.
  5. **Actionable Value (+1):** Naturally triggers Saves, Shares, Comments, or Affiliate intent.
- **Recommended 3-Pillar Balance (for Tech & Innovation channels):**
  - **P1 Problem-Solving Gadgets (35%):** Drives TikTok Shop Affiliate & comments.
  - **P2 Free AI / IT Tricks (35%):** Drives Saves & Shares (algorithm boost).
  - **P3 Tech & Innovation Stories (30%):** Drives broad YouTube Shorts reach.
- **Hard Rule:** Never narrate raw spec sheets. Always tell **"Problem → Twist → Real Outcome."**

---

## 2. H.C.B.R. Script Model (Target 30–42 Seconds)

| Section | Window | Role | Hard Rule |
| :---: | :---: | :--- | :--- |
| **H — Hook** | `00:00–00:04` | Open curiosity / pattern interrupt | **Zero greetings** (no "Hello", "สวัสดีครับ", "วันนี้จะมา..."). Start on the hook at `0.0s`. |
| **C — Context** | `00:04–00:14` | Establish relatable pain or setup | Tight 2–3 sentences, max ~10 seconds. |
| **B — But** | `00:14–00:18` | Twist or breakthrough reveal | Clear pivot ("แต่จริงๆ แล้ว...", "But in reality..."). |
| **R — Reveal** | `00:18–00:40` | Mechanism, payoff & closing CTA | Visual demonstration + **Do NOT say the channel name** — end simply with a quick **Follow/Subscribe prompt (`กดติดตาม`) + 1 thought-provoking question** for viewers to comment. |

- **Line formatting for `voiceover_script.txt`:**
- Write **1 subtitle beat per line** (**30–65 characters**, hard max 120 characters for `flow_voice_preview`).
- Use natural spoken language; avoid stiff written prose.
- **No Channel Name in Outro:** Never name the channel in the final line or closing badge — close concisely with a **Follow/Subscribe cue + 1 open question** that sparks viewer curiosity and comments.

---

## 3. Visual Pacing & Moving Footage Rule

- **No static slideshows:** Every shot must be a real moving video clip (`.mp4`).
- **3–5 Second Visual Change Rule:** Cut camera angles, footage, or screen zoom every 3–5 seconds.
- **Literal Visual Match:** Every spoken concept must match what appears on screen immediately.
- **Visual Cues:** Use high-contrast red arrows (`#FF2D2D`), dashed circles, or floating price/feature badges over moving footage.
- **0–4s Hook Headline:** Place a balanced 1–2 line Hook box inside the upper Safe Zone (`Y: 295–480 px`).

---

## 4. Audio Mixing Standards

| Track | Level | Rule |
| :--- | :---: | :--- |
| **Main Voiceover** | `-14 LUFS` | **Unbroken Continuous Mode (0 chops):** Gemini 2.5 Flash TTS (`1.20x`), continuous single-pass `edge-tts`, or gentle `-46dB` outer-edge-trimmed Flow Voice with micro-fades — NEVER chop Thai final syllables! |
| **Flow Native Ambient** | `-18 dB` | Preserve genuine AI-generated environmental SFX on `ai_video` shots (`keep_ambient_audio: true`) when no conflicting speech exists. |
| **Background Music (BGM)** | `-24 dB` | Instrumental only (zero vocals), warm low-passed — **pick `bgm_mood` matching the topic** (`tech`, `exciting`, `fun`, `calm`, `mystery`, `dramatic`, `happy`). |
| **Transition & Mood SFX** | `-14 dB` | Match the emotion (`whoosh`, `swoosh_snap`, `riser`, `boom_impact`, `vinyl_stop`, `glitch_zap`, `tick_clock`, `pop`, `pop_double`, `ding`, `sparkle`, `mystery_chime`, `chime_calm`, `boing`, `cash_register`, `click`). |
| **Third-Party Demo Clips** | **Muted 100%** | Always mute `yt_clip` / `stock_video` source audio. |

---

## 5. Subtitles & 9:16 Safe Zone (`1080 × 1920 px`)

- Render subtitles using Chrome Headless transparent `1080×1920 RGBA` overlays (`Kanit-ExtraBold` / `IBM Plex Sans Thai Bold`) so complex scripts (like Thai above/below vowels and tone marks) never collide.
- Style: `#FFFFFF` fill + thick `#000000` outer stroke + `#FFE600` (yellow) or `#00E5FF` (cyan) keyword highlights + subtle lower dark scrim for legibility over bright scenes.
- **Unified YouTube Shorts + TikTok Safe Zone:**
  - Safe inner box: `X: 70–910 px`, `Y: 250–1450 px`
  - Hook title band: `Y: 295–480 px`
  - Subtitle band: `Y: 1135–1380 px` (1–2 short lines max)
  - Avoid red danger zones: top `0–250 px`, bottom `1450–1920 px` (caption & TikTok Shop basket), right `910–1080 px` (Like/Comment/Save/Share buttons).

---

## 6. Export Specs & Golden Numbers KPI (48-Hour Review)

- **Export:** `1080×1920` (9:16), `30 fps`, MP4 (`H.264`, `yuv420p`, `CRF 18`, `+faststart`), Audio `AAC 44.1/48 kHz 192 kbps`, zero watermarks.
- **Golden Numbers Benchmark (Check 48h after posting):**

| Clip Length | Stay to Watch Target | AVD Target |
| :---: | :---: | :---: |
| `< 15s` | `>= 75%` | `>= 150%` |
| `16–29s` | `>= 75%` | `>= 100%` |
| `30–44s` *(Primary)* | `>= 75%` | `>= 90%` |
| `45–60s` | `>= 75%` | `>= 75%` |

- **Diagnosis:** Low `Stay to Watch` → fix 0–3s Hook & opening frame. Low `AVD` → tighten Context & speed up visual cuts. Both pass → Double Down with a sequel within 7 days.
