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
       "youtube_url": yt.get("url", ""), "reason": reason[:400], "run_url": os.environ.get("RUN_URL", ""),
       "publish_at": yt.get("publish_at", ""),  # set when the Short was scheduled to go public later
       "look": meta.get("look", ""),
       "qa_notes": "; ".join(review.get("issues", []))[:400]}  # what the reviewer criticised, even when the Short passed  # "3d" = real 3D Gerald, "2d" = flat cartoon Gerald  # set when the Short was scheduled to go public later
os.makedirs("state", exist_ok=True)
path = "state/videos.csv"
rows = list(csv.DictReader(open(path, encoding="utf-8"))) if os.path.exists(path) else []
fields = list(row) + [k for r in rows for k in r if k and k not in row]
with open(path, "w", newline="", encoding="utf-8") as f:  # rewrite so new columns line up with old rows
    w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(fields)), restval="")
    w.writeheader()
    w.writerows([{k: v for k, v in r.items() if k} for r in rows] + [row])
print("recorded:", row["title"] or row["topic"], "|", row["upload_status"], "|", row["reason"])
