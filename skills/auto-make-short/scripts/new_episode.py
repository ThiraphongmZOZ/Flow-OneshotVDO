"""
Create a clean episode folder under <workspace>/03_EPISODES/<EP_ID>_<Slug>/
with subfolders (01_raw_footage, 02_audio_and_srt, 03_overlays, 04_project_files),
format-aware starter storyboard, and an initial entry in 01_BRANDING_AND_PLAN/EPISODE_LOG.md.

Usage:
    python new_episode.py EP01 Smart_Plug --workspace . --format tiktok_affiliate --product-url "https://..."
"""
import argparse
import re
import sys
from pathlib import Path

from _common import resolve_workspace
from log_episode import VALID_FORMATS, normalize_clip_format, upsert_episode_log

FORMAT_LABELS = {
    "short_standard": "คลิปสั้นทั่วไป (Standard Short — 30–40 วิ, Hybrid)",
    "yt_shorts_series": "คลิป YouTube Shorts หลายซีนต่อเนื่อง (Multi-Scene Series — 35–55 วิ)",
    "tiktok_affiliate": "คลิป TikTok ปักตะกร้า (TikTok Affiliate — 25–38 วิ)",
    "custom": "กำหนดเอง (Custom Format)",
}

STORYBOARD_STARTER = """# {ep_id} — {title}

## Episode Brief
- **Episode ID:** {ep_id}
- **Clip Format:** `{clip_format}` — {format_label}
- **Pillar:** `[ ] 1_Gadget_Affiliate` | `[ ] 2_AI_Trick` | `[ ] 3_Tech_Story` | `[ ] 4_Custom`
- **Target Duration:** {duration_hint}
- **Hook Headline (0–4s):** `...`
- **Product Name (Affiliate):** `{product}`
- **Product Link (Affiliate):** {product_url}
- **Price / Key USP:** `{price}`
- **Summary Note (for EPISODE_LOG.md):** {note}

## Shot List

| Shot | Time | Part | Spoken Line (Subtitle) | Visual / Footage Plan | Source | Visual Cue & SFX |
| :---: | :---: | :---: | :--- | :--- | :--- | :--- |
| 1 | 00:00–00:03 | H | | | | Whoosh |
| 2 | 00:03–00:07 | H | | | | Pop |
| 3 | 00:07–00:11 | C | | | | |
| 4 | 00:11–00:15 | B | | | | Vinyl stop / Ding |
| 5 | 00:15–00:20 | R | | | | |
"""

VOICE_STARTER = """# 1 subtitle beat per line (30-65 characters recommended, max 120 chars for flow_voice_preview)
# Lines starting with # are ignored automatically.

"""

DURATION_HINTS = {
    "short_standard": "30–40 seconds (9–12 shots)",
    "yt_shorts_series": "35–55 seconds (4–8 continuous scenes)",
    "tiktok_affiliate": "25–38 seconds (7–10 fast conversion shots)",
    "custom": "Custom duration / scenes",
}


def sanitize(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*]+', "", name).strip()
    return re.sub(r"\s+", "_", cleaned)


def main():
    parser = argparse.ArgumentParser(description="Create a new structured episode directory")
    parser.add_argument("ep_id", help="Episode code, e.g. EP01")
    parser.add_argument("slug", help="Short English slug, e.g. Smart_Plug")
    parser.add_argument("--workspace", type=Path, default=None, help="Workspace directory (auto-detected if omitted)")
    parser.add_argument("--format", dest="clip_format", default="short_standard", choices=sorted(VALID_FORMATS), help="Clip format category")
    parser.add_argument("--title", default=None, help="Human-readable episode title (Thai or English)")
    parser.add_argument("--product", default="", help="Affiliate product name (for tiktok_affiliate)")
    parser.add_argument("--product-url", default="", help="Affiliate product URL (for tiktok_affiliate)")
    parser.add_argument("--price", default="", help="Verified price/promo range")
    parser.add_argument("--note", default="", help="Short initial note for EPISODE_LOG.md")
    parser.add_argument("--no-log", action="store_true", help="Skip creating initial In_Progress row in EPISODE_LOG.md")
    args = parser.parse_args()

    ws = resolve_workspace(args.workspace)
    ep_id = sanitize(args.ep_id).upper()
    slug = sanitize(args.slug)
    fmt = normalize_clip_format(args.clip_format) or "short_standard"
    title = (args.title or slug.replace("_", " ") or ep_id).strip()
    folder_name = f"{ep_id}_{slug}" if slug else ep_id
    target_dir = ws / "03_EPISODES" / folder_name

    if target_dir.exists():
        print(f"Episode folder already exists: {target_dir}")
        sys.exit(1)

    for sub in ("01_raw_footage", "02_audio_and_srt/flow_lines", "03_overlays", "04_project_files"):
        (target_dir / sub).mkdir(parents=True, exist_ok=True)

    (target_dir / "storyboard.md").write_text(
        STORYBOARD_STARTER.format(
            ep_id=ep_id,
            title=title,
            clip_format=fmt,
            format_label=FORMAT_LABELS.get(fmt, fmt),
            duration_hint=DURATION_HINTS.get(fmt, "30–40 seconds"),
            product=args.product or "-",
            product_url=args.product_url or "*(ยังไม่ได้แนบ)*",
            price=args.price or "-",
            note=args.note or "เริ่มวางโครงและร่างสคริปต์",
        ),
        encoding="utf-8",
    )
    (target_dir / "voiceover_script.txt").write_text(VOICE_STARTER, encoding="utf-8")

    if not args.no_log:
        log_path = upsert_episode_log(
            ws=ws,
            episode_id=ep_id,
            title=title,
            clip_format=fmt,
            status="In_Progress",
            note=args.note or "เปิดตอนใหม่ รอเขียนสคริปต์และผลิตสื่อ",
            product_name=args.product,
            product_url=args.product_url,
            product_price=args.price,
        )
        print(f"Logged initial episode entry in: {log_path}")

    print(f"Created episode workspace: {target_dir} (format={fmt})")


if __name__ == "__main__":
    main()
