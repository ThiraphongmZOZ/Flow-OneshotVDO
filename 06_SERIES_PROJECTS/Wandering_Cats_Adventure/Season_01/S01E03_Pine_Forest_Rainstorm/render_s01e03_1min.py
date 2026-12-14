"""
S01E03_Pine_Forest_Rainstorm (1-Minute 8-Shot Silent Cinema Master — Smart Hybrid 108 cr)
  Shot 1 (0.00-6.80s)  : S1 Rainstorm Begins at Giant Mossy Root Arch (Veo Lite 10 cr)
  Shot 2 (6.80-14.20s) : S2 Unpacking Yellow Hooded Raincoat & Giant Leaf Umbrella (Veo Lite 10 cr)
  Shot 3 (14.20-21.90s): S3 HERO RAIN WALK in Yellow Raincoat & Backpack-Tucked Leaf Umbrella (Omni 24 cr)
  Shot 4 (21.90-28.90s): S4 Safe Inside Dry Tree-Root Hollow Shelter (Veo Lite 10 cr)
  Shot 5 (28.90-35.70s): S5 Lighting Warm Golden Vintage Brass Camping Lantern (Veo Lite 10 cr)
  Shot 6 (35.70-42.90s): S6 EP.1 PAYOFF Sharing Dried Fish in Silver Bowl (Veo Lite 10 cr)
  Shot 7 (42.90-49.90s): S7 Cozy Meal Side-by-Side Under Lantern Glow (Veo Lite 10 cr)
  Shot 8 (49.90-57.50s): S8 HERO CLIFFHANGER Masked Raccoon Sneaking Behind Map Backpack (Omni 24 cr)
Total Runtime: 57.50s (~1 Full Minute Silent Cinema, 1080x1920 24fps, 5-Layer Rain/Camp Sound -14 LUFS, 35mm Grain)
"""
import math
import random
import shutil
import struct
import subprocess
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WS = Path(r"C:\Users\Pcmod\makkie\pictuer\auto-make-short")
EP_DIR = WS / "06_SERIES_PROJECTS/Wandering_Cats_Adventure/Season_01/S01E03_Pine_Forest_Rainstorm"
RAW_DIR = EP_DIR / "raw"
KF_DIR = EP_DIR / "keyframes"
WORK_DIR = EP_DIR / "work_1min"
EXPORT_DIR = WS / "05_EXPORTS_READY/Series_Shorts/Wandering_Cats_Adventure/Season_01"

WORK_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

CLIPS = [
    {"id": "01_rain",     "file": RAW_DIR / "s01_raw.mp4", "start": 0.00, "dur": 6.80, "gain_db": 9.5},
    {"id": "02_unpack",   "file": RAW_DIR / "s02_raw.mp4", "start": 0.00, "dur": 7.40, "gain_db": 10.0},
    {"id": "03_walk",     "file": RAW_DIR / "s03_raw.mp4", "start": 0.00, "dur": 7.70, "gain_db": 9.0},
    {"id": "04_shelter",  "file": RAW_DIR / "s04_raw.mp4", "start": 0.00, "dur": 7.00, "gain_db": 9.0},
    {"id": "05_lantern",  "file": RAW_DIR / "s05_raw.mp4", "start": 0.00, "dur": 6.80, "gain_db": 8.5},
    {"id": "06_share",    "file": RAW_DIR / "s06_raw.mp4", "start": 0.00, "dur": 7.20, "gain_db": 7.5},
    {"id": "07_cozy",     "file": RAW_DIR / "s07_raw.mp4", "start": 0.00, "dur": 7.00, "gain_db": 8.5},
    {"id": "08_raccoon",  "file": RAW_DIR / "s08_raw.mp4", "start": 0.00, "dur": 7.60, "gain_db": 8.0},
]
TOTAL_DUR = sum(c["dur"] for c in CLIPS)  # 57.50s
CUT_POINTS = []
acc = 0.0
for c in CLIPS[:-1]:
    acc += c["dur"]
    CUT_POINTS.append(acc)  # [6.80, 14.20, 21.90, 28.90, 35.70, 42.90, 49.90]


def run(cmd):
    subprocess.run(cmd, check=True)


def synthesize_rain_and_camp_ambience(out_wav: Path, total_sec: float, sr: int = 48000):
    """
    Continuous Acoustic Glue across all 8 shots:
      - 0.00..22.40s (Shots 1-3 Outdoors): Crisp full-spectrum pouring pine forest rain + distant low thunder roll (~3.5s)
      - 21.60..57.50s (Shots 4-8 Inside Cozy Root Cave): Warm muffled sheltered rain outside + subtle warm hearth hush
      - 50.40..57.50s (Shot 8 Raccoon Suspense): Deep brooding low cinema tension pedal under score silence!
    """
    n_samples = int(total_sec * sr)
    rng = random.Random(303)
    lp_out = lp_in1 = lp_in2 = th1 = th2 = 0.0
    sl, sr_arr = [], []

    for i in range(n_samples):
        t = i / sr
        wn = rng.uniform(-1.0, 1.0)
        # Outdoor rain (crisp patter + body)
        lp_out = 0.86 * lp_out + 0.14 * wn
        rain_out = lp_out * 0.65 + (wn - lp_out) * 0.25
        # Cozy sheltered indoor cave rain (warm low-passed soothing hiss)
        lp_in1 = 0.96 * lp_in1 + 0.04 * wn
        lp_in2 = 0.985 * lp_in2 + 0.015 * lp_in1
        rain_in = lp_in1 * 0.55 + lp_in2 * 0.65

        # Distant gentle thunder at ~3.2s
        th1 = 0.994 * th1 + 0.006 * wn
        th2 = 0.990 * th2 + 0.010 * th1
        th_e = math.exp(-((t - 3.2) ** 2) / 0.65) if 1.6 < t < 5.2 else 0.0
        thunder = th2 * th_e * 1.15

        # Suspense low cello/sub pedal on Shot 8 Raccoon Reveal (50.2s -> end)
        e_susp = 0.0 if t < 50.2 else min(1.0, (t - 50.2) / 1.4)
        susp = (
            0.60 * math.sin(2.0 * math.pi * 55.00 * t)   # A1 dark tense pedal
            + 0.30 * math.sin(2.0 * math.pi * 82.41 * t) # E2
            + 0.10 * math.sin(2.0 * math.pi * 116.54 * t)# Bb2 minor-second suspense shimmer
        )

        # Crossfade outdoor rain -> cozy sheltered cave rain at 21.4..22.8s
        e_out = 1.0 if t < 21.4 else (max(0.0, 1.0 - (t - 21.4) / 1.4) if t < 22.8 else 0.0)
        e_in = 0.0 if t < 21.4 else (min(1.0, (t - 21.4) / 1.4) if t < 22.8 else 1.0)
        tail_env = 1.0 if t < (total_sec - 0.50) else max(0.0, (total_sec - t) / 0.50)

        vl = tail_env * (e_out * rain_out * 0.095 + e_in * rain_in * 0.105 + thunder * 0.55 + e_susp * susp * 0.060)
        vr = tail_env * (e_out * (rain_out * 0.88 + lp_in1 * 0.15) * 0.095 + e_in * (rain_in * 0.90 + lp_in2 * 0.20) * 0.105 + thunder * 0.52 + e_susp * susp * 0.060)
        sl.append(max(-0.98, min(0.98, vl)))
        sr_arr.append(max(-0.98, min(0.98, vr)))

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        buf = bytearray()
        for a, b in zip(sl, sr_arr):
            buf += struct.pack("<hh", int(a * 32767), int(b * 32767))
        wf.writeframes(buf)


def build_master():
    seg_vids, seg_auds = [], []
    for idx, c in enumerate(CLIPS, 1):
        out_v = WORK_DIR / f"seg_{idx:02d}_v.mp4"
        out_a = WORK_DIR / f"seg_{idx:02d}_a.wav"
        vf = (
            "scale=1080:1920:flags=lanczos,"
            "fps=24,"
            "format=yuv420p,"
            "eq=contrast=1.03:saturation=0.97:brightness=0.01,"
            "noise=alls=4:allf=t+u"
        )
        if idx == len(CLIPS):
            vf += f",fade=t=out:st={c['dur']-0.50:.2f}:d=0.50"

        run([
            "ffmpeg", "-y",
            "-ss", f"{c['start']:.3f}", "-t", f"{c['dur']:.3f}",
            "-i", str(c["file"]),
            "-an", "-vf", vf,
            "-c:v", "libx264", "-preset", "medium", "-crf", "16",
            str(out_v),
        ])

        af = f"highpass=f=55,volume={c['gain_db']}dB,alimiter=limit=0.88:attack=5:release=60"
        if idx == 1:
            af += ",afade=t=in:st=0:d=0.08"
        if idx == len(CLIPS):
            af += f",afade=t=out:st={c['dur']-0.50:.2f}:d=0.50"

        run([
            "ffmpeg", "-y",
            "-ss", f"{c['start']:.3f}", "-t", f"{c['dur']:.3f}",
            "-i", str(c["file"]),
            "-vn", "-af", af,
            "-ar", "48000", "-ac", "2",
            str(out_a),
        ])
        seg_vids.append(out_v)
        seg_auds.append(out_a)

    concat_txt = WORK_DIR / "concat_v.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_vids) + "\n", encoding="utf-8")
    video_only = WORK_DIR / "s01e03_1min_video.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(video_only)])

    foley_concat = WORK_DIR / "foley_master.wav"
    in_args, filters, tags = [], [], []
    for i, c in enumerate(CLIPS):
        in_args += ["-i", str(seg_auds[i])]
        parts = []
        if i > 0:
            parts.append("afade=t=in:st=0:d=0.08")
        if i < len(CLIPS) - 1:
            parts.append(f"afade=t=out:st={c['dur']-0.08:.2f}:d=0.08")
        filters.append(f"[{i}:a]{','.join(parts) if parts else 'anull'}[a{i}]")
        tags.append(f"[a{i}]")
    filters.append(f"{''.join(tags)}concat=n={len(CLIPS)}:v=0:a=1[foley]")
    run(["ffmpeg", "-y"] + in_args + ["-filter_complex", ";".join(filters), "-map", "[foley]", "-ar", "48000", "-ac", "2", str(foley_concat)])

    amb_wav = WORK_DIR / "ambience_5layer.wav"
    synthesize_rain_and_camp_ambience(amb_wav, TOTAL_DUR)

    # Dynamic Cozy Score: subtle under Rainstorm (0.11) -> warm swell when Lantern lights & Dried Fish shared (28.9-49.7s -> 0.21) -> INSTANT INTENTIONAL SILENCE DROP at Raccoon Cliffhanger (49.7-50.6s -> 0.00)!
    bgm_src = WS / "04_SHARED_ASSETS/BGM/calm_ambient.wav"
    score_wav = WORK_DIR / "score_dynamic.wav"
    vol_expr = (
        "if(lt(t,1.0), 0.10*(t/1.0), "
        "if(lt(t,28.9), 0.11, "
        "if(lt(t,31.0), 0.11 + 0.10*((t-28.9)/2.1), "
        "if(lt(t,49.7), 0.21, "
        "if(lt(t,50.7), 0.21*(1-(t-49.7)/1.0), 0.0)))))"
    )
    run([
        "ffmpeg", "-y", "-stream_loop", "-1", "-i", str(bgm_src),
        "-t", f"{TOTAL_DUR:.3f}",
        "-af", f"highpass=f=80,lowpass=f=7200,volume='{vol_expr}':eval=frame",
        "-ar", "48000", "-ac", "2",
        str(score_wav),
    ])

    master_audio = WORK_DIR / "master_audio_14lufs.wav"
    run([
        "ffmpeg", "-y",
        "-i", str(foley_concat), "-i", str(amb_wav), "-i", str(score_wav),
        "-filter_complex", "[0:a][1:a][2:a]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
        "-map", "[out]", "-ar", "48000", "-ac", "2",
        str(master_audio),
    ])

    final_mp4 = EXPORT_DIR / "S01E03_Pine_Forest_Rainstorm_1MIN_FINAL.mp4"
    run([
        "ffmpeg", "-y",
        "-i", str(video_only), "-i", str(master_audio),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-shortest",
        str(final_mp4),
    ])
    shutil.copy2(final_mp4, EP_DIR / "S01E03_Pine_Forest_Rainstorm_1MIN_FINAL.mp4")
    return final_mp4


def build_thumbnail():
    """High-CTR 9:16 Cover featuring Totoro-Style Yellow Raincoat + Leaf Umbrella Rain Walk!"""
    src = KF_DIR / "s03_raincoat_walk.jpg"
    im = Image.open(src).convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS)

    overlay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(0, 560):
        alpha = int(180 * (1.0 - y / 560.0) ** 1.35)
        od.line([(0, y), (1080, y)], fill=(10, 18, 24, alpha))
    im = Image.alpha_composite(im.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(im)

    font_dir = WS / "04_SHARED_ASSETS/Brand_Kit/fonts"
    f_title = ImageFont.truetype(str(font_dir / "Kanit-ExtraBold.ttf"), 96)
    f_sub = ImageFont.truetype(str(font_dir / "Kanit-Bold.ttf"), 42)
    f_pill = ImageFont.truetype(str(font_dir / "Kanit-Bold.ttf"), 34)

    pill_txt = "SEASON 1  •  EP.3"
    pb = draw.textbbox((0, 0), pill_txt, font=f_pill)
    pw, ph = pb[2] - pb[0], pb[3] - pb[1]
    px = (1080 - pw) // 2
    py = 148
    draw.rounded_rectangle([px - 28, py - 12, px + pw + 28, py + ph + 16], radius=26, fill=(244, 198, 44, 245))
    draw.text((px, py - 2), pill_txt, font=f_pill, fill=(20, 16, 10, 255))

    title = "สองเหมียวพเนจร"
    tb = draw.textbbox((0, 0), title, font=f_title)
    tw = tb[2] - tb[0]
    tx = (1080 - tw) // 2
    ty = 214
    for dx, dy in [(-4, 4), (4, 4), (0, 6), (-3, -3), (3, -3)]:
        draw.text((tx + dx, ty + dy), title, font=f_title, fill=(8, 12, 18, 235))
    draw.text((tx, ty), title, font=f_title, fill=(255, 252, 242, 255))

    sub = "พายุฝนกลางป่าสน & ค่ายตะเกียง"
    sb = draw.textbbox((0, 0), sub, font=f_sub)
    sw = sb[2] - sb[0]
    sx = (1080 - sw) // 2
    sy = 326
    for dx, dy in [(-3, 3), (3, 3), (0, 4), (-2, -2), (2, -2)]:
        draw.text((sx + dx, sy + dy), sub, font=f_sub, fill=(8, 12, 18, 235))
    draw.text((sx, sy), sub, font=f_sub, fill=(255, 224, 96, 255))

    out_export = EXPORT_DIR / "S01E03_Pine_Forest_Rainstorm_THUMBNAIL.jpg"
    im.convert("RGB").save(out_export, quality=92, optimize=True)
    shutil.copy2(out_export, EP_DIR / "S01E03_Pine_Forest_Rainstorm_THUMBNAIL.jpg")
    return out_export


def build_dual_qa(final_mp4: Path):
    fdir = WORK_DIR / "qa_1fps_frames"
    if fdir.exists():
        shutil.rmtree(fdir)
    fdir.mkdir()
    run(["ffmpeg", "-y", "-i", str(final_mp4), "-vf", "fps=1,scale=180:320", str(fdir / "f_%02d.png")])
    files = sorted(fdir.glob("f_*.png"))
    cols = 8
    rows = math.ceil(len(files) / cols)
    grid = Image.new("RGB", (cols * 180, rows * 320), (16, 16, 16))
    for i, fp in enumerate(files):
        im = Image.open(fp).convert("RGB")
        d = ImageDraw.Draw(im)
        s_idx = 1
        for cp in CUT_POINTS:
            if i >= cp:
                s_idx += 1
        d.rectangle([4, 4, 78, 22], fill=(0, 0, 0))
        d.text((6, 6), f"{i:02d}s (S{s_idx})", fill=(255, 240, 80))
        grid.paste(im, ((i % cols) * 180, (i // cols) * 320))
    qa_1fps = EP_DIR / "qa_1min_1fps_motion.png"
    grid.save(qa_1fps)

    cb_rows = []
    for idx, cp in enumerate(CUT_POINTS, 1):
        pair = Image.new("RGB", (270 * 2 + 10, 480), (24, 24, 24))
        for j, (t_off, tag) in enumerate([(-0.12, f"Cut {idx} BEFORE ({cp-0.12:.2f}s)"), (+0.12, f"Cut {idx} AFTER ({cp+0.12:.2f}s)")]):
            tmp = WORK_DIR / f"cb_{idx}_{j}.png"
            run(["ffmpeg", "-y", "-ss", f"{cp + t_off:.3f}", "-i", str(final_mp4), "-vframes", "1", "-vf", "scale=270:480", str(tmp)])
            im = Image.open(tmp).convert("RGB")
            d = ImageDraw.Draw(im)
            d.rectangle([6, 6, 224, 28], fill=(0, 0, 0))
            d.text((10, 10), tag, fill=(90, 255, 160) if j == 1 else (255, 220, 80))
            pair.paste(im, (j * (270 + 10), 0))
        cb_rows.append(pair)
    cb_grid = Image.new("RGB", (270 * 2 + 10, 480 * len(cb_rows) + 8 * (len(cb_rows) - 1)), (12, 12, 12))
    for i, r_im in enumerate(cb_rows):
        cb_grid.paste(r_im, (0, i * (480 + 8)))
    qa_cb = EP_DIR / "qa_1min_cut_boundaries.png"
    cb_grid.save(qa_cb)

    dur = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(final_mp4)], text=True).strip()
    vol = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    stats = [l.strip().split("] ")[-1] for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l]
    blk = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-vf", "blackdetect=d=0.5:pix_th=0.08", "-f", "null", "-"], capture_output=True, text=True).stderr
    black_hits = [l.strip() for l in blk.splitlines() if "black_start" in l]
    print(f"FINAL S01E03 1MIN MP4: {final_mp4} ({final_mp4.stat().st_size/1024/1024:.2f} MB, dur={dur}s)")
    print(f"AUDIO STATS: {stats}")
    print(f"BLACKDETECT (>=0.5s): {black_hits}")
    print(f"QA_1FPS: {qa_1fps}")
    print(f"QA_CUT_BOUNDARIES: {qa_cb}")


if __name__ == "__main__":
    mp4 = build_master()
    thumb = build_thumbnail()
    print(f"THUMBNAIL: {thumb} ({thumb.stat().st_size/1024:.1f} KB)")
    build_dual_qa(mp4)
