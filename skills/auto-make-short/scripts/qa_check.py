"""
Automated Quality Gate Validator & 6-Frame Safe Zone Contact Sheet Builder.
Checks resolution, codec, loudness, shot pacing, black frames, and moving-video requirement,
then generates qa_contact_sheet.png for direct visual QA inspection.

Usage:
    python qa_check.py ./03_EPISODES/EP01_Topic --workspace .
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw

from _common import load_config, load_ui_font, resolve_workspace


def probe_video(mp4_path: Path) -> dict:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(mp4_path)],
        capture_output=True, text=True, check=True,
    )
    return json.loads(res.stdout)


def check_audio_levels(mp4_path: Path) -> tuple[float | None, float | None]:
    res = subprocess.run(["ffmpeg", "-i", str(mp4_path), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    mean_m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", res.stderr)
    max_m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", res.stderr)
    return (float(mean_m.group(1)) if mean_m else None, float(max_m.group(1)) if max_m else None)


def detect_black_segments(mp4_path: Path) -> list[str]:
    res = subprocess.run(["ffmpeg", "-i", str(mp4_path), "-vf", "blackdetect=d=0.4:pix_th=0.10", "-an", "-f", "null", "-"], capture_output=True, text=True)
    return re.findall(r"black_start:[\d.]+\s+black_end:[\d.]+\s+black_duration:[\d.]+", res.stderr)


def draw_safe_zone_guides(img: Image.Image) -> Image.Image:
    w, h = img.size
    sx, sy = w / 1080.0, h / 1920.0
    out = img.convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # Symmetric centered Safe Zone clearing top bar (220px), bottom captions (430px), and right-side icons (120px)
    top_y, bot_y, left_x, right_x = int(220 * sy), int(1490 * sy), int(120 * sx), int(960 * sx)
    d.rectangle([0, 0, w, top_y], fill=(220, 38, 38, 42))
    d.rectangle([0, bot_y, w, h], fill=(220, 38, 38, 52))
    d.rectangle([right_x, int(880 * sy), w, bot_y], fill=(220, 38, 38, 42))
    d.rectangle([left_x, top_y, right_x, bot_y], outline=(16, 185, 129, 230), width=3)
    return Image.alpha_composite(out, ov).convert("RGB")


def build_contact_sheet(mp4_path: Path, duration: float, out_png: Path, num_frames: int = 6) -> Path:
    timestamps = [min(duration - 0.25, max(0.35, duration * frac)) for frac in (0.03, 0.20, 0.40, 0.60, 0.80, 0.94)][:num_frames]
    thumb_w, thumb_h, cols, rows, pad = 360, 640, 3, 2, 16
    sheet = Image.new("RGB", (cols * thumb_w + (cols + 1) * pad, rows * thumb_h + (rows + 1) * pad + 54), (15, 23, 42))
    draw = ImageDraw.Draw(sheet)
    font_head, font_tag = load_ui_font(22), load_ui_font(18)

    draw.text((pad, 14), f"QA CONTACT SHEET: {mp4_path.name} ({duration:.2f}s) | Green = Safe Zone, Red = YT/TikTok UI", fill=(248, 250, 252), font=font_head)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for i, ts in enumerate(timestamps):
            frame_png = tmp / f"f_{i}.png"
            subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{ts:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(frame_png)], check=True)
            im = draw_safe_zone_guides(Image.open(frame_png).resize((thumb_w, thumb_h), Image.Resampling.LANCZOS))
            r, c = divmod(i, cols)
            x, y = pad + c * (thumb_w + pad), 54 + pad + r * (thumb_h + pad)
            sheet.paste(im, (x, y))
            draw.rectangle([x + 8, y + 8, x + 138, y + 36], fill=(15, 23, 42))
            draw.text((x + 14, y + 11), f"t = {ts:05.2f}s", fill=(250, 204, 21), font=font_tag)

    sheet.save(out_png, "PNG")
    return out_png


def build_all_shots_sheet(mp4_path: Path, timings_lines: list[dict], out_png: Path) -> Path | None:
    """Build a grid showing the exact midpoint of EVERY shot (1..N) in the final 9:16 video
    so visual QA catches watermarks, baked English text, or off-center crops on every single shot."""
    if not timings_lines:
        return None
    n = len(timings_lines)
    cols = min(5, max(1, n))
    rows = (n + cols - 1) // cols
    tw, th, pad = 270, 480, 10
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad + 44), (15, 23, 42))
    draw = ImageDraw.Draw(sheet)
    font_head, font_tag = load_ui_font(18), load_ui_font(16)
    draw.text((pad, 11), f"ALL-SHOT AUDIT ({n} shots): Check every shot for watermarks, text clashes & framing", fill=(248, 250, 252), font=font_head)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for i, line in enumerate(timings_lines):
            c_start = float(line.get("clip_start", line.get("start", 0.0)))
            c_end = float(line.get("clip_end", line.get("end", c_start + 1.0)))
            mid = max(0.1, 0.5 * (c_start + c_end))
            frame_png = tmp / f"s_{i+1:02d}.png"
            subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{mid:.3f}", "-i", str(mp4_path), "-frames:v", "1", str(frame_png)], check=True)
            im = Image.open(frame_png).resize((tw, th), Image.Resampling.LANCZOS)
            r, c = divmod(i, cols)
            x, y = pad + c * (tw + pad), 44 + pad + r * (th + pad)
            sheet.paste(im, (x, y))
            draw.rectangle([x + 6, y + 6, x + 150, y + 30], fill=(15, 23, 42))
            draw.text((x + 12, y + 8), f"S{i+1:02d} @ {mid:04.1f}s", fill=(250, 204, 21), font=font_tag)
    sheet.save(out_png, "PNG")
    return out_png


def check_outro_engagement(ep_dir: Path, is_tiktok_basket: bool) -> dict:
    """Check whether the final spoken line ends with a follow prompt & comment/question CTA."""
    script_path = ep_dir / "voiceover_script.txt"
    if not script_path.exists():
        return {"checked": False, "passed": True, "warning": ""}
    lines = [ln.strip() for ln in script_path.read_text(encoding="utf-8-sig").splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if not lines:
        return {"checked": False, "passed": True, "warning": ""}
    last_line = lines[-1]
    if is_tiktok_basket:
        return {"checked": True, "passed": True, "last_line": last_line, "warning": ""}
    q_markers = ("?", "ไหม", "มั้ย", "หรือเปล่า", "แบบไหน", "ยังไง", "อย่างไร", "เคย", "คอมเมนต์", "เม้นต์", "เม้น", "บอกกัน", "แชร์", "คิดเห็น", "comment", "share")
    follow_markers = ("ติดตาม", "ซับ", "ฟอล", "follow", "subscribe")
    has_q = any(m in last_line.lower() for m in q_markers)
    has_follow = any(m in last_line.lower() for m in follow_markers)
    warn_parts = []
    if not has_q:
        warn_parts.append("Final line lacks a thought-provoking question or comment prompt")
    if not has_follow:
        warn_parts.append("Final line lacks a Follow/Subscribe cue (e.g. กดติดตาม)")
    return {
        "checked": True,
        "passed": len(warn_parts) == 0,
        "has_question_or_comment_cta": has_q,
        "has_follow_cta": has_follow,
        "last_line": last_line,
        "warning": "; ".join(warn_parts),
    }


def main():
    parser = argparse.ArgumentParser(description="Run Quality Gate technical check and build 6-frame QA contact sheet")
    parser.add_argument("episode_dir", type=Path, help="Episode directory")
    parser.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    args = parser.parse_args()

    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    cfg = load_config(ws)
    qa_cfg = cfg["qa_loop"]

    manifest_path = ep_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    clip_format = str(manifest.get("clip_format", "short_standard")).strip().lower()
    is_tiktok_basket = clip_format == "tiktok_affiliate"

    export_sub = "TikTok_Basket" if is_tiktok_basket else "To_Publish"
    mp4_path = ws / "05_EXPORTS_READY" / export_sub / f"{ep_dir.name}_FINAL.mp4"
    if not mp4_path.exists():
        alt = ws / "05_EXPORTS_READY" / "To_Publish" / f"{ep_dir.name}_FINAL.mp4"
        if alt.exists():
            mp4_path = alt
    if not mp4_path.exists():
        print(f"[FAIL] Video not found: {mp4_path}")
        sys.exit(1)

    probe = probe_video(mp4_path)
    v_streams = [s for s in probe.get("streams", []) if s.get("codec_type") == "video"]
    a_streams = [s for s in probe.get("streams", []) if s.get("codec_type") == "audio"]
    duration = float(probe.get("format", {}).get("duration", 0.0))

    issues, metrics = [], {"file": str(mp4_path), "duration_sec": round(duration, 2)}
    if not v_streams:
        issues.append("No video stream found")
    else:
        vs = v_streams[0]
        metrics.update({"width": vs.get("width"), "height": vs.get("height"), "video_codec": vs.get("codec_name"), "pix_fmt": vs.get("pix_fmt")})
        if vs.get("width") != 1080 or vs.get("height") != 1920:
            issues.append(f"Resolution mismatch: expected 1080x1920, got {vs.get('width')}x{vs.get('height')}")
        if vs.get("codec_name") != "h264":
            issues.append(f"Expected h264 video codec, got {vs.get('codec_name')}")

    if not a_streams:
        issues.append("No audio stream found")
    else:
        mean_db, max_db = check_audio_levels(mp4_path)
        metrics.update({"audio_codec": a_streams[0].get("codec_name"), "audio_mean_db": mean_db, "audio_max_db": max_db})
        if mean_db is None or mean_db < -35.0:
            issues.append(f"Audio too quiet or silent (mean_volume={mean_db} dB)")

    # Separate QA duration & pacing rules for <=15s One-Shot TikTok Basket vs 20-50s YouTube Shorts
    if is_tiktok_basket:
        min_dur = float(manifest.get("min_duration_sec", qa_cfg.get("tiktok_min_duration_sec", 6.5)))
        max_dur = float(manifest.get("max_duration_sec", qa_cfg.get("tiktok_max_duration_sec", 16.5)))
        max_single_shot = float(manifest.get("max_single_shot_sec", qa_cfg.get("tiktok_max_single_shot_sec", 8.5)))
    else:
        min_dur = float(manifest.get("min_duration_sec", qa_cfg["min_duration_sec"]))
        max_dur = float(manifest.get("max_duration_sec", qa_cfg["max_duration_sec"]))
        default_max_shot = 8.5 if clip_format == "yt_shorts_series" else float(qa_cfg["max_single_shot_sec"])
        max_single_shot = float(manifest.get("max_single_shot_sec", default_max_shot))

    if duration < min_dur:
        issues.append(f"Clip too short ({duration:.2f}s < {min_dur}s)")
    if duration > max_dur:
        issues.append(f"Clip too long ({duration:.2f}s > {max_dur}s)")

    timings_path = ep_dir / "02_audio_and_srt" / "timings.json"
    timings_lines = []
    if timings_path.exists():
        tdata = json.loads(timings_path.read_text(encoding="utf-8"))
        timings_lines = tdata.get("lines", [])
        max_shot = max((float(x["clip_duration"]) for x in timings_lines), default=0.0)
        metrics.update({"max_shot_duration_sec": round(max_shot, 2), "shot_count": len(timings_lines)})
        if max_shot > max_single_shot:
            issues.append(f"Shot exceeds max duration ({max_shot:.2f}s > {max_single_shot}s)")

    blacks = detect_black_segments(mp4_path)
    metrics["black_segments"] = blacks
    if blacks:
        issues.append(f"Black frames detected: {blacks}")

    if qa_cfg.get("require_all_video_shots", False):
        static_shots = [p.name for p in sorted((ep_dir / "01_raw_footage").glob("shot_*.*")) if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")]
        metrics["static_image_shots"] = static_shots
        if static_shots:
            issues.append(f"Static image shots present (all shots must be real video): {static_shots}")

    contact_sheet = ep_dir / "qa_contact_sheet.png"
    build_contact_sheet(mp4_path, duration, contact_sheet, int(qa_cfg.get("contact_sheet_frames", 6)))
    all_shots_sheet = build_all_shots_sheet(mp4_path, timings_lines, ep_dir / "qa_all_shots.png")
    outro_check = check_outro_engagement(ep_dir, is_tiktok_basket)
    warnings = []
    if outro_check.get("warning"):
        warnings.append(f"OUTRO CTA: {outro_check['warning']} (last line: \"{outro_check.get('last_line', '')}\")")

    passed = len(issues) == 0
    report = {
        "passed_technical": passed,
        "issues": issues,
        "warnings": warnings,
        "outro_cta_check": outro_check,
        "metrics": metrics,
        "contact_sheet": str(contact_sheet),
        "all_shots_sheet": str(all_shots_sheet) if all_shots_sheet else "",
    }
    (ep_dir / "qa_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print("QA RESULT:", "PASS" if passed else f"FAIL ({len(issues)} issue(s))")
    for iss in issues:
        print(f"  - [FAIL] {iss}")
    for w in warnings:
        print(f"  - [WARN] {w}")
    print(f"Contact Sheet  : {contact_sheet}")
    if all_shots_sheet:
        print(f"All-Shot Audit : {all_shots_sheet}")
    if not passed:
        sys.exit(2)


if __name__ == "__main__":
    main()
