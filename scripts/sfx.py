#!/usr/bin/env python3
"""Agent 4c: cartoon sound effects, placed on the story's words and scene changes, synthesised in code (no samples,
no licences). Runs after the render and before the music bed.

  sfx.py <input.mp4> <timeline.json> <output.mp4> [seed]

Rules: a keyword in the narration gets its matching effect (fell -> crash, jumped -> boing, ran -> zip ...),
numbers get a ding, every scene change gets a whoosh or pop, the hook starts with a slide-whistle and the punchline
ends with a ba-dum-tss. At most one effect every 1.2 s so the voice stays clear. Writes <output>.sfx.json (what went where).
"""
import json, random, re, subprocess, sys
import numpy as np, soundfile as sf

src, tl_path, dst = sys.argv[1:4]
rnd = random.Random(sys.argv[4] if len(sys.argv) > 4 else "0")
SR = 48000
rng = np.random.default_rng(7)
x_ = lambda d: np.arange(int(d * SR)) / SR


def env(x, a, d):
    return np.clip(x / a, 0, 1) * np.exp(-x * d)


def sweep(f0, f1, d, wave="sine", curve=1.0, dec=3.0):
    x = x_(d); f = f0 + (f1 - f0) * (x / d) ** curve; ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) if wave == "sine" else np.sign(np.sin(ph)) * 0.6 if wave == "square" else 2 * (ph / (2 * np.pi) % 1) - 1
    return s * env(x, 0.01, dec)


def noise(d, dec, hp=0):
    s = rng.standard_normal(int(d * SR))
    for _ in range(hp): s = np.diff(s, prepend=0)
    return s * env(x_(d), 0.002, dec)


def lowpass(s, k):
    return np.convolve(s, np.ones(k) / k, mode="same")


def mix(*p):
    o = np.zeros(max(len(a) for a in p))
    for a in p: o[:len(a)] += a
    return o


def boing():
    x = x_(0.7); f = 180 + 120 * np.sin(2 * np.pi * 9 * x) * np.exp(-x * 4) + 60 * x
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(x, 0.005, 4.5)


def slide_up(): return sweep(300, 1500, 0.55, curve=1.4, dec=1.5) * 0.8 + 0.05 * noise(0.55, 3)
def slide_down(): return sweep(1400, 250, 0.7, curve=0.8, dec=1.2) * 0.8 + 0.05 * noise(0.7, 3)
def pop(): return mix(sweep(900, 300, 0.08, dec=30), 0.3 * noise(0.03, 120, 1))
def zip_(): return sweep(400, 2200, 0.22, wave="saw", dec=6) * 0.35 + 0.3 * noise(0.22, 10, 1)
def whoosh(): x = x_(0.45); return lowpass(rng.standard_normal(len(x)), 6) * np.sin(np.pi * x / 0.45) ** 2 * 0.9
def ding(): x = x_(1.2); return (np.sin(2 * np.pi * 1568 * x) + 0.4 * np.sin(2 * np.pi * 3136 * x) + 0.2 * np.sin(2 * np.pi * 4330 * x)) * env(x, 0.002, 3.5) * 0.6
def honk(): return mix(sweep(330, 300, 0.35, wave="square", dec=2), sweep(415, 380, 0.35, wave="square", dec=2)) * 0.5
def thud(): x = x_(0.35); return mix(np.sin(2 * np.pi * np.cumsum(70 + 80 * np.exp(-x * 25)) / SR) * env(x, 0.002, 9), 0.25 * lowpass(noise(0.1, 40), 4))
def crash(): return mix(thud(), 0.5 * noise(0.9, 4, 1), 0.3 * sweep(2500, 1800, 0.6, wave="square", dec=6))
def splat(): return mix(0.8 * lowpass(noise(0.3, 12), 3), 0.5 * sweep(200, 80, 0.25, dec=10))
def squeak(): return sweep(1800, 2600, 0.12, dec=12) * 0.5
def gulp(): return mix(sweep(500, 180, 0.15, dec=12), np.pad(sweep(420, 160, 0.12, dec=14), (int(0.1 * SR), 0))) * 0.8
def tiptoe(): return mix(*[np.pad(sweep(1200 + 200 * i, 900, 0.05, dec=40), (int(i * 0.16 * SR), 0)) for i in range(4)]) * 0.6
def sparkle(): return mix(*[np.pad(np.sin(2 * np.pi * f * x_(0.5)) * env(x_(0.5), 0.002, 7), (int(i * 0.06 * SR), 0)) for i, f in enumerate([2093, 2637, 3136, 4186])]) * 0.35
def snore(): x = x_(1.0); return lowpass(rng.standard_normal(len(x)), 12) * (0.5 + 0.5 * np.sin(2 * np.pi * 1 * x - np.pi / 2)) * 1.2
def shiver(): x = x_(0.6); return np.sin(2 * np.pi * 220 * x) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * x))) * env(x, 0.01, 3) * 0.4
def rimshot():
    snare = lambda: mix(0.6 * noise(0.18, 22, 1), 0.4 * sweep(220, 180, 0.12, dec=25))
    tom = lambda f: sweep(f, f * 0.7, 0.18, dec=14)
    cym = 0.35 * noise(1.0, 3, 2)
    return mix(tom(200), np.pad(tom(150), (int(0.16 * SR), 0)), np.pad(mix(snare(), cym), (int(0.4 * SR), 0)))


LIB = {"boing": boing, "slide_up": slide_up, "slide_down": slide_down, "pop": pop, "zip": zip_, "whoosh": whoosh, "ding": ding,
       "honk": honk, "thud": thud, "crash": crash, "splat": splat, "squeak": squeak, "gulp": gulp, "tiptoe": tiptoe,
       "sparkle": sparkle, "snore": snore, "shiver": shiver, "rimshot": rimshot}
GAIN = {"whoosh": .22, "pop": .3, "ding": .22, "rimshot": .42, "crash": .4, "thud": .45, "snore": .3, "boing": .38, "honk": .3,
        "slide_up": .3, "slide_down": .3, "zip": .3, "splat": .4, "squeak": .3, "gulp": .35, "tiptoe": .35, "sparkle": .3, "shiver": .3}
# narration word (stem) -> effect
KEYS = [
    (r"^(fell|fall|falls|falling|tripped|trip|slipped|slip|tumbled|crashed|crash|collapsed|toppled)", "crash"),
    (r"^(jump|jumped|jumps|leap|leaped|leapt|hopped|hop|bounced|bounce|flew|flies|fly|launched)", "boing"),
    (r"^(ran|run|runs|running|raced|race|dashed|zoomed|zoom|sprinted|rushed|escaped|fled)", "zip"),
    (r"^(panic|panicked|screamed|scream|yelled|shrieked|gasped|honk|shocked|horrified|terrified)", "honk"),
    (r"^(splash|splat|splashed|messy|mud|muddy|sticky|goo|slime|melted)", "splat"),
    (r"^(sneak|sneaked|snuck|tiptoe|tiptoed|hid|hide|hiding|crept|creep|quietly|secret)", "tiptoe"),
    (r"^(sleep|slept|sleeping|nap|napped|snore|snored|asleep|dozed)", "snore"),
    (r"^(cold|freezing|froze|frozen|shiver|shivered|ice|icy|snow)", "shiver"),
    (r"^(swallowed|gulp|gulped|ate|eat|munched|nervous|nervously)", "gulp"),
    (r"^(won|win|winner|magic|sparkled|shiny|gold|golden|treasure|perfect|champion|famous|star)", "sparkle"),
    (r"^(boom|bang|exploded|explode|smashed|hit|slammed|dropped|landed|thud)", "thud"),
    (r"^(tiny|small|little|squeaked|squeak|mouse)", "squeak"),
    (r"^(up|rose|rising|climbed|climb|higher|grew)", "slide_up"),
    # Hindi (Devanagari) stems
    (r"^(गिर|फिसल|लुढ़क|टूट)", "crash"),
    (r"^(कूद|उछल|उड़)", "boing"),
    (r"^(भाग|दौड़|दौड़)", "zip"),
    (r"^(चीख|चिल्ला|डर|घबरा|हैरान)", "honk"),
    (r"^(कीचड़|गंदा|चिपचिप)", "splat"),
    (r"^(छुप|छिप|चुपके|धीरे)", "tiptoe"),
    (r"^(सोया|सो|नींद|खर्राटे)$|^(नींद|खर्राटे)", "snore"),
    (r"^(ठंड|बर्फ|काँप|कांप)", "shiver"),
    (r"^(निगल|खाया|खा)$|^(निगल|खाया)", "gulp"),
    (r"^(जीत|जादू|सोने|ख़ज़ाना|खजाना|चमक|मशहूर|स्टार)", "sparkle"),
    (r"^(धमाका|धड़ाम|टकरा|ज़ोर)", "thud"),
    (r"^(छोटा|छोटी|चूहा)", "squeak"),
    (r"^(ऊपर|चढ़)", "slide_up"),
    (r"^(नीचे|फेल|हार|गड़बड़|बर्बाद|ग़लत|गलत|उफ़)", "slide_down"),
    (r"^(down|sank|sinking|failed|fail|lost|oops|ruined|wrong|disaster)", "slide_down"),
]
tl = json.load(open(tl_path, encoding="utf-8"))
dur = float(tl["duration"])
words = [(re.sub(r"[^a-z0-9\u0900-\u097f]", "", w["w"].lower()).replace("०", "0"), float(w["s"]), float(w["e"])) for sc in tl["scenes"] for w in sc.get("words", [])]
cues = []
if words: cues.append((max(0.0, words[0][1] - 0.15), "slide_up"))                                    # hook
for sc in tl["scenes"][1:]: cues.append((max(0.0, float(sc["start"]) - 0.12), rnd.choice(["whoosh", "whoosh", "pop"])))
for w, s, e in words:
    for pat, fx in KEYS:
        if re.match(pat, w): cues.append((s, fx)); break
    else:
        if re.fullmatch(r"\d+|one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|million|billion|सौ|हज़ार|हजार|लाख|करोड़", w): cues.append((s, "ding"))
if words: cues.append((words[-1][2] + 0.05, "rimshot"))                                              # punchline
# keep it clean: never two effects within 1.2 s (the hook, keywords and the rimshot win over scene whooshes)
prio = {"rimshot": 3, "slide_up": 2, "whoosh": 0, "pop": 0, "ding": 1}
cues.sort(key=lambda c: (-prio.get(c[1], 2), c[0]))
kept = []
for t, fx in cues:
    if t < dur and all(abs(t - k) >= 1.2 for k, _ in kept): kept.append((t, fx))
kept.sort()

track = np.zeros(int((dur + 2) * SR))
for t, fx in kept:
    s = LIB[fx](); s = s / max(1e-6, np.abs(s).max()) * GAIN[fx]; i = int(t * SR)
    track[i:i + len(s)] += s[: len(track) - i]
tmp = dst + ".sfx.wav"
sf.write(tmp, np.stack([track, track], 1).astype(np.float32), SR)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", tmp, "-filter_complex",
                "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", dst], check=True)
import os; os.remove(tmp)
json.dump([{"t": round(t, 2), "fx": fx} for t, fx in kept], open(dst + ".sfx.json", "w"))
print("sound effects:", ", ".join(f"{fx}@{t:.1f}s" for t, fx in kept))
