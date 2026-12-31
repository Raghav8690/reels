# Animated reels

The stand-up reels use the saved comedian voice from `open-mic/`. The system design reels use offline Piper narration. All videos include burned-in captions.

| File | Duration | Spec |
|---|---|---|
| `reels/01-system-design-cache/reel.mp4` | 44.0s | 1080×1920, 30fps, H.264 + AAC voice |
| `reels/02-system-design-scaling/reel.mp4` | 44.0s | 1080×1920, 30fps, H.264 + AAC voice |
| `reels/03-standup-boss-literal/reel.mp4` | 91.6s | 1080×1920, 30fps, H.264 + AAC voice |
| `reels/04-standup-job-hunt/reel.mp4` | 98.5s | 1080×1920, 30fps, H.264 + AAC voice |
| `reels/05-standup-lala-company/reel.mp4` | 58.2s | 1080×1920, 30fps, H.264 + AAC voice |
| `reels/06-standup-salary-emi/reel.mp4` | 22.0s | 1080×1920, 30fps, H.264 + AAC voice |
| `reels/07-standup-sandwich-policy/reel.mp4` | 33.5s | 1080×1920, 30fps, H.264 + AAC voice |

## YouTube special

[Lala Company](youtube/lala-company/lala-company.mp4) runs 6:44 in widescreen. The [show notes](youtube/lala-company/SHOW-NOTES.md) cover the comedy references, scene structure and render commands. The folder also includes the [script](youtube/lala-company/script.txt), [SRT](youtube/lala-company/subtitles.srt) and [YouTube description](youtube/lala-company/caption.txt).

## Rebuilding the stand-up reels

Each stand-up folder includes a finished mono `performance.wav` and phrase timings in `performance.srt`. The recording sets the pace, including breaths and punchline holds. Keep the subtitles and recording in sync when editing `script.txt`. The renderer checks that the subtitle words match the script.

Run these commands from the project root with Pillow, NumPy, DejaVu Sans, and the local `.bin/ffmpeg` and `.bin/ffprobe` binaries. For reels 03 and 04, add `--preview` for stills. Reels 05 through 07 use `open-mic/stage.png`. Rebuilding these reels uses the saved audio and requires no voice credentials.

```sh
python3 render/make_reels.py --reel 03-standup-boss-literal
python3 render/make_reels.py --reel 04-standup-job-hunt
python3 render/open_mic.py
python3 render/salary_emi.py
python3 render/sandwich_policy.py
```

## Original shoot notes

The timings and English hooks below describe earlier drafts. Use the video table above and the stand-up subtitles for current timings.

Scripts/hooks/captions below were built with the [instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) workflow (`/ig-reel` + `/ig-caption` + `/ig-human`): hooks scored with `hookscore.py`, scripts timed with `beats.py`, captions linted with `caption.py`. Tools vendored in `tools/` (MIT, see `tools/INSTAGRAM-AGENT-SKILL-LICENSE`). Nothing is posted for you — upload the MP4s yourself.

## The four

| # | Reel | Hook (scored) | Length | Your material |
|---|---|---|---|---|
| 1 | System design: **Caching / Redis** | "Stop querying your database 10,000 times daily." — 81.4 STRONG (#2 Negative Command) | 28.0s @165wpm | New: standup joke beat → serious pivot |
| 2 | System design: **Scale the bottleneck** | "Stop scaling 10 servers. Scale your bottleneck instead." — 100 STRONG (#2) | 28.4s @165wpm | Your joke #3 (electricity, water, internet) as the mid-reel release valve |
| 3 | Standup: **Never take your boss literally** | "Never take your boss literally at 9:00. I went home." — 84.4 STRONG (#2) | 29.5s @185wpm | Your jokes #1 + #4 + #5 chained Mon→Tue→Wed, HR escalation |
| 4 | Standup: **3 companies are after me** | "Stop paying three companies chasing you…" — 80.0 STRONG (#2) | 27.6s @185wpm | Your jokes #3 + #2 + #5: punchline cold-open, raise ask, school zone, professional sleeper |

Numbers in Reels 1–2 (10,000 users, 100x traffic, 5 replicas) are the **illustrative example you draw on screen** — not claims about your own app. Swap in your real numbers before filming if you have them.

## How the tone changes are handled
Every reel has exactly one marked pivot, written into `SHOT-LIST.md` as a tone table:
- **Reel 1:** comedy (standup joke) → record-scratch deadpan "Serious part." → calm whiteboard teach → warm callback.
- **Reel 2:** bold thesis → story → joke release at the twist → serious diagnosis → fix.
- **Reels 3–4:** three voices (you / boss / HR-interviewer) via lean-left/lean-right in one frame, pauses written after every punchline.

## Per-reel files
`reels/0X-*/`
- `script.txt` — exact spoken lines, one beat per line (teleprompter-ready)
- `hooks.txt` — 3 scored hook candidates per reel
- `on-screen.txt` — timed text cards, ≤6 words each (keep inside y 230–1440, right 230px clear on 1080×1920)
- `caption.txt` — copy-ready caption, lint **READY**, one ask, 3 hashtags, search terms in body
- `SHOT-LIST.md` — story arc, tone map, performance/pause directions, props, alt hook

## Shoot order (suggested)
1. **Reel 3** first while the Batman prop idea is fresh — highest broad-audience share potential.
2. **Reel 4** same setup, same day (same chair = series look).
3. **Reel 1** then **Reel 2** on whiteboard days; post 2 the day after 1 (cache → replicas is a natural pair). Pin the promised checklists (`CACHE` / `SCALE`) in replies — captions promise them, deliver in the first comment thread.

## Honest scores
- Hook scores and the humanizer panel are local heuristics from the skill repo, tested by its author at AUC 0.56 for picking winners — they kill weak hooks, they don't guarantee virality. Your face, first frame, and retention graph decide the rest.
- Humanizer check: 0 artefacts stripped (no slop words, no invisible characters, no em dashes); scores flag only "burstiness," because short uniform beats are deliberate for a 28s teleprompter read — your pauses fix that on camera.
- Verified timings, hook scores and caption lints: see `verification.txt` (regenerate with the commands in it).

## Voice defaults assumed (edit `voice.md`)
To-camera, dry/fast comic delivery, no swearing in scripts, teach pace 165 wpm / standup pace 185 wpm. If any of that is wrong, change `voice.md` — every script above follows it.
