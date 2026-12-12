r"""
Multi-engine voiceover builder supporting:
1. --import-audio <file.wav>  (Google AI Studio / human mic -> align_voice_audio.py)
2. --engine gemini            (Free-tier Gemini 2.5 Flash Preview TTS REST API via GEMINI_API_KEY or config.json)
3. --engine edge              (Keyless fallback via edge-tts)

Note: For zero-API-key natural voices with Google Flow, prefer flow_voice_preview + stitch_flow_voices.py.

Usage:
    python generate_voice_srt.py ./03_EPISODES/EP01_Topic/voiceover_script.txt --engine auto
"""
import argparse
import asyncio
import base64
import json
import os
import subprocess
import tempfile
import wave
from pathlib import Path

import requests

from _common import load_config, resolve_workspace
from align_voice_audio import align_and_export

VOICE_MAP = {
    "male": "th-TH-NiwatNeural",
    "female": "th-TH-PremwadeeNeural",
}


def format_srt_time(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(ms_total, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def get_duration(audio_path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


def run_ffmpeg(args: list[str]) -> None:
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args], check=True)


def synthesize_gemini_tts_api(script_path: Path, cfg: dict, voice_override: str | None = None) -> Path:
    vcfg = cfg.get("voice", {})
    api_key = os.environ.get("GEMINI_API_KEY") or vcfg.get("gemini_api_key", "").strip()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY not configured. Get a free key at https://aistudio.google.com/apikey, "
            "set GEMINI_API_KEY or voice.gemini_api_key in config.json, or use flow_voice_preview + stitch_flow_voices.py."
        )

    model = vcfg.get("gemini_model", "gemini-2.5-flash-preview-tts")
    voice_name = voice_override or vcfg.get("gemini_voice", "Puck")
    style = vcfg.get("gemini_style_prompt", "Speak naturally in an energetic creator storytelling style:")

    lines = [
        ln.strip()
        for ln in script_path.read_text(encoding="utf-8-sig").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": f"{style}:\n\n" + "\n".join(lines)}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice_name}}},
        },
    }

    print(f"Calling Gemini Native TTS ({model}, voice={voice_name})...")
    resp = None
    for attempt in range(2):
        try:
            resp = requests.post(url, json=payload, timeout=180)
            break
        except requests.exceptions.Timeout:
            if attempt == 0:
                print("  [RETRY] Gemini TTS timed out; retrying once...")
                continue
            raise
    if resp.status_code != 200:
        raise RuntimeError(f"Gemini TTS API error ({resp.status_code}): {resp.text[:500]}")

    parts = resp.json()["candidates"][0]["content"]["parts"]
    inline = next((p["inlineData"] for p in parts if "inlineData" in p), None)
    if not inline:
        raise RuntimeError("No audio inlineData returned from Gemini TTS")

    raw_wav = script_path.parent / "02_audio_and_srt" / "raw_source.wav"
    raw_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(24000)
        wf.writeframes(base64.b64decode(inline["data"]))
    return raw_wav


async def build_edge_tts(script_path: Path, out_dir: Path, voice_name: str, rate: str, gap_sec: float, keep_silence: bool) -> float:
    """Synthesize smooth UNBROKEN continuous edge-tts narration (zero per-line chopping)
    and align visual/subtitle cuts strictly to natural breath pauses via align_voice_audio.py.
    Falls back cleanly to soft-faded per-line stitch only if single-pass synthesis fails."""
    import edge_tts

    raw_lines = [
        line.strip()
        for line in script_path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    out_dir.mkdir(parents=True, exist_ok=True)
    ep_dir = script_path.parent
    raw_mp3_full = out_dir / "raw_source.mp3"

    # Primary: single unbroken reading so Thai intonation, tone flow, and endings stay 100% smooth
    try:
        full_text = "\n".join(raw_lines)
        await edge_tts.Communicate(text=full_text, voice=voice_name, rate=rate).save(str(raw_mp3_full))
        if raw_mp3_full.exists() and raw_mp3_full.stat().st_size > 2048:
            _, _, _, final_dur = align_and_export(
                ep_dir,
                raw_mp3_full,
                gap_sec=gap_sec,
                speed=1.0,  # rate is already applied natively by edge-tts
                source_label=f"edge-tts-continuous:{voice_name}({rate})",
                continuous=True,
            )
            return final_dur
    except Exception as exc:
        print(f"  [WARN] Continuous edge-tts single-pass failed ({exc}); using smooth faded line stitch fallback.")

    out_mp3 = out_dir / "voiceover.mp3"
    out_srt = out_dir / "subtitles.srt"
    out_json = out_dir / "timings.json"

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        gap_wav = tmp_path / "gap.wav"
        if gap_sec > 0:
            run_ffmpeg(["-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{gap_sec:.3f}", str(gap_wav)])

        processed_wavs, timings, cursor = [], [], 0.0
        for idx, line in enumerate(raw_lines, start=1):
            raw_mp3 = tmp_path / f"line_{idx:02d}_raw.mp3"
            trim_wav = tmp_path / f"line_{idx:02d}_trim.wav"
            clean_wav = tmp_path / f"line_{idx:02d}.wav"
            await edge_tts.Communicate(text=line, voice=voice_name, rate=rate).save(str(raw_mp3))
            # Gentle outer-edge-only trim (-48dB, NEVER mid-sentence stop_periods=-1) + micro-fades
            af = (
                "aformat=sample_rates=44100:channel_layouts=mono"
                if keep_silence
                else "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-48dB,areverse,silenceremove=start_periods=1:start_duration=0.02:start_threshold=-48dB,areverse,apad=pad_dur=0.04,aformat=sample_rates=44100:channel_layouts=mono"
            )
            run_ffmpeg(["-i", str(raw_mp3), "-af", af, str(trim_wav)])
            dur = get_duration(trim_wav)
            if dur < 0.15:
                run_ffmpeg(["-i", str(raw_mp3), "-ar", "44100", "-ac", "1", str(trim_wav)])
                dur = get_duration(trim_wav)
            fade_out_st = max(0.0, dur - 0.025)
            run_ffmpeg(["-i", str(trim_wav), "-af", f"afade=t=in:st=0:d=0.012,afade=t=out:st={fade_out_st:.4f}:d=0.025", str(clean_wav)])

            start_t, end_t = cursor, cursor + dur
            is_last = idx == len(raw_lines)
            clip_end = end_t if is_last else (end_t + gap_sec)
            processed_wavs.append(clean_wav)
            timings.append({
                "index": idx, "start": round(start_t, 4), "end": round(end_t, 4), "duration": round(dur, 4),
                "clip_start": round(start_t, 4), "clip_end": round(clip_end, 4), "clip_duration": round(clip_end - start_t, 4), "text": line,
            })
            cursor = end_t
            if gap_sec > 0 and not is_last:
                processed_wavs.append(gap_wav)
                cursor += gap_sec

        concat_list = tmp_path / "concat.txt"
        concat_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in processed_wavs), encoding="utf-8")
        merged_wav = tmp_path / "merged.wav"
        run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(concat_list), "-c:a", "pcm_s16le", str(merged_wav)])
        run_ffmpeg(["-i", str(merged_wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-c:a", "libmp3lame", "-b:a", "192k", str(out_mp3)])

        out_srt.write_text("\n".join(f"{it['index']}\n{format_srt_time(it['start'])} --> {format_srt_time(it['end'])}\n{it['text']}\n" for it in timings), encoding="utf-8")
        final_dur = get_duration(out_mp3)
        if timings and final_dur > timings[-1]["clip_start"]:
            timings[-1]["clip_end"] = round(final_dur, 4)
            timings[-1]["clip_duration"] = round(final_dur - timings[-1]["clip_start"], 4)
        out_json.write_text(
            json.dumps({"total_duration": round(final_dur, 4), "voice": voice_name, "mode": "edge_smooth_faded", "rate": rate, "gap_sec": gap_sec, "line_count": len(timings), "lines": timings}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return final_dur


def main():
    parser = argparse.ArgumentParser(description="Build voiceover.mp3 + subtitles.srt + timings.json")
    parser.add_argument("script", type=Path, help="Path to voiceover_script.txt")
    parser.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    parser.add_argument("--engine", default="auto", choices=["auto", "gemini", "edge"], help="Voice engine")
    parser.add_argument("--import-audio", type=Path, default=None, help="Import WAV/MP3 from Google AI Studio or mic")
    parser.add_argument("--voice", default=None, help="Voice name override")
    parser.add_argument("--rate", default="+10%", help="edge-tts rate")
    parser.add_argument("--speed", type=float, default=None, help="Speed multiplier for imported/Gemini audio (default from config.json align_speed=1.20)")
    parser.add_argument("--gap", type=float, default=0.11, help="Inter-line gap (seconds)")
    parser.add_argument("--keep-silence", action="store_true", help="Do not trim silence (edge-tts)")
    args = parser.parse_args()

    script_path = args.script.resolve()
    ep_dir = script_path.parent
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    cfg = load_config(ws)
    speed_val = args.speed if args.speed is not None else float(cfg.get("voice", {}).get("align_speed", 1.20))

    if args.import_audio:
        align_and_export(ep_dir, args.import_audio.resolve(), gap_sec=args.gap, speed=speed_val, source_label="imported-wav")
        return

    has_gemini_key = bool(os.environ.get("GEMINI_API_KEY") or cfg.get("voice", {}).get("gemini_api_key", "").strip())
    if args.engine == "gemini" or (args.engine == "auto" and has_gemini_key):
        raw_wav = synthesize_gemini_tts_api(script_path, cfg, voice_override=args.voice)
        align_and_export(ep_dir, raw_wav, gap_sec=args.gap, speed=speed_val, source_label=f"gemini-tts:{args.voice or cfg.get('voice', {}).get('gemini_voice', 'Puck')}")
        return

    existing_raw = ep_dir / "02_audio_and_srt" / "raw_source.wav"
    if args.engine == "auto" and existing_raw.exists():
        align_and_export(ep_dir, existing_raw, gap_sec=args.gap, speed=speed_val, source_label="raw-source-wav")
        return

    voice_name = VOICE_MAP.get((args.voice or "male").lower(), args.voice or "th-TH-NiwatNeural")
    dur = asyncio.run(build_edge_tts(script_path, ep_dir / "02_audio_and_srt", voice_name, args.rate, args.gap, args.keep_silence))
    print(f"edge-tts voiceover complete ({dur:.2f}s)")


if __name__ == "__main__":
    main()
