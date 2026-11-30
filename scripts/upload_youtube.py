#!/usr/bin/env python3
"""Agent 6: upload the approved Short to YouTube (resumable upload, stdlib only).

Sets the "altered or synthetic content" disclosure, as YouTube requires for realistic AI media.
usage: upload_youtube.py --file final.mp4 --metadata metadata.json [--privacy public]
Writes youtube_result.json next to metadata.json.
"""
import argparse, json, os, sys, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(__file__))
import yt_api

ap = argparse.ArgumentParser()
ap.add_argument("--file", required=True)
ap.add_argument("--metadata", required=True)
ap.add_argument("--privacy", default="public", choices=["private", "unlisted", "public"])
ap.add_argument("--language", default="en")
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
record("uploaded", video_id=vid, url="https://youtube.com/shorts/" + vid, privacy=a.privacy, title=title)
