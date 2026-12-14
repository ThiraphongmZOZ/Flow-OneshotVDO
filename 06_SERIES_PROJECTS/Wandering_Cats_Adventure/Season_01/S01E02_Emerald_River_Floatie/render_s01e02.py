"""
S01E02_Emerald_River_Floatie — Series Short Cinema Post-Production & Director Dual QA Renderer.
Implements:
  - Surgical Cut-on-Action trims (24fps exact cadence, using verified S01_v2 + S02 + S03 + S04)
  - 5-Step Realism Visual Polish (Upscale FIRST 1080x1920 lanczos -> clean yuv420p gentle grade, ZERO colorbalance red-edge bug -> unifying 35mm film grain)
  - 5-Layer Cinema Sound Architecture (Continuous Emerald River Flow -> J-Cut Pre-Storm Pine Wind + Distant Rolling Thunder + First Raindrops + Boosted Native Foley + Playful Score dropping to Intentional Silence at S4 Storm -> -14 LUFS master)
  - High-CTR 9:16 Cover Thumbnail (Duck & Watermelon Floatie Cruise, zero channel name)
  - Mandatory Director Dual QA strips: qa_1fps_motion.png + qa_cut_boundaries.png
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
EP_DIR = WS / "06_SERIES_PROJECTS/Wandering_Cats_Adventure/Season_01/S01E02_Emerald_River_Floatie"
RAW_DIR = EP_DIR / "raw"
KF_DIR = EP_DIR / "keyframes"
WORK_DIR = EP_DIR / "work"
EXPORT_DIR = WS / "05_EXPORTS_READY/Series_Shorts/Wandering_Cats_Adventure/Season_01"

WORK_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

CLIPS = [
    {"id": "s01", "file": RAW_DIR / "s01_v2_raw.mp4", "start": 0.00, "dur": 6.20, "gain_db": 9.0},
    {"id": "s02", "file": RAW_DIR / "s02_raw.mp4",    "start": 0.10, "dur": 7.30, "gain_db": 8.0},
    {"id": "s03", "file": RAW_DIR / "s03_raw.mp4",    "start": 0.10, "dur": 7.50, "gain_db": 8.0},
    {"id": "s04", "file": RAW_DIR / "s04_raw.mp4",    "start": 0.10, "dur": 7.50, "gain_db": 5.5},
]
TOTAL_DUR = sum(c["dur"] for c in CLIPS)  # 28.50s
CUT_POINTS = []
acc = 0.0
for c in CLIPS[:-1]:
    acc += c["dur"]
    CUT_POINTS.append(acc)  # [6.20, 13.50, 21.00]


def run(cmd):
    subprocess.run(cmd, check=True)


def synthesize_river_and_storm_ambience(out_wav: Path, total_sec: float, sr: int = 48000):
    """
    Layer 1 + Layer 3 + Layer 5 Storm Tension:
      - 0.00..21.20s: Sparkling emerald river stream + gentle mountain cascade glue across S1-S3
      - 20.20..28.50s (0.8s J-Cut bridge!): Cool rising pre-storm pine wind + two subtle distant rolling thunder rumbles + first raindrops
    """
    n_samples = int(total_sec * sr)
    rng = random.Random(2026)
    lp1 = lp2 = bp = hp = th1 = th2 = 0.0
    samples_l = []
    samples_r = []

    for i in range(n_samples):
        t = i / sr
        wn = rng.uniform(-1.0, 1.0)
        # River continuous sparkle & flow (warm water rumble + crisp high water sheen)
        lp1 = 0.96 * lp1 + 0.04 * wn
        lp2 = 0.992 * lp2 + 0.008 * wn
        river_body = lp1 * 0.7 + (wn - lp1) * 0.16
        river_mod = 0.85 + 0.15 * math.sin(2.0 * math.pi * 0.31 * t)

        # Rising pre-storm pine wind (modulated eerie wind)
        bp = 0.94 * bp + 0.06 * wn
        wind_mod = 0.55 + 0.45 * math.sin(2.0 * math.pi * 0.27 * t + 0.8)
        storm_wind = (bp - lp2) * wind_mod

        # Distant low rolling thunder (very low-passed filtered noise bursts at ~23.1s and ~25.7s)
        th1 = 0.994 * th1 + 0.006 * wn
        th2 = 0.990 * th2 + 0.010 * th1
        th_env1 = math.exp(-((t - 23.4) ** 2) / 0.55) if 22.0 < t < 25.5 else 0.0
        th_env2 = math.exp(-((t - 26.0) ** 2) / 0.70) if 24.6 < t < 28.2 else 0.0
        thunder = th2 * (th_env1 * 1.15 + th_env2 * 1.45)

        # Delicate first raindrop shimmer starting softly at 25.8s
        hp = 0.45 * hp + 0.55 * wn
        rain_tex = (wn - hp) * (0.0 if t < 25.8 else min(1.0, (t - 25.8) / 1.4))

        # Subtle ominous low cello pedal under S4 storm (21.6s -> end)
        e_drone = 0.0 if t < 21.6 else min(1.0, (t - 21.6) / 1.5)
        drone = (
            0.65 * math.sin(2.0 * math.pi * 58.27 * t)   # Bb1 brooding low storm pedal
            + 0.35 * math.sin(2.0 * math.pi * 87.31 * t) # F2
        )

        # Crossfade envelopes: River (0..21.4s) -> Storm Wind (J-Cut at 20.2s)
        if t < 20.2:
            e_river = 1.0
        elif t < 21.4:
            e_river = 1.0 - (t - 20.2) / 1.2
        else:
            e_river = 0.0

        if t < 20.2:
            e_wind = 0.0
        elif t < 21.4:
            e_wind = (t - 20.2) / 1.2
        else:
            e_wind = 1.0

        tail_env = 1.0 if t < (total_sec - 0.45) else max(0.0, (total_sec - t) / 0.45)

        val_l = tail_env * (
            e_river * river_body * river_mod * 0.095
            + e_wind * storm_wind * 0.10
            + thunder * 0.65
            + rain_tex * 0.025
            + e_drone * drone * 0.045
        )
        val_r = tail_env * (
            e_river * (river_body * 0.85 + lp2 * 0.25) * river_mod * 0.095
            + e_wind * (storm_wind * 0.85 + lp2 * 0.15) * 0.10
            + thunder * 0.62
            + rain_tex * 0.028
            + e_drone * drone * 0.045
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
    seg_vids = []
    seg_auds = []
    for idx, c in enumerate(CLIPS, 1):
        out_v = WORK_DIR / f"seg_{idx}_v.mp4"
        out_a = WORK_DIR / f"seg_{idx}_a.wav"

        # Clean 5-step realism polish: Upscale FIRST -> clean yuv420p gentle grade (NO colorbalance edge bug!) -> subtle 35mm grain
        vf = (
            "scale=1080:1920:flags=lanczos,"
            "fps=24,"
            "format=yuv420p,"
            "eq=contrast=1.03:saturation=0.97:brightness=0.01,"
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

        af = f"highpass=f=55,volume={c['gain_db']}dB,alimiter=limit=0.88:attack=5:release=60"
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

    concat_txt = WORK_DIR / "concat_v.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in seg_vids) + "\n",
        encoding="utf-8",
    )
    video_only = WORK_DIR / "s01e02_video_polished.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(video_only)])

    # Click-free synchronized foley join
    foley_concat = WORK_DIR / "foley_master.wav"
    af_join = (
        f"[0:a]afade=t=out:st={CLIPS[0]['dur']-0.08:.2f}:d=0.08[a0];"
        f"[1:a]afade=t=in:st=0:d=0.08,afade=t=out:st={CLIPS[1]['dur']-0.08:.2f}:d=0.08[a1];"
        f"[2:a]afade=t=in:st=0:d=0.08,afade=t=out:st={CLIPS[2]['dur']-0.08:.2f}:d=0.08[a2];"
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

    amb_wav = WORK_DIR / "ambience_5layer.wav"
    synthesize_river_and_storm_ambience(amb_wav, TOTAL_DUR)

    # Layer 5 Playful Cozy Score (happy_lifestyle.wav -> peaks on S3 Floatie Cruise -> DROPS TO SILENCE on S4 Storm Arch!)
    bgm_src = WS / "04_SHARED_ASSETS/BGM/happy_lifestyle.wav"
    score_wav = WORK_DIR / "score_dynamic.wav"
    vol_expr = (
        "if(lt(t,0.7), 0.11*(t/0.7), "
        "if(lt(t,6.2), 0.11, "
        "if(lt(t,13.5), 0.14, "
        "if(lt(t,14.5), 0.14 + 0.06*((t-13.5)/1.0), "
        "if(lt(t,20.8), 0.20, "
        "if(lt(t,22.2), 0.20*(1-(t-20.8)/1.4), 0.0))))))"
    )
    run([
        "ffmpeg", "-y", "-stream_loop", "-1", "-i", str(bgm_src),
        "-t", f"{TOTAL_DUR:.3f}",
        "-af", f"highpass=f=90,lowpass=f=7000,volume='{vol_expr}':eval=frame",
        "-ar", "48000", "-ac", "2",
        str(score_wav),
    ])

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

    final_mp4 = EXPORT_DIR / "S01E02_Emerald_River_Floatie_FINAL.mp4"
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
    shutil.copy2(final_mp4, EP_DIR / "S01E02_Emerald_River_Floatie_FINAL.mp4")
    return final_mp4


def build_thumbnail():
    """High-CTR 9:16 Cover Thumbnail featuring our viral Duck + Watermelon Sunglasses Floatie Cruise!"""
    src = KF_DIR / "s03_start_floatie_cruise.jpg"
    im = Image.open(src).convert("RGB").resize((1080, 1920), Image.Resampling.LANCZOS)

    overlay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(0, 560):
        alpha = int(175 * (1.0 - y / 560.0) ** 1.35)
        od.line([(0, y), (1080, y)], fill=(10, 22, 18, alpha))
    im = Image.alpha_composite(im.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(im)

    font_dir = WS / "04_SHARED_ASSETS/Brand_Kit/fonts"
    f_title = ImageFont.truetype(str(font_dir / "Kanit-ExtraBold.ttf"), 96)
    f_sub = ImageFont.truetype(str(font_dir / "Kanit-Bold.ttf"), 42)
    f_pill = ImageFont.truetype(str(font_dir / "Kanit-Bold.ttf"), 34)

    pill_txt = "SEASON 1  •  EP.2"
    pb = draw.textbbox((0, 0), pill_txt, font=f_pill)
    pw, ph = pb[2] - pb[0], pb[3] - pb[1]
    px = (1080 - pw) // 2
    py = 148
    draw.rounded_rectangle([px - 28, py - 12, px + pw + 28, py + ph + 16], radius=26, fill=(238, 192, 48, 245))
    draw.text((px, py - 2), pill_txt, font=f_pill, fill=(22, 16, 8, 255))

    title = "สองเหมียวพเนจร"
    tb = draw.textbbox((0, 0), title, font=f_title)
    tw = tb[2] - tb[0]
    tx = (1080 - tw) // 2
    ty = 214
    for dx, dy in [(-4, 4), (4, 4), (0, 6), (-3, -3), (3, -3)]:
        draw.text((tx + dx, ty + dy), title, font=f_title, fill=(8, 16, 14, 230))
    draw.text((tx, ty), title, font=f_title, fill=(255, 252, 240, 255))

    sub = "ภารกิจห่วงยางลำธารมรกต"
    sb = draw.textbbox((0, 0), sub, font=f_sub)
    sw = sb[2] - sb[0]
    sx = (1080 - sw) // 2
    sy = 326
    for dx, dy in [(-3, 3), (3, 3), (0, 4), (-2, -2), (2, -2)]:
        draw.text((sx + dx, sy + dy), sub, font=f_sub, fill=(8, 16, 14, 235))
    draw.text((sx, sy), sub, font=f_sub, fill=(132, 248, 212, 255))

    out_export = EXPORT_DIR / "S01E02_Emerald_River_Floatie_THUMBNAIL.jpg"
    im.convert("RGB").save(out_export, quality=92, optimize=True)
    shutil.copy2(out_export, EP_DIR / "S01E02_Emerald_River_Floatie_THUMBNAIL.jpg")
    return out_export


def build_director_dual_qa(final_mp4: Path):
    frames_dir = WORK_DIR / "qa_1fps_frames"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir()
    run(["ffmpeg", "-y", "-i", str(final_mp4), "-vf", "fps=1,scale=216:384", str(frames_dir / "f_%02d.png")])
    files = sorted(frames_dir.glob("f_*.png"))
    cols = 7
    rows = math.ceil(len(files) / cols)
    grid = Image.new("RGB", (cols * 216, rows * 384), (16, 16, 16))
    for i, fp in enumerate(files):
        im = Image.open(fp).convert("RGB")
        d = ImageDraw.Draw(im)
        sec = i
        scene_tag = "S1" if sec < CUT_POINTS[0] else ("S2" if sec < CUT_POINTS[1] else ("S3" if sec < CUT_POINTS[2] else "S4"))
        d.rectangle([4, 4, 84, 24], fill=(0, 0, 0))
        d.text((8, 7), f"{sec:02d}s ({scene_tag})", fill=(255, 240, 80))
        grid.paste(im, ((i % cols) * 216, (i // cols) * 384))
    qa_1fps = EP_DIR / "qa_1fps_motion.png"
    grid.save(qa_1fps)

    cb_rows = []
    for idx, cp in enumerate(CUT_POINTS, 1):
        pair = Image.new("RGB", (360 * 2 + 12, 640), (24, 24, 24))
        for j, (t_off, tag) in enumerate([(-0.12, f"Cut {idx} BEFORE ({cp-0.12:.2f}s)"), (+0.12, f"Cut {idx} AFTER ({cp+0.12:.2f}s)")]):
            tmp = WORK_DIR / f"cb_{idx}_{j}.png"
            run(["ffmpeg", "-y", "-ss", f"{cp + t_off:.3f}", "-i", str(final_mp4), "-vframes", "1", "-vf", "scale=360:640", str(tmp)])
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
