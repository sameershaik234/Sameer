#!/usr/bin/env python3
"""Agent 3b: camera effects and colour on the finished Short, timed to the cartoon sound effects (in place).

usage: fx.py <final.mp4> <cues.json>
cues.json is what sfx.py wrote ([{"t": 3.2, "fx": "crash"}, ...]). For every cue:
  zoom punch  - hook, numbers (ding), boing, impacts, the punchline
  white flash - scene changes (whoosh/pop), numbers, impacts
  screen shake- crash, thud, splat, honk; a sideways whip on zip; a shiver on cold words
  colour pop  - panic, sparkle, numbers, the punchline
  confetti    - the punchline (rimshot) and the first sparkle
plus a richer colour grade over the whole video. Runs before brand.py, so the episode badge,
watermark and end card stay still. Exits non-zero without touching the video if anything fails.
"""
import json, os, shutil, subprocess, sys, tempfile

video, cues_path = sys.argv[1], sys.argv[2]
cues = []
try:
    cues = [(float(c["t"]), str(c["fx"])) for c in json.load(open(cues_path, encoding="utf-8"))]
except Exception as e:
    print("fx: no cues (%s), colour grade only" % e)

info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                           "stream=width,height,r_frame_rate:format=duration", "-of", "json", video]))
st = info["streams"][0]
W, H, D, fps = st["width"], st["height"], float(info["format"]["duration"]), st.get("r_frame_rate", "30/1")

ZOOM = {"slide_up": .07, "ding": .06, "boing": .06, "rimshot": .05, "sparkle": .04, "thud": .045, "crash": .045,
        "honk": .04, "splat": .04, "gulp": .03, "squeak": .03, "zip": .04, "shiver": .03, "slide_down": .03, "tiptoe": .025}
FLASH = {"whoosh": .12, "pop": .11, "ding": .10, "thud": .12, "crash": .12, "sparkle": .12, "rimshot": .08}
SHAKE = {"crash": (26, 26), "thud": (20, 20), "splat": (14, 14), "honk": (10, 10), "zip": (30, 0), "shiver": (7, 5)}
SATPOP = {"honk": .35, "sparkle": .30, "rimshot": .30, "ding": .20, "slide_up": .15}

z_terms, x_terms, y_terms, b_terms, s_terms, confetti = [], [], [], [], [], []
for t, fx in cues:
    if t >= D - 0.1:
        continue
    T = "%.3f" % t
    if fx in ZOOM:  # quick in-and-out punch, peaking just after the sound
        z_terms.append("%.3f*exp(-pow((it-%s-0.07)/0.11,2))" % (ZOOM[fx], T))
    if fx in SHAKE:  # shaking needs a margin, so hold a little zoom while it lasts
        ax, ay = SHAKE[fx]
        dec = "0.45" if fx == "shiver" else "0.16"
        z_terms.append("0.035*exp(-pow((it-%s-0.18)/0.28,2))" % T)
        if ax:
            x_terms.append("%d*exp(-(it-%s)/%s)*sin(2*PI*13*(it-%s))*gte(it,%s)" % (ax, T, dec, T, T))
        if ay:
            y_terms.append("%d*exp(-(it-%s)/%s)*cos(2*PI*11*(it-%s))*gte(it,%s)" % (ay, T, dec, T, T))
    if fx in FLASH:
        b_terms.append("%.3f*exp(-(t-%s)/0.07)*gte(t,%s)" % (FLASH[fx], T, T))
    if fx in SATPOP:
        s_terms.append("%.3f*exp(-pow((t-%s-0.1)/0.25,2))" % (SATPOP[fx], T))
    if (fx == "rimshot" or (fx == "sparkle" and not any(c[1] == "sparkle" for c in confetti))) and len(confetti) < 2:
        confetti.append((t, fx))

zoom = "1+" + "+".join(z_terms) if z_terms else "1"
mx = "(iw-iw/zoom)/2"
my = "(ih-ih/zoom)/2"
xexpr = "%s+clip(%s,-%s,%s)" % (mx, "+".join(x_terms), mx, mx) if x_terms else mx
yexpr = "%s+clip(%s,-%s,%s)" % (my, "+".join(y_terms), my, my) if y_terms else my
bright = "+".join(b_terms) or "0"
sat = "1.22+" + "+".join(s_terms) if s_terms else "1.22"
chain = ("[0:v]zoompan=z='%s':x='%s':y='%s':d=1:s=%dx%d:fps=%s,"
         "eq=brightness='%s':saturation='%s':contrast=1.06:eval=frame[b0]" % (zoom, xexpr, yexpr, W, H, fps, bright, sat))
chains, last, inputs = [chain], "b0", ["-i", video]

tmp = tempfile.mkdtemp(prefix="fx_")
if confetti:
    env = dict(os.environ)
    env.setdefault("NODE_PATH", os.path.expanduser("~/.cache/yt-video/node_modules"))
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        subprocess.run(["node", os.path.join(here, "confetti.cjs"), os.path.join(tmp, "conf"), fps.split("/")[0] if fps.endswith("/1") else "30", "1.8"],
                       check=True, env=env)
        for i, (t, fx) in enumerate(confetti, 1):
            inputs += ["-framerate", fps, "-i", os.path.join(tmp, "conf", "c_%03d.png")]
            scale = "" if W == 1080 else ",scale=%d:%d" % (W, H)
            chains.append("[%d:v]format=rgba%s,setpts=PTS-STARTPTS+%.3f/TB[k%d]" % (i, scale, t, i))
            chains.append("[%s][k%d]overlay=eof_action=pass[b%d]" % (last, i, i))
            last = "b%d" % i
    except Exception as e:
        print("fx: confetti skipped (%s)" % e)
        chains, last, inputs = [chain], "b0", ["-i", video]

out = os.path.join(tmp, "fx.mp4")
cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inputs + [
    "-filter_complex", ";".join(chains), "-map", "[%s]" % last, "-map", "0:a?",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", fps,
    "-c:a", "copy", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True)
got = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]))
if abs(got - D) > 0.5:
    sys.exit("fx: duration changed %.2f -> %.2f, keeping the plain video" % (D, got))
shutil.move(out, video)
shutil.rmtree(tmp, ignore_errors=True)
print("fx: %d cues -> %d zoom, %d shake, %d flash, %d confetti, colour grade" % (
    len(cues), len(z_terms), len(x_terms) + len(y_terms), len(b_terms), len(confetti)))
