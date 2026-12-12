# Clip Format Presets & Pre-Flight Intake Blueprint (`CLIP_FORMATS.md`)

When the user triggers `auto-make-short` with a topic, use this blueprint to classify the production format, enforce required inputs (such as a product link for TikTok Affiliate), and tune pacing, Flow shots, overlays, and publishing metadata.

---

## 1. Interactive Pre-Flight Intake Rules

### Step A — Format & Credit Mode Selection Question
If the user provides a topic **without** clearly specifying the clip format or credit mode, **STOP before scripting or generating any media** and ask them in ONE concise prompt (`ask_question` or numbered choices):

**1. รูปแบบคลิป (`clip_format`):**
1. **คลิปสั้นทั่วไป (`short_standard`)** — 35–46 วินาที, โพสต์ได้ทั้ง YouTube Shorts & TikTok
2. **คลิป YouTube Shorts หลายซีนต่อเนื่อง (`yt_shorts_series`)** — 35–55 วินาที, เล่าเรื่องต่อเนื่อง 4–8 ซีนด้วย Google Flow ล็อกตัวละคร/แสง/สไตล์เดียวกันตลอดเรื่อง (เน้น Stay-to-Watch & AVD)
3. **คลิป TikTok ปักตะกร้า One-Shot (`tiktok_affiliate` — แยกโฟลว์เฉพาะ!)** — **ไม่เกิน 15 วินาที (`8–15s`)**, จบในคลิปเดียว สนุก แอ็กชันเร็ว เอฟเฟกต์เสียงจัดเต็ม (`boing`, `sparkle`, `cash_register`, `swoosh_snap` + `tiktok_upbeat_fun.wav`) ส่งออกแยกโฟลเดอร์ `05_EXPORTS_READY/TikTok_Basket/` รองรับใส่บทพูดไทยลง Prompt Google Flow ตรงๆ (`flow_native`) หรือสลับพากย์ไทยไว `1.28x` อัตโนมัติ
4. **กำหนดเอง (`custom`)** — ระบุความยาว แพลตฟอร์ม จำนวนซีน หรือสไตล์เฉพาะที่ต้องการ

**2. โหมดเครดิต Google Flow (`credit_profile`):**
1. **`zero` — ฟรี `0 เครดิต` (Zero-Flow)** *(แนะนำสายความรู้/ข่าว/กระแส)* — หาฟุตเทจจริง 4K/HD (`yt_clip`) + อัดหน้าจอเว็บจริง (`screen_video`) 100%, เสีย `0 cr`, ไม่ติดป้าย AI (`yt_contains_synthetic_media: false`)
2. **`eco` — ประหยัดสุด (`10–20 cr/คลิป`)** — เจน Flow 1–2 ช็อตฮีโร่ + ตัดแบ่งครึ่งหลัง (`flow_slice`, `0 cr`) + ฟุตเทจจริง
3. **`balanced` — สมดุล (`20–35 cr/คลิป`)** — เจน Flow 2–3 ช็อต
4. **`series` — ซีรีส์ (`40–75 cr/คลิป`)** — เจน Flow 4–5 ซีนล็อกตัวละคร

*Smart Skip Rule:* If the user's message ALREADY states the format or credit mode clearly (e.g., *"ทำคลิปสั้นโหมด 0 เครดิต เรื่อง..."* or *"ทำคลิป TikTok ปักตะกร้า เรื่อง..."*), do **NOT** re-ask that field — go straight to Step B (if needed) or Stage 1.

### Step B — Mandatory Product Link Gate (For `tiktok_affiliate` Only)
Whenever the chosen format is `tiktok_affiliate`:
- Check if the user already provided a product URL (`affiliate_url`, e.g., TikTok Shop, Shopee, Lazada, official store link).
- **If NO product URL was attached yet:** Ask the user directly before writing the script:
  > *"ขอ **ลิงก์สินค้า** สำหรับปักตะกร้าด้วยครับ (TikTok Shop / Shopee / เว็บสินค้า) พร้อมราคาโปรหรือจุดเด่นที่อยากเน้น (ถ้ามี) — หรือตอบว่า **'ยังไม่มีลิงก์'** เพื่อให้ผมค้นสเปกและราคาตลาดจริงแทนครับ"*
- **Once the link is supplied:**
  1. Store it in `manifest.json` -> `publishing.affiliate_url`.
  2. Inspect / verify real product name, price range, and genuine key features (never invent fake specs or discounts).
  3. Include product name, URL, price, USP, and TikTok Shop keywords in `publishing_pack.md` AND log them to `01_BRANDING_AND_PLAN/EPISODE_LOG.md`.

---

## 2. Preset Blueprints by `clip_format`

| Field | `short_standard` (คลิปสั้นทั่วไป) | `yt_shorts_series` (YT Shorts หลายซีนต่อเนื่อง) | `tiktok_affiliate` (TikTok ปักตะกร้า) | `custom` (กำหนดเอง) |
| :--- | :--- | :--- | :--- | :--- |
| **Target Duration** | 30–40s | 35–55s | **8–15s (Hard max 15s One-Shot!)** | User-defined |
| **Shot Count** | 9–12 shots (3–4.5s/shot) | 4–8 linked continuous scenes (5–8s/scene) | **1–2 Flow clips (`10–20 cr`) or 3–4 rapid action cuts** | User-defined |
| **Primary Visuals** | Hybrid: 2–4 Flow hero shots + `yt_clip` / `screen_video` / `stock_video` | 100% Google Flow (`flow_character` + `flow_generate` + `flow_scenes`) with strict visual continuity | **High-activity 1–2 shot Google Flow product action demo** (`Veo 3.1 - Lite 8s`: rapid physical proof, splash/flex/before-after, fun lively energy) | User-defined |
| **Narrative Structure** | H.C.B.R. (Hook → Context → But → Reveal) | Continuous Story Arc (Cold Open → Escalation → Twist → Payoff / Series Cliffhanger) | **Ultra-Fast 3-Beat One-Shot (0–3s Fun Action Hook → 3–10s Live Proof → 10–15s Price Punch + Yellow Basket CTA)** | User-defined |
| **Voiceover & SFX** | Cross-platform clean (`1.20x`) + subtle `tech_pulse_default.wav` | Expressive storytelling pacing (`1.15x–1.20x`) or `flow_native` | **Option 1: Thai dialogue inside Flow prompt (`audio_mode: "flow_native"`)** (test first; instant 0-cr fallback to **Option 2: Punchy `1.28x` Gemini TTS + Flow action SFX at `-14 dB`**) + playful SFX (`boing`, `sparkle`, `cash_register`, `pop_double`, `swoosh_snap`) + upbeat `tiktok_upbeat_fun.wav` | User-defined |
| **Export Folder** | `05_EXPORTS_READY/To_Publish/` | `05_EXPORTS_READY/To_Publish/` | **`05_EXPORTS_READY/TikTok_Basket/` (Dedicated!)** | `05_EXPORTS_READY/To_Publish/` |
| **Overlays & Badges** | Hook box (0–4s) + Thai subtitles + highlight keywords | Hook box (0–4s) + optional `EP / Part` badge + clean cinematic subtitles | Hook box (0–3.5s) + Price/Value badge (`visual_cue` inside Safe Zone, e.g., `"งบหลักร้อย!"`) + bold benefit highlights | User-defined |
| **Default Pillar Tag** | `2_AI_Trick` or `1_Gadget_Affiliate` | `3_Tech_Story` | `1_Gadget_Affiliate` | `4_Custom` |
| **Default Credit Profile** | `eco` (`10–20 cr`, max 2 Flow clips) | `series` (`40–75 cr`, max 5 Flow clips) | `eco` (`10–20 cr`, max 2 Flow clips) | `eco` (or user-defined) |
| **Log Section in `EPISODE_LOG.md`** | `1. คลิปสั้นทั่วไป` | `2. คลิป YouTube Shorts หลายซีนต่อเนื่อง` | `3. คลิป TikTok ปักตะกร้า` | `4. คลิปรูปแบบอื่นๆ / กำหนดเอง` |

---

## 3. Extra Continuity Rules for `yt_shorts_series`
1. Lock the recurring character/protagonist/host using `flow_character` before generating scenes.
2. Specify identical **lighting mood, color palette, lens feel, wardrobe, and environment** across every `flow_prompt` so consecutive scenes cut seamlessly.
3. Fill `manifest.json` -> `series` (`{"name": "...", "part": 1, "continuity_hook": "..."}`) so `EPISODE_LOG.md` automatically tracks which episode belongs to which ongoing story series.
4. Confirm the Shot List with the user before queuing > 4 Flow video generations unless they requested full unattended execution.

## 4. Extra Conversion & Compliance Rules for `tiktok_affiliate` (Dedicated <=15s One-Shot Flow)
1. **Strictly keep total duration `<= 15 seconds` (`8s` 1-shot = `10 cr`, or `12–15s` 2-shot = `20 cr`)** — completely separated from YouTube Shorts (`30–45s`), exported to `05_EXPORTS_READY/TikTok_Basket/`.
2. **High Activity & Fun Audio Every Second:** Every clip must show continuous dynamic physical action (flexing, splashing, tossing, dramatic reaction, instant reveal) paired with energetic SFX (`boing`, `sparkle`, `cash_register`, `pop_double`, `swoosh_snap`) and upbeat BGM (`tiktok_upbeat_fun.wav`).
3. **Thai Speech in Google Flow Prompt (`flow_native`) + Safety Fallback:** You may put short punchy Thai speech directly inside the Google Flow prompt (`audio_mode: "flow_native"`). Always listen/check the generated clip: if Thai pronunciation & price numbers sound crisp and fun, keep `flow_native`; if accent/digits sound off, swap immediately to punchy `1.28x` Gemini TTS (`voiceover_mix`) while keeping Flow's action sound effects at `-14 dB` (**0 extra credits**).
4. **Never fabricate prices, discounts, or exaggerated medical/electrical claims** — verify against the user's product link or screenshots.
5. **Never put fake TikTok Shop basket stickers inside the red bottom-left danger zone** (`Y > 1450 px`); place price/benefit badges strictly inside the Safe Zone (`Y: 320–460 px`).
6. Always write `publishing.affiliate_url`, `publishing.affiliate_product`, `publishing.affiliate_price`, and `publishing.affiliate_usp` into `manifest.json` so both `publishing_pack.md` and `EPISODE_LOG.md` record the exact product details automatically.
