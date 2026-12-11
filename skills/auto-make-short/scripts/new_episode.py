"""
Create a clean episode folder under <workspace>/03_EPISODES/<EP_ID>_<Slug>/
with subfolders (01_raw_footage, 02_audio_and_srt, 03_overlays, 04_project_files) and starter files.

Usage:
    python new_episode.py EP01 Smart_Plug --workspace .
"""
import argparse
import re
import sys
from pathlib import Path

from _common import resolve_workspace

STORYBOARD_STARTER = """# {ep_id} — {slug}

## Episode Brief
- **Episode ID:** {ep_id}
- **Pillar:** `[ ] 1_Gadget_Affiliate` | `[ ] 2_AI_Trick` | `[ ] 3_Tech_Story`
- **Target Duration:** 30–40 seconds (9–12 shots)
- **Hook Headline (0–4s):** `...`

## H.C.B.R. Shot List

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


def sanitize(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*]+', "", name).strip()
    return re.sub(r"\s+", "_", cleaned)


def main():
    parser = argparse.ArgumentParser(description="Create a new structured episode directory")
    parser.add_argument("ep_id", help="Episode code, e.g. EP01")
    parser.add_argument("slug", help="Short English slug, e.g. Smart_Plug")
    parser.add_argument("--workspace", type=Path, default=None, help="Workspace directory (auto-detected if omitted)")
    args = parser.parse_args()

    ws = resolve_workspace(args.workspace)
    ep_id = sanitize(args.ep_id).upper()
    slug = sanitize(args.slug)
    folder_name = f"{ep_id}_{slug}" if slug else ep_id
    target_dir = ws / "03_EPISODES" / folder_name

    if target_dir.exists():
        print(f"Episode folder already exists: {target_dir}")
        sys.exit(1)

    for sub in ("01_raw_footage", "02_audio_and_srt/flow_lines", "03_overlays", "04_project_files"):
        (target_dir / sub).mkdir(parents=True, exist_ok=True)

    (target_dir / "storyboard.md").write_text(
        STORYBOARD_STARTER.format(ep_id=ep_id, slug=slug.replace("_", " ")),
        encoding="utf-8",
    )
    (target_dir / "voiceover_script.txt").write_text(VOICE_STARTER, encoding="utf-8")

    print(f"Created episode workspace: {target_dir}")


if __name__ == "__main__":
    main()
