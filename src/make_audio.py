#!/usr/bin/env python3
"""Render standalone demo MP3s from the same note data as the web studio."""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np

import notes
from make_webbook import merged_attacks

SR = 44100
OUT = Path(__file__).resolve().parent.parent / "output"


def midi_to_freq(m): return 440.0 * 2 ** ((m - 69) / 12)


def render(bpm=90, count_in=False, outfile="summer-demo-90bpm.mp3", target="90-bpm full study loop"):
    spb = 60.0 / bpm
    # total arrangement length: 13 bars, 52 beats
    total_beats = 13 * 4
    lead = 4 * spb if count_in else 0.22
    duration = lead + total_beats * spb + 2.4
    N = int(SR * duration)
    mix = np.zeros((N, 2), dtype=np.float64)

    def add(sig, start_s, pan, amp):
        i0 = int(round(start_s * SR))
        if i0 >= N: return
        i1 = min(N, i0 + len(sig))
        if i1 <= i0: return
        s = sig[: i1 - i0] * amp
        # equal-power-ish panning: pan in [0,1]
        l = np.sqrt(1 - pan)
        r = np.sqrt(pan)
        mix[i0:i1, 0] += s * l
        mix[i0:i1, 1] += s * r

    for bi, b in enumerate(notes.BARS):
        for hand, evs in (("R", merged_attacks(b.rh)), ("L", merged_attacks(b.lh))):
            for e in evs:
                m = e["m"]; beat = bi * 4 + e["b"]; dur_s = e["d"] * spb
                f = midi_to_freq(m)
                # slightly longer tail for the final chord
                tail = 1.05 if bi == 12 else 0.48
                ring = min(4.2, max(dur_s + tail, 0.62))
                n = int(ring * SR)
                t = np.arange(n) / SR
                # soft attack
                attack = 1 - np.exp(-t / 0.007)
                # piano-ish decay; keep a little body until the written release
                body = 0.35 + 0.65 * np.exp(-t * 3.2)
                rel = np.where(t > dur_s, np.exp(-(t - dur_s) / 0.22), 1.0)
                env = attack * body * rel
                # more air / harmonics as pitch rises
                bright = 0.10 if m < 58 else 0.20
                sig = (0.72 * np.sin(2 * np.pi * f * t + 0.06)
                       + 0.22 * np.sin(2 * np.pi * 2 * f * t + 0.31)
                       + bright * np.sin(2 * np.pi * 3 * f * t + 0.63)
                       + 0.035 * np.sin(2 * np.pi * 4 * f * t + 1.04))
                sig *= env
                # soft low-pass keeps the sound felt-like rather than glassy
                # small symmetric smoothing kernel: soften the upper partials
                sig = np.convolve(sig, np.array([0.22, 0.56, 0.22]), mode="same")
                amp = (0.14 if hand == "R" else 0.070)
                # left hand slightly left, melody right
                pan = 0.57 if hand == "R" else 0.43
                start = lead + beat * spb
                add(sig, start, pan, amp)

    # a soft, short room: exponentially decaying noise impulse
    rng = np.random.default_rng(1999)
    ir_len = int(1.35 * SR)
    it = np.arange(ir_len) / SR
    ir = rng.standard_normal((ir_len, 2)) * (np.exp(-it * 4.5))[:, None]
    ir[: int(0.02 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2, axis=0))[None, :] + 1e-9
    def fftconv(x, h):
        n = len(x) + len(h) - 1
        nn = 1 << (n - 1).bit_length()
        y = np.fft.irfft(np.fft.rfft(x, nn) * np.fft.rfft(h, nn), nn)
        return y[:n]
    wet = np.stack([fftconv(mix[:, c], ir[:, c])[:N] for c in range(2)], axis=1)
    mix = mix + wet * 0.15

    # count-in clicks
    if count_in:
        for k in range(4):
            t0 = k * spb
            n = int(0.075 * SR)
            tt = np.arange(n) / SR
            fr = 1320 if k == 0 else 880
            c = np.sin(2 * np.pi * fr * tt) * np.exp(-tt / 0.018)
            add(c, t0, 0.5, 0.15 if k == 0 else 0.09)

    # gentle fade in/out and normalization
    fade = int(0.025 * SR)
    mix[:fade] *= np.linspace(0, 1, fade)[:, None]
    mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    peak = np.max(np.abs(mix))
    mix = mix / peak * 0.72

    wavpath = OUT / (outfile.replace(".mp3", ".wav"))
    via = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(str(wavpath), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(via.tobytes())

    mp3 = OUT / outfile
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wavpath),
                    "-codec:a", "libmp3lame", "-b:a", "192k",
                    "-metadata", "title=Summer - learning arrangement (Joe Hisaishi)",
                    "-metadata", f"comment={target}", str(mp3)], check=True)
    wavpath.unlink(missing_ok=True)
    print("wrote", mp3, "duration", round(duration, 2), "s", "peak", round(float(np.max(np.abs(mix))), 3))


if __name__ == "__main__":
    render(bpm=90, count_in=False, outfile="summer-demo-90bpm.mp3", target="90 BPM full study loop")
    render(bpm=60, count_in=True, outfile="summer-demo-60bpm-count-in.mp3", target="60 BPM slow practice with 4-beat count-in")
