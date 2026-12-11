---
name: auto-make-short
description: >-
  End-to-end automated vertical video studio (YouTube Shorts & TikTok, 9:16 1080x1920) combining
  Google Flow MCP (Omni 1.2 Flash / Veo 3.1 + natural Flow Voice via flow_voice_preview),
  real yt-dlp 3-4s Fair Use clips, scrolling live web screen-videos, Chrome Headless RGBA subtitles
  (perfect Thai/Unicode vowel & tone-mark shaping), FFmpeg audio mixing, and a 3-round visual QA loop.
  Activate whenever the user gives a topic or asks to auto-produce a short vertical video or AI animation.
---

# Auto Make Short — End-to-End Automated Vertical Video Factory

Take a single topic from the user and produce a QA-verified `1080×1920` (9:16) `.mp4` video ready for **YouTube Shorts** and **TikTok**, complete with natural voiceover, synced subtitles, ambient audio/BGM/SFX, publishing pack, and raw per-shot assets.

## References (Load On Demand)

- Production rules (H.C.B.R., 3–4s pacing, audio levels, Safe Zone, Golden Numbers): [VIDEO_CREATION_RULES.md](./references/VIDEO_CREATION_RULES.md)
- Copyright Fair Use, AI disclosure labels (YouTube/TikTok/Meta), Affiliate & YPP: [COPYRIGHT_AND_AI_POLICY.md](./references/COPYRIGHT_AND_AI_POLICY.md)
- Pre-export Quality Gate checklist: [QUALITY_GATE_CHECKLIST.md](./references/QUALITY_GATE_CHECKLIST.md)
- Complete `manifest.json` schema & examples: [MANIFEST_SCHEMA.md](./references/MANIFEST_SCHEMA.md)

## Production Modes

1. **Mode A — Hybrid Real Footage + Flow Hero Shots** *(Best for Gadgets/Affiliate & AI Tool Tutorials)*
   - Generate **2–4 hero shots** (Hook, Problem, Tech Visual) via Google Flow (`flow-mcp`).
   - Slice real product demos or HD B-Roll via `yt-dlp` (`yt_clip` / `stock_video`, 3–4s muted Fair Use) or live scrolling web videos (`screen_video`).
   - Audio: `audio_mode: "voiceover_mix"` — natural voice via `flow_voice_preview` (or Gemini TTS API) + Flow ambient preserved at `-18 dB` (`keep_ambient_audio: true`).

2. **Mode B — Continuous AI Animation / Storytelling** *(Best for Tech Stories & Character Series)*
   - Generate **4–6 continuous 9:16 shots** via `flow-mcp` (`flow_character` + `flow_generate` + `flow_wait` + `flow_scenes`).
   - **1-Shot Language Test Rule:** For non-English spoken dialogue (e.g., Thai), test Shot 1 first. If Flow's native spoken accent is clear, use `audio_mode: "flow_native"` + `./scripts/build_timings_from_clips.py`; otherwise generate visual + ambient SFX in Flow and narrate via `flow_voice_preview` + `./scripts/stitch_flow_voices.py`.

---

## Stage 0: Bootstrap Workspace & Episode Folder

Let `<SCRIPTS>` be the `scripts/` folder beside this `SKILL.md`, and `<WS>` be the user's current working workspace directory.

1. If `<WS>/config.json` does not exist yet, initialize the workspace once:
   ```bash
   python "<SCRIPTS>/init_studio.py" --workspace "<WS>"
   ```
   *(Creates `01_BRANDING_AND_PLAN/`, `03_EPISODES/`, `04_SHARED_ASSETS/`, `05_EXPORTS_READY/`, downloads Thai bold fonts `Kanit-ExtraBold` & `IBMPlexSansThai-Bold`, generates `safe_zone_9x16_guide.png`, and synthesizes royalty-free starter SFX/BGM.)*
2. Allocate the next episode folder:
   ```bash
   python "<SCRIPTS>/new_episode.py" EP01 Short_English_Slug --workspace "<WS>"
   ```
3. If using Google Flow, verify MCP readiness via `flow_status` (`signed_in: true`, `frontend.ok: true`). If not signed in, call `flow_login` (`action: "login"`, `wait: false`), ask the user to sign in once, then call `flow_login` (`action: "save_cookies"`).

---

## Stage 1: Research, Fact-Check & Source Discovery

1. Use web search to verify real specs, market prices, and official URLs (never fabricate prices or capabilities).
2. For Mode A, find real official demo videos in advance:
   ```bash
   yt-dlp --force-ipv4 "ytsearch5:<product or tool demo>" --flat-playlist --print "%(id)s | %(duration)s | %(title)s"
   ```
3. Score the idea against the 5-point Outlier rubric in [VIDEO_CREATION_RULES.md](./references/VIDEO_CREATION_RULES.md). Re-angle the Hook immediately if it reads like a dry spec sheet.

---

## Stage 2: Author H.C.B.R. Script, Storyboard & `manifest.json`

Create inside `<WS>/03_EPISODES/EPxx_Slug/`:
1. **`voiceover_script.txt`**:
   - **9–12 lines** (target total **30–42 seconds**).
   - Keep each line **30–65 characters** (hard max 120 chars for `flow_voice_preview`) so every visual cut stays in the 3–5s Golden retention range.
   - Start immediately on the Hook at `0.0s` (zero greetings). Avoid platform-specific shopping phrases (e.g., "กดตะกร้าสีเหลือง") inside voiceover audio so one `.mp4` cross-posts cleanly.
2. **`storyboard.md`**: Human-readable shot table.
3. **`manifest.json`**: Follow [MANIFEST_SCHEMA.md](./references/MANIFEST_SCHEMA.md). Every shot must be a moving video type (`ai_video`, `yt_clip`, `stock_video`, or `screen_video`) — **never static slides**. Show prices/callouts as floating `visual_cue` badges over moving video.

*Credit Safety Note:* When queuing more than 4 Flow video generations, briefly confirm the Shot List with the user unless they asked to run fully unattended.

---

## Stage 3: Natural Voiceover Generation & Timing Lock

Choose the best available natural voice engine:

1. **Recommended (Free, Zero API Key) — Google Flow Voice (`flow_voice_preview`):**
   - Ensure a reusable narrator character (e.g., `TechHost_TH`) exists in the active Flow project (create once via `flow_character`).
   - Call `flow_voice_preview` line by line for `voiceover_script.txt` using one of the **top-15 immediately visible preset voices** (avoids virtualized dropdown scroll misses):
     - Friendly male: `voices/achird` (recommended), `voices/fenrir` (younger/energetic), `voices/charon` (deep/informative)
     - Bright female: `voices/aoede`, `voices/autonoe`
   - Copy downloaded `.wav` files to `02_audio_and_srt/flow_lines/line_01.wav` .. `line_NN.wav` and stitch:
     ```bash
     python "<SCRIPTS>/stitch_flow_voices.py" "<WS>/03_EPISODES/EPxx_Slug" --speed 1.20
     ```
2. **Alternative A — Gemini 2.5 Flash TTS REST API (Free Tier Key in `config.json`):**
   ```bash
   python "<SCRIPTS>/generate_voice_srt.py" "<WS>/03_EPISODES/EPxx_Slug/voiceover_script.txt" --engine gemini --workspace "<WS>"
   ```
3. **Alternative B — Mode B `flow_native` (Speech embedded inside Flow clips):**
   Run after Stage 4 downloads all Flow clips:
   ```bash
   python "<SCRIPTS>/build_timings_from_clips.py" "<WS>/03_EPISODES/EPxx_Slug"
   ```
4. **Alternative C — Imported `.wav` (Google AI Studio / human mic) or `edge-tts` fallback:**
   `--import-audio "<path.wav>"` or `--engine edge`.

---

## Stage 4: Acquire 100% Real Moving Video Assets

1. **Google Flow Hero Shots (`ai_video`):**
   - Open or create a Flow project (`flow_projects` / `flow_new_project`). Wait until `flow_status` reports `lview_registry` bound (`page_ready: true`) before submitting.
   - Queue each shot with `flow_generate` (`mode: "video"`, `aspect: "9:16"`, `count: 1`, `model: "Omni 1.2 Flash"` or `"Veo 3.1 - Lite"`, `download: true`), wait with `flow_wait`, and copy downloaded `.mp4` files to `03_EPISODES/EPxx_Slug/01_raw_footage/shot_XX.mp4`.
   - Always prompt for **clean top 15% and bottom 28% breathing room** and **no text/watermarks**.
2. **Real Demo / Stock / Screen-Video Shots (`yt_clip`, `stock_video`, `screen_video`):**
   ```bash
   python "<SCRIPTS>/fetch_assets.py" "<WS>/03_EPISODES/EPxx_Slug" --workspace "<WS>"
   ```

---

## Stage 5 & 6: Thai RGBA Overlays, FFmpeg Compose & Publishing Pack

Run the deterministic pipeline (overlays → video compose + Flow ambient/BGM/SFX mix → QA check):
```bash
python "<SCRIPTS>/run_episode.py" "<WS>/03_EPISODES/EPxx_Slug" --workspace "<WS>" --skip-voice --skip-assets
```
Outputs:
- `<WS>/05_EXPORTS_READY/To_Publish/EPxx_Slug_FINAL.mp4` (`1080×1920`, H.264, `yuv420p`, AAC)
- `<WS>/03_EPISODES/EPxx_Slug/publishing_pack.md` (titles, captions, pinned comments, AI disclosure reminder)
- `<WS>/03_EPISODES/EPxx_Slug/qa_report.json` & `qa_contact_sheet.png`

---

## Stage 7: Visual QA Self-Correction Loop (Max 3 Rounds)

1. Verify `qa_report.json` shows `"passed_technical": true` and `"static_image_shots": []`.
2. **Mandatory Visual Inspection:** Open `qa_contact_sheet.png` with `read_file` and inspect all 6 frames:
   - Every frame shows crisp, on-topic moving video (no blank white frames, unrelated talking heads, or garbled AI text).
   - Thai/Unicode vowels and tone marks render cleanly with zero clipping.
   - Hook headline, subtitles, and badges stay strictly inside the green Safe Zone (clear of red YouTube/TikTok UI danger bands).
   - No awkward 3-line subtitle orphans.
3. If any issue appears: fix the specific root cause (`manifest.json` timestamp/query/subtitle, voice speed, or regenerate only the failing shot), re-run affected stages + `qa_check.py`, and re-inspect `qa_contact_sheet.png` (up to 3 rounds).

---

## Stage 8: Deliver & Log

Update `<WS>/01_BRANDING_AND_PLAN/Content_Tracker.csv` status to `Ready_To_Publish` and present clickable links to the final `.mp4`, `qa_contact_sheet.png`, `publishing_pack.md`, and raw per-shot assets directory.
