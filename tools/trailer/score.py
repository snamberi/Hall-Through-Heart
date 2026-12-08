"""The trailer's score, synthesised to the cut list in timeline.py, with the
game's own sounds and each shot's in-game audio mixed in.

    python3 tools/trailer/score.py <shots_dir> <out.wav>

D minor, 100 BPM: heartbeat -> drone -> plucked ostinato -> strings ->
war drums -> silence -> braam -> montage hits -> final hit -> a D major
title chord with the heart's motif.
"""
import os
import sys
import wave

import numpy as np
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T  # noqa: E402

SR = 48000
N = int(T.LENGTH * SR) + SR
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIO = os.path.join(ROOT, "assets", "audio")
rng = np.random.default_rng(7)

# Two buses: dry and "hall" (sent through the reverb).
dry = np.zeros((N, 2))
hall = np.zeros((N, 2))


def note(name):
    names = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6,
             "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
    pitch, octave = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((names[pitch] + 12 * (octave + 1) - 69) / 12)


def tvec(seconds):
    return np.arange(int(seconds * SR)) / SR


def place(sig, at, gain=1.0, pan=0.0, send=0.0, bus=None):
    """Adds a mono or stereo signal at `at` seconds."""
    if sig.ndim == 1:
        left = np.cos((pan + 1) * np.pi / 4)
        right = np.sin((pan + 1) * np.pi / 4)
        sig = np.stack([sig * left, sig * right], axis=1) * np.sqrt(2)
    start = int(at * SR)
    if start >= N:
        return
    end = min(N, start + len(sig))
    piece = sig[: end - start] * gain
    (bus if bus is not None else dry)[start:end] += piece
    if send:
        hall[start:end] += piece * send


def lowpass(x, cutoff, order=2):
    sos = signal.butter(order, min(cutoff, SR * 0.45), "low", fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0)


def highpass(x, cutoff, order=2):
    sos = signal.butter(order, cutoff, "high", fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0)


def bandpass(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], "band", fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0)


def saw(freq, t, phase=0.0):
    p = (freq * t + phase) % 1.0
    return 2.0 * p - 1.0


def adsr(n, a, d, s, r, total):
    """An envelope n samples long; a/d/r in seconds, s the sustain level."""
    env = np.full(n, s, dtype=float)
    ai, di, ri = int(a * SR), int(d * SR), int(r * SR)
    ai = max(ai, 1)
    env[:ai] = np.linspace(0, 1, ai)
    if di > 0:
        env[ai:ai + di] = np.linspace(1, s, len(env[ai:ai + di]))
    hold = int(total * SR)
    if hold < n:
        tail = env[hold] if hold < n else s
        rel = np.linspace(tail, 0, max(ri, 1))
        env[hold:hold + len(rel)] = rel[: len(env[hold:hold + len(rel)])]
        env[hold + len(rel):] = 0
    return env


def load_wav(path):
    with wave.open(path) as w:
        rate, chans, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if width == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768.0
    elif width == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(float) / 2147483648.0
    else:
        data = (np.frombuffer(raw, dtype=np.uint8).astype(float) - 128) / 128.0
    data = data.reshape(-1, chans)
    if chans == 1:
        data = np.repeat(data, 2, axis=1)
    if rate != SR:
        from math import gcd
        g = gcd(rate, SR)
        data = signal.resample_poly(data, SR // g, rate // g, axis=0)
    return data


def sfx(name):
    return load_wav(os.path.join(AUDIO, name + ".wav"))


# --- instruments ---------------------------------------------------------------

def thump(freq_hi=90.0, freq_lo=38.0, length=0.35, drop=18.0):
    t = tvec(length)
    freq = freq_lo + (freq_hi - freq_lo) * np.exp(-t * drop)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    body = np.sin(phase) * np.exp(-t * 9.0)
    click = lowpass(rng.standard_normal(len(t)) * np.exp(-t * 120.0), 900) * 0.4
    return body + click


def heartbeat(at, gain=1.0, send=0.3):
    place(thump(), at, gain, send=send)
    place(thump(80, 36, 0.4) * 0.75, at + 0.27, gain, send=send)


def pluck(freq, length=0.9, bright=0.5):
    """Karplus-Strong string."""
    n = int(length * SR)
    period = int(SR / freq)
    buf = rng.uniform(-1, 1, period)
    buf = lowpass(buf, 1500 + 5000 * bright)
    out = np.zeros(n)
    decay = 0.996
    for i in range(0, n, period):
        k = min(period, n - i)
        out[i:i + k] = buf[:k]
        buf = decay * 0.5 * (buf + np.roll(buf, 1))
    return out * np.exp(-np.arange(n) / SR * 2.5)


def supersaw(freq, length, voices=7, detune=0.012, cutoff=1800.0):
    t = tvec(length)
    out = np.zeros((len(t), 2))
    for v in range(voices):
        d = (v - (voices - 1) / 2) / ((voices - 1) / 2) * detune
        wave_ = saw(freq * (1 + d), t, rng.random())
        pan = (v / (voices - 1)) * 2 - 1
        out[:, 0] += wave_ * np.cos((pan + 1) * np.pi / 4)
        out[:, 1] += wave_ * np.sin((pan + 1) * np.pi / 4)
    return lowpass(out / voices, cutoff)


def taiko(gain=1.0, pitch=1.0):
    t = tvec(1.2)
    freq = 48 * pitch + 70 * pitch * np.exp(-t * 25)
    body = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 5.5)
    skin = bandpass(rng.standard_normal(len(t)), 120, 1400) * np.exp(-t * 30) * 0.8
    return np.tanh((body + skin) * 1.6) * gain


def snare(gain=1.0):
    t = tvec(0.5)
    noise = bandpass(rng.standard_normal(len(t)), 900, 7000) * np.exp(-t * 16)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.5
    return (noise + tone) * gain


def braam(root="D1", length=2.8, peak=2400.0):
    t = tvec(length)
    tones = [note(root), note(root) * 2, note(root) * 3, note(root) * 4, note(root) * 4.8]
    out = np.zeros((len(t), 2))
    for f in tones:
        out += supersaw(f, length, voices=5, detune=0.008, cutoff=20000)
    # The filter blares open then closes, in blocks.
    block = 1024
    res = np.zeros_like(out)
    zi = None
    for i in range(0, len(t), block):
        tt = i / SR
        cut = 120 + peak * (1 - np.exp(-tt * 12)) * np.exp(-tt * 1.2)
        sos = signal.butter(2, max(cut, 60), "low", fs=SR, output="sos")
        if zi is None:
            zi = np.zeros((sos.shape[0], 2, 2))
        res[i:i + block], zi = signal.sosfilt(sos, out[i:i + block], axis=0, zi=zi)
    env = np.minimum(t / 0.02, 1) * np.exp(-t * 0.9)
    res = np.tanh(res * env[:, None] * 3.0)
    sub = np.sin(2 * np.pi * note(root) * t) * np.exp(-t * 1.2)
    return res * 0.6 + np.stack([sub, sub], 1) * 0.5


def bell(freq, length=3.5):
    t = tvec(length)
    partials = [(1, 1.0, 1.6), (2, 0.45, 2.4), (3, 0.2, 3.5), (4.2, 0.12, 5), (5.4, 0.06, 7)]
    out = sum(a * np.sin(2 * np.pi * freq * m * t) * np.exp(-t * d) for m, a, d in partials)
    return out * np.minimum(t / 0.004, 1)


def choir(freqs, length, gain=1.0):
    """A soft 'ah': saws through two vowel formants."""
    out = np.zeros((int(length * SR), 2))
    for f in freqs:
        out += supersaw(f, length, voices=5, detune=0.006, cutoff=8000)
    voiced = bandpass(out, 600, 900) * 1.2 + bandpass(out, 1000, 1300) * 0.7 + lowpass(out, 400) * 0.6
    n = len(voiced)
    env = adsr(n, 0.08, 0.2, 0.8, 0.25, length - 0.25)
    return voiced * env[:, None] * gain


def noise_riser(length, lo=300, hi=9000):
    t = tvec(length)
    n = rng.standard_normal((len(t), 2))
    block = 2048
    out = np.zeros_like(n)
    zi = None
    for i in range(0, len(t), block):
        k = i / len(t)
        centre = lo * (hi / lo) ** k
        sos = signal.butter(2, [centre * 0.7, min(centre * 1.4, SR * 0.45)], "band", fs=SR, output="sos")
        if zi is None:
            zi = np.zeros((sos.shape[0], 2, 2))
        out[i:i + block], zi = signal.sosfilt(sos, n[i:i + block], axis=0, zi=zi)
    return out * (t / length)[:, None] ** 2


CHORDS = {
    "Dm": ["D3", "A3", "F4", "D4"], "Bb": ["Bb2", "F3", "D4", "Bb3"], "F": ["F2", "C3", "A3", "F3"],
    "C": ["C3", "G3", "E4", "C4"], "Gm": ["G2", "D3", "Bb3", "G3"], "A": ["A2", "E3", "C#4", "A3"],
    "D": ["D3", "A3", "F#4", "D4"],
}
PROGRESSION = ["Dm", "Bb", "F", "C", "Dm", "Bb", "Gm"]


def compose():
    beat, bar = T.BEAT, T.BAR
    # Opening heartbeats in the dark.
    for i, at in enumerate(T.HEARTBEATS_OPEN):
        heartbeat(at, 0.55 + 0.15 * i, send=0.5)
    # Drone: D, swelling under the vista and the first acts.
    length = 24.0 - 0.8
    t = tvec(length)
    drone = supersaw(note("D1"), length, 5, 0.006, 260) + supersaw(note("D2"), length, 5, 0.006, 420) * 0.6 \
        + supersaw(note("A2"), length, 5, 0.006, 500) * 0.3
    env = np.clip(t / 3.5, 0, 1) * (0.55 + 0.45 * np.clip((t - 6.4) / 10.0, 0, 1))
    env *= np.clip((length - t) / 0.4, 0, 1)
    place(drone * env[:, None], 0.8, 0.55, send=0.3)

    # Plucked ostinato, 8ths, 7.2 -> 24.0.
    pattern = [0, 1, 2, 1, 3, 1, 2, 1]
    for b, chord in enumerate(PROGRESSION):
        tones = [note(x) * 2 for x in CHORDS[chord]]
        if b == 6:
            tones_late = [note(x) * 2 for x in CHORDS["A"]]
        for i in range(8):
            at = T.GRID + b * bar + i * beat / 2
            use = tones_late if b == 6 and i >= 4 else tones
            accent = 1.0 if i % 2 == 0 else 0.7
            grow = 0.6 + 0.4 * min(b / 4, 1)
            place(pluck(use[pattern[i]], 0.8, 0.35 + 0.1 * b), at, 0.33 * accent * grow,
                  pan=-0.35 if i % 2 else 0.35, send=0.35)
        # Heartbeat kick on the downbeats until the drums take over.
        if b < 4:
            heartbeat(T.GRID + b * bar, 0.5, send=0.2)
            heartbeat(T.GRID + b * bar + 2 * beat, 0.35, send=0.2)

    # Strings, from "Put down roots" (12.0) to the drop (24.0).
    for b in range(2, 7):
        chord = CHORDS[PROGRESSION[b]]
        start = T.GRID + b * bar
        for k, half in enumerate([0, 1] if b == 6 else [0]):
            name = "A" if b == 6 and k == 1 else PROGRESSION[b]
            seg = bar if b != 6 else bar / 2
            seg_start = start + k * bar / 2
            freqs = [note(x) for x in CHORDS[name]] + [note(CHORDS[name][2]) * 2]
            length = seg + 0.35
            pad = sum(supersaw(f, length, 7, 0.01, 1500 + 300 * b) for f in freqs)
            n = len(pad)
            env = adsr(n, 0.5 if b == 2 else 0.12, 0.3, 0.85, 0.35, seg)
            place(pad * env[:, None], seg_start, 0.07 + 0.02 * (b - 2), send=0.55)

    # Bass pulse with the drums.
    for b in range(4, 7):
        root = {"Dm": "D2", "Bb": "Bb1", "Gm": "G1"}[PROGRESSION[b]]
        for i in range(8):
            at = T.GRID + b * bar + i * beat / 2
            f = note(root) if not (b == 6 and i >= 4) else note("A1")
            tt = tvec(beat / 2)
            s = lowpass(saw(f, tt) + saw(f * 1.005, tt), 380) * np.exp(-tt * 5)
            place(s, at, 0.32)

    # Drums: 16.8 -> 24.0.
    for b in range(4, 7):
        start = T.GRID + b * bar
        for hit in [0, 1.5, 2, 3, 3.5]:
            place(taiko(1.0 if hit in (0, 2) else 0.7), start + hit * beat, 0.55, pan=rng.uniform(-0.2, 0.2), send=0.4)
        if b >= 5:
            for hit in [1, 3]:
                place(snare(0.6), start + hit * beat, 0.35, send=0.3)
    # Fill into the drop.
    for i in range(8):
        place(taiko(0.6 + 0.05 * i, 1.2 + 0.05 * i), 22.8 + 0.6 + i * beat / 8 * 1.0 + 0.0, 0.45, pan=(i % 2) * 0.4 - 0.2, send=0.3)

    # Blood moon: everything drops to one held, rising note.
    length = 27.6 - 24.0
    t = tvec(length)
    freq = note("A4") * (1 + 0.06 * (t / length) ** 2)
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)
    held = (sum(np.sin(2 * np.pi * np.cumsum(freq * (1 + d)) / SR) for d in (-0.004, 0, 0.004)) / 3) * trem
    held *= (0.25 + 0.75 * (t / length)) * np.clip((length - t) / 0.03, 0, 1)
    place(held, 24.0, 0.12, send=0.5)
    place(noise_riser(length) * np.clip((length - t) / 0.02, 0, 1)[:, None], 24.0, 0.45)
    sub = np.sin(2 * np.pi * note("D1") * t) * np.clip(t / 0.5, 0, 1) * np.clip((length - t) / 0.03, 0, 1)
    place(sub, 24.0, 0.18)
    heartbeat(24.0, 0.7, send=0.4)
    heartbeat(25.8, 0.75, send=0.4)

    # Silence, then the heart, close.
    heartbeat(T.BIG_HEARTBEAT, 1.25, send=0.7)
    heartbeat(T.BIG_HEARTBEAT + 1.2, 0.9, send=0.7)

    # BRAAM.
    place(braam("D1", 3.0), T.BRAAM, 0.75, send=0.45)
    place(taiko(1.3, 0.8), T.BRAAM, 0.8, send=0.6)

    # Ego: a tom roll building into the montage.
    for i in range(10):
        at = T.EGO + 0.3 + i * 0.12
        place(taiko(0.4 + 0.07 * i, 1.4), at, 0.5, pan=(i % 2) * 0.5 - 0.25, send=0.3)
    place(noise_riser(1.5, 500, 8000), T.EGO, 0.25)

    # Montage: a hit and a chord per cut.
    for at, name in zip(T.MONTAGE_HITS, ["Dm", "Bb", "Gm", "A"]):
        place(taiko(1.2), at, 0.7, send=0.5)
        root = CHORDS[name][0]
        place(braam(root[:-1] + "1", 0.6, 1800), at, 0.45, send=0.3)
        place(choir([note(x) for x in CHORDS[name][1:]], 0.62), at, 0.5, send=0.6)
        place(snare(0.8), at + T.BEAT / 2, 0.3, send=0.3)

    # The clash: 16ths into the final hit.
    for i in range(10):
        at = 36.6 + i * T.BEAT / 4
        place(taiko(0.6 + 0.04 * i, 1.0 + (i % 2) * 0.3), at, 0.5, send=0.3)
    place(noise_riser(1.5, 400, 12000), 36.6, 0.35)
    place(choir([note(x) for x in ["D3", "A3", "D4", "F4"]], 1.5), 36.6, 0.45, send=0.6)

    # Final hit with a long tail.
    t = tvec(4.0)
    drop = np.sin(2 * np.pi * np.cumsum(25 + 45 * np.exp(-t * 3)) / SR) * np.exp(-t * 1.1)
    place(drop, T.FINAL_HIT, 0.9)
    place(taiko(1.5, 0.7), T.FINAL_HIT, 0.9, send=0.9)
    place(braam("D1", 3.5, 3000), T.FINAL_HIT, 0.7, send=0.7)
    crash = highpass(rng.standard_normal((len(t), 2)), 3000) * np.exp(-t * 2.2)[:, None]
    place(crash, T.FINAL_HIT, 0.2, send=0.8)

    # Title: D major, warm, with the heart's motif on a bell.
    length = T.LENGTH - 38.9
    chord = [note(x) for x in ["D2", "A2", "D3", "F#3", "A3", "D4"]]
    pad = sum(supersaw(f, length, 7, 0.009, 1100) for f in chord)
    n = len(pad)
    t = tvec(length)
    env = np.clip(t / 2.2, 0, 1) * np.clip((length - t) / 1.6, 0, 1)
    place(pad * env[:, None], 38.9, 0.06, send=0.7)
    for at in T.TITLE_BEATS:
        heartbeat(at, 0.7, send=0.6)
    motif = [(40.40, "D5"), (40.70, "A4"), (41.00, "F#5"), (41.60, "E5"), (42.20, "A4"), (42.80, "D5")]
    for at, name in motif:
        place(bell(note(name)), at, 0.14, pan=rng.uniform(-0.3, 0.3), send=0.8)


def game_sounds(shots_dir):
    """The game's own sound effects, and each shot's in-game audio."""
    wind = sfx("amb_wind")
    w = np.concatenate([wind, wind])[: int(5.0 * SR)]
    t = tvec(len(w) / SR)
    place(w * (np.clip(t / 1.2, 0, 1) * np.clip((5.0 - t) / 1.5, 0, 1))[:, None], 3.4, 0.7)
    place(sfx("crow"), 5.3, 0.35, pan=-0.5, send=0.5)
    place(sfx("crow"), 5.9, 0.22, pan=-0.6, send=0.5)
    place(sfx("thunder"), T.THUNDER - 0.05, 1.0, send=0.5)
    t = tvec(3.0)
    rumble = lowpass(rng.standard_normal((len(t), 2)), 160) * np.exp(-t * 1.2)[:, None]
    crack = highpass(rng.standard_normal((int(0.25 * SR), 2)), 1200) * np.exp(-np.arange(int(0.25 * SR)) / SR * 18)[:, None]
    place(rumble, T.THUNDER, 1.4)
    place(crack, T.THUNDER, 0.6, send=0.6)
    place(sfx("transform"), T.EGO + 0.1, 0.9, send=0.5)
    place(sfx("rumble"), T.BRAAM, 0.8)
    place(sfx("level_up"), 41.0, 0.18, send=0.8)
    # In-game audio under the footage (footsteps, swings, hits, howls).
    for start, end, source, source_in, opts in T.SHOTS:
        path = os.path.join(shots_dir, source, "f.wav")
        if source in ("black", "vista", "title") or not os.path.exists(path):
            continue
        audio = load_wav(path)
        cue = source_in
        if "montage" in opts:
            cue = MONTAGE_IN.get(opts["montage"], 0.0)
        a = int(cue * SR)
        piece = audio[a:a + int((end - start) * SR)]
        if len(piece) == 0:
            continue
        fade = np.ones(len(piece))
        k = min(int(0.03 * SR), len(piece) // 2)
        fade[:k] = np.linspace(0, 1, k)
        fade[-k:] = np.linspace(1, 0, k)
        gain = 0.55 if source in ("wolves", "goblins", "keeper", "montage") else 0.4
        place(piece * fade[:, None], start, gain, send=0.15)


MONTAGE_IN = {}


def reverb(x, seconds=2.6):
    t = tvec(seconds)
    ir = rng.standard_normal((len(t), 2)) * np.exp(-t * 6.9 / seconds)[:, None]
    ir = lowpass(ir, 5500)
    ir[:int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))[:, None]
    out = np.stack([signal.fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in range(2)], axis=1)
    return out / np.sqrt(np.sum(ir ** 2, axis=0)) * 0.12


def compress(x, threshold_db=-22.0, ratio=2.0, window=0.08):
    """A slow RMS compressor: quiet passages come up against the loud."""
    level = np.sqrt(lowpass(np.mean(x ** 2, axis=1), 1 / window, 1) .clip(1e-12))
    level_db = 20 * np.log10(level / (np.max(level) + 1e-12))
    over = np.maximum(level_db - threshold_db, 0)
    gain_db = -over * (1 - 1 / ratio)
    gain = 10 ** (lowpass(gain_db, 6, 1) / 20)
    return x * gain[:, None]


def write(path, x):
    x = np.clip(x, -1, 1)
    data = (x * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def main():
    shots_dir, out = sys.argv[1], sys.argv[2]
    montage_cues = os.path.join(shots_dir, "montage", "cues.txt")
    if os.path.exists(montage_cues):
        for i, line in enumerate(open(montage_cues).read().split()):
            MONTAGE_IN[i] = float(line)
    compose()
    game_sounds(shots_dir)
    mix = dry + reverb(hall)
    # The silence before "The heart notices you" is true silence.
    a, b = int(27.6 * SR), int(28.15 * SR)
    mix[a:b] *= np.linspace(1, 0, b - a)[:, None] ** 4
    mix = highpass(mix, 28)
    mix = mix[: int(T.LENGTH * SR)]
    end_fade = int(0.6 * SR)
    mix[-end_fade:] *= np.linspace(1, 0, end_fade)[:, None]
    mix = compress(mix)
    # Glue: a soft limiter, then -1 dBFS.
    peak = np.max(np.abs(mix))
    mix = np.tanh(mix / peak * 1.4) / np.tanh(1.4)
    mix *= 10 ** (-1 / 20) / np.max(np.abs(mix))
    write(out, mix)
    print("wrote", out, mix.shape[0] / SR, "s")


if __name__ == "__main__":
    main()
