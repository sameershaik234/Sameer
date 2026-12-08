#!/usr/bin/env python3
"""Agent 7 data step: channel totals and per-video stats for the manager's report.

usage: stats.py <out.json>   (keeps a history in state/channel_history.csv for day-over-day change)
"""
import csv, datetime, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
import yt_api

out = {"generated_at": datetime.datetime.utcnow().isoformat() + "Z", "errors": []}
rows = list(csv.DictReader(open("state/videos.csv", encoding="utf-8"))) if os.path.exists("state/videos.csv") else []
out["runs_last_24h"] = [r for r in rows if r.get("finished_at", "") >= (datetime.datetime.utcnow() - datetime.timedelta(hours=24)).isoformat()]
if yt_api.have_creds():
    try:
        ch = yt_api.my_channel()
        out["channel"] = {"title": ch["snippet"]["title"], **ch["statistics"]}
        hist = "state/channel_history.csv"
        prev = list(csv.DictReader(open(hist))) if os.path.exists(hist) else []
        if prev:
            out["previous_report"] = prev[-1]
        new = not prev
        with open(hist, "a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["date", "subscriberCount", "viewCount", "videoCount"])
            w.writerow([datetime.date.today().isoformat(), ch["statistics"].get("subscriberCount"),
                        ch["statistics"].get("viewCount"), ch["statistics"].get("videoCount")])
        stats = yt_api.video_stats([r.get("video_id") for r in rows[-60:]])
        out["videos"] = [{"date": r.get("finished_at"), "title": r.get("title"), "url": r.get("youtube_url"),
                          "qa_score": r.get("qa_score"), **stats.get(r.get("video_id"), {}).get("statistics", {})}
                         for r in rows[-60:] if r.get("video_id")]
    except Exception as e:
        out["errors"].append("youtube: %s (owner may need to refresh YT_REFRESH_TOKEN)" % e)
    try:   # free retention data: needs the read-only analytics permission on the token
        an = yt_api.analytics([r.get("video_id") for r in rows[-60:]])
        for v in out.get("videos", []):
            vid = (v.get("url") or "").rsplit("/", 1)[-1]
            if vid in an:
                v["retention"] = an[vid]
    except Exception as e:
        out["errors"].append("retention data not available yet (%s): the YouTube token needs the yt-analytics.readonly permission" % str(e)[:80])
else:
    out["errors"].append("YouTube secrets missing")
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in out.items() if k != "channel"}, default=str)[:800])
