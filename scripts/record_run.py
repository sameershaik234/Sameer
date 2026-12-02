#!/usr/bin/env python3
"""Append this run's outcome to state/videos.csv (the team's memory)."""
import csv, datetime, json, os

W = os.environ.get("WORK", os.path.expanduser("~/w"))


def load(p):
    try:
        return json.load(open(os.path.join(W, p), encoding="utf-8"))
    except Exception:
        return {}


topic, meta, review, auto, yt = load("topic.json"), load("proj/metadata.json"), load("qa/review.json"), load("qa/auto.json"), load("proj/youtube_result.json")
reason = os.environ.get("FAIL_REASON", "")
if not reason and auto and not auto.get("ok"):
    reason = "auto QA: " + "; ".join(c["check"] for c in auto.get("checks", []) if not c["ok"])
if not reason and review and not review.get("pass"):
    reason = "QA agent: " + "; ".join(review.get("issues", []))[:300]
if not reason and yt.get("status") not in (None, "uploaded"):
    reason = "upload %s: %s" % (yt.get("status"), yt.get("error") or yt.get("reason", ""))
row = {"finished_at": datetime.datetime.utcnow().isoformat(timespec="minutes"),
       "topic": topic.get("topic", ""), "format": topic.get("format", ""), "why_now": topic.get("why_now", "")[:200], "title": meta.get("title", ""),
       "qa_score": review.get("score", ""), "qa_pass": review.get("pass", ""),
       "upload_status": yt.get("status", "not_uploaded"), "video_id": yt.get("video_id", ""),
       "youtube_url": yt.get("url", ""), "reason": reason[:400], "run_url": os.environ.get("RUN_URL", "")}
os.makedirs("state", exist_ok=True)
path = "state/videos.csv"
new = not os.path.exists(path)
with open(path, "a", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(row))
    if new:
        w.writeheader()
    w.writerow(row)
print("recorded:", row["title"] or row["topic"], "|", row["upload_status"], "|", row["reason"])
