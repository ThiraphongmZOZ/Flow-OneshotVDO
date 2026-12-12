"""
Loudness-normalize (-14 LUFS) and align a single-track natural voiceover file
(e.g., from Gemini 2.5 Flash TTS, Google AI Studio, or human microphone) against voiceover_script.txt
using global Dynamic Programming (weighting real inter-line pause lengths + spoken character ratios)
to produce voiceover.mp3, subtitles.srt, and timings.json.

By default uses UNBROKEN CONTINUOUS AUDIO MODE (zero mid-track chopping or aggressive silenceremove)
so Thai final consonants, breath tails, and intonation flow 100% smoothly across every scene cut.

Usage:
    python align_voice_audio.py ./03_EPISODES/EP01_Topic ./raw_voice.wav --speed 1.20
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


def detect_speech_chunks(
    wav_path: Path, total_dur: float, noise_db: str = "-34dB", min_silence: float = 0.14
) -> tuple[list[tuple[float, float]], list[float]]:
    """Return (speech_chunks, gap_after_each_chunk) so DP prefers cutting visuals at real sentence pauses."""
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
    """Globally optimal DP mapping of N script lines onto M speech chunks."""
    n_lines, n_chunks = len(lines), len(chunk_durs)
    gaps = gaps_after if (gaps_after and len(gaps_after) == n_chunks) else [0.0] * n_chunks
    weights = [spoken_weight(l) for l in lines]
    total_w = sum(weights)

    if n_chunks >= n_lines:
        speech_prefix = [0.0]
        for s, e in chunk_durs:
            speech_prefix.append(speech_prefix[-1] + max(0.05, e - s))
        total_speech = max(0.5, speech_prefix[-1])
        expected = [total_speech * (w / total_w) for w in weights]

        INF = 1e18
        dp = [[INF] * (n_chunks + 1) for _ in range(n_lines + 1)]
        parent = [[-1] * (n_chunks + 1) for _ in range(n_lines + 1)]
        dp[0][0] = 0.0

        for i in range(1, n_lines + 1):
            exp_d = max(0.4, expected[i - 1])
            min_j = i
            max_j = n_chunks - (n_lines - i)
            for j in range(min_j, max_j + 1):
                pause_bonus = 0.0 if i == n_lines else min(gaps[j - 1], 0.70) * 1.15
                best_cost = INF
                best_k = -1
                for k in range(i - 1, j):
                    if dp[i - 1][k] >= INF * 0.5:
                        continue
                    seg_speech = speech_prefix[j] - speech_prefix[k]
                    seg_span = chunk_durs[j - 1][1] - chunk_durs[k][0]
                    ratio_err = ((seg_speech - exp_d) / exp_d) ** 2
                    span_err = 0.35 * ((seg_span - exp_d) / exp_d) ** 2
                    cost = dp[i - 1][k] + ratio_err + span_err - pause_bonus
                    if cost < best_cost:
                        best_cost = cost
                        best_k = k
                dp[i][j] = best_cost
                parent[i][j] = best_k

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
    speed: float = 1.20,
    source_label: str = "imported-natural-voice",
    continuous: bool = True,
) -> tuple[Path, Path, Path, float]:
    """Export broadcast-smooth voiceover.mp3 + subtitles.srt + timings.json.
    When continuous=True (default), keeps the entire voice track 100% unbroken with zero mid-track chops,
    aligning visual/subtitle cuts strictly to the midpoint of each natural inter-sentence silence gap."""
    script_path = episode_dir / "voiceover_script.txt"
    lines = [
        ln.strip()
        for ln in script_path.read_text(encoding="utf-8-sig").splitlines()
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
        # Try progressively higher silence threshold if any mapped line stays overly long (e.g. soft Gemini breath)
        best_mapped = None
        for db, min_s in [("-34dB", 0.14), ("-30dB", 0.12), ("-28dB", 0.10)]:
            chunks, gaps_after = detect_speech_chunks(norm_wav, raw_dur, noise_db=db, min_silence=min_s)
            if len(chunks) < len(lines) and best_mapped is not None:
                continue
            cand = map_lines_to_chunks(lines, chunks, gaps_after)
            max_play_dur = max(((e - s) / max(0.5, speed)) for s, e, _ in cand)
            min_play_dur = min(((e - s) / max(0.5, speed)) for s, e, _ in cand)
            if best_mapped is None or max_play_dur < best_mapped[0]:
                best_mapped = (max_play_dur, min_play_dur, cand)
            if len(chunks) >= len(lines) and max_play_dur <= 5.8 and min_play_dur >= 1.8:
                break
        mapped = best_mapped[2]

        out_mp3 = out_dir / "voiceover.mp3"
        out_srt = out_dir / "subtitles.srt"
        out_json = out_dir / "timings.json"

        # Continuous unbroken audio mode (ZERO clipped endings or splice clicks!)
        trim_start = max(0.0, mapped[0][0] - 0.06)
        trim_end = min(raw_dur, mapped[-1][1] + 0.18)
        trimmed_span = max(0.5, trim_end - trim_start)

        af_chain = []
        if abs(speed - 1.0) > 0.005:
            af_chain.append(f"atempo={speed:.4f}")
        af_chain.extend([
            "afade=t=in:st=0:d=0.015",
            f"afade=t=out:st={max(0.0, (trimmed_span / speed) - 0.04):.4f}:d=0.04",
            "loudnorm=I=-14:TP=-1.5:LRA=9",
        ])

        run_ffmpeg([
            "-ss", f"{trim_start:.4f}",
            "-to", f"{trim_end:.4f}",
            "-i", str(norm_wav),
            "-af", ",".join(af_chain),
            "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "192k",
            str(out_mp3),
        ])

        final_dur = get_duration(out_mp3)
        scale = final_dur / trimmed_span

        # Place visual/subtitle boundaries strictly at the exact midpoint of each natural pause gap
        boundaries = [0.0]
        for i in range(len(mapped) - 1):
            mid_raw = 0.5 * (mapped[i][1] + mapped[i + 1][0])
            boundaries.append(max(boundaries[-1] + 0.3, min(final_dur - 0.3, (mid_raw - trim_start) * scale)))
        boundaries.append(final_dur)

        timings: list[dict] = []
        for idx, ((s_raw, e_raw, text)) in enumerate(mapped, start=1):
            c_start = round(boundaries[idx - 1], 4)
            c_end = round(boundaries[idx], 4)
            # Keep subtitle active smoothly across the spoken span inside [c_start, c_end]
            s_t = round(max(c_start, min(c_end - 0.1, (s_raw - trim_start) * scale)), 4)
            e_t = round(max(s_t + 0.1, min(c_end, (e_raw - trim_start) * scale + 0.08)), 4)
            timings.append({
                "index": idx,
                "start": s_t,
                "end": e_t,
                "duration": round(e_t - s_t, 4),
                "clip_start": c_start,
                "clip_end": c_end,
                "clip_duration": round(c_end - c_start, 4),
                "text": text,
            })

        out_srt.write_text(
            "\n".join(f"{it['index']}\n{format_srt_time(it['start'])} --> {format_srt_time(it['end'])}\n{it['text']}\n" for it in timings),
            encoding="utf-8",
        )
        out_json.write_text(
            json.dumps(
                {
                    "total_duration": round(final_dur, 4),
                    "voice": source_label,
                    "mode": "continuous_unbroken",
                    "rate": f"{speed:.2f}x",
                    "gap_sec": gap_sec,
                    "line_count": len(timings),
                    "lines": timings,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"Aligned continuous natural voiceover ({final_dur:.2f}s, 0 chops) -> {out_mp3}")
        return out_mp3, out_srt, out_json, final_dur


def main():
    parser = argparse.ArgumentParser(description="Align natural voiceover WAV/MP3 continuously to voiceover_script.txt")
    parser.add_argument("episode_dir", type=Path, help="Episode directory")
    parser.add_argument("audio_file", type=Path, help="Raw natural voiceover WAV/MP3")
    parser.add_argument("--speed", type=float, default=1.20, help="Speed multiplier (default 1.20x for crisp smooth Shorts pacing)")
    parser.add_argument("--gap", type=float, default=0.11, help="Metadata gap hint (unused in continuous mode)")
    args = parser.parse_args()
    align_and_export(args.episode_dir.resolve(), args.audio_file.resolve(), gap_sec=args.gap, speed=args.speed)


if __name__ == "__main__":
    main()
