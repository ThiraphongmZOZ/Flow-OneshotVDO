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


def make_boing() -> np.ndarray:
    """Playful bouncy elastic spring pop for TikTok product hooks & squishy demos."""
    dur = 0.38
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 210 + 360 * (1 - np.exp(-t * 14)) + 75 * np.sin(2 * np.pi * 18 * t) * np.exp(-t * 5)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 6.5) * (1 - np.exp(-t * 240))
    return (0.78 * np.sin(phase) + 0.22 * np.sin(2 * phase)) * env


def make_cash_register() -> np.ndarray:
    """Crisp 'Cha-Ching!' metallic bell for TikTok price & discount reveals."""
    dur = 0.52
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    # Mechanical 'cha' burst (0.00-0.09s)
    rng = np.random.default_rng(19)
    cha_n = rng.normal(0, 1, len(t))
    b, a = butter(3, [2200 / (SR / 2), 8500 / (SR / 2)], btype="band")
    cha = filtfilt(b, a, cha_n) * np.exp(-t * 45) * (1 - np.exp(-t * 700)) * 0.45
    # Bright bell 'ching!' starting at 0.075s
    t2 = np.maximum(0.0, t - 0.075)
    gate = (t >= 0.075).astype(np.float64)
    bell = gate * (
        0.60 * np.sin(2 * np.pi * 2349.32 * t2) * np.exp(-t2 * 7.5)
        + 0.45 * np.sin(2 * np.pi * 3135.96 * t2) * np.exp(-t2 * 9.0)
        + 0.28 * np.sin(2 * np.pi * 4698.64 * t2) * np.exp(-t2 * 13.0)
    ) * (1 - np.exp(-t2 * 900))
    return cha + bell


def make_sparkle() -> np.ndarray:
    """Shimmering ascending magic arpeggio chime for product hero reveals."""
    dur = 0.48
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    notes = [(0.00, 1318.51), (0.055, 1567.98), (0.11, 2093.00), (0.165, 2637.02)]
    for onset, freq in notes:
        lt = np.maximum(0.0, t - onset)
        gate = (t >= onset).astype(np.float64)
        env = gate * np.exp(-lt * 11.0) * (1 - np.exp(-lt * 700))
        sig += env * (0.65 * np.sin(2 * np.pi * freq * lt) + 0.25 * np.sin(2 * np.pi * freq * 2 * lt))
    return sig


def make_pop_double() -> np.ndarray:
    """Lively rapid double bubble-pop for energetic TikTok feature callouts."""
    dur = 0.28
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    for onset, base_f in [(0.00, 320.0), (0.105, 440.0)]:
        lt = np.maximum(0.0, t - onset)
        gate = (t >= onset).astype(np.float64)
        freq = base_f + 480 * np.exp(-lt * 36)
        phase = 2 * np.pi * np.cumsum(freq * gate) / SR
        env = gate * np.exp(-lt * 34) * (1 - np.exp(-lt * 500))
        sig += np.sin(phase) * env
    return sig


def make_swoosh_snap() -> np.ndarray:
    """Fast whip-pan swoosh + crisp finger-snap transient for <=15s fast cuts."""
    dur = 0.24
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(99)
    n = rng.normal(0, 1, len(t))
    b, a = butter(3, [600 / (SR / 2), 5200 / (SR / 2)], btype="band")
    sw = filtfilt(b, a, n) * (np.sin(np.pi * (t / dur)) ** 1.4) * 0.65
    # Crisp snap at 0.14s
    lt = np.maximum(0.0, t - 0.14)
    gate = (t >= 0.14).astype(np.float64)
    snap = gate * (np.sin(2 * np.pi * 2400 * lt) * 0.6 + n * 0.4) * np.exp(-lt * 95)
    return sw + snap


def make_tiktok_upbeat_bgm(dur: float = 20.0) -> np.ndarray:
    """Bright bouncy 124 BPM funky pop groove built specifically for <=15s TikTok Basket clips."""
    n = int(SR * dur)
    bpm = 124.0
    beat = 60.0 / bpm  # ~0.4839s
    step = beat / 2.0  # 8th note
    chords = [
        [261.63, 329.63, 392.00, 493.88],  # Cmaj7
        [293.66, 349.23, 440.00, 523.25],  # Dm7
        [329.63, 392.00, 493.88, 587.33],  # Em7
        [349.23, 440.00, 523.25, 659.25],  # Fmaj7
    ]
    out = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(124)

    # Bouncy funky bass + bright major pluck
    for si in range(int(dur / step)):
        s = int(si * step * SR)
        chord = chords[(si // 4) % len(chords)]
        # Funky syncopated pluck
        if si % 2 == 0 or si % 8 in (3, 7):
            plen = min(int(0.18 * SR), n - s)
            lt = np.linspace(0, plen / SR, plen, endpoint=False)
            note = chord[(si * 3) % len(chord)] * 2.0
            env = np.exp(-lt * 18.0) * (1 - np.exp(-lt * 600))
            out[s : s + plen] += 0.24 * (np.sin(2 * np.pi * note * lt) + 0.35 * np.sin(4 * np.pi * note * lt)) * env
        # Punchy warm bass on beats 1, 2.5, 4
        if si % 4 in (0, 2, 3):
            blen = min(int(0.20 * SR), n - s)
            lt = np.linspace(0, blen / SR, blen, endpoint=False)
            bfreq = chord[0] / 2.0
            benv = np.exp(-lt * 12.0) * (1 - np.exp(-lt * 500))
            out[s : s + blen] += 0.32 * np.sin(2 * np.pi * bfreq * lt) * benv
        # Crisp offbeat hi-hat shimmer
        if si % 2 == 1:
            hlen = min(int(0.055 * SR), n - s)
            lt = np.linspace(0, hlen / SR, hlen, endpoint=False)
            h_noise = rng.normal(0, 1, hlen)
            out[s : s + hlen] += 0.08 * h_noise * np.exp(-lt * 75)

    # Four-on-the-floor light pop kick + clap on 2 & 4
    for bi in range(int(dur / beat)):
        s = int(bi * beat * SR)
        klen = min(int(0.13 * SR), n - s)
        lt = np.linspace(0, klen / SR, klen, endpoint=False)
        kfreq = 55 + 95 * np.exp(-lt * 42)
        kphase = 2 * np.pi * np.cumsum(kfreq) / SR
        out[s : s + klen] += 0.30 * np.sin(kphase) * np.exp(-lt * 24) * (1 - np.exp(-lt * 700))
        if bi % 2 == 1:
            clen = min(int(0.09 * SR), n - s)
            lt2 = np.linspace(0, clen / SR, clen, endpoint=False)
            clap_n = rng.normal(0, 1, clen)
            out[s : s + clen] += 0.14 * clap_n * np.exp(-lt2 * 45)

    b, a = butter(3, 3600 / (SR / 2), btype="low")
    bright = filtfilt(b, a, out)
    fade = int(0.35 * SR)
    bright[:fade] *= np.linspace(0, 1, fade)
    bright[-fade:] *= np.linspace(1, 0, fade)
    return bright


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
    save_wav(sfx_dir / "boing.wav", make_boing(), args.force)
    save_wav(sfx_dir / "cash_register.wav", make_cash_register(), args.force)
    save_wav(sfx_dir / "sparkle.wav", make_sparkle(), args.force)
    save_wav(sfx_dir / "pop_double.wav", make_pop_double(), args.force)
    save_wav(sfx_dir / "swoosh_snap.wav", make_swoosh_snap(), args.force)
    save_wav(bgm_dir / "tech_pulse_default.wav", make_tech_bgm(48.0), args.force)
    save_wav(bgm_dir / "tiktok_upbeat_fun.wav", make_tiktok_upbeat_bgm(20.0), args.force)


if __name__ == "__main__":
    main()
