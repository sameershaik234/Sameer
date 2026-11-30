#!/usr/bin/env python3
"""Agent 4a: narration with Kokoro TTS (free, local), loudness normalised, plus word timestamps.

usage: voice.py <proj_dir> <language>   -> proj/public/narration.wav, proj/public/words.json
"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

proj, lang = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "en")
MODELS = os.path.expanduser("~/w/models")
# Kokoro voices per language (voice, kokoro lang code, whisper model)
VOICES = {"en": ("am_michael", "en-us", "tiny.en"), "hi": ("hm_omega", "hi", "small"),
          "es": ("em_alex", "es", "small"), "fr": ("ff_siwis", "fr-fr", "small"),
          "it": ("im_nicola", "it", "small"), "pt": ("pm_alex", "pt-br", "small"),
          "ja": ("jm_kumo", "ja", "small"), "zh": ("zm_yunxi", "cmn", "small")}
voice, klang, wmodel = VOICES.get(lang, VOICES["en"])
voice = os.environ.get("TTS_VOICE") or voice

text = open(os.path.join(proj, "script.txt"), encoding="utf-8").read().strip()
tts = Kokoro(os.path.join(MODELS, "kokoro.onnx"), os.path.join(MODELS, "voices.bin"))
parts, sr = [], 24000
for sent in re.split(r"(?<=[.!?।])\s+", text):
    if sent.strip():
        audio, sr = tts.create(sent.strip(), voice=voice, speed=float(os.environ.get("TTS_SPEED", "1.08")), lang=klang)
        parts += [audio, np.zeros(int(sr * 0.12), dtype=np.float32)]
wave = np.concatenate(parts)
wave = wave * min(1.0, 0.99 / max(1e-6, float(np.abs(wave).max())))
pub = os.path.join(proj, "public")
os.makedirs(pub, exist_ok=True)
sf.write(os.path.join(pub, "narration_raw.wav"), wave, sr)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(pub, "narration_raw.wav"),
                "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000", os.path.join(pub, "narration.wav")], check=True)

from faster_whisper import WhisperModel
segs, _ = WhisperModel(wmodel, compute_type="int8").transcribe(
    os.path.join(pub, "narration.wav"), word_timestamps=True, language=lang)
words = [dict(word=w.word.strip(), start=round(float(w.start), 2), end=round(float(w.end), 2)) for s in segs for w in s.words]
json.dump(words, open(os.path.join(pub, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("narration seconds %.1f, words %d, voice %s" % (len(wave) / sr, len(words), voice))
