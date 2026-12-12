"""
Persistent Chrome Browser Session Manager & YouTube Studio Shorts Auto-Uploader.
Works just like `flow-mcp login`:
  - Opens a REAL normal Google Chrome window (no automation banner) with an isolated per-channel
    profile directory (`<workspace>/youtube_sessions/<channel_key>/`).
  - You sign into each YouTube channel ONCE; Chrome remembers cookies, 2FA, and the exact channel.
  - Uploads QA-verified Shorts automatically via Playwright CDP connected to your saved real Chrome
    session, filling Title, Description, Not-Made-for-Kids, Altered/AI Content disclosure, Tags,
    and Visibility (Public / Unlisted / Private), then returns the live YouTube Shorts video ID.

Usage:
    python yt_browser_session.py login --workspace . --channel health
    python yt_browser_session.py status --workspace .
    python yt_browser_session.py logout --workspace . --channel health
"""
import argparse
import datetime
import json
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

import requests

from _common import find_chrome, load_config, resolve_workspace


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def session_dir_for(ws: Path, channel_key: str, session_dir_rel: Optional[str] = None) -> Path:
    if session_dir_rel:
        p = Path(session_dir_rel).expanduser()
        return p if p.is_absolute() else (ws / p)
    safe_key = re.sub(r"[^a-zA-Z0-9_\-]+", "_", channel_key.strip().lower()).strip("_") or "main"
    return ws / "youtube_sessions" / safe_key


def read_session_meta(sdir: Path) -> dict:
    meta_path = sdir / "session_meta.json"
    if meta_path.exists():
        try:
            return json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def is_session_ready(sdir: Path) -> bool:
    meta = read_session_meta(sdir)
    return bool(meta.get("verified"))


def launch_real_chrome(chrome_exe: str, profile_dir: Path, url: str, port: int) -> subprocess.Popen:
    profile_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        chrome_exe,
        f"--user-data-dir={profile_dir}",
        f"--remote-debugging-port={port}",
        "--no-first-run",
        "--no-default-browser-check",
        "--new-window",
        "--window-position=120,70",
        "--window-size=1280,860",
        url,
    ]
    kwargs = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if sys.platform == "win32":
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = 1  # SW_SHOWNORMAL (prevent inheriting SW_HIDE from background shell)
        kwargs["startupinfo"] = si
        kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS
    return subprocess.Popen(cmd, **kwargs)


def wait_for_cdp(port: int, timeout_sec: float = 20.0) -> bool:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        try:
            r = requests.get(f"http://127.0.0.1:{port}/json/version", timeout=1.5)
            if r.status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(0.4)
    return False


def poll_studio_channel_id(port: int) -> tuple[str, str, str]:
    """Return (channel_id, url, title) if any Chrome tab is on studio.youtube.com/channel/UC..."""
    try:
        r = requests.get(f"http://127.0.0.1:{port}/json/list", timeout=1.5)
        if r.status_code != 200:
            return "", "", ""
        for tab in r.json():
            url = str(tab.get("url", ""))
            m = re.search(r"studio\.youtube\.com/channel/(UC[A-Za-z0-9_-]+)", url)
            if m:
                return m.group(1), url, str(tab.get("title", ""))
    except Exception:
        pass
    return "", "", ""


def save_session_metadata(ws: Path, channel_key: str, sdir: Path, channel_id: str, studio_url: str, page_title: str) -> None:
    meta = {
        "channel_key": channel_key,
        "channel_id": channel_id,
        "studio_url": studio_url,
        "page_title": page_title,
        "verified": True,
        "logged_in_at": datetime.datetime.now().isoformat(timespec="seconds"),
    }
    (sdir / "session_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Persist channel_id & session_dir into workspace config.json
    cfg_path = ws / "config.json"
    if cfg_path.exists():
        full_cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        yt = full_cfg.setdefault("youtube_upload", {})
        ch_map = yt.setdefault("channels", {})
        entry = ch_map.setdefault(channel_key, {})
        if channel_id:
            entry["channel_id"] = channel_id
        try:
            rel_sdir = sdir.resolve().relative_to(ws.resolve()).as_posix()
        except ValueError:
            rel_sdir = str(sdir)
        entry["session_dir"] = rel_sdir
        if not entry.get("display_name"):
            entry["display_name"] = channel_key
        if not yt.get("default_channel"):
            yt["default_channel"] = channel_key
        cfg_path.write_text(json.dumps(full_cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def login_channel(
    ws: Path,
    channel_key: str,
    session_dir_rel: Optional[str] = None,
    timeout_sec: int = 300,
    keep_open_sec: float = 2.0,
) -> dict:
    cfg = load_config(ws)
    chrome_exe = find_chrome(cfg)
    sdir = session_dir_for(ws, channel_key, session_dir_rel)
    port = find_free_port()

    print("=" * 68, flush=True)
    print(f"YOUTUBE CHANNEL LOGIN — [{channel_key}]", flush=True)
    print("=" * 68, flush=True)
    print(f"  Session folder : {sdir}", flush=True)
    print("  1. หน้าต่าง Google Chrome จะเปิดไปที่ https://studio.youtube.com", flush=True)
    print("  2. ล็อกอินบัญชี Google และเลือกช่อง YouTube ที่ต้องการ (รองรับ 2FA / Brand Account)", flush=True)
    print("  3. เมื่อเข้าหน้า Dashboard ของ YouTube Studio แล้ว ระบบจะตรวจจับ Channel ID และจำ Session ให้อัตโนมัติ!", flush=True)
    print("=" * 68, flush=True)

    proc = launch_real_chrome(chrome_exe, sdir, "https://studio.youtube.com", port)
    if not wait_for_cdp(port, timeout_sec=20.0):
        print("[WARN] Could not attach to Chrome debug port; waiting for you to sign in and close Chrome...")
        proc.wait(timeout=timeout_sec)
        if is_session_ready(sdir):
            save_session_metadata(ws, channel_key, sdir, "", "https://studio.youtube.com", "YouTube Studio")
            return read_session_meta(sdir)
        raise RuntimeError("Chrome closed before login could be confirmed.")

    deadline = time.time() + timeout_sec
    detected_cid, detected_url, detected_title = "", "", ""
    while time.time() < deadline:
        if proc.poll() is not None:
            break
        cid, url, title = poll_studio_channel_id(port)
        if cid:
            detected_cid, detected_url, detected_title = cid, url, title
            print(f"  [DETECTED] YouTube Studio signed in! Channel ID: {cid}")
            time.sleep(keep_open_sec)  # Allow Chrome to flush cookies to disk
            break
        time.sleep(1.5)

    # Terminate cleanly so session lock releases cleanly
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=6)
        except subprocess.TimeoutExpired:
            proc.kill()

    if not detected_cid and not is_session_ready(sdir):
        raise RuntimeError(f"Login timed out ({timeout_sec}s) before reaching YouTube Studio dashboard.")

    save_session_metadata(ws, channel_key, sdir, detected_cid, detected_url or "https://studio.youtube.com", detected_title or "YouTube Studio")
    meta = read_session_meta(sdir)
    print(f"[OK] Saved persistent YouTube session for [{channel_key}] -> {sdir}")
    if detected_cid:
        print(f"     Channel ID locked: {detected_cid} (https://studio.youtube.com/channel/{detected_cid})")
    return meta


def upload_via_saved_session(
    ws: Path,
    ep_dir: Path,
    payload: dict,
    ch_key: str,
    ch_prof: dict,
    timeout_sec: int = 300,
) -> str:
    """Upload payload['video_file'] to YouTube Studio using the saved per-channel Chrome session."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError("Playwright is required for browser_session uploads. Run: pip install playwright") from exc

    cfg = load_config(ws)
    chrome_exe = find_chrome(cfg)
    sdir = session_dir_for(ws, ch_key, ch_prof.get("session_dir"))
    if not is_session_ready(sdir):
        raise FileNotFoundError(
            f"No saved Chrome session for channel [{ch_key}] at {sdir}.\n"
            f'Please sign in once first: python upload_youtube.py login --workspace "{ws}" --channel {ch_key}'
        )

    meta = read_session_meta(sdir)
    expected_cid = (ch_prof.get("channel_id") or meta.get("channel_id") or "").strip()
    start_url = f"https://studio.youtube.com/channel/{expected_cid}" if expected_cid else "https://studio.youtube.com"
    port = find_free_port()

    print(f"Launching saved Chrome session for [{ch_key}] ({sdir.name})...")
    proc = launch_real_chrome(chrome_exe, sdir, start_url, port)
    if not wait_for_cdp(port, timeout_sec=25.0):
        proc.terminate()
        raise RuntimeError("Could not connect to Chrome CDP port (close any Chrome window already using this channel profile and retry).")

    video_id = ""
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
            ctx = browser.contexts[0] if browser.contexts else browser.new_context()
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.set_default_timeout(30_000)

            # Wait for Studio dashboard (detect expired session immediately)
            page.wait_for_load_state("domcontentloaded", timeout=30_000)
            time.sleep(3.0)
            cur_url = page.url
            if "accounts.google.com" in cur_url or "signin" in cur_url.lower():
                raise RuntimeError(
                    f"Saved session for [{ch_key}] expired (redirected to Google sign-in). "
                    f'Re-login once: python upload_youtube.py login --workspace "{ws}" --channel {ch_key}'
                )

            # Wait up to 20s for studio.youtube.com/channel/UC...
            for _ in range(20):
                cur_url = page.url
                if "studio.youtube.com/channel/UC" in cur_url:
                    break
                if "accounts.google.com" in cur_url:
                    raise RuntimeError(f"Saved session for [{ch_key}] requires sign-in.")
                time.sleep(1.0)

            m_cid = re.search(r"studio\.youtube\.com/channel/(UC[A-Za-z0-9_-]+)", page.url)
            live_cid = m_cid.group(1) if m_cid else ""
            if expected_cid and live_cid and live_cid != expected_cid:
                raise RuntimeError(
                    f"CHANNEL_MISMATCH: Saved Chrome session opened {live_cid}, expected [{ch_key}] ({expected_cid})! Aborted safely."
                )
            print(f"  [OK] Signed into YouTube Studio (channel_id={live_cid or 'detected'})")

            # 1. Click Create -> Upload videos
            create_btn = page.locator("#create-icon, ytcp-button#create-icon, button[aria-label='Create'], button[aria-label='สร้าง']").first
            create_btn.wait_for(state="visible", timeout=25_000)
            create_btn.click()
            time.sleep(0.8)

            upload_item = page.locator("#text-item-0, tp-yt-paper-item:has-text('Upload videos'), tp-yt-paper-item:has-text('อัปโหลดวิดีโอ')").first
            upload_item.wait_for(state="visible", timeout=10_000)
            upload_item.click()
            time.sleep(1.0)

            # 2. Attach MP4 file
            file_input = page.locator("input[type='file']").first
            file_input.set_input_files(payload["video_file"])
            print(f"  [OK] Uploading file: {Path(payload['video_file']).name}")

            # 3. Wait for Details dialog (Title & Description textboxes)
            title_box = page.locator("#textbox").nth(0)
            title_box.wait_for(state="visible", timeout=45_000)
            time.sleep(1.2)

            # Fill Title
            title_box.click()
            page.keyboard.press("Control+A")
            page.keyboard.press("Backspace")
            page.keyboard.insert_text(payload["title"])
            print(f"  [OK] Filled Title: {payload['title']}")

            # Fill Description
            desc_box = page.locator("#textbox").nth(1)
            desc_box.click()
            page.keyboard.press("Control+A")
            page.keyboard.press("Backspace")
            page.keyboard.insert_text(payload["description"])
            print("  [OK] Filled Description")

            # 3B. Optional Custom 9:16 Thumbnail upload (supported on verified YouTube Studio Desktop)
            thumb_file = (payload.get("thumbnail_file") or "").strip()
            if thumb_file and Path(thumb_file).exists():
                try:
                    thumb_input = page.locator(
                        "ytcp-video-thumbnail-with-info input#file-loader, "
                        "ytcp-still-cell input#file-loader, "
                        "#still-picker input[type='file'], "
                        "input#file-loader[accept*='image']"
                    ).first
                    if thumb_input.count() > 0:
                        thumb_input.set_input_files(thumb_file)
                        time.sleep(1.0)
                        print(f"  [OK] Uploaded custom Shorts thumbnail: {Path(thumb_file).name}")
                except Exception as exc:
                    print(f"  [WARN] Custom thumbnail input unavailable or skipped ({exc})")

            # 4. Made for Kids = No
            mfk_name = "VIDEO_MADE_FOR_KIDS_MFK" if payload.get("made_for_kids") else "VIDEO_MADE_FOR_KIDS_NOT_MFK"
            mfk_radio = page.locator(f"tp-yt-paper-radio-button[name='{mfk_name}']").first
            mfk_radio.scroll_into_view_if_needed()
            mfk_radio.click()
            print(f"  [OK] Set Made for Kids = {payload.get('made_for_kids', False)}")

            # 5. Expand Show More -> Altered/Synthetic AI Disclosure + Tags
            show_more = page.locator("#toggle-button").first
            if show_more.is_visible():
                show_more.scroll_into_view_if_needed()
                show_more.click()
                time.sleep(0.8)

            if payload.get("contains_synthetic_media"):
                ai_yes = page.locator(
                    "tp-yt-paper-radio-button[name='VIDEO_HAS_ALTERED_CONTENT_YES'], "
                    "ytcp-altered-content-select tp-yt-paper-radio-button:first-of-type"
                ).first
                try:
                    ai_yes.scroll_into_view_if_needed(timeout=4000)
                    ai_yes.click(timeout=4000)
                    print("  [OK] Enabled Altered/Synthetic AI Content Disclosure")
                except Exception as exc:
                    print(f"  [WARN] Could not toggle Altered Content radio automatically ({exc}); double-check in Studio.")

            if payload.get("tags"):
                tag_input = page.locator("ytcp-form-input-container#tags-container input#text-input, input[aria-label='Tags'], input[aria-label='แท็ก']").first
                try:
                    tag_input.scroll_into_view_if_needed(timeout=4000)
                    tag_input.click(timeout=4000)
                    tag_input.fill(", ".join(payload["tags"]))
                    page.keyboard.press("Enter")
                    print(f"  [OK] Filled {len(payload['tags'])} tags")
                except Exception as exc:
                    print(f"  [WARN] Could not fill tags automatically ({exc})")

            # Grab generated video URL/ID from preview link
            for _ in range(15):
                link_loc = page.locator("a[href*='youtu.be/'], a[href*='youtube.com/shorts/']").first
                try:
                    if link_loc.is_visible(timeout=1000):
                        href = link_loc.get_attribute("href") or ""
                        m = re.search(r"(?:youtu\.be/|shorts/)([A-Za-z0-9_-]{11})", href)
                        if m:
                            video_id = m.group(1)
                            break
                except Exception:
                    pass
                time.sleep(1.0)

            # 6. Click Next x3 (Details -> Video Elements -> Checks -> Visibility)
            next_btn = page.locator("#next-button").first
            for step_i in range(3):
                next_btn.wait_for(state="visible", timeout=15_000)
                next_btn.click()
                time.sleep(1.0)

            # 7. Select Visibility (PUBLIC / UNLISTED / PRIVATE)
            vis_name = payload.get("privacy_status", "public").strip().upper()
            if vis_name not in ("PUBLIC", "UNLISTED", "PRIVATE"):
                vis_name = "PUBLIC"
            vis_radio = page.locator(f"tp-yt-paper-radio-button[name='{vis_name}']").first
            vis_radio.wait_for(state="visible", timeout=15_000)
            vis_radio.click()
            print(f"  [OK] Selected visibility: {vis_name}")
            time.sleep(0.8)

            # Wait until upload finishes (progress bar done / #done-button enabled)
            done_btn = page.locator("#done-button").first
            wait_end = time.time() + timeout_sec
            while time.time() < wait_end:
                disabled = done_btn.get_attribute("disabled")
                aria_dis = done_btn.get_attribute("aria-disabled")
                if disabled is None and aria_dis != "true":
                    break
                time.sleep(2.0)

            done_btn.click()
            print("  [OK] Clicked Publish / Save (#done-button)")
            time.sleep(5.0)

            # Final attempt to read video_id from post-publish share dialog if missed earlier
            if not video_id:
                for sel in ("a[href*='youtu.be/']", "a[href*='youtube.com/shorts/']", "#share-url"):
                    try:
                        loc = page.locator(sel).first
                        if loc.is_visible(timeout=2000):
                            txt = (loc.get_attribute("href") or "") + " " + (loc.inner_text() or "")
                            m = re.search(r"(?:youtu\.be/|shorts/)([A-Za-z0-9_-]{11})", txt)
                            if m:
                                video_id = m.group(1)
                                break
                    except Exception:
                        pass

            browser.close()
    except Exception as exc:
        # Save debug screenshot if possible before exiting
        try:
            with sync_playwright() as pw:
                b = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
                if b.contexts and b.contexts[0].pages:
                    dbg = ep_dir / "yt_upload_debug.png"
                    b.contexts[0].pages[0].screenshot(path=str(dbg))
                    print(f"  [DEBUG] Saved failure screenshot -> {dbg}")
                b.close()
        except Exception:
            pass
        raise exc
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=6)
            except subprocess.TimeoutExpired:
                proc.kill()

    if not video_id:
        raise RuntimeError("Upload clicked Publish, but could not capture final video_id automatically. Check YouTube Studio and run record-upload.")
    return video_id


def cmd_status(args) -> int:
    ws = resolve_workspace(args.workspace)
    cfg = load_config(ws)
    yt = cfg.get("youtube_upload") or {}
    ch_map = yt.get("channels") or {"main": {"display_name": "Main Channel"}}
    def_ch = yt.get("default_channel", "main")
    print("=" * 76)
    print(f"YOUTUBE PERSISTENT BROWSER SESSIONS — {ws}")
    print("=" * 76)
    for k, v in ch_map.items():
        sdir = session_dir_for(ws, k, (v or {}).get("session_dir"))
        meta = read_session_meta(sdir)
        ready = is_session_ready(sdir)
        star = "*" if k == def_ch else " "
        state = f"SESSION READY ({meta.get('logged_in_at', 'saved')})" if ready else "NOT LOGGED IN"
        cid = (v or {}).get("channel_id") or meta.get("channel_id") or "-"
        disp = (v or {}).get("display_name") or k
        print(f" {star} [{k:<12}] {disp} | {state} | channel_id={cid}")
        print(f"               Folder: {sdir}")
    print("=" * 76)
    return 0


def cmd_login(args) -> int:
    ws = resolve_workspace(args.workspace)
    cfg = load_config(ws)
    yt = cfg.get("youtube_upload") or {}
    ch_key = (args.channel or yt.get("default_channel") or "main").strip().lower()
    ch_entry = (yt.get("channels") or {}).get(ch_key) or {}
    login_channel(ws, ch_key, session_dir_rel=ch_entry.get("session_dir"), timeout_sec=args.timeout)
    return 0


def cmd_logout(args) -> int:
    ws = resolve_workspace(args.workspace)
    cfg = load_config(ws)
    yt = cfg.get("youtube_upload") or {}
    ch_key = (args.channel or yt.get("default_channel") or "main").strip().lower()
    ch_entry = (yt.get("channels") or {}).get(ch_key) or {}
    sdir = session_dir_for(ws, ch_key, ch_entry.get("session_dir"))
    if sdir.exists():
        shutil.rmtree(sdir)
        print(f"[OK] Cleared saved browser session for [{ch_key}]: {sdir}")
    else:
        print(f"[SKIP] No saved session folder found for [{ch_key}]: {sdir}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Persistent Chrome Session Manager for Multi-Channel YouTube Shorts")
    sub = parser.add_subparsers(dest="command", required=True)

    p_login = sub.add_parser("login", help="Open real Chrome to sign in and remember session for a YouTube channel")
    p_login.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_login.add_argument("--channel", default=None, help="Channel key (e.g., main, tech, health)")
    p_login.add_argument("--timeout", type=int, default=300, help="Max wait seconds for sign-in (default 300s)")
    p_login.set_defaults(func=cmd_login)

    p_st = sub.add_parser("status", help="Show saved login session status for all YouTube channels")
    p_st.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_st.set_defaults(func=cmd_status)

    p_out = sub.add_parser("logout", help="Delete saved Chrome session for a specific YouTube channel")
    p_out.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_out.add_argument("--channel", required=True, help="Channel key to clear")
    p_out.set_defaults(func=cmd_logout)

    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
