#!/usr/bin/env python3
"""Agent 4b: original cartoon background music, synthesised locally (no samples, no licences, no Content ID claims),
then mixed under the rendered video with gentle ducking so the voice stays clear.

Styles (picked from the seed so each video sounds different):
  bouncy  - oom-pah bass, marimba tune, pizzicato offbeats, claps        (happy, silly)
  march   - tuba-like bass, glockenspiel tune, snare rolls                (proud, determined)
  sneaky  - tiptoe pizzicato bass in minor, woodblock, plucked tune       (hiding, scheming)
  party   - fast four-on-the-floor, ukulele strums, marimba               (celebrations, chaos)

usage: music.py <input.mp4> <output.mp4> [seed] [style]
"""
import json, os, random, subprocess, sys
import numpy as np, soundfile as sf

src, dst = sys.argv[1], sys.argv[2]
seed = sys.argv[3] if len(sys.argv) > 3 else "0"
rnd = random.Random(seed)
style = (sys.argv[4] if len(sys.argv) > 4 else "").strip().lower()
if style not in ("bouncy", "march", "sneaky", "party"):
    style = rnd.choice(["bouncy", "bouncy", "march", "sneaky", "party"])
dur = float(json.loads(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", src]))["format"]["duration"]) + 0.5
SR = 48000
N = int(SR * (dur + 2))
out = np.zeros(N)
nrng = np.random.default_rng(int.from_bytes(str(seed).encode()[:8].ljust(8, b'0'), 'little'))

ST = {"bouncy": dict(bpm=(116, 126), scale=[0, 2, 4, 7, 9], prog=[[0, 4, 7], [5, 9, 12], [7, 11, 14], [0, 4, 7]], minor=False),
      "march":  dict(bpm=(104, 112), scale=[0, 2, 4, 5, 7, 9, 11], prog=[[0, 4, 7], [7, 11, 14], [5, 9, 12], [7, 11, 14]], minor=False),
      "sneaky": dict(bpm=(92, 100), scale=[0, 2, 3, 5, 7, 8, 11], prog=[[0, 3, 7], [0, 3, 7], [5, 8, 12], [7, 11, 14]], minor=True),
      "party":  dict(bpm=(126, 132), scale=[0, 2, 4, 7, 9], prog=[[0, 4, 7], [9, 12, 16], [5, 9, 12], [7, 11, 14]], minor=False)}[style]
bpm = rnd.randint(*ST["bpm"]); beat = 60 / bpm; bar = 4 * beat
root = 48 + rnd.randint(0, 7)                       # MIDI note of the key's root (C3..G3)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def put(t0, sig, gain=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    sig = sig[:N - i]; out[i:i + len(sig)] += gain * sig


def tone(f, length, decay, harm=(1.0,), attack=0.004):
    x = np.arange(int(length * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * f * (k + 1) * x) for k, a in enumerate(harm))
    return s * np.exp(-x * decay) * np.clip(x / attack, 0, 1)


def mix(*parts):
    o = np.zeros(max(len(p) for p in parts))
    for p in parts: o[:len(p)] += p
    return o


def marimba(m, length=0.5):
    f = hz(m); return mix(tone(f, length, 7, (1.0, 0.0, 0.0, 0.25)), 0.3 * tone(f * 4.0, 0.06, 60))


def glock(m):
    f = hz(m); return mix(tone(f, 0.9, 4.5, (1.0, 0.0, 0.0, 0.0, 0.15)), 0.4 * tone(f * 2.76, 0.3, 14))


def pluck(m, length=0.35, bright=0.5):          # Karplus-Strong string (pizzicato / ukulele)
    f = hz(m); p = max(2, int(SR / f)); n = int(length * SR)
    buf = nrng.uniform(-1, 1, p); y = np.empty(n); damp = 0.985 + 0.012 * bright
    for i in range(n):
        j = i % p; y[i] = buf[j]; buf[j] = damp * 0.5 * (buf[j] + buf[(j + 1) % p])
    return y * np.clip(np.arange(n) / (0.002 * SR), 0, 1)


def tuba(m, length):
    f = hz(m); x = np.arange(int(length * SR)) / SR
    s = np.sin(2 * np.pi * f * x) + 0.5 * np.sin(4 * np.pi * f * x) + 0.25 * np.sin(6 * np.pi * f * x)
    return s * np.clip(x / 0.02, 0, 1) * np.exp(-x * 3.5)


def noise(length, decay, hp=True):
    x = np.arange(int(length * SR)) / SR; s = nrng.standard_normal(len(x))
    if hp: s = np.diff(s, prepend=0)
    return s * np.exp(-x * decay)


def kick():
    x = np.arange(int(0.25 * SR)) / SR; f = 50 + 90 * np.exp(-x * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 14)


clap, shaker, block, snare = noise(0.18, 28), noise(0.05, 90), mix(tone(1700, 0.06, 70), tone(2500, 0.04, 90)), noise(0.2, 20)

# a 2-bar motif, repeated A A' B A so the tune is catchy
scale = ST["scale"]
def motif(n_notes):
    notes, deg = [], rnd.randint(0, len(scale) - 1)
    for _ in range(n_notes):
        deg = max(0, min(len(scale) * 2 - 1, deg + rnd.choice([-2, -1, -1, 1, 1, 2, 0])))
        notes.append(12 + root + 12 * (deg // len(scale)) + scale[deg % len(scale)])
    return notes
rhythm = rnd.choice([[0, 1, 1.5, 2, 3, 3.5, 4, 5, 6, 7], [0, .5, 1, 2, 2.5, 3, 4, 4.5, 5, 6], [0, 1, 2, 2.5, 3, 4, 5, 5.5, 6, 6.5]])
A = motif(len(rhythm)); B = motif(len(rhythm))
A2 = A[:-2] + [A[0] + 2, A[0]]
phrases = [A, A2, B, A]

bars = int(dur / bar) + 1
for b in range(bars):
    t0 = b * bar
    chord = [root + c for c in ST["prog"][b % 4]]
    lead_on = b >= 1 or style == "sneaky"          # bar 1 = groove only, tune enters on bar 2
    for k in range(4):                               # bass
        bt = t0 + k * beat
        if style in ("bouncy", "march"):
            m = chord[0] - 12 if k % 2 == 0 else chord[2] - 24
            put(bt, tuba(m, beat * 0.8), 0.32)
        elif style == "sneaky":
            put(bt, pluck(chord[0] - 12 + [0, 3, 7, 3][k], 0.3, 0.3), 0.45)
        else:
            put(bt, pluck(chord[0] - 12, 0.25, 0.4), 0.4); put(bt + beat / 2, pluck(chord[2] - 12, 0.2, 0.4), 0.3)
    for k in range(4):                               # offbeat chords / strums
        bt = t0 + k * beat + beat / 2
        if style == "bouncy":
            for c in chord: put(bt, pluck(c + 12, 0.18, 0.6), 0.11)
        elif style == "party":
            for j, c in enumerate(chord): put(bt + j * 0.012, pluck(c + 12, 0.25, 0.7), 0.1)
        elif style == "march" and k % 2 == 1:
            for c in chord: put(bt - beat / 2, marimba(c + 12, 0.3), 0.08)
    for k in range(4):                               # percussion
        bt = t0 + k * beat
        if style == "party": put(bt, kick(), 0.55)
        if style in ("bouncy", "party") and k % 2 == 1: put(bt, clap, 0.10)
        if style == "march":
            put(bt, snare, 0.05 if k % 2 == 0 else 0.09)
            if k == 3 and b % 2 == 1:
                for r in range(4): put(bt + r * beat / 4, snare[: int(0.08 * SR)], 0.05)
        if style == "sneaky" and k % 2 == 1: put(bt, block, 0.12)
        for h in range(2): put(bt + h * beat / 2, shaker, 0.035)
    if lead_on:                                      # tune: one phrase every 2 bars
        ph = phrases[((b - 1) // 2) % 4] if style != "sneaky" else phrases[(b // 2) % 4]
        half = (b - (1 if style != "sneaky" else 0)) % 2
        for r, m in zip(rhythm, ph):
            if (r >= 4) == bool(half):
                when = t0 + (r - 4 * half) * beat
                if style == "march": put(when, glock(m + 12), 0.16)
                elif style == "sneaky": put(when, pluck(m, 0.3, 0.5), 0.22)
                else: put(when, marimba(m), 0.28)
    if b % 4 == 3:                                   # sparkle at the end of each 4-bar section
        for j, m in enumerate([chord[0] + 24, chord[1] + 24, chord[2] + 24, chord[0] + 36]):
            put(t0 + 3 * beat + j * beat / 4, glock(m), 0.07)

music = out[: int(SR * dur)]
t = np.arange(len(music)) / SR
music *= np.minimum(1, np.minimum(t / 0.15, (dur - t) / 1.2))
music = np.tanh(music / max(1e-6, np.percentile(np.abs(music), 99.5)) * 0.9) * 0.8
tmp = dst + ".music.wav"
sf.write(tmp, np.stack([music, music], 1).astype(np.float32), SR)

# mix: music clearly audible but under the voice (gentle sidechain duck), video stream untouched
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", tmp, "-filter_complex",
                "[1:a]volume=0.30[m];[0:a]asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.05:ratio=2.5:attack=30:release=350:makeup=1[md];"
                "[v][md]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst],
               check=True)
os.remove(tmp)
print("music mixed: %s %d bpm, %.1fs" % (style, bpm, dur))
