#!/usr/bin/env python3
"""audio.py VIDEO.mp4 plan.json OUT.mp4  |  audio.py --env vo/01.wav  (prints a 30 fps mouth envelope)
Builds voice + SFX + music bed, ducks music under voice, muxes at -14 LUFS, and verifies the result is audible."""
import sys, json, subprocess, os
import numpy as np, soundfile as sf

SR = 44100
rng = np.random.default_rng(7)

def load(path):
    x, sr = sf.read(path, dtype="float32")
    if x.ndim > 1: x = x.mean(axis=1)
    if sr != SR: x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x).astype("float32")
    return x

def env_curve(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)

def sfx(name):
    if name == "whoosh":
        n = int(.35 * SR); x = np.convolve(rng.standard_normal(n), np.ones(40) / 40, "same")
        x = x * np.sin(np.linspace(0, np.pi, n)) ** 2; return x / abs(x).max() * .5
    if name == "pop":
        n = int(.09 * SR); f = np.linspace(500, 1300, n); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_curve(n, .003, .03) * .6
    if name == "impact":
        n = int(.5 * SR); f = np.linspace(110, 38, n)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_curve(n, .002, .14); x[:300] += rng.standard_normal(300) * .4; return x * .9
    if name == "ding":
        n = int(.6 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 1318 * t) + .5 * np.sin(2 * np.pi * 1976 * t)) * env_curve(n, .002, .16) * .35
    if name == "tick":
        n = int(.02 * SR); return rng.standard_normal(n) * env_curve(n, .0005, .004) * .5
    raise SystemExit(f"unknown sfx {name}")

def music(total, bpm=104):
    n = int(total * SR); out = np.zeros(n); beat = 60 / bpm
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [261.63, 329.63, 392.0], [196.0, 246.94, 293.66]]
    def add(sig, at):
        i = int(at * SR)
        if i < n: out[i:i + len(sig)] += sig[: n - i]
    def pluck(f, d=.35):
        m = int(d * SR); t = np.arange(m) / SR
        return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * env_curve(m, .004, .11) * .22
    def kick():
        m = int(.18 * SR); f = np.linspace(120, 45, m); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_curve(m, .002, .06) * .5
    def hat():
        m = int(.04 * SR); x = rng.standard_normal(m); return (x - np.convolve(x, np.ones(8) / 8, "same")) * env_curve(m, .001, .01) * .08
    step, i = beat / 2, 0
    while i * step < total:
        ch = chords[(i // 8) % 4]; add(pluck(ch[[0, 1, 2, 1, 2, 1, 0, 2][i % 8]] * 2), i * step)
        if i % 8 == 0: add(pluck(ch[0] / 2, .9) * 1.4, i * step)
        if i % 4 == 0: add(kick(), i * step)
        if i % 2 == 1: add(hat(), i * step)
        i += 1
    fade = int(.4 * SR); out[-fade:] *= np.linspace(1, 0, fade); return out

def mouth_env(path, fps=30):
    x = load(path); hop = SR // fps
    r = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x), hop)])
    return [round(float(v), 2) for v in np.clip(r / (np.percentile(r, 95) + 1e-9), 0, 1)]

def main():
    if sys.argv[1] == "--env": print(json.dumps(mouth_env(sys.argv[2]))); return
    video, plan, out = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3]
    total = sum(b["dur"] for b in plan["beats"]); n = int(total * SR)
    vo, fx, t0 = np.zeros(n), np.zeros(n), 0.0
    def put(buf, sig, at):
        i = int(at * SR)
        if 0 <= i < n: buf[i:i + len(sig)] += sig[: n - i]
    for b in plan["beats"]:
        if b.get("vo"):
            v = load(b["vo"]); at = t0 + b.get("vo_at", .1)
            if at + len(v) / SR > t0 + b["dur"] + .05: sys.exit(f"voice {b['vo']} is longer than its beat ({b['dur']} s)")
            put(vo, v, at)
        for name, at in b.get("sfx", []): put(fx, sfx(name), t0 + at)
        if t0 > 0: put(fx, sfx("whoosh"), t0 - .12)
        t0 += b["dur"]
    m = plan.get("music", "auto")
    mus = music(total) if m == "auto" else (np.resize(load(m), n) if m else np.zeros(n))
    win = int(.25 * SR); level = np.convolve(np.abs(vo), np.ones(win) / win, "same")
    duck = 1 - .7 * np.clip(level / (level.max() + 1e-9) * 6, 0, 1) if vo.any() else 1
    mix = vo / (abs(vo).max() + 1e-9) * .9 + fx * .55 + mus * (.9 if not vo.any() else .55) * duck
    mix = np.tanh(mix * 1.1) * .95
    if abs(mix).max() < 1e-4: sys.exit("mix is silent: refusing to write a silent reel")
    sf.write("mix.wav", mix.astype("float32"), SR)
    tmp = out[:-4] + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", "mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", tmp], check=True)
    os.replace(tmp, out)
    p = subprocess.run(["ffmpeg", "-i", out, "-af", "volumedetect", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    mean = [l for l in p.splitlines() if "mean_volume" in l]
    if not mean or float(mean[0].split("mean_volume:")[1].split()[0]) < -45: sys.exit("audio check failed: " + str(mean))
    print("audio ok:", mean[0].split("]")[-1].strip())

if __name__ == "__main__":
    main()
