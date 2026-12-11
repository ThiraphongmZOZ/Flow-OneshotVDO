"""
Video-First Real Footage Engine — acquires 100% real moving video clips per shot from manifest.json:
1. yt_clip      -> Fast cached yt-dlp (Node.js JS runtime + IPv4) H.264 3-5s Fair Use slices, 100% muted
2. stock_video  -> Pexels / Pixabay Free API (with automatic YouTube stock fallback if no API key is set)
3. screen_video -> Smooth scrolling live webpage capture via Chrome Headless + FFmpeg (1080x1920 MP4)
4. ai_video     -> Uses Google Flow MP4 downloaded into 01_raw_footage/shot_XX.mp4

Usage:
    python fetch_assets.py ./03_EPISODES/EP01_Topic --workspace .
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import requests

from _common import find_chrome, load_config, resolve_workspace


def find_existing_video(footage_dir: Path, shot_idx: int) -> Path | None:
    stem = f"shot_{shot_idx:02d}"
    for ext in (".mp4", ".mov", ".webm", ".mkv"):
        p = footage_dir / f"{stem}{ext}"
        if p.exists() and p.stat().st_size > 25_000:
            return p
    return None


def probe_video_ok(mp4_path: Path) -> bool:
    if not mp4_path.exists() or mp4_path.stat().st_size < 25_000:
        return False
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", str(mp4_path)],
        capture_output=True, text=True,
    )
    if res.returncode != 0:
        return False
    try:
        info = json.loads(res.stdout)
        streams = info.get("streams") or []
        dur = float((info.get("format") or {}).get("duration", 0))
        return bool(streams) and int(streams[0].get("width", 0)) >= 320 and dur >= 1.2
    except Exception:
        return False


def yt_search_candidates(query: str, limit: int = 4) -> list[dict]:
    cmd = ["yt-dlp", "--force-ipv4", f"ytsearch{limit}:{query}", "--flat-playlist", "--dump-single-json", "--no-warnings"]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if res.returncode != 0:
        return []
    try:
        entries = json.loads(res.stdout).get("entries") or []
    except Exception:
        return []
    good = []
    for e in entries:
        dur = e.get("duration") or 0
        vid_id = e.get("id")
        if vid_id and 12 <= dur <= 900:
            good.append({"id": vid_id, "url": f"https://www.youtube.com/watch?v={vid_id}", "duration": float(dur), "title": e.get("title", "")})
    return good


def download_yt_full_cached(url: str, cache_dir: Path) -> Path | None:
    vid_key = None
    for pat in ("v=", "youtu.be/"):
        if pat in url:
            vid_key = url.split(pat, 1)[1].split("&", 1)[0].split("?", 1)[0]
            break
    cached = cache_dir / f"{vid_key or abs(hash(url))}.mp4"
    if cached.exists() and probe_video_ok(cached):
        return cached

    yt_cmd = ["yt-dlp", "--force-ipv4", "--no-playlist", "--no-warnings", "--max-filesize", "85M"]
    if shutil.which("node"):
        yt_cmd.extend(["--js-runtimes", "node", "--remote-components", "ejs:github"])
    yt_cmd.extend(["-f", "bv*[vcodec^=avc1][height<=1080][protocol=https]/136/135/18/b[ext=mp4][height<=720]", "-o", str(cached), url])
    try:
        subprocess.run(yt_cmd, capture_output=True, text=True, timeout=45, check=False)
    except subprocess.TimeoutExpired:
        return None
    return cached if probe_video_ok(cached) else None


def download_yt_slice(url: str, start_sec: float, slice_len: float, out_mp4: Path, cache_dir: Path) -> bool:
    dur = max(4.5, slice_len)
    full_mp4 = download_yt_full_cached(url, cache_dir)
    if not full_mp4:
        return False
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(full_mp4)],
        capture_output=True, text=True,
    )
    total_d = float(res.stdout.strip()) if res.returncode == 0 and res.stdout.strip() else 60.0
    safe_start = max(0.0, min(start_sec, max(0.0, total_d - dur - 0.5)))

    ff = subprocess.run(
        [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{safe_start:.2f}", "-i", str(full_mp4), "-t", f"{dur:.2f}",
            "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20",
            str(out_mp4),
        ],
        capture_output=True, text=True, timeout=25, check=False,
    )
    return ff.returncode == 0 and probe_video_ok(out_mp4)


def fetch_yt_clip_for_shot(shot: dict, out_mp4: Path, used_offsets: dict[str, int], cache_dir: Path) -> bool:
    slice_len = float(shot.get("clip_len_sec", 5.5))
    if shot.get("url"):
        start_sec = float(shot.get("clip_start_sec", 12.0))
        if download_yt_slice(shot["url"], start_sec, slice_len, out_mp4, cache_dir):
            return True

    query = shot.get("search_query") or shot.get("yt_query") or ""
    if not query:
        return False
    for cand in yt_search_candidates(query, limit=4):
        vid_id, dur = cand["id"], cand["duration"]
        prev_hits = used_offsets.get(vid_id, 0)
        if "clip_start_sec" in shot and prev_hits == 0:
            start_sec = min(max(0.0, float(shot["clip_start_sec"])), max(0.0, dur - 6.0))
        else:
            start_sec = max(3.0, min(dur - 6.5, dur * min(0.75, 0.22 + prev_hits * 0.16)))
        if download_yt_slice(cand["url"], start_sec, slice_len, out_mp4, cache_dir):
            used_offsets[vid_id] = prev_hits + 1
            return True
    return False


def download_pexels_video(query: str, api_key: str, out_mp4: Path) -> bool:
    headers = {"Authorization": api_key}
    for orient in ("portrait", None):
        params = {"query": query, "per_page": 6, "size": "medium"}
        if orient:
            params["orientation"] = orient
        try:
            r = requests.get("https://api.pexels.com/videos/search", headers=headers, params=params, timeout=15)
            r.raise_for_status()
            for v in r.json().get("videos", []):
                files = sorted(
                    [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and (f.get("width") or 0) >= 720],
                    key=lambda f: abs((f.get("height") or 0) - 1920),
                )
                if files:
                    with requests.get(files[0]["link"], stream=True, timeout=30) as resp:
                        resp.raise_for_status()
                        with out_mp4.open("wb") as fh:
                            for chunk in resp.iter_content(chunk_size=65536):
                                fh.write(chunk)
                    if probe_video_ok(out_mp4):
                        return True
        except Exception as exc:
            print(f"    [WARN] Pexels '{query}' failed: {exc}")
    return False


def download_pixabay_video(query: str, api_key: str, out_mp4: Path) -> bool:
    try:
        r = requests.get("https://pixabay.com/api/videos/", params={"key": api_key, "q": query, "per_page": 6, "safesearch": "true"}, timeout=15)
        r.raise_for_status()
        for h in r.json().get("hits", []):
            vids = h.get("videos", {})
            chosen = vids.get("medium") or vids.get("large") or vids.get("small")
            if chosen and chosen.get("url"):
                with requests.get(chosen["url"], stream=True, timeout=30) as resp:
                    resp.raise_for_status()
                    with out_mp4.open("wb") as fh:
                        for chunk in resp.iter_content(chunk_size=65536):
                            fh.write(chunk)
                if probe_video_ok(out_mp4):
                    return True
    except Exception as exc:
        print(f"    [WARN] Pixabay '{query}' failed: {exc}")
    return False


def capture_scrolling_web_video(url: str, chrome_exe: str, out_mp4: Path, duration: float = 5.0) -> bool:
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        tall_png, prof = p / "web_tall.png", p / "prof"
        subprocess.run(
            [
                chrome_exe, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                f"--user-data-dir={prof}", "--force-device-scale-factor=1.25", "--hide-scrollbars",
                "--window-size=864,2400", "--virtual-time-budget=6500", f"--screenshot={tall_png}", url,
            ],
            capture_output=True, text=True, timeout=30, check=False,
        )
        if not tall_png.exists() or tall_png.stat().st_size < 5_000:
            return False
        frames = int(duration * 30)
        fc = f"scale=1080:-2,pad=1080:max(ih\\,2600):0:0:color=#0B1220,crop=1080:1920:0:'min(ih-1920\\,(ih-1920)*(n/{max(1, frames - 1)}))'"
        ff = subprocess.run(
            ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-loop", "1", "-i", str(tall_png), "-vf", fc, "-frames:v", str(frames), "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out_mp4)],
            capture_output=True, text=True,
        )
        return ff.returncode == 0 and probe_video_ok(out_mp4)


def slice_local_video(src_mp4: Path, out_mp4: Path, start_sec: float = 0.0, clip_len: float = 4.2, zoom: float = 1.0) -> bool:
    if not src_mp4.exists() or src_mp4.stat().st_size < 2048:
        return False
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{max(0.0, start_sec):.3f}", "-i", str(src_mp4), "-t", f"{max(0.5, clip_len):.3f}"]
    if zoom and zoom > 1.01:
        vf = f"scale=iw*{zoom:.3f}:ih*{zoom:.3f},crop=iw/{zoom:.3f}:ih/{zoom:.3f},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
        cmd.extend(["-vf", vf])
    cmd.extend(["-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", str(out_mp4)])
    ff = subprocess.run(cmd, capture_output=True, text=True)
    return ff.returncode == 0 and probe_video_ok(out_mp4)


def main():
    parser = argparse.ArgumentParser(description="Acquire 100% real moving video footage per shot")
    parser.add_argument("episode_dir", type=Path, help="Episode directory")
    parser.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    parser.add_argument("--force", action="store_true", help="Overwrite existing video clips")
    args = parser.parse_args()

    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    cfg = load_config(ws)
    manifest = json.loads((ep_dir / "manifest.json").read_text(encoding="utf-8"))
    footage_dir = ep_dir / "01_raw_footage"
    footage_dir.mkdir(parents=True, exist_ok=True)

    pexels_key = os.environ.get("PEXELS_API_KEY") or cfg.get("visual_sources", {}).get("pexels_api_key", "")
    pixabay_key = os.environ.get("PIXABAY_API_KEY") or cfg.get("visual_sources", {}).get("pixabay_api_key", "")

    used_offsets: dict[str, int] = {}
    ready, failed = 0, []
    shots = manifest.get("shots", [])

    with tempfile.TemporaryDirectory() as yt_cache:
        cache_dir = Path(yt_cache)
        for shot in shots:
            idx = int(shot["index"])
            vtype = shot.get("visual_type", "yt_clip")
            existing = find_existing_video(footage_dir, idx)
            if existing and not args.force:
                print(f"  [OK] shot_{idx:02d} ready ({existing.name})")
                ready += 1
                continue

            out_mp4 = footage_dir / f"shot_{idx:02d}.mp4"
            ok = False

            if vtype == "flow_slice":
                src_idx = int(shot.get("source_shot", 1))
                src_mp4 = find_existing_video(footage_dir, src_idx)
                start_s = float(shot.get("clip_start_sec", 4.0))
                len_s = float(shot.get("clip_len_sec", 4.0))
                zoom_f = float(shot.get("slice_zoom", 1.08))
                if src_mp4:
                    print(f"  [FLOW-SLICE 0 cr] shot_{idx:02d} <- {src_mp4.name} ({start_s:.1f}s +{len_s:.1f}s, zoom={zoom_f:.2f}x)")
                    ok = slice_local_video(src_mp4, out_mp4, start_sec=start_s, clip_len=len_s, zoom=zoom_f)
                else:
                    print(f"  [FLOW-SLICE] shot_{idx:02d} waiting for source_shot shot_{src_idx:02d}.mp4")
            elif vtype == "library_clip":
                lib_name = str(shot.get("library_file") or "").strip()
                lib_path = ws / "04_SHARED_ASSETS" / "Flow_Library" / lib_name
                start_s = float(shot.get("clip_start_sec", 0.0))
                len_s = float(shot.get("clip_len_sec", 4.5))
                if lib_name and lib_path.exists():
                    print(f"  [LIBRARY-CLIP 0 cr] shot_{idx:02d} <- Flow_Library/{lib_name} ({start_s:.1f}s +{len_s:.1f}s)")
                    ok = slice_local_video(lib_path, out_mp4, start_sec=start_s, clip_len=len_s, zoom=float(shot.get("slice_zoom", 1.0)))
                else:
                    print(f"  [LIBRARY-CLIP] Missing file in 04_SHARED_ASSETS/Flow_Library/: {lib_name}")
            elif vtype == "screen_video" and shot.get("url"):
                print(f"  [SCREEN-VIDEO] shot_{idx:02d} -> {shot['url']}")
                ok = capture_scrolling_web_video(shot["url"], find_chrome(cfg), out_mp4)
            elif vtype == "stock_video":
                query = shot.get("search_query", "technology")
                if pexels_key:
                    ok = download_pexels_video(query, pexels_key, out_mp4)
                if not ok and pixabay_key:
                    ok = download_pixabay_video(query, pixabay_key, out_mp4)
                if not ok and shutil.which("yt-dlp"):
                    fb = {**shot, "search_query": shot.get("yt_fallback_query") or f"{query} free stock video footage no copyright"}
                    ok = fetch_yt_clip_for_shot(fb, out_mp4, used_offsets, cache_dir)
            elif vtype == "yt_clip":
                if not shutil.which("yt-dlp"):
                    raise RuntimeError("yt-dlp is required for yt_clip shots. Run: pip install yt-dlp")
                ok = fetch_yt_clip_for_shot(shot, out_mp4, used_offsets, cache_dir)
            elif vtype == "ai_video":
                print(f"  [AI-VIDEO] shot_{idx:02d} awaiting Google Flow clip at shot_{idx:02d}.mp4")
            elif shot.get("search_query") or shot.get("url"):
                ok = fetch_yt_clip_for_shot(shot, out_mp4, used_offsets, cache_dir)

            if ok:
                print(f"    -> saved {out_mp4.name} ({out_mp4.stat().st_size / 1024:.0f} KB)")
                ready += 1
            else:
                failed.append(idx)

    print(f"Summary: {ready}/{len(shots)} real video clips ready.")
    if failed:
        print(f"Pending/missing shots: {failed}")
        sys.exit(2)


if __name__ == "__main__":
    main()
