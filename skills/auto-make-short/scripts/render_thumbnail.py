"""
High-CTR 9:16 YouTube Shorts / TikTok / Reels Thumbnail Generator (1080x1920, < 2 MB JPEG).
Extracts a sharp, color-graded Hero frame from the episode's footage (0 AI credits) and renders
an ultra-clean, uncluttered editorial cover with Kanit-ExtraBold typography via Chrome Headless.

Design Principles:
  - 0.5-second readability on small mobile grids (huge crisp typography, strong stroke + scrim)
  - Strictly <= 3 text elements (optional Eyebrow pill + 2-line Hook Headline + optional 1 Key Fact pill)
  - Keeps central Hero subject unobstructed and respects YouTube Shorts Safe Zones (top >= 200px, bottom >= 230px)
  - Exports high-quality JPEG (< 2 MB) compatible with both YouTube Studio Desktop and YouTube Data API v3 thumbnails.set

Usage:
    python render_thumbnail.py ./03_EPISODES/EP02_Cats_Cannot_Taste_Sweet --workspace .
"""
import argparse
import base64
import html
import json
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

from _common import find_chrome, load_config, resolve_workspace


def run_ffmpeg(args: list[str]) -> None:
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg error:\nCMD: {' '.join(cmd)}\nSTDERR: {res.stderr}")


def get_duration(media_path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ],
        capture_output=True, text=True,
    )
    try:
        return max(0.0, float(res.stdout.strip()))
    except Exception:
        return 0.0


def find_hero_asset(ep_dir: Path, manifest: dict, thumb_cfg: dict) -> tuple[Path, bool]:
    """Return (asset_path, is_video) for the thumbnail background."""
    custom_img = (thumb_cfg.get("image_file") or "").strip()
    if custom_img:
        p = Path(custom_img)
        if not p.is_absolute():
            p = ep_dir / p
        if p.exists():
            is_vid = p.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm")
            return p, is_vid

    footage_dir = ep_dir / "01_raw_footage"
    preferred_shot = thumb_cfg.get("source_shot")
    candidate_indices: list[int] = []
    if preferred_shot is not None:
        candidate_indices.append(int(preferred_shot))
    # Fallback: prefer first ai_video shot, then shot 1..10
    for s in manifest.get("shots", []):
        if s.get("visual_type") == "ai_video":
            idx = int(s["index"])
            if idx not in candidate_indices:
                candidate_indices.append(idx)
    for idx in range(1, 12):
        if idx not in candidate_indices:
            candidate_indices.append(idx)

    for idx in candidate_indices:
        stem = f"shot_{idx:02d}"
        for ext in (".mp4", ".mov", ".mkv", ".webm", ".png", ".jpg", ".jpeg", ".webp"):
            cand = footage_dir / f"{stem}{ext}"
            if cand.exists() and cand.stat().st_size > 1024:
                return cand, ext in (".mp4", ".mov", ".mkv", ".webm")

    raise FileNotFoundError(f"No footage or image found in {footage_dir} for thumbnail generation.")


def extract_enhanced_bg(asset_path: Path, is_video: bool, frame_sec: float | None, out_jpg: Path, focus_y_pct: int = 50) -> Path:
    """Extract & punch-grade a sharp 1080x1920 background frame for thumbnail pop."""
    # Vertical crop bias (focus_y_pct=50 centers crop; <50 biases up, >50 biases down)
    y_frac = max(0.0, min(1.0, focus_y_pct / 100.0))
    vf = (
        f"scale=1080:1920:force_original_aspect_ratio=increase,"
        f"crop=1080:1920:(iw-1080)/2:(ih-1920)*{y_frac:.3f},"
        f"setsar=1,"
        f"eq=contrast=1.09:saturation=1.18:brightness=0.02,"
        f"unsharp=5:5:0.75:5:5:0.0"
    )
    if is_video:
        dur = get_duration(asset_path)
        if frame_sec is not None:
            t = max(0.0, min(max(0.0, dur - 0.15), float(frame_sec)))
        else:
            t = min(1.0, dur * 0.25) if dur > 0.4 else 0.0
        run_ffmpeg(["-ss", f"{t:.3f}", "-i", str(asset_path), "-frames:v", "1", "-vf", vf, "-q:v", "2", str(out_jpg)])
    else:
        run_ffmpeg(["-i", str(asset_path), "-frames:v", "1", "-vf", vf, "-q:v", "2", str(out_jpg)])
    return out_jpg


def auto_split_headline(manifest: dict, thumb_cfg: dict) -> tuple[str, str]:
    """Derive 2 crisp, punchy headline lines (top=white, accent=yellow/cyan)."""
    top = (thumb_cfg.get("headline_top") or "").strip()
    acc = (thumb_cfg.get("headline_accent") or "").strip()
    if top or acc:
        return top, acc

    hook = (manifest.get("hook_headline") or "").strip()
    if hook:
        parts = [p.strip() for p in hook.splitlines() if p.strip()]
        if len(parts) >= 2:
            return parts[0], parts[1]
        if len(parts) == 1:
            words = parts[0].split()
            if len(words) >= 2:
                mid = max(1, len(words) // 2)
                return " ".join(words[:mid]), " ".join(words[mid:])
            return parts[0], ""

    title = (manifest.get("publishing", {}).get("yt_title") or manifest.get("title") or manifest.get("episode_id", "")).replace("#shorts", "").strip()
    if "?" in title:
        a, b = title.split("?", 1)
        return (a.strip() + "?"), b.strip()[:26]
    return title[:20], title[20:44].strip()


def pick_font_size(text: str, max_px: int = 122, min_px: int = 72) -> int:
    """Auto-size Thai/Latin headline to fill width cleanly on 1 single line without awkward wrapping."""
    n = len(text.strip())
    if n <= 10:
        return max_px
    if n <= 14:
        return int(max_px * 0.90)
    if n <= 18:
        return int(max_px * 0.78)
    if n <= 23:
        return int(max_px * 0.68)
    return min_px


def build_thumbnail_html(
    bg_data_uri: str,
    font_uri: str,
    eyebrow: str,
    headline_top: str,
    headline_accent: str,
    key_fact: str,
    accent_color: str,
    layout: str,
) -> str:
    font_css = f"@font-face {{ font-family: 'KanitEB'; src: url('{font_uri}'); }}" if font_uri else ""
    top_size = pick_font_size(headline_top, max_px=116, min_px=74)
    acc_size = pick_font_size(headline_accent, max_px=120, min_px=74)

    eyebrow_html = f'<div class="eyebrow">{html.escape(eyebrow)}</div>' if eyebrow else ""
    top_html = f'<div class="hl-top" style="font-size:{top_size}px">{html.escape(headline_top).replace(chr(10), "<br/>")}</div>' if headline_top else ""
    acc_html = f'<div class="hl-acc" style="font-size:{acc_size}px; color:{accent_color}">{html.escape(headline_accent).replace(chr(10), "<br/>")}</div>' if headline_accent else ""
    fact_html = f'<div class="fact-pill"><span class="fact-dot" style="background:{accent_color}"></span>{html.escape(key_fact)}</div>' if key_fact else ""

    lay = (layout or "split").strip().lower()
    if lay == "bottom":
        scrim_css = """
        .scrim-top { position:absolute; top:0; left:0; right:0; height:320px; background:linear-gradient(180deg, rgba(6,10,20,0.45) 0%, rgba(6,10,20,0) 100%); }
        .scrim-bot { position:absolute; bottom:0; left:0; right:0; height:1020px; background:linear-gradient(0deg, rgba(6,10,20,0.92) 0%, rgba(6,10,20,0.74) 48%, rgba(6,10,20,0) 100%); }
        """
        body_blocks = f"""
        <div class="stack-bottom">
          {eyebrow_html}
          {top_html}
          {acc_html}
          {fact_html}
        </div>
        """
    elif lay == "top":
        scrim_css = """
        .scrim-top { position:absolute; top:0; left:0; right:0; height:860px; background:linear-gradient(180deg, rgba(6,10,20,0.88) 0%, rgba(6,10,20,0.62) 55%, rgba(6,10,20,0) 100%); }
        .scrim-bot { position:absolute; bottom:0; left:0; right:0; height:520px; background:linear-gradient(0deg, rgba(6,10,20,0.84) 0%, rgba(6,10,20,0) 100%); }
        """
        body_blocks = f"""
        <div class="stack-top">
          {eyebrow_html}
          {top_html}
          {acc_html}
        </div>
        <div class="stack-fact-only">
          {fact_html}
        </div>
        """
    else:
        # "split" (Default): Eyebrow + White Headline in upper Safe Band, unobstructed Hero center, Accent Headline + Key Fact in lower Safe Band
        scrim_css = """
        .scrim-top { position:absolute; top:0; left:0; right:0; height:640px; background:linear-gradient(180deg, rgba(6,10,20,0.82) 0%, rgba(6,10,20,0.48) 54%, rgba(6,10,20,0) 100%); }
        .scrim-bot { position:absolute; bottom:0; left:0; right:0; height:780px; background:linear-gradient(0deg, rgba(6,10,20,0.90) 0%, rgba(6,10,20,0.68) 48%, rgba(6,10,20,0) 100%); }
        """
        body_blocks = f"""
        <div class="stack-top">
          {eyebrow_html}
          {top_html}
        </div>
        <div class="stack-bottom">
          {acc_html}
          {fact_html}
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="th"><head><meta charset="utf-8"><style>
{font_css}
* {{ box-sizing: border-box; }}
html, body {{
  margin: 0; padding: 0; overflow: hidden;
  background: #070B14;
  font-family: 'KanitEB', 'Leelawadee UI', 'Noto Sans Thai', system-ui, sans-serif;
}}
.stage {{
  position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #070B14;
}}
.bg {{
  position: absolute; inset: 0; width: 1080px; height: 1920px;
  object-fit: cover; display: block;
}}
.vignette {{
  position: absolute; inset: 0;
  box-shadow: inset 0 0 140px rgba(0,0,0,0.55);
}}
{scrim_css}
.accent-bar {{
  position: absolute; top: 0; left: 0; right: 0; height: 14px;
  background: linear-gradient(90deg, #00E5FF 0%, {accent_color} 55%, #FF6B00 100%);
}}
.stack-top {{
  position: absolute; top: 155px; left: 56px; right: 56px;
  display: flex; flex-direction: column; align-items: center; text-align: center; gap: 16px;
}}
.stack-bottom {{
  position: absolute; bottom: 215px; left: 56px; right: 56px;
  display: flex; flex-direction: column; align-items: center; text-align: center; gap: 22px;
}}
.stack-fact-only {{
  position: absolute; bottom: 215px; left: 56px; right: 56px;
  display: flex; justify-content: center;
}}
.eyebrow {{
  display: inline-block;
  padding: 10px 34px;
  border-radius: 999px;
  background: {accent_color};
  color: #0B1220;
  font-size: 40px;
  line-height: 1.15;
  letter-spacing: 0.5px;
  border: 4px solid #070B14;
  box-shadow: 0 10px 28px rgba(0,0,0,0.65);
}}
.hl-top {{
  color: #FFFFFF;
  line-height: 1.14;
  -webkit-text-stroke: 20px #070B14;
  paint-order: stroke fill;
  text-shadow: 0 14px 36px rgba(0,0,0,0.92), 0 4px 10px rgba(0,0,0,0.95);
  word-break: keep-all;
}}
.hl-acc {{
  line-height: 1.14;
  -webkit-text-stroke: 20px #070B14;
  paint-order: stroke fill;
  text-shadow: 0 14px 36px rgba(0,0,0,0.95), 0 4px 10px rgba(0,0,0,0.95);
  word-break: keep-all;
}}
.fact-pill {{
  display: inline-flex; align-items: center; gap: 16px;
  padding: 16px 38px;
  border-radius: 22px;
  background: rgba(8, 13, 26, 0.88);
  border: 4px solid {accent_color};
  color: #F8FAFC;
  font-size: 46px;
  line-height: 1.2;
  box-shadow: 0 14px 34px rgba(0,0,0,0.75);
  max-width: 940px;
}}
.fact-dot {{
  width: 18px; height: 18px; border-radius: 50%; flex: 0 0 18px;
  box-shadow: 0 0 14px {accent_color};
}}
</style></head><body>
  <div class="stage">
    <img class="bg" src="{bg_data_uri}" />
    <div class="vignette"></div>
    <div class="scrim-top"></div>
    <div class="scrim-bot"></div>
    <div class="accent-bar"></div>
    {body_blocks}
  </div>
</body></html>"""


def render_episode_thumbnail(
    ep_dir: Path,
    ws: Path,
    cfg: dict,
    source_shot_override: int | None = None,
    frame_sec_override: float | None = None,
    layout_override: str | None = None,
) -> tuple[Path, Path]:
    manifest = json.loads((ep_dir / "manifest.json").read_text(encoding="utf-8"))
    t_defaults = cfg.get("thumbnail") or {}
    t_man = manifest.get("thumbnail") or {}
    thumb_cfg = {**t_defaults, **t_man}

    if source_shot_override is not None:
        thumb_cfg["source_shot"] = source_shot_override
    if frame_sec_override is not None:
        thumb_cfg["frame_sec"] = frame_sec_override
    if layout_override is not None:
        thumb_cfg["layout"] = layout_override

    asset_path, is_video = find_hero_asset(ep_dir, manifest, thumb_cfg)
    chrome_exe = find_chrome(cfg)
    font_file = ws / cfg["branding"]["subtitle_font_file"]
    font_uri = font_file.resolve().as_uri() if font_file.exists() else ""

    eyebrow = (thumb_cfg.get("eyebrow") or t_defaults.get("eyebrow_default") or "").strip()
    headline_top, headline_accent = auto_split_headline(manifest, thumb_cfg)
    key_fact = (thumb_cfg.get("key_fact") or "").strip()
    accent_color = (thumb_cfg.get("accent_color") or cfg["branding"].get("accent_yellow", "#FFE600")).strip()
    layout = (thumb_cfg.get("layout") or t_defaults.get("default_layout", "split")).strip()
    focus_y = int(thumb_cfg.get("subject_focus_y", 50))
    frame_sec = thumb_cfg.get("frame_sec")
    jpeg_q = int(thumb_cfg.get("jpeg_quality", 92))

    ep_thumb_jpg = ep_dir / "thumbnail.jpg"
    is_tiktok_basket = str(manifest.get("clip_format", "")).strip().lower() == "tiktok_affiliate"
    export_dir = ws / "05_EXPORTS_READY" / ("TikTok_Basket" if is_tiktok_basket else "To_Publish")
    archive_dir = ws / "05_EXPORTS_READY" / "Published_Archive"
    # If final MP4 was already archived, place export copy in Published_Archive alongside it; otherwise dedicated export folder
    if (archive_dir / f"{ep_dir.name}_FINAL.mp4").exists() and not (export_dir / f"{ep_dir.name}_FINAL.mp4").exists():
        archive_dir.mkdir(parents=True, exist_ok=True)
        export_thumb_jpg = archive_dir / f"{ep_dir.name}_THUMBNAIL.jpg"
    else:
        export_dir.mkdir(parents=True, exist_ok=True)
        export_thumb_jpg = export_dir / f"{ep_dir.name}_THUMBNAIL.jpg"

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        bg_jpg = extract_enhanced_bg(asset_path, is_video, frame_sec, tmp / "bg.jpg", focus_y_pct=focus_y)
        bg_b64 = base64.b64encode(bg_jpg.read_bytes()).decode("ascii")
        bg_uri = f"data:image/jpeg;base64,{bg_b64}"

        page = build_thumbnail_html(
            bg_data_uri=bg_uri,
            font_uri=font_uri,
            eyebrow=eyebrow,
            headline_top=headline_top,
            headline_accent=headline_accent,
            key_fact=key_fact,
            accent_color=accent_color,
            layout=layout,
        )
        html_path = tmp / "thumb.html"
        raw_png = tmp / "thumb_raw.png"
        prof_dir = tmp / "prof"
        html_path.write_text(page, encoding="utf-8")

        subprocess.run(
            [
                chrome_exe, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                f"--user-data-dir={prof_dir}", "--force-device-scale-factor=1",
                "--hide-scrollbars", "--window-size=1120,2080", f"--screenshot={raw_png}", html_path.as_uri(),
            ],
            capture_output=True, text=True, timeout=25, check=False,
        )
        if not raw_png.exists():
            raise RuntimeError(f"Chrome Headless failed to render thumbnail PNG: {raw_png}")

        crop_png = tmp / "thumb_exact.png"
        with Image.open(raw_png) as im:
            im.convert("RGB").crop((0, 0, 1080, 1920)).save(crop_png, "PNG")

        # Convert to crisp <2 MB JPEG (YouTube Data API v3 max thumbnail size = 2 MB)
        qscale = max(2, min(8, int(round((100 - jpeg_q) / 2.5)) + 1))
        run_ffmpeg(["-i", str(crop_png), "-q:v", str(qscale), str(ep_thumb_jpg)])
        if ep_thumb_jpg.stat().st_size > 1_950_000:
            run_ffmpeg(["-i", str(crop_png), "-q:v", "5", str(ep_thumb_jpg)])

        export_thumb_jpg.write_bytes(ep_thumb_jpg.read_bytes())

    kb = ep_thumb_jpg.stat().st_size / 1024.0
    print(f"[OK] Rendered 9:16 Thumbnail ({kb:.1f} KB, layout={layout}, src={asset_path.name})")
    print(f"     Episode : {ep_thumb_jpg}")
    print(f"     Export  : {export_thumb_jpg}")
    return ep_thumb_jpg, export_thumb_jpg


def main():
    parser = argparse.ArgumentParser(description="Render a clean, high-CTR 1080x1920 Shorts thumbnail")
    parser.add_argument("episode_dir", type=Path, help="Episode directory")
    parser.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    parser.add_argument("--shot", type=int, default=None, help="Override source shot index (e.g. 1)")
    parser.add_argument("--frame-sec", type=float, default=None, help="Override timestamp in seconds inside source video")
    parser.add_argument("--layout", choices=["split", "bottom", "top"], default=None, help="Override layout")
    args = parser.parse_args()

    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    cfg = load_config(ws)
    render_episode_thumbnail(
        ep_dir,
        ws,
        cfg,
        source_shot_override=args.shot,
        frame_sec_override=args.frame_sec,
        layout_override=args.layout,
    )


if __name__ == "__main__":
    main()
