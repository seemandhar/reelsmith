#!/usr/bin/env python3
"""tts.py lines.json OUTDIR [--engine chatterbox|kokoro] [--exaggeration 0.6] [--cfg 0.4]
lines.json = ["beat 1 line", ...]  ->  OUTDIR/01.wav + 01.env.json (30 fps mouth envelope) ... + durations.json

Default engine: Chatterbox (natural, expressive, runs on the GPU), using the channel's fixed voice
(VOICE_REF below), so every episode sounds like the same narrator. It runs in its own env
(REELSMITH_TTS_PY, default <repo>/tts-env/bin/python); this script re-executes itself there.
Environment: REELSMITH_VOICE_REF (a 10-20 s clean WAV of the narrator voice; optional),
REELSMITH_ASR_URL (OpenAI-style /v1/audio/transcriptions endpoint for the take check; optional).
Fallback: --engine kokoro (am_michael), the skill's original voice, if Chatterbox fails.
"""
import json
import os
import subprocess
import sys

HERE = os.environ.get("REELSMITH_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TTS_PY = os.environ.get("REELSMITH_TTS_PY", f"{HERE}/tts-env/bin/python")
VOICE_REF = os.environ.get("REELSMITH_VOICE_REF", f"{HERE}/voice/narrator.wav")  # keep it fixed across episodes


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def envelope(samples, sr):
    import numpy as np
    hop = sr // 30
    r = np.array([np.sqrt((samples[j:j + hop] ** 2).mean()) for j in range(0, len(samples), hop)])
    return [round(float(v), 2) for v in np.clip(r / (np.percentile(r, 95) + 1e-9), 0, 1)]


def trim(x, sr, thresh=0.004, pad=0.15):
    """Cut leading/trailing silence so beats stay tight."""
    import numpy as np
    idx = np.where(np.abs(x) > thresh)[0]
    if not len(idx):
        return x
    a, b = max(0, idx[0] - int(pad * sr)), min(len(x), idx[-1] + int(pad * sr))
    return x[a:b]


ASR_URL = os.environ.get("REELSMITH_ASR_URL", "")   # e.g. http://127.0.0.1:8000/v1/audio/transcriptions


def _words(t):
    import re
    return re.sub(r"[^a-z0-9 ]", " ", t.lower().replace("₹", " rupees ")).split()


def asr_score(path, text):
    """Word-match ratio between what the local ASR hears and the script (1.0 if ASR is down)."""
    import difflib
    import urllib.request
    import uuid
    if not ASR_URL:
        return 1.0, "(asr not configured)"
    b = uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.wav\"\r\n"
            f"Content-Type: audio/wav\r\n\r\n").encode() + open(path, "rb").read() + f"\r\n--{b}--\r\n".encode()
    try:
        req = urllib.request.Request(ASR_URL, body, {"Content-Type": f"multipart/form-data; boundary={b}"})
        heard = json.loads(urllib.request.urlopen(req, timeout=60).read()).get("text") or ""
    except Exception:
        return 1.0, "(asr unavailable)"
    return difflib.SequenceMatcher(None, _words(text), _words(heard)).ratio(), heard


def chatterbox(lines, out):
    if os.path.realpath(sys.executable) != os.path.realpath(TTS_PY):
        sys.exit(subprocess.call([TTS_PY, *sys.argv]))
    import numpy as np
    import soundfile as sf
    import torch
    from chatterbox.tts import ChatterboxTTS
    ex, cfg = float(arg("--exaggeration", "0.6")), float(arg("--cfg", "0.4"))
    model = ChatterboxTTS.from_pretrained(device="cuda" if torch.cuda.is_available() else "cpu")
    ref = VOICE_REF if os.path.exists(VOICE_REF) else None
    durs = []
    for i, text in enumerate(lines, 1):
        best = None
        for attempt in range(4):           # regenerate slurred/dropped words, keep the best take
            torch.manual_seed(1000 + i + 97 * attempt)
            wav = model.generate(text, audio_prompt_path=ref, exaggeration=ex, cfg_weight=cfg)
            x = trim(wav.squeeze(0).cpu().numpy().astype("float32"), model.sr)
            path = os.path.join(out, f"{i:02d}.wav")
            sf.write(path, x, model.sr)
            score, heard = asr_score(path, text)
            if best is None or score > best[0]:
                best = (score, x, heard)
            if score >= 0.92:
                break
            print(f"line {i} take {attempt + 1}: match {score:.2f} heard: {heard!r}", file=sys.stderr)
        score, x, heard = best
        sf.write(os.path.join(out, f"{i:02d}.wav"), x, model.sr)
        if score < 0.92:
            print(f"WARNING line {i}: best match only {score:.2f}; heard {heard!r}. "
                  f"Consider rewording or respelling the line.", file=sys.stderr)
        durs.append(round(len(x) / model.sr, 3))
        json.dump(envelope(x, model.sr), open(os.path.join(out, f"{i:02d}.env.json"), "w"))
    return durs


def kokoro(lines, out):
    import urllib.request
    import soundfile as sf
    from kokoro_onnx import Kokoro
    vdir = os.path.expanduser("~/voices")
    base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        p = os.path.join(vdir, f)
        if not os.path.exists(p):
            os.makedirs(vdir, exist_ok=True)
            urllib.request.urlretrieve(base + f, p + ".part"); os.replace(p + ".part", p)
    k = Kokoro(os.path.join(vdir, "kokoro-v1.0.onnx"), os.path.join(vdir, "voices-v1.0.bin"))
    voice, lang, speed = arg("--voice", "am_michael"), arg("--lang", "en-us"), float(arg("--speed", "1.05"))
    durs = []
    for i, text in enumerate(lines, 1):
        x, sr = k.create(text, voice=voice, speed=speed, lang=lang)
        sf.write(os.path.join(out, f"{i:02d}.wav"), x, sr)
        durs.append(round(len(x) / sr, 3))
        json.dump(envelope(x, sr), open(os.path.join(out, f"{i:02d}.env.json"), "w"))
    return durs


def main():
    lines, out = json.load(open(sys.argv[1])), sys.argv[2]
    os.makedirs(out, exist_ok=True)
    engine = arg("--engine", "chatterbox")
    durs = chatterbox(lines, out) if engine == "chatterbox" else kokoro(lines, out)
    json.dump(durs, open(os.path.join(out, "durations.json"), "w"))
    print(durs)


if __name__ == "__main__":
    main()
