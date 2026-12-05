#!/usr/bin/env python3
"""Episode numbering for the owner's series test (state/series.json).

  series.py prepare <proj_dir>   after the script writer: number this Short (title "| Ep N", a description line,
                                 metadata.episode) and end the narration with "Subscribe for episode N+1!"
  series.py next <work_dir>      after the upload: move to the next episode number, only if the Short really went up
"""
import json, os, re, sys

STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "state", "series.json")
ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
        "sixteen seventeen eighteen nineteen").split()
TENS = {2: "twenty", 3: "thirty", 4: "forty", 5: "fifty", 6: "sixty", 7: "seventy", 8: "eighty", 9: "ninety"}


def spoken(n):  # numbers as words, so the voice and the word-timed captions agree
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
    return str(n)


def load():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {}


def prepare(proj):
    s = load()
    if not s.get("episodes_on"):
        print("series: off")
        return
    n = int(s.get("next_episode", 1))
    mp, sp = os.path.join(proj, "metadata.json"), os.path.join(proj, "script.txt")
    meta = json.load(open(mp, encoding="utf-8"))
    lang = ""
    try:
        lang = json.load(open(os.path.join(os.environ.get("WORK", os.path.dirname(proj)), "topic.json"), encoding="utf-8")).get("language", "")
    except Exception:
        pass
    title = re.sub(r"\s*\|\s*Ep(isode)?\s*\d+\s*$", "", meta.get("title", "").strip())
    meta["title"] = (title + " | Ep %d" % n)[:100]
    meta["episode"] = n
    meta["watermark"] = s.get("watermark", "")
    line = "Episode %d of %s 🦃 Subscribe so you don't miss Episode %d!" % (n, s.get("watermark") or "Gerald the Turkey", n + 1)
    desc = meta.get("description", "").strip()
    if not desc.startswith("Episode "):
        meta["description"] = line + "\n\n" + desc
    json.dump(meta, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    script = open(sp, encoding="utf-8").read().strip()
    if not re.search(r"subscri", script[-80:], re.I):
        cta = "अगले episode के लिए subscribe करो!" if lang == "hi" else "Subscribe for episode %s!" % spoken(n + 1)
        script = script + " " + cta
        open(sp, "w", encoding="utf-8").write(script + "\n")
    print("series: Episode %d | %s | ends: %s" % (n, meta["title"], script[-60:]))


def advance(work):
    s = load()
    try:
        yt = json.load(open(os.path.join(work, "proj", "youtube_result.json"), encoding="utf-8"))
        meta = json.load(open(os.path.join(work, "proj", "metadata.json"), encoding="utf-8"))
    except Exception:
        print("series: no upload this run")
        return
    if s.get("episodes_on") and yt.get("status") == "uploaded" and meta.get("episode") == s.get("next_episode"):
        s["next_episode"] = int(s["next_episode"]) + 1
        json.dump(s, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        open(STATE, "a").write("\n")
        print("series: Episode %d is live; next is %d" % (meta["episode"], s["next_episode"]))
    else:
        print("series: number unchanged (upload status %s)" % yt.get("status"))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "prepare":
        prepare(sys.argv[2])
    elif len(sys.argv) == 3 and sys.argv[1] == "next":
        advance(sys.argv[2])
    else:
        sys.exit(__doc__)
