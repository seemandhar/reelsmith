#!/usr/bin/env python3
"""reelsmith: an autonomous "What if…" Reels channel.

Claude Code (headless) writes, voices, animates and renders each reel with the what-if-reels skill;
this script keeps a queue of finished reels topped up and publishes one per run.

  python3 reelsmith.py tick       # post the oldest ready reel, then refill the queue (run on a timer)
  python3 reelsmith.py make [N]   # make N reels now (default 1)
  python3 reelsmith.py post       # publish every ready reel now
  python3 reelsmith.py status     # show the queue and the last posts
  python3 reelsmith.py topical BRIEF.txt [...]   # make news reels from briefs and post them first
"""
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import time
import tomllib
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REELS = HERE / "reels"
HISTORY = HERE / "history.jsonl"
LOG = HERE / "logs" / "reelsmith.log"


# ---------------------------------------------------------------- config

def load_config():
    f = HERE / "config.toml"
    if not f.exists():
        f = HERE / "config.example.toml"
    return tomllib.loads(f.read_text())


CFG = load_config()


def cfg(section, key, default=None):
    env = os.environ.get(f"REELSMITH_{key.upper()}")
    if env is not None:
        return type(default)(env) if isinstance(default, (int, float)) else env
    node = CFG
    for part in section.split("."):
        node = node.get(part, {})
    return node.get(key, default)


HANDLE = cfg("channel", "handle", "@your_channel")
SERIES = cfg("channel", "series", "What If…")
LANGUAGE = cfg("channel", "language", "English")
MODEL = cfg("make", "model", "claude-fable-5-2")
BUFFER = cfg("make", "buffer", 3)
REEL_TIMEOUT_S = cfg("make", "timeout_min", 80) * 60
IDEAS = HERE / cfg("make", "ideas", "prompts/ideas.md")
CAPTIONS = HERE / cfg("make", "captions", "prompts/captions.md")
CHROME = cfg("make", "chrome", "google-chrome")
BACKEND = cfg("post", "backend", "manual")

DAY = datetime.now().strftime("%Y-%m-%d")
DAYDIR = REELS / DAY
TMUX = "reels-" + DAY.replace("-", "")


def log(msg):
    line = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    print(line, flush=True)
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a") as f:
        f.write(line + "\n")


def notify(text):
    url = cfg("notify", "url", "")
    if not url:
        return
    try:
        urllib.request.urlopen(urllib.request.Request(url, text[:900].encode()), timeout=15).read()
    except Exception as e:
        log(f"notify failed: {e}")


def history():
    if not HISTORY.exists():
        return []
    return [json.loads(l) for l in HISTORY.read_text().splitlines() if l.strip()]


def locked(name):
    f = open(HERE / f".{name}.lock", "w")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return f
    except OSError:
        return None


# ---------------------------------------------------------------- make

def make_prompt(n, past, brief=None):
    used = "\n".join(f"- #{h.get('episode')} ({h.get('date', 'today')}): idea #{h.get('idea_no')}, "
                     f"skill bank #{h.get('bank_no')} [{h.get('lane')}] {h.get('hook')}" for h in past) \
        or "- (none yet)"
    episode = max([h.get("episode") or 0 for h in past] + [0]) + 1
    last_lane = past[-1].get("lane") if past else None
    out = DAYDIR / str(n)
    ideas_rule = f"""- IDEAS: the main idea bank is {IDEAS} (premises, each with its twist). The skill's own idea
  bank is a second source. Every reel already made or posted is listed below: never repeat one of
  those premises (or a near-copy), and use a different lane from the newest one ({last_lane}).
  You may sharpen an idea's story or twist, or pitch a better idea of your own, when it scores
  higher on the skill's criteria (Personal, Visual, Absurd-but-plausible, Real anchor) and passes
  every guardrail.
  Already made or posted:
{used}""" if not brief else f"""- TOPICAL: this reel is about current news, not the idea bank. Set "idea_no": null,
  "bank_no": null, "lane": "news". Brief:
{brief}"""
    return f"""You are making reel {n} of today ({DAY}) for the Instagram channel {HANDLE}.
Nobody is watching: work unattended, never wait for approval, and finish the whole reel.

Use the what-if-reels skill (.claude/skills/what-if-reels/SKILL.md) and follow it end to end,
with these overrides for this automated pipeline:
{ideas_rule}
- Work only inside {out}/ (create it). The skill's scripts are already written and tested in
  {HERE}/tools/ (rig.js, render.py, tts.py, audio.py): copy them into {out}/ instead of
  rewriting them, and do not override the #cap span styles. ffmpeg/ffprobe are on PATH and the
  Chrome binary is $CHROME.
- Voice: {LANGUAGE}, via tools/tts.py defaults. Write the spoken lines for the ear. Keep the cast
  and palette.
- This is episode "{SERIES} #{episode}".
- Do the beat-2 fact search, and the still check (section 6), fixing problems before the full render.
- CAPTION: write it by {CAPTIONS} exactly; the channel handle is {HANDLE} and the footer
  reads "{SERIES} #{episode} · Source: …".
- Deliver by writing these files in {out}/:
    reel.mp4   (final, 1080x1920, with audio; audio.py must print "audio ok")
    cover.png  (hook frame, character in shock pose)
    post.json  {{"episode": {episode}, "idea_no": <number or null>, "bank_no": <number or null>,
                 "lane": "<lane>", "hook": "<on-screen hook>", "caption": "<the full caption>",
                 "alt_hooks": ["...", "..."], "source_url": "<beat-2 source>",
                 "next_ideas": ["...", "...", "..."]}}
- Write post.json last, only after reel.mp4 passed the audio check. Then print REEL_DONE and stop.
"""


def ffprobe():
    return shutil.which("ffprobe") or str(HERE / "bin" / "ffprobe")


def reel_ok(d):
    p = d / "reel.mp4"
    if not (p.exists() and (d / "post.json").exists()):
        return False, "missing reel.mp4 or post.json"
    try:
        json.loads((d / "post.json").read_text())
        r = subprocess.run([ffprobe(), "-v", "error", "-show_entries",
                            "stream=codec_type,width,height:format=duration", "-of", "json", str(p)],
                           capture_output=True, text=True, timeout=60)
        info = json.loads(r.stdout)
    except Exception as e:
        return False, f"unreadable: {e!r}"
    kinds = {s["codec_type"] for s in info.get("streams", [])}
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    dur = float(info.get("format", {}).get("duration", 0))
    if "audio" not in kinds:
        return False, "no audio track"
    if (v.get("width"), v.get("height")) != (1080, 1920):
        return False, f"size {v.get('width')}x{v.get('height')}"
    if not 10 <= dur <= 90:
        return False, f"duration {dur:.1f}s"
    return True, f"{dur:.1f}s"


def tmux(*args):
    return subprocess.run(["tmux", *args], capture_output=True, text=True)


def make_one(n, brief=None):
    """Run one headless Claude Code session in a tmux window (watch: tmux attach -t reels-YYYYMMDD)."""
    d = DAYDIR / str(n)
    ok, why = reel_ok(d)
    if ok:
        log(f"reel {n}: already made ({why})")
        return True
    d.mkdir(parents=True, exist_ok=True)
    (d / "prompt.txt").write_text(make_prompt(n, history() + unposted_meta(), brief))
    done = d / ".exit"
    done.unlink(missing_ok=True)
    path = f"{HERE}/bin:{os.environ.get('PATH', '/usr/bin:/bin')}"
    cmd = (f"cd {HERE} && export PATH='{path}' CHROME='{CHROME}'; "
           f"claude -p --model {MODEL} --dangerously-skip-permissions "
           f"--output-format stream-json --verbose \"$(cat {d}/prompt.txt)\" "
           f"| tee {d}/session.jsonl | {sys.executable} {HERE}/show.py; "
           f"echo $? > {done}; echo '--- reel {n} finished; window kept 12 h for review ---'; exec sleep 43200")
    if tmux("has-session", "-t", TMUX).returncode != 0:
        tmux("new-session", "-d", "-s", TMUX, "-n", f"reel{n}", "-x", "220", "-y", "50", cmd)
    else:
        tmux("new-window", "-t", TMUX, "-n", f"reel{n}", cmd)
    log(f"reel {n}: claude ({MODEL}) started in tmux {TMUX}:reel{n}")
    t0 = time.time()
    while time.time() - t0 < REEL_TIMEOUT_S and not done.exists():
        time.sleep(20)
    if not done.exists():
        log(f"reel {n}: timed out; killing window")
        tmux("kill-window", "-t", f"{TMUX}:reel{n}")
    ok, why = reel_ok(d)
    log(f"reel {n}: {'OK ' + why if ok else 'FAILED: ' + why} ({(time.time() - t0) / 60:.0f} min)")
    return ok


def unposted_meta():
    out = []
    for f in sorted(REELS.glob("2*/*/post.json")):
        if (f.parent / "posted.json").exists():
            continue
        try:
            out.append({"date": f.parent.parent.name, **json.loads(f.read_text())})
        except ValueError:
            pass
    return out


def next_slot():
    DAYDIR.mkdir(parents=True, exist_ok=True)
    used = [int(p.name) for p in DAYDIR.iterdir() if p.is_dir() and p.name.isdigit()]
    return max(used + [0]) + 1


def queued():
    dirs = sorted(p.parent for p in REELS.glob("2*/*/post.json"))
    return [d for d in dirs if not (d / "posted.json").exists()
            or not json.loads((d / "posted.json").read_text()).get("posted")]


def ready():
    return [d for d in queued() if reel_ok(d)[0]]


# ---------------------------------------------------------------- post backends

def http_json(url, data=None, method=None, timeout=60):
    body, headers = None, {}
    if data is not None:
        body, headers = json.dumps(data).encode(), {"Content-Type": "application/json"}
    req = urllib.request.Request(url, body, headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read() or b"{}")


def post_manual(d, meta):
    print(f"\n--- ready to upload: {d}/reel.mp4 (cover: {d}/cover.png)\n{meta['caption']}\n")
    return {"posted": False, "url": None, "note": "manual backend: upload it yourself, then run "
                                                   f"`reelsmith.py mark {d.parent.name}/{d.name} <url>`"}


def post_graph(d, meta):
    """Instagram Graph API: create a REELS container from a public video URL, wait, publish."""
    uid = cfg("post.graph", "ig_user_id", "")
    token = os.environ.get(cfg("post.graph", "access_token_env", "IG_ACCESS_TOKEN"), "")
    base = cfg("post.graph", "public_base_url", "").rstrip("/")
    api = f"https://graph.facebook.com/{cfg('post.graph', 'api_version', 'v21.0')}"
    if not (uid and token and base):
        return {"posted": False, "url": None, "note": "graph backend needs ig_user_id, token and public_base_url"}
    rel = f"{d.parent.name}/{d.name}"
    q = {"media_type": "REELS", "video_url": f"{base}/{rel}/reel.mp4", "caption": meta["caption"],
         "share_to_feed": "true", "access_token": token}
    if (d / "cover.png").exists():
        q["cover_url"] = f"{base}/{rel}/cover.png"
    cid = http_json(f"{api}/{uid}/media?" + urllib.parse.urlencode(q), method="POST")["id"]
    for _ in range(60):
        st = http_json(f"{api}/{cid}?fields=status_code&access_token={token}").get("status_code")
        if st == "FINISHED":
            break
        if st == "ERROR":
            return {"posted": False, "url": None, "note": "Instagram could not process the video"}
        time.sleep(10)
    mid = http_json(f"{api}/{uid}/media_publish?" + urllib.parse.urlencode(
        {"creation_id": cid, "access_token": token}), method="POST")["id"]
    link = http_json(f"{api}/{mid}?fields=permalink&access_token={token}").get("permalink")
    return {"posted": True, "url": link, "note": "graph api"}


def post_webhook(d, meta):
    url = cfg("post.webhook", "url", "")
    if not url:
        return {"posted": False, "url": None, "note": "webhook backend needs post.webhook.url"}
    payload = {"video": str(d / "reel.mp4"), "cover": str(d / "cover.png"), "caption": meta["caption"],
               "hook": meta.get("hook"), "episode": meta.get("episode"), "handle": HANDLE,
               "instructions": (HERE / "prompts" / "post.md").read_text()}
    res = http_json(url, payload, timeout=cfg("post.webhook", "timeout_min", 40) * 60)
    return {"posted": bool(res.get("posted")), "url": res.get("url"), "note": res.get("note", "webhook")}


BACKENDS = {"manual": post_manual, "graph": post_graph, "webhook": post_webhook}


def record(d, meta, res):
    (d / "posted.json").write_text(json.dumps(res, indent=1))
    with HISTORY.open("a") as f:
        f.write(json.dumps({"date": d.parent.name, "dir": str(d.relative_to(HERE)), "episode": meta.get("episode"),
                            "idea_no": meta.get("idea_no"), "bank_no": meta.get("bank_no"),
                            "lane": meta.get("lane"), "hook": meta.get("hook"), "posted": res.get("posted"),
                            "url": res.get("url"), "note": res.get("note"),
                            "posted_at": datetime.now().isoformat(timespec="seconds")},
                           ensure_ascii=False) + "\n")


def post_one(d):
    meta = json.loads((d / "post.json").read_text())
    try:
        res = BACKENDS[BACKEND](d, meta)
    except Exception as e:
        res = {"posted": False, "url": None, "note": f"{BACKEND} error: {e!r}"}
    if BACKEND != "manual":
        record(d, meta, res)
    log(f"post {d.parent.name}/{d.name}: {res}")
    if BACKEND != "manual" and not res.get("posted"):
        notify(f"reelsmith: posting #{meta.get('episode')} failed: {res.get('note')}")
    return res


# ---------------------------------------------------------------- commands

def cmd_tick():
    lk = locked("post")
    if lk:
        q = ready()
        if q:
            post_one(q[0])
        else:
            log("tick: nothing ready to post")
        lk.close()
    mk = locked("make")
    if not mk:
        log("tick: a make is already running")
        return
    tries = 0
    while len(ready()) < BUFFER and tries < BUFFER + 1:
        tries += 1
        n = next_slot()
        if not make_one(n) and not make_one(n):
            notify(f"reelsmith: making reel {DAY}/{n} failed twice. Log: {LOG}")
            break
    mk.close()


def cmd_make(count=1):
    made = 0
    for _ in range(count):
        n = next_slot()
        made += bool(make_one(n) or make_one(n))
    log(f"made {made}/{count}")


def cmd_post():
    for i, d in enumerate(ready()):
        if i:
            time.sleep(cfg("post", "gap_min", 2) * 60)
        post_one(d)


def cmd_mark(rel, url):
    d = REELS / rel
    record(d, json.loads((d / "post.json").read_text()), {"posted": True, "url": url, "note": "marked by hand"})
    log(f"marked {rel} as posted: {url}")


def cmd_status():
    q = ready()
    print(f"backend: {BACKEND}   buffer: {BUFFER}   ready: {len(q)}")
    for d in q:
        m = json.loads((d / "post.json").read_text())
        print(f"  {d.parent.name}/{d.name}  #{m.get('episode')}  {m.get('hook')}")
    print("last posts:")
    for h in history()[-5:]:
        print(f"  #{h.get('episode')}  {h.get('hook')}  {h.get('url') or h.get('note')}")


def cmd_topical(files):
    made = []
    for f in files:
        n = next_slot()
        brief = Path(f).read_text()
        if make_one(n, brief) or make_one(n, brief):
            made.append(DAYDIR / str(n))
    while not (lk := locked("post")):
        time.sleep(30)
    for i, d in enumerate(made):
        if i:
            time.sleep(300)
        post_one(d)
    lk.close()


def main():
    a = sys.argv[1:] or ["tick"]
    if a[0] == "tick":
        cmd_tick()
    elif a[0] == "make":
        cmd_make(int(a[1]) if len(a) > 1 else 1)
    elif a[0] == "post":
        cmd_post()
    elif a[0] == "mark" and len(a) == 3:
        cmd_mark(a[1], a[2])
    elif a[0] == "status":
        cmd_status()
    elif a[0] == "topical" and len(a) > 1:
        cmd_topical(a[1:])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
