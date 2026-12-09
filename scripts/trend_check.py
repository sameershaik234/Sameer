#!/usr/bin/env python3
"""Agent 1b - Trend Analyst: checks each idea of the Trend Researcher against YouTube right now and hands the
script writer only the most trending one.

usage: trend_check.py <work_dir>
reads  <work>/candidates.json  [ {topic.json fields..., "youtube_query": "2-4 words"}, ... ]
writes <work>/trend_report.json (every idea with its numbers) and <work>/topic.json (the winner)
For every idea it searches YouTube Shorts published in the last 7 days (free Data API, ~101 quota units each) and
measures demand: views of the top Short, median views of the top 10, and how many got 10k+ views in 48 hours.
If YouTube cannot be reached, the researcher's first idea is used, so a video is never lost.
"""
import json, math, os, statistics, sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yt_api

work = sys.argv[1]
cands = json.load(open(os.path.join(work, "candidates.json"), encoding="utf-8"))
if isinstance(cands, dict):
    cands = cands.get("candidates", [cands])
cands = [c for c in cands if isinstance(c, dict) and c.get("topic")][:4]
assert cands, "no candidates"
region = json.load(open(os.path.join(work, "trends.json"))).get("region", "IN") if os.path.exists(os.path.join(work, "trends.json")) else "IN"
now = datetime.now(timezone.utc)
since = (now - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")

report = []
for i, c in enumerate(cands):
    q = (c.get("youtube_query") or c["topic"])[:80]
    r = {"idea": i + 1, "topic": c["topic"], "query": q, "score": 0.0}
    try:
        s = yt_api.get("search", part="snippet", q=q, type="video", videoDuration="short", order="viewCount",
                       publishedAfter=since, regionCode=region, maxResults=10)
        st = yt_api.video_stats([x["id"]["videoId"] for x in s.get("items", [])])
        vids = []
        for v in st.values():
            pub = datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
            vids.append({"title": v["snippet"]["title"][:80], "views": int(v["statistics"].get("viewCount", 0) or 0),
                         "hours": round((now - pub).total_seconds() / 3600)})
        vids.sort(key=lambda v: -v["views"])
        views = [v["views"] for v in vids] or [0]
        hot = sum(1 for v in vids if v["hours"] <= 48 and v["views"] >= 10000)
        med = statistics.median(views)
        r.update(top_views=views[0], median_views=int(med), hot_48h=hot, examples=vids[:3],
                 score=round(math.log10(med + 1) + 0.5 * math.log10(views[0] + 1) + 0.4 * hot, 2))
    except Exception as e:
        r["error"] = str(e)[:150]
    report.append(r)
    print(f"IDEA {i+1}: score {r['score']} | top {r.get('top_views')} | median {r.get('median_views')} | hot48h {r.get('hot_48h')} | {c['topic'][:70]}")

checked = [r for r in report if "error" not in r]
best = max(checked, key=lambda r: r["score"]) if checked else report[0]
win = dict(cands[best["idea"] - 1])
if "error" not in best:
    ev = f"YouTube check: Shorts on '{best['query']}' this week - top {best['top_views']:,} views, median {best['median_views']:,}, {best['hot_48h']} with 10k+ in 48h"
    win["why_now"] = (win.get("why_now", "") + " | " + ev).strip(" |")
    win["trend_score"] = best["score"]
else:
    print("trend check unavailable, using the researcher's first idea:", best.get("error"))
win.pop("youtube_query", None)
json.dump({"checked_at": now.isoformat(timespec="seconds"), "winner": best["idea"], "ideas": report},
          open(os.path.join(work, "trend_report.json"), "w"), indent=1, ensure_ascii=False)
json.dump(win, open(os.path.join(work, "topic.json"), "w"), indent=1, ensure_ascii=False)
print(f"WINNER idea {best['idea']} (score {best['score']}): {win['topic']}")
