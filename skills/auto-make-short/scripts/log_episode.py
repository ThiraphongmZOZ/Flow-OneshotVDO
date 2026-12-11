"""
Continuous categorized production log manager for auto-make-short.
Maintains <workspace>/01_BRANDING_AND_PLAN/EPISODE_LOG.md grouped cleanly by clip format:
  1. short_standard   — คลิปสั้นทั่วไป (Standard Short)
  2. yt_shorts_series — คลิป YouTube Shorts หลายซีนต่อเนื่อง (Multi-Scene Series)
  3. tiktok_affiliate — คลิป TikTok ปักตะกร้า (TikTok Affiliate)
  4. custom           — คลิปรูปแบบอื่นๆ / กำหนดเอง (Custom Format)

Usage:
    # Upsert directly from an episode folder (reads manifest.json, timings.json, qa_report.json)
    python log_episode.py ./03_EPISODES/EP01_Smart_Plug --workspace . --status Ready_To_Publish --note "Hook แรง + เดโมจริง"

    # Manual upsert (e.g., when initializing a new episode or backfilling)
    python log_episode.py --workspace . --episode-id EP01 --title "ปลั๊กไฟอัจฉริยะ" --format tiktok_affiliate --product-url "https://..." --note "เริ่มร่างสคริปต์"

    # Print current categorized episode log
    python log_episode.py --workspace . --list
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path
from typing import Optional

from _common import resolve_workspace
from credit_guard import get_episode_credits

FORMAT_SECTIONS = [
    ("short_standard", "1. คลิปสั้นทั่วไป (Standard Short — 30–40 วิ)", "คลิปสั้นทั่วไป"),
    ("yt_shorts_series", "2. คลิป YouTube Shorts หลายซีนต่อเนื่อง (Multi-Scene Continuous Series)", "YT Shorts หลายซีนต่อเนื่อง"),
    ("tiktok_affiliate", "3. คลิป TikTok ปักตะกร้า (TikTok Affiliate / Product Showcase)", "TikTok ปักตะกร้า"),
    ("custom", "4. คลิปรูปแบบอื่นๆ / กำหนดเอง (Custom Format)", "กำหนดเอง"),
]

VALID_FORMATS = {key for key, _, _ in FORMAT_SECTIONS}
EMPTY_PLACEHOLDER = "*(ยังไม่มีรายการ)*"

FORMAT_ALIASES = {
    "short": "short_standard",
    "standard": "short_standard",
    "short_standard": "short_standard",
    "hybrid": "short_standard",
    "yt": "yt_shorts_series",
    "yt_series": "yt_shorts_series",
    "yt_shorts": "yt_shorts_series",
    "yt_shorts_series": "yt_shorts_series",
    "series": "yt_shorts_series",
    "multi_scene": "yt_shorts_series",
    "tiktok": "tiktok_affiliate",
    "affiliate": "tiktok_affiliate",
    "tiktok_shop": "tiktok_affiliate",
    "tiktok_affiliate": "tiktok_affiliate",
    "basket": "tiktok_affiliate",
    "custom": "custom",
}


def normalize_clip_format(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    cleaned = re.sub(r"[\s\-]+", "_", raw.strip().lower())
    return FORMAT_ALIASES.get(cleaned, cleaned if cleaned in VALID_FORMATS else None)


def infer_clip_format(manifest: dict) -> str:
    explicit = normalize_clip_format(manifest.get("clip_format"))
    if explicit:
        return explicit
    pub = manifest.get("publishing") or {}
    pillar = str(manifest.get("pillar", "")).lower()
    if pub.get("affiliate_url") or (pub.get("affiliate_product") not in ("", "-", None)) or "affiliate" in pillar or "gadget" in pillar:
        return "tiktok_affiliate"
    if manifest.get("series") or "story" in pillar or "series" in pillar or manifest.get("audio_mode") == "flow_native":
        return "yt_shorts_series"
    return "short_standard"


def build_empty_log_template() -> str:
    today = datetime.date.today().isoformat()
    lines = [
        "# บันทึกประวัติการผลิตคลิป (Episode Production Log)",
        "",
        "เอกสารสรุปประวัติคลิปที่ผลิตไปแล้ว แยกตามประเภทคลิป พร้อมโน้ตสั้นๆ ต่อเนื่องเพื่อเช็กไม่ให้หัวข้อซ้ำและวางแผนตอนถัดไป",
        "",
        "<!-- SUMMARY -->",
        f"> สรุปยอดผลิตสะสม: **0 ตอน** (คลิปสั้นทั่วไป: 0 | YT Shorts หลายซีนต่อเนื่อง: 0 | TikTok ปักตะกร้า: 0 | กำหนดเอง: 0) — อัปเดตล่าสุด: {today}",
        "<!-- /SUMMARY -->",
        "",
        "---",
        "",
    ]
    for key, heading, _ in FORMAT_SECTIONS:
        lines.extend([
            f"## {heading}",
            f"<!-- SECTION:{key} -->",
            EMPTY_PLACEHOLDER,
            f"<!-- /SECTION:{key} -->",
            "",
        ])
    return "\n".join(lines).rstrip() + "\n"


def ensure_episode_log(ws: Path) -> Path:
    log_path = ws / "01_BRANDING_AND_PLAN" / "EPISODE_LOG.md"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    if not log_path.exists():
        log_path.write_text(build_empty_log_template(), encoding="utf-8")
    return log_path


def _clean_inline(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def format_entry_block(
    episode_id: str,
    title: str,
    clip_format: str,
    status: str = "In_Progress",
    duration_sec: Optional[float] = None,
    note: str = "",
    date_str: Optional[str] = None,
    product_name: str = "",
    product_url: str = "",
    product_price: str = "",
    series_info: Optional[dict] = None,
    export_rel: str = "",
    credits_used: Optional[int] = None,
    youtube_url: str = "",
    channel_label: str = "",
) -> str:
    ep_id = episode_id.strip().upper()
    date_val = (date_str or datetime.date.today().isoformat()).strip()
    dur_part = f" (`{round(float(duration_sec))}s`)" if duration_sec and float(duration_sec) > 0 else ""
    cr_part = f" | เครดิต Flow: `{credits_used} cr`" if credits_used is not None else ""
    ch_part = f" | ช่อง: `{_clean_inline(channel_label)}`" if _clean_inline(channel_label) else ""
    title_clean = _clean_inline(title) or ep_id

    out = [
        f"<!-- EP:{ep_id} -->",
        f"- **{ep_id}** (`{date_val}`) — **{title_clean}** | สถานะ: `{status}`{dur_part}{cr_part}{ch_part}",
    ]

    if series_info and isinstance(series_info, dict) and (series_info.get("name") or series_info.get("part")):
        s_name = _clean_inline(str(series_info.get("name", "")))
        s_part = series_info.get("part", "")
        s_hook = _clean_inline(str(series_info.get("continuity_hook", "")))
        part_txt = f" (ตอนที่ {s_part})" if s_part else ""
        hook_txt = f" — ปมต่อ: {s_hook}" if s_hook else ""
        out.append(f"  - ซีรีส์: **{s_name or 'Series'}**{part_txt}{hook_txt}")

    p_name = _clean_inline(product_name)
    p_url = _clean_inline(product_url)
    p_price = _clean_inline(product_price)
    if p_name == "-":
        p_name = ""
    if p_url == "-":
        p_url = ""
    if p_price == "-":
        p_price = ""

    if clip_format == "tiktok_affiliate" or p_name or p_url:
        parts = []
        if p_name:
            price_txt = f" ({p_price})" if p_price else ""
            parts.append(f"สินค้า: `{p_name}`{price_txt}")
        elif p_price:
            parts.append(f"ราคา: `{p_price}`")
        if p_url:
            parts.append(f"ลิงก์: {p_url}")
        elif clip_format == "tiktok_affiliate":
            parts.append("ลิงก์: *(ยังไม่ได้แนบลิงก์สินค้า)*")
        if parts:
            out.append("  - " + " | ".join(parts))

    note_clean = _clean_inline(note)
    if note_clean:
        out.append(f"  - โน้ต: {note_clean}")

    if export_rel:
        out.append(f"  - ไฟล์: `{export_rel}`")

    yt_clean = _clean_inline(youtube_url)
    if yt_clean:
        out.append(f"  - YouTube Shorts: {yt_clean}")

    out.append(f"<!-- /EP:{ep_id} -->")
    return "\n".join(out)


def _refresh_summary(doc: str) -> str:
    today = datetime.date.today().isoformat()
    counts = {}
    total = 0
    for key, _, short_label in FORMAT_SECTIONS:
        sec_pat = re.compile(rf"<!-- SECTION:{key} -->(.*?)<!-- /SECTION:{key} -->", re.S)
        m = sec_pat.search(doc)
        cnt = len(re.findall(r"<!-- EP:[^>]+ -->", m.group(1))) if m else 0
        counts[key] = (short_label, cnt)
        total += cnt

    breakdown = " | ".join(f"{lbl}: {cnt}" for lbl, cnt in counts.values())
    summary_line = f"> สรุปยอดผลิตสะสม: **{total} ตอน** ({breakdown}) — อัปเดตล่าสุด: {today}"
    sum_pat = re.compile(r"<!-- SUMMARY -->.*?<!-- /SUMMARY -->", re.S)
    replacement = f"<!-- SUMMARY -->\n{summary_line}\n<!-- /SUMMARY -->"
    if sum_pat.search(doc):
        return sum_pat.sub(replacement, doc, count=1)
    return doc


def upsert_episode_log(
    ws: Path,
    episode_id: str,
    title: str,
    clip_format: str = "short_standard",
    status: str = "In_Progress",
    duration_sec: Optional[float] = None,
    note: str = "",
    date_str: Optional[str] = None,
    product_name: str = "",
    product_url: str = "",
    product_price: str = "",
    series_info: Optional[dict] = None,
    export_rel: str = "",
    credits_used: Optional[int] = None,
    youtube_url: str = "",
    channel_label: str = "",
) -> Path:
    log_path = ensure_episode_log(ws)
    doc = log_path.read_text(encoding="utf-8")

    fmt = normalize_clip_format(clip_format) or "short_standard"
    ep_id = episode_id.strip().upper()
    resolved_credits = credits_used if credits_used is not None else get_episode_credits(ws, ep_id)
    entry_block = format_entry_block(
        episode_id=ep_id,
        title=title,
        clip_format=fmt,
        status=status,
        duration_sec=duration_sec,
        note=note,
        date_str=date_str,
        product_name=product_name,
        product_url=product_url,
        product_price=product_price,
        series_info=series_info,
        export_rel=export_rel,
        credits_used=resolved_credits,
        youtube_url=youtube_url,
        channel_label=channel_label,
    )

    ep_pat = re.compile(rf"<!-- EP:{re.escape(ep_id)} -->.*?<!-- /EP:{re.escape(ep_id)} -->", re.S)
    target_sec_pat = re.compile(rf"(<!-- SECTION:{fmt} -->\n)(.*?)(\n<!-- /SECTION:{fmt} -->)", re.S)

    # Check if episode already lives inside the target section (update in place)
    target_match = target_sec_pat.search(doc)
    if not target_match:
        # Recover cleanly if user edited away section markers
        doc = doc.rstrip() + f"\n\n## {fmt}\n<!-- SECTION:{fmt} -->\n{EMPTY_PLACEHOLDER}\n<!-- /SECTION:{fmt} -->\n"
        target_match = target_sec_pat.search(doc)

    if ep_pat.search(target_match.group(2)):
        new_body = ep_pat.sub(lambda _: entry_block, target_match.group(2), count=1)
        doc = doc[: target_match.start(2)] + new_body + doc[target_match.end(2) :]
    else:
        # Remove from any other section first (in case clip_format changed)
        for other_key, _, _ in FORMAT_SECTIONS:
            if other_key == fmt:
                continue
            osec_pat = re.compile(rf"(<!-- SECTION:{other_key} -->\n)(.*?)(\n<!-- /SECTION:{other_key} -->)", re.S)
            om = osec_pat.search(doc)
            if om and ep_pat.search(om.group(2)):
                cleaned = ep_pat.sub("", om.group(2)).strip()
                cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
                if not cleaned:
                    cleaned = EMPTY_PLACEHOLDER
                doc = doc[: om.start(2)] + cleaned + doc[om.end(2) :]

        # Re-match target section and append new entry continuously
        target_match = target_sec_pat.search(doc)
        body = target_match.group(2).strip()
        if not body or body == EMPTY_PLACEHOLDER:
            new_body = entry_block
        else:
            new_body = body + "\n" + entry_block
        doc = doc[: target_match.start(2)] + new_body + doc[target_match.end(2) :]

    doc = _refresh_summary(doc)
    log_path.write_text(doc, encoding="utf-8")
    return log_path


def upsert_from_episode_dir(
    ws: Path,
    ep_dir: Path,
    status_override: Optional[str] = None,
    note_override: Optional[str] = None,
    format_override: Optional[str] = None,
    date_override: Optional[str] = None,
) -> Path:
    manifest_path = ep_dir / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"manifest.json not found in {ep_dir}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    ep_id = manifest.get("episode_id") or ep_dir.name.split("_")[0]
    title = manifest.get("title") or ep_dir.name
    clip_format = normalize_clip_format(format_override) or infer_clip_format(manifest)
    pub = manifest.get("publishing") or {}

    duration_sec = None
    timings_path = ep_dir / "02_audio_and_srt" / "timings.json"
    if timings_path.exists():
        try:
            duration_sec = float(json.loads(timings_path.read_text(encoding="utf-8")).get("total_duration", 0))
        except Exception:
            duration_sec = None

    status = status_override
    if not status:
        qa_path = ep_dir / "qa_report.json"
        if qa_path.exists():
            try:
                qa = json.loads(qa_path.read_text(encoding="utf-8"))
                status = "QA_Tech_Passed" if qa.get("passed_technical") else "QA_Failed"
            except Exception:
                status = "Rendered_Pending_QA"
        else:
            status = "Rendered_Pending_QA"

    export_rel = ""
    final_mp4 = ws / "05_EXPORTS_READY" / "To_Publish" / f"{ep_dir.name}_FINAL.mp4"
    if final_mp4.exists():
        export_rel = f"05_EXPORTS_READY/To_Publish/{final_mp4.name}"

    youtube_url = ""
    channel_label = str(manifest.get("target_channel") or pub.get("yt_channel") or "").strip()
    receipt_path = ep_dir / "upload_receipt.json"
    if receipt_path.exists():
        try:
            rec = json.loads(receipt_path.read_text(encoding="utf-8"))
            youtube_url = str(rec.get("shorts_url", ""))
            ck = str(rec.get("channel_key") or "").strip()
            ch_disp = str(rec.get("channel_handle") or rec.get("channel_name") or "").strip()
            if ck and ch_disp and ch_disp != ck:
                channel_label = f"{ck} ({ch_disp})"
            elif ck:
                channel_label = ck
        except Exception:
            youtube_url = ""

    note = note_override if note_override is not None else manifest.get("summary_note", "")
    if not note:
        shots = manifest.get("shots") or []
        ai_n = sum(1 for s in shots if s.get("visual_type") == "ai_video")
        other_n = len(shots) - ai_n
        if shots:
            note = f"{len(shots)} ช็อต (Flow AI {ai_n} + ฟุตเทจจริง/จอ {other_n})"

    return upsert_episode_log(
        ws=ws,
        episode_id=ep_id,
        title=title,
        clip_format=clip_format,
        status=status,
        duration_sec=duration_sec,
        note=note,
        date_str=date_override,
        product_name=pub.get("affiliate_product", ""),
        product_url=pub.get("affiliate_url", ""),
        product_price=pub.get("affiliate_price", ""),
        series_info=manifest.get("series"),
        export_rel=export_rel,
        youtube_url=youtube_url,
        channel_label=channel_label,
    )


def main():
    parser = argparse.ArgumentParser(description="Update or view the categorized EPISODE_LOG.md")
    parser.add_argument("episode_dir", type=Path, nargs="?", default=None, help="Episode directory containing manifest.json")
    parser.add_argument("--workspace", type=Path, default=None, help="Workspace directory (auto-detected if omitted)")
    parser.add_argument("--list", action="store_true", help="Print current EPISODE_LOG.md")
    parser.add_argument("--episode-id", default=None, help="Manual Episode ID (e.g., EP01)")
    parser.add_argument("--title", default=None, help="Manual episode title")
    parser.add_argument("--format", dest="clip_format", default=None, choices=sorted(VALID_FORMATS), help="Clip format category")
    parser.add_argument("--status", default=None, help="Status badge (e.g., In_Progress, QA_Tech_Passed, Ready_To_Publish)")
    parser.add_argument("--duration", type=float, default=None, help="Duration in seconds")
    parser.add_argument("--note", default=None, help="Short continuous summary note")
    parser.add_argument("--date", default=None, help="Date override (YYYY-MM-DD)")
    parser.add_argument("--product", default="", help="Affiliate product name")
    parser.add_argument("--product-url", default="", help="Affiliate product URL")
    parser.add_argument("--price", default="", help="Affiliate product price")
    parser.add_argument("--series-name", default="", help="Series name (for yt_shorts_series)")
    parser.add_argument("--series-part", default="", help="Series part number")
    parser.add_argument("--export-file", default="", help="Workspace-relative export MP4 path")
    args = parser.parse_args()

    hint = args.episode_dir.resolve() if args.episode_dir else None
    ws = resolve_workspace(args.workspace, hint_path=hint)

    if args.list:
        log_path = ensure_episode_log(ws)
        print(log_path.read_text(encoding="utf-8"))
        return

    if args.episode_dir:
        ep_dir = args.episode_dir.resolve()
        log_path = upsert_from_episode_dir(
            ws=ws,
            ep_dir=ep_dir,
            status_override=args.status,
            note_override=args.note,
            format_override=args.clip_format,
            date_override=args.date,
        )
        print(f"Updated episode log: {log_path}")
        return

    if not args.episode_id or not args.title:
        parser.error("Provide either episode_dir, --list, or both --episode-id and --title.")

    series_info = {"name": args.series_name, "part": args.series_part} if (args.series_name or args.series_part) else None
    log_path = upsert_episode_log(
        ws=ws,
        episode_id=args.episode_id,
        title=args.title,
        clip_format=args.clip_format or "short_standard",
        status=args.status or "In_Progress",
        duration_sec=args.duration,
        note=args.note or "",
        date_str=args.date,
        product_name=args.product,
        product_url=args.product_url,
        product_price=args.price,
        series_info=series_info,
        export_rel=args.export_file,
    )
    print(f"Updated episode log: {log_path}")


if __name__ == "__main__":
    main()
