"""
S01E01_Valley_Barn_Departure — Series Short Cinema Post-Production & Director Dual QA Renderer.
Implements:
  - Surgical Cut-on-Action trims (24fps exact cadence)
  - 5-Step Realism Visual Polish (Upscale FIRST 1080x1920 lanczos -> cohesive warm grade ~55% -> unifying 35mm film grain)
  - 5-Layer Cinema Sound Architecture (Continuous Barn/Valley/River Room Tone + Boosted Native Foley w/ J/L audio bridges + Cozy Adventure Score + Intentional Silence Drop on Giant Footprint Cliffhanger -> -14 LUFS master)
  - High-CTR 9:16 Cover Thumbnail (zero channel name, clean Safe Zone)
  - Mandatory Director Dual QA strips: qa_1fps_motion.png + qa_cut_boundaries.png
"""
import math
import random
import shutil
import struct
import subprocess
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WS = Path(r"C:\Users\Pcmod\makkie\pictuer\auto-make-short")
EP_DIR = WS / "06_SERIES_PROJECTS/Wandering_Cats_Adventure/Season_01/S01E01_Valley_Barn_Departure"
RAW_DIR = EP_DIR / "raw"
KF_DIR = EP_DIR / "keyframes"
WORK_DIR = EP_DIR / "work"
EXPORT_DIR = WS / "05_EXPORTS_READY/Series_Shorts/Wandering_Cats_Adventure/Season_01"

WORK_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

# Surgical Cut-on-Action Trim Table (verified frame-by-frame from raw_1fps_audit.png & s01_fine_4_to_6.png)
CLIPS = [
    {"id": "s01", "file": RAW_DIR / "s01_raw.mp4", "start": 0.00, "dur": 5.15},  # Cuts right after Leo's slow decisive blink facing Muji!
    {"id": "s02", "file": RAW_DIR / "s02_raw.mp4", "start": 0.20, "dur": 7.30},  # Full packing comedy + Leo deadpan left glance + neat pack
    {"id": "s03", "file": RAW_DIR / "s03_raw.mp4", "start": 0.15, "dur": 7.70},  # Barn exit L->R + warm glance back + trot toward pine woods
    {"id": "s04", "file": RAW_DIR / "s04_raw.mp4", "start": 0.15, "dur": 7.20},  # Pine forest entry L->R + halt + giant footprint cliffhanger
]
TOTAL_DUR = sum(c["dur"] for c in CLIPS)  # 27.35s
CUT_POINTS = []
acc = 0.0
for c in CLIPS[:-1]:
    acc += c["dur"]
    CUT_POINTS.append(acc)  # [5.15, 12.45, 20.15]


def run(cmd):
    subprocess.run(cmd, check=True)


def synthesize_continuous_ambience_and_suspense(out_wav: Path, total_sec: float, sr: int = 48000):
    """
    Layer 1 + Layer 3 + Layer 5 Suspense Bed:
      - 0.00..12.45s: Soft warm wooden barn room tone (low-passed warm air)
      - 11.65..27.35s (0.8s J-Cut bridge!): Crisp airy mountain valley & pine breeze
      - 24.85..27.35s (2.5s J-Cut bridge to EP.2!): Subtle distant rushing emerald river shimmer
      - 21.80..27.35s (Footprint Cliffhanger): Deep soft low cinema mystery drone under intentional score silence
    """
    n_samples = int(total_sec * sr)
    rng = random.Random(42)
    # Two-pole gentle filtered noise states for warm barn vs breezy valley vs rushing river
    b0 = b1 = v0 = r0 = 0.0
    samples_l = []
    samples_r = []

    for i in range(n_samples):
        t = i / sr
        wn = rng.uniform(-1.0, 1.0)
        # Warm barn air (very low frequency gentle hush)
        b0 = 0.992 * b0 + 0.008 * wn
        b1 = 0.985 * b1 + 0.015 * b0
        # Valley/pine breeze (medium-soft wind modulated gently)
        wind_mod = 0.65 + 0.35 * math.sin(2.0 * math.pi * 0.19 * t)
        v0 = 0.94 * v0 + 0.06 * wn
        valley_air = (v0 - b0) * wind_mod
        # Distant rushing river shimmer (gentle higher air texture in final 2.5s)
        r0 = 0.72 * r0 + 0.28 * wn
        river_air = (r0 - v0) * (0.8 + 0.2 * math.sin(2.0 * math.pi * 0.45 * t))

        # Envelope 1: Barn Room Tone (0..12.6s, soft fade out 11.6..12.6s)
        if t < 11.6:
            e_barn = 1.0
        elif t < 12.6:
            e_barn = 1.0 - (t - 11.6) / 1.0
        else:
            e_barn = 0.0

        # Envelope 2: Valley & Pine Wind (J-Cut starting 11.65s!)
        if t < 11.65:
            e_valley = 0.0
        elif t < 12.65:
            e_valley = (t - 11.65) / 1.0
        else:
            e_valley = 1.0

        # Envelope 3: Distant River Foreshadow (24.65s -> end, fades out last 0.45s)
        if t < 24.65:
            e_river = 0.0
        elif t < 26.2:
            e_river = (t - 24.65) / 1.55
        else:
            e_river = 1.0

        # Envelope 4: Subtle Deep Mystery Drone on Giant Footprint (21.6s -> end)
        if t < 21.6:
            e_drone = 0.0
        elif t < 23.2:
            e_drone = (t - 21.6) / 1.6
        else:
            e_drone = 1.0
        drone = (
            0.60 * math.sin(2.0 * math.pi * 65.41 * t)   # C2 warm low cinema cello pedal
            + 0.30 * math.sin(2.0 * math.pi * 98.00 * t) # G2 open fifth mystery
            + 0.10 * math.sin(2.0 * math.pi * 130.81 * t)
        )

        # Global tail fade-out last 0.45s
        tail_env = 1.0 if t < (total_sec - 0.45) else max(0.0, (total_sec - t) / 0.45)

        val_l = tail_env * (
            e_barn * b1 * 0.22
            + e_valley * valley_air * 0.065
            + e_river * river_air * 0.040
            + e_drone * drone * 0.055
        )
        # Slight natural stereo width on valley wind
        val_r = tail_env * (
            e_barn * b1 * 0.21
            + e_valley * (valley_air * 0.055 + b1 * 0.04)
            + e_river * river_air * 0.045
            + e_drone * drone * 0.055
        )
        samples_l.append(max(-0.98, min(0.98, val_l)))
        samples_r.append(max(-0.98, min(0.98, val_r)))

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for l_s, r_s in zip(samples_l, samples_r):
            frames += struct.pack("<hh", int(l_s * 32767), int(r_s * 32767))
        wf.writeframes(frames)


def build_video_and_audio():
    # 1. Process each clip: trim (Cut on Action) + Upscale FIRST (1080x1920 lanczos) + Subtle Grade + 35mm Film Grain
    seg_vids = []
    seg_auds = []
    for idx, c in enumerate(CLIPS, 1):
        out_v = WORK_DIR / f"seg_{idx}_v.mp4"
        out_a = WORK_DIR / f"seg_{idx}_a.wav"

        # Subtle cohesive cinema polish: Upscale FIRST -> clean yuv420p gentle grade (~55%) -> subtle 35mm grain (zero colorbalance edge bug!)
        vf = (
            "scale=1080:1920:flags=lanczos,"
            "fps=24,"
            "format=yuv420p,"
            "eq=contrast=1.03:saturation=0.96:brightness=0.01,"
            "noise=alls=4:allf=t+u"
        )
        if idx == len(CLIPS):
            fade_start = max(0.0, c["dur"] - 0.45)
            vf += f",fade=t=out:st={fade_start:.2f}:d=0.45"

        run([
            "ffmpeg", "-y",
            "-ss", f"{c['start']:.3f}", "-t", f"{c['dur']:.3f}",
            "-i", str(c["file"]),
            "-an", "-vf", vf,
            "-c:v", "libx264", "-preset", "medium", "-crf", "16",
            str(out_v),
        ])

        # Extract & boost native live foley/cat audio cleanly (highpass 55Hz, +13dB, soft limiter, 48kHz stereo)
        af = "highpass=f=55,volume=13dB,alimiter=limit=0.88:attack=5:release=60"
        if idx == 1:
            af += ",afade=t=in:st=0:d=0.08"
        if idx == len(CLIPS):
            fade_start = max(0.0, c["dur"] - 0.45)
            af += f",afade=t=out:st={fade_start:.2f}:d=0.45"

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

    # 2. Concatenate video seamlessly (clean hard cuts on action!)
    concat_txt = WORK_DIR / "concat_v.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in seg_vids) + "\n",
        encoding="utf-8",
    )
    video_only = WORK_DIR / "s01e01_video_polished.mp4"
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt),
        "-c", "copy",
        str(video_only),
    ])

    # 3. Join native foley tracks seamlessly with tiny 0.08s click-free fades at boundaries (preserving exact sync!)
    foley_concat = WORK_DIR / "foley_master.wav"
    af_join = (
        "[0:a]afade=t=out:st=5.07:d=0.08[a0];"
        "[1:a]afade=t=in:st=0:d=0.08,afade=t=out:st=7.22:d=0.08[a1];"
        "[2:a]afade=t=in:st=0:d=0.08,afade=t=out:st=7.62:d=0.08[a2];"
        "[3:a]afade=t=in:st=0:d=0.08[a3];"
        "[a0][a1][a2][a3]concat=n=4:v=0:a=1[foley]"
    )
    run([
        "ffmpeg", "-y",
        "-i", str(seg_auds[0]), "-i", str(seg_auds[1]),
        "-i", str(seg_auds[2]), "-i", str(seg_auds[3]),
        "-filter_complex", af_join, "-map", "[foley]",
        "-ar", "48000", "-ac", "2",
        str(foley_concat),
    ])

    # 4. Synthesize Layer 1/3/5 Room Tone + Valley Wind + Distant River J-Cut + Mystery Drone
    amb_wav = WORK_DIR / "ambience_5layer.wav"
    synthesize_continuous_ambience_and_suspense(amb_wav, TOTAL_DUR)

    # 5. Layer 5 Cozy Adventure Underscore (calm_ambient.wav -> swells at S3 valley departure -> DROPS TO SILENCE at S4 footprint halt 20.4..21.8s!)
    bgm_src = WS / "04_SHARED_ASSETS/BGM/calm_ambient.wav"
    score_wav = WORK_DIR / "score_dynamic.wav"
    # Dynamic volume envelope: gentle in Barn (0.14), warmer swell in Valley Departure 12.2..20.3s (0.20), smooth drop to 0.00 at 20.4..21.8s!
    vol_expr = (
        "if(lt(t,0.8), 0.13*(t/0.8), "
        "if(lt(t,12.2), 0.13, "
        "if(lt(t,13.4), 0.13 + 0.07*((t-12.2)/1.2), "
        "if(lt(t,20.3), 0.20, "
        "if(lt(t,21.7), 0.20*(1-(t-20.3)/1.4), 0.0)))))"
    )
    run([
        "ffmpeg", "-y", "-stream_loop", "-1", "-i", str(bgm_src),
        "-t", f"{TOTAL_DUR:.3f}",
        "-af", f"highpass=f=80,lowpass=f=7500,volume='{vol_expr}':eval=frame",
        "-ar", "48000", "-ac", "2",
        str(score_wav),
    ])

    # 6. Mix ALL 5 Audio Layers & Master to -14.0 LUFS (True Peak -1.5 dB, natural cinema dynamic range LRA=11)
    master_audio = WORK_DIR / "master_audio_14lufs.wav"
    run([
        "ffmpeg", "-y",
        "-i", str(foley_concat),
        "-i", str(amb_wav),
        "-i", str(score_wav),
        "-filter_complex",
        "[0:a][1:a][2:a]amix=inputs=3:duration=first:normalize=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=11[out]",
        "-map", "[out]", "-ar", "48000", "-ac", "2",
        str(master_audio),
    ])

    # 7. Mux Final 1080x1920 24fps Cinema Master
    final_mp4 = EXPORT_DIR / "S01E01_Valley_Barn_Departure_FINAL.mp4"
    run([
        "ffmpeg", "-y",
        "-i", str(video_only),
        "-i", str(master_audio),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        "-shortest",
        str(final_mp4),
    ])
    # Also save local copy in EP folder
    shutil.copy2(final_mp4, EP_DIR / "S01E01_Valley_Barn_Departure_FINAL.mp4")
    return final_mp4


def build_thumbnail():
    """High-CTR 9:16 Cover Thumbnail (1080x1920, < 2 MB, zero channel name, clean top title)."""
    src = KF_DIR / "s03_start_valley_departure.jpg"
    im = Image.open(src).convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS)

    # Subtle top gradient scrim so text pops cleanly over misty sky without touching barn or cats
    overlay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(0, 560):
        alpha = int(165 * (1.0 - y / 560.0) ** 1.4)
        od.line([(0, y), (1080, y)], fill=(12, 18, 14, alpha))
    im = Image.alpha_composite(im.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(im)

    font_dir = WS / "04_SHARED_ASSETS/Brand_Kit/fonts"
    f_title = ImageFont.truetype(str(font_dir / "Kanit-ExtraBold.ttf"), 98)
    f_sub = ImageFont.truetype(str(font_dir / "Kanit-Bold.ttf"), 42)
    f_pill = ImageFont.truetype(str(font_dir / "Kanit-Bold.ttf"), 34)

    # Compact golden pill: SEASON 1 • EP.1 (zero channel name!)
    pill_txt = "SEASON 1  •  EP.1"
    pb = draw.textbbox((0, 0), pill_txt, font=f_pill)
    pw, ph = pb[2] - pb[0], pb[3] - pb[1]
    px = (1080 - pw) // 2
    py = 148
    draw.rounded_rectangle([px - 28, py - 12, px + pw + 28, py + ph + 16], radius=26, fill=(238, 185, 52, 240))
    draw.text((px, py - 2), pill_txt, font=f_pill, fill=(24, 18, 10, 255))

    # Main Title: สองเหมียวพเนจร
    title = "สองเหมียวพเนจร"
    tb = draw.textbbox((0, 0), title, font=f_title)
    tw = tb[2] - tb[0]
    tx = (1080 - tw) // 2
    ty = 216
    # Crisp dark drop shadow + warm white fill
    for dx, dy in [(-4, 4), (4, 4), (0, 6), (-3, -3), (3, -3)]:
        draw.text((tx + dx, ty + dy), title, font=f_title, fill=(10, 14, 12, 220))
    draw.text((tx, ty), title, font=f_title, fill=(255, 250, 236, 255))

    # Clean short subtitle: วันแพ็กกระเป๋าออกเดินทาง
    sub = "วันแพ็กกระเป๋าออกเดินทาง"
    sb = draw.textbbox((0, 0), sub, font=f_sub)
    sw = sb[2] - sb[0]
    sx = (1080 - sw) // 2
    sy = 326
    for dx, dy in [(-3, 3), (3, 3), (0, 4), (-2, -2), (2, -2)]:
        draw.text((sx + dx, sy + dy), sub, font=f_sub, fill=(10, 14, 12, 235))
    draw.text((sx, sy), sub, font=f_sub, fill=(248, 224, 132, 255))

    out_export = EXPORT_DIR / "S01E01_Valley_Barn_Departure_THUMBNAIL.jpg"
    im.convert("RGB").save(out_export, quality=92, optimize=True)
    shutil.copy2(out_export, EP_DIR / "S01E01_Valley_Barn_Departure_THUMBNAIL.jpg")
    return out_export


def build_director_dual_qa(final_mp4: Path):
    """Build BOTH Mandatory Director QA grids: qa_1fps_motion.png + qa_cut_boundaries.png."""
    # 1. qa_1fps_motion.png (28 cells: 7 cols x 4 rows covering 0..27s)
    frames_dir = WORK_DIR / "qa_1fps_frames"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir()
    run([
        "ffmpeg", "-y", "-i", str(final_mp4),
        "-vf", "fps=1,scale=216:384",
        str(frames_dir / "f_%02d.png"),
    ])
    files = sorted(frames_dir.glob("f_*.png"))
    cols = 7
    rows = math.ceil(len(files) / cols)
    grid = Image.new("RGB", (cols * 216, rows * 384), (16, 16, 16))
    for i, fp in enumerate(files):
        im = Image.open(fp).convert("RGB")
        d = ImageDraw.Draw(im)
        sec = i
        scene_tag = "S1" if sec < 5.15 else ("S2" if sec < 12.45 else ("S3" if sec < 20.15 else "S4"))
        d.rectangle([4, 4, 84, 24], fill=(0, 0, 0))
        d.text((8, 7), f"{sec:02d}s ({scene_tag})", fill=(255, 240, 80))
        grid.paste(im, ((i % cols) * 216, (i // cols) * 384))
    qa_1fps = EP_DIR / "qa_1fps_motion.png"
    grid.save(qa_1fps)

    # 2. qa_cut_boundaries.png (3 cuts x 2 columns: [Cut - 0.12s | Cut + 0.12s])
    cb_rows = []
    for idx, cp in enumerate(CUT_POINTS, 1):
        pair = Image.new("RGB", (360 * 2 + 12, 640), (24, 24, 24))
        for j, (t_off, tag) in enumerate([(-0.12, f"Cut {idx} BEFORE ({cp-0.12:.2f}s)"), (+0.12, f"Cut {idx} AFTER ({cp+0.12:.2f}s)")]):
            tmp = WORK_DIR / f"cb_{idx}_{j}.png"
            run([
                "ffmpeg", "-y", "-ss", f"{cp + t_off:.3f}",
                "-i", str(final_mp4), "-vframes", "1",
                "-vf", "scale=360:640", str(tmp),
            ])
            im = Image.open(tmp).convert("RGB")
            d = ImageDraw.Draw(im)
            d.rectangle([8, 8, 250, 34], fill=(0, 0, 0))
            d.text((14, 14), tag, fill=(90, 255, 160) if j == 1 else (255, 220, 80))
            pair.paste(im, (j * (360 + 12), 0))
        cb_rows.append(pair)
    cb_grid = Image.new("RGB", (360 * 2 + 12, 640 * len(cb_rows) + 12 * (len(cb_rows) - 1)), (12, 12, 12))
    for i, r_im in enumerate(cb_rows):
        cb_grid.paste(r_im, (0, i * (640 + 12)))
    qa_cb = EP_DIR / "qa_cut_boundaries.png"
    cb_grid.save(qa_cb)

    # Probe final technical stats
    dur = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(final_mp4)],
        text=True,
    ).strip()
    vol = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    stats = [l.strip().split("] ")[-1] for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l]
    blk = subprocess.run(["ffmpeg", "-i", str(final_mp4), "-vf", "blackdetect=d=0.5:pix_th=0.08", "-f", "null", "-"], capture_output=True, text=True).stderr
    black_hits = [l.strip() for l in blk.splitlines() if "black_start" in l]
    print(f"FINAL MP4: {final_mp4} ({final_mp4.stat().st_size/1024/1024:.2f} MB, dur={dur}s)")
    print(f"AUDIO STATS: {stats}")
    print(f"BLACKDETECT (>=0.5s): {black_hits}")
    print(f"QA_1FPS: {qa_1fps}")
    print(f"QA_CUT_BOUNDARIES: {qa_cb}")


if __name__ == "__main__":
    final_mp4 = build_video_and_audio()
    thumb = build_thumbnail()
    print(f"THUMBNAIL: {thumb} ({thumb.stat().st_size/1024:.1f} KB)")
    build_director_dual_qa(final_mp4)
