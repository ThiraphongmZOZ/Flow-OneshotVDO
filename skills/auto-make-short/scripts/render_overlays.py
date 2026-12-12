"""
Render responsive full-bleed 9:16 transparent RGBA subtitle, Hook headline, and Visual Cue overlays
via Chrome Headless + bundled Kanit-ExtraBold Thai font.

Design upgrades (Responsive, Balanced & Pixel-Exact 9:16):
  - Scales cleanly to exact config.json video dimensions (default 1080x1920) using stage-relative units
  - Avoids Windows Chrome headless 16px frame-clipping / tile-repeat bugs by sizing window with headroom and cropping exact (0, 0, w, h)
  - Seamless full-bottom cinema scrim fading smoothly all the way to y=h (ZERO hard cutoff shadow line!)
  - True horizontal symmetry (centered on 50% with balanced 11.5% safe margins clearing YT/TikTok icons)
  - Sleek edge-to-edge top progress line (never floats awkwardly across faces or shoulders)
  - Refined minimalist Hook & Visual Cue pills that keep the frame airy and uncluttered

Usage:
    python render_overlays.py ./03_EPISODES/EP01_Topic --workspace .
"""
import argparse
import html
import json
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

from _common import find_chrome, load_config, resolve_workspace


def apply_highlights(text: str, words: list[str], color_hex: str) -> str:
    escaped = html.escape(text)
    for w in sorted(set(w for w in words if w), key=len, reverse=True):
        ew = html.escape(w)
        escaped = escaped.replace(ew, f'<span class="hl" style="color:{color_hex}">{ew}</span>')
    return escaped.replace("\n", "<br/>")


def build_cue_svg(shot: dict, cue_red: str) -> str:
    cue = shot.get("visual_cue") or {}
    if isinstance(cue, str):
        cue = {"type": cue}
    ctype = (cue.get("type") or "none").lower()
    if ctype == "none":
        return ""

    raw_x = float(cue.get("x", 540))
    raw_y = float(cue.get("y", 400))
    # Auto-snap legacy off-center horizontal coordinates (460..560 on 1080px base) to true 50% center
    x_pct = 50.0 if (460.0 <= raw_x <= 560.0 and ctype == "badge") else max(14.0, min(86.0, (raw_x / 1080.0) * 100.0))
    y_pct = max(13.0, min(72.0, (raw_y / 1920.0) * 100.0))
    label = html.escape(str(cue.get("label", "")))

    if ctype == "badge":
        color = cue.get("color", "#FFE600")
        text_color = "#0B1220" if color.upper() in ("#FFE600", "#00E5FF", "#34D399", "#FACC15") else "#FFFFFF"
        return (
            f'<div class="cue-badge" style="top:{y_pct:.2f}%; left:{x_pct:.2f}%; '
            f'background:{color}; color:{text_color};">{label}</div>'
        )

    x, y = int(raw_x), int(raw_y)
    if ctype == "circle":
        r = int(cue.get("radius", 115))
        lbl_top = min(74.0, ((y + r + 18) / 1920.0) * 100.0)
        lbl_left = max(14.0, min(86.0, (x / 1080.0) * 100.0))
        lbl = f'<div class="cue-label" style="top:{lbl_top:.2f}%; left:{lbl_left:.2f}%;">{label}</div>' if label else ""
        return (
            f'<svg class="cue-svg" viewBox="0 0 1080 1920" preserveAspectRatio="none">'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{cue_red}" stroke-width="12" stroke-dasharray="26 14"/>'
            f'<circle cx="{x}" cy="{y}" r="{r + 10}" fill="none" stroke="rgba(255,45,45,0.32)" stroke-width="5"/>'
            f"</svg>{lbl}"
        )

    if ctype == "arrow":
        sx, sy = min(900, x + 145), max(300, y - 155)
        lbl_top = max(14.0, ((sy - 56) / 1920.0) * 100.0)
        lbl_left = max(16.0, min(84.0, (sx / 1080.0) * 100.0))
        lbl = f'<div class="cue-label" style="top:{lbl_top:.2f}%; left:{lbl_left:.2f}%;">{label}</div>' if label else ""
        return (
            f'<svg class="cue-svg" viewBox="0 0 1080 1920" preserveAspectRatio="none">'
            f'<defs><marker id="arrowhead" markerWidth="10" markerHeight="7" refX="8" refY="3.5" orient="auto">'
            f'<polygon points="0 0, 10 3.5, 0 7" fill="{cue_red}" /></marker></defs>'
            f'<line x1="{sx}" y1="{sy}" x2="{x}" y2="{y}" stroke="rgba(0,0,0,0.85)" stroke-width="22" stroke-linecap="round"/>'
            f'<line x1="{sx}" y1="{sy}" x2="{x}" y2="{y}" stroke="{cue_red}" stroke-width="12" stroke-linecap="round" marker-end="url(#arrowhead)"/>'
            f"</svg>{lbl}"
        )
    return ""


def render_single_overlay(
    shot: dict,
    timing: dict,
    manifest: dict,
    cfg: dict,
    ws: Path,
    chrome_exe: str,
    out_png: Path,
    total_dur: float,
) -> Path:
    w = int(cfg.get("video", {}).get("width", 1080))
    h = int(cfg.get("video", {}).get("height", 1920))
    u = w / 100.0  # 1% of exact stage width (scales cleanly for 720p, 1080p, 4K)

    font_file = ws / cfg["branding"]["subtitle_font_file"]
    font_css = f"@font-face {{ font-family: 'KanitEB'; src: url('{font_file.resolve().as_uri()}'); }}" if font_file.exists() else ""

    accent_yellow = cfg["branding"].get("accent_yellow", "#FFE600")
    accent_cyan = cfg["branding"].get("accent_cyan", "#00E5FF")
    cue_red = cfg["branding"].get("cue_red", "#FF2D2D")
    is_tiktok_basket = str(manifest.get("clip_format", "")).strip().lower() == "tiktok_affiliate"
    default_prog = "none" if is_tiktok_basket else cfg["branding"].get("progress_bar_style", "top_edge")
    progress_style = str(manifest.get("progress_bar_style") or default_prog).strip().lower()

    text = shot.get("subtitle_text") or timing.get("text") or ""
    hl_color = accent_cyan if shot.get("highlight_color") == "cyan" else accent_yellow
    subtitle_html = apply_highlights(text, shot.get("highlight_words") or [], hl_color)

    # Responsive subtitle sizing relative to exact stage width so 2 crisp balanced lines fit every 9:16 resolution
    clean_len = max((len(seg.strip()) for seg in text.splitlines()), default=len(text))
    total_len = len(text.replace("\n", ""))
    if total_len <= 28 and clean_len <= 28:
        sub_px = 5.15 * u
    elif total_len <= 44 and clean_len <= 34:
        sub_px = 4.65 * u
    elif total_len <= 62:
        sub_px = 4.15 * u
    else:
        sub_px = 3.65 * u

    hook_title = manifest.get("hook_headline", "")
    hook_until = float(manifest.get("hook_headline_until_sec", 3.8))
    hook_html = ""
    if hook_title and float(timing.get("clip_start", 0.0)) < hook_until:
        hook_formatted = "<br/>".join(html.escape(part) for part in hook_title.split("\n"))
        hook_html = f'<div class="hook-wrap"><div class="hook-box">{hook_formatted}</div></div>'

    cue_html = build_cue_svg(shot, cue_red)
    progress_pct = min(100.0, max(2.0, (float(timing.get("clip_end", 1.0)) / max(1.0, total_dur)) * 100.0))

    if progress_style == "none":
        progress_html = ""
    elif progress_style == "inset":
        progress_html = '<div class="progress-inset"><div class="progress-fill"></div></div>'
    else:
        progress_html = '<div class="progress-edge"><div class="progress-fill"></div></div>'

    watermark = html.escape(manifest.get("channel_handle") or cfg["branding"].get("channel_watermark", ""))
    wm_html = f'<div class="watermark">{watermark}</div>' if watermark else ""

    page = f"""<!DOCTYPE html>
<html lang="th"><head><meta charset="utf-8"><style>
{font_css}
* {{ box-sizing: border-box; }}
html, body {{
  margin: 0; padding: 0; background: transparent; overflow: hidden;
  font-family: 'KanitEB', 'Leelawadee UI', 'Noto Sans Thai', system-ui, sans-serif;
}}
.stage {{
  position: relative; width: {w}px; height: {h}px; overflow: hidden; background: transparent;
}}
/* Seamless full-bottom gradient fading smoothly all the way to bottom:0 (zero hard edge!) */
.sub-scrim {{
  position: absolute; left: 0; right: 0; bottom: 0; height: 42%;
  background: linear-gradient(
    180deg,
    rgba(0,0,0,0.00) 0%,
    rgba(0,0,0,0.16) 36%,
    rgba(0,0,0,0.36) 70%,
    rgba(0,0,0,0.52) 100%
  );
  pointer-events: none;
}}
.progress-edge {{
  position: absolute; top: 0; left: 0; width: 100%; height: {max(6, round(0.0042 * h))}px;
  background: rgba(255,255,255,0.18); overflow: hidden;
}}
.progress-inset {{
  position: absolute; top: 11.5%; left: 10%; right: 10%; height: {max(5, round(0.0034 * h))}px;
  background: rgba(255,255,255,0.22); border-radius: 999px; overflow: hidden;
}}
.progress-fill {{
  height: 100%; width: {progress_pct:.1f}%;
  background: linear-gradient(90deg, {accent_cyan} 0%, {accent_yellow} 100%);
  border-radius: 0 999px 999px 0;
}}
/* True centered Hook Headline inside Safe Zone (50% center, symmetric 10% margins) */
.hook-wrap {{
  position: absolute; top: 13.5%; left: 10%; right: 10%;
  display: flex; justify-content: center;
}}
.hook-box {{
  display: inline-block; max-width: 100%; padding: {round(0.015 * h)}px {round(3.2 * u)}px;
  background: rgba(8, 13, 26, 0.84);
  border: {max(2, round(0.32 * u))}px solid {accent_yellow};
  border-radius: {round(2.0 * u)}px;
  color: {accent_yellow};
  font-size: {4.35 * u:.1f}px; line-height: 1.24; text-align: center;
  box-shadow: 0 {round(0.010 * h)}px {round(0.028 * h)}px rgba(0,0,0,0.55);
  text-shadow: 0 {round(0.0025 * h)}px {round(0.008 * h)}px rgba(0,0,0,0.85);
}}
/* True centered Subtitles above YouTube/TikTok bottom UI with balanced 11.5% margins */
.sub-wrap {{
  position: absolute; bottom: 23.5%; left: 11.5%; right: 11.5%; min-height: 11%;
  display: flex; align-items: center; justify-content: center; text-align: center;
}}
.sub-text {{
  font-size: {sub_px:.1f}px; line-height: 1.36; color: #FFFFFF;
  -webkit-text-stroke: {1.05 * u:.1f}px rgba(6, 10, 18, 0.96);
  paint-order: stroke fill;
  text-shadow: 0 {round(0.0055 * h)}px {round(0.016 * h)}px rgba(0,0,0,0.92), 0 {round(0.0018 * h)}px {round(0.0045 * h)}px rgba(0,0,0,0.96);
  word-break: keep-all; overflow-wrap: break-word;
}}
.hl {{
  -webkit-text-stroke: {1.05 * u:.1f}px rgba(6, 10, 18, 0.96);
  paint-order: stroke fill;
}}
.cue-svg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
/* Minimalist centered visual badge (clean, airy, uncluttered) */
.cue-badge {{
  position: absolute; transform: translate(-50%, -50%);
  padding: {round(0.0105 * h)}px {round(2.8 * u)}px; border-radius: 999px;
  font-size: {3.7 * u:.1f}px; line-height: 1.15;
  border: {max(2, round(0.28 * u))}px solid rgba(7, 11, 20, 0.92);
  box-shadow: 0 {round(0.008 * h)}px {round(0.022 * h)}px rgba(0,0,0,0.52);
  white-space: nowrap; max-width: 78%; overflow: hidden; text-overflow: ellipsis;
}}
.cue-label {{
  position: absolute; transform: translate(-50%, -50%);
  padding: {round(0.007 * h)}px {round(2.0 * u)}px; background: {cue_red}; color: #FFFFFF;
  border: {max(2, round(0.25 * u))}px solid rgba(7, 11, 20, 0.92); border-radius: {round(1.2 * u)}px;
  font-size: {3.2 * u:.1f}px; box-shadow: 0 {round(0.007 * h)}px {round(0.018 * h)}px rgba(0,0,0,0.55); white-space: nowrap;
}}
.watermark {{
  position: absolute; top: 12.2%; right: 11.5%; font-size: {2.15 * u:.1f}px;
  color: rgba(255,255,255,0.58);
  -webkit-text-stroke: {0.32 * u:.1f}px rgba(0,0,0,0.65); paint-order: stroke fill;
}}
</style></head><body>
  <div class="stage">
    <div class="sub-scrim"></div>
    {progress_html}{wm_html}{hook_html}{cue_html}
    <div class="sub-wrap"><div class="sub-text">{subtitle_html}</div></div>
  </div>
</body></html>"""

    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        html_path, prof_dir, raw_png = p / "overlay.html", p / "prof", p / "raw.png"
        html_path.write_text(page, encoding="utf-8")
        # Add window headroom so Windows Chrome headless inner viewport is strictly >= w x h (zero 16px frame clipping!)
        subprocess.run(
            [
                chrome_exe, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                f"--user-data-dir={prof_dir}", "--force-device-scale-factor=1", "--default-background-color=00000000",
                "--hide-scrollbars", f"--window-size={w + 40},{h + 160}", f"--screenshot={raw_png}", html_path.as_uri(),
            ],
            capture_output=True, text=True, timeout=25, check=False,
        )
        if not raw_png.exists():
            raise RuntimeError(f"Failed to render overlay: {out_png}")
        with Image.open(raw_png) as im:
            im.convert("RGBA").crop((0, 0, w, h)).save(out_png, "PNG")
    return out_png


def main():
    parser = argparse.ArgumentParser(description="Render responsive 9:16 transparent RGBA subtitle & cue overlays")
    parser.add_argument("episode_dir", type=Path, help="Episode directory")
    parser.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    parser.add_argument("--workers", type=int, default=4, help="Parallel Chrome workers (default 4)")
    args = parser.parse_args()

    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    cfg = load_config(ws)
    chrome_exe = find_chrome(cfg)

    manifest = json.loads((ep_dir / "manifest.json").read_text(encoding="utf-8"))
    timings_data = json.loads((ep_dir / "02_audio_and_srt" / "timings.json").read_text(encoding="utf-8"))
    overlay_dir = ep_dir / "03_overlays"
    overlay_dir.mkdir(parents=True, exist_ok=True)

    shots, lines = manifest.get("shots", []), timings_data.get("lines", [])
    total_dur = float(timings_data.get("total_duration", 35.0))
    w, h = int(cfg.get("video", {}).get("width", 1080)), int(cfg.get("video", {}).get("height", 1920))
    print(f"Rendering {min(len(shots), len(lines))} responsive {w}x{h} RGBA overlays (workers={args.workers})...")

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [
            (
                int(shot["index"]),
                pool.submit(
                    render_single_overlay,
                    shot,
                    timing,
                    manifest,
                    cfg,
                    ws,
                    chrome_exe,
                    overlay_dir / f"overlay_{int(shot['index']):02d}.png",
                    total_dur,
                ),
            )
            for shot, timing in zip(shots, lines)
        ]
        for idx, fut in futs:
            p = fut.result()
            print(f"  [OK] overlay_{idx:02d}.png ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
