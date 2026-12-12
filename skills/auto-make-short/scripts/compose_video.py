"""
FFmpeg Master Video & Audio Compositor — combines per-shot moving videos, transparent RGBA overlays,
voiceover (or Flow native audio), Flow ambient SFX (-18 dB), BGM (-24 dB), and transition SFX (-14 dB)
into a broadcast-ready 1080x1920 MP4 + publishing_pack.md + Content_Tracker.csv update.

Usage:
    python compose_video.py ./03_EPISODES/EP01_Topic --workspace .
"""
import argparse
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from _common import SCRIPTS_DIR, load_config, resolve_workspace
from credit_guard import get_episode_credits
from log_episode import infer_clip_format, upsert_from_episode_dir

BGM_MOOD_MAP = {
    "tech": "04_SHARED_ASSETS/BGM/tech_pulse_default.wav",
    "exciting": "04_SHARED_ASSETS/BGM/exciting_action.wav",
    "action": "04_SHARED_ASSETS/BGM/exciting_action.wav",
    "fun": "04_SHARED_ASSETS/BGM/tiktok_upbeat_fun.wav",
    "upbeat": "04_SHARED_ASSETS/BGM/tiktok_upbeat_fun.wav",
    "tiktok": "04_SHARED_ASSETS/BGM/tiktok_upbeat_fun.wav",
    "calm": "04_SHARED_ASSETS/BGM/calm_ambient.wav",
    "chill": "04_SHARED_ASSETS/BGM/calm_ambient.wav",
    "relax": "04_SHARED_ASSETS/BGM/calm_ambient.wav",
    "mystery": "04_SHARED_ASSETS/BGM/mystery_suspense.wav",
    "suspense": "04_SHARED_ASSETS/BGM/mystery_suspense.wav",
    "dramatic": "04_SHARED_ASSETS/BGM/dramatic_cinematic.wav",
    "cinematic": "04_SHARED_ASSETS/BGM/dramatic_cinematic.wav",
    "happy": "04_SHARED_ASSETS/BGM/happy_lifestyle.wav",
    "lifestyle": "04_SHARED_ASSETS/BGM/happy_lifestyle.wav",
}


def run_ffmpeg(args: list[str]) -> None:
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg error:\nCMD: {' '.join(cmd)}\nSTDERR: {res.stderr}")


def find_shot_asset(footage_dir: Path, idx: int) -> Path:
    stem = f"shot_{idx:02d}"
    for ext in (".mp4", ".mov", ".webm", ".mkv", ".png", ".jpg", ".jpeg", ".webp"):
        p = footage_dir / f"{stem}{ext}"
        if p.exists() and p.stat().st_size > 1024:
            return p
    raise FileNotFoundError(f"Missing visual asset for shot_{idx:02d} in {footage_dir}")


def has_audio_stream(media_path: Path) -> bool:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=codec_type", "-of", "default=noprint_wrappers=1:nokey=1", str(media_path)],
        capture_output=True, text=True,
    )
    return res.returncode == 0 and "audio" in res.stdout


def build_ken_burns_filter(motion: str, frames: int, fps: int, w: int, h: int) -> str:
    m = (motion or "zoom_in").lower()
    pre = "scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,setsar=1"
    f_max = max(1, frames - 1)
    if m == "zoom_out":
        zp = f"zoompan=z='1.12-0.12*(on/{f_max})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps={fps}"
    elif m == "pan_left":
        zp = f"zoompan=z='1.10':x='(iw-iw/zoom)*(1-on/{f_max})':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps={fps}"
    elif m == "pan_right":
        zp = f"zoompan=z='1.10':x='(iw-iw/zoom)*(on/{f_max})':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps={fps}"
    elif m == "pan_up":
        zp = f"zoompan=z='1.10':x='iw/2-(iw/zoom/2)':y='(ih-ih/zoom)*(1-on/{f_max})':d={frames}:s={w}x{h}:fps={fps}"
    elif m == "shake":
        zp = f"zoompan=z='1.08':x='iw/2-(iw/zoom/2)+10*sin(on*1.3)':y='ih/2-(ih/zoom/2)+8*cos(on*1.7)':d={frames}:s={w}x{h}:fps={fps}"
    else:
        zp = f"zoompan=z='1.0+0.12*(on/{f_max})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps={fps}"
    return f"{pre},{zp},format=rgba"


def render_shot_segment(asset_path: Path, overlay_path: Path, duration: float, motion: str, out_mp4: Path, w: int, h: int, fps: int, crf: int) -> None:
    is_video = asset_path.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm")
    frames = max(1, int(round(duration * fps)))
    exact_dur = frames / fps

    if is_video:
        fc = (
            f"[0:v]fps={fps},scale={int(w*1.08)}:{int(h*1.08)}:force_original_aspect_ratio=increase,"
            f"crop={w}:{h},setsar=1,eq=contrast=1.05:saturation=1.08:brightness=0.01,format=rgba[bg];"
            f"[1:v]scale={w}:{h},format=rgba[ov];"
            f"[bg][ov]overlay=0:0:eof_action=repeat,format=yuv420p[v]"
        )
        run_ffmpeg([
            "-stream_loop", "-1", "-i", str(asset_path),
            "-loop", "1", "-i", str(overlay_path),
            "-frames:v", str(frames), "-t", f"{exact_dur:.4f}",
            "-filter_complex", fc, "-map", "[v]", "-an",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", str(crf), "-r", str(fps),
            str(out_mp4),
        ])
    else:
        kb = build_ken_burns_filter(motion, frames, fps, w, h)
        fc = f"[0:v]{kb}[bg];[1:v]scale={w}:{h},format=rgba[ov];[bg][ov]overlay=0:0:eof_action=repeat,format=yuv420p[v]"
        run_ffmpeg([
            "-i", str(asset_path), "-loop", "1", "-i", str(overlay_path),
            "-filter_complex", fc, "-map", "[v]", "-frames:v", str(frames), "-t", f"{exact_dur:.4f}", "-an",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", str(crf), "-r", str(fps),
            str(out_mp4),
        ])


def build_audio_mix(ws: Path, voice_mp3: Path, footage_dir: Path, manifest: dict, timings: list[dict], total_dur: float, cfg: dict, out_audio: Path) -> None:
    audio_mode = (manifest.get("audio_mode") or "voiceover_mix").lower()
    is_tiktok_basket = infer_clip_format(manifest) == "tiktok_affiliate"
    bgm_mood = str(manifest.get("bgm_mood") or "").strip().lower()
    mood_bgm = BGM_MOOD_MAP.get(bgm_mood)
    default_bgm = mood_bgm or ("04_SHARED_ASSETS/BGM/tiktok_upbeat_fun.wav" if is_tiktok_basket else cfg["audio_mix"]["default_bgm"])
    bgm_rel = manifest.get("bgm") or default_bgm
    bgm_path = ws / bgm_rel
    # Auto-synthesize full v2 audio pack if any requested mood BGM or SFX file is missing
    if not bgm_path.exists() or not (ws / "04_SHARED_ASSETS" / "SFX" / "boom_impact.wav").exists():
        subprocess.run([sys.executable, str(SCRIPTS_DIR / "synth_audio_pack.py"), "--workspace", str(ws)], check=False)
    if not bgm_path.exists():
        bgm_path = ws / cfg["audio_mix"]["default_bgm"]
    bgm_db = float(manifest.get("bgm_volume_db", -22.5 if is_tiktok_basket else cfg["audio_mix"]["bgm_volume_db"]))
    sfx_db = float(manifest.get("sfx_volume_db", -11.0 if is_tiktok_basket else cfg["audio_mix"]["sfx_volume_db"]))
    amb_db = float(manifest.get("flow_ambient_volume_db", -14.0 if is_tiktok_basket else cfg["audio_mix"].get("flow_ambient_volume_db", -18.0)))

    inputs, filter_parts, mix_labels, inp_idx = [], [], [], 0
    shots = manifest.get("shots", [])

    if audio_mode == "flow_native":
        for shot, timing in zip(shots, timings):
            asset = find_shot_asset(footage_dir, int(shot["index"]))
            if asset.suffix.lower() not in (".mp4", ".mov", ".mkv", ".webm") or not has_audio_stream(asset):
                continue
            dur = float(timing["clip_duration"])
            delay_ms = max(0, int(round(float(timing["clip_start"]) * 1000)))
            inputs.extend(["-i", str(asset)])
            lbl = f"nat{inp_idx}"
            filter_parts.append(
                f"[{inp_idx}:a]atrim=0:{dur:.4f},asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=stereo,"
                f"loudnorm=I=-14:TP=-1.5:LRA=9,adelay={delay_ms}|{delay_ms}[{lbl}]"
            )
            mix_labels.append(f"[{lbl}]")
            inp_idx += 1
        if not mix_labels and voice_mp3.exists():
            inputs.extend(["-i", str(voice_mp3)])
            filter_parts.append(f"[{inp_idx}:a]aformat=sample_rates=44100:channel_layouts=stereo[vo]")
            mix_labels.append("[vo]")
            inp_idx += 1
    else:
        inputs.extend(["-i", str(voice_mp3)])
        filter_parts.append(f"[{inp_idx}:a]aformat=sample_rates=44100:channel_layouts=stereo[vo]")
        mix_labels.append("[vo]")
        inp_idx += 1

        for shot, timing in zip(shots, timings):
            if shot.get("visual_type") not in ("ai_video", "flow_slice", "library_clip") or not shot.get("keep_ambient_audio", False):
                continue
            asset = find_shot_asset(footage_dir, int(shot["index"]))
            if asset.suffix.lower() not in (".mp4", ".mov", ".mkv", ".webm") or not has_audio_stream(asset):
                continue
            dur = float(timing["clip_duration"])
            delay_ms = max(0, int(round(float(timing["clip_start"]) * 1000)))
            shot_amb_db = float(shot.get("ambient_volume_db", amb_db))
            inputs.extend(["-i", str(asset)])
            lbl = f"amb{inp_idx}"
            filter_parts.append(
                f"[{inp_idx}:a]atrim=0:{dur:.4f},asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=stereo,"
                f"volume={shot_amb_db}dB,afade=t=in:st=0:d=0.15,afade=t=out:st={max(0.0, dur-0.2):.3f}:d=0.18,"
                f"adelay={delay_ms}|{delay_ms}[{lbl}]"
            )
            mix_labels.append(f"[{lbl}]")
            inp_idx += 1

    if bgm_path.exists() and not manifest.get("disable_bgm", False):
        inputs.extend(["-stream_loop", "-1", "-i", str(bgm_path)])
        fade_start = max(0.0, total_dur - 1.2)
        filter_parts.append(
            f"[{inp_idx}:a]atrim=0:{total_dur:.4f},asetpts=PTS-STARTPTS,aformat=sample_rates=44100:channel_layouts=stereo,"
            f"volume={bgm_db}dB,afade=t=in:st=0:d=0.35,afade=t=out:st={fade_start:.3f}:d=1.1[bgm]"
        )
        mix_labels.append("[bgm]")
        inp_idx += 1

    sfx_dir = ws / "04_SHARED_ASSETS" / "SFX"
    for shot, timing in zip(shots, timings):
        sfx_name = (shot.get("sfx") or "none").strip().lower()
        if not sfx_name or sfx_name == "none":
            continue
        sfx_file = sfx_dir / f"{sfx_name}.wav"
        if not sfx_file.exists():
            sfx_file = sfx_dir / f"{sfx_name}.mp3"
        if not sfx_file.exists():
            continue
        delay_ms = max(0, int(round(float(timing["clip_start"]) * 1000)))
        inputs.extend(["-i", str(sfx_file)])
        lbl = f"sfx{inp_idx}"
        filter_parts.append(f"[{inp_idx}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={sfx_db}dB,adelay={delay_ms}|{delay_ms}[{lbl}]")
        mix_labels.append(f"[{lbl}]")
        inp_idx += 1

    if len(mix_labels) == 1:
        fc = ";".join(filter_parts) + f";{mix_labels[0]}alimiter=limit=0.95[aout]"
    else:
        fc = ";".join(filter_parts) + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=longest:dropout_transition=0:normalize=0,atrim=0:{total_dur:.4f},alimiter=limit=0.95[aout]"

    run_ffmpeg([*inputs, "-filter_complex", fc, "-map", "[aout]", "-t", f"{total_dur:.4f}", "-c:a", "aac", "-b:a", cfg["video"]["audio_bitrate"], "-ar", "44100", str(out_audio)])


def write_publishing_pack(ws: Path, ep_dir: Path, manifest: dict, final_mp4: Path, total_dur: float) -> Path:
    pub = manifest.get("publishing") or {}
    clip_format = infer_clip_format(manifest)
    series = manifest.get("series") or {}
    ep_id = manifest.get("episode_id", ep_dir.name)
    cr_used = get_episode_credits(ws, ep_id)
    cr_text = f"`{cr_used} cr`" if cr_used is not None else "*(not recorded yet)*"
    has_ai_media = any((s.get("visual_type") in ("ai_image", "ai_video", "flow_slice", "library_clip")) for s in manifest.get("shots", []))
    ai_note = (
        "**Enable AI disclosure label** (YouTube Altered/Synthetic, TikTok AI-generated, Meta AI Info) — clip includes photorealistic Google Flow AI video shots."
        if has_ai_media
        else "Real footage / screen capture only (double-check before posting)."
    )
    series_line = ""
    if series and (series.get("name") or series.get("part")):
        series_line = f"\n- **Series:** `{series.get('name', '-')}` (Part `{series.get('part', '-')}`) | Continuity Hook: {series.get('continuity_hook', '-')}"
    thumb_path = final_mp4.parent / f"{ep_dir.name}_THUMBNAIL.jpg"
    content = f"""# Publishing Pack — {ep_id}

- **Final MP4:** `{final_mp4}`
- **Thumbnail (9:16):** `{thumb_path}`
- **Duration:** `{total_dur:.2f}s` (`1080×1920`, H.264, `yuv420p`, AAC, watermark-free)
- **Clip Format:** `{clip_format}` | **Credit Profile:** `{manifest.get('credit_profile', 'eco')}` | **Flow Credits:** {cr_text}
- **Pillar:** `{manifest.get('pillar', '')}`{series_line}
- **Summary Note:** {manifest.get('summary_note', '-')}
- **AI Disclosure:** {ai_note}

---

## 1. YouTube Shorts
- **Title:** `{pub.get('yt_title', manifest.get('title', '') + ' #shorts')}`
- **Alt Title:** `{pub.get('yt_title_alt', '')}`
- **Description:**
  > {pub.get('yt_description') or pub.get('tiktok_caption') or manifest.get('title', '')}
- **Tags:** `{', '.join(pub.get('yt_tags') or []) or '(auto-extracted from hashtags)'}`
- **Category / Default Privacy:** `{pub.get('yt_category_id', '28')}` / `{pub.get('yt_privacy', 'public')}`
- **Pinned / First Comment:**
  > {pub.get('yt_pinned_comment', '')}

## 2. TikTok & Affiliate Pack
- **Caption:**
  > {pub.get('tiktok_caption', '')}
- **Pinned Comment:**
  > {pub.get('tiktok_pinned_comment', '')}
- **Affiliate Product:** `{pub.get('affiliate_product', '-')}`
- **Product Link (URL):** {pub.get('affiliate_url') or '-'}
- **Price / Promo:** `{pub.get('affiliate_price', '-')}`
- **Key Selling Point (USP):** {pub.get('affiliate_usp', '-')}
- **Shop Search:** `{pub.get('affiliate_search', '-')}`
"""
    out = ep_dir / "publishing_pack.md"
    out.write_text(content, encoding="utf-8")
    return out


def update_tracker_csv(ws: Path, manifest: dict, total_dur: float) -> None:
    csv_path = ws / "01_BRANDING_AND_PLAN" / "Content_Tracker.csv"
    ep_id = manifest.get("episode_id", "")
    if not csv_path.exists() or not ep_id:
        return
    rows = list(csv.DictReader(csv_path.open("r", encoding="utf-8-sig", newline="")))
    fieldnames = list(rows[0].keys()) if rows else [
        "Episode_ID", "Title", "Pillar", "Status", "Target_Duration_Sec", "Reference_URL", "Affiliate_Product",
        "Publish_Date", "YT_Views_48h", "YT_Stay_To_Watch_Pct", "YT_AVD_Pct", "TT_Views_48h", "TT_Saves",
        "TT_Shares", "TT_Orders", "Diagnosis_Notes",
    ]
    found = False
    for row in rows:
        if row.get("Episode_ID") == ep_id:
            row["Status"] = "Rendered_Pending_QA"
            row["Target_Duration_Sec"] = str(round(total_dur))
            found = True
            break
    if not found:
        pub = manifest.get("publishing") or {}
        new_row = {k: "" for k in fieldnames}
        new_row.update({
            "Episode_ID": ep_id, "Title": manifest.get("title", ""), "Pillar": manifest.get("pillar", ""),
            "Status": "Rendered_Pending_QA", "Target_Duration_Sec": str(round(total_dur)),
            "Reference_URL": manifest.get("reference_url", ""), "Affiliate_Product": pub.get("affiliate_product", ""),
            "Diagnosis_Notes": "Auto-generated by auto-make-short",
        })
        rows.append(new_row)
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Compose 1080x1920 MP4 + audio mix + publishing pack")
    parser.add_argument("episode_dir", type=Path, help="Episode directory")
    parser.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    args = parser.parse_args()

    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    cfg = load_config(ws)
    manifest = json.loads((ep_dir / "manifest.json").read_text(encoding="utf-8"))
    timings_data = json.loads((ep_dir / "02_audio_and_srt" / "timings.json").read_text(encoding="utf-8"))

    w, h, fps, crf = int(cfg["video"]["width"]), int(cfg["video"]["height"]), int(cfg["video"]["fps"]), int(cfg["video"]["crf"])
    footage_dir, overlay_dir = ep_dir / "01_raw_footage", ep_dir / "03_overlays"
    voice_mp3 = ep_dir / "02_audio_and_srt" / "voiceover.mp3"
    shots, lines = manifest.get("shots", []), timings_data.get("lines", [])
    total_dur = float(timings_data["total_duration"])

    export_sub = "TikTok_Basket" if infer_clip_format(manifest) == "tiktok_affiliate" else "To_Publish"
    export_dir = ws / "05_EXPORTS_READY" / export_sub
    export_dir.mkdir(parents=True, exist_ok=True)
    final_mp4 = export_dir / f"{ep_dir.name}_FINAL.mp4"

    print(f"Composing {ep_dir.name} ({len(lines)} shots, {total_dur:.2f}s)...")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        seg_files = []
        for shot, timing in zip(shots, lines):
            idx = int(shot["index"])
            asset = find_shot_asset(footage_dir, idx)
            overlay = overlay_dir / f"overlay_{idx:02d}.png"
            seg_mp4 = tmp / f"seg_{idx:02d}.mp4"
            render_shot_segment(asset, overlay, float(timing["clip_duration"]), shot.get("motion", "zoom_in"), seg_mp4, w, h, fps, crf)
            seg_files.append(seg_mp4)

        concat_txt = tmp / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_files), encoding="utf-8")
        merged_video = tmp / "video_only.mp4"
        run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(merged_video)])

        mixed_audio = tmp / "mixed_audio.m4a"
        build_audio_mix(ws, voice_mp3, footage_dir, manifest, lines, total_dur, cfg, mixed_audio)
        run_ffmpeg(["-i", str(merged_video), "-i", str(mixed_audio), "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", "-shortest", str(final_mp4)])

    pub_path = write_publishing_pack(ws, ep_dir, manifest, final_mp4, total_dur)
    update_tracker_csv(ws, manifest, total_dur)
    log_path = upsert_from_episode_dir(ws, ep_dir, status_override="Rendered_Pending_QA")
    print(f"Rendered: {final_mp4} ({final_mp4.stat().st_size / (1024*1024):.2f} MB) | Pack: {pub_path} | Log: {log_path}")


if __name__ == "__main__":
    main()
