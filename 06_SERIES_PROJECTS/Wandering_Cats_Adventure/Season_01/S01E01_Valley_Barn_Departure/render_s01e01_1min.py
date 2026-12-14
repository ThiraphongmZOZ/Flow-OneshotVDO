"""
S01E01_Valley_Barn_Departure (1-Minute 8-Shot Silent Cinema Master)
Combines 4 NEW Veo 3.1 - Lite Bridge Shots (40 cr) + 4 Existing Spotless Omni 1.2 Flash Hero Shots (0 cr):
  Shot 1 (0.00-6.80s)  : B1 Barn Morning & Crate Tip off Bench (Lite 10 cr)
  Shot 2 (6.80-11.95s) : S1 Map & Brass Key Discovery + Decisive Slow Blink (Omni)
  Shot 3 (11.95-19.15s): B2 Pulling Out Empty Backpacks, Map & Dried Fish Pile (Lite 10 cr)
  Shot 4 (19.15-26.45s): S2 Comedic Backpack Packing & Deadpan Leo Stare (Omni)
  Shot 5 (26.45-33.85s): B3 Wearing Backpacks & Leo Pushing Barn Door Open to Golden Valley! (Lite 10 cr)
  Shot 6 (33.85-41.55s): S3 Sweeping Valley Departure + Warm Glance Back at Barn (Omni)
  Shot 7 (41.55-48.75s): B4 Walking Deeper Into Sunlit Mossy Pine Forest Trail (Lite 10 cr)
  Shot 8 (48.75-55.95s): S4 Signpost Halt & Giant Muddy Footprint Cliffhanger (Omni)
Total Runtime: 55.95s (~1 Full Minute Silent Cinema, 1080x1920 24fps, 5-Layer Sound -14 LUFS, 35mm Grain)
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
EP_DIR = WS / "06_SERIES_PROJECTS/Wandering_Cats_Adventure/Season_01/S01E01_Valley_Barn_Departure"
RAW_DIR = EP_DIR / "raw"
WORK_DIR = EP_DIR / "work_1min"
EXPORT_DIR = WS / "05_EXPORTS_READY/Series_Shorts/Wandering_Cats_Adventure/Season_01"

WORK_DIR.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

CLIPS = [
    {"id": "01_crate",  "file": RAW_DIR / "b01_shot1_crate.mp4",  "start": 0.00, "dur": 6.80, "gain_db": 7.5},
    {"id": "02_map",    "file": RAW_DIR / "s01_raw.mp4",          "start": 0.00, "dur": 5.15, "gain_db": 12.5},
    {"id": "03_prep",   "file": RAW_DIR / "b02_shot3_prep.mp4",   "start": 0.00, "dur": 7.20, "gain_db": 13.0},
    {"id": "04_pack",   "file": RAW_DIR / "s02_raw.mp4",          "start": 0.20, "dur": 7.30, "gain_db": 12.5},
    {"id": "05_door",   "file": RAW_DIR / "b03_shot5_door.mp4",   "start": 0.00, "dur": 7.40, "gain_db": 11.0},
    {"id": "06_valley", "file": RAW_DIR / "s03_raw.mp4",          "start": 0.15, "dur": 7.70, "gain_db": 10.5},
    {"id": "07_forest", "file": RAW_DIR / "b04_shot7_forest.mp4", "start": 0.00, "dur": 7.20, "gain_db": 12.0},
    {"id": "08_print",  "file": RAW_DIR / "s04_raw.mp4",          "start": 0.15, "dur": 7.20, "gain_db": 12.0},
]
TOTAL_DUR = sum(c["dur"] for c in CLIPS)  # 55.95s
CUT_POINTS = []
acc = 0.0
for c in CLIPS[:-1]:
    acc += c["dur"]
    CUT_POINTS.append(acc)  # [6.80, 11.95, 19.15, 26.45, 33.85, 41.55, 48.75]


def run(cmd):
    subprocess.run(cmd, check=True)


def synthesize_5layer_ambience(out_wav: Path, total_sec: float, sr: int = 48000):
    """
    Continuous Room Tone & World Ambience Glue across all 8 shots:
      - 0.00..28.50s: Warm quiet wooden barn room tone (glues Shots 1-4 seamlessly)
      - 28.00..55.95s (J-Cut as Leo pushes barn door open in Shot 5!): Fresh mountain valley & pine wind
      - 53.00..55.95s (J-Cut to S01E02!): Subtle distant rushing emerald river shimmer
      - 50.20..55.95s (Shot 8 Footprint Reveal): Deep subtle low cello mystery pedal under score silence
    """
    n_samples = int(total_sec * sr)
    rng = random.Random(101)
    b0 = b1 = v0 = r0 = 0.0
    sl, sr_arr = [], []

    for i in range(n_samples):
        t = i / sr
        wn = rng.uniform(-1.0, 1.0)
        b0 = 0.992 * b0 + 0.008 * wn
        b1 = 0.985 * b1 + 0.015 * b0
        wind_mod = 0.65 + 0.35 * math.sin(2.0 * math.pi * 0.17 * t)
        v0 = 0.94 * v0 + 0.06 * wn
        valley_air = (v0 - b0) * wind_mod
        r0 = 0.72 * r0 + 0.28 * wn
        river_air = (r0 - v0) * (0.8 + 0.2 * math.sin(2.0 * math.pi * 0.42 * t))

        e_barn = 1.0 if t < 27.5 else (max(0.0, 1.0 - (t - 27.5) / 2.5) if t < 30.0 else 0.0)
        e_valley = 0.0 if t < 27.8 else (min(1.0, (t - 27.8) / 2.2) if t < 30.0 else 1.0)
        e_river = 0.0 if t < 52.8 else min(1.0, (t - 52.8) / 1.8)
        e_drone = 0.0 if t < 50.2 else min(1.0, (t - 50.2) / 1.6)
        drone = (
            0.60 * math.sin(2.0 * math.pi * 65.41 * t)
            + 0.30 * math.sin(2.0 * math.pi * 98.00 * t)
            + 0.10 * math.sin(2.0 * math.pi * 130.81 * t)
        )
        tail_env = 1.0 if t < (total_sec - 0.50) else max(0.0, (total_sec - t) / 0.50)

        vl = tail_env * (e_barn * b1 * 0.20 + e_valley * valley_air * 0.065 + e_river * river_air * 0.042 + e_drone * drone * 0.055)
        vr = tail_env * (e_barn * b1 * 0.19 + e_valley * (valley_air * 0.055 + b1 * 0.04) + e_river * river_air * 0.046 + e_drone * drone * 0.055)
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
            "eq=contrast=1.03:saturation=0.96:brightness=0.01,"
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
    video_only = WORK_DIR / "s01e01_1min_video.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(video_only)])

    # Synchronized click-free native foley join
    foley_concat = WORK_DIR / "foley_master.wav"
    in_args = []
    filters = []
    tags = []
    for i, c in enumerate(CLIPS):
        in_args += ["-i", str(seg_auds[i])]
        parts = []
        if i > 0:
            parts.append("afade=t=in:st=0:d=0.08")
        if i < len(CLIPS) - 1:
            parts.append(f"afade=t=out:st={c['dur']-0.08:.2f}:d=0.08")
        fstr = ",".join(parts) if parts else "anull"
        filters.append(f"[{i}:a]{fstr}[a{i}]")
        tags.append(f"[a{i}]")
    filters.append(f"{''.join(tags)}concat=n={len(CLIPS)}:v=0:a=1[foley]")
    run(["ffmpeg", "-y"] + in_args + ["-filter_complex", ";".join(filters), "-map", "[foley]", "-ar", "48000", "-ac", "2", str(foley_concat)])

    amb_wav = WORK_DIR / "ambience_5layer.wav"
    synthesize_5layer_ambience(amb_wav, TOTAL_DUR)

    # Dynamic Cozy Adventure Score: gentle in Barn (0.11) -> emotional swell as Barn Door opens (28.5-48.5s -> 0.21) -> INTENTIONAL SILENCE at Footprint Halt (48.8-50.2s -> 0.00)!
    bgm_src = WS / "04_SHARED_ASSETS/BGM/calm_ambient.wav"
    score_wav = WORK_DIR / "score_dynamic.wav"
    vol_expr = (
        "if(lt(t,1.2), 0.11*(t/1.2), "
        "if(lt(t,28.5), 0.11, "
        "if(lt(t,31.0), 0.11 + 0.10*((t-28.5)/2.5), "
        "if(lt(t,48.8), 0.21, "
        "if(lt(t,50.2), 0.21*(1-(t-48.8)/1.4), 0.0)))))"
    )
    run([
        "ffmpeg", "-y", "-stream_loop", "-1", "-i", str(bgm_src),
        "-t", f"{TOTAL_DUR:.3f}",
        "-af", f"highpass=f=80,lowpass=f=7500,volume='{vol_expr}':eval=frame",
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

    final_mp4 = EXPORT_DIR / "S01E01_Valley_Barn_Departure_1MIN_FINAL.mp4"
    run([
        "ffmpeg", "-y",
        "-i", str(video_only), "-i", str(master_audio),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-shortest",
        str(final_mp4),
    ])
    shutil.copy2(final_mp4, EP_DIR / "S01E01_Valley_Barn_Departure_1MIN_FINAL.mp4")
    return final_mp4


def build_dual_qa(final_mp4: Path):
    # 1. qa_1min_1fps_motion.png (56 frames: 8 cols x 7 rows)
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

    # 2. qa_1min_cut_boundaries.png (ALL 7 cuts BEFORE | AFTER)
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
    print(f"FINAL 1MIN MP4: {final_mp4} ({final_mp4.stat().st_size/1024/1024:.2f} MB, dur={dur}s)")
    print(f"AUDIO STATS: {stats}")
    print(f"BLACKDETECT (>=0.5s): {black_hits}")
    print(f"QA_1FPS: {qa_1fps}")
    print(f"QA_CUT_BOUNDARIES: {qa_cb}")


if __name__ == "__main__":
    mp4 = build_master()
    build_dual_qa(mp4)
