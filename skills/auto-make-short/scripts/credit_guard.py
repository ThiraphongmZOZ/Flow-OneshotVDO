"""
Google Flow Credit Budget Guard, Spend Ledger & Reusable Flow Library Manager.
Prevents accidental credit burn (count=2, >10s Omni double-rate, unnecessary regenerations),
tracks daily/monthly spend in 01_BRANDING_AND_PLAN/CREDIT_LEDGER.md, and manages 0-credit
reusable Flow clips in 04_SHARED_ASSETS/Flow_Library/.

Usage:
    python credit_guard.py check ./03_EPISODES/EP01_Topic --workspace . [--profile eco|balanced|series]
    python credit_guard.py record --workspace . --episode-id EP01 --shot 1 --model "Veo 3.1 - Lite" --duration 8 --count 1
    python credit_guard.py status --workspace .
    python credit_guard.py archive-clip ./03_EPISODES/EP01_Topic/01_raw_footage/shot_01.mp4 desk_stress --workspace . --tags "hook,desk"
"""
import argparse
import datetime
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Optional

from _common import load_config, resolve_workspace

DEFAULT_BUDGET_CFG = {
    "enabled": True,
    "plan_tier": "standard",
    "default_profile": "eco",
    "daily_credit_limit": 50,
    "monthly_credit_limit": 1000,
    "enforce_count_one": True,
    "block_omni_over_10s": True,
    "profiles": {
        "zero": {
            "label": "ฟรี 0 เครดิต (Zero-Flow — ฟุตเทจจริง/อัดจอ 100% ไม่ติดป้าย AI)",
            "max_ai_video_shots": 0,
            "max_credits_per_episode": 0,
            "max_retries_per_episode": 0,
            "allowed_models": [],
            "preferred_model": "none",
        },
        "eco": {
            "label": "ประหยัดสุด (Eco — 10-20 cr/คลิป)",
            "max_ai_video_shots": 2,
            "max_credits_per_episode": 25,
            "max_retries_per_episode": 1,
            "allowed_models": ["Veo 3.1 - Lite", "Omni 1.2 Flash"],
            "preferred_model": "Veo 3.1 - Lite",
        },
        "balanced": {
            "label": "สมดุลคุณภาพ-งบ (Balanced — 20-35 cr/คลิป)",
            "max_ai_video_shots": 3,
            "max_credits_per_episode": 45,
            "max_retries_per_episode": 2,
            "allowed_models": ["Veo 3.1 - Lite", "Omni 1.2 Flash"],
            "preferred_model": "Veo 3.1 - Lite",
        },
        "series": {
            "label": "ซีรีส์หลายซีนต่อเนื่อง (Series — 40-75 cr/คลิป)",
            "max_ai_video_shots": 5,
            "max_credits_per_episode": 80,
            "max_retries_per_episode": 2,
            "allowed_models": ["Veo 3.1 - Lite", "Omni 1.2 Flash"],
            "preferred_model": "Omni 1.2 Flash",
        },
    },
    "model_costs": {
        "veo_3_1_lite_flat": {"standard": 10, "ultra": 5},
        "omni_1_2_flash_per_sec_720p": 3,
        "omni_1_2_flash_per_sec_360p": 1,
        "omni_1_2_flash_over_10s_multiplier": 2,
        "fallback_unknown_video_flat": 25,
    },
}


def get_budget_cfg(ws: Path) -> dict:
    try:
        cfg = load_config(ws)
    except Exception:
        cfg = {}
    merged = json.loads(json.dumps(DEFAULT_BUDGET_CFG))
    user_cb = cfg.get("credit_budget") or {}
    for k, v in user_cb.items():
        if isinstance(v, dict) and isinstance(merged.get(k), dict):
            merged[k].update(v)
        else:
            merged[k] = v
    return merged


def parse_duration_seconds(raw, default: int = 8) -> int:
    if raw is None:
        return default
    if isinstance(raw, (int, float)):
        return max(1, int(round(raw)))
    m = re.search(r"(\d+(?:\.\d+)?)", str(raw))
    return max(1, int(round(float(m.group(1))))) if m else default


def estimate_shot_credits(
    model: str,
    duration_sec: int = 8,
    resolution: str = "720p",
    count: int = 1,
    budget_cfg: Optional[dict] = None,
) -> int:
    bcfg = budget_cfg or DEFAULT_BUDGET_CFG
    costs = bcfg.get("model_costs", DEFAULT_BUDGET_CFG["model_costs"])
    tier = (bcfg.get("plan_tier") or "standard").strip().lower()
    m_low = (model or "Veo 3.1 - Lite").strip().lower()
    res_low = (resolution or "720p").strip().lower()
    cnt = max(1, int(count or 1))

    if "voice" in m_low or "tts" in m_low:
        return 0

    if "lite" in m_low:
        flat_map = costs.get("veo_3_1_lite_flat", {"standard": 10, "ultra": 5})
        per_clip = int(flat_map.get(tier, flat_map.get("standard", 10)))
        return per_clip * cnt

    if "omni" in m_low:
        rate = int(costs.get("omni_1_2_flash_per_sec_360p", 1)) if "360" in res_low else int(costs.get("omni_1_2_flash_per_sec_720p", 3))
        mult = int(costs.get("omni_1_2_flash_over_10s_multiplier", 2))
        dur = max(1, int(duration_sec))
        base_secs = min(dur, 10)
        extra_secs = max(0, dur - 10)
        per_clip = base_secs * rate + extra_secs * rate * mult
        return per_clip * cnt

    if "fast" in m_low:
        return 20 * cnt
    if "quality" in m_low:
        return 100 * cnt

    return int(costs.get("fallback_unknown_video_flat", 25)) * cnt


def ledger_paths(ws: Path) -> tuple[Path, Path]:
    plan_dir = ws / "01_BRANDING_AND_PLAN"
    plan_dir.mkdir(parents=True, exist_ok=True)
    return plan_dir / "CREDIT_LEDGER.json", plan_dir / "CREDIT_LEDGER.md"


def load_ledger(ws: Path) -> dict:
    json_path, _ = ledger_paths(ws)
    if json_path.exists():
        try:
            return json.loads(json_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"entries": []}


def get_episode_credits(ws: Path, episode_id: str) -> Optional[int]:
    ep = (episode_id or "").strip().upper()
    if not ep:
        return None
    ledger = load_ledger(ws)
    matching = [e for e in ledger.get("entries", []) if str(e.get("episode_id", "")).upper() == ep]
    if not matching:
        return None
    return sum(int(e.get("credits", 0)) for e in matching)


def render_ledger_markdown(ws: Path, ledger: dict, bcfg: dict) -> Path:
    _, md_path = ledger_paths(ws)
    entries = ledger.get("entries", [])
    today_str = datetime.date.today().isoformat()
    month_prefix = today_str[:7]

    today_cr = sum(int(e.get("credits", 0)) for e in entries if str(e.get("date", "")) == today_str)
    month_cr = sum(int(e.get("credits", 0)) for e in entries if str(e.get("date", "")).startswith(month_prefix))
    total_cr = sum(int(e.get("credits", 0)) for e in entries)

    daily_lim = int(bcfg.get("daily_credit_limit", 50))
    monthly_lim = int(bcfg.get("monthly_credit_limit", 1000))
    daily_rem = max(0, daily_lim - today_cr)
    month_rem = max(0, monthly_lim - month_cr)

    # Group by episode
    by_ep: dict[str, dict] = {}
    for e in entries:
        ep = str(e.get("episode_id", "UNKNOWN")).upper()
        rec = by_ep.setdefault(ep, {"date": e.get("date", ""), "clips": 0, "retries": 0, "credits": 0, "models": set()})
        rec["date"] = e.get("date", rec["date"])
        rec["clips"] += int(e.get("count", 1))
        rec["retries"] += 1 if e.get("is_retry") else 0
        rec["credits"] += int(e.get("credits", 0))
        rec["models"].add(str(e.get("model", "")))

    avg_ep = (total_cr / len(by_ep)) if by_ep else 0.0
    eco_est_left = month_rem // 20  # ~20 cr/video in Eco mode

    lib_dir = ws / "04_SHARED_ASSETS" / "Flow_Library"
    lib_clips = sorted(p.name for p in lib_dir.glob("*.mp4")) if lib_dir.is_dir() else []

    lines = [
        "# บัญชีควบคุมเครดิต Google Flow (Credit Ledger)",
        "",
        f"> **แผนใช้งาน:** `{bcfg.get('plan_tier', 'standard')}` | **โหมดเริ่มต้น:** `{bcfg.get('default_profile', 'eco')}` | **อัปเดตล่าสุด:** `{today_str}`",
        "",
        "## สรุปยอดเครดิตคงเหลือ",
        "",
        "| ช่วงเวลา | ใช้ไปแล้ว | โควตาตั้งไว้ | คงเหลือ | ประมาณการคลิปที่ทำได้เพิ่ม (โหมด Eco ~20 cr/คลิป) |",
        "| :--- | :---: | :---: | :---: | :---: |",
        f"| **วันนี้ ({today_str})** | `{today_cr} cr` | `{daily_lim} cr` | `{daily_rem} cr` | `~{daily_rem // 20} คลิป` |",
        f"| **เดือนนี้ ({month_prefix})** | `{month_cr} cr` | `{monthly_lim} cr` | `{month_rem} cr` | `~{eco_est_left} คลิป` |",
        f"| **สะสมทั้งหมด ({len(by_ep)} ตอน)** | `{total_cr} cr` | — | เฉลี่ย `{avg_ep:.1f} cr/ตอน` | คลัง Flow_Library 0 เครดิต: `{len(lib_clips)} คลิป` |",
        "",
        "---",
        "",
        "## สรุปการใช้เครดิตรายตอน",
        "",
        "| ตอน | วันที่ | จำนวนคลิป Flow | รีเจน (Retry) | โมเดลที่ใช้ | เครดิตรวม |",
        "| :---: | :---: | :---: | :---: | :--- | :---: |",
    ]

    if not by_ep:
        lines.append("| *(ยังไม่มีประวัติ)* | — | 0 | 0 | — | `0 cr` |")
    else:
        for ep_id, rec in by_ep.items():
            models_str = ", ".join(sorted(m for m in rec["models"] if m))
            lines.append(f"| **{ep_id}** | `{rec['date']}` | {rec['clips']} | {rec['retries']} | {models_str} | **`{rec['credits']} cr`** |")

    lines.extend([
        "",
        "---",
        "",
        "## รายการล่าสุด (Recent Flow Jobs)",
        "",
        "| วันที่ | ตอน | ช็อต | โมเดล | ความยาว/ความละเอียด | Count | เครดิต | โน้ต |",
        "| :---: | :---: | :---: | :--- | :---: | :---: | :---: | :--- |",
    ])
    if not entries:
        lines.append("| — | — | — | — | — | — | `0 cr` | *(ยังไม่มีการเจนผ่าน Flow)* |")
    else:
        for e in entries[-20:][::-1]:
            retry_tag = " [RETRY]" if e.get("is_retry") else ""
            lines.append(
                f"| `{e.get('date', '')}` | {e.get('episode_id', '')} | #{e.get('shot', '-')} | "
                f"{e.get('model', '')}{retry_tag} | {e.get('duration_sec', 8)}s / {e.get('resolution', '720p')} | "
                f"{e.get('count', 1)} | `{e.get('credits', 0)} cr` | {e.get('note', '')} |"
            )

    md_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return md_path


def ensure_credit_ledger(ws: Path) -> Path:
    bcfg = get_budget_cfg(ws)
    ledger = load_ledger(ws)
    json_path, md_path = ledger_paths(ws)
    if not json_path.exists():
        json_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2), encoding="utf-8")
    if not md_path.exists():
        render_ledger_markdown(ws, ledger, bcfg)
    return md_path


def cmd_check(args) -> int:
    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    bcfg = get_budget_cfg(ws)
    manifest_path = ep_dir / "manifest.json"
    if not manifest_path.exists():
        print(f"[ERROR] manifest.json not found in {ep_dir}")
        return 1

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    ep_id = manifest.get("episode_id") or ep_dir.name.split("_")[0]
    clip_format = (manifest.get("clip_format") or "").strip().lower()
    profile_name = args.profile or manifest.get("credit_profile") or ("series" if clip_format == "yt_shorts_series" else bcfg.get("default_profile", "eco"))
    profiles = bcfg.get("profiles", DEFAULT_BUDGET_CFG["profiles"])
    profile = profiles.get(profile_name, profiles["eco"])

    footage_dir = ep_dir / "01_raw_footage"
    shots = manifest.get("shots") or []

    violations = []
    suggestions = []
    ai_shots = []
    pending_credits = 0
    total_ep_credits = 0
    zero_credit_shots = 0

    preferred_model = profile.get("preferred_model", "Veo 3.1 - Lite")

    for s in shots:
        idx = int(s.get("index", 0))
        vtype = (s.get("visual_type") or "").strip().lower()
        if vtype != "ai_video":
            zero_credit_shots += 1
            continue

        model = s.get("flow_model") or preferred_model
        default_dur = 5 if "omni" in model.lower() else 8
        dur_sec = parse_duration_seconds(s.get("flow_duration"), default=default_dur)
        res = (s.get("flow_resolution") or "720p").strip().lower()
        cnt = int(s.get("flow_count", 1) or 1)
        cr = estimate_shot_credits(model, dur_sec, res, cnt, bcfg)

        existing_mp4 = footage_dir / f"shot_{idx:02d}.mp4"
        already_done = existing_mp4.exists() and existing_mp4.stat().st_size > 2048

        ai_shots.append({
            "index": idx, "model": model, "duration_sec": dur_sec,
            "resolution": res, "count": cnt, "credits": cr, "already_done": already_done,
        })
        total_ep_credits += cr
        if not already_done:
            pending_credits += cr

        # Rule checks
        if bcfg.get("enforce_count_one", True) and cnt > 1:
            violations.append(f"Shot {idx:02d}: flow_count={cnt} (ต้องตั้งเป็น 1 เพื่อไม่ให้เสียเครดิตเบิ้ล {cnt} เท่า!)")
        if bcfg.get("block_omni_over_10s", True) and "omni" in model.lower() and dur_sec > 10:
            violations.append(f"Shot {idx:02d}: Omni 1.2 Flash ยาว {dur_sec}s (>10s คิดเรต 2 เท่า = 6 cr/วิ! ลดเหลือ <=8s)")
        allowed = profile.get("allowed_models") or []
        if profile_name == "zero":
            violations.append(
                f"Shot {idx:02d}: โหมด 'zero' (0 เครดิต) ห้ามใช้ ai_video — เปลี่ยนเป็น yt_clip / screen_video / stock_video / library_clip (0 cr)"
            )
        elif allowed and not any(a.lower() in model.lower() for a in allowed):
            violations.append(f"Shot {idx:02d}: โมเดล '{model}' ไม่อยู่ในโควตาประหยัดของโหมด '{profile_name}' ({allowed})")

        # Smart optimization tips
        if "omni" in model.lower() and profile_name == "eco":
            lite_cr = estimate_shot_credits("Veo 3.1 - Lite", 8, "720p", 1, bcfg)
            if cr > lite_cr:
                suggestions.append(f"Shot {idx:02d}: เปลี่ยนจาก {model} ({dur_sec}s = {cr} cr) -> 'Veo 3.1 - Lite' (8s = {lite_cr} cr) ประหยัดทันที {cr - lite_cr} cr")
        if "lite" in model.lower() and dur_sec < 8:
            suggestions.append(f"Shot {idx:02d}: Veo 3.1 - Lite คิดราคาเหมาเท่ากันที่ 8s ({cr} cr) — แนะนำตั้ง flow_duration='8s' เพื่อตัดแบ่งเป็น 2 ช็อตด้วย flow_slice (0 cr)")

    max_clips = int(profile.get("max_ai_video_shots", 2))
    max_cr = int(profile.get("max_credits_per_episode", 25))
    if len(ai_shots) > max_clips:
        violations.append(
            f"จำนวนช็อต ai_video ({len(ai_shots)} ช็อต) เกินโควตาโหมด '{profile_name}' (สูงสุด {max_clips} ช็อต) — "
            f"เปลี่ยนช็อตเสริมเป็น flow_slice / library_clip / yt_clip / screen_video (0 cr)"
        )
    if total_ep_credits > max_cr:
        violations.append(
            f"เครดิตรวมของตอน (~{total_ep_credits} cr) เกินเพดานโหมด '{profile_name}' (สูงสุด {max_cr} cr)"
        )

    # Monthly budget check
    ledger = load_ledger(ws)
    today_str = datetime.date.today().isoformat()
    month_prefix = today_str[:7]
    month_spent = sum(int(e.get("credits", 0)) for e in ledger.get("entries", []) if str(e.get("date", "")).startswith(month_prefix))
    monthly_lim = int(bcfg.get("monthly_credit_limit", 1000))
    if month_spent + pending_credits > monthly_lim:
        violations.append(
            f"ยอดรวมเดือนนี้ ({month_spent} + {pending_credits} = {month_spent + pending_credits} cr) เกินเพดานรายเดือน ({monthly_lim} cr)"
        )

    print("=" * 68)
    print(f"GOOGLE FLOW CREDIT GUARD — {ep_id} | Profile: {profile_name} ({profile.get('label', '')})")
    print("=" * 68)
    print(f"  Shots total       : {len(shots)} ({len(ai_shots)} Flow ai_video | {zero_credit_shots} zero-credit real/slice/library)")
    print(f"  Episode Flow cost : ~{total_ep_credits} credits (pending new: ~{pending_credits} cr | cap: {max_cr} cr)")
    print(f"  Monthly spend     : {month_spent} / {monthly_lim} cr (after episode: {month_spent + pending_credits} cr)")
    print("  Voiceover (Flow)  : 0 credits (flow_voice_preview)")
    if ai_shots:
        print("\n  Planned Flow Shots:")
        for a in ai_shots:
            done_lbl = " [EXISTS - 0 cr pending]" if a["already_done"] else ""
            print(f"    - Shot {a['index']:02d}: {a['model']} | {a['duration_sec']}s {a['resolution']} | count={a['count']} -> {a['credits']} cr{done_lbl}")

    if suggestions:
        print("\n  [TIPS] วิธีประหยัดเครดิตเพิ่มโดยคุณภาพยังคมชัด:")
        for tip in suggestions:
            print(f"    * {tip}")

    if violations:
        print("\n  [BLOCKED — BUDGET_EXCEEDED]")
        for v in violations:
            print(f"    ! {v}")
        if args.allow_over_budget:
            print("\n  [OVERRIDE] --allow-over-budget enabled by user approval. Proceeding.")
            return 0
        return 2

    if profile_name == "zero" and total_ep_credits == 0:
        print("\n  [PASS] โหมด 0 เครดิต (Zero-Flow) — ฟุตเทจจริง 100% ไม่เสียเครดิต Google Flow และไม่ติดป้าย AI!")
    else:
        print("\n  [PASS] อยู่ในงบเครดิตที่กำหนด พร้อมสั่งเจนผ่าน flow-mcp ได้เลย!")
    return 0


def cmd_record(args) -> int:
    ws = resolve_workspace(args.workspace)
    bcfg = get_budget_cfg(ws)
    ledger = load_ledger(ws)
    dur_sec = parse_duration_seconds(args.duration, default=8)
    credits = args.credits if args.credits is not None else estimate_shot_credits(
        model=args.model, duration_sec=dur_sec, resolution=args.resolution, count=args.count, budget_cfg=bcfg
    )
    entry = {
        "date": args.date or datetime.date.today().isoformat(),
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "episode_id": args.episode_id.strip().upper(),
        "shot": args.shot,
        "model": args.model,
        "duration_sec": dur_sec,
        "resolution": args.resolution,
        "count": int(args.count),
        "credits": int(credits),
        "is_retry": bool(args.retry),
        "note": args.note or "",
    }
    ledger.setdefault("entries", []).append(entry)
    json_path, _ = ledger_paths(ws)
    json_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path = render_ledger_markdown(ws, ledger, bcfg)

    print(f"Recorded Flow credit spend: {entry['episode_id']} Shot #{entry['shot']} ({entry['model']} {dur_sec}s x{entry['count']}) = {credits} cr")
    print(f"Updated ledger: {md_path}")
    return 0


def cmd_status(args) -> int:
    ws = resolve_workspace(args.workspace)
    md_path = ensure_credit_ledger(ws)
    bcfg = get_budget_cfg(ws)
    ledger = load_ledger(ws)
    render_ledger_markdown(ws, ledger, bcfg)
    print(md_path.read_text(encoding="utf-8"))
    return 0


def cmd_archive_clip(args) -> int:
    ws = resolve_workspace(args.workspace)
    src = args.source_mp4.resolve()
    if not src.exists():
        print(f"[ERROR] Source clip not found: {src}")
        return 1

    lib_dir = ws / "04_SHARED_ASSETS" / "Flow_Library"
    lib_dir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-zA-Z0-9_\-]+", "_", args.library_name.strip()).strip("_") or "reusable_clip"
    if not slug.lower().endswith(".mp4"):
        slug += ".mp4"
    dst = lib_dir / slug
    shutil.copy2(src, dst)

    idx_path = lib_dir / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {"clips": {}}
    tags = [t.strip() for t in (args.tags or "").split(",") if t.strip()]
    idx.setdefault("clips", {})[slug] = {
        "file": slug,
        "tags": tags,
        "note": args.note or "",
        "added": datetime.date.today().isoformat(),
    }
    idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=2), encoding="utf-8")

    # Refresh ledger count
    ensure_credit_ledger(ws)
    render_ledger_markdown(ws, load_ledger(ws), get_budget_cfg(ws))
    print(f"Archived reusable 0-credit Flow clip -> {dst}")
    print(f'Use in future manifest.json: {{"visual_type": "library_clip", "library_file": "{slug}", "clip_start_sec": 0.0}}')
    return 0


def main():
    parser = argparse.ArgumentParser(description="Google Flow Credit Budget Guard & Ledger")
    sub = parser.add_subparsers(dest="command", required=True)

    p_chk = sub.add_parser("check", help="Validate manifest.json against Google Flow credit budget before generating")
    p_chk.add_argument("episode_dir", type=Path, help="Episode directory containing manifest.json")
    p_chk.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_chk.add_argument("--profile", default=None, choices=["zero", "eco", "balanced", "series"], help="Override credit profile")
    p_chk.add_argument("--allow-over-budget", action="store_true", help="Allow over-budget run after user approval")
    p_chk.set_defaults(func=cmd_check)

    p_rec = sub.add_parser("record", help="Record an actual Flow generation job in CREDIT_LEDGER")
    p_rec.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_rec.add_argument("--episode-id", required=True, help="Episode ID (e.g., EP01)")
    p_rec.add_argument("--shot", type=int, default=1, help="Shot index")
    p_rec.add_argument("--model", default="Veo 3.1 - Lite", help="Flow model name")
    p_rec.add_argument("--duration", default="8s", help="Clip duration (e.g., 8s or 5s)")
    p_rec.add_argument("--resolution", default="720p", help="Resolution (720p or 360p)")
    p_rec.add_argument("--count", type=int, default=1, help="Number of outputs generated")
    p_rec.add_argument("--credits", type=int, default=None, help="Exact credits override if known from Flow UI")
    p_rec.add_argument("--retry", action="store_true", help="Mark as a QA retry generation")
    p_rec.add_argument("--date", default=None, help="Date override YYYY-MM-DD")
    p_rec.add_argument("--note", default="", help="Short note")
    p_rec.set_defaults(func=cmd_record)

    p_st = sub.add_parser("status", help="Show current credit ledger and remaining allowance")
    p_st.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_st.set_defaults(func=cmd_status)

    p_arc = sub.add_parser("archive-clip", help="Save a reusable Flow MP4 into 04_SHARED_ASSETS/Flow_Library (0 credits reuse)")
    p_arc.add_argument("source_mp4", type=Path, help="Path to Flow MP4 clip")
    p_arc.add_argument("library_name", help="Short filename slug (e.g., desk_stress)")
    p_arc.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_arc.add_argument("--tags", default="", help="Comma-separated tags (e.g., hook,desk,tech)")
    p_arc.add_argument("--note", default="", help="Description of clip")
    p_arc.set_defaults(func=cmd_archive_clip)

    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
