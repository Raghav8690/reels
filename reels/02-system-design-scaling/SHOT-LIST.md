# Reel 02 — System Design: Scale the Bottleneck (thesis → story → joke → fix)

- **Length:** 28.4s at 165 wpm (`beats.py --target 28`, 12 beats, clean: loop on "servers/scaling")
- **Hook formula:** #2 Negative Command — "Stop scaling 10 servers. Scale your bottleneck instead." scored **100 STRONG**
  - Alt hooks: "Nobody tells you a viral Friday kills one database." 87.0 · "10 servers won't save your one dying database." 81.4 (use the Friday one as the repost A/B test)
- **One idea:** a load balancer spreads users, but if all servers queue at 1 database, scale *that* (read replicas), not the servers.
- Numbers are the drawn example, not your production metrics.

## Story arc
Contrarian thesis → Monday calm → Friday viral (stakes rise) → obvious fix (10 servers) → twist (all queue at 1 DB) → **joke release valve** → serious diagnosis → replica fix → loop CTA.

## Tone-change map
| Time | Tone | How to play it | Frame / edit |
|---|---|---|---|
| 0:00-0:03 | Bold teacher | Hook + "Scale your bottleneck instead" like a verdict | Push-in, count "10" on fingers |
| 0:03-0:13 | Storyteller | Faster, animated: Monday fine → Friday viral → adding servers triumphantly | Whiteboard: 1 server → 10 boxes → arrows funnelling into 1 DB box |
| 0:13-0:16 | **Comedy beat** | Deadpan sigh, bills line, tiny shrug. This is tension release, not a tangent | Cut to face close-up, beat of silence before "electricity" |
| 0:16-0:26 | Serious again | Voice drops, slower: "Now that 1 database is the bottleneck." Tap the DB box | Zoom into diagram, draw 5 replica boxes |
| 0:26-0:28 | Warm CTA | Smile back | Face + COMMENT: SCALE card |

## Script (say exactly this — `script.txt`)
> Stop scaling 10 servers.
> Scale your bottleneck instead.
> One server handles Monday fine.
> Friday goes viral. Traffic jumps 100 times.
> You add 10 servers. Load balancer spreads users across all 10.
> But all 10 queue at 1 database.
> Like my bills queueing up: electricity, water, internet.
> Now that 1 database is the bottleneck.
> So add 5 read replicas. Copies answer reads.
> Original database handles writes alone.
> Now 10 servers read from 5 copies.
> Comment SCALE before scaling servers.

**Performance:** pause after "1 database." (the twist) and after "internet." (the joke). Never rush the replica lines — that is the save/share moment, leave the diagram on screen a full beat.
**Cards:** `on-screen.txt` (≤6 words/card, safe zone y 230–1440, right 230px clear).

## Caption (`caption.txt`, lint READY)
Job A. Ask: comment `SCALE`. Search terms: load balancer, system design interview, horizontal scaling. 3 hashtags. Pin the bottleneck checklist in replies.

## Series link
Post this the day after Reel 01: caching fixes repeat reads, replicas fix read bottlenecks. Same whiteboard, same marker = recognizable series.
