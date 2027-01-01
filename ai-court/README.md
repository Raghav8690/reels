# AI Court

A fictional adult Hinglish roast. ChatGPT and Claude face each other, with Gemini presiding silently. Each vertical master in shorts works for Reels and YouTube Shorts. The widescreen version uses fresh framing of the same performances. The four clips are interleaved with eight additional scenes in sequence.py.

The scripts use speaker, target seconds, Roman Hindi caption and spoken text. Sound recordings are private local inputs in audio/ and excluded from Git. GaN (Gb9 for scene 9) is the selected ChatGPT take and CN is Claude for scene N. Each WAV has its matching signed DAT and a JSON file with cue boundaries. The mixes and finished videos have no continuation state.

From ai-court with the local recordings, run the following to render the main cut. Python uses NumPy, OpenCV and Pillow. FFmpeg and ffprobe are in the parent .bin directory. Fonts use system DejaVu Sans Bold.

    bash render.sh 1 5 3 6 2 4 7 8 9 11 12 13
    python3 join.py

For the vertical versions, after mixing, run the following for each number from 1 to 4.

    PYTHONPATH=../.bin/pylib python3 court.py 1 tall shorts/01/roast.mp4

Logo SVGs from [LobeHub Icons](https://github.com/lobehub/lobe-icons/tree/master/packages/static-svg/icons) are rasterized by logos.py with librsvg and Cairo. Marks belong to their respective owners. This parody is unaffiliated with the companies depicted.

On a checkout without the private recordings, run `python3 restore.py` from this folder to recover mixes and cues from AI-Court.mp4 and timeline.json. Render without running mix.py to use these recovered tracks.

    for n in 1 5 3 6 2 4 7 8 9 11 12 13; do
        PYTHONPATH=../.bin/pylib python3 court.py "$n" wide "audio/f$n.mp4"
    done

The restored mixes are decoded from AAC. Use the original local WAVs for a lossless source.
