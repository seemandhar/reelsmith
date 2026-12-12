<div align="center">

# 🎬 reelsmith

**An Instagram channel that runs itself: animated "What if…" reels, written, voiced, animated, rendered and posted by Claude Code.**

Idea → fact check → script → voice → animation → sound mix → caption → post. No templates, no stock footage, no human in the loop.

<img src="docs/assets/demo.gif" width="230" alt="Reel demo: What if Nalanda had never burned?">&nbsp;&nbsp;<img src="docs/assets/demo2.gif" width="230" alt="Reel demo: What if we found alien life tomorrow?">

[▶ Watch a full sample reel (with sound)](docs/assets/sample-reel.mp4) · [See it live: @thewhatif_verse](https://www.instagram.com/thewhatif_verse/)

![Python](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/made%20by-Claude%20Code-D97757)
![ffmpeg](https://img.shields.io/badge/ffmpeg-H.264%20%2B%20AAC-007808?logo=ffmpeg&logoColor=white)
![Playwright](https://img.shields.io/badge/render-Playwright%20%2B%20Chrome-2EAD33?logo=playwright&logoColor=white)
![License: MIT](https://img.shields.io/badge/license-MIT-blue)

</div>

---

## What it does

Every 3 hours a timer runs `reelsmith.py tick`. It posts the oldest finished reel, then tops the queue back up: for each missing reel it starts a **headless Claude Code session** that follows the [`what-if-reels`](.claude/skills/what-if-reels/SKILL.md) skill from start to finish and leaves behind a ready-to-post `reel.mp4`, `cover.png` and `post.json` (caption, hook, source, A/B hooks).

It has been running a real channel at **8 reels a day**: over 90 episodes so far, about 13 minutes of compute for each one.

<p align="center"><img src="docs/assets/covers.png" width="860" alt="Grid of eight reel covers"></p>

## How a reel gets made

```mermaid
flowchart LR
    T[⏰ systemd timer<br/>every 3 h] --> P{queue has<br/>a ready reel?}
    P -- yes --> POST[📤 post it<br/>Graph API / webhook / manual]
    POST --> H[(history.jsonl)]
    P --> R{fewer than<br/>BUFFER ready?}
    R -- yes --> C[🤖 claude -p<br/>what-if-reels skill]
    H -. "no repeats,<br/>rotate lanes" .-> C
    subgraph C1 [one headless Claude Code session ≈ 13 min]
      direction TB
      I[💡 pick idea<br/>ideas.md + skill bank] --> F[🔎 web search<br/>beat-2 fact]
      F --> S[📝 7-beat script]
      S --> V[🎙️ voice<br/>Chatterbox + ASR check]
      V --> B[🎨 HTML/JS beats<br/>rig.js characters]
      B --> Q[🖼️ still check]
      Q --> RE[🎞️ render 30 fps<br/>Playwright → ffmpeg]
      RE --> A[🔊 SFX + music bed<br/>duck, −14 LUFS]
      A --> CAP[✍️ caption + cover]
    end
    C --> C1 --> OUT[reel.mp4 · cover.png · post.json]
    OUT --> P
```

### The 7-beat story (about 30 s)

Every reel follows the same structure, so the channel feels like a series and viewers watch to the end:

<p align="center"><img src="docs/assets/beats.png" width="100%" alt="The seven beats of one reel"></p>

| # | Beat | What happens |
|---|---|---|
| 1 | **Hook** | "What if Nalanda had never burned?" The text slams in and the character is already reacting |
| 2 | **Ground it** | "Sounds crazy? It was real." A **real, sourced fact** (it is searched for every time) |
| 3 | **Escalate 1** | "First…" a small, fun consequence |
| 4 | **Escalate 2** | "Then…" a consequence for society |
| 5 | **Escalate 3** | "And then…" an absurd one |
| 6 | **Twist** | "But here's the twist…" the ironic turn |
| 7 | **Loop + bait** | "Nalanda or abroad?" A binary comment question that loops back to the hook |

### Under the hood

| Stage | How |
|---|---|
| **Animation** | Each beat is a 1080×1920 HTML page with a `render(t)` function. [`rig.js`](tools/rig.js) draws the recurring blob characters (blinks, mouth synced to the voice envelope, poses), kinetic text and karaoke captions |
| **Rendering** | [`render.py`](tools/render.py) drives headless Chrome with Playwright frame by frame (deterministic, so no dropped frames) and pipes JPEGs into ffmpeg (H.264, 30 fps) |
| **Voice** | [`tts.py`](tools/tts.py): [Chatterbox](https://github.com/resemble-ai/chatterbox) on the GPU with one fixed narrator reference. Every line is transcribed by ASR and re-taken (up to 4 times) when words are slurred or dropped. [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) is the CPU fallback |
| **Sound** | [`audio.py`](tools/audio.py) generates whooshes, pops and risers plus an original music bed, ducks the music under the voice, masters to −14 LUFS and checks that the result is audible |
| **Quality gates** | Still frames are checked before the full render; `reel_ok()` checks the size, duration and audio track before anything is posted |
| **Captions** | [`prompts/captions.md`](prompts/captions.md): a scroll-stopper first line, searchable keywords, binary comment bait, a share trigger, a follow CTA, a source footer and exactly 5 rotating hashtags |
| **Memory** | `history.jsonl` lists every episode, so ideas never repeat and content lanes rotate |
| **Guardrails** | No real people's private lives, respectful mythology (deities only as symbols), "not financial advice" on money reels, no logos and no invented facts |

## Quick start

**Requirements:** Linux or macOS, Python 3.11+, `ffmpeg`, `tmux`, Google Chrome or Chromium, and [Claude Code](https://docs.claude.com/en/docs/claude-code) signed in. An NVIDIA GPU is optional: with one you get the Chatterbox voice; without one, Kokoro runs on the CPU.

```bash
git clone https://github.com/seemandhar/reelsmith.git && cd reelsmith
./setup.sh                      # venv, fonts, the optional Chatterbox env, config.toml
$EDITOR config.toml             # your handle, model, posting backend
.venv/bin/python reelsmith.py make 1      # make one reel (watch it: tmux attach -t reels-YYYYMMDD)
.venv/bin/python reelsmith.py status
```

Your reel lands in `reels/<date>/<n>/reel.mp4`, with `cover.png` and `post.json` next to it.

### Run it on autopilot

```bash
cp systemd/reelsmith.* ~/.config/systemd/user/     # edit the paths if the repo isn't in ~/reelsmith
systemctl --user daemon-reload && systemctl --user enable --now reelsmith.timer
loginctl enable-linger $USER                      # keep it running after you log out
```

## Commands

| Command | What it does |
|---|---|
| `reelsmith.py tick` | Posts the oldest ready reel, then makes reels until `buffer` are ready (this is what the timer runs) |
| `reelsmith.py make [N]` | Makes N reels now, retrying each failed one once with a fresh session |
| `reelsmith.py post` | Publishes every ready reel, `gap_min` minutes apart |
| `reelsmith.py status` | Shows the queue and the last 5 posts |
| `reelsmith.py mark <date>/<n> <url>` | Records a reel you uploaded by hand |
| `reelsmith.py topical brief.txt …` | Makes breaking-news reels from short briefs and posts them ahead of the queue |

## Posting backends

Set `[post] backend` in `config.toml`:

- **`manual`** (the default): nothing is uploaded. Reels wait in the queue, and once you have posted one yourself, `mark` records it.
- **`graph`**: the official [Instagram Graph API](https://developers.facebook.com/docs/instagram-platform/content-publishing) (it needs a Business or Creator account). Instagram fetches the video from a public URL, so serve `reels/` over HTTPS (any static host, bucket or tunnel) and set `public_base_url`, `ig_user_id` and the `IG_ACCESS_TOKEN` environment variable.
- **`webhook`**: POSTs `{video, cover, caption, hook, episode, instructions}` to your own uploader or browser agent and expects `{"posted": true, "url": "…"}` back. [`prompts/post.md`](prompts/post.md) holds tested instructions for an agent that posts through instagram.com. The original channel posts this way, with a Claude browser agent.

Failures can be sent to any URL that accepts a plain-text POST (`[notify] url`, for example [ntfy.sh](https://ntfy.sh)).

## Make it yours

- **Ideas:** replace [`prompts/ideas.md`](prompts/ideas.md) with your own premises (one premise and its twist each). The agent may sharpen an idea or pitch a better one.
- **Look:** the cast, palette and fonts live in the [skill](.claude/skills/what-if-reels/SKILL.md) (sections 4 and 5).
- **Voice:** put a clean 10–20 s WAV clip at `voice/narrator.wav` (only use a voice you have the rights to). Set `REELSMITH_ASR_URL` to any OpenAI-compatible `/v1/audio/transcriptions` endpoint to turn on the take check.
- **Language:** set `language` in `config.toml`. Kokoro handles Hindi.

## Repo layout

```
reelsmith.py                      queue, Claude sessions, quality gate, posting backends
show.py                           pretty-prints the Claude stream in the tmux window
.claude/skills/what-if-reels/     the skill: ideas, guardrails, beat sheet, cast, render and sound
tools/                            rig.js · render.py · tts.py · audio.py (copied into each reel folder)
prompts/                          ideas.md · captions.md · post.md
systemd/                          timer + service (every 3 h)
config.example.toml               every setting, with comments
```

## Notes

- Each reel is one long agent session (about 13 min and 20–30 tool calls), and it runs with `--dangerously-skip-permissions` inside the repo. Run it on a machine or VM you're comfortable giving an autonomous agent.
- The `graph` and `webhook` backends are small and straightforward, but the live channel has only been run through a browser agent. Test with one reel first.
- Follow Instagram's terms and label AI-generated content where the platform asks you to.

## License

MIT. The characters, scripts and rendering code are original. The fonts (Anton, Archivo Black, DM Sans) are under the SIL OFL.
