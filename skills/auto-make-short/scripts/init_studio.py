"""
One-command workspace bootstrapper for auto-make-short.
Creates studio folders, copies config.json & templates, downloads Thai bold Google Fonts,
synthesizes royalty-free starter SFX/BGM, and generates the 1080x1920 Safe Zone overlay.

Usage:
    python init_studio.py --workspace ./my-shorts-studio
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import requests

from _common import REPO_ROOT, SCRIPTS_DIR
from credit_guard import ensure_credit_ledger
from log_episode import ensure_episode_log

FONT_URLS = {
    "Kanit-ExtraBold.ttf": "https://github.com/google/fonts/raw/main/ofl/kanit/Kanit-ExtraBold.ttf",
    "Kanit-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/kanit/Kanit-Bold.ttf",
    "IBMPlexSansThai-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/ibmplexsansthai/IBMPlexSansThai-Bold.ttf",
}


def download_fonts(font_dir: Path) -> None:
    font_dir.mkdir(parents=True, exist_ok=True)
    for fname, url in FONT_URLS.items():
        target = font_dir / fname
        if target.exists() and target.stat().st_size > 20_000:
            print(f"  [SKIP] Font already present: {fname}")
            continue
        try:
            r = requests.get(url, timeout=20)
            r.raise_for_status()
            target.write_bytes(r.content)
            print(f"  [OK] Downloaded font: {fname} ({len(r.content)/1024:.0f} KB)")
        except Exception as exc:
            print(f"  [WARN] Could not download {fname} ({exc}); Chrome will fall back to system Thai/sans fonts.")


def main():
    parser = argparse.ArgumentParser(description="Initialize an auto-make-short production workspace")
    parser.add_argument("--workspace", type=Path, default=Path.cwd(), help="Target workspace folder (default: current directory)")
    parser.add_argument("--skip-fonts", action="store_true", help="Skip downloading Google Fonts")
    parser.add_argument("--interactive", action="store_true", help="Launch interactive config wizard right after initialization")
    args = parser.parse_args()

    ws = args.workspace.expanduser().resolve()
    print(f"Initializing Auto Make Short workspace at: {ws}")

    dirs = [
        "01_BRANDING_AND_PLAN",
        "03_EPISODES",
        "04_SHARED_ASSETS/Overlays",
        "04_SHARED_ASSETS/SFX",
        "04_SHARED_ASSETS/BGM",
        "04_SHARED_ASSETS/Flow_Library",
        "04_SHARED_ASSETS/Brand_Kit/fonts",
        "05_EXPORTS_READY/To_Publish",
        "05_EXPORTS_READY/TikTok_Basket",
        "05_EXPORTS_READY/Series_Shorts",
        "05_EXPORTS_READY/Published_Archive",
        "06_SERIES_PROJECTS",
    ]
    for d in dirs:
        (ws / d).mkdir(parents=True, exist_ok=True)

    # Copy config.example.json -> config.json if missing
    cfg_dst = ws / "config.json"
    if not cfg_dst.exists():
        shutil.copy2(SCRIPTS_DIR / "config.example.json", cfg_dst)
        print(f"  [OK] Created {cfg_dst.name}")
    else:
        print(f"  [SKIP] {cfg_dst.name} already exists")

    # Copy optional starter templates if running from the full repo
    tpl_root = REPO_ROOT / "templates"
    if tpl_root.is_dir():
        tracker_src = tpl_root / "Content_Tracker.csv"
        tracker_dst = ws / "01_BRANDING_AND_PLAN" / "Content_Tracker.csv"
        if tracker_src.exists() and not tracker_dst.exists():
            shutil.copy2(tracker_src, tracker_dst)
            print("  [OK] Created 01_BRANDING_AND_PLAN/Content_Tracker.csv")

        dash_src = tpl_root / "studio_dashboard.html"
        dash_dst = ws / "studio_dashboard.html"
        if dash_src.exists() and not dash_dst.exists():
            shutil.copy2(dash_src, dash_dst)
            print("  [OK] Copied studio_dashboard.html")
    else:
        # Ensure Content_Tracker.csv always exists even when installed skill-only
        tracker_dst = ws / "01_BRANDING_AND_PLAN" / "Content_Tracker.csv"
        if not tracker_dst.exists():
            tracker_dst.write_text(
                "Episode_ID,Title,Pillar,Status,Target_Duration_Sec,Reference_URL,Affiliate_Product,Publish_Date,"
                "YT_Views_48h,YT_Stay_To_Watch_Pct,YT_AVD_Pct,TT_Views_48h,TT_Saves,TT_Shares,TT_Orders,Diagnosis_Notes\n",
                encoding="utf-8",
            )
            print("  [OK] Created 01_BRANDING_AND_PLAN/Content_Tracker.csv")

    log_path = ensure_episode_log(ws)
    print(f"  [OK] Ready: 01_BRANDING_AND_PLAN/{log_path.name}")
    ledger_path = ensure_credit_ledger(ws)
    print(f"  [OK] Ready: 01_BRANDING_AND_PLAN/{ledger_path.name}")

    if not args.skip_fonts:
        download_fonts(ws / "04_SHARED_ASSETS" / "Brand_Kit" / "fonts")

    py = sys.executable
    subprocess.run([py, str(SCRIPTS_DIR / "synth_audio_pack.py"), "--workspace", str(ws)], check=True)
    subprocess.run([py, str(SCRIPTS_DIR / "generate_safezone_overlay.py"), "--workspace", str(ws)], check=True)

    if args.interactive:
        subprocess.run([py, str(SCRIPTS_DIR / "setup_config.py"), "--workspace", str(ws)], check=True)

    print("-" * 60)
    print("Workspace ready! Recommended next steps:")
    print(f'  1. Configure credit limits & voice : python "{SCRIPTS_DIR / "setup_config.py"}" --workspace "{ws}"')
    print(f'  2. Verify machine readiness        : python "{SCRIPTS_DIR / "setup_config.py"}" --workspace "{ws}" --doctor')
    print(f'  3. Create your first episode       : python "{SCRIPTS_DIR / "new_episode.py"}" EP01 My_First_Topic --workspace "{ws}"')


if __name__ == "__main__":
    main()
