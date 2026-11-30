#!/usr/bin/env python3
"""Agent 4b: original background music, synthesised locally (no licences, no Content ID claims),
then mixed under the rendered video with ducking.

usage: music.py <input.mp4> <output.mp4> [seed]
"""
import os, random, subprocess, sys, json
import numpy as np, soundfile as sf

src, dst = sys.argv[1], sys.argv[2]
rnd = random.Random(sys.argv[3] if len(sys.argv) > 3 else None)
dur = float(json.loads(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", src]))["format"]["duration"]) + 0.5
SR = 48000
t = np.arange(int(SR * dur)) / SR

# pick a key and a 4-chord loop (semitones from the root)
root = 220.0 * 2 ** (rnd.randint(-5, 4) / 12)
progs = [[0, 7, 9, 5], [0, 5, 9, 7], [9, 5, 0, 7], [0, 9, 5, 7]]
shapes = {0: [0, 4, 7], 5: [5, 9, 12], 7: [7, 11, 14], 9: [9, 12, 16]}
prog = rnd.choice(progs)
bpm = rnd.choice([84, 90, 96, 100])
bar = 4 * 60 / bpm
music = np.zeros_like(t)

def env(x, a, r, length):
    return np.clip(x / a, 0, 1) * np.clip((length - x) / r, 0, 1)

for i in range(int(dur / bar) + 1):
    start = i * bar
    idx = (t >= start) & (t < start + bar)
    x = t[idx] - start
    for semi in shapes[prog[i % 4]]:  # soft pad
        f = root * 2 ** (semi / 12)
        music[idx] += 0.10 * env(x, 0.4, 0.6, bar) * (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * 2 * f * x))
    fb = root / 2 * 2 ** (prog[i % 4] / 12)  # bass pulse on each beat
    for b in range(4):
        bx = x - b * bar / 4
        m = bx >= 0
        music[idx] += np.where(m, 0.18 * np.exp(-bx * 6) * np.sin(2 * np.pi * fb * bx), 0)
    for b in range(8):  # light hi-hat ticks
        hx = x - b * bar / 8
        m = (hx >= 0) & (hx < 0.05)
        music[idx] += np.where(m, 0.02 * np.random.default_rng(i * 8 + b).standard_normal(idx.sum()) * np.exp(-hx * 80), 0)

fade = np.minimum(1, np.minimum(t / 0.3, (dur - t) / 1.2))
music = music * fade / max(1e-6, np.abs(music).max()) * 0.8
tmp = dst + ".music.wav"
sf.write(tmp, np.stack([music, music], 1).astype(np.float32), SR)

# duck the music under the narration (sidechain), keep video stream untouched
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", tmp, "-filter_complex",
                "[1:a]volume=0.22[m];[0:a]asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
                "[v][md]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst],
               check=True)
os.remove(tmp)
print("music mixed: %d bpm, %.1fs" % (bpm, dur))
