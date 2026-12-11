# Flow-OneshotVDO (`auto-make-short`)

**End-to-End Automated Vertical Video Studio (YouTube Shorts & TikTok — 9:16, 1080×1920)**  
Agent Skill + Antigravity Plugin + Portable Python/FFmpeg Production Engine

ส่งแค่ **"หัวข้อ"** ให้ AI Agent แล้วระบบจะ **ถามประเภทคลิปที่ต้องการก่อนเริ่ม** (คลิปสั้นทั่วไป / YouTube Shorts หลายซีนต่อเนื่อง / TikTok ปักตะกร้าพร้อมขอลิงก์สินค้าอัตโนมัติ) จากนั้นรันครบวงจรตั้งแต่: **วิจัยข้อมูล → เขียนสคริปต์ → เจนเสียงพากย์ธรรมชาติฟรีผ่าน Google Flow (`flow_voice_preview`) → เจนวิดีโอ AI 9:16 ผ่าน `flow-mcp` + ตัดฟุตเทจจริง 3–4 วิ (`yt-dlp`) → เรนเดอร์ซับไทยคมชัดไร้สระลอย (`Chrome RGBA`) → ตัดต่อมิกซ์เสียง FFmpeg → วนลูป QA ตรวจภาพจริง 6 เฟรมสูงสุด 3 รอบ → บันทึกประวัติแยกหมวดหมู่ลง `EPISODE_LOG.md`** จนได้ไฟล์ `.mp4` พร้อมโพสต์!

---

## Architecture / ภาพรวมการทำงาน

```mermaid
flowchart LR
    A["1. Topic Command"] --> A2{"2. Interactive Intake\n(Format + Product Link?)"}
    A2 --> B["3. Fact-Check & Manifest"]
    B --> C["4. Natural Voice (Flow Voice / Gemini TTS)"]
    B --> D["5. Real Moving Video (Flow MCP + yt-dlp + Screen)"]
    C --> E["6. Chrome RGBA Subtitles (Thai Safe Zone)"]
    D --> F["7. FFmpeg Compose + Ambient/BGM/SFX Mix"]
    E --> F
    F --> G["8. 3-Round QA Loop (ffprobe + 6-Frame Audit)"]
    G -- "Fix & Re-render" --> B
    G -- "PASS" --> H["9. MP4 + Publishing Pack + EPISODE_LOG.md"]
```

### จุดเด่นหลัก (Key Highlights)
- **Google Flow Credit Guard & Eco Mode (`10–20 cr/คลิป`):** คุมงบเครดิตอัตโนมัติด้วย `credit_guard.py` (ล็อก `count: 1`, ใช้ `Veo 3.1 - Lite 8s = 10 cr` แล้วตัดแบ่งเป็น 2 ช็อตด้วย `flow_slice` เหลือ `5 cr/ช็อต` + รีไซเคิลคลิปใน `Flow_Library` `0 cr` + เสียงพากย์ `flow_voice_preview` `0 cr` + กัน `Omni 1.2 Flash >10s` ที่คิดเรต 2 เท่า) พร้อมสมุดบัญชี `CREDIT_LEDGER.md` แสดงยอดคงเหลือและประมาณการจำนวนคลิปที่ทำได้เพิ่ม!
- **Interactive Clip-Format Intake + Affiliate Link Gate:** แค่พิมพ์ `/auto-make-short <หัวข้อ>` ระบบจะถามก่อนว่าต้องการทำ **คลิปสั้นทั่วไป**, **YouTube Shorts หลายซีนต่อเนื่อง**, **TikTok ปักตะกร้า** หรือ **กำหนดเอง** — และถ้าเลือก **TikTok ปักตะกร้า** แต่ยังไม่ได้แนบลิงก์สินค้า ระบบจะขอลิงก์สินค้าก่อนเขียนสคริปต์และดึงรายละเอียดจริงมาใส่แพ็กปักตะกร้าให้อัตโนมัติ
- **Continuous Categorized `EPISODE_LOG.md`:** บันทึกประวัติทุกคลิปแยกตามประเภทคลิปพร้อมโน้ตสั้นๆ ลิงก์สินค้า และสถานะลง `01_BRANDING_AND_PLAN/EPISODE_LOG.md` อัตโนมัติทุกตอน เพื่อเช็กไม่ให้หัวข้อซ้ำและวางแผนซีรีส์ต่อได้ทันที
- **100% Real Moving Video (No Slideshows):** ผสมวิดีโอ AI 9:16 จาก Google Flow (`Omni 1.2 Flash` / `Veo 3.1`) กับฟุตเทจเดโมสินค้าจริง 3–5 วิ (`yt-dlp` ปิดเสียงเดิม + ปรับสีตามหลัก Fair Use) และ `screen_video` อัดหน้าเว็บเลื่อนจริง
- **Free Natural Voiceover (Zero API Key):** ใช้ `flow_voice_preview` + `stitch_flow_voices.py` ดึงเสียง Gemini Native TTS (`audio/wav` แท้) จากสมาชิก Google Flow ทีละบรรทัดโดยไม่เสียเครดิตเจนวิดีโอ (พร้อมรองรับ Gemini 2.5 Flash TTS API, นำเข้า `.wav` จาก Google AI Studio, หรือ `edge-tts` สำรอง)
- **Flawless Thai/Unicode Subtitles:** เรนเดอร์ซับไตเติลโปร่งใส `1080×1920 RGBA` ด้วย Chrome Headless + ฟอนต์ `Kanit-ExtraBold` หมดปัญหาวรรณยุกต์/สระไทยซ้อน พร้อมไฮไลต์คำสำคัญและกรอบ Safe Zone ร่วมของ YouTube Shorts + TikTok
- **Hybrid Audio Mixing:** เก็บเสียงบรรยากาศจริง (Ambient/SFX) จากคลิป Google Flow ไว้เบาๆ (`-18 dB`) ใต้เสียงพากย์ (`-14 LUFS`) + BGM ปลอดลิขสิทธิ์ (`-24 dB`) + SFX จุดเปลี่ยนช็อต
- **Built-in 3-Round Visual QA Loop:** ตรวจสเปก `ffprobe` + สร้างภาพ `qa_contact_sheet.png` 6 เฟรมพร้อมเส้น Safe Zone ให้ Agent เปิดตรวจด้วยสายตาและแก้เองจนผ่าน
- **Offline Studio Dashboard:** แถมไฟล์ `templates/studio_dashboard.html` เปิดในเบราว์เซอร์ได้ทันที (จับเวลาสคริปต์ H.C.B.R., จอจำลอง 9:16 Safe Zone, ตารางคิวผลิต และเครื่องคำนวณ Golden Numbers KPI)

---

## Prerequisites / สิ่งที่ต้องมีบนเครื่อง

- **Python 3.11+** + **FFmpeg (`ffmpeg` & `ffprobe`)** ใน PATH
- **Node.js 18+** (`node` & `npx`)
- **Google Chrome** (หรือ Chromium / Microsoft Edge)
- **สำหรับใช้ Google Flow (แนะนำ):** ติดตั้ง MCP Server ของคอมมูนิตี้ [`ByteLandTechnology/flow-mcp`](https://github.com/ByteLandTechnology/flow-mcp) เวอร์ชัน **`2.12.0+`** (ใช้บัญชีสมาชิก Google Flow ของคุณเอง ไม่ต้องเสียค่า API แยก)

---

## Installation / วิธีติดตั้ง (เลือกได้ 3 แบบ)

### วิธีที่ 1: ติดตั้งเป็น Agent Skill ในคำสั่งเดียว (Antigravity / Claude Code / Cursor / Codex)
```bash
npx skills add ThiraphongmZOZ/Flow-OneshotVDO
```

### วิธีที่ 2: ติดตั้งเป็น Antigravity Plugin
ติดตั้งผ่าน CLI หรือ Clone ไปไว้ในโฟลเดอร์ปลั๊กอินของ Antigravity:
```bash
agy plugin install https://github.com/ThiraphongmZOZ/Flow-OneshotVDO
```
หรือติดตั้งแบบ Manual ที่:
- Windows: `%USERPROFILE%\.gemini\config\plugins\auto-make-short`
- macOS / Linux: `~/.gemini/config/plugins/auto-make-short`

*(Repo นี้มี `plugin.json`, `assets/logo.svg`, `rules/AGENTS.md` และ `skills/auto-make-short/SKILL.md` ครบตามมาตรฐาน Antigravity Plugin พร้อมใช้งานทันที)*

### วิธีที่ 3: Clone ใช้งานตรงในโปรเจกต์
```bash
git clone https://github.com/ThiraphongmZOZ/Flow-OneshotVDO.git
cd Flow-OneshotVDO
pip install -r skills/auto-make-short/scripts/requirements.txt
```

---

## Setup Workspace & Google Flow MCP (ทำครั้งเดียว)

### 1. ติดตั้งแพ็กเกจ Python และสร้าง Workspace ผลิตคลิป
```bash
pip install -r skills/auto-make-short/scripts/requirements.txt
python skills/auto-make-short/scripts/init_studio.py --workspace ./my-shorts-studio
```
คำสั่ง `init_studio.py` จะสร้างโครงสร้างโฟลเดอร์ทั้งหมด ดาวน์โหลดฟอนต์ไทย (`Kanit-ExtraBold`, `IBMPlexSansThai-Bold`), สังเคราะห์ชุดเสียง SFX/BGM ปลอดลิขสิทธิ์ และสร้างภาพ `safe_zone_9x16_guide.png` ให้อัตโนมัติ

### 2. เชื่อมต่อ Google Flow MCP (`flow-mcp` v2.12.0+)
ติดตั้งและล็อกอิน 1 ครั้งด้วยบัญชี Google ที่มีแพ็กเกจ Flow:
```bash
npm install -g @flow-mcp/cli@latest
flow-mcp login
```
เพิ่มบล็อกนี้ใน `~/.gemini/config/mcp_config.json` (ปรับพาธให้ตรงกับเครื่องของคุณ):
```json
{
  "mcpServers": {
    "flow-mcp": {
      "command": "flow-mcp",
      "args": ["serve", "--home", "~/.flow-mcp"],
      "env": {
        "FLOW_MCP_PAUSE": "25,70"
      }
    }
  }
}
```
*(บน Windows แนะนำชี้ `command` ตรงไปที่ไฟล์ `flow-mcp.exe` และใช้พาธเต็มของ `--home` เพื่อหลีกเลี่ยงข้อความ banner จาก `npx`)*

### 3. (ทางเลือก) เสริมสกิลผู้กำกับภาพจากคอมมูนิตี้
เพื่อยกระดับมุมกล้อง แสง และความต่อเนื่องของตัวละครข้ามช็อต สามารถติดตั้งชุดสกิลเสริมจาก [`calesthio/generative-media-skills`](https://github.com/calesthio/generative-media-skills) เพิ่มได้:
```bash
npx skills add calesthio/generative-media-skills --skill social-short-production google-veo character-design-continuity cinematic-shot-direction storyboard-previsualization generated-media-qa
```

---

## Usage / วิธีสั่งงาน Agent

เปิด Workspace ที่สร้างไว้ (เช่น `./my-shorts-studio`) ใน Antigravity หรือ AI Agent ของคุณ แล้วสั่งได้เลย:

- **สั่งแบบโยนแค่หัวข้อ (ให้ Agent ถามเลือกประเภทคลิปให้อัตโนมัติ):**
  > `/auto-make-short ปลั๊กไฟอัจฉริยะวัดค่าไฟเรียลไทม์`
  *(Agent จะถามทันทีว่าจะทำเป็น คลิปสั้นทั่วไป / YT Shorts หลายซีนต่อเนื่อง / TikTok ปักตะกร้า — และถ้าเลือกปักตะกร้าจะขอลิงก์สินค้าก่อนลงมือ)*
- **สั่งตรงแบบระบุประเภทพร้อมลิงก์ (ข้ามคำถาม เริ่มผลิตทันที):**
  > `/auto-make-short ทำคลิป TikTok ปักตะกร้า เรื่องเครื่องดูดฝุ่นจิ๋วเป่าคีย์บอร์ด ลิงก์สินค้า https://...`
- **สั่งแบบซีรีส์ YouTube Shorts หลายซีนต่อเนื่อง:**
  > `/auto-make-short ทำคลิป YouTube Shorts หลายซีนต่อเนื่อง เรื่องทำไมยางรถยนต์ไร้ลมยังไม่วิ่งเต็มถนน`

### คำสั่ง CLI สำหรับรันเองโดยตรง
```bash
# เปิดตอนใหม่พร้อมระบุประเภทคลิป (และลิงก์สินค้าถ้าเป็น tiktok_affiliate)
python skills/auto-make-short/scripts/new_episode.py EP01 Smart_Plug --workspace ./my-shorts-studio --format tiktok_affiliate --product-url "https://..."

# รวมเสียงธรรมชาติทีละบรรทัดจาก Google Flow (flow_voice_preview)
python skills/auto-make-short/scripts/stitch_flow_voices.py ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug --speed 1.20

# รันตัดฟุตเทจ -> เรนเดอร์ซับ -> ตัดต่อ MP4 -> อัปเดต EPISODE_LOG.md -> ตรวจ QA Contact Sheet
python skills/auto-make-short/scripts/run_episode.py ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug --workspace ./my-shorts-studio --skip-voice

# ตรวจงบเครดิตก่อนสั่งเจน Google Flow (กันเครดิตไหลอัตโนมัติ)
python skills/auto-make-short/scripts/credit_guard.py check ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug --workspace ./my-shorts-studio
python skills/auto-make-short/scripts/credit_guard.py status --workspace ./my-shorts-studio

# เก็บคลิป Flow ที่ใช้ซ้ำได้เข้าคลัง Flow_Library (ใช้ซ้ำตอนหน้า 0 เครดิต)
python skills/auto-make-short/scripts/credit_guard.py archive-clip ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug/01_raw_footage/shot_01.mp4 desk_stress --workspace ./my-shorts-studio --tags "hook,desk"

# ดูหรืออัปเดตประวัติการผลิตแยกตามประเภทคลิป (EPISODE_LOG.md)
python skills/auto-make-short/scripts/log_episode.py --workspace ./my-shorts-studio --list
python skills/auto-make-short/scripts/log_episode.py ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug --workspace ./my-shorts-studio --status Ready_To_Publish --note "Hook ปัญหาค่าไฟ + เดโมจริง ผ่าน QA"
```

---

## Repository Structure

```text
Flow-OneshotVDO/
├── plugin.json                              # Antigravity Plugin manifest
├── assets/logo.svg                          # Square high-contrast plugin logo
├── rules/AGENTS.md                          # Always-on production quality rules
├── skills/auto-make-short/
│   ├── SKILL.md                             # Main 8-stage Auto Factory + Interactive Intake & QA Loop
│   ├── references/                          # Clip formats, production rules, Fair Use/AI policy, QA checklist, schema
│   └── scripts/                             # Cross-platform Python + FFmpeg + Chrome RGBA + EPISODE_LOG pipeline
├── templates/                               # Script template, EPISODE_LOG.md, Content Tracker CSV, offline Studio Dashboard
├── examples/sample_manifest.json            # Example manifest.json
└── LICENSE                                  # MIT License
```

---

## Credits & License

- Built for seamless integration with [`ByteLandTechnology/flow-mcp`](https://github.com/ByteLandTechnology/flow-mcp) and compatible with [`calesthio/generative-media-skills`](https://github.com/calesthio/generative-media-skills).
- Released under the **MIT License** — see [LICENSE](./LICENSE).
