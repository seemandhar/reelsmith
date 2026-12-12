---
name: "what-if-reels"
description: "Use when the user wants follower-growth Reels/Shorts that open with a \"What if…\" hook: picks or researches an idea, writes the story, renders animated original characters with voice and sound."
---

# What-If Reels: idea → story → animated characters → post-ready MP4

Every reel opens with **"What if…"** and follows a short story starring a recurring cast of original cartoon characters. The goal is followers: hook in 1.5 s, hold for 30 s, loop back to the start, and end on a comment question.

The pipeline runs on headless Chrome (set `CHROME`, default `google-chrome`) + Python Playwright + ffmpeg, with the fonts **Anton** (hooks), **Archivo Black** (captions) and **DM Sans** (small text). A 3 s beat renders in about 9 s. Sound is tested too: a natural, expressive AI voiceover (Chatterbox on the GPU, checked word by word with local speech recognition; Kokoro as fallback and for Hindi), generated effects and an original music bed. **Every reel ships with audio.**

## Workflow (use the task list)
1. Pick an idea (from the bank below, or fresh research) → 2. write the beat sheet → 3. generate the voice (it sets each beat's length) → 4. build beat pages → 5. check stills → 6. render, concat, add sound with `audio.py` → 7. deliver the MP4, cover and post copy.
When asked for a batch (e.g. "5 reels"), pick or research all the premises first, then produce each reel end to end.

## 1. Ideas
**From the bank:** if the user names a number or lane, use it. Otherwise pick an unused idea from a lane not used in the last reel.
**Fresh research:** run 4–6 `WebSearch` calls, sent together, covering recent AI oddities, science breakthroughs, money and market news, India trends, and the user's niche. Fetch the 2–3 best pages to get specifics.

Score each premise from 1 to 5 on four criteria and keep the top 3:
**Personal** (about "you"), **Visual** (easy to draw), **Absurd but plausible**, **Real anchor** (a real fact you can cite for beat 2).
For every premise, run at least one search for the beat-2 fact, even ones from the bank.

## 2. Content lanes and guardrails (these keep the channel safe to grow)
- **Real public figures:** no reels about a real person's personal life (marriage, relationships, family, health). No invented quotes, and never draw a real person or a caricature of one. When a user's premise names a person's business or public role, move the premise to the company or market level ("What if NVIDIA stopped selling GPUs?", not the CEO). Say so in one line.
- **Religion and mythology:** be respectful, and frame around wisdom, teaching or engineering ("What if Krishna's Gita coached an exam-stressed student?"). Never mock, never compare faiths, and never make it political. Draw deities only as **symbols**: flute, peacock feather, chariot wheel, conch, lotus, golden light. Never use the blob rig for them. Use a reverent palette: saffron `#FF9933`, deep blue `#1E3A8A`, gold `#FFD43B`. Epic heroes and folk characters (Arjuna, Vikram–Betaal, Chanakya) may appear as symbols or as respectfully styled silhouettes.
- **Money and markets:** these are scenarios, not advice. End the caption with "Not financial advice." Any figure (returns, crash sizes) must be computed or sourced.
- **Health and science:** speculation must be labelled as such, and no remedies or treatment claims.
- **Always:** no real brands' logos or UI, no copyrighted characters or music, and no invented facts.

## 3. Story: the What-If beat sheet (~30 s; 20–45 s allowed)
| # | Time | Beat | Template |
|---|---|---|---|
| 1 | 0–2 s | **Hook** | "What if [everyday thing] could [absurd ability]?" Text slams in; a character is mid-reaction from frame 1 |
| 2 | 2–6 s | **Ground it** | "Sounds crazy. But [real, sourced fact]." |
| 3 | 6–11 s | **Escalate 1** | "First…" a small, fun consequence |
| 4 | 11–16 s | **Escalate 2** | "Then…" a bigger one that affects society |
| 5 | 16–21 s | **Escalate 3** | "And then…" an absurd one |
| 6 | 21–26 s | **Twist** | "But here's what nobody thinks about…" the ironic turn |
| 7 | 26–30 s | **Loop + comment bait** | "So… would YOU [do it]?", which flows back into "What if…" |

Hook rules: at most 10 words, a concrete noun, about "you", and India-relatable where possible (₹, chai, UPI, local trains, board exams, IPL).
One idea per beat, at most 12 words on screen, and a new visual every 1.5–3 s. Write 3 alternative hooks and use the strongest; list the other two in the delivery notes for A/B tests.
Show the beat sheet (beat, time, line, visual) before rendering. Skip that wait if the user is unattended.

## 4. The cast (original characters; keep them consistent across reels so viewers recognise the series)
In `character(id, opts)`:
- **Bloop**: host, curious and over-reacts. `{color:'#FFB020', belly:'#FFE3A3', accessory:'antenna'}`
- **Boss**: corporate, greedy and smug. `{color:'#7C5CFF', belly:'#CFC2FF', accessory:'tie'}`
- **Glitch**: the AI, deadpan and literal. `{color:'#22C7B8', belly:'#B8F2EC', accessory:'glasses'}`
- **Nana**: the everyday person, sceptical. `{color:'#FF7A9A', belly:'#FFD6E0', accessory:'hat'}`

Emotions: `happy shock sad smug angry neutral`. Arms: `down up wave point shrug`. Also `jump` (0→1 hop with squash and stretch), `talk` (0–1 mouth flap), `look:[x,y]`, `tilt`, `flip`.
Acting rules: someone is always moving (idle bob and blinks come built in). Change emotion on the key word. The speaker talks and the listener reacts. Use a jump or shock on every reveal, and keep 1–2 characters per beat. For a crowd, repeat the rig at a small scale, giving each id a different name so they blink at different times.
Props (phones, ₹ notes, charts, buildings, robots, trains, chai cups) are flat SVG: two tones, rounded corners, the same palette. Use generic invented UI only.

## 5. Build each beat as an HTML page
Write `rig.js` and `render.py` (below) into the working directory. Each beat is `beatNN.html`, copied from the template, with its own `render(t)`, where t is seconds within the beat. Write the incoming transition at the start of each beat (whip: 0.2 s offset plus blur copies; pop: scale 0→1 with `E.outBack`; flash: a white overlay fading out over 0.15 s).
Scene vocabulary: hook slam + `camera` shake; split screen ("now" vs "2030"); a counter or ₹ ticker; a stock chart line drawing on and crashing; a map or city filling up; a crowd; chat bubbles; zoom-out reveal.

Beat template (tested):
```html
<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
html,body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#12101C}
#cam{position:absolute;inset:0;transform-origin:50% 45%}
#bg{position:absolute;inset:0;background:radial-gradient(circle at 50% 40%,#3B2A7A 0%,#12101C 70%)}
#hook{position:absolute;left:60px;right:140px;top:250px;font:112px/1.0 'Anton';color:#F5F5F0;text-transform:uppercase}
#cap{position:absolute;left:60px;right:140px;top:1360px;text-align:center;font:72px 'Archivo Black';color:#fff;-webkit-text-stroke:3px #000;paint-order:stroke}
svg{position:absolute;left:0;top:0}
</style></head><body>
<div id="cam"><div id="bg"></div><svg width="1080" height="1920" viewBox="0 0 1080 1920" id="stage"></svg><div id="hook"></div></div>
<div id="cap"></div>
<script src="rig.js"></script>
<script>
document.getElementById('stage').innerHTML = `<g id="props"></g>` + character('bloop',{color:'#FFB020',accessory:'antenna'});
const CAP = "What if you got paid for sleeping?".split(' ');
const ENV = [/* paste vo/01.env.json values here */], VO_AT = .1, VO_DUR = 1.92;  // from tts.py
window.render = t => {
  camera(document.getElementById('cam'), t, 3, {push:.06, shakeAt:.9});
  kinetic(document.getElementById('hook'), 'WHAT IF YOU GOT PAID FOR SLEEPING?', t, .1, {highlight:[3,4]});
  const enter = E.outBack(prog(t, 0, .6));
  pose('bloop', t, {x:540, y:lerp(2200,1000,enter), scale:1.25, emotion:t<.9?'smug':'shock',
    talk:ENV[Math.floor((t-VO_AT)*30)]||0, armL:t<.9?'down':'up', armR:t<.9?'wave':'up', jump:prog(t,.9,.5)});
  captions(document.getElementById('cap'), CAP, t, VO_AT, VO_AT + VO_DUR);
};
</script></body></html>
```
Layout: the hook or title goes at the top (y 220–700), characters in the middle (y 700–1300), captions at y about 1360. Keep everything inside **x 60–940, y 220–1480**, because the platform UI covers the rest.

### rig.js (write this file verbatim)
```js
const E={outExpo:x=>x>=1?1:1-Math.pow(2,-10*x),outBack:x=>{const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)},
 inOut:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,spring:x=>x>=1?1:1-Math.exp(-6*x)*Math.cos(12*x)};
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)), prog=(t,s,d)=>clamp((t-s)/d), lerp=(a,b,p)=>a+(b-a)*p;
const noise=(t,s=1)=>Math.sin(t*1.7+s)*.5+Math.sin(t*3.1+s*2.3)*.3+Math.sin(t*5.3+s*4.1)*.2;
function character(id,o={}){const c=o.color||'#FFB020',b=o.belly||'#FFE3A3';
 const acc={antenna:`<line x1="0" y1="-205" x2="0" y2="-265" stroke="#222" stroke-width="8"/><circle id="${id}-bulb" cx="0" cy="-272" r="16" fill="#FF4D2E"/>`,
  hat:`<rect x="-95" y="-235" width="190" height="22" rx="8" fill="#222"/><rect x="-60" y="-320" width="120" height="95" rx="10" fill="#222"/>`,
  glasses:`<g stroke="#222" stroke-width="9" fill="rgba(255,255,255,.25)"><circle cx="-48" cy="-95" r="38"/><circle cx="48" cy="-95" r="38"/><line x1="-10" y1="-95" x2="10" y2="-95"/></g>`,
  tie:`<path d="M0 -10 L-22 5 L0 110 L22 5 Z" fill="#E0344B"/>`}[o.accessory]||'';
 return `<g id="${id}"><g id="${id}-root"><ellipse id="${id}-shadow" cx="0" cy="185" rx="150" ry="22" fill="rgba(0,0,0,.28)"/>
 <g id="${id}-body"><path id="${id}-armL" fill="none" stroke="${c}" stroke-width="30" stroke-linecap="round"/>
 <path id="${id}-armR" fill="none" stroke="${c}" stroke-width="30" stroke-linecap="round"/>
 <rect x="-160" y="-210" width="320" height="390" rx="160" fill="${c}"/><ellipse cx="0" cy="70" rx="105" ry="85" fill="${b}"/>
 <g id="${id}-face"><g id="${id}-eyeL" transform="translate(-48,-95)"><ellipse rx="30" ry="36" fill="#fff"/><circle id="${id}-pupL" r="15" fill="#1A1A1A"/></g>
 <g id="${id}-eyeR" transform="translate(48,-95)"><ellipse rx="30" ry="36" fill="#fff"/><circle id="${id}-pupR" r="15" fill="#1A1A1A"/></g>
 <path id="${id}-browL" stroke="#1A1A1A" stroke-width="10" stroke-linecap="round" fill="none"/><path id="${id}-browR" stroke="#1A1A1A" stroke-width="10" stroke-linecap="round" fill="none"/>
 <path id="${id}-mouth" fill="#3A1410" stroke="#1A1A1A" stroke-width="8" stroke-linejoin="round"/></g>${acc}</g></g></g>`;}
function pose(id,t,s){const $=k=>document.getElementById(`${id}-${k}`);
 const bob=Math.sin(t*2*Math.PI*.8)*6, hop=s.jump?Math.sin(clamp(s.jump)*Math.PI):0;
 const sq=1+(s.jump?Math.sin(clamp(s.jump)*Math.PI*2)*.08:Math.sin(t*5)*.012), sc=s.scale||1, fx=s.flip?-1:1;
 $('root').setAttribute('transform',`translate(${s.x},${s.y-hop*120}) scale(${sc*fx/sq},${sc*sq})`);
 $('body').setAttribute('transform',`translate(0,${bob}) rotate(${noise(t,id.length)*2.5+(s.tilt||0)})`);
 $('shadow').setAttribute('rx',150*(1-hop*.4));
 const ph=(t+id.length*.37)%2.7, blink=ph<.12?Math.abs(Math.cos(ph/.12*Math.PI)):1, em=s.emotion||'neutral', eyeY=em==='shock'?1.25:em==='smug'?.55:1;
 ['eyeL','eyeR'].forEach((e,i)=>$(e).setAttribute('transform',`translate(${i?48:-48},-95) scale(1,${blink*eyeY})`));
 const [lx,ly]=s.look||[noise(t*.5,3)*.4,0];
 ['pupL','pupR'].forEach(p=>{$(p).setAttribute('cx',lx*12);$(p).setAttribute('cy',ly*12);$(p).setAttribute('r',em==='shock'?10:15)});
 const br={happy:[-8,0],shock:[-22,0],sad:[-6,14],smug:[-4,-10],angry:[4,-18],neutral:[0,0]}[em];
 $('browL').setAttribute('d',`M-75 ${-148+br[0]-br[1]/2} L-22 ${-148+br[0]+br[1]/2}`);
 $('browR').setAttribute('d',`M22 ${-148+br[0]+br[1]/2} L75 ${-148+br[0]-br[1]/2}`);
 const open=clamp((s.talk||0)*(.55+.45*Math.abs(Math.sin(t*22)))), w=em==='shock'?30:55;
 const cv={happy:28,smug:14,sad:-22,angry:-10,shock:0,neutral:6}[em], oh=em==='shock'?45:open*50;
 $('mouth').setAttribute('d',`M${-w} -20 Q0 ${-20+cv} ${w} -20 Q0 ${-20+cv+oh+6} ${-w} -20 Z`);
 const arm=(k,m)=>{const sx=k*150,tb={down:[sx+k*40,110],up:[sx+k*70,-190],shrug:[sx+k*95,-60],
  wave:[sx+k*(80+Math.sin(t*14)*25),-170],point:[sx+k*190,-40]}[m||'down'];return `M${sx} 0 Q${sx+k*60} ${tb[1]/2+30} ${tb[0]} ${tb[1]}`};
 $('armL').setAttribute('d',arm(-1,s.armL)); $('armR').setAttribute('d',arm(1,s.armR));
 const bulb=$('bulb'); if(bulb) bulb.setAttribute('opacity',.5+.5*Math.abs(Math.sin(t*4)));}
function kinetic(el,text,t,t0,o={}){const ws=text.split(' '),st=o.stagger||.07,hl=o.highlight||[];
 el.innerHTML=ws.map((w,i)=>{const p=prog(t,t0+i*st,.35),y=(1-E.outBack(p))*60,sc=lerp(1.35,1,E.outExpo(p));
  return `<span style="display:inline-block;margin-right:.22em;opacity:${clamp(p*3)};transform:translateY(${y}px) scale(${sc});color:${hl.includes(i)?(o.accent||'#FFD43B'):'inherit'}">${w}</span>`}).join('');}
function captions(el,ws,t,t0,t1,acc='#FFD43B'){if(t<t0||t>t1){el.innerHTML='';return}
 const per=(t1-t0)/ws.length,i=Math.min(ws.length-1,Math.floor((t-t0)/per)),g=Math.floor(i/3)*3,pop=E.outBack(prog(t,t0+i*per,.15));
 el.innerHTML=ws.slice(g,g+3).map((w,j)=>`<span style="display:inline-block;margin:0 .1em;${g+j===i?`color:${acc};transform:scale(${lerp(.9,1.06,pop)})`:''}">${w}</span>`).join(' ');}
function camera(el,t,dur,o={}){const push=lerp(1,1+(o.push??.05),E.inOut(clamp(t/dur)));
 const sh=o.shakeAt!=null&&t>=o.shakeAt?Math.max(0,1-(t-o.shakeAt)/.25):0;
 el.style.transform=`translate(${noise(t*40,1)*18*sh}px,${noise(t*40,7)*18*sh}px) scale(${push})`;}
```

### render.py (write this file verbatim)
```python
#!/usr/bin/env python3
"""render.py BEAT.html DURATION OUT.mp4   |   render.py BEAT.html 0 x --still T1 a.png T2 b.png"""
import sys, os, subprocess, shutil
from playwright.sync_api import sync_playwright
W, H, FPS = 1080, 1920, 30
CHROME = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
def main():
    html, dur, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    stills = sys.argv[sys.argv.index("--still") + 1:] if "--still" in sys.argv else []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--disable-gpu", "--font-render-hinting=none"])
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto("file://" + os.path.abspath(html)); pg.wait_for_function("typeof window.render === 'function'")
        pg.evaluate("document.fonts.ready")
        if stills:
            for t, png in zip(stills[::2], stills[1::2]):
                pg.evaluate(f"render({float(t)})"); pg.screenshot(path=png)
            b.close(); return
        tmp = out[:-4] + ".tmp.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg",
              "-framerate", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
              "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
        for f in range(round(dur * FPS)):
            pg.evaluate(f"render({f / FPS})"); ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close(); rc = ff.wait(); b.close()
        if rc != 0: sys.exit(f"ffmpeg failed ({rc})")
        os.replace(tmp, out)
if __name__ == "__main__": main()
```

## 6. Check before the full render
For the hook beat, the busiest beat and the twist, take 2 stills each (`--still`). Tile them with PIL into one image and look at it with Read. Check four things: text inside the safe zone, the character not covered by captions, the hook readable at thumbnail size, and emotions that read clearly. Fix problems, then render.

## 7. Sound: every reel ships with voice, effects and music
A reel is never delivered silent. `audio.py` refuses to write a silent mix and checks that the final file has an audible audio track. If that check fails, fix it before delivering.
**Order: voice before visuals.**
1. Write `lines.json`: one spoken line per beat, the same words as the captions.
2. Run `python3 tts.py lines.json vo` (copy `tts.py` from the repo's `tools/` folder). It uses **Chatterbox**, a natural, expressive voice, and it re-runs itself in its own GPU environment. Each line is transcribed by the local speech recogniser and regenerated, up to 4 takes, when words are slurred or dropped. It writes `vo/NN.wav`, `vo/NN.env.json` (mouth movement at 30 fps) and `vo/durations.json`. If it prints `WARNING line N`, reword or respell that line and run it again.
3. Beat duration = `VO_AT` + voice duration + 0.3 s. Make it longer if the visuals need it, never shorter.
4. In each beat page, inline `vo/NN.env.json` as `ENV` so the speaking character's mouth follows the voice, and run the captions from `VO_AT` to `VO_AT` + voice duration.
5. Render the beats, concat them into `video.mp4` (`-f concat -safe 0 -i list.txt -c copy`), write `plan.json`, then run `python3 audio.py video.mp4 plan.json reel.mp4`.

**Voice and language**
- English (default): Chatterbox with the channel's fixed narrator voice. Keep the defaults (`--exaggeration 0.6 --cfg 0.4`): they make a lively storyteller with natural pauses. For a calmer or deeper beat (a twist or a reverent topic), use `--exaggeration 0.45 --cfg 0.5`.
- **Write lines for the ear:** short sentences, contractions ("you're", "here's"), and commas or "…" where a narrator would breathe. Put the stressed word last ("Now you report to *it*."). In `lines.json` only, respell words the voice gets wrong ("lakh" → "laakh", "paise" → "pie-say", "₹" → "rupees", numbers in words), and keep the normal spelling in the on-screen captions.
- Fallback: `--engine kokoro --voice am_michael`, the old voice, only if Chatterbox fails. Say so in the delivery notes.
- Hindi (Kokoro only): `--engine kokoro --lang hi --voice hm_omega` (or `hm_psi`, `hf_alpha`, `hf_beta`). Write the spoken lines in Devanagari. Write the on-screen captions in Hinglish (Latin letters), because no bold Devanagari font is installed.
- For the first reel, ask once whether the voice should be English or Hindi if the user hasn't said. If the user is away, use English. Keep the same voice for every episode.
- If the user supplies their own recordings, save them as `vo/NN.wav` and get the mouth data with `python3 audio.py --env vo/NN.wav`.
- If the voice model can't be downloaded, still deliver the reel with music and effects, and say in one line that it has no voiceover and why.

**Effects and music** (in `plan.json`)
```json
{"music": "auto",
 "beats": [{"dur": 3.0, "vo": "vo/01.wav", "vo_at": 0.1, "sfx": [["pop", 0.0], ["impact", 0.9], ["ding", 1.0]]}]}
```
- `sfx` entries are `[name, seconds into the beat]`, using the same times as `render(t)`: `pop` when a character enters, `impact` on a reveal or camera shake, `ding` for coins or good news, `tick` for counters. A `whoosh` is added automatically on every cut.
- `music`: `"auto"` is the built-in original bed; a file path uses the user's own track; `null` means none. Music is lowered under the voice automatically. Never use copyrighted tracks.
- The final file is normalised to −14 LUFS with AAC audio; the video is copied, not re-encoded.
- **Re-edits:** render only the beats that changed, then re-concat and run `audio.py` again. A changed line means a new voice clip and a new duration for that beat.

### tts.py (write this file verbatim)
```python
#!/usr/bin/env python3
"""tts.py lines.json OUTDIR [--voice am_michael] [--lang en-us] [--speed 1.05]
lines.json = ["beat 1 line", ...]  ->  OUTDIR/01.wav + 01.env.json (30 fps mouth envelope) ... + durations.json"""
import sys, os, json, urllib.request
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VDIR = os.path.expanduser("~/voices")
BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"

def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default

def main():
    lines, out = json.load(open(sys.argv[1])), sys.argv[2]
    voice, lang, speed = arg("--voice", "am_michael"), arg("--lang", "en-us"), float(arg("--speed", "1.05"))
    os.makedirs(VDIR, exist_ok=True); os.makedirs(out, exist_ok=True)
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        p = os.path.join(VDIR, f)
        if not os.path.exists(p):
            urllib.request.urlretrieve(BASE + f, p + ".part"); os.replace(p + ".part", p)
    k = Kokoro(os.path.join(VDIR, "kokoro-v1.0.onnx"), os.path.join(VDIR, "voices-v1.0.bin"))
    durs = []
    for i, text in enumerate(lines, 1):
        samples, sr = k.create(text, voice=voice, speed=speed, lang=lang)
        sf.write(os.path.join(out, f"{i:02d}.wav"), samples, sr)
        durs.append(round(len(samples) / sr, 3))
        hop = sr // 30; r = np.array([np.sqrt((samples[j:j + hop] ** 2).mean()) for j in range(0, len(samples), hop)])
        env = [round(float(v), 2) for v in np.clip(r / (np.percentile(r, 95) + 1e-9), 0, 1)]
        json.dump(env, open(os.path.join(out, f"{i:02d}.env.json"), "w"))
    json.dump(durs, open(os.path.join(out, "durations.json"), "w"))
    print(durs)

if __name__ == "__main__":
    main()
```

### audio.py (write this file verbatim)
```python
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
```

## 8. Deliver (for growth)
Deliver these files:
- `reel.mp4` (1080×1920, 30 fps, H.264 yuv420p, AAC audio with voice, effects and music). Confirm `audio.py` printed `audio ok` before sending.
- `cover.png` (the hook frame with the character in its shock pose)

In the reply:
- **Post caption:** line 1 = the hook, then one line of context, then the comment-bait question ("Would you sign up? 👇"), then the source link for beat 2.
- **3–5 hashtags:** #whatif + niche + format.
- **2 alternative hooks** for A/B reposts.
- **Series name and number** ("What If… #7"); keep the cast and palette identical across episodes.
- **Next 3 ideas** to make.
Post the same MP4 natively to Reels, Shorts and TikTok, with no cross-platform watermarks.

## Idea bank (100; check the guardrails, and search for the beat-2 fact before using any)
**Get paid for…** 1 sleeping · 2 every time AI trains on your posts · 3 your screen time, by the minute · 4 walking (steps as currency) · 5 every ad you skip · 6 staying off your phone · 7 your dreams (nightmares pay extra) · 8 NOT driving to office · 9 being bored · 10 every WhatsApp forward you start
**Mythology and Indian history (respectful)** 11 Krishna's Gita as an exam-stress coach · 12 Krishna advising a burned-out software engineer · 13 Arjuna with a drone at Kurukshetra · 14 Ram Setu built with modern engineering (how long?) · 15 Chanakya running a startup · 16 Aryabhata with a modern computer · 17 the Kohinoor coming back to India · 18 Nalanda never burned · 19 Vikram–Betaal as an AI chatbot · 20 AI decoding the Indus script
**Tech and AI** 21 NVIDIA stops selling GPUs for a year · 22 GPUs become currency · 23 AI chips as cheap as candy · 24 a free AI doctor on WhatsApp for every Indian · 25 your AI clone attends meetings and gets promoted · 26 the internet goes down for 7 days · 27 Google Search disappears tomorrow · 28 AI writes every Bollywood song · 29 apps must show what they earn from you · 30 your phone's AI negotiates your salary
**Money and markets** 31 the stock market closes for a year · 32 every Indian buys one share of the same company on one day · 33 Sensex falls 50% overnight · 34 UPI charges 1% per payment · 35 gold becomes worthless · 36 the rupee becomes the world's reserve currency · 37 only AI bots trade stocks · 38 you had invested your daily chai money since 2010 · 39 cash is banned tomorrow · 40 AI pays your taxes every second
**Bollywood, cricket, culture** 41 AI casts every Bollywood film · 42 movie villains always win · 43 cricket with a 5-ball over · 44 IPL teams coached by AI · 45 an algorithm plans every Indian wedding · 46 your phone contacts decide your wedding guest list · 47 movies change their ending to match the audience's mood · 48 fans vote the playing XI live · 49 AI writes saas-bahu serials · 50 Bollywood bans songs for a year
**Everyday India** 51 traffic follows every rule for one day · 52 Mumbai locals free forever · 53 chai banned for a week · 54 board exams replaced by an AI interview · 55 every pothole fines the city ₹1 per car · 56 a 4-day work week · 57 power cuts pay you compensation · 58 AI runs your society WhatsApp group · 59 street food gets Michelin stars · 60 horns banned in cities
**Body, brain, science** 61 humans need only 2 hours of sleep · 62 you could download a skill · 63 your memories play back as video · 64 humans live to 200 · 65 you feel exactly what others feel · 66 humans photosynthesize · 67 you never forget anything · 68 your brain is on Wi-Fi · 69 humans hibernate · 70 you could taste colours
**Future society** 71 AI becomes your boss · 72 robots pay taxes · 73 your house negotiates with your neighbour's · 74 AI judges run courts · 75 every teacher is an AI tutor · 76 AI picks your career at 10 · 77 AI predicts your breakup · 78 your car refuses unhealthy trips · 79 you can talk to your future self · 80 a robot joins your family
**Space and Earth** 81 the Moon disappears · 82 Earth stops spinning for 1 second · 83 it rains for a whole year · 84 snow every winter in Delhi · 85 you live on Mars for a year · 86 the oceans dry up · 87 the Sun goes out for 1 minute · 88 Earth has two moons · 89 drinkable water on the Moon · 90 summer all year
**Social and internet** 91 everyone's screen time is public · 92 dating apps match by search history · 93 your parents see your Explore page · 94 every lie makes your phone buzz · 95 likes cost money · 96 Instagram deletes all followers tomorrow · 97 only 10 messages a day · 98 your exes review you like products · 99 everyone reads minds for a day · 100 social media disappears forever
**Strongest first episodes:** 1, 25, 31, 34, 51, 54, 91, 93, 11, 82