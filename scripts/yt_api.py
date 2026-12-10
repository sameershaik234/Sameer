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
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            _token = json.loads(r.read().decode())["access_token"]
    except urllib.error.HTTPError as e:   # show Google's reason (e.g. invalid_grant, unauthorized_client); it holds no secret
        print("YouTube token refresh failed:", e.read().decode()[:300])
        raise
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


def analytics(ids, start="2026-11-01"):
    """Free YouTube Analytics per video: stayed-to-watch share (engagedViews/views), average % watched, and the
    watch curve at 5/25/50/75/100% of the Short. Needs the yt-analytics.readonly scope on YT_REFRESH_TOKEN;
    raises urllib.error.HTTPError 403 without it (callers treat that as "not set up yet")."""
    import datetime as _dt
    ids = [i for i in ids if i]
    end = _dt.date.today().isoformat()
    base = "https://youtubeanalytics.googleapis.com/v2/reports?"
    def rep(**p):
        url = base + urllib.parse.urlencode({"ids": "channel==MINE", "startDate": start, "endDate": end, **p})
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + access_token()})
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.loads(r.read().decode())
        cols = [c["name"] for c in d.get("columnHeaders", [])]
        return [dict(zip(cols, row)) for row in d.get("rows", []) or []]
    out = {}
    for i in range(0, len(ids), 50):
        for r in rep(dimensions="video", metrics="views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained,shares",
                     filters="video==" + ",".join(ids[i:i + 50]), maxResults=50, sort="-views"):
            v = r.pop("video")
            r["stayed_pct"] = round(100 * r["engagedViews"] / r["views"], 1) if r.get("views") else None
            out[v] = r
    for v in list(out)[:30]:
        try:
            curve = rep(dimensions="elapsedVideoTimeRatio", metrics="audienceWatchRatio", filters="video==" + v)
            pts = {round(c["elapsedVideoTimeRatio"], 2): c["audienceWatchRatio"] for c in curve}
            out[v]["curve"] = {f"{int(k*100)}%": round(pts[k], 2) for k in (0.05, 0.25, 0.5, 0.75, 1.0) if k in pts}
        except Exception:
            pass
    return out
