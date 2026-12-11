# Auto Make Short — Production Workspace Rules

When producing vertical short-form videos (YouTube Shorts & TikTok) using the `auto-make-short` skill:

1. **Always Run the End-to-End Automated Pipeline (Topic → Verified 1080×1920 MP4):**
   - Activate `skills/auto-make-short/SKILL.md` whenever the user supplies a topic or requests a short video.
   - If the workspace has not been initialized yet (no `config.json` or `03_EPISODES/`), run `init_studio.py` first to create folders, download Thai bold fonts, synthesize starter SFX/BGM, and build the 9:16 Safe Zone overlay.
   - Always execute the **3-round QA self-correction loop** (`qa_check.py` technical report + direct visual inspection of `qa_contact_sheet.png` via `read_file`) before delivering the final `.mp4`.

2. **Non-Negotiable Video Quality Standards:**
   - **No static slideshows:** Every shot must use real moving video (`shot_XX.mp4`) — combining Google Flow (`flow-mcp`) hero shots with real `yt-dlp` 3–4s Fair Use clips, HD stock video, or live scrolling `screen_video`.
   - **H.C.B.R. script discipline:** Start immediately on the Hook at `0.0s` (zero greetings like "สวัสดีครับ"), target 30–44 seconds total, cut visuals every 3–5 seconds, and avoid reading raw spec sheets.
   - **Cross-platform clean narration:** Never mention platform-specific shopping prompts (such as "กดตะกร้าสีเหลือง") or rival platform names inside the main voiceover audio so a single `.mp4` can cross-post cleanly to both YouTube Shorts and TikTok (put platform-specific CTAs in `publishing_pack.md`).
   - **Safe Zone 9:16 & Thai typography:** Render subtitles with Chrome Headless RGBA overlays (`Kanit-ExtraBold` / `IBM Plex Sans Thai Bold`) inside `X: 70–910 px`, `Y: 250–1450 px` so vowels/tone marks never collide and platform UI never obscures text.

3. **Natural Voiceover Priority:**
   - Prefer **Google Flow Voice** (`flow_voice_preview` with `voices/achird`, `voices/fenrir`, `voices/charon`, or `voices/aoede`, stitched via `stitch_flow_voices.py`) or **Gemini 2.5 Flash TTS** (`--engine gemini`) over robotic fallback TTS.
   - Mute all Fair Use third-party footage (`yt_clip` / `stock_video`) 100%; optionally preserve genuine ambient audio on Google Flow `ai_video` shots via `keep_ambient_audio: true` (`-18 dB`).
   - Always flag AI disclosure reminders in `publishing_pack.md` whenever photorealistic AI video shots are included.
