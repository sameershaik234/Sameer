#!/usr/bin/env python3
"""Agent 5a: automatic technical checks on the final video + stills for the QA agent to look at.

usage: qa_check.py <final.mp4> <proj_dir> <qa_dir>   -> qa_dir/auto.json, qa_dir/still_*.jpg
Exit code 0 always; the verdict is in auto.json.
"""
import csv, difflib, json, os, re, subprocess, sys

video, proj, qa = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(qa, exist_ok=True)
checks = []


def check(name, ok, detail=""):
    checks.append({"check": name, "ok": bool(ok), "detail": str(detail)})


def ff(args):
    return subprocess.run(args, capture_output=True, text=True).stderr


if not os.path.exists(video):
    check("video exists", False, video)
else:
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video]))
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    check("vertical 9:16", v and abs(v["width"] / v["height"] - 9 / 16) < 0.02 and v["height"] >= 1280,
          v and "%sx%s" % (v["width"], v["height"]))
    check("duration 15-60s", 15 <= dur <= 60, "%.1fs" % dur)
    check("has audio", a is not None)
    vol = re.search(r"mean_volume: (-?[\d.]+) dB", ff(["ffmpeg", "-i", video, "-af", "volumedetect", "-vn", "-f", "null", "-"]))
    check("audio loud enough", vol and float(vol.group(1)) > -35, vol and vol.group(1) + " dB")
    black = sum(float(x) for x in re.findall(r"black_duration:([\d.]+)",
                ff(["ffmpeg", "-i", video, "-vf", "blackdetect=d=0.3:pix_th=0.05", "-an", "-f", "null", "-"])))
    check("no long black frames", black < 1.0, "%.1fs black" % black)
    frozen = re.findall(r"freeze_duration: ([\d.]+)",
                        ff(["ffmpeg", "-i", video, "-vf", "freezedetect=n=0.002:d=3", "-an", "-f", "null", "-"]))
    check("no frozen video > 3s", not frozen, ",".join(frozen))
    for i in range(8):  # stills for the visual review
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "%.2f" % (dur * (i + 0.5) / 8), "-i", video,
                        "-frames:v", "1", "-vf", "scale=540:-1", os.path.join(qa, "still_%d.jpg" % i)])

try:
    if os.path.exists(os.path.join(proj, "script.txt")):
        words = len(open(os.path.join(proj, "script.txt"), encoding="utf-8").read().split())
        check("script 50-115 words", 50 <= words <= 115, words)
    meta = json.load(open(os.path.join(proj, "metadata.json"), encoding="utf-8"))
    title = meta.get("title", "")
    check("title present (<=100 chars)", 0 < len(title) <= 100, title)
    prev = []
    if os.path.exists("state/videos.csv"):
        prev = [r.get("title", "") for r in csv.DictReader(open("state/videos.csv", encoding="utf-8"))]
    best = max([difflib.SequenceMatcher(None, title.lower(), p.lower()).ratio() for p in prev if p] or [0])
    check("not a duplicate of an earlier video", best < 0.8, "closest match %.2f" % best)
except Exception as e:
    check("script/metadata readable", False, e)

ok = all(c["ok"] for c in checks)
json.dump({"ok": ok, "checks": checks}, open(os.path.join(qa, "auto.json"), "w"), indent=1, ensure_ascii=False)
for c in checks:
    print(("PASS " if c["ok"] else "FAIL ") + c["check"], c["detail"])
print("AUTO QA:", "PASS" if ok else "FAIL")
