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
    "short_standard": "คลิปสั้นทั่วไป (Standard Short — 30–45 วิ, Zero-Flow 0 cr หรือ Hybrid)",
    "yt_shorts_series": "คลิป YouTube Shorts หลายซีนต่อเนื่อง (Multi-Scene Series — 35–55 วิ)",
    "tiktok_affiliate": "คลิป TikTok ปักตะกร้า One-Shot (TikTok Affiliate — <= 15 วิ)",
    "custom": "กำหนดเอง (Custom Format)",
}

STORYBOARD_STARTER = """# {ep_id} — {title}

## Episode Brief
- **Episode ID:** {ep_id}
- **Clip Format:** `{clip_format}` — {format_label}
- **Credit Profile:** `[ ] zero (0 cr ฟุตเทจจริง 100%)` | `[ ] eco (10-20 cr)` | `[ ] balanced (20-35 cr)` | `[ ] series (40-75 cr)`
- **BGM Mood:** `[ ] tech` | `[ ] exciting` | `[ ] fun` | `[ ] calm` | `[ ] mystery` | `[ ] dramatic` | `[ ] happy`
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
| 1 | 00:00–00:04 | H | | | | whoosh / boom_impact |
| 2 | 00:04–00:08 | C | | | | pop |
| 3 | 00:08–00:12 | C | | | | none |
| 4 | 00:12–00:16 | B | | | | vinyl_stop / glitch_zap |
| 5 | 00:16–00:21 | R | | | | ding / mystery_chime |
| ... | ... | R (CTA) | กดติดตามไว้เลยครับ + [1 คำถามชวนคิดให้คนดูคอมเมนต์ ห้ามพูดชื่อช่อง!] | | | pop |
"""

VOICE_STARTER = """# 1 subtitle beat per line (35-65 characters recommended, max 120 chars for flow_voice_preview)
# Lines starting with # are ignored automatically.
# MANDATORY OUTRO RULE: Never mention the channel name. Always end the final line with a Follow prompt (กดติดตาม) + 1 thought-provoking question for comments!

"""

DURATION_HINTS = {
    "short_standard": "35–46 seconds (9–10 shots)",
    "yt_shorts_series": "35–55 seconds (4–8 continuous scenes)",
    "tiktok_affiliate": "8–15 seconds (1–2 high-activity One-Shot clips)",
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
