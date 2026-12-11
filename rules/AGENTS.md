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
   - **Cross-platform clean narration by default:** Avoid platform-specific shopping phrases inside main narration so one `.mp4` cross-posts cleanly to both YouTube Shorts and TikTok (put TikTok basket links/CTAs in `publishing_pack.md`, unless `tiktok_only_cta: true` is explicitly requested).
   - **Safe Zone 9:16 & Thai typography:** Render subtitles with Chrome Headless RGBA overlays (`Kanit-ExtraBold` / `IBM Plex Sans Thai Bold`) inside `X: 70–910 px`, `Y: 250–1450 px` so vowels/tone marks never collide and platform UI never obscures text or price badges.

4. **Natural Voiceover Priority:**
   - Prefer **Google Flow Voice** (`flow_voice_preview` with `voices/achird`, `voices/fenrir`, `voices/charon`, or `voices/aoede`, stitched via `stitch_flow_voices.py`) or **Gemini 2.5 Flash TTS** (`--engine gemini`) over robotic fallback TTS.
   - Mute all Fair Use third-party footage (`yt_clip` / `stock_video`) 100%; optionally preserve genuine ambient audio on Google Flow `ai_video` shots via `keep_ambient_audio: true` (`-18 dB`).
   - Always flag AI disclosure reminders in `publishing_pack.md` whenever photorealistic AI video shots are included.
