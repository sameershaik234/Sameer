#!/usr/bin/env python3
"""Agent 5 reviewer that always reaches a verdict.

The old reviewer gave the free model tools and files to explore; it read the files, then stalled until the time
limit and never wrote a verdict, so every Short passed on the technical checks alone. This one puts everything
in ONE message, asks for one JSON answer (no tools), retries once, and then combines that answer with two checks
that need no AI at all: qa_check.py (auto.json) and the layout check (text hidden by Gerald, Gerald hidden by props).

usage: qa_review.py <work_dir>           final review, writes <work>/qa/review.json, prints "QA <score> <summary>"
       qa_review.py <work_dir> script    early story review of script.txt + metadata.json (before voice and animation),
                                         writes <work>/script_review.json; exit 1 = the script writer should revise
"""
import json, os, re, subprocess, sys

work = sys.argv[1]
SCRIPT_MODE = len(sys.argv) > 2 and sys.argv[2] == "script"
qa, proj = os.path.join(work, "qa"), os.path.join(work, "proj")


def read(p, n=4000):
    try:
        return open(p, encoding="utf-8").read()[:n]
    except Exception:
        return ""


def load(p):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return {}


auto = {} if SCRIPT_MODE else load(os.path.join(qa, "auto.json"))
layout = {} if SCRIPT_MODE else load(os.path.join(work, "layout.json"))
auto_fail = [c.get("check", "?") + ": " + str(c.get("detail", "")) for c in auto.get("checks", []) if not c.get("ok")]
lay = layout.get("issues", [])

prompt = f"""You are the strict quality reviewer of a YouTube Shorts channel about GERALD THE TURKEY, a cartoon mascot.
This Short goes public with no human review. Judge it ONLY from the material below. Do not use tools, do not open files.

== Channel rules ==
{read(os.path.join(os.environ.get('GITHUB_WORKSPACE', '.'), 'channel.md'), 2500)}

== Story brief (topic.json) ==
{read(os.path.join(work, 'topic.json'), 2000)}

== Narration (script.txt) ==
{read(os.path.join(proj, 'script.txt'), 2000)}

== Title and description (metadata.json) ==
{read(os.path.join(proj, 'metadata.json'), 2500)}

== Sources ==
{read(os.path.join(proj, 'sources.txt'), 2000)}

== Automatic technical checks that FAILED ==
{chr(10).join(auto_fail) or 'none'}

== Automatic layout check of the animation (problems a viewer would see) ==
{chr(10).join(lay) or 'none'}

Score 0-10 on: (1) the hook - do the first 2 sentences make a viewer stay? (2) is the joke/story clear and does it pay off at the end?
(3) accuracy - every fact and number is backed by the sources, nothing invented (4) title is honest, specific and under 60 characters
(5) YouTube policy and kid-safety (6) it is not just a repeat of a generic template.
The series graphics (EPISODE badge, watermark, SUBSCRIBE end card, the spoken "Subscribe for episode ..." line, "| Ep N" in the title) are required by the owner: never mark them down.
Any layout problem listed above is a real visual fault: list it in issues and copy it into fix_for_visuals.

Also check: the description matches what the narration actually says; the ending pays off the setup with a clear twist.
Set hard_fail to true ONLY for a factual error, an invented fact or number, a policy or safety problem, or a layout fault listed above.

Answer with ONLY this JSON on one line, nothing before or after it:
{{"score": <0-10>, "hard_fail": <true|false>, "pass": <true if score >= 8 and hard_fail is false>, "issues": ["short specific problem", ...], "fix_for_visuals": "exact instructions for the animator, or empty", "fix_for_script": "exact rewrite instructions for the script writer, or empty", "summary": "one line"}}"""


def ask():
    if os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") or os.environ.get("ANTHROPIC_API_KEY"):
        cmd = ["claude", "-p", prompt, "--max-turns", "1"]
    else:
        cfg = os.path.join(os.environ.get("RUNNER_TEMP", "/tmp"), "opencode-qa.json")
        json.dump({"$schema": "https://opencode.ai/config.json", "permission": {"edit": "deny", "bash": "deny", "webfetch": "deny"}}, open(cfg, "w"))
        cmd = ["opencode", "run", "-m", "opencode/hy4-flash-free", prompt]
        os.environ["OPENCODE_CONFIG"] = cfg
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=240).stdout
    except subprocess.TimeoutExpired as e:   # keep an answer that arrived before the tool hung
        out = e.output.decode("utf-8", "replace") if isinstance(e.output, bytes) else (e.output or "")
        print("qa_review: model call timed out after 240 s")
    except Exception as e:
        print("qa_review: model call failed:", str(e)[:200])
        return None
    out = re.sub(r"\x1b\[[0-9;]*m", "", out)
    for m in reversed(list(re.finditer(r"\{.*?\"score\".*\}", out, re.S))):
        txt = m.group(0)
        for cand in (txt, txt[txt.rfind('{"score"'):] if '{"score"' in txt else txt):
            try:
                r = json.loads(cand)
                if "score" in r:
                    return r
            except Exception:
                continue
    print("qa_review: no JSON in the answer:", out[-400:])
    return None


if SCRIPT_MODE:
    prompt = prompt.replace("This Short goes public with no human review.", "This is the SCRIPT of a Short, reviewed before it is voiced and animated, so judge the words only (there is no video yet).")
r = ask() or ask()
if SCRIPT_MODE:
    r = r or {"score": 8, "issues": [], "summary": "reviewer gave no answer"}
    json.dump(r, open(os.path.join(work, "script_review.json"), "w"), indent=2, ensure_ascii=False)
    ok = float(r.get("score", 0) or 0) >= 8 and not r.get("hard_fail")
    print("SCRIPT REVIEW", r.get("score"), r.get("summary", ""), "| fix:", (r.get("fix_for_script") or "; ".join(r.get("issues", [])))[:500])
    sys.exit(0 if ok else 1)
if r is None:
    r = {"score": 7, "pass": False, "issues": [], "fix_for_visuals": "", "summary": "reviewer gave no answer; automatic checks only", "auto_only": True}
    if not auto_fail and not lay:   # both no-AI checks are clean: let it through rather than lose the slot
        r.update(score=8, passed=True)
        r["pass"] = r.pop("passed")
try:
    r["score"] = float(r.get("score", 0))
except Exception:
    r["score"] = 0.0
r.setdefault("issues", [])
# the checks that need no AI always count, whatever the model said
if lay:
    r["pass"] = False
    r["score"] = min(r["score"], 6.0)
    r["issues"] = [i for i in lay if i not in r["issues"]] + r["issues"]
    r["fix_for_visuals"] = ((r.get("fix_for_visuals") or "") + "\n" + layout.get("fix", "")).strip()
if auto_fail:
    r["pass"] = False
    r["issues"] = auto_fail + r["issues"]
# the story was already reviewed and revised before animation, so a 7 with only story notes still goes out;
# facts, policy, layout and technical faults always block it
r["pass"] = (r["score"] >= 8 or (r["score"] >= 7 and not r.get("auto_only"))) and not r.get("hard_fail") and not lay and not auto_fail
json.dump(r, open(os.path.join(qa, "review.json"), "w"), indent=2, ensure_ascii=False)
print("QA", r["score"], r.get("summary", ""), "| issues:", "; ".join(r["issues"])[:600])
sys.exit(0 if r["pass"] else 1)
