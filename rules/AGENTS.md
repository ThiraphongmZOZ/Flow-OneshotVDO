# Auto Make Short — Production Workspace Rules

When producing vertical short-form videos (YouTube Shorts & TikTok) using the `auto-make-short` skill:

1. **Interactive Intake & Product Link Gate (Always Ask Before Building When Unspecified):**
   - Activate `skills/auto-make-short/SKILL.md` whenever the user supplies a topic, runs `/auto-make-short`, or requests a short video.
   - **If the user has NOT specified the clip format yet**, pause and ask which format they want before writing scripts or generating media: (1) คลิปสั้นทั่วไป (`short_standard`), (2) คลิป YouTube Shorts หลายซีนต่อเนื่อง (`yt_shorts_series`), (3) คลิป TikTok ปักตะกร้า (`tiktok_affiliate`), or (4) กำหนดเอง (`custom`).
   - **If `tiktok_affiliate` is chosen and no product link (`affiliate_url`) was attached yet**, ask the user for the product link before scripting (allowing them to reply "ยังไม่มีลิงก์" to use web-researched specs instead).
   - Check `01_BRANDING_AND_PLAN/EPISODE_LOG.md` before starting a new episode so topics are never duplicated unintentionally and multi-part series stay consistent.

2. **Always Run the End-to-End Automated Pipeline (Topic → Verified 1080×1920 MP4 → Logged):**
   - If the workspace has not been initialized yet (no `config.json` or `03_EPISODES/`), run `init_studio.py` first to create folders, `EPISODE_LOG.md`, Thai bold fonts, starter SFX/BGM, and the 9:16 Safe Zone overlay.
   - Always execute the **3-round QA self-correction loop** (`qa_check.py` technical report + direct visual inspection of `qa_contact_sheet.png` via `read_file`) before delivering the final `.mp4`.
   - Always update `01_BRANDING_AND_PLAN/EPISODE_LOG.md` via `log_episode.py` (categorized by clip format with a concise continuous note) upon completion.

3. **Non-Negotiable Video Quality Standards:**
   - **No static slideshows:** Every shot must use real moving video (`shot_XX.mp4`) — combining Google Flow (`flow-mcp`) shots with real `yt-dlp` 3–4s Fair Use clips, HD stock video, or live scrolling `screen_video`.
   - **H.C.B.R. / P.A.D.C. script discipline:** Start immediately on the Hook at `0.0s` (zero greetings like "สวัสดีครับ"), cut visuals every 3–5 seconds (or continuous linked scenes for `yt_shorts_series`), and never fabricate product specs or prices.
   - **Channel-Agnostic Outro Rule:** Never speak or display the channel name at the end of a clip — close concisely by asking viewers to **press Follow/Subscribe (`กดติดตาม`)** and leaving **one thought-provoking question** to spark comments.
   - **Cross-platform clean narration by default:** Avoid platform-specific shopping phrases inside main narration so one `.mp4` cross-posts cleanly to both YouTube Shorts and TikTok (put TikTok basket links/CTAs in `publishing_pack.md`, unless `tiktok_only_cta: true` is explicitly requested).
   - **Safe Zone 9:16 & Thai typography:** Render subtitles with Chrome Headless RGBA overlays (`Kanit-ExtraBold` / `IBM Plex Sans Thai Bold`) inside `X: 70–910 px`, `Y: 250–1450 px` so vowels/tone marks never collide and platform UI never obscures text or price badges.

4. **Google Flow Credit Discipline (Save 60–85% Credits Without Losing Quality):**
   - **Always pass `count: 1` and `resolution: "720p"`** on `flow_generate` (never rely on Flow's default `count: 2` which doubles cost).
   - Default to **`Veo 3.1 - Lite` (`8s` = `10 cr` flat)** for Hook & Hero shots, and extract a 2nd beat at `0 cr` via `flow_slice` + reuse evergreen clips via `library_clip` (`04_SHARED_ASSETS/Flow_Library/`) + real `yt_clip` / `screen_video` / `stock_video` (`0 cr`). Reserve **`Omni 1.2 Flash`** (`5s–8s` max — NEVER `>10s` double-rate zone!) only for character-locked continuity scenes.
   - Run `credit_guard.py check` before queuing Flow jobs and log every actual generation via `credit_guard.py record` so `01_BRANDING_AND_PLAN/CREDIT_LEDGER.md` tracks daily/monthly remaining budget accurately.
   - In QA Loop, exhaust **0-credit fixes** first (subtitle/badge/trim/real clip swap) and respect `max_retries_per_episode`.

5. **Natural Voiceover Priority:**
   - Prefer **Google Flow Voice** (`flow_voice_preview` with `voices/achird`, `voices/fenrir`, `voices/charon`, or `voices/aoede`, stitched via `stitch_flow_voices.py`) or **Gemini 2.5 Flash TTS** (`--engine gemini`) over robotic fallback TTS.
   - Mute all Fair Use third-party footage (`yt_clip` / `stock_video`) 100%; optionally preserve genuine ambient audio on Google Flow `ai_video` shots via `keep_ambient_audio: true` (`-18 dB`).
   - Always flag AI disclosure reminders in `publishing_pack.md` whenever photorealistic AI video shots are included.

6. **Multi-Channel YouTube Shorts Auto-Upload Discipline (Stage 9):**
   - Never upload a video to YouTube before `qa_report.json` shows `"passed_technical": true` AND visual inspection of `qa_contact_sheet.png` passes.
   - When multiple channels are defined in `config.json -> youtube_upload.channels`, always confirm or match `target_channel` in Stage 0A Intake (by channel `niche`) and verify the target channel before uploading (via `channel_id` Identity Lock in API mode, or explicit Switch Account step in Browser Studio mode).
   - Always populate full `yt_title`, `yt_description`, `yt_tags`, `target_channel`, and `yt_contains_synthetic_media` (`true` when AI video shots are present) in `manifest.json`.
   - Use `upload_youtube.py` (`--channel <key>`) so `upload_receipt.json`, `EPISODE_LOG.md` (with channel badge + live Shorts URL), `Content_Tracker.csv`, and `Published_Archive/` always stay synchronized.
