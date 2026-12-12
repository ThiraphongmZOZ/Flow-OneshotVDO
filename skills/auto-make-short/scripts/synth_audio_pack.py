"""
Synthesize 100% royalty-free Studio SFX (16 effects across transitions, drama, mystery, calm, tech & fun)
and 7 Mood-Based BGM loops (tech, exciting, fun, calm, mystery, dramatic, happy) into <workspace>/04_SHARED_ASSETS/.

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


def make_boom_impact() -> np.ndarray:
    """Deep cinematic sub-bass impact hit for dramatic twists, warnings & shocking stats."""
    dur = 0.72
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = 115 * np.exp(-t * 9.0) + 34.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t * 4.2) * (1 - np.exp(-t * 500))
    rng = np.random.default_rng(77)
    n = rng.normal(0, 1, len(t))
    b, a = butter(3, [80 / (SR / 2), 1400 / (SR / 2)], btype="band")
    punch = filtfilt(b, a, n) * np.exp(-t * 22.0) * 0.45
    return sub * 0.85 + punch


def make_mystery_chime() -> np.ndarray:
    """Ethereal glassy minor bell shimmer for mystery, curiosity & mind-blown reveals."""
    dur = 0.85
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    notes = [(0.00, 880.00), (0.07, 1046.50), (0.14, 1318.51), (0.21, 1975.53)]  # Am9 glass bell
    for onset, f in notes:
        lt = np.maximum(0.0, t - onset)
        gate = (t >= onset).astype(np.float64)
        env = gate * np.exp(-lt * 4.8) * (1 - np.exp(-lt * 400))
        sig += env * (0.65 * np.sin(2 * np.pi * f * lt) + 0.25 * np.sin(2 * np.pi * f * 2.003 * lt))
    return sig


def make_chime_calm() -> np.ndarray:
    """Warm soft harp/bell major chord for health, mindfulness & calm informational transitions."""
    dur = 0.78
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    notes = [(0.00, 523.25), (0.06, 659.25), (0.12, 783.99), (0.18, 987.77)]  # Cmaj7 warm harp
    for onset, f in notes:
        lt = np.maximum(0.0, t - onset)
        gate = (t >= onset).astype(np.float64)
        env = gate * np.exp(-lt * 5.2) * (1 - np.exp(-lt * 320))
        sig += env * (0.72 * np.sin(2 * np.pi * f * lt) + 0.18 * np.sin(2 * np.pi * f * 2 * lt))
    b, a = butter(3, 3200 / (SR / 2), btype="low")
    return filtfilt(b, a, sig)


def make_tick_clock() -> np.ndarray:
    """Crisp mechanical double tick-tock for suspense, countdowns & urgency beats."""
    dur = 0.42
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    rng = np.random.default_rng(31)
    n = rng.normal(0, 1, len(t))
    for onset, freq in [(0.01, 2200.0), (0.21, 1750.0)]:
        lt = np.maximum(0.0, t - onset)
        gate = (t >= onset).astype(np.float64)
        sig += gate * (0.7 * np.sin(2 * np.pi * freq * lt) + 0.3 * n) * np.exp(-lt * 130)
    return sig


def make_glitch_zap() -> np.ndarray:
    """Snappy digital glitch-zap for tech, AI tricks & myth-busting pattern interrupts."""
    dur = 0.24
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(55)
    # Stepped FM digital stutter
    step_idx = (t / 0.024).astype(int)
    freqs = np.array([1400, 420, 2100, 680, 3100, 920, 1800, 510, 2600, 740])[step_idx % 10]
    phase = 2 * np.pi * np.cumsum(freqs) / SR
    tone = np.tanh(2.2 * np.sin(phase)) * 0.55
    burst = rng.normal(0, 0.35, len(t))
    b, a = butter(3, [900 / (SR / 2), 6200 / (SR / 2)], btype="band")
    env = np.sin(np.pi * (t / dur)) ** 0.7
    return filtfilt(b, a, tone + burst) * env


def make_exciting_action_bgm(dur: float = 48.0) -> np.ndarray:
    """132 BPM energetic action/news/hook pulse with driving bass, punchy groove & rising arp."""
    n = int(SR * dur)
    bpm = 132.0
    beat = 60.0 / bpm
    step = beat / 2.0  # 8th note
    # Em -> C -> G -> D energetic progression
    chords = [
        [164.81, 196.00, 246.94, 329.63],
        [130.81, 164.81, 196.00, 261.63],
        [196.00, 246.94, 293.66, 392.00],
        [146.83, 185.00, 220.00, 293.66],
    ]
    out = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(132)

    for si in range(int(dur / step)):
        s = int(si * step * SR)
        chord = chords[(si // 8) % len(chords)]
        # Driving 8th-note sub/synth bass
        blen = min(int(0.19 * SR), n - s)
        lt = np.linspace(0, blen / SR, blen, endpoint=False)
        bf = chord[0] / 2.0
        bvel = 0.34 if si % 2 == 0 else 0.22
        out[s : s + blen] += bvel * np.tanh(1.5 * np.sin(2 * np.pi * bf * lt)) * np.exp(-lt * 11.0) * (1 - np.exp(-lt * 500))
        # Energetic ascending arpeggio pluck
        plen = min(int(0.16 * SR), n - s)
        lt2 = np.linspace(0, plen / SR, plen, endpoint=False)
        af = chord[si % 4] * 2.0
        avel = 0.22 if si % 4 in (0, 3) else 0.13
        out[s : s + plen] += avel * (np.sin(2 * np.pi * af * lt2) + 0.3 * np.sin(4 * np.pi * af * lt2)) * np.exp(-lt2 * 18.0) * (1 - np.exp(-lt2 * 600))
        # Crisp energetic offbeat hat
        if si % 2 == 1:
            hlen = min(int(0.05 * SR), n - s)
            lt3 = np.linspace(0, hlen / SR, hlen, endpoint=False)
            out[s : s + hlen] += 0.08 * rng.normal(0, 1, hlen) * np.exp(-lt3 * 85)

    for bi in range(int(dur / beat)):
        s = int(bi * beat * SR)
        klen = min(int(0.14 * SR), n - s)
        lt = np.linspace(0, klen / SR, klen, endpoint=False)
        kfreq = 52 + 105 * np.exp(-lt * 40)
        kphase = 2 * np.pi * np.cumsum(kfreq) / SR
        out[s : s + klen] += 0.34 * np.sin(kphase) * np.exp(-lt * 20) * (1 - np.exp(-lt * 700))
        if bi % 2 == 1:
            clen = min(int(0.085 * SR), n - s)
            lt2 = np.linspace(0, clen / SR, clen, endpoint=False)
            out[s : s + clen] += 0.13 * rng.normal(0, 1, clen) * np.exp(-lt2 * 48)

    b, a = butter(3, 2400 / (SR / 2), btype="low")
    warm = filtfilt(b, a, out)
    fade = int(0.45 * SR)
    warm[:fade] *= np.linspace(0, 1, fade)
    warm[-fade:] *= np.linspace(1, 0, fade)
    return warm


def make_calm_ambient_bgm(dur: float = 48.0) -> np.ndarray:
    """76 BPM warm Rhodes & silky ambient pad for health, psychology, nature & reflective topics."""
    n = int(SR * dur)
    # Cmaj9 -> Am9 -> Fmaj9 -> G6 warm chords
    chords = [
        [261.63, 329.63, 392.00, 493.88, 587.33],
        [220.00, 261.63, 329.63, 392.00, 493.88],
        [174.61, 220.00, 261.63, 329.63, 392.00],
        [196.00, 246.94, 293.66, 329.63, 440.00],
    ]
    out = np.zeros(n, dtype=np.float64)
    chord_len = 6.0
    for ci in range(int(dur / chord_len)):
        s = int(ci * chord_len * SR)
        e = min(n, int((ci + 1) * chord_len * SR))
        lt = np.linspace(0, (e - s) / SR, e - s, endpoint=False)
        env = np.minimum(1.0, lt / 1.1) * np.minimum(1.0, ((e - s) / SR - lt) / 1.1)
        chord = chords[ci % len(chords)]
        seg = np.zeros(e - s)
        for fi, f in enumerate(chord):
            # Subtle warm chorusing detune
            seg += 0.14 * (np.sin(2 * np.pi * f * lt) + 0.5 * np.sin(2 * np.pi * (f * 1.002) * lt))
            # Soft Rhodes bell attack staggered gently per note
            onset = fi * 0.14
            nt = np.maximum(0.0, lt - onset)
            ngate = (lt >= onset).astype(np.float64)
            seg += ngate * 0.10 * np.sin(2 * np.pi * f * nt) * np.exp(-nt * 1.4) * (1 - np.exp(-nt * 200))
        # Warm soft root bass
        seg += 0.24 * np.sin(2 * np.pi * (chord[0] / 2.0) * lt)
        out[s:e] += seg * env

    b, a = butter(3, 1500 / (SR / 2), btype="low")
    silky = filtfilt(b, a, out)
    fade = int(0.8 * SR)
    silky[:fade] *= np.linspace(0, 1, fade)
    silky[-fade:] *= np.linspace(1, 0, fade)
    return silky


def make_mystery_suspense_bgm(dur: float = 48.0) -> np.ndarray:
    """92 BPM investigative mystery drone + muted marimba motif + subtle clock-tick tension."""
    n = int(SR * dur)
    bpm = 92.0
    beat = 60.0 / bpm
    step = beat / 2.0
    # Am -> Fm -> Dm -> E7sus subtle mysterious progression
    roots = [110.00, 87.31, 73.42, 82.41]
    motifs = [
        [220.00, 261.63, 311.13, 329.63],  # A-C-Eb-E mysterious
        [174.61, 207.65, 261.63, 293.66],
        [146.83, 174.61, 220.00, 261.63],
        [164.81, 207.65, 246.94, 293.66],
    ]
    out = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(92)

    # Deep breathing sub drone per 4-beat bar
    bar_len = beat * 8.0
    for bi in range(int(dur / bar_len) + 1):
        s = int(bi * bar_len * SR)
        e = min(n, int((bi + 1) * bar_len * SR))
        if e <= s:
            break
        lt = np.linspace(0, (e - s) / SR, e - s, endpoint=False)
        env = np.minimum(1.0, lt / 0.8) * np.minimum(1.0, ((e - s) / SR - lt) / 0.8)
        r = roots[bi % len(roots)]
        lfo = 0.85 + 0.15 * np.sin(2 * np.pi * 0.35 * lt)
        out[s:e] += (0.34 * np.sin(2 * np.pi * (r / 2.0) * lt) + 0.18 * np.sin(2 * np.pi * r * lt) + 0.10 * np.sin(2 * np.pi * (r * 1.5) * lt)) * env * lfo

    # Muted woody marimba pulse + soft suspense tick
    for si in range(int(dur / step)):
        s = int(si * step * SR)
        bar_i = (si // 16) % len(motifs)
        if si % 2 == 0 or si % 8 == 5:
            mlen = min(int(0.26 * SR), n - s)
            lt = np.linspace(0, mlen / SR, mlen, endpoint=False)
            mf = motifs[bar_i][(si // 2 + si % 3) % 4] * 2.0
            out[s : s + mlen] += 0.18 * np.sin(2 * np.pi * mf * lt) * np.exp(-lt * 13.0) * (1 - np.exp(-lt * 400))
        if si % 4 in (0, 2):
            tlen = min(int(0.03 * SR), n - s)
            lt2 = np.linspace(0, tlen / SR, tlen, endpoint=False)
            out[s : s + tlen] += 0.07 * rng.normal(0, 1, tlen) * np.exp(-lt2 * 120)

    b, a = butter(3, 1700 / (SR / 2), btype="low")
    dark = filtfilt(b, a, out)
    fade = int(0.6 * SR)
    dark[:fade] *= np.linspace(0, 1, fade)
    dark[-fade:] *= np.linspace(1, 0, fade)
    return dark


def make_dramatic_cinematic_bgm(dur: float = 48.0) -> np.ndarray:
    """88 BPM cinematic string swells & deep pulse for warnings, history & serious science."""
    n = int(SR * dur)
    bpm = 88.0
    beat = 60.0 / bpm
    # Dm -> Bb -> F -> C epic cinematic chords
    chords = [
        [146.83, 174.61, 220.00, 293.66],
        [116.54, 174.61, 233.08, 293.66],
        [174.61, 220.00, 261.63, 349.23],
        [130.81, 196.00, 261.63, 329.63],
    ]
    out = np.zeros(n, dtype=np.float64)
    chord_len = beat * 8.0
    for ci in range(int(dur / chord_len) + 1):
        s = int(ci * chord_len * SR)
        e = min(n, int((ci + 1) * chord_len * SR))
        if e <= s:
            break
        lt = np.linspace(0, (e - s) / SR, e - s, endpoint=False)
        env = np.minimum(1.0, lt / 0.9) * np.minimum(1.0, ((e - s) / SR - lt) / 0.9)
        chord = chords[ci % len(chords)]
        seg = np.zeros(e - s)
        for f in chord:
            # Layered warm string harmonics with gentle vibrato
            vib = 1.0 + 0.0025 * np.sin(2 * np.pi * 4.5 * lt)
            seg += 0.14 * (np.sin(2 * np.pi * f * vib * lt) + 0.35 * np.sin(2 * np.pi * f * 2 * lt) + 0.15 * np.sin(2 * np.pi * f * 3 * lt))
        seg += 0.32 * np.sin(2 * np.pi * (chord[0] / 2.0) * lt)
        out[s:e] += seg * env

    # Deep slow cinematic timpani/sub pulse every 2 beats
    for bi in range(0, int(dur / beat), 2):
        s = int(bi * beat * SR)
        klen = min(int(0.32 * SR), n - s)
        lt = np.linspace(0, klen / SR, klen, endpoint=False)
        kf = 48 + 42 * np.exp(-lt * 18)
        kp = 2 * np.pi * np.cumsum(kf) / SR
        out[s : s + klen] += 0.30 * np.sin(kp) * np.exp(-lt * 8.5) * (1 - np.exp(-lt * 400))

    b, a = butter(3, 1800 / (SR / 2), btype="low")
    epic = filtfilt(b, a, out)
    fade = int(0.6 * SR)
    epic[:fade] *= np.linspace(0, 1, fade)
    epic[-fade:] *= np.linspace(1, 0, fade)
    return epic


def make_happy_lifestyle_bgm(dur: float = 48.0) -> np.ndarray:
    """112 BPM bright warm marimba/kalimba feel-good groove for pets, food & daily life hacks."""
    n = int(SR * dur)
    bpm = 112.0
    beat = 60.0 / bpm
    step = beat / 2.0
    # G -> D -> Em -> C cheerful progression
    chords = [
        [196.00, 246.94, 293.66, 392.00],
        [146.83, 220.00, 293.66, 369.99],
        [164.81, 196.00, 246.94, 329.63],
        [130.81, 196.00, 261.63, 329.63],
    ]
    out = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(112)
    pattern = [0, 2, 1, 3, 2, 1, 3, 2]

    for si in range(int(dur / step)):
        s = int(si * step * SR)
        chord = chords[(si // 8) % len(chords)]
        # Cheerful marimba/kalimba melody
        if si % 8 in (0, 2, 3, 5, 6):
            mlen = min(int(0.24 * SR), n - s)
            lt = np.linspace(0, mlen / SR, mlen, endpoint=False)
            nf = chord[pattern[si % 8]] * 2.0
            out[s : s + mlen] += 0.24 * (np.sin(2 * np.pi * nf * lt) + 0.2 * np.sin(4 * np.pi * nf * lt)) * np.exp(-lt * 13.0) * (1 - np.exp(-lt * 550))
        # Warm soft bass on beats 1 & 3
        if si % 4 == 0:
            blen = min(int(0.32 * SR), n - s)
            lt = np.linspace(0, blen / SR, blen, endpoint=False)
            out[s : s + blen] += 0.28 * np.sin(2 * np.pi * (chord[0] / 2.0) * lt) * np.exp(-lt * 7.0) * (1 - np.exp(-lt * 400))
        # Gentle light shaker
        if si % 2 == 1:
            slen = min(int(0.06 * SR), n - s)
            lt = np.linspace(0, slen / SR, slen, endpoint=False)
            out[s : s + slen] += 0.055 * rng.normal(0, 1, slen) * np.exp(-lt * 65)

    b, a = butter(3, 2800 / (SR / 2), btype="low")
    sunny = filtfilt(b, a, out)
    fade = int(0.5 * SR)
    sunny[:fade] *= np.linspace(0, 1, fade)
    sunny[-fade:] *= np.linspace(1, 0, fade)
    return sunny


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

    print("Synthesizing 16 Studio SFX & 7 Mood BGM loops...")
    # Transitions & Core
    save_wav(sfx_dir / "whoosh.wav", make_whoosh(), args.force)
    save_wav(sfx_dir / "swoosh_snap.wav", make_swoosh_snap(), args.force)
    save_wav(sfx_dir / "riser.wav", make_riser(), args.force)
    save_wav(sfx_dir / "click.wav", make_click(), args.force)
    # Emphasis, Twists & Drama
    save_wav(sfx_dir / "vinyl_stop.wav", make_vinyl_stop(), args.force)
    save_wav(sfx_dir / "boom_impact.wav", make_boom_impact(), args.force)
    save_wav(sfx_dir / "glitch_zap.wav", make_glitch_zap(), args.force)
    save_wav(sfx_dir / "tick_clock.wav", make_tick_clock(), args.force)
    # Positives, Facts, Mystery & Calm
    save_wav(sfx_dir / "pop.wav", make_pop(), args.force)
    save_wav(sfx_dir / "pop_double.wav", make_pop_double(), args.force)
    save_wav(sfx_dir / "ding.wav", make_ding(), args.force)
    save_wav(sfx_dir / "sparkle.wav", make_sparkle(), args.force)
    save_wav(sfx_dir / "mystery_chime.wav", make_mystery_chime(), args.force)
    save_wav(sfx_dir / "chime_calm.wav", make_chime_calm(), args.force)
    # Playful / TikTok Shop
    save_wav(sfx_dir / "boing.wav", make_boing(), args.force)
    save_wav(sfx_dir / "cash_register.wav", make_cash_register(), args.force)
    # 7 Mood-Based BGM Loops
    save_wav(bgm_dir / "tech_pulse_default.wav", make_tech_bgm(48.0), args.force)
    save_wav(bgm_dir / "exciting_action.wav", make_exciting_action_bgm(48.0), args.force)
    save_wav(bgm_dir / "tiktok_upbeat_fun.wav", make_tiktok_upbeat_bgm(20.0), args.force)
    save_wav(bgm_dir / "calm_ambient.wav", make_calm_ambient_bgm(48.0), args.force)
    save_wav(bgm_dir / "mystery_suspense.wav", make_mystery_suspense_bgm(48.0), args.force)
    save_wav(bgm_dir / "dramatic_cinematic.wav", make_dramatic_cinematic_bgm(48.0), args.force)
    save_wav(bgm_dir / "happy_lifestyle.wav", make_happy_lifestyle_bgm(48.0), args.force)


if __name__ == "__main__":
    main()
