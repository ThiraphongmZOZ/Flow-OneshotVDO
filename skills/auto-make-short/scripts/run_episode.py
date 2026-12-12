"""
Single-command master pipeline runner:
1. Voiceover + subtitles.srt + timings.json (optional --skip-voice)
2. Real moving video acquisition (optional --skip-assets)
3. Transparent 1080x1920 RGBA overlays (render_overlays.py)
4. FFmpeg video compose + audio mix + publishing pack (compose_video.py)
5. Technical QA check + 6-frame Safe Zone contact sheet (qa_check.py)

Usage:
    python run_episode.py ./03_EPISODES/EP01_Topic --workspace .
    python run_episode.py ./03_EPISODES/EP01_Topic --skip-voice --skip-assets
"""
import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

from _common import SCRIPTS_DIR, load_config, resolve_workspace
from log_episode import upsert_from_episode_dir


def run_step(title: str, cmd: list[str]) -> int:
    print(f"\n{'='*64}\n[STEP] {title}\n{'='*64}")
    return subprocess.run(cmd).returncode


def mark_tracker_qa_passed(ws: Path, ep_dir: Path) -> None:
    manifest_path = ep_dir / "manifest.json"
    csv_path = ws / "01_BRANDING_AND_PLAN" / "Content_Tracker.csv"
    if not manifest_path.exists() or not csv_path.exists():
        return
    ep_id = json.loads(manifest_path.read_text(encoding="utf-8")).get("episode_id", "")
    rows = list(csv.DictReader(csv_path.open("r", encoding="utf-8-sig", newline="")))
    if not rows or not ep_id:
        return
    fieldnames = list(rows[0].keys())
    for row in rows:
        if row.get("Episode_ID") == ep_id:
            row["Status"] = "QA_Tech_Passed"
            break
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Run full automated Shorts pipeline for an episode")
    parser.add_argument("episode_dir", type=Path, help="Episode directory")
    parser.add_argument("--workspace", type=Path, default=None, help="Workspace directory (auto-detected if omitted)")
    parser.add_argument("--engine", default="auto", choices=["auto", "gemini", "edge"], help="Voice engine")
    parser.add_argument("--voice", default=None, help="Voice override")
    parser.add_argument("--import-audio", type=Path, default=None, help="Import WAV/MP3 from Google AI Studio or mic")
    parser.add_argument("--rate", default="+10%", help="edge-tts rate")
    parser.add_argument("--skip-voice", action="store_true", help="Keep existing voiceover/timings")
    parser.add_argument("--skip-assets", action="store_true", help="Keep existing 01_raw_footage clips")
    parser.add_argument("--skip-thumbnail", action="store_true", help="Skip rendering 9:16 thumbnail.jpg")
    parser.add_argument("--force-assets", action="store_true", help="Re-download footage clips")
    args = parser.parse_args()

    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    cfg = load_config(ws)
    py = sys.executable

    required_audio = [
        ws / "04_SHARED_ASSETS" / "SFX" / "whoosh.wav",
        ws / "04_SHARED_ASSETS" / "SFX" / "cash_register.wav",
        ws / "04_SHARED_ASSETS" / "SFX" / "boom_impact.wav",
        ws / "04_SHARED_ASSETS" / "SFX" / "glitch_zap.wav",
        ws / "04_SHARED_ASSETS" / "BGM" / "calm_ambient.wav",
        ws / "04_SHARED_ASSETS" / "BGM" / "exciting_action.wav",
        ws / "04_SHARED_ASSETS" / "BGM" / "mystery_suspense.wav",
        ws / "04_SHARED_ASSETS" / "BGM" / "dramatic_cinematic.wav",
        ws / "04_SHARED_ASSETS" / "BGM" / "happy_lifestyle.wav",
    ]
    if any(not p.exists() for p in required_audio):
        run_step("0. Synthesize Studio 16-SFX & 7-Mood BGM Pack", [py, str(SCRIPTS_DIR / "synth_audio_pack.py"), "--workspace", str(ws)])

    if not args.skip_voice:
        vcmd = [py, str(SCRIPTS_DIR / "generate_voice_srt.py"), str(ep_dir / "voiceover_script.txt"), "--workspace", str(ws), "--engine", args.engine, "--rate", args.rate]
        if args.voice:
            vcmd.extend(["--voice", args.voice])
        if args.import_audio:
            vcmd.extend(["--import-audio", str(args.import_audio.resolve())])
        rc = run_step("1. Build Voiceover + SRT + timings.json", vcmd)
        if rc != 0:
            sys.exit(rc)

    if not args.skip_assets:
        fcmd = [py, str(SCRIPTS_DIR / "fetch_assets.py"), str(ep_dir), "--workspace", str(ws)]
        if args.force_assets:
            fcmd.append("--force")
        rc = run_step("2. Acquire Real Moving Video Clips", fcmd)
        if rc != 0:
            sys.exit(rc)

    rc = run_step("3. Render 1080x1920 RGBA Overlays", [py, str(SCRIPTS_DIR / "render_overlays.py"), str(ep_dir), "--workspace", str(ws)])
    if rc != 0:
        sys.exit(rc)

    rc = run_step("4. Compose Final MP4 + Audio Mix + Publishing Pack", [py, str(SCRIPTS_DIR / "compose_video.py"), str(ep_dir), "--workspace", str(ws)])
    if rc != 0:
        sys.exit(rc)

    if not args.skip_thumbnail and cfg.get("thumbnail", {}).get("enabled", True):
        rc = run_step("5. Render High-CTR 9:16 Thumbnail", [py, str(SCRIPTS_DIR / "render_thumbnail.py"), str(ep_dir), "--workspace", str(ws)])
        if rc != 0:
            print("[WARN] Thumbnail render failed; continuing to QA Check.")

    rc = run_step("6. Run QA Check & Build 6-Frame Contact Sheet", [py, str(SCRIPTS_DIR / "qa_check.py"), str(ep_dir), "--workspace", str(ws)])
    if rc == 0:
        mark_tracker_qa_passed(ws, ep_dir)
        try:
            upsert_from_episode_dir(ws, ep_dir, status_override="QA_Tech_Passed")
        except Exception as exc:
            print(f"[WARN] Could not update EPISODE_LOG.md: {exc}")
        print("\n[TECHNICAL QA PASSED] Inspect qa_contact_sheet.png visually to complete QA Loop.")
    else:
        print("\n[QA FAILED] Inspect qa_report.json and qa_contact_sheet.png, fix issues, and re-run.")
        sys.exit(rc)


if __name__ == "__main__":
    main()
