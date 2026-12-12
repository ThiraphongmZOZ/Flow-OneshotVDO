---
name: auto-make-short
description: >-
  End-to-end automated vertical video studio (YouTube Shorts & dedicated <=15s TikTok Basket, 9:16 1080x1920)
  with interactive intake (Clip Format, Credit Mode including 0-credit Zero-Flow 100% real footage, Target Channel,
  and Mood-Matched 7-BGM / 16-SFX audio), unbroken continuous smooth Thai/Unicode voiceovers (Gemini 2.5 Flash TTS,
  Google Flow Voice, or single-pass continuous Edge-TTS), mandatory closing follow + thought-provoking comment CTA,
  responsive full-9:16 Chrome Headless RGBA subtitles, auto high-CTR 9:16 thumbnails, all-shot visual QA audit
  (qa_all_shots.png + qa_contact_sheet.png), continuous EPISODE_LOG.md, and multi-channel YouTube Shorts upload.
  Activate whenever the user gives a topic, runs /auto-make-short, or asks to auto-produce a short vertical video.
---

# Auto Make Short — End-to-End Automated Vertical Video Factory (v2.0)

Take a single topic from the user, interactively confirm **Clip Format + Credit Mode (including `0 cr` Zero-Flow!) + Target Channel** (and product link for TikTok Affiliate), pick the matching **BGM Mood & SFX**, produce a QA-verified `1080×1920` (9:16) `.mp4` + High-CTR 9:16 `thumbnail.jpg`, audit EVERY single shot visually, and continuously record every episode in `EPISODE_LOG.md`.

## References (Load On Demand)

- Interactive Intake & Clip Format Blueprints (`short_standard`, `yt_shorts_series`, `tiktok_affiliate`, `custom`): [CLIP_FORMATS.md](./references/CLIP_FORMATS.md)
- Google Flow Credit Optimization & Budget Guard (`zero` 0 cr / `eco` / `balanced` / `series`, `Veo 3.1 - Lite` 2-for-1 slicing, `Flow_Library`): [CREDIT_OPTIMIZATION.md](./references/CREDIT_OPTIMIZATION.md)
- YouTube Shorts Auto-Upload (Persistent Browser Session + API v3 + Multi-Channel Identity Lock): [YOUTUBE_UPLOAD.md](./references/YOUTUBE_UPLOAD.md)
- Production rules (H.C.B.R., 3–5s pacing, 7-Mood BGM & 16-SFX matrix, Outro CTA, Safe Zone): [VIDEO_CREATION_RULES.md](./references/VIDEO_CREATION_RULES.md)
- Copyright Fair Use, AI disclosure labels (YouTube/TikTok/Meta), Affiliate & YPP: [COPYRIGHT_AND_AI_POLICY.md](./references/COPYRIGHT_AND_AI_POLICY.md)
- Pre-export Quality Gate checklist: [QUALITY_GATE_CHECKLIST.md](./references/QUALITY_GATE_CHECKLIST.md)
- Complete `manifest.json` schema & examples: [MANIFEST_SCHEMA.md](./references/MANIFEST_SCHEMA.md)

---

## Stage 0A: Interactive Intake Gate (MANDATORY BEFORE PRODUCTION)

Whenever the user sends a topic (via `/auto-make-short <topic>` or natural language), bundle any unspecified choices into **ONE concise `ask_question` call** (or numbered message) before scripting:

1. **Clip Format (`clip_format`)** *(skip if already specified)*:
   1. **คลิปสั้นทั่วไป (`short_standard`)** *(Recommended)* — 35–46 วิ, โพสต์ได้ทั้ง YouTube Shorts & TikTok
   2. **คลิป YouTube Shorts หลายซีนต่อเนื่อง (`yt_shorts_series`)** — 35–55 วิ, 4–8 ซีนต่อเนื่องจาก Google Flow ล็อกตัวละคร/แสงเดียวกัน
   3. **คลิป TikTok ปักตะกร้า One-Shot (`tiktok_affiliate` — แยกโฟลว์เฉพาะ!)** — **ไม่เกิน 15 วิ (`8–15s`)**, แอ็กชันเร็ว SFX สนุก (`boing`, `sparkle`, `cash_register`) ส่งออกแยก `05_EXPORTS_READY/TikTok_Basket/`
   4. **กำหนดเอง (`custom`)** — ระบุความยาว สไตล์ หรือจำนวนซีนเอง
2. **Google Flow Credit Mode (`credit_profile`)** *(skip if already specified)*:
   1. **`zero` — ฟรี `0 เครดิต` (Zero-Flow — หาฟุตเทจจริง 4K/HD + อัดหน้าจอ 100%)** *(Recommended for knowledge, trends, news, health & explainers — ไม่เสียเครดิต Flow และไม่ติดป้าย AI!)*
   2. **`eco` — ประหยัดสุด (`10–20 cr/คลิป`)** — เจน Flow 1–2 ช็อตฮีโร่ (`Veo 3.1 - Lite 8s`) + ตัดครึ่งหลัง (`flow_slice`, `0 cr`) + ฟุตเทจจริง
   3. **`balanced` — สมดุลคุณภาพ-งบ (`20–35 cr/คลิป`)** — เจน Flow 2–3 ช็อต
   4. **`series` — ซีรีส์หลายซีนต่อเนื่อง (`40–75 cr/คลิป`)** — เจน Flow 4–5 ซีนล็อกตัวละคร
3. **Product Link Gate (For `tiktok_affiliate` Only):**
   - If `clip_format == "tiktok_affiliate"` AND no product URL (`affiliate_url`) was attached, ask for the product link (TikTok Shop / Shopee / Lazada / official URL + optional promo price/USP). Allow `"ยังไม่มีลิงก์"` to use verified web specs instead.
4. **Target Channel Routing (Multi-Channel Support):**
   - Check `config.json -> youtube_upload.channels`. If **more than 1 channel** is configured and the user did not name a channel, ask which channel to target (recommending by `niche`) and set `manifest.json -> target_channel`.
5. **Check Past History & Remaining Credits:**
   - Read `<WS>/01_BRANDING_AND_PLAN/EPISODE_LOG.md` (avoid duplicate topics & maintain continuity) and check remaining credits via `python "<SCRIPTS>/credit_guard.py" status --workspace "<WS>"`.

---

## Stage 0B: Bootstrap Workspace & Episode Folder

Let `<SCRIPTS>` be the `scripts/` folder beside this `SKILL.md`, and `<WS>` be the user's workspace directory.

1. If `<WS>/config.json` does not exist yet, initialize the workspace once:
   ```bash
   python "<SCRIPTS>/init_studio.py" --workspace "<WS>"
   ```
   *(Creates studio folders, `config.json`, `EPISODE_LOG.md`, `CREDIT_LEDGER.md`, `Content_Tracker.csv`, downloads Thai bold fonts `Kanit-ExtraBold`, generates `safe_zone_9x16_guide.png`, and synthesizes **all 7 Mood BGMs + 16 Studio SFX**.)*
2. Allocate the next episode folder:
   ```bash
   python "<SCRIPTS>/new_episode.py" EP01 Short_English_Slug --workspace "<WS>" --format short_standard
   ```
3. Only if `credit_profile != "zero"` (i.e., using Google Flow), verify MCP readiness via `flow_status` (`signed_in: true`, `frontend.ok: true`).

---

## Stage 1: Research, Fact-Check & Clean Footage Discovery

1. Verify real facts, statistics, specs, and prices via web search (never fabricate data or prices).
2. For `zero` (`0 cr`), `short_standard`, and `tiktok_affiliate`, search clean **short HD footage (`8s–360s`)** via `yt-dlp`:
   ```bash
   yt-dlp --force-ipv4 "ytsearch6:<clean documentary / official demo / scientific clip>" --flat-playlist --print "%(id)s | %(duration)s | %(channel)s | %(title)s"
   ```
   - Prefer **official educational / scientific / documentary / museum / government / brand demo channels** over watermarked stock preview uploads (`STOCKPILOTS`, `StockSubmitter`, `Mixkit`, `MEDIAFUZE`).
   - Avoid 2-hour 4K compilations (slow download / timeout risk); pick short `9s–360s` clips.

---

## Stage 2: Author Script, Mood-Matched Audio, Storyboard & `manifest.json`

Create inside `<WS>/03_EPISODES/EPxx_Slug/`:

1. **`voiceover_script.txt`**:
   - `short_standard`: **9–10 crisp Thai lines** (~40–65 chars/line) so continuous `1.20x` lands at **38–46 seconds** (`< 50.0s`).
   - `yt_shorts_series`: 4–8 continuous scenes (35–55s).
   - `tiktok_affiliate`: Dedicated **`<= 15s` One-Shot** (2–4 ultra-tight lines or 1–2 high-activity Flow clips with `audio_mode: "flow_native"` or `1.28x` Gemini TTS).
   - **Zero Greetings:** Open directly on the Hook at `0.0s`.
   - **MANDATORY Engagement Outro Rule (Channel-Agnostic):**
     - **NEVER mention or show the channel name** in voiceover, subtitles, closing badge, or thumbnail eyebrow!
     - **ALWAYS end the final line** with **BOTH** a concise Follow/Subscribe cue (`กดติดตามไว้เลยครับ`) **AND one specific thought-provoking or relatable question** that sparks comments:
       - *ความรู้/หักความเชื่อ:* `"กดติดตามไว้เลยครับ แล้วคุณล่ะ เคยเชื่อแบบนี้มาก่อนไหม? คอมเมนต์มาเล่ากันหน่อย!"`
       - *สุขภาพ/ชีวิตประจำวัน:* `"กดติดตามไว้เลยครับ ทุกวันนี้คุณใช้หน้ากากแบบไหนกันฝุ่น? เม้นต์บอกกันหน่อย!"`
       - *ข่าว/กระแส:* `"กดติดตามไว้เลยครับ แล้วแถวบ้านคุณเจอปัญหานี้หนักแค่ไหน? คอมเมนต์เช็กอินกันหน่อย!"`
       - *เทคโนโลยี/AI:* `"กดติดตามไว้เลยครับ คุณคิดว่าฟีเจอร์นี้จะเปลี่ยนชีวิตเราได้จริงไหม? เม้นต์คุยกัน!"`
       - *ลึกลับ/วิทยาศาสตร์:* `"กดติดตามไว้เลยครับ ถ้าเลือกได้ คุณอยากให้เราไขความลับเรื่องอะไรต่อ? เม้นต์ทิ้งไว้เลย!"`
     - Mirror the closing question inside `manifest.json -> publishing.yt_pinned_comment` and final shot `visual_cue.label` (e.g., `"กดติดตาม + เม้นต์แชร์เลย!"`).

2. **Choose Mood-Matched BGM (`bgm_mood`) & Expressive SFX (16 Sounds!):**
   Always match `bgm_mood` (in `manifest.json`) and per-shot `sfx` to the topic's emotion — **never hardcode `tech` for every topic!**

   | Content Mood / Genre | `bgm_mood` (in `manifest.json`) | Generated Track (`04_SHARED_ASSETS/BGM/`) | Best Matching `sfx` Values |
   | :--- | :---: | :--- | :--- |
   | เทคโนโลยี / AI / อธิบายความรู้ทั่วไป | `"tech"` | `tech_pulse_default.wav` | `whoosh`, `pop`, `ding`, `glitch_zap`, `click` |
   | ตื่นเต้น / ข่าวด่วน / แข่งขัน / เร่งจังหวะ | `"exciting"` | `exciting_action.wav` | `whoosh`, `riser`, `boom_impact`, `swoosh_snap`, `pop_double` |
   | สนุกสนาน / TikTok ปักตะกร้า / รีวิวของใช้ | `"fun"` | `tiktok_upbeat_fun.wav` | `boing`, `pop_double`, `sparkle`, `cash_register`, `swoosh_snap` |
   | สงบ / สุขภาพ / จิตวิทยา / ธรรมชาติ / นอนหลับ | `"calm"` | `calm_ambient.wav` | `chime_calm`, `pop`, `ding`, `whoosh` |
   | ลึกลับ / สืบสวน / ทำไมถึงเป็นแบบนี้? / เรื่องแปลก | `"mystery"` | `mystery_suspense.wav` | `mystery_chime`, `tick_clock`, `riser`, `vinyl_stop` |
   | ดราม่า / เตือนภัย / สถิติช็อก / วิทยาศาสตร์เข้มข้น | `"dramatic"` | `dramatic_cinematic.wav` | `boom_impact`, `riser`, `vinyl_stop`, `tick_clock` |
   | สดใส / สัตว์เลี้ยง / อาหาร / เคล็ดลับชีวิตประจำวัน | `"happy"` | `happy_lifestyle.wav` | `pop`, `sparkle`, `ding`, `boing` |

3. **`storyboard.md` & `manifest.json`**: Follow [MANIFEST_SCHEMA.md](./references/MANIFEST_SCHEMA.md). Always populate `clip_format`, `credit_profile` (`"zero"` | `"eco"` | `"balanced"` | `"series"`), `bgm_mood`, `target_channel`, `summary_note`, `thumbnail` (punchy 2-line High-CTR cover without channel name), `publishing` (`yt_contains_synthetic_media: false` when `credit_profile == "zero"`), and 100% moving-video shots.

*Mandatory Pre-Generate Credit Gate:* Run BEFORE any Flow generation or pipeline run:
```bash
python "<SCRIPTS>/credit_guard.py" check "<WS>/03_EPISODES/EPxx_Slug" --workspace "<WS>"
```

---

## Stage 3: Smooth Unbroken Natural Voiceover Generation (Zero Chopped Syllables!)

All 3 engines now guarantee **smooth unbroken speech** without clipped Thai final syllables:

1. **Priority #1 (Recommended — Free Gemini API Key in `config.json`):**
   ```bash
   python "<SCRIPTS>/generate_voice_srt.py" "<WS>/03_EPISODES/EPxx_Slug/voiceover_script.txt" --engine gemini --workspace "<WS>"
   ```
   *(Uses `align_voice_audio.py` **Unbroken Continuous Audio Mode (`1.20x`, 0 chops)** with adaptive silence detection `-34dB → -30dB → -28dB` + 180s timeout retry.)*
2. **Priority #2 (Free, Zero API Key — Google Flow Voice):**
   - Call `flow_voice_preview` line by line (`voices/achird`, `voices/fenrir`, `voices/charon`, `voices/aoede`, `voices/autonoe`), copy to `02_audio_and_srt/flow_lines/line_01.wav..NN.wav`, and run:
     ```bash
     python "<SCRIPTS>/stitch_flow_voices.py" "<WS>/03_EPISODES/EPxx_Slug" --speed 1.20
     ```
   *(Uses gentle `-46dB` outer-edge-only trim + `0.05s` tail cushion + micro-fades + single master loudnorm — zero mid-sentence chopping or volume jumps.)*
3. **Priority #3 (Keyless Fallback — Continuous Single-Pass `edge-tts`):**
   ```bash
   python "<SCRIPTS>/generate_voice_srt.py" "<WS>/03_EPISODES/EPxx_Slug/voiceover_script.txt" --engine edge --workspace "<WS>"
   ```
   *(Synthesizes the full script in ONE continuous reading aligned via `align_voice_audio.py` — 0 chops!)*
4. **TikTok One-Shot / Series Native Flow Speech (`audio_mode: "flow_native"`):**
   After downloading Flow clips, run `python "<SCRIPTS>/build_timings_from_clips.py" "<WS>/03_EPISODES/EPxx_Slug"`.

---

## Stage 4–6: Acquire Moving Video, Overlays, Compose, 9:16 Thumbnail & QA

- **Zero-Credit (`zero`) One-Command Run:**
  ```bash
  python "<SCRIPTS>/run_episode.py" "<WS>/03_EPISODES/EPxx_Slug" --workspace "<WS>" --engine auto
  ```
- **Hybrid / Flow (`eco` / `balanced` / `series`):**
  1. Generate `ai_video` shots via `flow-mcp` (`count: 1`, `resolution: "720p"`, `Veo 3.1 - Lite 8s`), record each with `credit_guard.py record`, copy to `01_raw_footage/shot_XX.mp4`.
  2. Run `python "<SCRIPTS>/run_episode.py" "<WS>/03_EPISODES/EPxx_Slug" --workspace "<WS>" --skip-voice` (or `--skip-assets` if all clips already downloaded).

---

## Stage 7: Mandatory All-Shot Visual QA Self-Correction Loop (Max 3 Rounds)

1. Verify `qa_report.json` shows `"passed_technical": true`, `"static_image_shots": []`, AND `"outro_cta_check": {"passed": true}` (zero outro warning!).
2. **Mandatory Visual Inspection via `read_file` (Inspect ALL THREE images!):**
   - **`qa_contact_sheet.png`** — verify Safe Zone (`120..960`, `220..1490`), clean Thai vowels/tones, seamless lower gradient.
   - **`qa_all_shots.png`** — inspect **EVERY SINGLE SHOT `1..N`** in final 9:16 crop! Catch and ruthlessly replace ANY shot with stock watermarks (`STOCKPILOTS`, `StockSubmitter`, `Mixkit`, `MEDIAFUZE`), baked English text colliding with subtitles, ugly letterbox bars, or off-center subject (`0 cr` replacement or FFmpeg smart crop!).
   - **`thumbnail.jpg`** — verify clean High-CTR 9:16 cover (`< 2 MB`, unobstructed focal subject, bold 2-line headline + key fact, zero channel name).
3. Exhaust **0-credit fixes first** (replace `yt_clip`, adjust `clip_start_sec`, FFmpeg center/offset crop, subtitle line break `\n`, `bgm_mood`, or voice `--speed`) and re-run `compose_video.py` + `qa_check.py` until **10/10 shots + thumbnail pass cleanly**.

---

## Stage 8 & 9: Deliver, Log & Multi-Channel YouTube Shorts Auto-Upload

1. Finalize `01_BRANDING_AND_PLAN/EPISODE_LOG.md` & `Content_Tracker.csv` to `Ready_To_Publish`:
   ```bash
   python "<SCRIPTS>/log_episode.py" "<WS>/03_EPISODES/EPxx_Slug" --workspace "<WS>" --status Ready_To_Publish --note "<concise Thai summary>"
   ```
2. Deliver clickable `file:///` links to `FINAL.mp4`, `THUMBNAIL.jpg`, `qa_contact_sheet.png`, `qa_all_shots.png`, `publishing_pack.md`, and `EPISODE_LOG.md`, and offer to upload to the configured target channel.
3. When uploading to YouTube Shorts (`upload_youtube.py` or `browser` subagent on `studio.youtube.com`), strictly lock and verify the target `channel_id` first (see [YOUTUBE_UPLOAD.md](./references/YOUTUBE_UPLOAD.md)).
