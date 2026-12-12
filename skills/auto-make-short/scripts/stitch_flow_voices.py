"""
Stitch per-line studio WAV files from Google Flow (flow_voice_preview) into a broadcast-ready
voiceover (-14 LUFS) with frame-accurate subtitles.srt and timings.json.

Usage:
    python stitch_flow_voices.py ./03_EPISODES/EP01_Topic --speed 1.20
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def run_ffmpeg(args: list[str]) -> None:
    res = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg error:\n{res.stderr}")


def get_duration(audio_path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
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


def find_line_audio(lines_dir: Path, idx: int) -> Path:
    stem = f"line_{idx:02d}"
    for ext in (".wav", ".mp3", ".ogg", ".m4a", ".webm", ".opus", ".aac", ".flac"):
        p = lines_dir / f"{stem}{ext}"
        if p.exists() and p.stat().st_size > 500:
            return p
    raise FileNotFoundError(f"Missing audio file {stem}.* in {lines_dir}")


def main():
    parser = argparse.ArgumentParser(description="Stitch Google Flow per-line WAVs into voiceover.mp3 + subtitles.srt + timings.json")
    parser.add_argument("episode_dir", type=Path, help="Episode directory containing voiceover_script.txt")
    parser.add_argument("--gap", type=float, default=0.11, help="Inter-line breath gap in seconds (default 0.11)")
    parser.add_argument("--speed", type=float, default=1.20, help="Pitch-preserved Shorts pace multiplier (default 1.20)")
    parser.add_argument("--voice-label", default="google-flow-voice", help="Voice metadata label stored in timings.json")
    args = parser.parse_args()

    ep_dir = args.episode_dir.resolve()
    script_lines = [
        ln.strip()
        for ln in (ep_dir / "voiceover_script.txt").read_text(encoding="utf-8-sig").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    out_dir = ep_dir / "02_audio_and_srt"
    lines_dir = out_dir / "flow_lines"
    if not lines_dir.exists():
        print(f"Missing folder: {lines_dir}")
        sys.exit(1)

    out_mp3 = out_dir / "voiceover.mp3"
    out_srt = out_dir / "subtitles.srt"
    out_json = out_dir / "timings.json"

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        gap_wav = tmp / "gap.wav"
        if args.gap > 0:
            run_ffmpeg(["-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{args.gap:.3f}", str(gap_wav)])

        processed: list[Path] = []
        timings: list[dict] = []
        cursor = 0.0

        print(f"Stitching {len(script_lines)} Google Flow voice lines smoothly (speed={args.speed:.2f}x, zero mid-sentence chops)...")
        for idx, line in enumerate(script_lines, start=1):
            src = find_line_audio(lines_dir, idx)
            trim_wav = tmp / f"line_{idx:02d}_trim.wav"
            clean_wav = tmp / f"line_{idx:02d}.wav"
            atempo = f"atempo={args.speed:.3f}," if abs(args.speed - 1.0) > 0.005 else ""
            # Ultra-gentle outer-edge silence trim ONLY (-46dB, NO stop_periods=-1 mid-sentence chopping!)
            # Preserves soft Thai final syllables (ครับ/นะ/ไหม) + smooth micro-fade to prevent clicks
            af = (
                f"{atempo}"
                "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-46dB,"
                "areverse,"
                "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-46dB,"
                "areverse,"
                "apad=pad_dur=0.05,"
                "aformat=sample_rates=44100:channel_layouts=mono"
            )
            run_ffmpeg(["-i", str(src), "-af", af, "-c:a", "pcm_s16le", str(trim_wav)])
            dur = get_duration(trim_wav)
            if dur < 0.2:
                run_ffmpeg(["-i", str(src), "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(trim_wav)])
                dur = get_duration(trim_wav)
            fade_out_st = max(0.0, dur - 0.028)
            run_ffmpeg([
                "-i", str(trim_wav),
                "-af", f"afade=t=in:st=0:d=0.012,afade=t=out:st={fade_out_st:.4f}:d=0.028",
                "-c:a", "pcm_s16le", str(clean_wav),
            ])

            start_t = cursor
            end_t = cursor + dur
            is_last = idx == len(script_lines)
            clip_end = end_t if is_last else (end_t + args.gap)

            processed.append(clean_wav)
            timings.append({
                "index": idx,
                "start": round(start_t, 4),
                "end": round(end_t, 4),
                "duration": round(dur, 4),
                "clip_start": round(start_t, 4),
                "clip_end": round(clip_end, 4),
                "clip_duration": round(clip_end - start_t, 4),
                "text": line,
            })
            print(f"  [{idx:02d}/{len(script_lines):02d}] {start_t:05.2f}s - {end_t:05.2f}s ({dur:.2f}s) | {line}")

            cursor = end_t
            if args.gap > 0 and not is_last:
                processed.append(gap_wav)
                cursor += args.gap

        concat_txt = tmp / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in processed), encoding="utf-8")
        merged_wav = tmp / "merged.wav"
        run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", str(merged_wav)])

        run_ffmpeg([
            "-i", str(merged_wav),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=9",
            "-c:a", "libmp3lame", "-b:a", "192k",
            str(out_mp3),
        ])

        final_dur = get_duration(out_mp3)
        if timings and final_dur > timings[-1]["clip_start"]:
            timings[-1]["clip_end"] = round(final_dur, 4)
            timings[-1]["clip_duration"] = round(final_dur - timings[-1]["clip_start"], 4)

        out_srt.write_text(
            "\n".join(f"{it['index']}\n{format_srt_time(it['start'])} --> {format_srt_time(it['end'])}\n{it['text']}\n" for it in timings),
            encoding="utf-8",
        )
        out_json.write_text(
            json.dumps(
                {
                    "total_duration": round(final_dur, 4),
                    "voice": args.voice_label,
                    "rate": f"{args.speed:.2f}x",
                    "gap_sec": args.gap,
                    "line_count": len(timings),
                    "lines": timings,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"Stitched successfully! Total duration: {final_dur:.2f}s -> {out_mp3}")


if __name__ == "__main__":
    main()
