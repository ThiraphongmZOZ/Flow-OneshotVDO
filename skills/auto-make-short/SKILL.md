---
name: auto-make-short
description: >-
  End-to-end automated vertical video studio (YouTube Shorts & TikTok, 9:16 1080x1920) with interactive
  clip-format intake (Standard Short, YouTube Shorts Multi-Scene Continuous Series, TikTok Shop Affiliate
  with automatic product-link prompt), continuous categorized EPISODE_LOG.md tracking, Google Flow MCP
  (Omni 1.2 Flash / Veo 3.1 + natural Flow Voice via flow_voice_preview), real yt-dlp 3-4s Fair Use clips,
  Chrome Headless RGBA Thai/Unicode subtitles, FFmpeg audio mixing, and a 3-round visual QA loop.
  Activate whenever the user gives a topic, runs /auto-make-short, or asks to auto-produce a short vertical video.
---

# Auto Make Short — End-to-End Automated Vertical Video Factory

Take a single topic from the user, interactively confirm the clip format (and product link for TikTok Affiliate), produce a QA-verified `1080×1920` (9:16) `.mp4` video, and continuously record every produced topic + short notes in a categorized `EPISODE_LOG.md`.

## References (Load On Demand)

- Interactive Intake & Clip Format Blueprints (`short_standard`, `yt_shorts_series`, `tiktok_affiliate`, `custom`): [CLIP_FORMATS.md](./references/CLIP_FORMATS.md)
- Google Flow Credit Optimization & Budget Guard (`eco` / `balanced` / `series`, `Veo 3.1 - Lite` 2-for-1 slicing, `Flow_Library`): [CREDIT_OPTIMIZATION.md](./references/CREDIT_OPTIMIZATION.md)
- YouTube Shorts Auto-Upload (YouTube Data API v3 Primary + Browser Studio Fallback + Safety Gates): [YOUTUBE_UPLOAD.md](./references/YOUTUBE_UPLOAD.md)
- Production rules (H.C.B.R., 3–4s pacing, audio levels, Safe Zone, Golden Numbers): [VIDEO_CREATION_RULES.md](./references/VIDEO_CREATION_RULES.md)
- Copyright Fair Use, AI disclosure labels (YouTube/TikTok/Meta), Affiliate & YPP: [COPYRIGHT_AND_AI_POLICY.md](./references/COPYRIGHT_AND_AI_POLICY.md)
- Pre-export Quality Gate checklist: [QUALITY_GATE_CHECKLIST.md](./references/QUALITY_GATE_CHECKLIST.md)
- Complete `manifest.json` schema & examples: [MANIFEST_SCHEMA.md](./references/MANIFEST_SCHEMA.md)

---

## Stage 0A: Interactive Intake & Product Link Gate (MANDATORY BEFORE PRODUCTION)

Whenever the user sends a topic (via `/auto-make-short <topic>` or natural language), follow [CLIP_FORMATS.md](./references/CLIP_FORMATS.md):

1. **Check Clip Format (`clip_format`):**
   - If the user did **NOT** specify a format yet, **STOP and ask them to pick one** (prefer `ask_question`, or numbered choices):
     1. **คลิปสั้นทั่วไป (`short_standard`)** *(Recommended)* — 30–40 วิ, Hybrid (Google Flow + ฟุตเทจจริง/อัดจอ) ลงได้ทั้ง YT Shorts & TikTok
     2. **คลิป YouTube Shorts หลายซีนต่อเนื่อง (`yt_shorts_series`)** — 35–55 วิ, 4–8 ซีนต่อเนื่องจาก Google Flow ล็อกตัวละคร/แสงเดียวกัน
     3. **คลิป TikTok ปักตะกร้า One-Shot (`tiktok_affiliate` — แยกโฟลว์!)** — **ไม่เกิน 15 วิ (`8–15s`)**, สนุก แอ็กชันเร็ว เอฟเฟกต์เสียงจัดเต็ม + พูดไทยใน Flow หรือพากย์ไว `1.28x` ส่งออกแยก `05_EXPORTS_READY/TikTok_Basket/`
     4. **กำหนดเอง (`custom`)** — ระบุสไตล์ ความยาว หรือจำนวนซีนเอง
   - *Smart Skip:* If the user already named the format in their prompt, skip asking the format.
2. **Product Link Gate (For `tiktok_affiliate`):**
   - If `clip_format == "tiktok_affiliate"` AND no product URL (`affiliate_url`) was attached in the prompt, **STOP and ask for the product link** (TikTok Shop / Shopee / Lazada / official product URL, plus optional promo price or USP). Allow the user to reply *"ยังไม่มีลิงก์"* if they want web-researched specs instead.
3. **Target Channel Routing (Multi-Channel Support):**
   - Check `config.json -> youtube_upload.channels`. If **more than 1 channel** is configured and the user did not name a target channel in their prompt, include a **Target Channel** question in Stage 0A (recommending the channel whose `niche` best fits the topic!) and record the chosen key in `manifest.json -> target_channel`.
4. **Check Past Episode History & Remaining Credits:**
   - Read `<WS>/01_BRANDING_AND_PLAN/EPISODE_LOG.md` (avoid duplicate topics & keep series continuity) and check remaining Flow credits via `python "<SCRIPTS>/credit_guard.py" status --workspace "<WS>"`.
   - Default `credit_profile`: **`eco`** (`10–20 cr/คลิป`, max 2 Flow clips) for `short_standard` & `tiktok_affiliate`; **`series`** (`40–75 cr/คลิป`, max 5 Flow clips) for `yt_shorts_series` — unless the user asks for `balanced` or `eco`.

---

## Stage 0B: Bootstrap Workspace & Episode Folder

Let `<SCRIPTS>` be the `scripts/` folder beside this `SKILL.md`, and `<WS>` be the user's current working workspace directory.

1. If `<WS>/config.json` does not exist yet, initialize the workspace once:
   ```bash
   python "<SCRIPTS>/init_studio.py" --workspace "<WS>"
   ```
   *(Creates studio folders, `EPISODE_LOG.md`, `Content_Tracker.csv`, downloads Thai bold fonts `Kanit-ExtraBold` & `IBMPlexSansThai-Bold`, generates `safe_zone_9x16_guide.png`, and synthesizes starter SFX/BGM.)*
2. Allocate the next episode folder (pass `--format` and optional `--product-url` / `--title`):
   ```bash
   python "<SCRIPTS>/new_episode.py" EP01 Short_English_Slug --workspace "<WS>" --format short_standard
   ```
   *(For TikTok Affiliate: add `--format tiktok_affiliate --product-url "https://..."`.)*
3. If using Google Flow, verify MCP readiness via `flow_status` (`signed_in: true`, `frontend.ok: true`). If not signed in, call `flow_login` (`action: "login"`, `wait: false`), ask the user to sign in once, then call `flow_login` (`action: "save_cookies"`).

---

## Stage 1: Research, Fact-Check & Source Discovery

1. Verify real specs, prices, and official details via web search (and from `affiliate_url` when `tiktok_affiliate` is chosen — never fabricate prices or capabilities).
2. For `short_standard` and `tiktok_affiliate`, find real official demo videos in advance:
   ```bash
   yt-dlp --force-ipv4 "ytsearch5:<product or tool demo>" --flat-playlist --print "%(id)s | %(duration)s | %(title)s"
   ```
3. Score the idea against the 5-point Outlier rubric in [VIDEO_CREATION_RULES.md](./references/VIDEO_CREATION_RULES.md). Re-angle the Hook immediately if it reads like a dry spec sheet.

---

## Stage 2: Author Script, Storyboard & `manifest.json`

Create inside `<WS>/03_EPISODES/EPxx_Slug/` tailored to the chosen `clip_format`:
1. **`voiceover_script.txt`**:
   - `short_standard`: 9–12 lines (30–40s).
   - `yt_shorts_series`: 4–8 continuous scenes (35–55s).
   - `tiktok_affiliate` (**Dedicated <=15s One-Shot Flow!**): 1–2 high-activity Flow clips (`8s` = `10 cr` or `12–15s` = `20 cr`) / 2–4 ultra-tight fun lines (`<= 15s` total — Fun Action Hook → Live Demo → Price & Yellow Basket CTA). Supports Thai speech inside Google Flow prompt (`audio_mode: "flow_native"`) with instant 0-credit fallback to punchy `1.28x` Gemini TTS + fun SFX (`boing`, `sparkle`, `cash_register`, `pop_double`, `swoosh_snap`) + `tiktok_upbeat_fun.wav` BGM. Exported separately to `05_EXPORTS_READY/TikTok_Basket/`.
   - Keep each line **30–65 characters** (hard max 120 chars for `flow_voice_preview`). Start immediately on the Hook at `0.0s` (zero greetings).
   - **Closing CTA Rule (No Channel Name):** End every clip cleanly by prompting viewers to **press Follow/Subscribe** (`กดติดตามไว้เลย`) and leaving **one engaging thought-provoking question** for comments — **NEVER mention the channel name** inside the spoken script, subtitles, or visual badge so clips stay tight, loopable, and reusable across channels.
   - Keep narration cross-platform clean by default (put TikTok basket/pinned-link wording in `publishing_pack.md`, unless the user explicitly chooses `tiktok_only_cta: true`).
2. **`storyboard.md`**: Human-readable shot table.
3. **`manifest.json`**: Follow [MANIFEST_SCHEMA.md](./references/MANIFEST_SCHEMA.md) and [CREDIT_OPTIMIZATION.md](./references/CREDIT_OPTIMIZATION.md). Always populate:
   - `clip_format` (`"short_standard"` | `"yt_shorts_series"` | `"tiktok_affiliate"` | `"custom"`) and `credit_profile` (`"eco"` | `"balanced"` | `"series"`)
   - `summary_note` (1 concise Thai/English line summarizing the angle, production mix, and key hook for `EPISODE_LOG.md`)
   - `series` (for `yt_shorts_series`: `{"name": "...", "part": 1, "continuity_hook": "..."}`)
   - `publishing.yt_title`, `yt_description` (full description with summary, links & `#shorts`), `yt_tags`, `yt_category_id`, `yt_privacy`, `yt_pinned_comment`, plus `affiliate_url`, `affiliate_product`, `affiliate_price`, `affiliate_usp` (for `tiktok_affiliate`)
   - `thumbnail` (optional high-CTR 9:16 cover config: `source_shot`, `frame_sec`, `eyebrow`, `headline_top`, `headline_accent`, `key_fact`, `layout: "split" | "bottom" | "top"` — auto-derived from `hook_headline` + Shot 1 if omitted, rendered at `0 cr`)
   - **Credit-Smart Shot Mix:** Spend `ai_video` (`flow_model: "Veo 3.1 - Lite"`, `flow_duration: "8s"`, `flow_resolution: "720p"`, `flow_count: 1` = `10 cr`) ONLY on Hook & Hero Reveal; slice the 2nd half of 8s clips with `flow_slice` (`0 cr`), pull evergreen B-Roll from `library_clip` (`0 cr`), and use `yt_clip` / `screen_video` / `stock_video` (`0 cr`) for real product/UI demos. Reserve `Omni 1.2 Flash` (`5s–8s` max, NEVER >10s!) strictly for character-locked scenes.
   - Every shot must be a moving video type (`ai_video`, `flow_slice`, `library_clip`, `yt_clip`, `stock_video`, or `screen_video`) — **never static slides**.

*Mandatory Pre-Generate Credit Gate:* Run `credit_guard.py check` BEFORE calling `flow_generate`:
```bash
python "<SCRIPTS>/credit_guard.py" check "<WS>/03_EPISODES/EPxx_Slug" --workspace "<WS>"
```
If it returns exit code `2` (`BUDGET_EXCEEDED`), **optimize `manifest.json` first** (swap excess shots to `Veo 3.1 - Lite 8s` + `flow_slice` + `yt_clip`/`library_clip`) or ask the user for explicit approval before spending over budget!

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
3. **Alternative B — `yt_shorts_series` with `flow_native` (Speech embedded inside Flow clips):**
   Run the 1-shot accent check first; if clear, run after Stage 4 downloads all Flow clips:
   ```bash
   python "<SCRIPTS>/build_timings_from_clips.py" "<WS>/03_EPISODES/EPxx_Slug"
   ```
4. **Alternative C — Imported `.wav` (Google AI Studio / human mic) or `edge-tts` fallback:**
   `--import-audio "<path.wav>"` or `--engine edge`.

---

## Stage 4: Acquire 100% Real Moving Video Assets

1. **Google Flow Shots (`ai_video` — Credit Guard Enforced):**
   - Pass `credit_guard.py check` FIRST. Open or create a Flow project (`flow_projects` / `flow_new_project`) and wait until `flow_status` reports `lview_registry` bound (`page_ready: true`).
   - **Always pass `count: 1` and `resolution: "720p"`!** Default to `model: "Veo 3.1 - Lite"`, `duration: "8s"` (`10 cr` flat — write a 2-beat motion prompt so `flow_slice` extracts a second shot at `0 cr`!). Use `model: "Omni 1.2 Flash"`, `duration: "5s"` or `"8s"` (NEVER `>10s`!) only for character-locked continuity scenes (`yt_shorts_series`).
   - Wait with `flow_wait`, copy downloaded `.mp4` files to `03_EPISODES/EPxx_Slug/01_raw_footage/shot_XX.mp4`, and **record every Flow generation immediately**:
     ```bash
     python "<SCRIPTS>/credit_guard.py" record --workspace "<WS>" --episode-id EPxx --shot 1 --model "Veo 3.1 - Lite" --duration 8s --resolution 720p --count 1
     ```
   - Always prompt for **clean top 15% and bottom 28% breathing room** and **no text/watermarks**.
   - Archive reusable generic Flow B-Roll for `0 cr` future reuse: `credit_guard.py archive-clip <shot.mp4> <name> --workspace "<WS>"`.
2. **Zero-Credit Moving Shots (`flow_slice`, `library_clip`, `yt_clip`, `stock_video`, `screen_video`):**
   ```bash
   python "<SCRIPTS>/fetch_assets.py" "<WS>/03_EPISODES/EPxx_Slug" --workspace "<WS>"
   ```

---

## Stage 5 & 6: Thai RGBA Overlays, FFmpeg Compose, 9:16 Thumbnail & Publishing Pack

Run the deterministic pipeline (overlays → video compose + Flow ambient/BGM/SFX mix → high-CTR 9:16 thumbnail → publishing pack → auto-log to `EPISODE_LOG.md` → QA check):
```bash
python "<SCRIPTS>/run_episode.py" "<WS>/03_EPISODES/EPxx_Slug" --workspace "<WS>" --skip-voice --skip-assets
```
Outputs:
- `<WS>/05_EXPORTS_READY/To_Publish/EPxx_Slug_FINAL.mp4` (`1080×1920`, H.264, `yuv420p`, AAC)
- `<WS>/05_EXPORTS_READY/To_Publish/EPxx_Slug_THUMBNAIL.jpg` + `<WS>/03_EPISODES/EPxx_Slug/thumbnail.jpg` (`1080×1920`, `< 2 MB` JPEG ready for YouTube Shorts Desktop Studio, API `thumbnails.set`, TikTok & Reels)
- `<WS>/03_EPISODES/EPxx_Slug/publishing_pack.md` (titles, captions, pinned comments, affiliate link/price pack, AI disclosure reminder)
- `<WS>/03_EPISODES/EPxx_Slug/qa_report.json` & `qa_contact_sheet.png`
- Updated `<WS>/01_BRANDING_AND_PLAN/EPISODE_LOG.md` & `Content_Tracker.csv`

---

## Stage 7: Visual QA Self-Correction Loop (Max 3 Rounds)

1. Verify `qa_report.json` shows `"passed_technical": true` and `"static_image_shots": []`.
2. **Mandatory Visual Inspection:** Open `qa_contact_sheet.png` AND `thumbnail.jpg` with `read_file` and inspect all 6 frames + cover image:
   - Thumbnail is clean, uncluttered (<= 3 text elements), Hero subject unobstructed, huge readable 2-line Hook headline + clear key fact inside Safe Zone.
   - Every frame shows crisp, on-topic moving video (no blank white frames, unrelated talking heads, or garbled AI text).
   - For `yt_shorts_series`: verify character face, outfit, and lighting continuity across frames.
   - Thai/Unicode vowels and tone marks render cleanly with zero clipping.
   - Hook headline, subtitles, and price/feature badges stay strictly inside the green Safe Zone.
3. If any issue appears: **apply 0-credit fixes first** (`manifest.json` timestamp/query/subtitle/badge, FFmpeg trim/crop, voice speed, or swap to `yt_clip`/`stock_video`/`library_clip`). Only regenerate a Flow shot if the clip itself is unusable (strictly capped at `max_retries_per_episode` in `config.json` and logged with `--retry`), then re-run affected stages + `qa_check.py`, and re-inspect `qa_contact_sheet.png` (up to 3 rounds).

---

## Stage 8: Deliver & Update Continuous Episode Log

1. Finalize the continuous categorized log (`01_BRANDING_AND_PLAN/EPISODE_LOG.md`) with a crisp 1-line summary note and `Ready_To_Publish` status:
   ```bash
   python "<SCRIPTS>/log_episode.py" "<WS>/03_EPISODES/EPxx_Slug" --workspace "<WS>" --status Ready_To_Publish --note "<short summary of topic, angle & production mix>"
   ```
2. Update `<WS>/01_BRANDING_AND_PLAN/Content_Tracker.csv` status to `Ready_To_Publish`.
3. Present clickable links to the final `.mp4`, `thumbnail.jpg`, `qa_contact_sheet.png`, `publishing_pack.md`, `EPISODE_LOG.md`, and raw per-shot assets directory.

---

## Stage 9: Auto-Publish to YouTube Shorts (Optional / When Enabled)

Trigger Stage 9 automatically if `config.json -> youtube_upload.enabled == true` OR the user asks to upload the QA-verified episode to YouTube Shorts (see [YOUTUBE_UPLOAD.md](./references/YOUTUBE_UPLOAD.md)):

1. **Dry-Run & Safety Gate Check (4 Layers: QA Pass, No Duplicate, Channel Identity Lock, Preview):**
   ```bash
   python "<SCRIPTS>/upload_youtube.py" upload "<WS>/03_EPISODES/EPxx_Slug" --workspace "<WS>" --channel <target_channel> --dry-run
   ```
2. **Upload via Saved Persistent Chrome Session (`mode: "browser_session"`, Default — Zero Cloud Setup!) or API v3:**
   - First-time channel login (opens real Chrome to `studio.youtube.com` using isolated `youtube_sessions/<channel>/`, auto-detects `UC...` Channel ID, remembers cookies & 2FA):
     ```bash
     python "<SCRIPTS>/upload_youtube.py" login --workspace "<WS>" --channel <target_channel>
     ```
   - Automated upload using the saved session (or API v3 when `mode: "api"`):
     ```bash
     python "<SCRIPTS>/upload_youtube.py" upload "<WS>/03_EPISODES/EPxx_Slug" --workspace "<WS>" --channel <target_channel>
     ```
   - Exit `0`: Verified `channel_id` matches target channel, uploaded Shorts + Title + Description + Tags + AI Disclosure + Visibility, archived `.mp4` to `05_EXPORTS_READY/Published_Archive/`, and updated `EPISODE_LOG.md` + `Content_Tracker.csv` with channel badge + live `https://youtube.com/shorts/<id>` URL!
3. **If Not Logged In Yet (Exit Code `3` — `LOGIN_REQUIRED` / `FALLBACK_TO_BROWSER`):**
   - Ask the user to run `upload_youtube.py login --workspace "<WS>" --channel <target_channel>` once (or delegate to `browser` subagent on `studio.youtube.com` using `youtube_browser_payload.json` + `record-upload`).
