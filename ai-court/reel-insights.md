# AI Court • Instagram edit notes • 2 January 2027

The screenshots contain four distinct reels. Repeated tabs count once. The infrastructure diagram is unrelated. Metrics below come from Instagram Insights as captured. The audience tabs are matched to reels by interaction counts. The views charts span different time windows, so total views alone cannot rank these edits.

| Reel | Views / viewers | Mean watch / length | Mean as % of length | Skip | Likes | Shares | Reposts | Follows |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pizza | 1,286 / 1,083 | 9 / 21 s | 43% | 41.9% | 11 | 0 | 0 | 1 |
| Stand-up | 866 / 775 | 20 / 98 s | 20% | 40.3% | 13 | 0 | 1 | 0 |
| Lala Company | 902 / 775 | 8 / 22 s | 36% | 43.7% | 12 | 19 | 3 | 1 |
| AI Court 01 | 198 / 160 | 17 / 47 s | 36% | 32.5% | 2 | 0 | 1 | 0 |

Mean watch divided by duration is an approximation. It does not tell us how many people finished. The like timing plot shows likes, not viewer retention. AI Court had only two likes when captured. The screenshots do not measure cover impressions or cover click-through.

## What to test

- **Opening.** All four retention curves drop early. AI Court has the lowest skip rate in this small sample. Give its argument a faster payoff and keep its two instantly recognizable rivals. Its early snapshot has only 160 viewers, so check again at the same age as the next posts.
- **A reason to send it.** Lala's 19 shares from 775 viewers give the displayed 2.5% share rate after rounding. The longer stand-up had the same viewer count and zero shares. The salary/EMI dilemma suggests an experiment with a recognizable friend or coworker in the joke. We cannot tell which line triggered a share.
- **Audience.** The available audience tabs report 99.7–100% non-followers. Ages 18–34 account for 95.9% of AI Court, 92.7% of Lala and 91.9% of the long stand-up. AI Court skews 18–24. A copied assignment is a natural bridge between the AI argument and campus life. Make the rivalry clear to a first-time viewer.
- **Cover versus opening frame.** Reels tab accounted for 87–93.4% of views. The opening must work on autoplay with sound off. Use the cover as a separate test on surfaces where people choose a thumbnail. Keep the premise and faces inside the center crop. Avoid claiming that a thumbnail caused a plateau.
- **Conversion.** Two follows and one comment across four snapshots. Use one easy decision in the video and give the post caption a specific person to send it to. For a series, offer a related case on the profile. Reserve save prompts for clips with a line people would actually reuse.

## Script approval

Show the complete proposed script in chat for each Reel, Short and YouTube video. Wait for approval of that script before making or rerendering the video. Approval applies only to that video. Present revised dialogue for review before producing an updated cut.

## Editing brief

1. Aim for 30–45 seconds per Reel. In seconds 0–3, start on an accusation, question or surprising comeback. Play the strongest available take with energy or curiosity. No silent title card. Show the conflict in a short readable line.
2. By second 8, pay off part of the hook. Leave room for the punch. Keep speaker changes clean, especially the first and last consonants. Check captions with the sound off and listen to the handoffs with the screen hidden.
3. Near the middle, open a second question that has a real answer in the clip. Use a reaction, evidence or reversal. Avoid giving the answer away in advance.
4. End on a specific vote, a shareable observation or a callback. Let viewers read the question before the loop. One action per ending.
5. For YouTube, use a single through-line. Keep the theft accusation, evidence, confession and verdict connected. Drop repeated intros and votes between segments. Save the audience question for the final verdict. The 30–45 second target applies to vertical posts.

## Pilot 02 • Joke kisne churaya?

The source was 48.75 seconds. The accusation began at 25.44 seconds inside a turn that started at 23.07. The pilot uses the original actors' recordings from scenes 2, 5 and 12. It has its own edit list, leaving the shared YouTube script intact.

| Time | Action |
|---|---|
| 0–4.9 s | Claude accuses ChatGPT. ChatGPT demands a witness. |
| 4.9–10.8 s | The fingerprint turns out to be a thumbs down. |
| 10.8–20.5 s | The Xerox shop jab sets up the question of who owns the original. |
| 20.5–28.3 s | ChatGPT asks who actually wrote Claude's line. |
| 28.3–36.3 s | Claude admits the two wrote each other's comebacks. |
| 36.3–39.1 s | Viewers decide between GPT, Claude and both. |

Watch the pilot first. Only after approval, adapt the remaining scripts and the long cut. Keep the YouTube revelation fresh by saving the identity of the third person who prompted both bots for that version.

## Compare at 24 and 72 hours after posting

Record viewers, skip rate, retention at seconds 3 and 10, retention at the last punch, mean watch seconds, shares and comments per 100 viewers, profile visits if available, and follows. Use the same elapsed time for comparisons. Track the ratio of mean watch to length too. Seventeen seconds on this pilot would equal about 43.5%, versus 36.2% on the posted AI Court reel. Treat the pilot as a package test because the opening, cut, cover and ending all changed. On the next comparable post, vary just the opening if possible.

## Files for review

- shorts/02/roast.mp4 is the pilot. Use shorts/02/cover.png for the cover and shorts/02/caption.txt for the post.
- shorts/02/script.srt contains the revised dialogue and timing. The edit list in shorts/02/pilot.tsv references the original, retimed scene audio. The source script 2.txt is shared with the long video and has not been replaced.
- To rebuild from ai-court, run `python3 restore.py` if the local scene mixes are missing. Then run `PYTHONPATH=../.bin/pylib python3 shorts/02/remake.py`. Use this command for the pilot, as the generic renderer produces the older scene cut.
