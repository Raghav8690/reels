# Reel 01 — System Design: Caching (comedy open → serious teach → callback)

- **Length:** 28.0s at 165 wpm (`beats.py --target 28`, 12 beats, clean: loop on "database")
- **Hook formula:** #2 Negative Command — "Stop querying your database 10,000 times daily." scored **81.4 STRONG**
  - Alt hooks scored: #3 Nobody Tells You 52.2 OK · "Your database is not slow…" 48.6 WEAK (see `hooks.txt`)
- **One idea:** cache the hot answer in RAM (Redis) in front of the database; DB only on miss.
- Numbers below (10,000 users) are the *illustrative example* you draw on screen, not a claim about your app.

## Story arc
Hook accusation → self-deprecating joke → **tone pivot** → 1 user fine / 10,000 users = story problem → Redis fix → miss/hit payoff → one-line rule → loop CTA.

## Tone-change map (the whole point of this reel)
| Time | Tone | How to play it | Frame / edit |
|---|---|---|---|
| 0:00-0:02 | Sharp, dry | Hook straight to camera, no smile yet | Push-in; hook card up at frame 1 |
| 0:02-0:04 | Comedy | Grin, shrug on "Like me, repeating myself in standup" | Quick cut closer |
| 0:04-0:05 | **PIVOT** | Deadpan: "Serious part." beat of silence, face drops | Snap zoom-out to whiteboard. On-screen: SERIOUS PART |
| 0:05-0:23 | Teacher, calm | Slow down ~15%, point at diagram as you say each line | Draw: User → Redis → Database; never hold one frame >4s |
| 0:23-0:28 | Callback warmth | Small smile returns on "Cache remembers. Database verifies." | Zoom back to face for CTA |

## Script (say exactly this — `script.txt`)
> Stop querying your database 10,000 times daily.
> Like me, repeating myself in standup.
> Serious part. Watch where your requests go.
> One user loads a profile. The database reads disk.
> 10,000 users load it. Disk reads it 10,000 times.
> Now add Redis in front.
> Redis keeps hot answers in RAM.
> First request checks Redis. Miss goes to database.
> Next 9,999 requests never touch disk.
> Milliseconds, not seconds. That's caching.
> Cache remembers. Database verifies.
> Comment CACHE. Save your database.

**Performance:** pause 0.5s after the standup joke (do not laugh over it), pause after "10,000 times."
**Props/B-roll:** whiteboard or paper diagram Redis box. Burn in captions; keep cards ≤6 words inside y 230–1440, right 230px clear (`on-screen.txt`).

## Caption (`caption.txt`, lint READY)
Job A (reel carries the hook). Ask: comment `CACHE`. Search terms in body: system design caching, Redis cache, system design interviews. 3 hashtags.
Pin your own reply under the post with the cache checklist the caption promises.

## If your pace is faster/slower
At 175 wpm this lands ~26.8s, still in range. Do not add a second topic (TTL/eviction) — that's Reel 2 of this series.
