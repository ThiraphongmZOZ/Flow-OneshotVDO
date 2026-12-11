# Copyright, AI Disclosure & Platform Monetization Policy

Compliance guardrails built into `auto-make-short` to protect channel reach and monetization eligibility across **YouTube Shorts**, **TikTok**, and **Meta Reels**.

---

## 1. Footage Rights & Transformative Fair Use

| Source | Risk Level | Mandatory Rules |
| :--- | :---: | :--- |
| **Your own Screen Recording / `screen_video`** | Safe | Best choice for AI/web/app tutorials. Zoom browser `125–150%` for mobile readability. |
| **Royalty-Free Stock APIs (Pexels, Pixabay, Mixkit)** | Safe | No watermark; configure free API keys in `config.json` or env vars (`PEXELS_API_KEY`, `PIXABAY_API_KEY`). |
| **Google Flow AI Video (`ai_video`)** | Safe (with label) | Generated via your own Google Flow subscription; must carry platform AI disclosure labels when photorealistic. |
| **Official Brand / Kickstarter Demo Clips (`yt_clip`)** | Transformative Only | 1) Slice **3–5 seconds max** per shot (never whole clips).<br>2) **Mute original audio 100%.**<br>3) Crop to `9:16` + zoom (`1.08x`) + color polish + overlays + original educational narration. |
| **Other Creators' Reviews** | High Risk (Avoid) | Copy & Develop only the *idea/structure* — never re-upload another creator's edited review. |

- **Music (BGM):** Use royalty-free instrumental tracks (built-in `synth_audio_pack.py`, YouTube Audio Library, or Pixabay Music). Never use copyrighted pop audio on YouTube Shorts.

---

## 2. AI Content Disclosure Labels

- **YouTube Shorts (*Altered or synthetic content*):** Enable disclosure whenever photorealistic AI video shots (`Omni 1.2 Flash` / `Veo 3.1`) depict realistic people, places, or events.
- **TikTok (*AI-generated content*):** Toggle ON for realistic AI video segments to prevent automated Reach suppression.
- **Meta (Facebook / Instagram Reels — *AI Info*):** Always apply the AI label on realistic AI clips to avoid feed demotion.
- `compose_video.py` automatically checks `manifest.json` for `ai_video` / `ai_image` shots and prints an explicit reminder inside `publishing_pack.md`.

---

## 3. Cross-Platform Narration & Monetization Rules

- **Cross-Post Clean Audio:** Keep platform-specific calls to action (such as *"กดตะกร้าสีเหลือง"* or naming competitor marketplaces) OUT of the main voiceover audio track so the same `.mp4` publishes cleanly to both YouTube Shorts and TikTok. Place platform-specific CTAs inside `publishing_pack.md` captions and pinned comments.
- **YouTube Reused-Content Protection:** Avoid static automated slideshows. Always pair original commentary with active 3–5s visual cuts, synchronized typography, visual cues, and bespoke Flow clips.
- **TikTok Shop Affiliate Hygiene:**
  - Soft-sell 85% Problem → Solution (avoid aggressive hype or unverified percentage claims).
  - Vet products before linking: store rating `>= 4.7–4.8`, verified sales history, healthy commission (`8–15%`).
