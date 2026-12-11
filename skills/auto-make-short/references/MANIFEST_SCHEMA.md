# `manifest.json` Schema Reference

Every episode folder (`03_EPISODES/EPxx_Slug/`) contains a `manifest.json` controlling clip format classification, asset acquisition, Thai overlay rendering, audio mixing, publishing metadata, and `EPISODE_LOG.md` tracking.

## Top-Level Fields

| Field | Type | Description |
| :--- | :--- | :--- |
| `episode_id` | string | Unique episode code (e.g., `"EP01"`). |
| `title` | string | Human-readable episode title. |
| `clip_format` | string | `"short_standard"` (default), `"yt_shorts_series"` (multi-scene continuous), `"tiktok_affiliate"` (TikTok Shop basket), or `"custom"`. Controls which section in `EPISODE_LOG.md` receives the episode entry. |
| `credit_profile` | string | Optional Google Flow budget tier: `"eco"` (default for standard/affiliate, max 2 clips / 25 cr), `"balanced"` (max 3 clips / 45 cr), or `"series"` (default for `yt_shorts_series`, max 5 clips / 80 cr). |
| `target_channel` | string | Optional YouTube channel profile key defined in `config.json -> youtube_upload.channels` (e.g., `"tech"`, `"health"`, `"story"`). Routes upload, default category, privacy, and `EPISODE_LOG.md` channel tag automatically. |
| `pillar` | string | Content pillar tag (`"1_Gadget_Affiliate"`, `"2_AI_Trick"`, `"3_Tech_Story"`, `"4_Custom"`). |
| `summary_note` | string | Concise 1-line note recorded automatically in `01_BRANDING_AND_PLAN/EPISODE_LOG.md` (angle, visual mix, hook, or continuity note). |
| `series` | object | Optional (used with `yt_shorts_series`): `{ "name": "ชื่อซีรีส์", "part": 1, "continuity_hook": "ปมเชื่อมตอนต่อไป" }`. |
| `reference_url` | string | Source URL or Google Flow project link. |
| `audio_mode` | string | `"voiceover_mix"` (default: dedicated voiceover + Flow ambient + BGM + SFX) or `"flow_native"` (uses speech + ambient directly from Flow `.mp4` shots). |
| `tiktok_only_cta` | boolean | Optional (default `false`). Keep `false` for cross-platform clean narration; set `true` only if the user explicitly wants TikTok-specific basket wording inside voiceover audio. |
| `hook_headline` | string | 1–2 line Hook box displayed on opening shots (use `\n` for balanced 2-line break). |
| `hook_headline_until_sec` | number | Hide Hook headline after this timestamp (default `3.8`). |
| `bgm` | string | Workspace-relative path to instrumental BGM (default `"04_SHARED_ASSETS/BGM/tech_pulse_default.wav"`). |
| `bgm_volume_db` | number | BGM mix level in dB (default `-24.0`). |
| `disable_bgm` | boolean | Optional; set `true` to disable BGM completely. |
| `channel_handle` | string | Optional subtle handle watermark inside Safe Zone. |
| `publishing` | object | `{yt_title, yt_title_alt, yt_description, yt_tags, yt_category_id, yt_privacy, yt_publish_at, yt_contains_synthetic_media, yt_pinned_comment, tiktok_caption, tiktok_pinned_comment, affiliate_product, affiliate_url, affiliate_price, affiliate_usp, affiliate_search}`. |
| `shots` | array | Ordered shot list matching `voiceover_script.txt` lines 1-to-1. |

## Shot Object Fields

| Field | Type | Description |
| :--- | :--- | :--- |
| `index` | int | 1-based shot index (`1..N`), maps to `01_raw_footage/shot_XX.mp4`. |
| `section` | string | `"H"`, `"C"`, `"B"`, or `"R"` (or `"P"`, `"A"`, `"D"`, `"C"` for affiliate P.A.D.C.). |
| `visual_type` | string | `"ai_video"` (Google Flow), `"flow_slice"` (0-credit FFmpeg 2nd slice from an 8s `ai_video` shot), `"library_clip"` (0-credit reusable clip from `04_SHARED_ASSETS/Flow_Library/`), `"yt_clip"` (yt-dlp Fair Use 3–5s slice), `"stock_video"` (Pexels/Pixabay or CC stock fallback), or `"screen_video"` (live scrolling webpage capture). |
| `flow_model` | string | Optional per-shot Flow model override: `"Veo 3.1 - Lite"` (10 cr flat for 8s 720p, default) or `"Omni 1.2 Flash"` (3 cr/s up to 10s, for character continuity). |
| `flow_duration` | string | Optional Flow clip length (`"8s"` for `Veo 3.1 - Lite`, `"5s"` or `"8s"` for `Omni 1.2 Flash`; never >10s). |
| `flow_resolution` | string | Optional Flow resolution (`"720p"` recommended default, or `"360p"` for drafts). |
| `flow_count` | int | Always `1` (hard-enforced by `credit_guard.py` to prevent Flow's default `2×` credit burn). |
| `source_shot` | int | Required when `visual_type == "flow_slice"`: shot index of an `ai_video` in the same episode to slice a second time window from (0 extra credits). |
| `library_file` | string | Required when `visual_type == "library_clip"`: filename inside `04_SHARED_ASSETS/Flow_Library/` (0 extra credits). |
| `flow_prompt` | string | Prompt for Google Flow `flow_generate` when `visual_type == "ai_video"`. |
| `url` | string | Direct YouTube demo URL (`yt_clip`) or webpage URL (`screen_video`). |
| `clip_start_sec` | number | Start timestamp in seconds for `yt_clip`. |
| `clip_len_sec` | number | Slice length in seconds (recommended `4.5–6.0`). |
| `search_query` | string | Search query for `stock_video` / `yt_clip`. |
| `yt_fallback_query` | string | Optional fallback YouTube stock query when no Pexels/Pixabay key is set. |
| `keep_ambient_audio` | boolean | Only for `ai_video`: mix Flow's genuine ambient SFX softly at `-18 dB` beneath narration (set `false` if clip has conflicting spoken voice). |
| `subtitle_text` | string | Optional display-only override (e.g., tighter wording) without altering spoken audio. |
| `highlight_words` | string[] | Substrings highlighted in yellow (`#FFE600`) or cyan (`#00E5FF`). |
| `highlight_color` | string | `"yellow"` (default) or `"cyan"`. |
| `sfx` | string | `"none"`, `"whoosh"`, `"pop"`, `"ding"`, `"riser"`, `"vinyl_stop"`, `"click"`. |
| `visual_cue` | object | `{"type": "none"}` \| `{"type": "badge", "x": 490, "y": 410, "color": "#FFE600", "label": "งบหลักร้อย!"}` \| `{"type": "arrow", "x": 500, "y": 760, "label": "คลิกตรงนี้"}` \| `{"type": "circle", "x": 500, "y": 790, "radius": 130, "label": "จุดสำคัญ"}`. |
