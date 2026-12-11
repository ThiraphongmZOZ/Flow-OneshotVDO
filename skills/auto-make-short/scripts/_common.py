"""
Shared cross-platform utilities for auto-make-short scripts.
Zero hardcoded user paths — resolves workspace dynamically and detects Chrome/Edge/Chromium across Windows, macOS, and Linux.
"""
import copy
import json
import os
import shutil
from pathlib import Path

try:
    from PIL import ImageFont
except ImportError:
    ImageFont = None

SCRIPTS_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPTS_DIR.parent
REPO_ROOT = SKILL_DIR.parent.parent  # May differ when installed via `npx skills add`


def deep_merge(base: dict, override: dict) -> dict:
    merged = copy.deepcopy(base)
    for k, v in (override or {}).items():
        if isinstance(v, dict) and isinstance(merged.get(k), dict):
            merged[k] = deep_merge(merged[k], v)
        else:
            merged[k] = copy.deepcopy(v)
    return merged


def resolve_workspace(explicit: Path | str | None = None, hint_path: Path | None = None) -> Path:
    """Resolve user production workspace directory without any hardcoded machine paths."""
    if explicit:
        return Path(explicit).expanduser().resolve()

    env_ws = os.environ.get("AUTO_SHORTS_WORKSPACE", "").strip()
    if env_ws:
        return Path(env_ws).expanduser().resolve()

    # Walk upward from hint_path (e.g., an episode directory or script file) and cwd
    search_starts = []
    if hint_path is not None:
        hp = Path(hint_path).resolve()
        search_starts.append(hp if hp.is_dir() else hp.parent)
    search_starts.append(Path.cwd().resolve())

    for start in search_starts:
        for cand in (start, *start.parents):
            if (cand / "config.json").exists() or (cand / "03_EPISODES").is_dir():
                return cand

    return Path.cwd().resolve()


def load_config(workspace: Path) -> dict:
    default_cfg = json.loads((SCRIPTS_DIR / "config.example.json").read_text(encoding="utf-8"))
    for candidate in (workspace / "config.json", workspace / "06_TOOLS" / "auto_pipeline" / "config.json"):
        if candidate.exists():
            user_cfg = json.loads(candidate.read_text(encoding="utf-8"))
            return deep_merge(default_cfg, user_cfg)
    return default_cfg


def find_chrome(cfg: dict | None = None) -> str:
    """Auto-detect Chrome, Chromium, or Edge binary across Windows, macOS, and Linux."""
    candidates: list[str] = []
    if cfg:
        candidates.extend(cfg.get("visual_sources", {}).get("chrome_candidates") or [])

    env_chrome = os.environ.get("CHROME_PATH") or os.environ.get("FLOW_MCP_CHROME")
    if env_chrome:
        candidates.insert(0, env_chrome)

    candidates.extend([
        # Windows
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        # macOS
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        # Linux common paths
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    ])

    for cand in candidates:
        if cand and Path(cand).exists():
            return str(Path(cand))

    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        found = shutil.which(name)
        if found:
            return found

    raise RuntimeError(
        "Chrome/Chromium/Edge not found. Install Google Chrome or set CHROME_PATH / visual_sources.chrome_candidates in config.json."
    )


def load_ui_font(size: int):
    """Cross-platform Pillow font loader for Safe Zone guides and QA Contact Sheets."""
    if ImageFont is None:
        raise RuntimeError("Pillow is not installed. Run: pip install -r skills/auto-make-short/scripts/requirements.txt")
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                continue
    return ImageFont.load_default()
