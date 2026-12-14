# Flow-OneshotVDO (`auto-make-short` + `series-short` v2.2)

**Clone-and-Run Dual-Skill Automated Vertical Video & AI Film Studio (9:16, 1080×1920)**  
- **`auto-make-short`** — YouTube Shorts ความรู้/ข่าว/กระแส (`0 cr` Zero-Flow หรือ `Eco 10–20 cr`, เสียงพากย์ไทยต่อเนื่อง `0 chops`, 7 Mood BGMs + 16 SFX, ซับ & ปก 9:16) + โฟลว์แยก **TikTok ปักตะกร้า `<= 15 วิ`**
- **`series-short` (Google Flow Film Director v2 + AI Video School)** — สตูดิโอ **หนังสั้น AI / ละครสั้นแนวตั้ง / ซีรีส์แอ็กชันต่อเนื่องเป็นตอนๆ บน Google Flow** ครบ 6 ขั้นตอน: Story Plan Stop Gate (ปัดตกพล็อตเดาง่าย) → เขียนบทสำหรับกล้อง AI + Tough Script Editor Pass → 3-Panel Character Sheet ไฟแบน + Clean Location Plate + ประโยคจัดแสง 4 ส่วน → สตอรี่บอร์ดล็อกแกน 180°/สายตา/ความเสียหายต่อเนื่อง → เจนแบบ Sequential Last-Frame / Jump To / Extend → เสียง 5 เลเยอร์ + J/L-Cut + เกรดสี 35mm Film Grain และตรวจ **`qa_1fps_motion.png` + `qa_cut_boundaries.png`** ส่งออกแยก `05_EXPORTS_READY/Series_Shorts/`

โคลน Repo นี้มาเปิดใน **Antigravity / Claude Code / Cursor / Codex** แล้วใช้งานได้ทันทีโดยไม่ต้องก๊อปปี้กฎเพิ่ม! ส่งแค่ **"หัวข้อ"** → ระบบจะ **ถามรูปแบบคลิป + โหมดเครดิต (รวมโหมด `0 เครดิต` หาฟุตเทจจริง 100%) + ช่องปลายทาง** → **เลือก BGM/SFX ให้เข้าอารมณ์เรื่อง** → **พากย์เสียงไทยต่อเนื่องไร้รอยตัด (`0 chops`)** → **ปิดท้ายด้วยชวนกดติดตาม + คำถามชวนคอมเมนต์** → **เรนเดอร์ซับ 9:16 + ภาพปก 9:16 + ตรวจภาพครบทุกช็อต (`qa_all_shots.png`)** → **บันทึก `EPISODE_LOG.md` & `CREDIT_LEDGER.md`** ครบจบในรอบเดียว!

---

## Quickstart: โคลนแล้วใช้งานได้เหมือนต้นฉบับทันที (3 ขั้นตอนจบใน 2 นาที!)

> **ทำไมโคลน v2.0 แล้วใช้งานได้ทันที?** Repo นี้ใส่ไฟล์ **`.agents/skills.json`** และ **`AGENTS.md`** ไว้ที่รากโปรเจกต์แล้ว เมื่อโคลนและเปิดโฟลเดอร์ใน Antigravity / Claude Code / Cursor / Codex เอเจนต์จะโหลดสกิล กฎเสียงสมูท โหมด 0 เครดิต คลังเพลง 7 อารมณ์ และกติกาปิดท้ายคำถามชวนคอมเมนต์ให้อัตโนมัติตั้งแต่ข้อความแรก!

```bash
# 1. โคลน Repo
git clone https://github.com/ThiraphongmZOZ/Flow-OneshotVDO.git
cd Flow-OneshotVDO

# 2. รันตัวติดตั้งคลิกเดียว (ลงแพ็กเกจ + โหลดฟอนต์ไทย + สร้าง 7 BGM & 16 SFX + ตั้งค่า config.json + รัน --doctor)
setup.bat          # Windows
./setup.sh         # macOS / Linux

# 3. เปิดโฟลเดอร์ Flow-OneshotVDO เป็น Workspace ใน Antigravity แล้วพิมพ์หัวข้อสั่งทำคลิปได้เลย!
# ตัวอย่าง: "ทำคลิปเรื่อง หน้ากากธรรมดาใส่ซ้อน 2 ชั้น กัน PM2.5 ได้จริงไหม?"
```

*(เคล็ดลับเสียงไทยธรรมชาติ 100%: ตอนตัวช่วย `setup.bat` ถามหา **Gemini API Key** แนะนำวางคีย์ฟรีจาก [Google AI Studio](https://aistudio.google.com/apikey) เพื่อใช้เสียง **Gemini 2.5 Flash TTS** แบบต่อเนื่อง `0 chops` — แต่ถ้ายังไม่ใส่ ระบบจะสลับใช้ **Continuous Single-Pass Edge-TTS** หรือ **Google Flow Voice** ที่แก้ให้นุ่มเนียนไม่ตัดหางเสียงแล้วเช่นกัน!)*

```mermaid
flowchart LR
    A["0. Setup Config & --doctor"] --> B["1. Topic Command"]
    B --> C{"2. Intake\n(Format + Link?)"}
    C --> D["3. Credit Guard Check\n(Eco 10-20 cr)"]
    D --> E["4. Flow Video + flow_slice\n+ yt-dlp / Screen + Flow Voice (0 cr)"]
    E --> F["5. Chrome RGBA Subtitles\n+ FFmpeg Audio Mix"]
    F --> G["6. Auto 9:16 Thumbnail (0 cr)\n+ 3-Round Visual QA Loop"]
    G -- "0-cr Fix First" --> F
    G -- "PASS" --> H["7. MP4 + Thumbnail + Publishing Pack\n+ EPISODE_LOG & CREDIT_LEDGER"]
    H --> I["8. Auto-Upload YouTube Shorts\n+ Custom Thumbnail (Session / API v3)"]
```

---

## Step-by-Step: ตั้งค่า Config ก่อนใช้งานจริง (ทำครั้งเดียวจบใน 3 นาที)

> **สำคัญ:** แนะนำให้ทำครบทั้ง **5 ขั้นตอนด้านล่าง** ก่อนสั่งผลิตคลิปแรก เพื่อให้เสียงไทย, ซับไทย, Google Flow MCP และตัวคุมเครดิตทำงานแบบ One-Shot ได้ 100% โดยไม่สะดุด

### ขั้นที่ 1: ติดตั้งโปรแกรมพื้นฐาน + ดึงสกิลลงเครื่อง

สิ่งที่ต้องมีบนเครื่อง: **Python 3.10+**, **FFmpeg (`ffmpeg` + `ffprobe`)**, **Node.js 18+**, และ **Google Chrome** (หรือ Edge/Chromium)

เลือกวิธีติดตั้งได้ 3 แบบ:

- **แบบที่ 1 — ติดตั้งเป็น Agent Skill (Antigravity / Claude Code / Cursor / Codex):**
  ```bash
  npx skills add ThiraphongmZOZ/Flow-OneshotVDO
  ```
- **แบบที่ 2 — ติดตั้งเป็น Antigravity Plugin เต็มรูปแบบ:**
  ```bash
  agy plugin install https://github.com/ThiraphongmZOZ/Flow-OneshotVDO
  ```
- **แบบที่ 3 — Clone มาใช้งานตรงๆ บนเครื่อง:**
  ```bash
  git clone https://github.com/ThiraphongmZOZ/Flow-OneshotVDO.git
  cd Flow-OneshotVDO
  pip install -r skills/auto-make-short/scripts/requirements.txt
  ```

*(หากใช้แบบที่ 1 หรือ 2 อย่าลืมรัน `pip install -r <path-to-skill>/scripts/requirements.txt` 1 ครั้ง)*

---

### ขั้นที่ 2: สร้าง Workspace ผลิตคลิป (`init_studio.py`)

สร้างโฟลเดอร์สตูดิโอของคุณ (แยกจากโฟลเดอร์โค้ด หรือใช้ `./my-shorts-studio` ก็ได้):

```bash
python skills/auto-make-short/scripts/init_studio.py --workspace ./my-shorts-studio
```

คำสั่งนี้จะสร้างทุกอย่างให้อัตโนมัติในครั้งเดียว:
- โฟลเดอร์งาน (`01_BRANDING_AND_PLAN/`, `03_EPISODES/`, `04_SHARED_ASSETS/Flow_Library/`, `05_EXPORTS_READY/`)
- ไฟล์ตั้งค่าเริ่มต้น `config.json`, สมุดประวัติ `EPISODE_LOG.md`, บัญชีเครดิต `CREDIT_LEDGER.md` และ `studio_dashboard.html`
- ดาวน์โหลดฟอนต์ไทย `Kanit-ExtraBold.ttf` + สังเคราะห์ชุดเสียง SFX/BGM ปลอดลิขสิทธิ์ + ภาพกรอบ `safe_zone_9x16_guide.png`

---

### ขั้นที่ 3: ตั้งค่า `config.json` แบบง่าย (เลือกได้ 3 วิธี)

#### วิธี A (แนะนำ — ง่ายที่สุด): รันตัวช่วยตั้งค่าแบบถาม-ตอบ 6 ข้อ
```bash
python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio
```
ตัวช่วยจะถามทีละข้อเป็นภาษาไทย (**กด `Enter` ข้ามได้ทุกข้อเพื่อใช้ค่าแนะนำโหมดประหยัดเครดิต**):
1. ชื่อช่อง / ลายน้ำมุมจอ (ไม่บังคับ)
2. แพ็กเกจ Google Flow (`standard` หรือ `ultra`)
3. โหมดคุมเครดิตหลัก (`eco` / `balanced` / `series`)
4. โควตาเครดิตรายวัน & รายเดือน (`50 / 1000`)
5. เสียงพากย์ไทยธรรมชาติจาก Google Flow (`achird` / `fenrir` / `charon` / `aoede` / `autonoe`) + ความเร็วพากย์ (`1.20x`)
6. API Keys เสริม (`Gemini` / `Pexels` / `Pixabay` — **ไม่ใส่ก็ใช้งานฟรีได้ 100%**)

#### วิธี B: ตั้งค่าในคำสั่งเดียวแบบไม่ต้องโต้ตอบ (Quick CLI)
```bash
python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio --quick \
  --plan standard --profile eco --daily-limit 50 --monthly-limit 1000 \
  --voice voices/achird --speed 1.20 --handle "@MyTechShorts"
```

#### วิธี C: แก้ไฟล์ `config.json` เอง (ดูต้นฉบับได้ที่ [`config.example.json`](./config.example.json))

| หัวข้อใน `config.json` | ค่าแนะนำ | จำเป็นไหม? | คำอธิบายแบบเข้าใจง่าย |
| :--- | :---: | :---: | :--- |
| `credit_budget.plan_tier` | `"standard"` | **ควรตั้ง** | `"standard"` (Free/Plus/Pro: Veo 3.1 Lite = `10 cr`) หรือ `"ultra"` (`5 cr`) |
| `credit_budget.default_profile` | `"eco"` | **ควรตั้ง** | `"eco"` (`10–20 cr/คลิป`), `"balanced"` (`20–35 cr`), `"series"` (`40–75 cr`) |
| `credit_budget.daily_credit_limit` | `50` | **ควรตั้ง** | โควตาเครดิตรายวัน (บัญชีฟรีได้ `50 cr/วัน`) |
| `credit_budget.monthly_credit_limit` | `1000` | **ควรตั้ง** | เพดานเครดิตรายเดือน ระบบจะบล็อกอัตโนมัติถ้าใกล้ทะลุงบ |
| `flow_mcp.default_model` | `"Veo 3.1 - Lite"` | แนะนำคงเดิม | เหมาจ่าย `10 cr` ต่อคลิป `8s 720p` แล้วแบ่งตัด 2 ช็อตด้วย `flow_slice` เหลือ `5 cr/ช็อต`! |
| `flow_mcp.default_count` | `1` | **ห้ามแก้เป็น 2** | ล็อกเจนทีละ 1 คลิป (ค่าเริ่มต้นของ Flow คือ 2 ซึ่งกินเครดิตเบิ้ล 2 เท่า) |
| `voice.flow_voice` | `"voices/achird"` | เลือกตามชอบ | เสียงไทยธรรมชาติ **ฟรี `0 cr`**: `achird` (ชายเป็นกันเอง), `fenrir` (ชายวัยรุ่น), `charon` (ชายทุ้ม), `aoede` (หญิงสดใส), `autonoe` (หญิงนุ่ม) |
| `voice.flow_stitch_speed` | `1.20` | แนะนำ `1.15–1.25` | ความเร็วเสียงพากย์สไตล์ Shorts กระชับไม่ยืด |
| `branding.channel_watermark` | `""` | ไม่บังคับ | ชื่อช่อง/ลายน้ำเล็กๆ ใน Safe Zone เช่น `"@MyTechShorts"` |
| `voice.gemini_api_key` | `""` | แนะนำมาก | คีย์ฟรีจาก [Google AI Studio](https://aistudio.google.com/apikey) ใช้เสียงไทยธรรมชาติ Gemini 2.5 Flash TTS อัตโนมัติ ไม่พังตามหน้าเว็บ Flow |
| `youtube_upload.enabled` | `false` | เปิดเมื่อพร้อมอัป | เปิดเป็น `true` เพื่อให้ระบบอัปโหลดคลิป + แคปชัน + คำอธิบาย + ป้าย AI ลง YouTube Shorts ทันทีหลังผ่าน QA (`mode: "api"` + สลับ `browser` อัตโนมัติ, `default_privacy: "public"`) |
| `visual_sources.pexels_api_key` / `pixabay_api_key` | `""` | ไม่บังคับ | ใส่เพิ่มได้ถ้าอยากดึงคลิป Stock 4K ฟรี (ถ้าไม่ใส่ ระบบดึงคลิปผ่าน `yt-dlp` ให้อัตโนมัติ) |

ดูสรุปค่า Config ปัจจุบันได้ทุกเมื่อ (ซ่อน API Key อัตโนมัติ):
```bash
python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio --show
```

---

### ขั้นที่ 4: เชื่อมต่อ Google Flow MCP (`flow-mcp` v2.12.0+)

ติดตั้ง MCP Server ของคอมมูนิตี้ [`ByteLandTechnology/flow-mcp`](https://github.com/ByteLandTechnology/flow-mcp) และล็อกอินบัญชี Google ที่มี Flow 1 ครั้ง:
```bash
npm install -g @flow-mcp/cli@latest
flow-mcp login
```

เพิ่มบล็อกนี้ใน `~/.gemini/config/mcp_config.json`:

- **macOS / Linux:**
  ```json
  {
    "mcpServers": {
      "flow-mcp": {
        "command": "flow-mcp",
        "args": ["serve", "--home", "~/.flow-mcp"],
        "env": { "FLOW_MCP_PAUSE": "25,70" }
      }
    }
  }
  ```
- **Windows** *(แนะนำชี้ตรงไปที่ไฟล์ `flow-mcp.exe` เพื่อเลี่ยงข้อความ banner จาก `npx`)*:
  ```json
  {
    "mcpServers": {
      "flow-mcp": {
        "command": "C:\\Users\\<YOUR_USER>\\.flow-mcp\\bin-2.12.0\\node_modules\\@flow-mcp\\win32-x64\\bin\\flow-mcp.exe",
        "args": ["serve", "--home", "C:\\Users\\<YOUR_USER>\\.flow-mcp"],
        "env": { "FLOW_MCP_PAUSE": "25,70" }
      }
    }
  }
  ```

*(ทางเลือกเสริม: เพิ่มสกิลผู้กำกับภาพจาก [`calesthio/generative-media-skills`](https://github.com/calesthio/generative-media-skills) ได้ด้วยคำสั่ง `npx skills add calesthio/generative-media-skills --skill social-short-production google-veo character-design-continuity cinematic-shot-direction storyboard-previsualization generated-media-qa`)*

---

### ขั้นที่ 5: (ทางเลือก) ตั้งค่าอัปโหลด YouTube Shorts อัตโนมัติ & สลับหลายช่อง (เปิด Chrome ล็อกอินจำ Session!)

รองรับการดูแลหลายช่องพร้อมกันใน Workspace เดียว (เช่น ช่อง `tech` แกดเจ็ต/AI, ช่อง `health` สุขภาพ/ลดน้ำหนัก) โดย **ไม่ต้องตั้งค่า Google Cloud Console** — แค่เปิด Chrome จริงล็อกอินช่องละ 1 ครั้ง ระบบจะจำ Session แยกโฟลเดอร์ `youtube_sessions/<ชื่อช่อง>/` *(อยู่ใน `.gitignore` อัตโนมัติ)* พร้อมล็อก `channel_id` กันลงผิดช่อง 100%:

```bash
# 1. เพิ่มหลายช่องใน 1 บรรทัด
python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio \
  --yt-upload on --yt-mode browser_session --yt-privacy public \
  --add-channel tech --channel-name "Tech & AI Shorts" --channel-handle "@TechShortsTH" --channel-niche "แกดเจ็ต, AI, ไอที" --channel-category 28
python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio \
  --add-channel health --channel-name "Health & Fit Shorts" --channel-handle "@HealthFitTH" --channel-niche "ลดน้ำหนัก, แคลอรี่, สุขภาพ" --channel-category 26

# 2. เปิด Chrome จริงให้ล็อกอินทีละช่อง 1 ครั้ง (รองรับ 2FA / Brand Account / จำ Session ถาวร!)
python skills/auto-make-short/scripts/upload_youtube.py login --workspace ./my-shorts-studio --channel tech
python skills/auto-make-short/scripts/upload_youtube.py login --workspace ./my-shorts-studio --channel health

# 3. ตรวจสถานะ Session ทุกช่อง + อัปโหลดตรงช่องด้วย --channel
python skills/auto-make-short/scripts/upload_youtube.py channels --workspace ./my-shorts-studio
python skills/auto-make-short/scripts/upload_youtube.py upload ./my-shorts-studio/03_EPISODES/EP01_Topic --workspace ./my-shorts-studio --channel health
```

*(ยังรองรับโหมด YouTube Data API v3 (`--yt-mode api` + `upload_youtube.py auth`) สำหรับสาย API ด้วย — ดูคู่มือครบทั้ง 2 แบบที่ [YOUTUBE_UPLOAD.md](./skills/auto-make-short/references/YOUTUBE_UPLOAD.md))*

---

### ขั้นที่ 6: รันตรวจความพร้อมทั้งเครื่อง (`--doctor`) ก่อนสั่งคลิปแรก!

```bash
python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio --doctor
```

คำสั่ง `--doctor` จะเช็กครบทุกอย่าง (`Python`, `ffmpeg`, `ffprobe`, `node`, `yt-dlp`, `Chrome/Edge`, ไลบรารี Python, `flow-mcp + cookies`, `config.json`, ฟอนต์ไทย, SFX/BGM และ Safe Zone) — ถ้าเห็น **`DOCTOR RESULT: READY!`** แปลว่าพร้อมสั่งผลิตแบบ One-Shot ทันที!

---

## วิธีใช้งานสกิล (`auto-make-short`) แบบ One-Shot ครบทุกโหมด

เมื่อติดตั้งสกิล/ปลั๊กอินและตั้งค่า `config.json` เสร็จแล้ว เปิด Workspace (`./my-shorts-studio`) ใน Antigravity, Claude Code, Cursor หรือ AI Agent ที่รองรับ Agent Skills แล้วสั่งงานด้วยภาษาไทยธรรมชาติหรือ `/auto-make-short` ได้ทันที:

### 1. โยนแค่ "หัวข้อ" — ระบบจะถามรูปแบบ + โหมดเครดิต + ช่องปลายทางให้อัตโนมัติ (Interactive Intake)
> `/auto-make-short ทำไมเสียงถ่ายรูปมือถือถึงเลียนแบบเสียงกล้องสมัยก่อน?`

ระบบจะถามยืนยันสั้นๆ ก่อนเริ่มผลิตจริงทุกครั้ง:
1. **เลือกรูปแบบคลิป:** คลิปสั้นทั่วไป (`short_standard`) / YouTube Shorts หลายซีนต่อเนื่อง (`yt_shorts_series`) / **TikTok ปักตะกร้า One-Shot `<= 15 วิ` (`tiktok_affiliate`)** / กำหนดเอง (`custom`)
2. **เลือกโหมดเครดิต Google Flow:** **`0 เครดิต (Zero-Flow)`** (ฟุตเทจจริง 4K + อัดหน้าจอเว็บ ไม่ติดป้าย AI) / **`Eco (10–20 cr)`** / **`Balanced (30 cr)`** / **`Series (50 cr)`**
3. **เลือกช่อง YouTube ปลายทาง (Multi-Channel):** แสดงรายการทุกช่องที่ตั้งไว้ใน `config.json` พร้อมล็อก `channel_id` กันลงผิดช่อง 100%

---

### 2. ตัวอย่างคำสั่งใช้งานจริง (ก๊อปไปดัดแปลงใช้ได้ทันที)

- **YouTube Shorts ความรู้/กระแส — โหมด `0 เครดิต` (ไม่เสียเครดิต Flow + ไม่ติดป้าย AI):**
  > `/auto-make-short ทำคลิปสั้น YouTube Shorts โหมด 0 เครดิต เรื่อง "วิกฤตฝุ่นอ้วน PM2.5 ทำไมหน้าหนาวหนักสุด + 3 วิธีกันฝุ่นง่ายๆ" ลงช่อง easy`
- **YouTube Shorts ผสม AI วิดีโอ — โหมด `Eco (20 cr)` หรือ `Series (50 cr)`:**
  > `/auto-make-short ทำคลิป YouTube Shorts โหมด Eco เรื่อง "แมวไม่รับรู้รสหวาน ความลับลิ้นน้องเหมียว" ลงช่อง health`
- **TikTok ปักตะกร้า One-Shot (`<= 15 วิ` — แยกโฟลว์เฉพาะ!):**
  > `/auto-make-short ทำคลิป TikTok ปักตะกร้า One-Shot 8 วิ (ใส่บทพูดไทยใน Google Flow ตรงๆ 10 cr) ลิงก์สินค้า https://shop.tiktok.com/...`
  - ระบบจะสลับไปใช้โฟลว์ **TikTok ปักตะกร้า** โดยอัตโนมัติ: คุมความยาว **ไม่เกิน 15 วินาที (`8–15s`)**, เติมเอฟเฟกต์เสียงสนุก (`boing`, `sparkle`, `cash_register`, `pop_double`, `swoosh_snap`) + BGM คึกคัก (`tiktok_upbeat_fun.wav`), และบันทึกไฟล์แยกโฟลเดอร์ไว้ที่ **`05_EXPORTS_READY/TikTok_Basket/`**
- **สั่งอัปโหลดลง YouTube Shorts พร้อมกรอกชื่อ/คำอธิบาย/แท็ก/AI Disclosure:**
  > `พร้อมอัปโหลดลงช่อง health` *(หรือรัน `upload_youtube.py upload ... --channel health`)*

---

### 3. ฟีเจอร์หลักที่ทำงานให้อัตโนมัติทุกตอน

| ฟีเจอร์ | รายละเอียด |
| :--- | :--- |
| **เสียงพากย์ไทยต่อเนื่องไร้รอยตัดทุกเอนจิน (`0 chops`)** | ทั้ง **Gemini 2.5 Flash TTS (`1.20x`)**, **Continuous Single-Pass `edge-tts`** และ **Google Flow Voice (`stitch_flow_voices.py` เฟดนุ่ม `-46dB` + tail cushion)** เก็บหางเสียงภาษาไทยครบทุกพยางค์ ไม่ขาดตอนเปลี่ยนซีน |
| **คลัง BGM 7 อารมณ์ + 16 SFX ปลอดลิขสิทธิ์** | เลือกอารมณ์ด้วย `"bgm_mood"` ใน `manifest.json` (`tech`, `exciting`, `fun`, `calm`, `mystery`, `dramatic`, `happy`) + เอฟเฟกต์เสียง 16 แบบ สังเคราะห์อัตโนมัติในเครื่อง 100% |
| **โหมดฟรี `0 เครดิต (Zero-Flow)`** | หาฟุตเทจจริง 4K/HD (`yt_clip`) + อัดหน้าจอเว็บจริง (`screen_video`) 100% ไม่เสียเครดิต Google Flow และไม่ติดป้าย AI (`yt_contains_synthetic_media: false`) |
| **Responsive Full-9:16 Overlays** | `render_overlays.py` จัดซับ กล่อง Hook และป้าย Badge กึ่งกลางสมมาตร (`50%`) เต็มจอ 9:16 พร้อมเงาไล่ระดับเนียนจรดขอบล่างไร้เส้นตัด, Progress Bar ชิดขอบบน และแก้บั๊กขอบ 16px ของ Chrome Headless บน Windows |
| **สร้างภาพปก 9:16 อัตโนมัติ (`0 cr`)** | `render_thumbnail.py` ดึงเฟรมตัวเอกที่คมชัดที่สุดมาทำภาพปก `1080×1920` JPEG (`< 2 MB`) หัวข้อใหญ่ชัดเจนไม่รก พร้อมอัปโหลดขึ้น YouTube Studio Desktop, YouTube API v3 (`thumbnails.set`), TikTok และ Reels |
| **แยกโฟลว์ TikTok ปักตะกร้า (`<= 15 วิ`)** | แยกกฎ QA (`6.5–16.5s`), ชุด SFX สนุก + BGM คึกคัก, รองรับใส่บทพูดไทยตรงๆ ใน Google Flow (`Veo 3.1 - Lite 8s` = **`10 cr/คลิป`**) และโฟลเดอร์ส่งออก `05_EXPORTS_READY/TikTok_Basket/` ออกจาก YouTube Shorts ชัดเจน |
| **กฎปิดท้ายชวนคอมเมนต์ + ไม่เอ่ยชื่อช่อง** | ปิดท้ายคลิปทุกตอนด้วย **กดติดตาม + คำถามชวนคิด 1 ข้อ** โดยไม่เอ่ยชื่อช่อง และตรวจเช็กอัตโนมัติผ่าน `qa_check.py -> outro_cta_check` |
| **All-Shot Visual QA (`qa_all_shots.png`)** | ตรวจสเปก + สร้างทั้ง `qa_contact_sheet.png` (Safe Zone 6 เฟรม) และ **`qa_all_shots.png` (เช็กลายน้ำ/ตัวหนังสือครบทุกช็อต `1..N`)** แล้วอัปเดต `EPISODE_LOG.md`, `CREDIT_LEDGER.md` และ `Content_Tracker.csv` อัตโนมัติ |

---

## คลังดนตรี BGM 7 อารมณ์ & 16 SFX (สังเคราะห์ปลอดลิขสิทธิ์อัตโนมัติ)

เลือกใส่ `"bgm_mood"` ใน `manifest.json` ให้ตรงอารมณ์ของเรื่องได้เลย:

| `bgm_mood` | ไฟล์ใน `04_SHARED_ASSETS/BGM/` | เหมาะกับแนวเนื้อหา | SFX แนะนำที่เข้ากัน |
| :---: | :--- | :--- | :--- |
| **`tech`** | `tech_pulse_default.wav` | เทคโนโลยี, AI, ความรู้ทั่วไป | `whoosh`, `pop`, `ding`, `glitch_zap`, `click` |
| **`exciting`** | `exciting_action.wav` | ตื่นเต้น, ข่าวด่วน, เร่งจังหวะ, แข่งขัน | `whoosh`, `riser`, `boom_impact`, `swoosh_snap`, `pop_double` |
| **`fun`** | `tiktok_upbeat_fun.wav` | สนุกสนาน, ปักตะกร้า TikTok, รีวิวของใช้ | `boing`, `pop_double`, `sparkle`, `cash_register`, `swoosh_snap` |
| **`calm`** | `calm_ambient.wav` | สงบ, สุขภาพ, จิตวิทยา, การนอน, ธรรมชาติ | `chime_calm`, `pop`, `ding`, `whoosh` |
| **`mystery`** | `mystery_suspense.wav` | ลึกลับ, สืบสวน, ทำไมถึงเป็นแบบนี้?, เรื่องแปลก | `mystery_chime`, `tick_clock`, `riser`, `vinyl_stop` |
| **`dramatic`** | `dramatic_cinematic.wav` | ดราม่า, เตือนภัย, สถิติช็อก, ประวัติศาสตร์ | `boom_impact`, `riser`, `vinyl_stop`, `tick_clock` |
| **`happy`** | `happy_lifestyle.wav` | สดใส, สัตว์เลี้ยง, อาหาร, เคล็ดลับชีวิตประจำวัน | `pop`, `sparkle`, `ding`, `boing` |

---

## ระบบประหยัดเครดิต Google Flow (`0 cr` ถึง `75 cr/คลิป`)

| โหมด (`credit_profile`) | ใช้เป็นค่าเริ่มต้นกับ | เพดานคลิป Flow | งบเครดิต/ตอน | วิธีทำให้งบต่ำแต่ภาพสวยคม |
| :--- | :--- | :---: | :---: | :--- |
| **`zero`** *(ฟรี 0 เครดิต)* | ความรู้, ข่าว, กระแส, สุขภาพ | **0 คลิป** | **`0 cr`** | หาฟุตเทจจริง 4K/HD (`yt_clip`) + อัดหน้าจอเว็บจริง (`screen_video`) 100% ไม่ติดป้าย AI + ตรวจลายน้ำทุกช็อตผ่าน `qa_all_shots.png` |
| **`eco`** *(แนะนำไฮบริด)* | คลิปสั้นทั่วไป, TikTok ปักตะกร้า | สูงสุด 2 คลิป | **10–20 cr** | เจน `Veo 3.1 - Lite` (`8s`, `720p`, `count: 1` = `10 cr`) เฉพาะ Hook + Hero → ตัดครึ่งหลังด้วย `flow_slice` (`0 cr`) + ฟุตเทจจริง/อัดจอ (`0 cr`) |
| **`balanced`** | คลิปเปิดตัวสินค้าสำคัญ | สูงสุด 3 คลิป | **20–35 cr** | ผสม `Veo 3.1 - Lite 8s` + `Omni 1.2 Flash 5s` สูงสุด 1 ช็อต |
| **`series`** | YT Shorts หลายซีนต่อเนื่อง | สูงสุด 5 คลิป | **40–75 cr** | ล็อกตัวละครด้วย `flow_character` + คุม `Omni 1.2 Flash` ไม่เกิน `8s` (กันเรต 2 เท่าช่วง `11–15s`) |

- **ตรวจงบก่อนเจนทุกครั้ง:** `credit_guard.py check` จะบล็อกทันทีถ้า `count > 1`, `Omni > 10s`, หรือทะลุเพดานงบ
- **สมุดบัญชีเครดิต + ประวัติคลิปอัตโนมัติ:** อัปเดต `01_BRANDING_AND_PLAN/CREDIT_LEDGER.md` และ `01_BRANDING_AND_PLAN/EPISODE_LOG.md` แยกตามประเภทคลิปให้อัตโนมัติทุกตอน

---

## คำสั่ง CLI ที่ใช้บ่อย

```bash
# ตั้งค่า Config / ดูสรุป / ตรวจความพร้อมเครื่อง
python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio
python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio --show
python skills/auto-make-short/scripts/setup_config.py --workspace ./my-shorts-studio --doctor

# เปิดตอนใหม่พร้อมระบุประเภทคลิปและลิงก์สินค้า
python skills/auto-make-short/scripts/new_episode.py EP01 Smart_Plug --workspace ./my-shorts-studio --format tiktok_affiliate --product-url "https://..."

# เช็กงบเครดิตก่อนสั่งเจน / ดูยอดเครดิตคงเหลือ / เก็บคลิปรีไซเคิล 0 เครดิต
python skills/auto-make-short/scripts/credit_guard.py check ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug --workspace ./my-shorts-studio
python skills/auto-make-short/scripts/credit_guard.py status --workspace ./my-shorts-studio
python skills/auto-make-short/scripts/credit_guard.py archive-clip ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug/01_raw_footage/shot_01.mp4 desk_stress --workspace ./my-shorts-studio --tags "hook,desk"

# รวมเสียงไทยธรรมชาติจาก Google Flow (0 เครดิตวิดีโอ)
python skills/auto-make-short/scripts/stitch_flow_voices.py ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug --speed 1.20

# รันท่อผลิตครบจบ: ดึงฟุตเทจ/flow_slice -> ซับไทย RGBA 9:16 -> ตัดต่อ MP4 -> เจนภาพปก 9:16 -> อัปเดต EPISODE_LOG -> QA Contact Sheet
python skills/auto-make-short/scripts/run_episode.py ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug --workspace ./my-shorts-studio --skip-voice

# เรนเดอร์เฉพาะภาพปก 9:16 (< 2 MB JPEG) หรือปรับเสียงต่อเนื่องไร้รอยตัดใหม่ (0 เครดิต)
python skills/auto-make-short/scripts/render_thumbnail.py ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug --workspace ./my-shorts-studio
python skills/auto-make-short/scripts/align_voice_audio.py ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug/02_audio_and_srt/raw_source.wav --speed 1.20

# สังเคราะห์ชุดเสียง SFX (รวมชุดสนุก TikTok: boing, cash_register, sparkle, pop_double, swoosh_snap) และ BGM
python skills/auto-make-short/scripts/synth_audio_pack.py --workspace ./my-shorts-studio

# ดูประวัติคลิปทั้งหมดแยกตามประเภท
python skills/auto-make-short/scripts/log_episode.py --workspace ./my-shorts-studio --list

# จัดการและดูรายชื่อหลายช่อง YouTube + พรีวิว/อัปโหลดแยกตามช่อง (--channel)
python skills/auto-make-short/scripts/upload_youtube.py channels --workspace ./my-shorts-studio
python skills/auto-make-short/scripts/upload_youtube.py upload ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug --workspace ./my-shorts-studio --channel tech --dry-run
python skills/auto-make-short/scripts/upload_youtube.py upload ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug --workspace ./my-shorts-studio --channel tech
```

---

## Repository Structure

```text
Flow-OneshotVDO/
├── AGENTS.md                                # กฎ Always-On โหลดอัตโนมัติทันทีเมื่อโคลน Repo เปิดใน Antigravity/Claude/Cursor
├── .agents/skills.json                      # ชี้ให้ Antigravity ค้นพบสกิล auto-make-short อัตโนมัติตั้งแต่โคลน
├── setup.bat / setup.sh                     # สคริปต์ติดตั้งคลิกเดียว (pip + init_studio + config wizard + --doctor)
├── README.md                                # คู่มือ Clone-and-Run Quickstart และตาราง BGM 7 อารมณ์ / 16 SFX
├── config.example.json                      # ไฟล์ตัวอย่าง Config (รวมโหมด zero 0 cr และ bgm_moods 7 อารมณ์)
├── plugin.json                              # Antigravity Plugin manifest (v2.0.0)
├── assets/logo.svg                          # Square high-contrast plugin logo
├── rules/AGENTS.md                          # กฎสำหรับโหมดติดตั้งแบบ Antigravity Plugin (ซิงก์ตรงกับ AGENTS.md)
├── skills/
│   ├── auto-make-short/                     # สกิลหลัก: YouTube Shorts (0 cr / Eco) + TikTok ปักตะกร้า (<= 15 วิ)
│   │   ├── SKILL.md
│   │   ├── references/
│   │   └── scripts/
│   └── series-short/                        # สกิลแยกใหม่: Google Flow Film Director v2 + AI Video School (หนังสั้น/ซีรีส์ AI)
│       ├── SKILL.md                         # 6-Stage Locked-Decision Director Pipeline + 4 Modes (A/B/C/D)
│       └── references/                      # STORY_AND_SCRIPT_PLAYBOOK, CINEMATOGRAPHY_AND_LIGHTING_BIBLE, GOOGLE_FLOW_AI_VIDEO_SCHOOL_GUIDE, PROMPT_BLUEPRINTS, SOUND_DESIGN_AND_POST_POLISH, SCRIPT_AND_STORYBOARD_TEMPLATES
├── templates/                               # EPISODE_LOG.md, Script_HCBR_Template.md, Content_Tracker.csv, studio_dashboard.html
├── examples/sample_manifest.json            # ตัวอย่าง manifest.json
└── LICENSE                                  # MIT License
```

---

## Credits & License

- Built for seamless integration with [`ByteLandTechnology/flow-mcp`](https://github.com/ByteLandTechnology/flow-mcp) and compatible with [`calesthio/generative-media-skills`](https://github.com/calesthio/generative-media-skills).
- Released under the **MIT License** — see [LICENSE](./LICENSE).
