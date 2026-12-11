"""
Trim silence, loudness-normalize (-14 LUFS), and align a single-track voiceover file
(e.g., from Google AI Studio Gemini TTS or human microphone) against voiceover_script.txt
using global Dynamic Programming (weighting real inter-line pause lengths + spoken character ratios)
to produce voiceover.mp3, subtitles.srt, and timings.json.

Usage:
    python align_voice_audio.py ./03_EPISODES/EP01_Topic ./raw_voice.wav --speed 1.18
"""
import argparse
import json
import math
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


def detect_speech_chunks(
    wav_path: Path, total_dur: float, noise_db: str = "-34dB", min_silence: float = 0.14
) -> tuple[list[tuple[float, float]], list[float]]:
    """Return (speech_chunks, gap_after_each_chunk) so DP prefers cutting at long sentence pauses."""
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
    gaps_after: list[float] = []
    cursor = 0.0
    for s, e in silences:
        if s - cursor >= 0.12:
            chunks.append((cursor, s))
            gaps_after.append(max(0.0, e - s))
        elif chunks:
            # Tiny speech blip between two silences: extend previous silence gap
            gaps_after[-1] += max(0.0, e - cursor)
        cursor = max(cursor, e)
    if total_dur - cursor >= 0.12:
        chunks.append((cursor, total_dur))
        gaps_after.append(0.0)
    if not chunks:
        return [(0.0, total_dur)], [0.0]
    return chunks, gaps_after


def spoken_weight(text: str) -> float:
    base = re.sub(r"[\s\u0e31\u0e34-\u0e3a\u0e47-\u0e4e.,?!\"'()\-]+", "", text)
    return float(max(3, len(base)))


def map_lines_to_chunks(
    lines: list[str], chunk_durs: list[tuple[float, float]], gaps_after: list[float] | None = None
) -> list[tuple[float, float, str]]:
    """Globally optimal DP mapping of N script lines onto M speech chunks.
    Balances proportional spoken duration while strongly rewarding real inter-line silence gaps."""
    n_lines, n_chunks = len(lines), len(chunk_durs)
    gaps = gaps_after if (gaps_after and len(gaps_after) == n_chunks) else [0.0] * n_chunks
    weights = [spoken_weight(l) for l in lines]
    total_w = sum(weights)

    if n_chunks >= n_lines:
        # Prefix speech time (excluding long inter-chunk silences so pauses don't skew speech duration)
        speech_prefix = [0.0]
        for s, e in chunk_durs:
            speech_prefix.append(speech_prefix[-1] + max(0.05, e - s))
        total_speech = max(0.5, speech_prefix[-1])
        expected = [total_speech * (w / total_w) for w in weights]

        # DP[i][j] = min cost to assign lines[0..i-1] to chunks[0..j-1]
        INF = 1e18
        dp = [[INF] * (n_chunks + 1) for _ in range(n_lines + 1)]
        parent = [[-1] * (n_chunks + 1) for _ in range(n_lines + 1)]
        dp[0][0] = 0.0

        for i in range(1, n_lines + 1):
            exp_d = max(0.4, expected[i - 1])
            min_j = i
            max_j = n_chunks - (n_lines - i)
            for j in range(min_j, max_j + 1):
                # Reward real inter-line pause after chunk j-1 (except final line)
                pause_bonus = 0.0 if i == n_lines else min(gaps[j - 1], 0.70) * 1.15
                min_k = i - 1
                max_k = j - 1
                best_cost = INF
                best_k = -1
                for k in range(min_k, max_k + 1):
                    if dp[i - 1][k] >= INF * 0.5:
                        continue
                    seg_speech = speech_prefix[j] - speech_prefix[k]
                    seg_span = chunk_durs[j - 1][1] - chunk_durs[k][0]
                    # Penalize ratio mismatch strongly & penalize spanning huge internal gaps
                    ratio_err = ((seg_speech - exp_d) / exp_d) ** 2
                    span_err = 0.35 * ((seg_span - exp_d) / exp_d) ** 2
                    cost = dp[i - 1][k] + ratio_err + span_err - pause_bonus
                    if cost < best_cost:
                        best_cost = cost
                        best_k = k
                dp[i][j] = best_cost
                parent[i][j] = best_k

        # Backtrack optimal cut boundaries
        cuts = [n_chunks]
        cur_j = n_chunks
        for i in range(n_lines, 0, -1):
            cur_j = parent[i][cur_j]
            cuts.append(cur_j)
        cuts.reverse()
        return [
            (chunk_durs[cuts[i]][0], chunk_durs[cuts[i + 1] - 1][1], lines[i])
            for i in range(n_lines)
        ]

    # Fallback when fewer chunks than lines: proportional split
    total_start, total_end = chunk_durs[0][0], chunk_durs[-1][1]
    span = max(0.5, total_end - total_start)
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
    speed: float = 1.18,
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

    saved_raw = out_dir / f"raw_source{raw_audio_path.suffix.lower() or '.wav'}"
    if raw_audio_path.resolve() != saved_raw.resolve():
        shutil.copy2(raw_audio_path, saved_raw)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        norm_wav = tmp / "norm.wav"
        run_ffmpeg(["-i", str(raw_audio_path), "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(norm_wav)])
        raw_dur = get_duration(norm_wav)
        chunks, gaps_after = detect_speech_chunks(norm_wav, raw_dur, noise_db="-34dB", min_silence=0.14)
        if len(chunks) < len(lines):
            chunks, gaps_after = detect_speech_chunks(norm_wav, raw_dur, noise_db="-30dB", min_silence=0.10)
        mapped = map_lines_to_chunks(lines, chunks, gaps_after)

        gap_wav = tmp / "gap.wav"
        if gap_sec > 0:
            run_ffmpeg(["-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{gap_sec:.3f}", "-c:a", "pcm_s16le", str(gap_wav)])

        processed_wavs: list[Path] = []
        timings: list[dict] = []
        cursor = 0.0
        for idx, (s, e, text) in enumerate(mapped, start=1):
            seg_wav = tmp / f"seg_{idx:02d}.wav"
            pad_s = max(0.0, s - 0.04)
            pad_e = min(raw_dur, e + 0.06)
            af = [
                f"atempo={speed:.3f}" if abs(speed - 1.0) > 0.005 else "anull",
                "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB",
                "areverse",
                "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB",
                "areverse",
            ]
            run_ffmpeg(["-ss", f"{pad_s:.4f}", "-to", f"{pad_e:.4f}", "-i", str(norm_wav), "-af", ",".join(af), "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(seg_wav)])
            dur = get_duration(seg_wav)
            if dur < 0.25:
                run_ffmpeg(["-ss", f"{pad_s:.4f}", "-to", f"{pad_e:.4f}", "-i", str(norm_wav), "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(seg_wav)])
                dur = get_duration(seg_wav)

            processed_wavs.append(seg_wav)
            start_t = cursor
            end_t = cursor + dur
            is_last = idx == len(mapped)
            clip_end = end_t if is_last else end_t + gap_sec
            timings.append({
                "index": idx, "start": round(start_t, 4), "end": round(end_t, 4), "duration": round(dur, 4),
                "clip_start": round(start_t, 4), "clip_end": round(clip_end, 4), "clip_duration": round(clip_end - start_t, 4), "text": text,
            })
            cursor = end_t
            if gap_sec > 0 and not is_last:
                processed_wavs.append(gap_wav)
                cursor += gap_sec

        concat_list = tmp / "concat.txt"
        concat_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in processed_wavs), encoding="utf-8")
        merged_wav = tmp / "merged.wav"
        run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(concat_list), "-c:a", "pcm_s16le", str(merged_wav)])

        out_mp3 = out_dir / "voiceover.mp3"
        run_ffmpeg(["-i", str(merged_wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3)])

        out_srt = out_dir / "subtitles.srt"
        out_srt.write_text("\n".join(f"{it['index']}\n{format_srt_time(it['start'])} --> {format_srt_time(it['end'])}\n{it['text']}\n" for it in timings), encoding="utf-8")

        final_dur = get_duration(out_mp3)
        if timings and final_dur > timings[-1]["clip_start"]:
            timings[-1]["clip_end"] = round(final_dur, 4)
            timings[-1]["clip_duration"] = round(final_dur - timings[-1]["clip_start"], 4)

        out_json = out_dir / "timings.json"
        out_json.write_text(
            json.dumps({"total_duration": round(final_dur, 4), "voice": source_label, "rate": f"{speed:.2f}x", "gap_sec": gap_sec, "line_count": len(timings), "lines": timings}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"Aligned natural voiceover ({final_dur:.2f}s) -> {out_mp3}")
        return out_mp3, out_srt, out_json, final_dur


def main():
    parser = argparse.ArgumentParser(description="Align natural voiceover WAV/MP3 to voiceover_script.txt")
    parser.add_argument("episode_dir", type=Path, help="Episode directory")
    parser.add_argument("audio_file", type=Path, help="Raw natural voiceover WAV/MP3")
    parser.add_argument("--speed", type=float, default=1.18, help="Speed multiplier (default 1.18x for crisp Shorts pacing)")
    parser.add_argument("--gap", type=float, default=0.11, help="Inter-line pause (seconds)")
    args = parser.parse_args()
    align_and_export(args.episode_dir.resolve(), args.audio_file.resolve(), gap_sec=args.gap, speed=args.speed)


if __name__ == "__main__":
    main()
