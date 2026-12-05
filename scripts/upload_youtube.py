#!/usr/bin/env python3
"""Agent 6: upload the approved Short to YouTube (resumable upload, stdlib only).

Sets the "altered or synthetic content" disclosure, as YouTube requires for realistic AI media.
usage: upload_youtube.py --file final.mp4 --metadata metadata.json [--privacy public] [--publish-at 2026-12-06T03:47:00Z]
With --publish-at the Short is uploaded now as private and YouTube makes it public at that UTC time.
Writes youtube_result.json next to metadata.json.
"""
import argparse, datetime, json, os, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(__file__))
import yt_api

ap = argparse.ArgumentParser()
ap.add_argument("--file", required=True)
ap.add_argument("--metadata", required=True)
ap.add_argument("--privacy", default="public", choices=["private", "unlisted", "public"])
ap.add_argument("--language", default="en")
ap.add_argument("--thumbnail", default="")
ap.add_argument("--publish-at", default="")
a = ap.parse_args()
result_path = os.path.join(os.path.dirname(os.path.abspath(a.metadata)), "youtube_result.json")


def record(status, **kw):
    json.dump({"status": status, **kw}, open(result_path, "w"), indent=2)
    print(json.dumps({"status": status, **kw}))
    sys.exit(0 if status == "uploaded" else 1)


if not yt_api.have_creds():
    record("skipped", reason="YouTube secrets missing")
meta = json.load(open(a.metadata, encoding="utf-8"))
title = (meta.get("title") or "Untitled").strip()[:100]
tags = [t.strip().lstrip("#") for t in (meta.get("hashtags") or []) if t.strip()]
if not any(t.lower() == "shorts" for t in tags):
    tags.append("Shorts")
desc = ((meta.get("description") or "").strip() + "\n\n" + " ".join("#" + t.replace(" ", "") for t in tags[:8])).strip()
body = {"snippet": {"title": title, "description": desc[:4900], "tags": tags[:15],
                    "categoryId": str(meta.get("category_id") or "27"),
                    "defaultLanguage": a.language, "defaultAudioLanguage": a.language},
        "status": {"privacyStatus": a.privacy, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
publish_at = ""
if a.publish_at.strip():
    try:
        when = datetime.datetime.fromisoformat(a.publish_at.strip().replace("Z", "+00:00"))
        if when.tzinfo is None:
            when = when.replace(tzinfo=datetime.timezone.utc)
        if when > datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=15):
            publish_at = when.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            body["status"].update(privacyStatus="private", publishAt=publish_at)
            print("SCHEDULED: private now, public at", publish_at)
        else:
            print("publish time already passed, publishing now:", a.publish_at)
    except ValueError:
        print("bad --publish-at, publishing now:", a.publish_at)
try:
    token = yt_api.access_token()
except Exception as e:
    record("failed", stage="token_refresh", error=str(e)[:500])
init = urllib.request.Request(
    "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
    data=json.dumps(body).encode(), method="POST",
    headers={"Authorization": "Bearer " + token, "Content-Type": "application/json; charset=UTF-8",
             "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(os.path.getsize(a.file))})
try:
    with urllib.request.urlopen(init, timeout=60) as r:
        upload_url = r.headers["Location"]
    put = urllib.request.Request(upload_url, data=open(a.file, "rb").read(), method="PUT", headers={"Content-Type": "video/mp4"})
    with urllib.request.urlopen(put, timeout=900) as r:
        vid = json.loads(r.read().decode()).get("id", "")
except urllib.error.HTTPError as e:
    record("failed", stage="upload", error=(str(e) + " " + e.read().decode()[:400])[:600])
except Exception as e:
    record("failed", stage="upload", error=str(e)[:500])
# custom thumbnail (needs a phone-verified channel; a failure here never fails the upload)
thumb = "none"
if a.thumbnail and os.path.exists(a.thumbnail) and vid:
    try:
        req = urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=" + vid,
                                     data=open(a.thumbnail, "rb").read(), method="POST",
                                     headers={"Authorization": "Bearer " + token, "Content-Type": "image/jpeg"})
        with urllib.request.urlopen(req, timeout=120) as r:
            r.read()
        thumb = "set"
    except urllib.error.HTTPError as e:
        thumb = "failed: %s %s" % (e.code, e.read().decode()[:300].replace("\n", " "))
    except Exception as e:
        thumb = "failed: " + str(e)[:300]
    print("THUMBNAIL:", thumb)
record("uploaded", video_id=vid, url="https://youtube.com/shorts/" + vid, privacy=body["status"]["privacyStatus"], title=title, thumbnail=thumb,
       publish_at=publish_at)
