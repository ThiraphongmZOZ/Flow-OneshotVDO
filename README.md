# Flow-OneshotVDO (`auto-make-short`)

**End-to-End Automated Vertical Video Studio (YouTube Shorts & TikTok — 9:16, 1080×1920)**  
Agent Skill + Antigravity Plugin + Portable Python/FFmpeg Production Engine

ส่งแค่ **"หัวข้อ"** ให้ AI Agent แล้วปล่อยให้ระบบรันครบวงจรตั้งแต่: **วิจัยข้อมูล → เขียนสคริปต์ H.C.B.R. → เจนเสียงพากย์ธรรมชาติฟรีผ่าน Google Flow (`flow_voice_preview`) → เจนวิดีโอ AI 9:16 ผ่าน `flow-mcp` + ตัดฟุตเทจจริง 3–4 วิ (`yt-dlp`) → เรนเดอร์ซับไทยคมชัดไร้สระลอย (`Chrome RGBA`) → ตัดต่อมิกซ์เสียง FFmpeg → วนลูป QA ตรวจภาพจริง 6 เฟรมสูงสุด 3 รอบ** จนได้ไฟล์ `.mp4` พร้อมโพสต์!

---

## Architecture / ภาพรวมการทำงาน

```mermaid
flowchart LR
    A["1. Topic Input"] --> B["2. Fact-Check & H.C.B.R. Manifest"]
    B --> C["3. Natural Voice (Google Flow Voice / Gemini TTS)"]
    B --> D["4. Real Moving Video (Flow MCP + yt-dlp + Screen Video)"]
    C --> E["5. Chrome Headless RGBA Subtitles (Thai Safe Zone)"]
    D --> F["6. FFmpeg Compose + Ambient/BGM/SFX Mix"]
    E --> F
    F --> G["7. 3-Round QA Loop (ffprobe + 6-Frame Visual Audit)"]
    G -- "Fix & Re-render" --> B
    G -- "PASS" --> H["8. 1080x1920 MP4 + Publishing Pack"]
```

### จุดเด่นหลัก (Key Highlights)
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

เปิด Workspace ที่สร้างไว้ (เช่น `./my-shorts-studio`) ใน Antigravity หรือ AI Agent ของคุณ แล้วส่งแค่หัวข้อ:

- **โหมด A (Hybrid — แกดเจ็ต / ทริค AI + ฟุตเทจเดโมจริง):**
  > `ทำคลิปเรื่อง: ปลั๊กไฟอัจฉริยะวัดค่าไฟ (ใช้ flow-mcp เจนช็อตฮีโร่ + เสียงไทยจาก Google Flow + เดโมจริง)`
- **โหมด B (อนิเมชันสั้นต่อเนื่องจาก Google Flow):**
  > `สร้างอนิเมชันสั้น 35 วินาที (9:16) เรื่องทำไมยางรถยนต์ไร้ลมยังไม่วิ่งเต็มถนน โดยแตก Shot List 4–5 ช็อตให้ดูก่อน`

### คำสั่ง CLI สำหรับรันเองโดยตรง
```bash
# เปิดตอนใหม่
python skills/auto-make-short/scripts/new_episode.py EP01 Smart_Plug --workspace ./my-shorts-studio

# รวมเสียงธรรมชาติทีละบรรทัดจาก Google Flow (flow_voice_preview)
python skills/auto-make-short/scripts/stitch_flow_voices.py ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug --speed 1.20

# รันตัดฟุตเทจ -> เรนเดอร์ซับ -> ตัดต่อ MP4 -> ตรวจ QA Contact Sheet
python skills/auto-make-short/scripts/run_episode.py ./my-shorts-studio/03_EPISODES/EP01_Smart_Plug --workspace ./my-shorts-studio --skip-voice
```

---

## Repository Structure

```text
Flow-OneshotVDO/
├── plugin.json                              # Antigravity Plugin manifest
├── assets/logo.svg                          # Square high-contrast plugin logo
├── rules/AGENTS.md                          # Always-on production quality rules
├── skills/auto-make-short/
│   ├── SKILL.md                             # Main 8-stage Auto Factory & QA Loop runbook
│   ├── references/                          # Production rules, Fair Use/AI policy, QA checklist, manifest schema
│   └── scripts/                             # Cross-platform Python + FFmpeg + Chrome RGBA pipeline
├── templates/                               # Script template, Content Tracker CSV, offline Studio Dashboard
├── examples/sample_manifest.json            # Example manifest.json
└── LICENSE                                  # MIT License
```

---

## Credits & License

- Built for seamless integration with [`ByteLandTechnology/flow-mcp`](https://github.com/ByteLandTechnology/flow-mcp) and compatible with [`calesthio/generative-media-skills`](https://github.com/calesthio/generative-media-skills).
- Released under the **MIT License** — see [LICENSE](./LICENSE).
