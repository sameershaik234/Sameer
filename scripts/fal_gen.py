#!/usr/bin/env python3
"""Generate images / video clips with fal.ai's queue API (stdlib only). Needs FAL_KEY.

  fal_gen.py image  "<prompt>" out.jpg
  fal_gen.py video  "<prompt>" start.jpg out.mp4 [seconds]

Models come from env FAL_IMAGE_MODEL / FAL_VIDEO_MODEL (repo variables), with defaults below.
"""
import base64, json, os, sys, time, urllib.error, urllib.request

KEY = os.environ.get("FAL_KEY", "").strip()
IMAGE_MODEL = os.environ.get("FAL_IMAGE_MODEL") or "fal-ai/flux/dev"
VIDEO_MODEL = os.environ.get("FAL_VIDEO_MODEL") or "fal-ai/kling-video/v2.1/standard/image-to-video"


def call(method, url, body=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Key " + KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise SystemExit("fal %s %s -> %s %s" % (method, url, e.code, e.read().decode()[:600]))


def run(model, args, limit=900):
    job = call("POST", "https://queue.fal.run/" + model, args)
    status_url, response_url = job["status_url"], job["response_url"]
    t0 = time.time()
    while time.time() - t0 < limit:
        st = call("GET", status_url).get("status")
        if st == "COMPLETED":
            return call("GET", response_url)
        if st not in ("IN_QUEUE", "IN_PROGRESS"):
            raise SystemExit("fal job status %s" % st)
        time.sleep(5)
    raise SystemExit("fal job timed out after %ss" % limit)


def download(url, path):
    urllib.request.urlretrieve(url, path)


if not KEY:
    raise SystemExit("FAL_KEY secret is missing")
kind = sys.argv[1]
if kind == "image":
    res = run(IMAGE_MODEL, {"prompt": sys.argv[2], "image_size": "portrait_16_9", "num_images": 1})
    download(res["images"][0]["url"], sys.argv[3])
elif kind == "video":
    data = base64.b64encode(open(sys.argv[3], "rb").read()).decode()
    secs = sys.argv[5] if len(sys.argv) > 5 else "5"
    res = run(VIDEO_MODEL, {"prompt": sys.argv[2], "image_url": "data:image/jpeg;base64," + data, "duration": secs})
    download(res["video"]["url"], sys.argv[4])
else:
    raise SystemExit("usage: fal_gen.py image|video ...")
print("ok", kind, sys.argv[-1] if kind == "image" else sys.argv[4])
