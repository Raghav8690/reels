# Lala Company

**The story** follows one engineer through a job he takes to pay his bike EMI. His first real friend at work turns out to be the boss’s dog. That makes the phone call after he quits believable, and gives him a reason to go back to the gate. The running joke changes from “whose job is this?” to “who works for whom?”

## What the references suggested

I sampled two short windows from each linked performance, roughly 1:15–1:45, with some variation from video seek points. The observations below concern those excerpts. None of the reference audio, jokes or footage is in the show.

| Reference | Performance detail | Application |
|---|---|---|
| [Ravi Gupta](https://www.youtube.com/watch?v=M60tgMu7wCE&t=75s) | He stays fairly still with the mic close, leaves a gap between two opposing thoughts, then lets the audience catch up. A small head tilt carries the next line. | The performer stops gesturing before “Bruno.” The job title follows as a separate beat. |
| [Inder Sahani](https://www.youtube.com/watch?v=T0iWKW2i6Z8&t=75s) | He directs his gaze toward a particular listener. A palm opens, then the hand comes inward as the story gets personal. He gives laughter room before the next sentence. | The hand marks off the expanding job description. The delivery softens when the narrator remembers who used to wait at the gate. |
| [Harsh Gujral](https://www.youtube.com/watch?v=yDaCkksJB9s&t=75s) | A large reaction gets several seconds. A later string of repeated words goes by quickly, followed by a short question. The arm opens outward and relaxes. | The fast list and small questions have different rhythms. The last answer gets a still pose, a nod and applause. |

## Hook, escalation and finish

[YouTube’s guidance on audience retention](https://support.google.com/youtube/answer/12942217) singles out the first 30 seconds for review. The cold open pays off the title in about 15 seconds and immediately raises a second question about how an engineer got assigned to Bruno.

The published chapter list for [Hello Saar](https://www.youtube.com/watch?v=9OyImunBuFU) and description of [HR aur Appraisal](https://www.youtube.com/watch?v=DTljZTWcsLI) show how much material a first job, appraisal and resignation can support. Here the links are consequences. A lunch misunderstanding leads to taking the boss literally. A warning needs a signature. Getting the signature earns praise, which leads to a “client” visit. Sunday work leads to job hunting.

For the ending, the guard asks for the exit pass again, the ID card moves to Bruno, and the photo goes back to Mum. Her EMI question brings the engineer back the next morning. The final line reveals the change in reporting structure. The audience gets the last sound. The comment prompt stays in the description.

## Files

Run `python3 render/lala_show.py` from the repository root with the existing Pillow, NumPy and FFmpeg setup plus `opencv-python-headless`. To rebuild individual scenes, pass their one-based numbers, then run `python3 render/lala_show.py join` once all 11 intermediate videos exist. The intermediate videos are silent. The final mux adds one continuous master and avoids audio padding at each join.

Scene starts and durations in seconds live in `scenes.json`. The two rows in `mouth.npy` hold voice activity and vowel colour at 24 fps, calculated from the isolated comedian before adding the room. The audience never drives mouth movement. The final video includes visible Roman Hindi captions. The SRT is also available for editing.
