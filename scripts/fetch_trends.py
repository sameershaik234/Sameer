#!/usr/bin/env python3
"""Agent 1 data step: collect today's trends for the research agent.

Writes OUT (default $HOME/w/trends.json) with my_channel, trending_youtube, news, niche_search.
Every source is optional: a failure is recorded in "errors" instead of stopping the run.
"""
import json, os, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(__file__))
import yt_api

out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/w/trends.json")
brief = open("channel.md", encoding="utf-8").read() if os.path.exists("channel.md") else ""
m = re.search(r"Region for trends:\s*([A-Z]{2})", brief)
region = m.group(1) if m else "IN"
m = re.search(r"Language:\s*([a-z]{2})", brief)
lang = m.group(1) if m else "en"
result = {"region": region, "language": lang, "errors": []}


def small(v):
    s, st = v.get("snippet", {}), v.get("statistics", {})
    return {"id": v.get("id") if isinstance(v.get("id"), str) else v.get("id", {}).get("videoId"),
            "title": s.get("title"), "channel": s.get("channelTitle"), "published": s.get("publishedAt"),
            "views": int(st.get("viewCount", 0) or 0), "tags": (s.get("tags") or [])[:8]}


if yt_api.have_creds():
    try:
        ch = yt_api.my_channel()
        uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        items = yt_api.get("playlistItems", part="contentDetails", playlistId=uploads, maxResults=25).get("items", [])
        stats = yt_api.video_stats([i["contentDetails"]["videoId"] for i in items])
        result["my_channel"] = {
            "title": ch["snippet"]["title"], "description": ch["snippet"].get("description", "")[:1500],
            "subscribers": ch["statistics"].get("subscriberCount"), "views": ch["statistics"].get("viewCount"),
            "recent_uploads": [small(v) for v in stats.values()]}
    except Exception as e:
        result["errors"].append("my_channel: %s" % e)
    try:
        pop = yt_api.get("videos", part="snippet,statistics", chart="mostPopular", regionCode=region, maxResults=50)
        result["trending_youtube"] = [small(v) for v in pop.get("items", [])]
    except Exception as e:
        result["errors"].append("trending: %s" % e)
    # niche search: keywords from the brief, else from my recent titles
    m = re.search(r"Niche:\s*(.+)", brief)
    niche = m.group(1).strip() if m and not m.group(1).strip().upper().startswith("AUTO") else ""
    if not niche and result.get("my_channel", {}).get("recent_uploads"):
        niche = " ".join(v["title"] for v in result["my_channel"]["recent_uploads"][:3])[:120]
    if niche:
        try:
            from datetime import datetime, timedelta, timezone
            since = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
            s = yt_api.get("search", part="snippet", q=niche[:100], type="video", order="viewCount",
                           publishedAfter=since, regionCode=region, maxResults=25)
            ids = [i["id"]["videoId"] for i in s.get("items", [])]
            result["niche_query"] = niche
            result["niche_search"] = [small(v) for v in yt_api.video_stats(ids).values()]
        except Exception as e:
            result["errors"].append("niche_search: %s" % e)
    # what is winning in Shorts right now: the most-viewed new Shorts (last 3 days) for the channel's kind of content
    try:
        from datetime import datetime, timedelta, timezone
        since = (datetime.now(timezone.utc) - timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
        top = {}
        for q in ("funny animation shorts", "amazing facts shorts"):
            s = yt_api.get("search", part="snippet", q=q, type="video", videoDuration="short", order="viewCount",
                           publishedAfter=since, regionCode=region, relevanceLanguage=lang, maxResults=15)
            for i in s.get("items", []):
                top[i["id"]["videoId"]] = q
        result["top_shorts"] = sorted([small(v) for v in yt_api.video_stats(list(top)).values()], key=lambda v: -v["views"])
    except Exception as e:
        result["errors"].append("top_shorts: %s" % e)
else:
    result["errors"].append("YouTube secrets missing: channel and trending data unavailable")

try:
    url = "https://news.google.com/rss?" + urllib.parse.urlencode(
        {"hl": "%s-%s" % (lang, region), "gl": region, "ceid": "%s:%s" % (region, lang)})
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (shorts-research-bot)"})
    root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
    result["news"] = [{"title": i.findtext("title"), "link": i.findtext("link"), "date": i.findtext("pubDate")}
                      for i in root.iter("item")][:40]
except Exception as e:
    result["errors"].append("news: %s" % e)

os.makedirs(os.path.dirname(out_path), exist_ok=True)
json.dump(result, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("trends:", {k: len(v) if isinstance(v, list) else "ok" for k, v in result.items() if k not in ("region", "language")})
