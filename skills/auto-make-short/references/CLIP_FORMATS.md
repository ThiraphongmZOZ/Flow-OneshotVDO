# Clip Format Presets & Pre-Flight Intake Blueprint (`CLIP_FORMATS.md`)

When the user triggers `auto-make-short` with a topic, use this blueprint to classify the production format, enforce required inputs (such as a product link for TikTok Affiliate), and tune pacing, Flow shots, overlays, and publishing metadata.

---

## 1. Interactive Pre-Flight Intake Rules

### Step A — Format Selection Question
If the user provides a topic **without** clearly specifying the clip format, **STOP before scripting or generating any media** and ask them to pick a format (use `ask_question` when available, or numbered choices in chat):

1. **คลิปสั้นทั่วไป (`short_standard`)** — 30–40 วินาที, Hybrid (Google Flow 2–4 ช็อตฮีโร่ + ฟุตเทจจริง/อัดจอ) โพสต์ได้ทั้ง YouTube Shorts & TikTok
2. **คลิป YouTube Shorts หลายซีนต่อเนื่อง (`yt_shorts_series`)** — 35–55 วินาที, เล่าเรื่องต่อเนื่อง 4–8 ซีนด้วย Google Flow ล็อกตัวละคร/แสง/สไตล์เดียวกันตลอดเรื่อง (เน้น Stay-to-Watch & AVD)
3. **คลิป TikTok ปักตะกร้า (`tiktok_affiliate`)** — 25–38 วินาที, โครงสร้าง ปัญหา → เดโมสินค้าชัดๆ → ผลลัพธ์ + ป้ายราคา/จุดขาย พร้อมแพ็กปักตะกร้า TikTok Shop
4. **กำหนดเอง (`custom`)** — ระบุความยาว แพลตฟอร์ม จำนวนซีน หรือสไตล์เฉพาะที่ต้องการ

*Smart Skip Rule:* If the user's message ALREADY states the format clearly (e.g., *"ทำคลิป TikTok ปักตะกร้า เรื่อง..."* or *"ทำคลิป YouTube Shorts หลายซีนต่อเนื่อง เรื่อง..."*), do **NOT** re-ask Step A — go straight to Step B (if needed) or Stage 1.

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
| **Target Duration** | 30–40s | 35–55s | 25–38s | User-defined |
| **Shot Count** | 9–12 shots (3–4.5s/shot) | 4–8 linked continuous scenes (5–8s/scene) | 7–10 fast conversion shots (2.5–4s/shot) | User-defined |
| **Primary Visuals** | Hybrid: 2–4 Flow hero shots + `yt_clip` / `screen_video` / `stock_video` | 100% Google Flow (`flow_character` + `flow_generate` + `flow_scenes`) with strict visual continuity | Flow pain-point Hook + Real product demo (`yt_clip` / close-up Flow hero) + Before/After proof | User-defined |
| **Narrative Structure** | H.C.B.R. (Hook → Context → But → Reveal) | Continuous Story Arc (Cold Open → Escalation → Twist → Payoff / Series Cliffhanger) | P.A.D.C. (Pain Hook → Agitate → Demo Proof → Price/Value CTA) | User-defined |
| **Voiceover Rule** | Cross-platform clean (no rival platform words) | Expressive storytelling pacing (`1.15x–1.20x`) or `flow_native` after 1-shot accent check | Crisp energetic pacing (`1.20x–1.25x`); default clean audio for cross-post OR soft CTA *"พิกัดอยู่ด้านล่างครับ"* when `tiktok_only_cta: true` | User-defined |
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

## 4. Extra Conversion & Compliance Rules for `tiktok_affiliate`
1. **First 2.5 seconds must show the pain point visually** (not a generic product beauty shot).
2. **Never fabricate prices, discounts, or exaggerated medical/electrical claims** — verify against the user's product link or web search.
3. **Never put fake TikTok Shop basket stickers inside the red bottom-left danger zone** (`Y > 1450 px`); place price/benefit badges strictly inside the Safe Zone (`Y: 320–520 px` or `Y: 980–1150 px`).
4. Always write `publishing.affiliate_url`, `publishing.affiliate_product`, `publishing.affiliate_price`, and `publishing.affiliate_usp` into `manifest.json` so both `publishing_pack.md` and `EPISODE_LOG.md` record the exact product details automatically.
