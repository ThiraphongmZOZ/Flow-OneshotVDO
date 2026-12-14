"""
S01E02_Emerald_River_Floatie (1-Minute 8-Shot Silent Cinema Master)
Combines 4 NEW Veo 3.1 - Lite Bridge Shots (40 cr) + 4 Existing Spotless Omni 1.2 Flash Hero Shots (0 cr):
  Shot 1 (0.00-6.20s)  : S1_v2 Arriving on Sunny Boulder w/ EP1 Backpacks (Omni)
  Shot 2 (6.20-13.00s) : B1 Unpacking Yellow Duck Floatie & Sunglasses/Watermelon Floatie (Lite 10 cr)
  Shot 3 (13.00-20.30s): S2 Backpacks on Boulder + Muji Splashing & Leo Poking Watermelon Ring (Omni)
  Shot 4 (20.30-27.70s): B2 Reluctant Boss Leo Carefully Stepping All 4 Paws Into Watermelon Floatie! (Lite 10 cr)
  Shot 5 (27.70-35.20s): S3 Iconic Viral Emerald River Floatie Cruise Climax (Omni)
  Shot 6 (35.20-42.40s): B3 Stepping Ashore From Empty Floaties Back Up to Waiting Backpacks (Lite 10 cr)
  Shot 7 (42.40-49.20s): B4 Backpacks Restored Walking Toward Giant Mossy Tree-Root Arch (Lite 10 cr)
  Shot 8 (49.20-56.70s): S4 Storm Clouds Roll In + Thunder & First Raindrops Cliffhanger (Omni)
Total Runtime: 56.70s (~1 Full Minute Silent Cinema, 1080x1920 24fps, 5-Layer Sound -14 LUFS, 35mm Grain)
"""
import math
import random
import shutil
import struct
import subprocess
import wave
from pathlib import Path
from PIL import Image, ImageDraw

WS = Path(r"C:\Users\Pcmod\makkie\pictuer\auto-make-short")
EP_DIR = WS / "06_SERIES_PROJECTS/Wandering_Cats_Adventure/Season_01/S01E02_Emerald_River_Floatie"
RAW_DIR = EP_DIR / "raw"
WORK_DIR = EP_DIR / "work_1min"
EXPORT_DIR = WS / "05_EXPORTS_READY/Series_Shorts/Wandering_Cats_Adventure/Season_01"

WORK_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

CLIPS = [
    {"id": "01_arrive",  "file": RAW_DIR / "s01_v2_raw.mp4",       "start": 0.00, "dur": 6.20, "gain_db": 9.0},
    {"id": "02_unpack",  "file": RAW_DIR / "b01_shot2_unpack.mp4", "start": 0.00, "dur": 6.80, "gain_db": 9.0},
    {"id": "03_setup",   "file": RAW_DIR / "s02_raw.mp4",          "start": 0.10, "dur": 7.30, "gain_db": 8.0},
    {"id": "04_stepin",  "file": RAW_DIR / "b02_shot4_step_in.mp4","start": 0.00, "dur": 7.40, "gain_db": 8.5},
    {"id": "05_cruise",  "file": RAW_DIR / "s03_raw.mp4",          "start": 0.10, "dur": 7.50, "gain_db": 8.0},
    {"id": "06_ashore",  "file": RAW_DIR / "b03_shot6_ashore.mp4", "start": 0.00, "dur": 7.20, "gain_db": 9.0},
    {"id": "07_archwalk","file": RAW_DIR / "b04_shot7_walk_arch.mp4","start": 0.00, "dur": 6.80, "gain_db": 11.5},
    {"id": "08_storm",   "file": RAW_DIR / "s04_raw.mp4",          "start": 0.10, "dur": 7.50, "gain_db": 5.5},
]
TOTAL_DUR = sum(c["dur"] for c in CLIPS)  # 56.70s
CUT_POINTS = []
acc = 0.0
for c in CLIPS[:-1]:
    acc += c["dur"]
    CUT_POINTS.append(acc)  # [6.20, 13.00, 20.30, 27.70, 35.20, 42.40, 49.20]


def run(cmd):
    subprocess.run(cmd, check=True)


def synthesize_5layer_river_storm(out_wav: Path, total_sec: float, sr: int = 48000):
    """
    Continuous Room Tone & Nature Ambience across all 8 shots:
      - 0.00..42.80s: Continuous sparkling emerald mountain river & cascade waterfall (glues Shots 1-6!)
      - 41.80..56.70s (1.0s J-Cut into Shot 7!): Rising cool pre-storm pine forest wind
      - 51.20s & 54.00s (Shot 8 Storm): Deep distant rolling thunder rumbles + delicate first raindrops (53.8s -> end)
    """
    n_samples = int(total_sec * sr)
    rng = random.Random(20262)
    lp1 = lp2 = bp = hp = th1 = th2 = 0.0
    sl, sr_arr = [], []

    for i in range(n_samples):
        t = i / sr
        wn = rng.uniform(-1.0, 1.0)
        lp1 = 0.96 * lp1 + 0.04 * wn
        lp2 = 0.992 * lp2 + 0.008 * wn
        river_body = lp1 * 0.7 + (wn - lp1) * 0.16
        river_mod = 0.85 + 0.15 * math.sin(2.0 * math.pi * 0.29 * t)

        bp = 0.94 * bp + 0.06 * wn
        wind_mod = 0.55 + 0.45 * math.sin(2.0 * math.pi * 0.23 * t + 0.8)
        storm_wind = (bp - lp2) * wind_mod

        th1 = 0.994 * th1 + 0.006 * wn
        th2 = 0.990 * th2 + 0.010 * th1
        th_e1 = math.exp(-((t - 51.4) ** 2) / 0.60) if 49.8 < t < 53.5 else 0.0
        th_e2 = math.exp(-((t - 54.2) ** 2) / 0.75) if 52.6 < t < 56.5 else 0.0
        thunder = th2 * (th_e1 * 1.15 + th_e2 * 1.45)

        hp = 0.45 * hp + 0.55 * wn
        rain_tex = (wn - hp) * (0.0 if t < 53.6 else min(1.0, (t - 53.6) / 1.5))

        e_drone = 0.0 if t < 49.6 else min(1.0, (t - 49.6) / 1.6)
        drone = 0.65 * math.sin(2.0 * math.pi * 58.27 * t) + 0.35 * math.sin(2.0 * math.pi * 87.31 * t)

        e_river = 1.0 if t < 41.8 else (max(0.0, 1.0 - (t - 41.8) / 1.8) if t < 43.6 else 0.0)
        e_wind = 0.0 if t < 41.8 else (min(1.0, (t - 41.8) / 1.8) if t < 43.6 else 1.0)
        tail_env = 1.0 if t < (total_sec - 0.50) else max(0.0, (total_sec - t) / 0.50)

        vl = tail_env * (e_river * river_body * river_mod * 0.09 + e_wind * storm_wind * 0.095 + thunder * 0.65 + rain_tex * 0.028 + e_drone * drone * 0.045)
        vr = tail_env * (e_river * (river_body * 0.85 + lp2 * 0.25) * river_mod * 0.09 + e_wind * (storm_wind * 0.85 + lp2 * 0.15) * 0.095 + thunder * 0.62 + rain_tex * 0.030 + e_drone * drone * 0.045)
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
    video_only = WORK_DIR / "s01e02_1min_video.mp4"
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
    synthesize_5layer_river_storm(amb_wav, TOTAL_DUR)

    # Dynamic Joyful Score: bright river arrival -> playful floatie setup -> peaks during Floatie Cruise (27.7-35.2s) -> tapers softly as clouds gather (42.4-48.8s) -> COMPLETE INTENTIONAL SILENCE at Shot 8 Storm Arch!
    bgm_src = WS / "04_SHARED_ASSETS/BGM/happy_lifestyle.wav"
    score_wav = WORK_DIR / "score_dynamic.wav"
    vol_expr = (
        "if(lt(t,0.9), 0.11*(t/0.9), "
        "if(lt(t,27.5), 0.13, "
        "if(lt(t,28.8), 0.13 + 0.08*((t-27.5)/1.3), "
        "if(lt(t,35.5), 0.21, "
        "if(lt(t,42.4), 0.14, "
        "if(lt(t,48.8), 0.14*(1-(t-42.4)/6.4), 0.0))))))"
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
        "-i", str(foley_concat), "-i", str(amb_wav), "-i", str(score_wav),
        "-filter_complex", "[0:a][1:a][2:a]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
        "-map", "[out]", "-ar", "48000", "-ac", "2",
        str(master_audio),
    ])

    final_mp4 = EXPORT_DIR / "S01E02_Emerald_River_Floatie_1MIN_FINAL.mp4"
    run([
        "ffmpeg", "-y",
        "-i", str(video_only), "-i", str(master_audio),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-shortest",
        str(final_mp4),
    ])
    shutil.copy2(final_mp4, EP_DIR / "S01E02_Emerald_River_Floatie_1MIN_FINAL.mp4")
    return final_mp4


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
    print(f"FINAL S01E02 1MIN MP4: {final_mp4} ({final_mp4.stat().st_size/1024/1024:.2f} MB, dur={dur}s)")
    print(f"AUDIO STATS: {stats}")
    print(f"BLACKDETECT (>=0.5s): {black_hits}")
    print(f"QA_1FPS: {qa_1fps}")
    print(f"QA_CUT_BOUNDARIES: {qa_cb}")


if __name__ == "__main__":
    mp4 = build_master()
    build_dual_qa(mp4)
