"""
Build timings.json and subtitles.srt directly from the actual durations of shot_XX.mp4
clips (for Mode B: audio_mode = "flow_native" where speech is embedded inside Google Flow clips).

Usage:
    python build_timings_from_clips.py ./03_EPISODES/EP01_Animation
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def get_duration(video_path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(video_path),
        ],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


def format_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(ms_total, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def main():
    parser = argparse.ArgumentParser(description="Generate timings.json + subtitles.srt from Google Flow MP4 durations")
    parser.add_argument("episode_dir", type=Path, help="Episode directory")
    args = parser.parse_args()

    ep_dir = args.episode_dir.resolve()
    manifest = json.loads((ep_dir / "manifest.json").read_text(encoding="utf-8"))
    script_lines = [
        ln.strip()
        for ln in (ep_dir / "voiceover_script.txt").read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    footage_dir = ep_dir / "01_raw_footage"
    out_dir = ep_dir / "02_audio_and_srt"
    out_dir.mkdir(parents=True, exist_ok=True)

    timings, cursor = [], 0.0
    for i, shot in enumerate(manifest.get("shots", [])):
        idx = int(shot["index"])
        clip = footage_dir / f"shot_{idx:02d}.mp4"
        if not clip.exists():
            print(f"Missing clip: {clip}")
            sys.exit(1)
        dur = min(float(shot.get("max_duration_sec", 8.0)), get_duration(clip))
        text = shot.get("subtitle_text") or (script_lines[i] if i < len(script_lines) else "")
        timings.append({
            "index": idx,
            "start": round(cursor, 4),
            "end": round(cursor + dur, 4),
            "duration": round(dur, 4),
            "clip_start": round(cursor, 4),
            "clip_end": round(cursor + dur, 4),
            "clip_duration": round(dur, 4),
            "text": text,
        })
        cursor += dur

    (out_dir / "subtitles.srt").write_text(
        "\n".join(f"{it['index']}\n{format_srt_time(it['start'])} --> {format_srt_time(it['end'])}\n{it['text']}\n" for it in timings),
        encoding="utf-8",
    )
    (out_dir / "timings.json").write_text(
        json.dumps({"total_duration": round(cursor, 4), "voice": "google-flow-native", "rate": "1.00x", "gap_sec": 0.0, "line_count": len(timings), "lines": timings}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Generated timings.json + subtitles.srt from clips ({cursor:.2f}s)")


if __name__ == "__main__":
    main()
