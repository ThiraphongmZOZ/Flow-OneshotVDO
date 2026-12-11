"""
YouTube Shorts Auto-Uploader (Dual-Mode: YouTube Data API v3 Primary + Browser Studio Fallback).
Includes a 3-layer Safety Gate (QA Pass required, Duplicate Upload lock, --dry-run preview),
automatic AI disclosure (status.containsSyntheticMedia), first-comment posting,
Published_Archive backup, and automatic EPISODE_LOG.md + Content_Tracker.csv sync.

Usage:
    # 1. One-time OAuth 2.0 login (requires youtube_client_secret.json in workspace)
    python upload_youtube.py auth --workspace .

    # 2. Preview upload payload without uploading (0 API calls)
    python upload_youtube.py upload ./03_EPISODES/EP01_Topic --workspace . --dry-run

    # 3. Upload to YouTube Shorts (API v3 primary; exits 3 + writes browser payload if API not set up)
    python upload_youtube.py upload ./03_EPISODES/EP01_Topic --workspace . [--privacy public|unlisted|private] [--publish-at ISO]

    # 4. Prepare payload explicitly for Browser Subagent (studio.youtube.com)
    python upload_youtube.py prepare-browser ./03_EPISODES/EP01_Topic --workspace .

    # 5. Record a completed Browser Studio upload into receipt, EPISODE_LOG.md, and Content_Tracker.csv
    python upload_youtube.py record-upload ./03_EPISODES/EP01_Topic --workspace . --video-id <ID> --privacy public --mode browser
"""
import argparse
import csv
import datetime
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Optional

from _common import load_config, resolve_workspace
from log_episode import upsert_from_episode_dir

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]

DEFAULT_YT_CFG = {
    "enabled": False,
    "mode": "api",
    "fallback_to_browser": True,
    "default_privacy": "public",
    "default_category_id": "28",
    "default_language": "th",
    "made_for_kids": False,
    "auto_ai_disclosure": True,
    "auto_post_first_comment": True,
    "archive_after_upload": True,
    "client_secret_file": "youtube_client_secret.json",
    "token_file": "youtube_token.json",
    "default_publish_time": "18:00",
    "default_timezone": "+07:00",
}


def get_yt_cfg(ws: Path) -> dict:
    cfg = load_config(ws)
    merged = dict(DEFAULT_YT_CFG)
    merged.update(cfg.get("youtube_upload") or {})
    return merged


def resolve_secret_path(ws: Path, rel_or_abs: str) -> Path:
    p = Path(rel_or_abs).expanduser()
    return p if p.is_absolute() else (ws / p)


def find_final_mp4(ws: Path, ep_dir: Path) -> Optional[Path]:
    for folder in (ws / "05_EXPORTS_READY" / "To_Publish", ws / "05_EXPORTS_READY" / "Published_Archive"):
        cand = folder / f"{ep_dir.name}_FINAL.mp4"
        if cand.exists() and cand.stat().st_size > 100_000:
            return cand
    return None


def clean_title(raw: str) -> str:
    t = re.sub(r"\s+", " ", (raw or "").strip())
    if not t:
        t = "Tech Short #shorts"
    if "#shorts" not in t.lower() and len(t) <= 92:
        t = f"{t} #shorts"
    if len(t) > 100:
        t = t[:97].rstrip() + "..."
    return t


def build_description(manifest: dict) -> str:
    pub = manifest.get("publishing") or {}
    explicit = (pub.get("yt_description") or "").strip()
    if explicit:
        desc = explicit
    else:
        parts = []
        caption = (pub.get("tiktok_caption") or "").strip()
        if caption:
            parts.append(caption)
        else:
            title = (manifest.get("title") or "").strip()
            note = (manifest.get("summary_note") or "").strip()
            if title:
                parts.append(title)
            if note:
                parts.append(note)

        links = []
        aff_url = (pub.get("affiliate_url") or "").strip()
        aff_name = (pub.get("affiliate_product") or "").strip()
        if aff_url and aff_url != "-":
            lbl = f"พิกัดสินค้า ({aff_name}): " if (aff_name and aff_name != "-") else "พิกัดสินค้า: "
            links.append(f"{lbl}{aff_url}")
        ref_url = (manifest.get("reference_url") or "").strip()
        if ref_url and ref_url.startswith(("http://", "https://")) and "flow.google.com" not in ref_url and ref_url != aff_url:
            links.append(f"แหล่งข้อมูล / เครื่องมือ: {ref_url}")
        if links:
            parts.append("\n".join(links))

        pinned = (pub.get("yt_pinned_comment") or "").strip()
        if pinned and pinned not in "\n".join(parts):
            parts.append(pinned)

        desc = "\n\n".join(p for p in parts if p)

    if "#shorts" not in desc.lower():
        desc = (desc + "\n\n#shorts").strip()
    return desc[:4950]


def build_tags(manifest: dict, description: str) -> list[str]:
    pub = manifest.get("publishing") or {}
    raw_tags = pub.get("yt_tags")
    candidates: list[str] = []
    if isinstance(raw_tags, list):
        candidates.extend(str(t).strip().lstrip("#") for t in raw_tags if str(t).strip())
    # Extract hashtags from description/caption as supplemental tags
    for m in re.findall(r"#([A-Za-z0-9_\u0E00-\u0E7F]+)", description + " " + str(pub.get("tiktok_caption", ""))):
        candidates.append(m.strip())
    candidates.extend(["shorts", "YouTubeShorts"])

    seen = set()
    tags = []
    char_budget = 0
    for tag in candidates:
        low = tag.lower()
        if not tag or low in seen or len(tag) > 30:
            continue
        # YouTube enforces a 500-char total tag limit
        if char_budget + len(tag) + 2 > 460:
            break
        seen.add(low)
        tags.append(tag)
        char_budget += len(tag) + 2
    return tags


def build_youtube_payload(
    ws: Path,
    ep_dir: Path,
    manifest: dict,
    yt_cfg: dict,
    privacy_override: Optional[str] = None,
    publish_at_override: Optional[str] = None,
    no_comment: bool = False,
) -> dict:
    pub = manifest.get("publishing") or {}
    title = clean_title(pub.get("yt_title") or manifest.get("title") or ep_dir.name)
    description = build_description(manifest)
    tags = build_tags(manifest, description)
    category_id = str(pub.get("yt_category_id") or yt_cfg.get("default_category_id", "28"))
    language = str(yt_cfg.get("default_language", "th"))
    made_for_kids = bool(pub.get("yt_made_for_kids", yt_cfg.get("made_for_kids", False)))

    has_ai_media = any(
        (s.get("visual_type") in ("ai_video", "flow_slice", "library_clip", "ai_image"))
        for s in (manifest.get("shots") or [])
    )
    if "yt_contains_synthetic_media" in pub:
        contains_synthetic = bool(pub["yt_contains_synthetic_media"])
    else:
        contains_synthetic = bool(yt_cfg.get("auto_ai_disclosure", True) and has_ai_media)

    publish_at = (publish_at_override or pub.get("yt_publish_at") or "").strip()
    privacy = (privacy_override or pub.get("yt_privacy") or yt_cfg.get("default_privacy", "public")).strip().lower()
    if privacy not in ("public", "unlisted", "private"):
        privacy = "public"
    if publish_at:
        # YouTube Data API v3 requires privacyStatus='private' whenever publishAt is supplied
        privacy = "private"

    first_comment = ""
    if not no_comment and yt_cfg.get("auto_post_first_comment", True):
        first_comment = (pub.get("yt_pinned_comment") or "").strip()

    mp4_path = find_final_mp4(ws, ep_dir)
    return {
        "episode_id": manifest.get("episode_id") or ep_dir.name.split("_")[0],
        "episode_dir": str(ep_dir),
        "video_file": str(mp4_path) if mp4_path else "",
        "title": title,
        "description": description,
        "tags": tags,
        "category_id": category_id,
        "default_language": language,
        "privacy_status": privacy,
        "publish_at": publish_at,
        "made_for_kids": made_for_kids,
        "contains_synthetic_media": contains_synthetic,
        "first_comment": first_comment,
    }


def check_safety_gates(ws: Path, ep_dir: Path, payload: dict, skip_qa: bool = False, force: bool = False) -> list[str]:
    errors = []
    vf = Path(payload["video_file"]) if payload.get("video_file") else None
    if not vf or not vf.exists():
        errors.append(f"Final MP4 not found for {ep_dir.name} (expected in 05_EXPORTS_READY/To_Publish/).")

    if not skip_qa:
        qa_path = ep_dir / "qa_report.json"
        if not qa_path.exists():
            errors.append("QA Gate blocked: qa_report.json missing. Run qa_check.py first.")
        else:
            qa = json.loads(qa_path.read_text(encoding="utf-8"))
            if not qa.get("passed_technical"):
                errors.append(f"QA Gate blocked: qa_report.json failed ({qa.get('issues')}).")
            static_shots = (qa.get("metrics") or {}).get("static_image_shots") or []
            if static_shots:
                errors.append(f"QA Gate blocked: static image shots present ({static_shots}).")

    receipt_path = ep_dir / "upload_receipt.json"
    if receipt_path.exists() and not force:
        prev = json.loads(receipt_path.read_text(encoding="utf-8"))
        errors.append(
            f"Duplicate Upload Gate blocked: already uploaded on {prev.get('uploaded_at')} -> {prev.get('shorts_url')} (use --force to re-upload)."
        )
    return errors


def print_payload_preview(payload: dict) -> None:
    print("=" * 68)
    print(f"YOUTUBE SHORTS UPLOAD PAYLOAD — {payload['episode_id']}")
    print("=" * 68)
    print(f"  Video File      : {payload['video_file']}")
    print(f"  Title ({len(payload['title'])}/100) : {payload['title']}")
    print(f"  Privacy         : {payload['privacy_status']}" + (f" (Scheduled: {payload['publish_at']})" if payload['publish_at'] else ""))
    print(f"  Category / Lang : {payload['category_id']} / {payload['default_language']}")
    print(f"  Made for Kids   : {payload['made_for_kids']}")
    print(f"  AI Disclosure   : containsSyntheticMedia={payload['contains_synthetic_media']}")
    print(f"  Tags ({len(payload['tags'])})       : {', '.join(payload['tags'][:12])}")
    print(f"  First Comment   : {payload['first_comment'] or '(none)'}")
    print("-" * 68)
    print("  Description:")
    for ln in payload["description"].splitlines():
        print(f"    {ln}")
    print("=" * 68)


def update_tracker_published(ws: Path, ep_id: str, status_label: str) -> None:
    csv_path = ws / "01_BRANDING_AND_PLAN" / "Content_Tracker.csv"
    if not csv_path.exists() or not ep_id:
        return
    rows = list(csv.DictReader(csv_path.open("r", encoding="utf-8-sig", newline="")))
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    today = datetime.date.today().isoformat()
    for row in rows:
        if row.get("Episode_ID", "").upper() == ep_id.upper():
            row["Status"] = status_label
            if not row.get("Publish_Date"):
                row["Publish_Date"] = today
            break
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def finalize_upload_record(
    ws: Path,
    ep_dir: Path,
    payload: dict,
    video_id: str,
    mode: str,
    first_comment_id: str = "",
    yt_cfg: Optional[dict] = None,
) -> Path:
    cfg = yt_cfg or get_yt_cfg(ws)
    vid = video_id.strip()
    # Extract raw video ID if user/subagent passed full URL
    m = re.search(r"(?:shorts/|v=|youtu\.be/)([A-Za-z0-9_-]{11})", vid)
    if m:
        vid = m.group(1)

    shorts_url = f"https://youtube.com/shorts/{vid}"
    watch_url = f"https://www.youtube.com/watch?v={vid}"
    studio_url = f"https://studio.youtube.com/video/{vid}/edit"
    status_label = "Scheduled" if payload.get("publish_at") else ("Published" if payload.get("privacy_status") == "public" else f"Uploaded_{payload.get('privacy_status', 'private').title()}")

    receipt = {
        "episode_id": payload["episode_id"],
        "video_id": vid,
        "shorts_url": shorts_url,
        "watch_url": watch_url,
        "studio_url": studio_url,
        "title": payload["title"],
        "privacy_status": payload["privacy_status"],
        "publish_at": payload.get("publish_at", ""),
        "contains_synthetic_media": payload["contains_synthetic_media"],
        "mode": mode,
        "first_comment_id": first_comment_id,
        "uploaded_at": datetime.datetime.now().isoformat(timespec="seconds"),
    }
    receipt_path = ep_dir / "upload_receipt.json"
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Copy MP4 into Published_Archive
    if cfg.get("archive_after_upload", True) and payload.get("video_file"):
        src_mp4 = Path(payload["video_file"])
        if src_mp4.exists():
            arch_dir = ws / "05_EXPORTS_READY" / "Published_Archive"
            arch_dir.mkdir(parents=True, exist_ok=True)
            dst = arch_dir / src_mp4.name
            if src_mp4.resolve() != dst.resolve():
                shutil.copy2(src_mp4, dst)

    # Sync EPISODE_LOG.md and Content_Tracker.csv
    try:
        upsert_from_episode_dir(ws, ep_dir, status_override=status_label)
    except Exception as exc:
        print(f"[WARN] Could not update EPISODE_LOG.md: {exc}")
    update_tracker_published(ws, payload["episode_id"], status_label)

    print(f"[SUCCESS] Recorded YouTube Shorts upload ({status_label}): {shorts_url}")
    print(f"          Studio URL : {studio_url}")
    print(f"          Receipt    : {receipt_path}")
    return receipt_path


def get_youtube_service(ws: Path, yt_cfg: dict, interactive_auth: bool = False):
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError as exc:
        raise RuntimeError(
            "Google API libraries not installed. Run: pip install google-api-python-client google-auth-oauthlib google-auth-httplib2"
        ) from exc

    secret_path = resolve_secret_path(ws, yt_cfg.get("client_secret_file", "youtube_client_secret.json"))
    token_path = resolve_secret_path(ws, yt_cfg.get("token_file", "youtube_token.json"))

    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            token_path.write_text(creds.to_json(), encoding="utf-8")
        elif interactive_auth:
            if not secret_path.exists():
                raise FileNotFoundError(
                    f"Missing OAuth client file: {secret_path}\n"
                    "Download Desktop OAuth JSON from Google Cloud Console (YouTube Data API v3) and save it there."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(secret_path), SCOPES)
            creds = flow.run_local_server(port=0)
            token_path.write_text(creds.to_json(), encoding="utf-8")
        else:
            raise FileNotFoundError(
                f"YouTube OAuth token missing or expired ({token_path}). Run: python upload_youtube.py auth --workspace \"{ws}\""
            )

    return build("youtube", "v3", credentials=creds)


def write_browser_payload(ep_dir: Path, payload: dict) -> Path:
    out = ep_dir / "youtube_browser_payload.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def cmd_auth(args) -> int:
    ws = resolve_workspace(args.workspace)
    yt_cfg = get_yt_cfg(ws)
    yt = get_youtube_service(ws, yt_cfg, interactive_auth=True)
    resp = yt.channels().list(part="snippet", mine=True).execute()
    items = resp.get("items") or []
    ch_title = items[0]["snippet"]["title"] if items else "(Unknown Channel)"
    print(f"[OK] Authenticated YouTube Data API v3 for channel: {ch_title}")
    print(f"     Token saved: {resolve_secret_path(ws, yt_cfg['token_file'])}")
    return 0


def cmd_prepare_browser(args) -> int:
    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    yt_cfg = get_yt_cfg(ws)
    manifest = json.loads((ep_dir / "manifest.json").read_text(encoding="utf-8"))
    payload = build_youtube_payload(ws, ep_dir, manifest, yt_cfg, args.privacy, args.publish_at, args.no_comment)

    errors = check_safety_gates(ws, ep_dir, payload, skip_qa=args.skip_qa_gate, force=args.force)
    print_payload_preview(payload)
    if errors:
        print("\n[BLOCKED BY SAFETY GATE]")
        for e in errors:
            print(f"  ! {e}")
        return 2

    out = write_browser_payload(ep_dir, payload)
    print(f"[READY FOR BROWSER STUDIO] Payload saved -> {out}")
    print("Next: stage video_file into browser_sandbox/uploads/, upload on https://studio.youtube.com, then run:")
    print(f'  python upload_youtube.py record-upload "{ep_dir}" --workspace "{ws}" --video-id <ID> --privacy {payload["privacy_status"]} --mode browser')
    return 0


def cmd_record_upload(args) -> int:
    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    yt_cfg = get_yt_cfg(ws)
    manifest = json.loads((ep_dir / "manifest.json").read_text(encoding="utf-8"))
    payload = build_youtube_payload(ws, ep_dir, manifest, yt_cfg, args.privacy, args.publish_at, no_comment=True)
    finalize_upload_record(ws, ep_dir, payload, video_id=args.video_id, mode=args.mode, yt_cfg=yt_cfg)
    return 0


def cmd_upload(args) -> int:
    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    yt_cfg = get_yt_cfg(ws)
    manifest = json.loads((ep_dir / "manifest.json").read_text(encoding="utf-8"))
    payload = build_youtube_payload(ws, ep_dir, manifest, yt_cfg, args.privacy, args.publish_at, args.no_comment)

    print_payload_preview(payload)
    errors = check_safety_gates(ws, ep_dir, payload, skip_qa=args.skip_qa_gate, force=args.force)
    if errors:
        print("\n[BLOCKED BY SAFETY GATE]")
        for e in errors:
            print(f"  ! {e}")
        return 2

    if args.dry_run:
        print("\n[DRY-RUN PASSED] All Safety Gates passed. Zero network calls made.")
        return 0

    mode = (args.mode or yt_cfg.get("mode", "api")).strip().lower()
    if mode == "browser":
        out = write_browser_payload(ep_dir, payload)
        print(f"\n[FALLBACK_TO_BROWSER] Mode set to 'browser'. Payload saved -> {out}")
        return 3

    try:
        from googleapiclient.http import MediaFileUpload
        yt = get_youtube_service(ws, yt_cfg, interactive_auth=False)
    except Exception as exc:
        if yt_cfg.get("fallback_to_browser", True):
            out = write_browser_payload(ep_dir, payload)
            print(f"\n[FALLBACK_TO_BROWSER] YouTube API not ready ({exc}).")
            print(f"Browser Studio payload prepared -> {out}")
            return 3
        print(f"\n[ERROR] YouTube API upload failed: {exc}")
        return 1

    body = {
        "snippet": {
            "title": payload["title"],
            "description": payload["description"],
            "tags": payload["tags"],
            "categoryId": payload["category_id"],
            "defaultLanguage": payload["default_language"],
            "defaultAudioLanguage": payload["default_language"],
        },
        "status": {
            "privacyStatus": payload["privacy_status"],
            "selfDeclaredMadeForKids": payload["made_for_kids"],
            "containsSyntheticMedia": payload["contains_synthetic_media"],
        },
    }
    if payload["publish_at"]:
        body["status"]["publishAt"] = payload["publish_at"]

    print(f"\nUploading {Path(payload['video_file']).name} to YouTube Shorts via Data API v3...")
    media = MediaFileUpload(payload["video_file"], mimetype="video/mp4", chunksize=4 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = req.next_chunk()
        if status:
            print(f"  Upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]
    print(f"  [OK] Uploaded video_id={video_id}")

    comment_id = ""
    if payload["first_comment"] and payload["privacy_status"] in ("public", "unlisted"):
        try:
            c_resp = yt.commentThreads().insert(
                part="snippet",
                body={
                    "snippet": {
                        "videoId": video_id,
                        "topLevelComment": {"snippet": {"textOriginal": payload["first_comment"]}},
                    }
                },
            ).execute()
            comment_id = c_resp.get("id", "")
            print(f"  [OK] Posted first comment (id={comment_id})")
        except Exception as exc:
            print(f"  [WARN] Video uploaded, but posting first comment failed: {exc}")

    finalize_upload_record(ws, ep_dir, payload, video_id=video_id, mode="api", first_comment_id=comment_id, yt_cfg=yt_cfg)
    return 0


def main():
    parser = argparse.ArgumentParser(description="YouTube Shorts Auto-Uploader (API v3 + Browser Fallback)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_auth = sub.add_parser("auth", help="Run one-time OAuth 2.0 login for YouTube Data API v3")
    p_auth.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_auth.set_defaults(func=cmd_auth)

    for name, fn, help_txt in [
        ("upload", cmd_upload, "Upload verified episode MP4 to YouTube Shorts"),
        ("prepare-browser", cmd_prepare_browser, "Prepare verified payload for Browser Subagent upload on studio.youtube.com"),
    ]:
        p = sub.add_parser(name, help=help_txt)
        p.add_argument("episode_dir", type=Path, help="Episode directory")
        p.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
        p.add_argument("--privacy", choices=["public", "unlisted", "private"], default=None, help="Visibility override")
        p.add_argument("--publish-at", default=None, help="Scheduled publish ISO-8601 timestamp (e.g. 2026-12-12T18:00:00+07:00)")
        p.add_argument("--no-comment", action="store_true", help="Skip posting first comment")
        p.add_argument("--skip-qa-gate", action="store_true", help="Bypass QA gate (not recommended)")
        p.add_argument("--force", action="store_true", help="Allow re-upload even if upload_receipt.json exists")
        if name == "upload":
            p.add_argument("--mode", choices=["api", "browser"], default=None, help="Force api or browser mode")
            p.add_argument("--dry-run", action="store_true", help="Validate Safety Gates & preview payload without uploading")
        p.set_defaults(func=fn)

    p_rec = sub.add_parser("record-upload", help="Record a completed Browser Studio upload into receipt & EPISODE_LOG.md")
    p_rec.add_argument("episode_dir", type=Path, help="Episode directory")
    p_rec.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_rec.add_argument("--video-id", required=True, help="YouTube video ID or Shorts URL")
    p_rec.add_argument("--privacy", choices=["public", "unlisted", "private"], default="public", help="Published privacy status")
    p_rec.add_argument("--publish-at", default=None, help="Scheduled publish timestamp if scheduled")
    p_rec.add_argument("--mode", default="browser", help="Upload method label (default: browser)")
    p_rec.set_defaults(func=cmd_record_upload)

    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
