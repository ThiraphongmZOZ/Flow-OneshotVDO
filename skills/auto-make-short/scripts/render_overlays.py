"""
Render transparent 1080x1920 RGBA subtitle, Hook headline, and Visual Cue overlays via Chrome Headless.
Uses local bundled Kanit-ExtraBold / IBM Plex Sans Thai Bold so Thai vowels and tone marks render cleanly
without FFmpeg/Pillow shaping glitches.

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

    x, y = int(cue.get("x", 500)), int(cue.get("y", 760))
    label = html.escape(str(cue.get("label", "")))

    if ctype == "badge":
        color = cue.get("color", "#FFE600")
        text_color = "#111827" if color.upper() in ("#FFE600", "#00E5FF", "#34D399", "#FACC15") else "#FFFFFF"
        return f'<div class="cue-badge" style="top:{y}px; left:{x}px; background:{color}; color:{text_color};">{label}</div>'

    if ctype == "circle":
        r = int(cue.get("radius", 120))
        lbl = f'<div class="cue-label" style="top:{y + r + 18}px; left:{max(90, x - 200)}px;">{label}</div>' if label else ""
        return (
            f'<svg class="cue-svg" viewBox="0 0 1080 1920">'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{cue_red}" stroke-width="14" stroke-dasharray="28 14"/>'
            f'<circle cx="{x}" cy="{y}" r="{r + 12}" fill="none" stroke="rgba(255,45,45,0.35)" stroke-width="6"/>'
            f"</svg>{lbl}"
        )

    if ctype == "arrow":
        sx, sy = min(870, x + 150), max(320, y - 160)
        lbl = f'<div class="cue-label" style="top:{max(290, sy - 64)}px; left:{max(90, sx - 160)}px;">{label}</div>' if label else ""
        return (
            f'<svg class="cue-svg" viewBox="0 0 1080 1920">'
            f'<defs><marker id="arrowhead" markerWidth="10" markerHeight="7" refX="8" refY="3.5" orient="auto">'
            f'<polygon points="0 0, 10 3.5, 0 7" fill="{cue_red}" /></marker></defs>'
            f'<line x1="{sx}" y1="{sy}" x2="{x}" y2="{y}" stroke="#000000" stroke-width="24" stroke-linecap="round"/>'
            f'<line x1="{sx}" y1="{sy}" x2="{x}" y2="{y}" stroke="{cue_red}" stroke-width="14" stroke-linecap="round" marker-end="url(#arrowhead)"/>'
            f"</svg>{lbl}"
        )
    return ""


def render_single_overlay(shot: dict, timing: dict, manifest: dict, cfg: dict, ws: Path, chrome_exe: str, out_png: Path, total_dur: float) -> Path:
    font_file = ws / cfg["branding"]["subtitle_font_file"]
    font_css = f"@font-face {{ font-family: 'KanitEB'; src: url('{font_file.resolve().as_uri()}'); }}" if font_file.exists() else ""

    accent_yellow = cfg["branding"].get("accent_yellow", "#FFE600")
    accent_cyan = cfg["branding"].get("accent_cyan", "#00E5FF")
    cue_red = cfg["branding"].get("cue_red", "#FF2D2D")

    text = shot.get("subtitle_text") or timing.get("text") or ""
    hl_color = accent_cyan if shot.get("highlight_color") == "cyan" else accent_yellow
    subtitle_html = apply_highlights(text, shot.get("highlight_words") or [], hl_color)

    tlen = len(text)
    sub_size = 56 if tlen <= 32 else (50 if tlen <= 48 else (44 if tlen <= 64 else 39))

    hook_title = manifest.get("hook_headline", "")
    hook_until = float(manifest.get("hook_headline_until_sec", 3.8))
    hook_html = ""
    if hook_title and float(timing.get("clip_start", 0.0)) < hook_until:
        hook_formatted = "<br/>".join(html.escape(part) for part in hook_title.split("\n"))
        hook_html = f'<div class="hook-wrap"><div class="hook-box">{hook_formatted}</div></div>'

    cue_html = build_cue_svg(shot, cue_red)
    progress_pct = min(100.0, max(2.0, (float(timing.get("clip_end", 1.0)) / max(1.0, total_dur)) * 100.0))
    watermark = html.escape(manifest.get("channel_handle") or cfg["branding"].get("channel_watermark", ""))
    wm_html = f'<div class="watermark">{watermark}</div>' if watermark else ""

    page = f"""<!DOCTYPE html>
<html lang="th"><head><meta charset="utf-8"><style>
{font_css}
html, body {{
  margin: 0; padding: 0; width: 1080px; height: 1920px; background: transparent; overflow: hidden;
  font-family: 'KanitEB', 'Leelawadee UI', 'Noto Sans Thai', system-ui, sans-serif;
}}
.sub-scrim {{
  position: absolute; left: 0; right: 0; top: 1040px; height: 420px;
  background: linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(0,0,0,0.48) 45%, rgba(0,0,0,0.58) 100%);
}}
.progress-track {{
  position: absolute; top: 256px; left: 82px; width: 816px; height: 6px;
  background: rgba(255,255,255,0.22); border-radius: 999px; overflow: hidden;
}}
.progress-fill {{ height: 100%; width: {progress_pct:.1f}%; background: linear-gradient(90deg, #38BDF8 0%, #FFE600 100%); border-radius: 999px; }}
.hook-wrap {{ position: absolute; top: 294px; left: 96px; width: 788px; display: flex; justify-content: center; }}
.hook-box {{
  display: inline-block; max-width: 780px; padding: 16px 32px;
  background: rgba(11, 18, 32, 0.90); border: 4px solid #FFE600; border-radius: 22px;
  color: #FFE600; font-size: 48px; line-height: 1.25; text-align: center;
  box-shadow: 0 12px 32px rgba(0,0,0,0.65); text-shadow: 0 3px 10px rgba(0,0,0,0.9);
}}
.sub-wrap {{
  position: absolute; top: 1135px; left: 96px; width: 788px; height: 245px;
  display: flex; align-items: center; justify-content: center; text-align: center;
}}
.sub-text {{
  font-size: {sub_size}px; line-height: 1.38; color: #FFFFFF;
  -webkit-text-stroke: 12px #000000; paint-order: stroke fill;
  text-shadow: 0 8px 22px rgba(0,0,0,0.95); word-break: keep-all; overflow-wrap: break-word;
}}
.hl {{ -webkit-text-stroke: 12px #000000; paint-order: stroke fill; }}
.cue-svg {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
.cue-badge {{
  position: absolute; transform: translate(-50%, -50%) rotate(-2deg);
  padding: 14px 30px; border-radius: 16px; font-size: 46px; line-height: 1.15;
  border: 4px solid #000000; box-shadow: 0 10px 26px rgba(0,0,0,0.6); white-space: nowrap;
}}
.cue-label {{
  position: absolute; padding: 8px 20px; background: #FF2D2D; color: #FFFFFF;
  border: 3px solid #000000; border-radius: 12px; font-size: 36px;
  box-shadow: 0 8px 20px rgba(0,0,0,0.6); white-space: nowrap;
}}
.watermark {{
  position: absolute; top: 268px; right: 185px; font-size: 24px;
  color: rgba(255,255,255,0.65); -webkit-text-stroke: 4px rgba(0,0,0,0.7); paint-order: stroke fill;
}}
</style></head><body>
  <div class="sub-scrim"></div>
  <div class="progress-track"><div class="progress-fill"></div></div>
  {wm_html}{hook_html}{cue_html}
  <div class="sub-wrap"><div class="sub-text">{subtitle_html}</div></div>
</body></html>"""

    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        html_path, prof_dir = p / "overlay.html", p / "prof"
        html_path.write_text(page, encoding="utf-8")
        subprocess.run(
            [
                chrome_exe, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                f"--user-data-dir={prof_dir}", "--force-device-scale-factor=1", "--default-background-color=00000000",
                "--hide-scrollbars", "--window-size=1080,1920", f"--screenshot={out_png}", html_path.as_uri(),
            ],
            capture_output=True, text=True, timeout=25, check=False,
        )
        if not out_png.exists():
            raise RuntimeError(f"Failed to render overlay: {out_png}")
    return out_png


def main():
    parser = argparse.ArgumentParser(description="Render transparent 1080x1920 RGBA subtitle & cue overlays")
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
    print(f"Rendering {min(len(shots), len(lines))} transparent 1080x1920 overlays (workers={args.workers})...")

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [
            (int(shot["index"]), pool.submit(render_single_overlay, shot, timing, manifest, cfg, ws, chrome_exe, overlay_dir / f"overlay_{int(shot['index']):02d}.png", total_dur))
            for shot, timing in zip(shots, lines)
        ]
        for idx, fut in futs:
            p = fut.result()
            print(f"  [OK] overlay_{idx:02d}.png ({p.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
