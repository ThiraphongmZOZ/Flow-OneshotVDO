# YouTube Shorts Auto-Upload Guide (`YOUTUBE_UPLOAD.md`)

Automate uploading QA-verified `1080×1920` Shorts directly to YouTube complete with **Title, Full Description, Tags, Category, AI Disclosure (`containsSyntheticMedia`), First Comment, and automatic `EPISODE_LOG.md` + `Content_Tracker.csv` logging**.

Supports **two modes** configurable in `config.json -> youtube_upload`:
1. **`browser_session` (Default — Easiest, Zero Cloud Setup!):** Opens a **real normal Google Chrome window** with an isolated per-channel profile (`youtube_sessions/<channel_key>/`). Sign in once per channel (supports 2FA, Passkeys, Brand Accounts, and multiple Gmail accounts). Chrome remembers the session permanently, auto-locks `channel_id` (`UC...`), and uploads Shorts automatically via Playwright CDP!
2. **`api` (Optional Headless API):** YouTube Data API v3 (`upload_youtube.py auth --channel <key>`) — 100% free (up to 100 uploads/day), resumable upload + `containsSyntheticMedia` + auto First Comment.

---

## 0. Easiest Setup: Real Chrome Persistent Session (`~30 Seconds per Channel, Zero Cloud Setup!`)

```bash
# 1. Add your YouTube channels (separate niche/category/privacy per channel)
python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio \
  --yt-upload on --yt-mode browser_session --yt-privacy public \
  --add-channel tech --channel-name "Tech Shorts" --channel-handle "@TechShortsTH" --channel-niche "Tech, Gadgets, AI" --channel-category 28
python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio \
  --add-channel health --channel-name "Health Shorts" --channel-handle "@HealthFitTH" --channel-niche "Weight Loss, Calorie" --channel-category 26

# 2. Open real Chrome and sign into each channel ONCE (auto-detects Channel ID & saves session!)
python skills/auto-make-short/scripts/upload_youtube.py login --workspace ./my-shorts-studio --channel tech
python skills/auto-make-short/scripts/upload_youtube.py login --workspace ./my-shorts-studio --channel health

# 3. Verify all saved channel sessions
python skills/auto-make-short/scripts/upload_youtube.py channels --workspace ./my-shorts-studio

# 4. Upload automatically using the saved session for any channel
python skills/auto-make-short/scripts/upload_youtube.py upload ./my-shorts-studio/03_EPISODES/EP01_Topic --workspace ./my-shorts-studio --channel health
```

*(Session folders live in `youtube_sessions/<channel_key>/` which is strictly gitignored — never committed to Git! Run `upload_youtube.py logout --channel <key>` anytime to clear a saved session.)*

---

## 1. Alternative Setup: YouTube Data API v3 (`~5 Minutes, Optional`)

1. Install Python dependencies (already listed in `requirements.txt`):
   ```bash
   pip install -r skills/auto-make-short/scripts/requirements.txt
   ```
2. Open [Google Cloud Console](https://console.cloud.google.com/) and create (or select) a free project.
3. Go to **APIs & Services → Library**, search **`YouTube Data API v3`**, and click **Enable**.
4. Go to **APIs & Services → OAuth consent screen**:
   - Choose **External** → fill App Name (e.g., `Flow-OneshotVDO`) & your email → Save.
   - Under **Test users**, add your own YouTube channel Gmail address!
5. Go to **APIs & Services → Credentials → + Create Credentials → OAuth client ID**:
   - Application type: **Desktop app** → Create → **Download JSON**.
6. Save the downloaded file into your workspace root as **`youtube_client_secret.json`** *(automatically gitignored — never committed!)*.
7. Authorize once (opens Chrome to sign in and saves refreshable `youtube_token.json`):
   ```bash
   python skills/auto-make-short/scripts/upload_youtube.py auth --workspace ./my-shorts-studio
   ```
8. Enable auto-upload in `config.json` (or via `setup_config.py`):
   ```json
   "youtube_upload": {
     "enabled": true,
     "mode": "api",
     "fallback_to_browser": true,
     "default_privacy": "public",
     "auto_ai_disclosure": true,
     "auto_post_first_comment": true
   }
   ```

---

## 2. Multi-Channel Account Switching (หลายช่องใน Workspace เดียว)

Manage multiple YouTube channels (separate Gmail accounts or Brand Accounts) cleanly in `config.json -> youtube_upload.channels`:

```bash
# Add channels (one per niche/brand)
python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio \
  --add-channel tech --channel-name "Tech & AI Shorts" --channel-handle "@TechShortsTH" \
  --channel-niche "Tech, Gadgets, AI" --channel-category 28 --channel-privacy public

python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio \
  --add-channel health --channel-name "Health & Fit Shorts" --channel-handle "@HealthFitTH" \
  --channel-niche "Weight Loss, Calorie, Nutrition" --channel-category 26 --channel-privacy public

# Authorize each channel ONCE (same youtube_client_secret.json -> separate token per channel in youtube_tokens/<key>.json)
python skills/auto-make-short/scripts/upload_youtube.py auth --workspace ./my-shorts-studio --channel tech
python skills/auto-make-short/scripts/upload_youtube.py auth --workspace ./my-shorts-studio --channel health

# List all channels and auth status
python skills/auto-make-short/scripts/upload_youtube.py channels --workspace ./my-shorts-studio
```

- **Channel Identity Lock (Layer 4 Safety Gate):** During `auth --channel <key>`, `upload_youtube.py` saves the channel's verified YouTube `channel_id` (`UC...`) into `config.json`. Before every API upload, it verifies that the token's live `channel_id` matches the target channel — making wrong-channel uploads impossible!
- **Browser Studio Channel Switching:** When using Browser Studio fallback, `youtube_browser_payload.json` includes `target_channel_key`, `target_channel_name`, `target_channel_handle`, and `browser_account_hint`. The Browser Subagent opens `https://studio.youtube.com`, clicks the profile avatar → **Switch account (สลับบัญชี)** to match the target channel before uploading!
- **Per-Episode Routing:** Set `"target_channel": "health"` in `manifest.json` (or pass `--channel health` to `upload_youtube.py upload`).

---

## 3. Four-Layer Safety Gate (Zero Accidental Uploads)

Before any upload runs, `upload_youtube.py` enforces:
1. **QA Gate Lock:** Refuses to upload unless `qa_report.json` shows `"passed_technical": true` and `"static_image_shots": []`.
2. **Duplicate Upload Lock:** Checks `upload_receipt.json` inside the episode folder so the same episode is never uploaded twice to the same channel (override explicitly with `--force`).
3. **Channel Identity Lock:** Verifies the active OAuth token's `channel_id` matches the target channel profile before uploading.
4. **Dry-Run Verification (`--dry-run`):** Always preview Target Channel, Title, Description, Tags, AI Disclosure (`containsSyntheticMedia`), Privacy, and First Comment without making network calls:
   ```bash
   python skills/auto-make-short/scripts/upload_youtube.py upload ./03_EPISODES/EP01_Topic --workspace . --channel health --dry-run
   ```

---

## 4. CLI Usage Examples

```bash
# List all configured YouTube channels & auth status
python skills/auto-make-short/scripts/upload_youtube.py channels --workspace .

# Preview exact upload payload for a specific channel (0 API calls)
python skills/auto-make-short/scripts/upload_youtube.py upload ./03_EPISODES/EP01_Topic --workspace . --channel health --dry-run

# Upload Public immediately after QA Pass to a specific channel
python skills/auto-make-short/scripts/upload_youtube.py upload ./03_EPISODES/EP01_Topic --workspace . --channel health

# Override to Unlisted or Private
python skills/auto-make-short/scripts/upload_youtube.py upload ./03_EPISODES/EP01_Topic --workspace . --channel tech --privacy unlisted

# Schedule future publish time (ISO-8601 with timezone; automatically sets privacyStatus=private + publishAt)
python skills/auto-make-short/scripts/upload_youtube.py upload ./03_EPISODES/EP01_Topic --workspace . --channel tech --publish-at "2026-12-12T18:00:00+07:00"
```

---

## 5. Mode B: Browser Studio Fallback (`studio.youtube.com`)

When `youtube_client_secret.json` / `youtube_token.json` are not configured yet (or `youtube_upload.mode == "browser"`), `upload_youtube.py upload` exits with code **`3` (`FALLBACK_TO_BROWSER`)** and generates `youtube_browser_payload.json` inside the episode folder.

Agent fallback procedure:
1. Stage the verified `.mp4` into `<Artifact Directory Path>/browser_sandbox/uploads/<filename>.mp4`.
2. Delegate to the `browser` subagent (`Model: "flash"`) to open `https://studio.youtube.com`, click **Create → Upload videos**, upload the `.mp4`, paste exact `title`, `description`, `tags`, select **"No, it's not made for kids"**, toggle **"Altered or synthetic content: Yes"** when `contains_synthetic_media: true`, set visibility (`Public` / `Unlisted` / `Schedule`), publish, and return the resulting YouTube video ID/URL.
3. Record the published Shorts URL locally so logs and archives stay 100% synced:
   ```bash
   python skills/auto-make-short/scripts/upload_youtube.py record-upload ./03_EPISODES/EP01_Topic --workspace . --video-id "<VIDEO_ID>" --privacy public --mode browser
   ```

---

## 6. Common Category IDs for YouTube Shorts
- `28` — Science & Technology *(default)*
- `26` — Howto & Style *(gadgets, health tips, tutorials)*
- `27` — Education *(explainers, formulas, science facts)*
- `22` — People & Blogs
- `24` — Entertainment
