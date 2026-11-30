"""Tiny stdlib helper for the YouTube Data API using a stored OAuth refresh token.

Env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (scopes: youtube.upload + youtube.readonly).
"""
import json, os, urllib.error, urllib.parse, urllib.request

API = "https://www.googleapis.com/youtube/v3/"
_token = None


def have_creds():
    return all(os.environ.get(k, "").strip() for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))


def access_token():
    global _token
    if _token:
        return _token
    data = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"].strip(),
        "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
        "refresh_token": os.environ["YT_REFRESH_TOKEN"].strip(),
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data,
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=60) as r:
        _token = json.loads(r.read().decode())["access_token"]
    return _token


def get(path, **params):
    url = API + path + "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + access_token()})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def my_channel():
    items = get("channels", part="snippet,statistics,contentDetails", mine="true").get("items", [])
    return items[0] if items else None


def video_stats(ids):
    out = {}
    ids = [i for i in ids if i]
    for i in range(0, len(ids), 50):
        for v in get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", []):
            out[v["id"]] = v
    return out
