"""
Interactive Config Setup Wizard & Pre-Flight System Doctor for auto-make-short.
Makes setting up Google Flow credit caps, natural voiceover preferences, channel branding,
and optional API keys fast and beginner-friendly — and verifies the machine is 100% ready.

Usage:
    # 1. Guided interactive setup (press Enter to accept recommended defaults)
    python setup_config.py --workspace ./my-shorts-studio

    # 2. Check all dependencies & workspace readiness before running One-Shot
    python setup_config.py --workspace ./my-shorts-studio --doctor

    # 3. View current active config summary (API keys masked)
    python setup_config.py --workspace ./my-shorts-studio --show

    # 4. Non-interactive quick setup with flags
    python setup_config.py --workspace ./my-shorts-studio --quick --plan standard --profile eco --monthly-limit 1000
"""
import argparse
import importlib
import json
import os
import shutil
import sys
from pathlib import Path

from _common import SCRIPTS_DIR, deep_merge, find_chrome, load_config, resolve_workspace
from credit_guard import ensure_credit_ledger, get_budget_cfg, load_ledger, render_ledger_markdown

VOICE_PRESETS = [
    ("1", "voices/achird", "ชาย — เป็นกันเอง ทันสมัย เล่าเรื่องลื่น (แนะนำ)"),
    ("2", "voices/fenrir", "ชาย — วัยรุ่น กระฉับกระเฉง สนุกสนาน"),
    ("3", "voices/charon", "ชาย — ทุ้ม สุขุม น่าเชื่อถือ เหมาะกับสารคดี/นวัตกรรม"),
    ("4", "voices/aoede", "หญิง — สดใส ชัดเจน เป็นธรรมชาติ"),
    ("5", "voices/autonoe", "หญิง — นุ่มนวล ฟังสบาย"),
]

PROFILE_CHOICES = [
    ("1", "zero", "ฟรี 0 เครดิต (Zero-Flow): 0 cr/คลิป (หาฟุตเทจจริง 4K/HD + อัดหน้าจอ 100% ไม่ติดป้าย AI) [ประหยัดสุด!]"),
    ("2", "eco", "ประหยัดสุด (Eco): 10–20 cr/คลิป (สูงสุด 2 คลิป Flow + ตัด 2 ช็อต/คลิป) [แนะนำสายไฮบริด]"),
    ("3", "balanced", "สมดุลคุณภาพ-งบ (Balanced): 20–35 cr/คลิป (สูงสุด 3 คลิป Flow)"),
    ("4", "series", "ซีรีส์หลายซีนต่อเนื่อง (Series): 40–75 cr/คลิป (สูงสุด 5 คลิป Flow ล็อกตัวละคร)"),
]


def mask_secret(val: str) -> str:
    if not val:
        return "(ไม่ได้ตั้ง — ใช้โหมดฟรีไม่ต้องมี Key)"
    if len(val) <= 8:
        return "****"
    return val[:4] + "..." + val[-4:]


def ask(prompt: str, default: str = "") -> str:
    suffix = f" [{default}]" if default != "" else ""
    try:
        ans = input(f"{prompt}{suffix}: ").strip()
    except EOFError:
        return default
    return ans if ans != "" else default


def ask_int(prompt: str, default: int, min_val: int = 0) -> int:
    while True:
        raw = ask(prompt, str(default))
        try:
            v = int(raw)
            if v >= min_val:
                return v
        except ValueError:
            pass
        print(f"  กรุณากรอกตัวเลข >= {min_val}")


def ask_float(prompt: str, default: float, min_val: float = 0.7, max_val: float = 1.6) -> float:
    while True:
        raw = ask(prompt, f"{default:.2f}")
        try:
            v = float(raw)
            if min_val <= v <= max_val:
                return v
        except ValueError:
            pass
        print(f"  กรุณากรอกตัวเลขระหว่าง {min_val} ถึง {max_val}")


def print_config_summary(ws: Path, cfg: dict) -> None:
    v = cfg.get("voice", {})
    fm = cfg.get("flow_mcp", {})
    cb = cfg.get("credit_budget", {})
    vs = cfg.get("visual_sources", {})
    br = cfg.get("branding", {})
    prof_name = cb.get("default_profile", "eco")
    prof = (cb.get("profiles") or {}).get(prof_name, {})

    print("=" * 68)
    print(f"ACTIVE CONFIG SUMMARY — {ws / 'config.json'}")
    print("=" * 68)
    print(f"  1. ชื่อช่อง / ลายน้ำ (Handle)     : {br.get('channel_watermark') or '(ไม่ใส่ลายน้ำ)'}")
    print(f"  2. แพ็กเกจ Google Flow (Tier)     : {cb.get('plan_tier', 'standard')} (Veo 3.1 Lite = {10 if cb.get('plan_tier', 'standard') == 'standard' else 5} cr/คลิป 8s)")
    print(f"  3. โหมดคุมเครดิตหลัก (Profile)    : {prof_name} — {prof.get('label', '')}")
    print(f"  4. โควตาเครดิต รายวัน / รายเดือน   : {cb.get('daily_credit_limit', 50)} cr/วัน | {cb.get('monthly_credit_limit', 1000)} cr/เดือน")
    print(f"  5. โมเดล Flow เริ่มต้น            : {fm.get('default_model', 'Veo 3.1 - Lite')} (count={fm.get('default_count', 1)}, {fm.get('default_resolution', '720p')})")
    print(f"  6. เสียงพากย์ Flow (0 เครดิต)     : {v.get('flow_voice', 'voices/achird')} | ความเร็ว {v.get('flow_stitch_speed', 1.20)}x")
    print(f"  7. Gemini TTS API Key (เสริม)     : {mask_secret(v.get('gemini_api_key', ''))}")
    print(f"  8. Pexels / Pixabay Key (เสริม)   : {mask_secret(vs.get('pexels_api_key', ''))} / {mask_secret(vs.get('pixabay_api_key', ''))}")
    yt = cfg.get("youtube_upload", {})
    yt_state = "เปิดใช้งาน" if yt.get("enabled") else "ปิดอยู่ (สั่งอัปเองหรือเปิดใน config ได้)"
    ch_map = yt.get("channels") or {}
    def_ch = yt.get("default_channel", "main")
    print(f"  9. YouTube Shorts Auto-Upload     : {yt_state} | mode={yt.get('mode', 'api')} (fallback={yt.get('fallback_to_browser', True)}) | privacy={yt.get('default_privacy', 'public')}")
    if ch_map:
        ch_list = ", ".join(f"{'*' if k == def_ch else ''}{k}({v.get('handle') or v.get('display_name') or k})" for k, v in ch_map.items())
        print(f" 10. ช่อง YouTube ที่ตั้งไว้ ({len(ch_map)} ช่อง) : {ch_list}")
    print("=" * 68)


def run_doctor(ws: Path) -> int:
    print("=" * 68)
    print(f"AUTO MAKE SHORT — SYSTEM DOCTOR ({ws})")
    print("=" * 68)
    required_failures = 0
    warnings = 0

    def ok(label: str, detail: str):
        print(f"  [OK]      {label:<28} {detail}")

    def warn(label: str, detail: str):
        nonlocal warnings
        warnings += 1
        print(f"  [WARN]    {label:<28} {detail}")

    def fail(label: str, detail: str):
        nonlocal required_failures
        required_failures += 1
        print(f"  [MISSING] {label:<28} {detail}")

    # 1. Core runtime binaries
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    if sys.version_info >= (3, 10):
        ok("Python >= 3.10", py_ver)
    else:
        fail("Python >= 3.10", f"พบ {py_ver} — กรุณาอัปเดตเป็น Python 3.10+")

    for tool, fix in [
        ("ffmpeg", "ติดตั้ง FFmpeg แล้วเพิ่มเข้า PATH (Windows: winget install Gyan.FFmpeg)"),
        ("ffprobe", "มากับแพ็กเกจ FFmpeg — ตรวจสอบ PATH"),
        ("node", "ติดตั้ง Node.js 18+ (https://nodejs.org) สำหรับ yt-dlp & flow-mcp"),
        ("yt-dlp", "รัน: pip install yt-dlp"),
    ]:
        path = shutil.which(tool)
        if path:
            ok(tool, path)
        else:
            fail(tool, fix)

    # 2. Chrome / Edge
    cfg = load_config(ws)
    try:
        chrome = find_chrome(cfg)
        ok("Chrome / Edge (Subtitles)", chrome)
    except Exception as exc:
        fail("Chrome / Edge (Subtitles)", str(exc))

    # 3. Python packages
    for mod, pkg in [
        ("PIL", "Pillow"),
        ("requests", "requests"),
        ("numpy", "numpy"),
        ("scipy", "scipy"),
        ("edge_tts", "edge-tts"),
    ]:
        try:
            importlib.import_module(mod)
            ok(f"Python pkg: {pkg}", "installed")
        except ImportError:
            fail(f"Python pkg: {pkg}", f'รัน: pip install -r "{SCRIPTS_DIR / "requirements.txt"}"')

    # 4. Google Flow MCP check (advisory — needed for AI video & Flow Voice)
    home_flow = Path.home() / ".flow-mcp"
    cookies_file = home_flow / "cookies.json"
    flow_bin = shutil.which("flow-mcp")
    if not flow_bin:
        for cand in sorted(home_flow.glob("bin-*/node_modules/@flow-mcp/*/bin/flow-mcp*"), reverse=True):
            flow_bin = str(cand)
            break
    if flow_bin and cookies_file.exists():
        ok("flow-mcp + cookies", f"{flow_bin} (signed-in cookies found)")
    elif flow_bin:
        warn("flow-mcp login", f"พบ {flow_bin} แต่ยังไม่พบ cookies.json — รัน flow-mcp login หรือเรียก flow_login 1 ครั้ง")
    else:
        warn("flow-mcp (Optional/Rec.)", "ยังไม่พบใน PATH — ติดตั้งด้วย: npm install -g @flow-mcp/cli@latest && flow-mcp login")

    # 4b. YouTube Auto-Upload readiness (advisory)
    yt_cfg = cfg.get("youtube_upload", {})
    yt_enabled = bool(yt_cfg.get("enabled", False))
    try:
        importlib.import_module("googleapiclient")
        importlib.import_module("google_auth_oauthlib")
        has_yt_libs = True
    except ImportError:
        has_yt_libs = False
    try:
        importlib.import_module("playwright")
        has_pw = True
    except ImportError:
        has_pw = False
    secret_p = ws / yt_cfg.get("client_secret_file", "youtube_client_secret.json")
    ch_map = yt_cfg.get("channels") or {"main": {}}
    saved_sessions = [
        k for k, v in ch_map.items()
        if (ws / ((v or {}).get("session_dir") or f"youtube_sessions/{k}") / "session_meta.json").exists()
    ]
    authed_channels = [
        k for k, v in ch_map.items()
        if (ws / ((v or {}).get("token_file") or f"youtube_tokens/{k}.json")).exists()
    ]
    if has_pw and saved_sessions:
        ok("YouTube Browser Session", f"playwright installed + saved sessions: {', '.join(saved_sessions)}")
    elif has_yt_libs and authed_channels:
        ok("YouTube Data API v3", f"libs installed + API channels ready: {', '.join(authed_channels)}")
    elif has_pw:
        ok("YouTube Auto-Upload", f'playwright พร้อมใช้ — ล็อกอินจำ Session ด้วย: python "{SCRIPTS_DIR / "upload_youtube.py"}" login --workspace "{ws}" --channel main')
    else:
        warn("YouTube Auto-Upload", "ติดตั้ง playwright (`pip install playwright`) เพื่อใช้โหมดล็อกอินจำ Session Chrome")

    # 5. Workspace readiness
    print("-" * 68)
    print(f"  Workspace checks: {ws}")
    ws_checks = [
        (ws / "config.json", "config.json", f'รัน: python "{SCRIPTS_DIR / "init_studio.py"}" --workspace "{ws}"'),
        (ws / "01_BRANDING_AND_PLAN" / "EPISODE_LOG.md", "EPISODE_LOG.md", "สร้างอัตโนมัติเมื่อรัน init_studio.py"),
        (ws / "01_BRANDING_AND_PLAN" / "CREDIT_LEDGER.md", "CREDIT_LEDGER.md", "สร้างอัตโนมัติเมื่อรัน init_studio.py"),
        (ws / "04_SHARED_ASSETS" / "SFX" / "whoosh.wav", "Starter SFX Pack", "สร้างอัตโนมัติเมื่อรัน init_studio.py"),
        (ws / "04_SHARED_ASSETS" / "BGM" / "tech_pulse_default.wav", "Starter BGM", "สร้างอัตโนมัติเมื่อรัน init_studio.py"),
        (ws / "04_SHARED_ASSETS" / "Overlays" / "safe_zone_9x16_guide.png", "Safe Zone 9:16 Guide", "สร้างอัตโนมัติเมื่อรัน init_studio.py"),
        (ws / "04_SHARED_ASSETS" / "Brand_Kit" / "fonts" / "Kanit-ExtraBold.ttf", "Font Kanit-ExtraBold", "ดาวน์โหลดอัตโนมัติเมื่อรัน init_studio.py"),
    ]
    for path, label, hint in ws_checks:
        if path.exists():
            ok(label, str(path.relative_to(ws)))
        else:
            warn(label, hint)

    print("=" * 68)
    if required_failures == 0:
        print(f"DOCTOR RESULT: READY! (0 required issues, {warnings} warnings)")
        return 0
    print(f"DOCTOR RESULT: NOT READY ({required_failures} required items missing, {warnings} warnings)")
    return 1


def save_config(ws: Path, cfg: dict) -> Path:
    ws.mkdir(parents=True, exist_ok=True)
    cfg_path = ws / "config.json"
    cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Sync ledger display with updated budget caps
    if (ws / "01_BRANDING_AND_PLAN").exists():
        ensure_credit_ledger(ws)
        render_ledger_markdown(ws, load_ledger(ws), get_budget_cfg(ws))
    return cfg_path


def run_interactive_wizard(ws: Path) -> int:
    cfg = load_config(ws)
    print("=" * 68)
    print("AUTO MAKE SHORT — ตั้งค่า Config แบบง่าย (กด Enter เพื่อใช้ค่าแนะนำ)")
    print(f"Workspace: {ws}")
    print("=" * 68)

    # 1. Channel watermark
    cur_handle = cfg.get("branding", {}).get("channel_watermark", "")
    print("\n[1/7] ชื่อช่อง / ลายน้ำมุมจอ (ไม่บังคับ — เว้นว่างได้)")
    handle = ask("  ชื่อช่อง เช่น @MyTechShorts (พิมพ์ none เพื่อลบ)", cur_handle)
    cfg.setdefault("branding", {})["channel_watermark"] = "" if handle.lower() == "none" else handle

    # 2. Google Flow Plan Tier
    cur_tier = cfg.get("credit_budget", {}).get("plan_tier", "standard")
    print("\n[2/7] แพ็กเกจ Google Flow ที่คุณใช้งานอยู่:")
    print("  1) standard — Free / Plus / Pro (Veo 3.1 Lite = 10 เครดิต/คลิป 8s) [ค่าเริ่มต้น]")
    print("  2) ultra    — Google AI Ultra   (Veo 3.1 Lite = 5 เครดิต/คลิป 8s)")
    tier_pick = ask("  เลือก (1 หรือ 2)", "2" if cur_tier == "ultra" else "1")
    cfg.setdefault("credit_budget", {})["plan_tier"] = "ultra" if tier_pick in ("2", "ultra") else "standard"

    # 3. Credit Budget Profile
    cur_prof = cfg.get("credit_budget", {}).get("default_profile", "eco")
    print("\n[3/7] โหมดคุมเครดิตหลัก (ป้องกันเครดิตไหลอัตโนมัติ):")
    for num, key, desc in PROFILE_CHOICES:
        print(f"  {num}) {desc}")
    default_pnum = next((n for n, k, _ in PROFILE_CHOICES if k == cur_prof), "2")
    prof_pick = ask("  เลือก (1-4)", default_pnum)
    chosen_prof = next((k for n, k, _ in PROFILE_CHOICES if prof_pick in (n, k)), "eco")
    cfg["credit_budget"]["default_profile"] = chosen_prof

    # 4. Daily & Monthly limits
    print("\n[4/7] เพดานเครดิต Google Flow (ระบบจะแจ้งเตือน/บล็อกก่อนเกินงบ):")
    cur_daily = int(cfg["credit_budget"].get("daily_credit_limit", 50))
    cur_monthly = int(cfg["credit_budget"].get("monthly_credit_limit", 1000))
    cfg["credit_budget"]["daily_credit_limit"] = ask_int("  โควตารายวัน (เครดิต/วัน — บัญชีฟรีได้ 50/วัน)", cur_daily, min_val=10)
    cfg["credit_budget"]["monthly_credit_limit"] = ask_int("  เพดานรายเดือน (เครดิต/เดือน)", cur_monthly, min_val=50)

    # 5. Voiceover preset
    cur_voice = cfg.get("voice", {}).get("flow_voice", "voices/achird")
    cur_speed = float(cfg.get("voice", {}).get("flow_stitch_speed", 1.20))
    print("\n[5/7] เสียงพากย์ไทยธรรมชาติจาก Google Flow (ฟรี 0 เครดิตวิดีโอ!):")
    for num, vid, desc in VOICE_PRESETS:
        print(f"  {num}) {vid:<16} — {desc}")
    default_vnum = next((n for n, v, _ in VOICE_PRESETS if v == cur_voice), "1")
    v_pick = ask("  เลือกเสียงหลัก (1-5)", default_vnum)
    chosen_voice = next((v for n, v, _ in VOICE_PRESETS if v_pick in (n, v)), "voices/achird")
    cfg.setdefault("voice", {})["flow_voice"] = chosen_voice
    cfg["voice"]["flow_stitch_speed"] = ask_float("  ความเร็วเสียงพากย์สาย Shorts (แนะนำ 1.15 - 1.25)", cur_speed, 0.8, 1.5)

    # 6. Optional API keys
    print("\n[6/7] API Keys เสริม (ไม่จำเป็นต้องใส่ — กด Enter ข้ามได้หมด ระบบใช้โหมดฟรีได้ 100%):")
    g_key = ask("  Gemini API Key (สำหรับเสียงพากย์ไทยธรรมชาติ Gemini 2.5 Flash TTS ฟรี)", "")
    if g_key:
        cfg["voice"]["gemini_api_key"] = g_key
    p_key = ask("  Pexels API Key (สำหรับโหลด Stock Video 4K ฟรี)", "")
    if p_key:
        cfg.setdefault("visual_sources", {})["pexels_api_key"] = p_key
    px_key = ask("  Pixabay API Key (สำหรับโหลด Stock Video ฟรี)", "")
    if px_key:
        cfg.setdefault("visual_sources", {})["pixabay_api_key"] = px_key

    # 7. YouTube Shorts Auto-Upload
    yt = cfg.setdefault("youtube_upload", {})
    print("\n[7/7] อัปโหลด YouTube Shorts อัตโนมัติหลังผ่าน QA (API v3 เป็นหลัก + Browser Studio สำรอง):")
    yt_en = ask("  เปิดอัปโหลด YouTube Shorts อัตโนมัติไหม? (y/n)", "y" if yt.get("enabled") else "n")
    yt["enabled"] = yt_en.lower() in ("y", "yes", "1", "true", "on")
    if yt["enabled"]:
        m_pick = ask("  โหมดหลัก: 1) browser_session (เปิด Chrome ล็อกอินจำ Session ง่ายสุด แนะนำ!)  2) api (YouTube Data API v3)", "2" if yt.get("mode") == "api" else "1")
        yt["mode"] = "api" if m_pick in ("2", "api") else "browser_session"
        yt["fallback_to_browser"] = True
        pr_pick = ask("  สถานะคลิปเริ่มต้น: 1) public (ลงทันทีหลังผ่าน QA)  2) unlisted  3) private", "1" if yt.get("default_privacy", "public") == "public" else ("2" if yt.get("default_privacy") == "unlisted" else "3"))
        yt["default_privacy"] = {"1": "public", "2": "unlisted", "3": "private"}.get(pr_pick, pr_pick if pr_pick in ("public", "unlisted", "private") else "public")
        add_more = ask("  ต้องการเพิ่ม/ตั้งชื่อช่อง YouTube หลายช่องตอนนี้เลยไหม? (y/n)", "n")
        if add_more.lower() in ("y", "yes", "1"):
            ch_map = yt.setdefault("channels", {})
            while True:
                ck = ask("    รหัสช่องสั้นๆ ภาษาอังกฤษ เช่น tech, health, story (กด Enter เพื่อจบ)", "")
                if not ck:
                    break
                ck = ck.strip().lower().replace(" ", "_")
                cname = ask(f"    ชื่อช่องเต็มสำหรับ [{ck}]", ck)
                chandle = ask(f"    Handle เช่น @MyChannel (ไม่บังคับ)", "")
                cniche = ask(f"    แนวคอนเทนต์ของช่อง [{ck}] เช่น ลดน้ำหนัก / แกดเจ็ตAI", "")
                ccat = ask(f"    Category ID (28=Tech, 26=Howto/Health, 27=Education)", "28")
                ch_map[ck] = {
                    "display_name": cname,
                    "handle": chandle,
                    "niche": cniche,
                    "default_privacy": yt.get("default_privacy", "public"),
                    "default_category_id": ccat,
                    "session_dir": f"youtube_sessions/{ck}",
                    "token_file": f"youtube_tokens/{ck}.json",
                    "client_secret_file": yt.get("client_secret_file", "youtube_client_secret.json"),
                    "channel_id": "",
                    "browser_account_hint": cname,
                }
                print(f"    [OK] เพิ่มช่อง [{ck}] ({cname}) เรียบร้อย")
            if ch_map and yt.get("default_channel") not in ch_map:
                yt["default_channel"] = next(iter(ch_map))

    saved = save_config(ws, cfg)
    print(f"\n[OK] บันทึกการตั้งค่าเรียบร้อย -> {saved}\n")
    print_config_summary(ws, cfg)
    return 0


def main():
    parser = argparse.ArgumentParser(description="Interactive Config Setup Wizard & System Doctor for auto-make-short")
    parser.add_argument("--workspace", type=Path, default=None, help="Target workspace folder (auto-detected or cwd)")
    parser.add_argument("--doctor", action="store_true", help="Run full pre-flight system & workspace health check")
    parser.add_argument("--show", action="store_true", help="Display current config.json summary (keys masked)")
    parser.add_argument("--quick", action="store_true", help="Non-interactive mode: apply CLI flags or recommended Eco defaults")
    parser.add_argument("--plan", choices=["standard", "ultra"], default=None, help="Google Flow plan tier")
    parser.add_argument("--profile", choices=["zero", "eco", "balanced", "series"], default=None, help="Default credit budget profile")
    parser.add_argument("--daily-limit", type=int, default=None, help="Daily Flow credit cap")
    parser.add_argument("--monthly-limit", type=int, default=None, help="Monthly Flow credit cap")
    parser.add_argument("--voice", default=None, help="Flow preset voice (e.g. voices/achird, voices/fenrir, voices/aoede)")
    parser.add_argument("--speed", type=float, default=None, help="Flow voiceover stitch speed (e.g. 1.20)")
    parser.add_argument("--handle", default=None, help="Channel handle / watermark (e.g. @MyChannel)")
    parser.add_argument("--gemini-key", default=None, help="Optional Gemini API key")
    parser.add_argument("--pexels-key", default=None, help="Optional Pexels API key")
    parser.add_argument("--pixabay-key", default=None, help="Optional Pixabay API key")
    parser.add_argument("--yt-upload", choices=["on", "off"], default=None, help="Enable or disable YouTube Shorts auto-upload")
    parser.add_argument("--yt-mode", choices=["browser_session", "api", "browser"], default=None, help="YouTube upload primary mode")
    parser.add_argument("--yt-privacy", choices=["public", "unlisted", "private"], default=None, help="Default YouTube upload privacy")
    parser.add_argument("--add-channel", default=None, help="Add or update a YouTube channel key (e.g., tech, health, story)")
    parser.add_argument("--remove-channel", default=None, help="Remove a YouTube channel key from config.json")
    parser.add_argument("--default-channel", default=None, help="Set default YouTube channel key")
    parser.add_argument("--channel-name", default=None, help="Display name for --add-channel")
    parser.add_argument("--channel-handle", default=None, help="@handle for --add-channel")
    parser.add_argument("--channel-niche", default=None, help="Content niche description for --add-channel (used by Intake router)")
    parser.add_argument("--channel-category", default=None, help="YouTube category ID for --add-channel (28=Tech, 26=Howto, 27=Edu)")
    parser.add_argument("--channel-privacy", choices=["public", "unlisted", "private"], default=None, help="Default privacy for --add-channel")
    parser.add_argument("--channel-hint", default=None, help="Browser Studio account switch hint for --add-channel")
    args = parser.parse_args()

    ws = resolve_workspace(args.workspace)

    if args.doctor:
        sys.exit(run_doctor(ws))

    if args.show:
        print_config_summary(ws, load_config(ws))
        sys.exit(0)

    has_flags = any(
        x is not None
        for x in (
            args.plan, args.profile, args.daily_limit, args.monthly_limit,
            args.voice, args.speed, args.handle, args.gemini_key, args.pexels_key, args.pixabay_key,
            args.yt_upload, args.yt_mode, args.yt_privacy,
            args.add_channel, args.remove_channel, args.default_channel,
        )
    )
    if args.quick or has_flags:
        cfg = load_config(ws)
        if args.plan is not None:
            cfg.setdefault("credit_budget", {})["plan_tier"] = args.plan
        if args.profile is not None:
            cfg.setdefault("credit_budget", {})["default_profile"] = args.profile
        if args.daily_limit is not None:
            cfg.setdefault("credit_budget", {})["daily_credit_limit"] = args.daily_limit
        if args.monthly_limit is not None:
            cfg.setdefault("credit_budget", {})["monthly_credit_limit"] = args.monthly_limit
        if args.voice is not None:
            cfg.setdefault("voice", {})["flow_voice"] = args.voice
        if args.speed is not None:
            cfg.setdefault("voice", {})["flow_stitch_speed"] = args.speed
        if args.handle is not None:
            cfg.setdefault("branding", {})["channel_watermark"] = args.handle
        if args.gemini_key is not None:
            cfg.setdefault("voice", {})["gemini_api_key"] = args.gemini_key
        if args.pexels_key is not None:
            cfg.setdefault("visual_sources", {})["pexels_api_key"] = args.pexels_key
        if args.pixabay_key is not None:
            cfg.setdefault("visual_sources", {})["pixabay_api_key"] = args.pixabay_key
        if args.yt_upload is not None:
            cfg.setdefault("youtube_upload", {})["enabled"] = (args.yt_upload == "on")
        if args.yt_mode is not None:
            cfg.setdefault("youtube_upload", {})["mode"] = args.yt_mode
        if args.yt_privacy is not None:
            cfg.setdefault("youtube_upload", {})["default_privacy"] = args.yt_privacy
        if args.add_channel:
            yt = cfg.setdefault("youtube_upload", {})
            ch_map = yt.setdefault("channels", {})
            ck = args.add_channel.strip().lower().replace(" ", "_")
            existing = dict(ch_map.get(ck) or {})
            ch_map[ck] = {
                "display_name": args.channel_name or existing.get("display_name") or ck,
                "handle": args.channel_handle if args.channel_handle is not None else existing.get("handle", ""),
                "niche": args.channel_niche if args.channel_niche is not None else existing.get("niche", ""),
                "default_privacy": args.channel_privacy or existing.get("default_privacy") or yt.get("default_privacy", "public"),
                "default_category_id": str(args.channel_category or existing.get("default_category_id") or yt.get("default_category_id", "28")),
                "session_dir": existing.get("session_dir") or f"youtube_sessions/{ck}",
                "token_file": existing.get("token_file") or f"youtube_tokens/{ck}.json",
                "client_secret_file": existing.get("client_secret_file") or yt.get("client_secret_file", "youtube_client_secret.json"),
                "channel_id": existing.get("channel_id", ""),
                "browser_account_hint": args.channel_hint or args.channel_name or existing.get("browser_account_hint") or ck,
            }
            if not yt.get("default_channel") or yt.get("default_channel") not in ch_map:
                yt["default_channel"] = ck
        if args.remove_channel:
            yt = cfg.setdefault("youtube_upload", {})
            ch_map = yt.get("channels") or {}
            ck = args.remove_channel.strip().lower()
            ch_map.pop(ck, None)
            if yt.get("default_channel") == ck and ch_map:
                yt["default_channel"] = next(iter(ch_map))
        if args.default_channel:
            cfg.setdefault("youtube_upload", {})["default_channel"] = args.default_channel.strip().lower()
        saved = save_config(ws, cfg)
        print(f"[OK] Saved config -> {saved}")
        print_config_summary(ws, cfg)
        sys.exit(0)

    sys.exit(run_interactive_wizard(ws))


if __name__ == "__main__":
    main()
