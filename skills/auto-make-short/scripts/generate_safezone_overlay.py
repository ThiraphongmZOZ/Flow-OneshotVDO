"""
Generate a transparent 1080x1920 Safe Zone guide PNG for YouTube Shorts + TikTok
(drop onto top track in CapCut / DaVinci Resolve while editing, hide before export).

Usage:
    python generate_safezone_overlay.py --workspace .
"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw

from _common import load_ui_font, resolve_workspace

WIDTH, HEIGHT = 1080, 1920
TOP_DANGER, BOTTOM_DANGER, RIGHT_DANGER, LEFT_MARGIN = 250, 1450, 910, 70
HOOK_BAND_Y1, HOOK_BAND_Y2 = 300, 480
SUBTITLE_BAND_Y1, SUBTITLE_BAND_Y2 = 1120, 1380


def draw_dashed_rect(draw: ImageDraw.ImageDraw, box, color, width=4, dash=18, gap=12):
    x1, y1, x2, y2 = box
    for x in range(x1, x2, dash + gap):
        end = min(x + dash, x2)
        draw.line([(x, y1), (end, y1)], fill=color, width=width)
        draw.line([(x, y2), (end, y2)], fill=color, width=width)
    for y in range(y1, y2, dash + gap):
        end = min(y + dash, y2)
        draw.line([(x1, y), (x1, end)], fill=color, width=width)
        draw.line([(x2, y), (x2, end)], fill=color, width=width)


def build_overlay(output_path: Path):
    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    font_lg = load_ui_font(34)
    font_md = load_ui_font(26)
    font_sm = load_ui_font(22)
    icon_font = load_ui_font(17)

    danger_fill = (220, 38, 38, 95)
    danger_edge = (239, 68, 68, 220)
    safe_edge = (16, 185, 129, 235)
    hook_fill = (59, 130, 246, 45)
    hook_edge = (59, 130, 246, 220)
    sub_fill = (250, 204, 21, 55)
    sub_edge = (250, 204, 21, 235)
    stroke = (15, 23, 42, 235)

    draw.rectangle([0, 0, WIDTH, TOP_DANGER], fill=danger_fill)
    draw.line([(0, TOP_DANGER), (WIDTH, TOP_DANGER)], fill=danger_edge, width=3)
    draw.text((40, 105), "DANGER ZONE: Top UI / Search / Following (0 - 250 px)", fill=(255, 255, 255, 255), font=font_md, stroke_width=2, stroke_fill=stroke)

    draw.rectangle([0, BOTTOM_DANGER, WIDTH, HEIGHT], fill=danger_fill)
    draw.line([(0, BOTTOM_DANGER), (WIDTH, BOTTOM_DANGER)], fill=danger_edge, width=3)
    draw.text((40, 1510), "DANGER ZONE: Caption / Channel / TikTok Shop Basket", fill=(255, 255, 255, 255), font=font_md, stroke_width=2, stroke_fill=stroke)
    draw.text((40, 1555), "(1450 - 1920 px) - Keep subtitles ABOVE this line!", fill=(255, 228, 228, 255), font=font_sm, stroke_width=2, stroke_fill=stroke)

    draw.rectangle([RIGHT_DANGER, TOP_DANGER, WIDTH, BOTTOM_DANGER], fill=danger_fill)
    draw.line([(RIGHT_DANGER, TOP_DANGER), (RIGHT_DANGER, BOTTOM_DANGER)], fill=danger_edge, width=3)
    for idx, label in enumerate(["PROF", "LIKE", "CMT", "SAVE", "SHARE"]):
        cy, cx = 820 + idx * 118, 995
        draw.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(15, 23, 42, 110), outline=(255, 255, 255, 235), width=3)
        bbox = draw.textbbox((0, 0), label, font=icon_font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((cx - tw // 2, cy - th // 2 - 2), label, fill=(255, 255, 255, 255), font=icon_font, stroke_width=1, stroke_fill=stroke)

    draw.rectangle([0, TOP_DANGER, LEFT_MARGIN, BOTTOM_DANGER], fill=(220, 38, 38, 45))
    draw_dashed_rect(draw, (LEFT_MARGIN, TOP_DANGER, RIGHT_DANGER, BOTTOM_DANGER), safe_edge, width=4)
    draw.text((LEFT_MARGIN + 16, TOP_DANGER + 12), "SAFE ZONE (YT Shorts + TikTok)", fill=(52, 211, 153, 255), font=font_sm, stroke_width=2, stroke_fill=stroke)

    draw.rectangle([LEFT_MARGIN + 20, HOOK_BAND_Y1, RIGHT_DANGER - 20, HOOK_BAND_Y2], fill=hook_fill)
    draw_dashed_rect(draw, (LEFT_MARGIN + 20, HOOK_BAND_Y1, RIGHT_DANGER - 20, HOOK_BAND_Y2), hook_edge, width=3)
    draw.text((LEFT_MARGIN + 42, HOOK_BAND_Y1 + 22), "HOOK TITLE ZONE (0-3s)", fill=(147, 197, 253, 255), font=font_lg, stroke_width=2, stroke_fill=stroke)
    draw.text((LEFT_MARGIN + 42, HOOK_BAND_Y1 + 72), "Y: 300 - 480 px | Short punchy 1-2 line headline", fill=(255, 255, 255, 255), font=font_sm, stroke_width=2, stroke_fill=stroke)

    draw.rectangle([LEFT_MARGIN + 20, SUBTITLE_BAND_Y1, RIGHT_DANGER - 20, SUBTITLE_BAND_Y2], fill=sub_fill)
    draw_dashed_rect(draw, (LEFT_MARGIN + 20, SUBTITLE_BAND_Y1, RIGHT_DANGER - 20, SUBTITLE_BAND_Y2), sub_edge, width=3)
    draw.text((LEFT_MARGIN + 42, SUBTITLE_BAND_Y1 + 26), "SUBTITLE ZONE (Center-Lower)", fill=(254, 240, 138, 255), font=font_lg, stroke_width=2, stroke_fill=stroke)
    draw.text((LEFT_MARGIN + 42, SUBTITLE_BAND_Y1 + 76), "Y: 1120 - 1380 px | 1-2 short lines, Bold + Black Stroke", fill=(255, 255, 255, 255), font=font_sm, stroke_width=2, stroke_fill=stroke)
    draw.text((LEFT_MARGIN + 42, SUBTITLE_BAND_Y1 + 112), "REMINDER: Hide or delete this guide layer before Export!", fill=(254, 202, 202, 255), font=font_sm, stroke_width=2, stroke_fill=stroke)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, "PNG")
    print(f"  [OK] Created Safe Zone Overlay: {output_path} ({WIDTH}x{HEIGHT})")


def main():
    parser = argparse.ArgumentParser(description="Generate 1080x1920 Safe Zone overlay guide PNG")
    parser.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    args = parser.parse_args()
    ws = resolve_workspace(args.workspace)
    build_overlay(ws / "04_SHARED_ASSETS" / "Overlays" / "safe_zone_9x16_guide.png")


if __name__ == "__main__":
    main()
