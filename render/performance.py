"""Align a recorded mono performance and phrase subtitles to the script's scene beats."""
import wave
from pathlib import Path

import numpy as np


def seconds(timestamp):
    h, m, s = timestamp.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def load_performance(directory, lines, fps):
    track = Path(directory) / "performance.wav"
    with wave.open(str(track)) as stream:
        if stream.getnchannels() != 1 or stream.getsampwidth() != 2:
            raise ValueError("Expected mono 16-bit PCM")
        rate = stream.getframerate()
        samples = np.frombuffer(stream.readframes(stream.getnframes()), "<i2")
    # Short RMS windows keep mouth movement tied to syllables and close it on holds.
    stride = rate // fps
    frames = np.pad(samples.astype(float), (0, -len(samples) % stride)).reshape(-1, stride)
    level = np.sqrt(np.mean((frames / 32768) ** 2, axis=1))
    mouth = np.clip((20 * np.log10(level + 1e-6) + 42) / 29, 0, 1)
    duration = len(samples) / rate
    groups = []
    words = []
    end = 0
    for block in track.with_suffix(".srt").read_text().strip().split("\n\n"):
        _, interval, phrase = block.splitlines()
        start, stop = map(seconds, interval.split(" --> "))
        if abs(start - end) > .001 or stop <= start:
            raise ValueError(f"Check subtitle timing at {interval}")
        end = stop
        if not words:
            groups.append([])
        groups[-1].append((start, phrase))
        words.extend(phrase.split())
        if len(groups) > len(lines) or words != lines[len(groups)-1].split()[:len(words)]:
            raise ValueError(f"Subtitle differs from script at {phrase!r}")
        if words == lines[len(groups)-1].split():
            words = []
    if words or len(groups) != len(lines) or abs(end - duration) > .001:
        raise ValueError("Subtitles must cover the entire performance and script")
    starts = [group[0][0] for group in groups] + [duration]
    infos = [dict(dur=b-a, laugh_offset=None, phrases=group)
             for group, a, b in zip(groups, starts, starts[1:])]
    return str(track), infos, mouth
