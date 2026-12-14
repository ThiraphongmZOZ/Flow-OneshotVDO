# Auto Make Short & Series Short — Dual-Skill Video Studio Rules

This workspace ships **TWO SEPARATE, specialized video skills** (auto-discovered via `.agents/skills.json` -> `skills/`):

- **Skill 1 — `auto-make-short` (`skills/auto-make-short/SKILL.md`):** Use for standalone informational YouTube Shorts (`03_EPISODES/` + `01_BRANDING_AND_PLAN/EPISODE_LOG.md`, `0 cr` Zero-Flow or Hybrid + smooth Thai narration + 9:16 subtitles + 7 Mood BGMs) and dedicated `<= 15s` One-Shot TikTok Basket (`05_EXPORTS_READY/TikTok_Basket/`).
- **Skill 2 — `series-short` (`skills/series-short/SKILL.md` — Google Flow Film Director v2):** Use whenever the user invokes `/series-short`, mentions `"series short"`, or asks in Thai/English for `"เขียนพล็อต"`, `"เขียนบทหนังสั้น AI"`, `"ทำสตอรี่บอร์ด"`, `"วางช็อต Google Flow"`, `"เช็กบท"`, `"ทำละครสั้น AI"`, `"เรื่องยาวต่อเนื่อง"`, `"ซีรีส์"`, `"จัดแสง/มุมกล้อง AI"`, `"วางเสียงหนังสั้น AI"`, or any **character-locked episodic AI short film / adventure / action series / viral micro-drama on Google Flow**. **ALWAYS keep long-form continuing series strictly separated from normal Shorts:** store projects in **`06_SERIES_PROJECTS/<Series_Slug>/Season_XX/SXXEXX_...`**, track cross-episode continuity/props/wardrobe in **`06_SERIES_PROJECTS/SERIES_MASTER_LOG.md`**, export to **`05_EXPORTS_READY/Series_Shorts/<Series_Slug>/Season_XX/`**, and enforce Story Plan Stop Gate, Tough Editor Pass, 3-Panel Flat-Lit Sheets + Clean Location Plates, 4-Part Lighting, 180° Axis + Damage/Prop Persistence Storyboard, Sequential Last-Frame / Jump To / Extend, 5-Layer Sound + 35mm Film Grain polish, and mandatory **`qa_1fps_motion.png` + `qa_cut_boundaries.png`** QA!

Always route cleanly to the matching skill first! Below are the workspace standards for `auto-make-short` (and shared safety/credit/logging rules for both skills):

## 1. Interactive Pre-Flight Intake (Always Ask Missing Choices Before Producing)
Before writing scripts or generating any media, check what the user has NOT specified yet and ask in ONE concise `ask_question` call (or numbered choices):
1. **Clip Format (`clip_format`):**
   - `short_standard` — คลิปสั้นทั่วไป (35–46 วิ, YouTube Shorts / TikTok) *(Recommended)*
   - `yt_shorts_series` — คลิป YouTube Shorts หลายซีนต่อเนื่อง (35–55 วิ, 4–8 ซีนล็อกตัวละครจาก Google Flow)
   - `tiktok_affiliate` — คลิป TikTok ปักตะกร้า One-Shot (`<= 15 วิ`, 8–15s แอ็กชันเร็ว SFX สนุก ส่งออกแยก `05_EXPORTS_READY/TikTok_Basket/`)
   - `custom` — กำหนดเอง
2. **Google Flow Credit Mode (`credit_profile`):**
   - **`zero` (`0 เครดิต — Zero-Flow`)** *(Recommended for knowledge/news/explainers)* — หาฟุตเทจจริง 4K/HD (`yt_clip`) + อัดหน้าจอเว็บจริง (`screen_video`) 100%, เสีย `0 cr`, ไม่ติดป้าย AI (`yt_contains_synthetic_media: false`)
   - **`eco` (`10–20 cr/คลิป`)** — เจน Flow `Veo 3.1 - Lite 8s` 1–2 ช็อตฮีโร่ + ตัดแบ่งครึ่งหลัง (`flow_slice`, `0 cr`) + ฟุตเทจจริง
   - **`balanced` (`20–35 cr/คลิป`)** — เจน Flow 2–3 ช็อต
   - **`series` (`40–75 cr/คลิป`)** — เล่าเรื่องต่อเนื่อง 4–5 ซีนจาก Flow ล็อกตัวละคร
3. **Product Link Gate (For `tiktok_affiliate` Only):** If `tiktok_affiliate` is chosen and no product URL (`affiliate_url`) was attached, ask for the product link (or allow `"ยังไม่มีลิงก์"` for web-researched specs).
4. **Target Channel (`target_channel`):** If `config.json -> youtube_upload.channels` has >1 channel and the user did not specify one, ask which channel to target (recommending by `niche`).
- *Smart Skip:* Never re-ask fields the user already stated in their prompt.
- Always check `01_BRANDING_AND_PLAN/EPISODE_LOG.md` first to avoid duplicate topics and maintain continuity.

## 2. Smooth Unbroken Natural Voiceover (Zero Chopped Syllables!)
- **NEVER produce choppy/clipped Thai voiceovers:**
  1. **Priority #1 (Recommended — Free Tier API Key):** Gemini 2.5 Flash TTS (`generate_voice_srt.py --engine gemini`), which uses `align_voice_audio.py` in **Unbroken Continuous Audio Mode (`1.20x`, 0 mid-track chops)** with adaptive silence detection (`-34dB → -30dB → -28dB`) — zero clipped Thai final consonants (`ครับ/นะ/ไหม`).
  2. **Priority #2 (Zero API Key):** Google Flow Voice (`flow_voice_preview` stitched via `stitch_flow_voices.py --speed 1.20` — uses gentle `-46dB` outer-edge trim + `0.05s` tail cushion + micro-fades, zero mid-sentence chops).
  3. **Priority #3 (Keyless Fallback):** `generate_voice_srt.py --engine edge` — now synthesizes the **entire script in ONE unbroken continuous pass** aligned through `align_voice_audio.py` (`0 chops`).
- Keep `voiceover_script.txt` at **9–10 crisp Thai lines** (~40–65 chars/line) so total duration at `1.20x` lands cleanly at **38–47 seconds** (strictly `< 50.0s`).

## 3. Mood-Matched BGM (7 Moods) & Expressive SFX (16 Effects)
Never default blindly to the same BGM for every video! Pick **`bgm_mood`** in `manifest.json` and matching SFX to fit the story's emotion:
- `tech` (`tech_pulse_default.wav`) — เทคโนโลยี / AI / ความรู้ทั่วไป | SFX: `whoosh`, `pop`, `ding`, `glitch_zap`
- `exciting` (`exciting_action.wav`) — ตื่นเต้น / ข่าวด่วน / แข่งขัน / เร่งจังหวะ | SFX: `whoosh`, `riser`, `boom_impact`, `swoosh_snap`
- `fun` (`tiktok_upbeat_fun.wav`) — สนุกสนาน / ปักตะกร้า TikTok / รีวิวของใช้ | SFX: `boing`, `pop_double`, `sparkle`, `cash_register`, `swoosh_snap`
- `calm` (`calm_ambient.wav`) — สงบ / สุขภาพ / จิตวิทยา / การนอน / ธรรมชาติ | SFX: `chime_calm`, `pop`, `ding`, `whoosh`
- `mystery` (`mystery_suspense.wav`) — ลึกลับ / สืบสวน / ทำไมถึงเป็นแบบนี้? / ความจริงซ่อนเร้น | SFX: `mystery_chime`, `tick_clock`, `riser`, `vinyl_stop`
- `dramatic` (`dramatic_cinematic.wav`) — ดราม่า / เตือนภัย / สถิติช็อก / วิทยาศาสตร์เข้มข้น | SFX: `boom_impact`, `riser`, `vinyl_stop`, `tick_clock`
- `happy` (`happy_lifestyle.wav`) — สดใส / สัตว์เลี้ยง / อาหาร / เคล็ดลับชีวิตประจำวัน | SFX: `pop`, `sparkle`, `ding`, `boing`

## 4. Mandatory Closing CTA & Channel-Agnostic Outro Rule
- **EVERY `short_standard` and `yt_shorts_series` episode MUST end its final line (`voiceover_script.txt`, final shot `subtitle_text`, closing `visual_cue` badge, AND `publishing.yt_pinned_comment`) with BOTH:**
  1. A concise **Follow/Subscribe prompt** (e.g., `กดติดตามไว้เลยครับ`)
  2. **ONE specific, thought-provoking or relatable question** that invites viewers to comment (e.g., *"แล้วคุณล่ะ เคยเจอแบบนี้ไหม? คอมเมนต์มาแชร์กันหน่อย!"*, *"ทุกวันนี้คุณใช้วิธีไหนอยู่ เม้นต์บอกกันหน่อยครับ!"*).
- **Channel-Agnostic Rule:** NEVER speak or display the channel name in voiceover, subtitles, closing badge, or thumbnail eyebrow so clips stay punchy and reusable across channels.
- **Zero greetings at start:** Open straight on the Hook at `0.0s` (never say "สวัสดีครับ" / "วันนี้จะมา...").

## 5. Non-Negotiable Visual Quality, 100% Shot Audit & Auto-Thumbnail
- **No static slideshows:** Every shot must be moving video (`shot_XX.mp4`).
- **Mandatory Full Visual QA Loop (Max 3 Rounds):** After `run_episode.py` passes `qa_check.py` (`passed_technical: true`), ALWAYS inspect **ALL THREE** visual outputs via `read_file`:
  1. `qa_contact_sheet.png` (6-frame Safe Zone verification)
  2. **`qa_all_shots.png` (EVERY SINGLE SHOT `1..N` in final 9:16 crop!)**
  3. `thumbnail.jpg` (High-CTR 9:16 cover `< 2 MB`, clean <= 3 text elements, zero clutter)
- **Ruthless Watermark & Text Audit:** If ANY shot shows a stock watermark (`STOCKPILOTS`, `Mixkit`, `StockSubmitter`, `MEDIAFUZE`, `Shutterstock`), ugly letterbox bars, baked English text colliding with Thai subtitles, or off-center subject — **replace or re-crop it at `0 cr` and re-run QA until 10/10 shots are spotless!**
- **Responsive Full-9:16 Overlays:** Keep all hooks, badges, and 2-line Thai subtitles centered cleanly inside the green Safe Zone (`120..960 px`, `220..1490 px`).

## 6. Credit Guard, Logging & Multi-Channel YouTube Upload
- Always run `credit_guard.py check` before calling `flow_generate` (`count: 1`, `resolution: "720p"`, `Veo 3.1 - Lite 8s` + `flow_slice` default; NEVER `Omni > 10s`), and `credit_guard.py record` for every Flow job.
- Always update `01_BRANDING_AND_PLAN/EPISODE_LOG.md` (`log_episode.py`) and `Content_Tracker.csv` to `Ready_To_Publish`, and deliver clickable `file:///` links to the `.mp4`, `thumbnail.jpg`, `qa_contact_sheet.png`, `publishing_pack.md`, and `EPISODE_LOG.md`.
- Never upload to YouTube before QA passes (`passed_technical: true` + visual inspection); always strictly verify the target `channel_id` before publishing!
