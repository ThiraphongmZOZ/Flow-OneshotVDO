"""
Trim silence, loudness-normalize (-14 LUFS), and align a single-track voiceover file
(e.g., from Google AI Studio Gemini TTS or human microphone) against voiceover_script.txt
to produce voiceover.mp3, subtitles.srt, and timings.json.

Usage:
    python align_voice_audio.py ./03_EPISODES/EP01_Topic ./raw_voice.wav
"""
import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def run_ffmpeg(args: list[str]) -> subprocess.CompletedProcess:
    res = subprocess.run(["ffmpeg", "-y", "-hide_banner", *args], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg error:\n{res.stderr}")
    return res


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


def detect_speech_chunks(wav_path: Path, total_dur: float, noise_db: str = "-34dB", min_silence: float = 0.22) -> list[tuple[float, float]]:
    res = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(wav_path),
            "-af", f"silencedetect=noise={noise_db}:d={min_silence}",
            "-f", "null", "-",
        ],
        capture_output=True, text=True,
    )
    starts = [float(x) for x in re.findall(r"silence_start:\s*([\d.]+)", res.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", res.stderr)]
    silences = [(max(0.0, s), min(total_dur, ends[i] if i < len(ends) else total_dur)) for i, s in enumerate(starts)]

    chunks: list[tuple[float, float]] = []
    cursor = 0.0
    for s, e in silences:
        if s - cursor >= 0.14:
            chunks.append((cursor, s))
        cursor = max(cursor, e)
    if total_dur - cursor >= 0.14:
        chunks.append((cursor, total_dur))
    return chunks or [(0.0, total_dur)]


def spoken_weight(text: str) -> float:
    base = re.sub(r"[\s\u0e31\u0e34-\u0e3a\u0e47-\u0e4e.,?!\"'()\-]+", "", text)
    return float(max(3, len(base)))


def map_lines_to_chunks(lines: list[str], chunk_durs: list[tuple[float, float]]) -> list[tuple[float, float, str]]:
    n_lines, n_chunks = len(lines), len(chunk_durs)
    if n_chunks == n_lines:
        return [(chunk_durs[i][0], chunk_durs[i][1], lines[i]) for i in range(n_lines)]

    if n_chunks > n_lines:
        weights = [spoken_weight(l) for l in lines]
        total_w = sum(weights)
        total_speech_time = sum(e - s for s, e in chunk_durs)
        cum_targets, acc = [], 0.0
        for w in weights[:-1]:
            acc += (w / total_w) * total_speech_time
            cum_targets.append(acc)

        chunk_cum, cacc = [], 0.0
        for s, e in chunk_durs:
            cacc += (e - s)
            chunk_cum.append(cacc)

        cut_indices = [0]
        for idx_t, target in enumerate(cum_targets):
            min_idx = cut_indices[-1] + 1
            max_idx = n_chunks - (n_lines - 1 - idx_t)
            best_i = min(range(min_idx, max_idx + 1), key=lambda k: abs(chunk_cum[k - 1] - target))
            cut_indices.append(best_i)
        cut_indices.append(n_chunks)
        return [(chunk_durs[cut_indices[i]][0], chunk_durs[cut_indices[i + 1] - 1][1], lines[i]) for i in range(n_lines)]

    total_start, total_end = chunk_durs[0][0], chunk_durs[-1][1]
    span = max(0.5, total_end - total_start)
    weights = [spoken_weight(l) for l in lines]
    total_w = sum(weights)
    result, cur = [], total_start
    for i, (line, w) in enumerate(zip(lines, weights)):
        nxt = total_end if i == n_lines - 1 else (cur + span * (w / total_w))
        result.append((cur, nxt, line))
        cur = nxt
    return result


def align_and_export(
    episode_dir: Path,
    raw_audio_path: Path,
    gap_sec: float = 0.11,
    speed: float = 1.04,
    source_label: str = "imported-natural-voice",
) -> tuple[Path, Path, Path, float]:
    script_path = episode_dir / "voiceover_script.txt"
    lines = [
        ln.strip()
        for ln in script_path.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    out_dir = episode_dir / "02_audio_and_srt"
    out_dir.mkdir(parents=True, exist_ok=True)

    raw_backup = out_dir / f"raw_source{raw_audio_path.suffix.lower() or '.wav'}"
    if raw_audio_path.resolve() != raw_backup.resolve():
        shutil.copy2(raw_audio_path, raw_backup)

    out_mp3 = out_dir / "voiceover.mp3"
    out_srt = out_dir / "subtitles.srt"
    out_json = out_dir / "timings.json"

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        norm_wav = tmp / "input_44k.wav"
        atempo_filter = f"atempo={speed:.3f}," if abs(speed - 1.0) > 0.005 else ""
        run_ffmpeg(["-i", str(raw_audio_path), "-af", f"{atempo_filter}aformat=sample_rates=44100:channel_layouts=mono", "-c:a", "pcm_s16le", str(norm_wav)])
        raw_dur = get_duration(norm_wav)
        chunks = detect_speech_chunks(norm_wav, raw_dur)

        gap_wav = tmp / "gap.wav"
        run_ffmpeg(["-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{gap_sec:.3f}", str(gap_wav)])

        piece_files, stitched_chunks, cursor = [], [], 0.0
        for idx, (s, e) in enumerate(chunks):
            piece = tmp / f"chunk_{idx:03d}.wav"
            run_ffmpeg(["-ss", f"{max(0.0, s - 0.03):.4f}", "-to", f"{min(raw_dur, e + 0.04):.4f}", "-i", str(norm_wav), "-c:a", "pcm_s16le", str(piece)])
            pdur = get_duration(piece)
            if pdur < 0.08:
                continue
            piece_files.append(piece)
            stitched_chunks.append((cursor, cursor + pdur))
            cursor += pdur
            if idx < len(chunks) - 1 and gap_sec > 0:
                piece_files.append(gap_wav)
                cursor += gap_sec

        concat_txt = tmp / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in piece_files), encoding="utf-8")
        merged_wav = tmp / "merged.wav"
        run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", str(merged_wav)])
        run_ffmpeg(["-i", str(merged_wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3)])

        final_dur = get_duration(out_mp3)
        mapped = map_lines_to_chunks(lines, stitched_chunks)
        timings = []
        for idx, (s, e, text) in enumerate(mapped, start=1):
            is_last = idx == len(mapped)
            clip_start = s if idx > 1 else 0.0
            clip_end = final_dur if is_last else mapped[idx][0]
            timings.append({
                "index": idx,
                "start": round(s, 4),
                "end": round(e, 4),
                "duration": round(max(0.1, e - s), 4),
                "clip_start": round(clip_start, 4),
                "clip_end": round(clip_end, 4),
                "clip_duration": round(max(0.2, clip_end - clip_start), 4),
                "text": text,
            })

        out_srt.write_text("\n".join(f"{it['index']}\n{format_srt_time(it['start'])} --> {format_srt_time(it['end'])}\n{it['text']}\n" for it in timings), encoding="utf-8")
        out_json.write_text(
            json.dumps({"total_duration": round(final_dur, 4), "voice": source_label, "rate": f"{speed:.2f}x", "gap_sec": gap_sec, "line_count": len(timings), "lines": timings}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"Aligned natural voiceover ({final_dur:.2f}s) -> {out_mp3}")
        return out_mp3, out_srt, out_json, final_dur


def main():
    parser = argparse.ArgumentParser(description="Trim silence and align single-track WAV/MP3 with voiceover_script.txt")
    parser.add_argument("episode_dir", type=Path, help="Episode directory")
    parser.add_argument("audio_file", type=Path, help="Path to raw WAV/MP3 audio")
    parser.add_argument("--gap", type=float, default=0.11, help="Gap between speech chunks (s)")
    parser.add_argument("--speed", type=float, default=1.04, help="Shorts pace multiplier")
    args = parser.parse_args()
    align_and_export(args.episode_dir.resolve(), args.audio_file.resolve(), gap_sec=args.gap, speed=args.speed)


if __name__ == "__main__":
    main()
