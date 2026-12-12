"""
Multi-Channel YouTube Shorts Auto-Uploader (YouTube Data API v3 Primary + Browser Studio Fallback).
Supports switching cleanly across multiple YouTube channels / Brand Accounts with:
  - Per-channel OAuth tokens (youtube_tokens/<channel>.json) sharing one youtube_client_secret.json
  - 4-layer Safety Gate: QA Pass required, Duplicate Upload lock, Channel Identity Lock, --dry-run preview
  - Automatic AI disclosure (status.containsSyntheticMedia), first-comment posting, Published_Archive backup
  - Automatic EPISODE_LOG.md (with channel tag + live Shorts URL) & Content_Tracker.csv sync

Usage:
    # List all configured YouTube channels and auth status
    python upload_youtube.py channels --workspace .

    # Authorize a specific channel once (OAuth 2.0 Desktop -> youtube_tokens/<channel>.json)
    python upload_youtube.py auth --workspace . --channel health

    # Preview upload payload for a target channel (0 API calls)
    python upload_youtube.py upload ./03_EPISODES/EP01_Topic --workspace . --channel health --dry-run

    # Upload to a target channel (API v3 primary; exits 3 + writes browser payload w/ channel switch hint if API not set up)
    python upload_youtube.py upload ./03_EPISODES/EP01_Topic --workspace . --channel health

    # Record a completed Browser Studio upload into receipt, EPISODE_LOG.md, and Content_Tracker.csv
    python upload_youtube.py record-upload ./03_EPISODES/EP01_Topic --workspace . --channel health --video-id <ID> --mode browser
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
from yt_browser_session import (
    is_session_ready,
    login_channel,
    read_session_meta,
    session_dir_for,
    upload_via_saved_session,
)

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/youtube.readonly",
]

DEFAULT_YT_CFG = {
    "enabled": False,
    "mode": "browser_session",
    "fallback_to_browser": True,
    "default_channel": "main",
    "default_privacy": "public",
    "default_category_id": "28",
    "default_language": "th",
    "made_for_kids": False,
    "auto_ai_disclosure": True,
    "auto_post_first_comment": True,
    "archive_after_upload": True,
    "sessions_dir": "youtube_sessions",
    "client_secret_file": "youtube_client_secret.json",
    "token_file": "youtube_token.json",
    "default_publish_time": "18:00",
    "default_timezone": "+07:00",
    "channels": {},
}


def get_yt_cfg(ws: Path) -> dict:
    cfg = load_config(ws)
    merged = dict(DEFAULT_YT_CFG)
    user_yt = cfg.get("youtube_upload") or {}
    merged.update(user_yt)
    if not isinstance(merged.get("channels"), dict):
        merged["channels"] = {}
    return merged


def resolve_secret_path(ws: Path, rel_or_abs: str) -> Path:
    p = Path(rel_or_abs).expanduser()
    return p if p.is_absolute() else (ws / p)


def resolve_channel_profile(
    ws: Path,
    yt_cfg: dict,
    manifest: Optional[dict] = None,
    channel_override: Optional[str] = None,
) -> tuple[str, dict]:
    """Resolve target channel key & merged profile dict from CLI > manifest > config default."""
    pub = (manifest or {}).get("publishing") or {}
    requested = (
        channel_override
        or (manifest or {}).get("target_channel")
        or pub.get("yt_channel")
        or yt_cfg.get("default_channel")
        or "main"
    ).strip()

    channels = yt_cfg.get("channels") or {}
    matched_key = None
    if requested in channels:
        matched_key = requested
    else:
        req_low = requested.lower()
        for k, v in channels.items():
            if k.lower() == req_low:
                matched_key = k
                break
            if isinstance(v, dict):
                if str(v.get("handle", "")).strip().lower() == req_low or str(v.get("display_name", "")).strip().lower() == req_low:
                    matched_key = k
                    break

    if matched_key is None:
        if channel_override and channels:
            avail = ", ".join(sorted(channels.keys()))
            raise KeyError(
                f"Channel '{channel_override}' not found in config.json -> youtube_upload.channels. "
                f"Available: [{avail}]. Add it with: setup_config.py --add-channel {channel_override} --channel-name \"...\""
            )
        # Graceful fallback for single-channel / legacy config.json
        matched_key = re.sub(r"[^a-zA-Z0-9_\-]+", "_", requested.lower()).strip("_") or "main"
        base = {
            "display_name": matched_key,
            "handle": "",
            "niche": "",
            "default_privacy": yt_cfg.get("default_privacy", "public"),
            "default_category_id": yt_cfg.get("default_category_id", "28"),
            "session_dir": f"youtube_sessions/{matched_key}",
            "token_file": yt_cfg.get("token_file", f"youtube_tokens/{matched_key}.json") if matched_key == "main" else f"youtube_tokens/{matched_key}.json",
            "client_secret_file": yt_cfg.get("client_secret_file", "youtube_client_secret.json"),
            "channel_id": "",
            "browser_account_hint": "",
        }
        return matched_key, base

    raw = dict(channels[matched_key] or {})
    profile = {
        "display_name": raw.get("display_name") or matched_key,
        "handle": raw.get("handle") or "",
        "niche": raw.get("niche") or "",
        "default_privacy": raw.get("default_privacy") or yt_cfg.get("default_privacy", "public"),
        "default_category_id": str(raw.get("default_category_id") or yt_cfg.get("default_category_id", "28")),
        "session_dir": raw.get("session_dir") or f"youtube_sessions/{matched_key}",
        "token_file": raw.get("token_file") or f"youtube_tokens/{matched_key}.json",
        "client_secret_file": raw.get("client_secret_file") or yt_cfg.get("client_secret_file", "youtube_client_secret.json"),
        "channel_id": raw.get("channel_id") or "",
        "browser_account_hint": raw.get("browser_account_hint") or raw.get("display_name") or matched_key,
    }
    return matched_key, profile


def find_final_mp4(ws: Path, ep_dir: Path) -> Optional[Path]:
    for folder in (ws / "05_EXPORTS_READY" / "To_Publish", ws / "05_EXPORTS_READY" / "Published_Archive"):
        cand = folder / f"{ep_dir.name}_FINAL.mp4"
        if cand.exists() and cand.stat().st_size > 100_000:
            return cand
    return None


def find_thumbnail(ws: Path, ep_dir: Path) -> Optional[Path]:
    candidates = [
        ep_dir / "thumbnail.jpg",
        ep_dir / "thumbnail.png",
        ws / "05_EXPORTS_READY" / "To_Publish" / f"{ep_dir.name}_THUMBNAIL.jpg",
        ws / "05_EXPORTS_READY" / "To_Publish" / f"{ep_dir.name}_THUMBNAIL.png",
        ws / "05_EXPORTS_READY" / "Published_Archive" / f"{ep_dir.name}_THUMBNAIL.jpg",
    ]
    for cand in candidates:
        if cand.exists() and cand.stat().st_size > 5_000:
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
    channel_override: Optional[str] = None,
    privacy_override: Optional[str] = None,
    publish_at_override: Optional[str] = None,
    no_comment: bool = False,
) -> tuple[dict, str, dict]:
    ch_key, ch_prof = resolve_channel_profile(ws, yt_cfg, manifest=manifest, channel_override=channel_override)
    pub = manifest.get("publishing") or {}
    title = clean_title(pub.get("yt_title") or manifest.get("title") or ep_dir.name)
    description = build_description(manifest)
    tags = build_tags(manifest, description)
    category_id = str(pub.get("yt_category_id") or ch_prof.get("default_category_id") or yt_cfg.get("default_category_id", "28"))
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
    privacy = (privacy_override or pub.get("yt_privacy") or ch_prof.get("default_privacy") or yt_cfg.get("default_privacy", "public")).strip().lower()
    if privacy not in ("public", "unlisted", "private"):
        privacy = "public"
    if publish_at:
        privacy = "private"

    first_comment = ""
    if not no_comment and yt_cfg.get("auto_post_first_comment", True):
        first_comment = (pub.get("yt_pinned_comment") or "").strip()

    mp4_path = find_final_mp4(ws, ep_dir)
    thumb_path = find_thumbnail(ws, ep_dir)
    payload = {
        "episode_id": manifest.get("episode_id") or ep_dir.name.split("_")[0],
        "episode_dir": str(ep_dir),
        "target_channel_key": ch_key,
        "target_channel_name": ch_prof["display_name"],
        "target_channel_handle": ch_prof["handle"],
        "target_channel_id": ch_prof["channel_id"],
        "browser_account_hint": ch_prof["browser_account_hint"],
        "video_file": str(mp4_path) if mp4_path else "",
        "thumbnail_file": str(thumb_path) if thumb_path else "",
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
    return payload, ch_key, ch_prof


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
        prev_ch = prev.get("channel_key", "main")
        errors.append(
            f"Duplicate Upload Gate blocked: already uploaded to channel '{prev_ch}' on {prev.get('uploaded_at')} -> {prev.get('shorts_url')} (use --force to re-upload)."
        )
    return errors


def print_payload_preview(payload: dict) -> None:
    handle_txt = f" ({payload['target_channel_handle']})" if payload.get("target_channel_handle") else ""
    print("=" * 68)
    print(f"YOUTUBE SHORTS UPLOAD PAYLOAD — {payload['episode_id']}")
    print("=" * 68)
    print(f"  Target Channel  : [{payload['target_channel_key']}] {payload['target_channel_name']}{handle_txt}")
    print(f"  Video File      : {payload['video_file']}")
    if payload.get("thumbnail_file"):
        print(f"  Thumbnail (9:16): {payload['thumbnail_file']}")
    print(f"  Title ({len(payload['title'])}/100) : {payload['title']}")
    print(f"  Privacy         : {payload['privacy_status']}" + (f" (Scheduled: {payload['publish_at']})" if payload["publish_at"] else ""))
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
    m = re.search(r"(?:shorts/|v=|youtu\.be/)([A-Za-z0-9_-]{11})", vid)
    if m:
        vid = m.group(1)

    shorts_url = f"https://youtube.com/shorts/{vid}"
    watch_url = f"https://www.youtube.com/watch?v={vid}"
    studio_url = f"https://studio.youtube.com/video/{vid}/edit"
    status_label = "Scheduled" if payload.get("publish_at") else ("Published" if payload.get("privacy_status") == "public" else f"Uploaded_{payload.get('privacy_status', 'private').title()}")

    receipt = {
        "episode_id": payload["episode_id"],
        "channel_key": payload["target_channel_key"],
        "channel_name": payload["target_channel_name"],
        "channel_handle": payload["target_channel_handle"],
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

    if cfg.get("archive_after_upload", True) and payload.get("video_file"):
        src_mp4 = Path(payload["video_file"])
        if src_mp4.exists():
            arch_dir = ws / "05_EXPORTS_READY" / "Published_Archive"
            arch_dir.mkdir(parents=True, exist_ok=True)
            dst = arch_dir / src_mp4.name
            if src_mp4.resolve() != dst.resolve():
                shutil.copy2(src_mp4, dst)
            src_thumb = ws / "05_EXPORTS_READY" / "To_Publish" / f"{ep_dir.name}_THUMBNAIL.jpg"
            if src_thumb.exists():
                dst_thumb = arch_dir / src_thumb.name
                if src_thumb.resolve() != dst_thumb.resolve():
                    shutil.copy2(src_thumb, dst_thumb)

    try:
        upsert_from_episode_dir(ws, ep_dir, status_override=status_label)
    except Exception as exc:
        print(f"[WARN] Could not update EPISODE_LOG.md: {exc}")
    update_tracker_published(ws, payload["episode_id"], status_label)

    print(f"[SUCCESS] Recorded YouTube Shorts upload ({status_label}) -> [{payload['target_channel_key']}] {shorts_url}")
    print(f"          Studio URL : {studio_url}")
    print(f"          Receipt    : {receipt_path}")
    return receipt_path


def get_youtube_service(ws: Path, ch_key: str, ch_prof: dict, interactive_auth: bool = False):
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError as exc:
        raise RuntimeError(
            "Google API libraries not installed. Run: pip install google-api-python-client google-auth-oauthlib google-auth-httplib2"
        ) from exc

    secret_path = resolve_secret_path(ws, ch_prof.get("client_secret_file", "youtube_client_secret.json"))
    token_path = resolve_secret_path(ws, ch_prof.get("token_file", f"youtube_tokens/{ch_key}.json"))

    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            token_path.parent.mkdir(parents=True, exist_ok=True)
            token_path.write_text(creds.to_json(), encoding="utf-8")
        elif interactive_auth:
            if not secret_path.exists():
                raise FileNotFoundError(
                    f"Missing OAuth client file: {secret_path}\n"
                    "Download Desktop OAuth JSON from Google Cloud Console (YouTube Data API v3) and save it there."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(secret_path), SCOPES)
            creds = flow.run_local_server(port=0)
            token_path.parent.mkdir(parents=True, exist_ok=True)
            token_path.write_text(creds.to_json(), encoding="utf-8")
        else:
            raise FileNotFoundError(
                f"YouTube OAuth token missing for channel '{ch_key}' ({token_path}). "
                f'Run: python upload_youtube.py auth --workspace "{ws}" --channel {ch_key}'
            )

    return build("youtube", "v3", credentials=creds), token_path


def write_browser_payload(ep_dir: Path, payload: dict) -> Path:
    out = ep_dir / "youtube_browser_payload.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def cmd_channels(args) -> int:
    ws = resolve_workspace(args.workspace)
    yt_cfg = get_yt_cfg(ws)
    channels = yt_cfg.get("channels") or {}
    default_ch = yt_cfg.get("default_channel", "main")
    print("=" * 76)
    print(f"CONFIGURED YOUTUBE CHANNELS — {ws}")
    print("=" * 76)
    if not channels:
        print("  (No multi-channel profiles configured yet — using single default 'main')")
        print('  Add channels with: setup_config.py --add-channel tech --channel-name "My Tech Channel" --channel-niche "Tech & AI"')
        return 0

    for k, raw in channels.items():
        _, prof = resolve_channel_profile(ws, yt_cfg, channel_override=k)
        sdir = session_dir_for(ws, k, prof.get("session_dir"))
        sess_ok = is_session_ready(sdir)
        smeta = read_session_meta(sdir)
        tok = resolve_secret_path(ws, prof["token_file"])
        badges = []
        if sess_ok:
            badges.append("BROWSER SESSION OK")
        if tok.exists():
            badges.append("API TOKEN OK")
        auth_state = " + ".join(badges) if badges else "NOT LOGGED IN (run: upload_youtube.py login --channel " + k + ")"
        star = "*" if k == default_ch else " "
        handle = prof["handle"] or "-"
        cid = prof["channel_id"] or smeta.get("channel_id") or "(unverified)"
        print(f" {star} [{k:<12}] {prof['display_name']} ({handle}) | cat={prof['default_category_id']} | {prof['default_privacy']} | {auth_state}")
        if prof["niche"]:
            print(f"               Niche: {prof['niche']} | channel_id: {cid}")
    print("=" * 76)
    return 0


def cmd_login(args) -> int:
    ws = resolve_workspace(args.workspace)
    yt_cfg = get_yt_cfg(ws)
    ch_key = (args.channel or yt_cfg.get("default_channel") or "main").strip().lower()
    ch_entry = (yt_cfg.get("channels") or {}).get(ch_key) or {}
    login_channel(ws, ch_key, session_dir_rel=ch_entry.get("session_dir"), timeout_sec=args.timeout)
    return 0


def cmd_logout(args) -> int:
    ws = resolve_workspace(args.workspace)
    yt_cfg = get_yt_cfg(ws)
    ch_key = (args.channel or yt_cfg.get("default_channel") or "main").strip().lower()
    ch_entry = (yt_cfg.get("channels") or {}).get(ch_key) or {}
    sdir = session_dir_for(ws, ch_key, ch_entry.get("session_dir"))
    if sdir.exists():
        shutil.rmtree(sdir)
        print(f"[OK] Cleared saved browser session for [{ch_key}]: {sdir}")
    else:
        print(f"[SKIP] No saved session folder for [{ch_key}]")
    return 0


def cmd_auth(args) -> int:
    ws = resolve_workspace(args.workspace)
    yt_cfg = get_yt_cfg(ws)
    ch_key, ch_prof = resolve_channel_profile(ws, yt_cfg, channel_override=args.channel)
    yt, token_path = get_youtube_service(ws, ch_key, ch_prof, interactive_auth=True)
    resp = yt.channels().list(part="snippet", mine=True).execute()
    items = resp.get("items") or []
    ch_id = items[0]["id"] if items else ""
    ch_title = items[0]["snippet"]["title"] if items else ch_prof["display_name"]
    ch_handle = items[0]["snippet"].get("customUrl", "") if items else ch_prof["handle"]

    # Persist verified channel_id + display_name back into workspace config.json for Channel Identity Lock
    cfg_path = ws / "config.json"
    if cfg_path.exists() and ch_id:
        full_cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        yt_block = full_cfg.setdefault("youtube_upload", {})
        ch_map = yt_block.setdefault("channels", {})
        entry = ch_map.setdefault(ch_key, {})
        entry["display_name"] = entry.get("display_name") or ch_title
        if ch_handle and not entry.get("handle"):
            entry["handle"] = ch_handle
        entry["channel_id"] = ch_id
        entry["token_file"] = ch_prof["token_file"]
        entry["client_secret_file"] = ch_prof["client_secret_file"]
        cfg_path.write_text(json.dumps(full_cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"[OK] Authenticated channel [{ch_key}] -> {ch_title} ({ch_handle or ch_id})")
    print(f"     Channel ID  : {ch_id} (saved for Channel Identity Lock)")
    print(f"     Token saved : {token_path}")
    return 0


def cmd_prepare_browser(args) -> int:
    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    yt_cfg = get_yt_cfg(ws)
    manifest = json.loads((ep_dir / "manifest.json").read_text(encoding="utf-8"))
    payload, ch_key, _ = build_youtube_payload(ws, ep_dir, manifest, yt_cfg, args.channel, args.privacy, args.publish_at, args.no_comment)

    errors = check_safety_gates(ws, ep_dir, payload, skip_qa=args.skip_qa_gate, force=args.force)
    print_payload_preview(payload)
    if errors:
        print("\n[BLOCKED BY SAFETY GATE]")
        for e in errors:
            print(f"  ! {e}")
        return 2

    out = write_browser_payload(ep_dir, payload)
    print(f"[READY FOR BROWSER STUDIO] Payload saved -> {out}")
    print(f"Switch YouTube Studio account to: [{ch_key}] {payload['target_channel_name']} ({payload['target_channel_handle'] or payload['browser_account_hint']})")
    print(f'After upload, run: python upload_youtube.py record-upload "{ep_dir}" --workspace "{ws}" --channel {ch_key} --video-id <ID> --privacy {payload["privacy_status"]} --mode browser')
    return 0


def cmd_record_upload(args) -> int:
    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    yt_cfg = get_yt_cfg(ws)
    manifest = json.loads((ep_dir / "manifest.json").read_text(encoding="utf-8"))
    payload, _, _ = build_youtube_payload(ws, ep_dir, manifest, yt_cfg, args.channel, args.privacy, args.publish_at, no_comment=True)
    finalize_upload_record(ws, ep_dir, payload, video_id=args.video_id, mode=args.mode, yt_cfg=yt_cfg)
    return 0


def cmd_upload(args) -> int:
    ep_dir = args.episode_dir.resolve()
    ws = resolve_workspace(args.workspace, hint_path=ep_dir)
    yt_cfg = get_yt_cfg(ws)
    manifest = json.loads((ep_dir / "manifest.json").read_text(encoding="utf-8"))
    payload, ch_key, ch_prof = build_youtube_payload(ws, ep_dir, manifest, yt_cfg, args.channel, args.privacy, args.publish_at, args.no_comment)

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

    mode = (args.mode or yt_cfg.get("mode", "browser_session")).strip().lower()
    if mode == "browser_session":
        sdir = session_dir_for(ws, ch_key, ch_prof.get("session_dir"))
        if not is_session_ready(sdir):
            out = write_browser_payload(ep_dir, payload)
            print(f"\n[LOGIN_REQUIRED] No saved Chrome session for channel [{ch_key}] ({sdir}).")
            print(f'Sign in once with: python upload_youtube.py login --workspace "{ws}" --channel {ch_key}')
            print(f"Browser payload also saved -> {out}")
            return 3
        video_id = upload_via_saved_session(ws, ep_dir, payload, ch_key, ch_prof)
        finalize_upload_record(ws, ep_dir, payload, video_id=video_id, mode="browser_session", yt_cfg=yt_cfg)
        return 0

    if mode == "browser":
        out = write_browser_payload(ep_dir, payload)
        print(f"\n[FALLBACK_TO_BROWSER] Mode set to 'browser' for channel [{ch_key}]. Payload saved -> {out}")
        return 3

    try:
        from googleapiclient.http import MediaFileUpload
        yt, _ = get_youtube_service(ws, ch_key, ch_prof, interactive_auth=False)
    except Exception as exc:
        sdir = session_dir_for(ws, ch_key, ch_prof.get("session_dir"))
        if yt_cfg.get("fallback_to_browser", True) and is_session_ready(sdir):
            print(f"\n[AUTO-SWITCH] YouTube API not configured ({exc}) — using saved Chrome session for [{ch_key}]!")
            video_id = upload_via_saved_session(ws, ep_dir, payload, ch_key, ch_prof)
            finalize_upload_record(ws, ep_dir, payload, video_id=video_id, mode="browser_session", yt_cfg=yt_cfg)
            return 0
        if yt_cfg.get("fallback_to_browser", True):
            out = write_browser_payload(ep_dir, payload)
            print(f"\n[FALLBACK_TO_BROWSER] YouTube API not ready for channel [{ch_key}] ({exc}).")
            print(f'Tip: Sign in once with real Chrome: python upload_youtube.py login --workspace "{ws}" --channel {ch_key}')
            print(f"Browser Studio payload prepared -> {out}")
            return 3
        print(f"\n[ERROR] YouTube API upload failed: {exc}")
        return 1

    # Layer 4 Safety Gate: Channel Identity Lock
    expected_cid = ch_prof.get("channel_id", "").strip()
    if expected_cid:
        try:
            me = yt.channels().list(part="snippet", mine=True).execute()
            live_items = me.get("items") or []
            live_cid = live_items[0]["id"] if live_items else ""
            if live_cid and live_cid != expected_cid:
                print(f"\n[BLOCKED — CHANNEL_MISMATCH] Token belongs to {live_cid}, expected [{ch_key}] ({expected_cid})!")
                print(f'Re-authenticate cleanly: python upload_youtube.py auth --workspace "{ws}" --channel {ch_key}')
                return 2
        except Exception as exc:
            print(f"  [WARN] Could not verify channel_id before upload: {exc}")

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

    print(f"\nUploading {Path(payload['video_file']).name} to [{ch_key}] {payload['target_channel_name']} via YouTube Data API v3...")
    media = MediaFileUpload(payload["video_file"], mimetype="video/mp4", chunksize=4 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = req.next_chunk()
        if status:
            print(f"  Upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]
    print(f"  [OK] Uploaded video_id={video_id}")

    thumb_path = Path(payload["thumbnail_file"]) if payload.get("thumbnail_file") else None
    if thumb_path and thumb_path.exists() and thumb_path.stat().st_size <= 2_000_000:
        try:
            mime = "image/png" if thumb_path.suffix.lower() == ".png" else "image/jpeg"
            yt.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(str(thumb_path), mimetype=mime)).execute()
            print(f"  [OK] Set custom Shorts thumbnail ({thumb_path.name})")
        except Exception as exc:
            print(f"  [WARN] Video uploaded, but setting thumbnail failed (verify phone at youtube.com/verify): {exc}")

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
    parser = argparse.ArgumentParser(description="Multi-Channel YouTube Shorts Auto-Uploader (API v3 + Browser Fallback)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ch = sub.add_parser("channels", help="List all configured YouTube channels and saved session / API status")
    p_ch.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_ch.set_defaults(func=cmd_channels)

    p_login = sub.add_parser("login", help="Open real Chrome to sign in and remember persistent session for a channel")
    p_login.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_login.add_argument("--channel", default=None, help="Channel profile key (e.g., main, tech, health)")
    p_login.add_argument("--timeout", type=int, default=300, help="Max wait seconds for sign-in (default 300)")
    p_login.set_defaults(func=cmd_login)

    p_logout = sub.add_parser("logout", help="Clear saved Chrome browser session for a channel")
    p_logout.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_logout.add_argument("--channel", required=True, help="Channel profile key to clear")
    p_logout.set_defaults(func=cmd_logout)

    p_auth = sub.add_parser("auth", help="Run one-time OAuth 2.0 login for YouTube Data API v3")
    p_auth.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_auth.add_argument("--channel", default=None, help="Channel profile key (e.g., tech, health, main)")
    p_auth.set_defaults(func=cmd_auth)

    for name, fn, help_txt in [
        ("upload", cmd_upload, "Upload verified episode MP4 to a target YouTube Shorts channel"),
        ("prepare-browser", cmd_prepare_browser, "Prepare verified payload for Browser Subagent upload on studio.youtube.com"),
    ]:
        p = sub.add_parser(name, help=help_txt)
        p.add_argument("episode_dir", type=Path, help="Episode directory")
        p.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
        p.add_argument("--channel", default=None, help="Target channel profile key (overrides manifest target_channel)")
        p.add_argument("--privacy", choices=["public", "unlisted", "private"], default=None, help="Visibility override")
        p.add_argument("--publish-at", default=None, help="Scheduled publish ISO-8601 timestamp")
        p.add_argument("--no-comment", action="store_true", help="Skip posting first comment")
        p.add_argument("--skip-qa-gate", action="store_true", help="Bypass QA gate (not recommended)")
        p.add_argument("--force", action="store_true", help="Allow re-upload even if upload_receipt.json exists")
        if name == "upload":
            p.add_argument("--mode", choices=["browser_session", "api", "browser"], default=None, help="Upload mode override")
            p.add_argument("--dry-run", action="store_true", help="Validate Safety Gates & preview payload without uploading")
        p.set_defaults(func=fn)

    p_rec = sub.add_parser("record-upload", help="Record a completed Browser Studio upload into receipt & EPISODE_LOG.md")
    p_rec.add_argument("episode_dir", type=Path, help="Episode directory")
    p_rec.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    p_rec.add_argument("--channel", default=None, help="Channel profile key uploaded to")
    p_rec.add_argument("--video-id", required=True, help="YouTube video ID or Shorts URL")
    p_rec.add_argument("--privacy", choices=["public", "unlisted", "private"], default="public", help="Published privacy status")
    p_rec.add_argument("--publish-at", default=None, help="Scheduled publish timestamp if scheduled")
    p_rec.add_argument("--mode", default="browser", help="Upload method label (default: browser)")
    p_rec.set_defaults(func=cmd_record_upload)

    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
