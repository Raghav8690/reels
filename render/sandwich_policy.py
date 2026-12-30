"""Render Reel 07 using the same open-mic character as Reel 06."""
import math
from pathlib import Path

from open_mic import ROOT, emotions, np, render
from salary_emi import Comic, pulse

folder = Path(ROOT) / "reels/07-standup-sandwich-policy"
expressions = [
    (0, "story"), (2.38, "firm"), (4.85, "wry"), (5.96, "stern"),
    (7.86, "firm"), (9.36, "doubt"), (11.02, "story"), (12.55, "firm"),
    (13.46, "wry"), (15.08, "flat"), (16.04, "doubt"), (17.28, "story"),
    (18.56, "sheepish"), (19.89, "bright"), (22.64, "story"),
    (23.88, "aside"), (25.48, "firm"), (27.35, "doubt"), (28.52, "stern"),
    (30.06, "story"), (30.7, "shock"), (31.73, "flat"),
]

class NewHire(Comic):
    samples = [1.5, 6.5, 13.74, 15.3, 21.68, 24.9, 31.05, 32.8]
    accents = {"sandwich policy batai.", "CEO cum peon bola ki", "Kat toh chuka."}
    face_cues = (
        [t for t, _ in expressions],
        np.array([emotions[name] for _, name in expressions]),
        [2.2, 4.68, 7.76, 9.18, 11, 13.39, 15.92, 18.33, 20.73,
         22.67, 25.44, 28.27, 29.92, 31.7],
    )

    def gesture(self, t):
        # Mark the list with small wrist beats, then let the hand fall on "peon".
        count = sum(pulse(t, cue, .22) for cue in (12.1, 12.84, 13.76, 14.55))
        lift = sum(pulse(t, cue, width) for cue, width in [
            (1.38, .68), (5.36, .56), (8.39, .48), (10.08, .56),
            (17.18, .77), (21.45, .94), (24.6, .47), (28.99, .55), (30.93, .52)
        ])
        lean = sum(amount * pulse(t, cue, width) for amount, cue, width in [
            (1.1, 2.85, 1.25), (-1.6, 6.62, .73), (1.5, 8.3, .65),
            (-1.25, 10.26, .94), (1.35, 12.82, 1.37), (-1.4, 15.28, .6),
            (1.55, 17.32, .9), (-1.55, 20.45, 1.14), (1.58, 24.32, .93),
            (-1.2, 27.12, 1), (1.22, 29.3, .85), (-1.85, 30.94, .48)
        ])
        settle = max(0, min(1, (31.9 - t) / .6))
        lean += .29 * math.sin(1.8*t) * settle
        elbow = 8*lift + 4*count - 6*pulse(t, 15.48, .55) - 4*pulse(t, 27.5, .76)
        wrist = 4*lift + 5*count - 4*pulse(t, 29.5, .6)
        drop = round(1.4*math.sin(1.94*t)*settle - 4*lift + 3*pulse(t, 15.6, .55))
        return lean, elbow, wrist, drop

if __name__ == "__main__":
    render(folder=folder, performer=NewHire)
