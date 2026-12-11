"""
Synthesize 100% royalty-free starter SFX (whoosh, pop, ding, riser, vinyl_stop, click)
and a warm low-passed Tech Ambient BGM loop into <workspace>/04_SHARED_ASSETS/.

Usage:
    python synth_audio_pack.py --workspace .
"""
import argparse
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, filtfilt

from _common import resolve_workspace

SR = 44100


def save_wav(path: Path, data: np.ndarray, force: bool = False):
    if path.exists() and not force:
        print(f"  [SKIP] Exists: {path.name}")
        return
    peak = np.max(np.abs(data)) + 1e-9
    norm = (data / peak) * 0.88
    pcm = np.int16(np.clip(norm, -1.0, 1.0) * 32767)
    path.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(str(path), SR, pcm)
    print(f"  [OK] Synthesized: {path.name} ({len(data)/SR:.2f}s)")


def make_whoosh() -> np.ndarray:
    dur = 0.34
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    noise = np.random.default_rng(42).normal(0, 1, len(t))
    b1, a1 = butter(3, [250 / (SR / 2), 2600 / (SR / 2)], btype="band")
    band = filtfilt(b1, a1, noise)
    env = np.sin(np.pi * (t / dur)) ** 1.6
    sub = np.sin(2 * np.pi * (95 + 140 * np.sin(np.pi * t / dur)) * t) * 0.35
    return (band * 0.75 + sub) * env


def make_pop() -> np.ndarray:
    dur = 0.14
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 280 + 520 * np.exp(-t * 32)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 34) * (1 - np.exp(-t * 450))
    return np.sin(phase) * env


def make_ding() -> np.ndarray:
    dur = 0.65
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = (
        0.65 * np.sin(2 * np.pi * 1046.5 * t) * np.exp(-t * 5.5)
        + 0.25 * np.sin(2 * np.pi * 2093.0 * t) * np.exp(-t * 8.0)
        + 0.15 * np.sin(2 * np.pi * 1567.98 * t) * np.exp(-t * 6.5)
    )
    return sig * (1 - np.exp(-t * 600))


def make_riser() -> np.ndarray:
    dur = 0.55
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 180 * (4.5 ** (t / dur))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    noise = np.random.default_rng(7).normal(0, 0.25, len(t))
    b, a = butter(3, [500 / (SR / 2), 4500 / (SR / 2)], btype="band")
    air = filtfilt(b, a, noise)
    env = (t / dur) ** 1.8 * (1 - np.exp(-(dur - t) * 80))
    return (0.65 * np.sin(phase) + 0.35 * air) * env


def make_vinyl_stop() -> np.ndarray:
    dur = 0.28
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 640 * np.exp(-t * 9.5) + 45
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = (1 - t / dur) ** 0.7 * (1 - np.exp(-t * 400))
    return (0.7 * np.sin(phase) + 0.3 * np.sin(2 * phase)) * env


def make_click() -> np.ndarray:
    dur = 0.06
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 110) + 0.5 * np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 160)


def make_tech_bgm(dur: float = 48.0) -> np.ndarray:
    n = int(SR * dur)
    chords = [
        [220.00, 261.63, 329.63, 493.88],
        [174.61, 220.00, 261.63, 329.63],
        [261.63, 329.63, 392.00, 587.33],
        [196.00, 246.94, 293.66, 329.63],
    ]
    pad = np.zeros(n, dtype=np.float64)
    bass = np.zeros(n, dtype=np.float64)
    pluck = np.zeros(n, dtype=np.float64)
    kick = np.zeros(n, dtype=np.float64)

    chord_len = 4.0
    for ci in range(int(dur / chord_len)):
        s = int(ci * chord_len * SR)
        e = min(n, int((ci + 1) * chord_len * SR))
        lt = np.linspace(0, (e - s) / SR, e - s, endpoint=False)
        env = np.minimum(1.0, lt / 0.35) * np.minimum(1.0, ((e - s) / SR - lt) / 0.35)
        freqs = chords[ci % len(chords)]
        seg = np.zeros(e - s)
        for f in freqs:
            seg += 0.22 * np.sin(2 * np.pi * f * lt)
        pad[s:e] += seg * env * 0.45
        bass[s:e] += 0.35 * np.sin(2 * np.pi * (freqs[0] / 2.0) * lt) * env

    step_len = 0.25
    for si in range(int(dur / step_len)):
        s = int(si * step_len * SR)
        plen = min(int(0.22 * SR), n - s)
        if plen <= 0:
            continue
        lt = np.linspace(0, plen / SR, plen, endpoint=False)
        chord_idx = int((si * step_len) // chord_len) % len(chords)
        note_freq = chords[chord_idx][si % 4] * 2.0
        vel = 0.24 if si % 4 == 0 else (0.14 if si % 2 == 0 else 0.08)
        env = np.exp(-lt * 16.0) * (1 - np.exp(-lt * 500.0))
        pluck[s : s + plen] += vel * np.sin(2 * np.pi * note_freq * lt) * env

    beat_len = 0.5
    for bi in range(int(dur / beat_len)):
        s = int(bi * beat_len * SR)
        klen = min(int(0.14 * SR), n - s)
        if klen <= 0:
            continue
        lt = np.linspace(0, klen / SR, klen, endpoint=False)
        kfreq = 52 + 85 * np.exp(-lt * 38)
        kphase = 2 * np.pi * np.cumsum(kfreq) / SR
        kenv = np.exp(-lt * 22) * (1 - np.exp(-lt * 600))
        kick[s : s + klen] += 0.28 * np.sin(kphase) * kenv

    b, a = butter(3, 1800 / (SR / 2), btype="low")
    warm = filtfilt(b, a, pad + bass + pluck + kick)
    fade = int(0.5 * SR)
    warm[:fade] *= np.linspace(0, 1, fade)
    warm[-fade:] *= np.linspace(1, 0, fade)
    return warm


def main():
    parser = argparse.ArgumentParser(description="Generate royalty-free starter SFX and Tech Ambient BGM")
    parser.add_argument("--workspace", type=Path, default=None, help="Workspace directory")
    parser.add_argument("--force", action="store_true", help="Overwrite existing audio files")
    args = parser.parse_args()

    ws = resolve_workspace(args.workspace)
    sfx_dir = ws / "04_SHARED_ASSETS" / "SFX"
    bgm_dir = ws / "04_SHARED_ASSETS" / "BGM"

    print("Synthesizing starter SFX & BGM pack...")
    save_wav(sfx_dir / "whoosh.wav", make_whoosh(), args.force)
    save_wav(sfx_dir / "pop.wav", make_pop(), args.force)
    save_wav(sfx_dir / "ding.wav", make_ding(), args.force)
    save_wav(sfx_dir / "riser.wav", make_riser(), args.force)
    save_wav(sfx_dir / "vinyl_stop.wav", make_vinyl_stop(), args.force)
    save_wav(sfx_dir / "click.wav", make_click(), args.force)
    save_wav(bgm_dir / "tech_pulse_default.wav", make_tech_bgm(48.0), args.force)


if __name__ == "__main__":
    main()
