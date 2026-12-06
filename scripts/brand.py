#!/usr/bin/env python3
"""Lay the series graphics over the finished Short (in place):
  - "EPISODE N" badge that drops in at the top for the first ~3 s
  - channel watermark (Gerald avatar + name) top-left from 3 s to the end
  - "NEXT: EPISODE N+1 / SUBSCRIBE" card that slides up for the last ~3 s

usage: brand.py <final.mp4> <metadata.json>
The episode number and watermark name come from metadata.json (written by series.py prepare).
Exits non-zero without touching the video if anything fails, so the workflow can carry on with the plain video.
"""
import json, os, shutil, subprocess, sys, tempfile

video, meta_path = sys.argv[1], sys.argv[2]
meta = json.load(open(meta_path, encoding="utf-8"))
ep, name = int(meta.get("episode") or 0), meta.get("watermark") or ""
if not ep and not name:
    print("brand: nothing to add")
    sys.exit(0)

here = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp(prefix="brand_")
env = dict(os.environ)
env.setdefault("NODE_PATH", os.path.expanduser("~/.cache/yt-video/node_modules"))
subprocess.run(["node", os.path.join(here, "brand_cards.cjs"), tmp, str(ep), name or "Gerald the Turkey"], check=True, env=env)

info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                           "stream=width,height,r_frame_rate:format=duration", "-of", "json", video]))
st = info["streams"][0]
W, H, D = st["width"], st["height"], float(info["format"]["duration"])
fps = st.get("r_frame_rate", "30/1")
k = W / 1080.0  # the cards are drawn for a 1080-wide frame

inputs, chains, last, count = ["-i", video], [], "0:v", [0]


def add(png, extra, overlay):
    """png -> scaled, faded RGBA stream; overlay(expression args) onto the running video."""
    global last
    count[0] += 1
    i = count[0]
    inputs.extend(["-loop", "1", "-framerate", fps, "-t", "%.3f" % D, "-i", os.path.join(tmp, png)])
    lab = "c%d" % i
    chains.append("[%d:v]format=rgba,scale=iw*%.4f:-1%s[%s]" % (i, k, extra, lab))
    out = "v%d" % i
    chains.append("[%s][%s]overlay=%s[%s]" % (last, lab, overlay, out))
    last = out


if ep:
    # drop in from above with a little bounce (ease-out-back), then fade away at ~2.8 s
    q = "min(1,max(0,(t-0.1)/0.45))"
    e = "(1+2.70158*pow(%s-1,3)+1.70158*pow(%s-1,2))" % (q, q)
    y0 = 45 * k
    add("episode.png", ",fade=t=out:st=2.8:d=0.3:alpha=1",
        "x='(W-w)/2':y='%.1f-(1-%s)*(%.1f+h)':enable='lte(t,3.15)'" % (y0, e, y0))
wm_start = 3.0 if ep else 0.0
add("watermark.png", ",colorchannelmixer=aa=0.85,fade=t=in:st=%.2f:d=0.5:alpha=1" % wm_start,
    "x=%d:y=%d:enable='gte(t,%.2f)'" % (0, round(122 * k), wm_start))
if ep:
    es = max(D - 3.0, D * 0.7)
    q = "min(1,max(0,(t-%.3f)/0.4))" % es
    e = "(1+2.70158*pow(%s-1,3)+1.70158*pow(%s-1,2))" % (q, q)
    # bottom of the card about 75% down: above YouTube's title area, clear of the like/comment buttons on the right
    add("endcard.png", ",fade=t=in:st=%.3f:d=0.25:alpha=1" % es,
        "x='(W-w)/2-%d':y='%.1f-h+(1-%s)*%.1f':enable='gte(t,%.3f)'" % (round(30 * k), 1490 * k, e, 420 * k, es))

# HD: YouTube gives 1440p uploads its better-quality encoder, so upscale smaller videos (sharp lanczos)
if H < 2560:
    chains.append("[%s]scale=1440:2560:flags=lanczos,unsharp=5:5:0.4[hd]" % last)
    last = "hd"

out = os.path.join(tmp, "branded.mp4")
cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inputs + [
    "-filter_complex", ";".join(chains), "-map", "[%s]" % last, "-map", "0:a?",
    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", fps,
    "-c:a", "copy", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
got = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]))
if abs(got - D) > 0.5:
    sys.exit("brand: duration changed %.2f -> %.2f, keeping the plain video" % (D, got))
shutil.move(out, video)
print("brand: Episode %s, watermark '%s', %dx%d, %.1fs" % (ep or "-", name, W, H, D))
