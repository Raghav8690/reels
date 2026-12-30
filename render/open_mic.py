"""Render the stationary open-mic set. Run python3 render/open_mic.py."""
from bisect import bisect_right
from pathlib import Path
import math
import subprocess

from make_reels import Image, ImageDraw, FFMPEG, FPS, ROOT, stage_caption
from performance import load_performance
import numpy as np

folder = Path(ROOT) / "reels/05-standup-lala-company"
ink = "#170d10"

# Brow lift, asymmetric arch, eyelid opening, gaze, smile.
emotions = {
    "firm": (0, 0, .9, 0, -6), "stern": (-9, 3, .73, 0, -9),
    "sheepish": (8, -18, .84, -13, 13), "shock": (27, 9, 1.27, 0, -4),
    "story": (7, 6, .95, 6, 5), "wry": (3, 22, .65, 10, -9),
    "bright": (18, 0, 1.1, 0, 25), "aside": (0, -16, .56, -14, 16),
    "doubt": (-4, 20, .53, 14, -4), "flat": (-3, 0, .65, 0, 0)
}
cues = [
    (0,"firm"),(2,"bright"),(3.4,"firm"),(4.6,"stern"),(7.76,"firm"),
    (9,"sheepish"),(11.95,"story"),(13.28,"shock"),(14.5,"story"),
    (17.71,"shock"),(18.82,"wry"),(20.96,"bright"),(23.42,"firm"),
    (25,"story"),(27.34,"bright"),(28.5,"aside"),(31.39,"wry"),
    (32.65,"sheepish"),(34.22,"firm"),(35.66,"stern"),(37.1,"doubt"),
    (39.62,"stern"),(42,"doubt"),(43.43,"story"),(44.78,"wry"),
    (46.98,"bright"),(49.77,"firm"),(51,"bright"),(52.13,"story"),(53.48,"flat")
]
times = [t for t, _ in cues]
values = np.array([emotions[name] for _, name in cues])
blinks = [1.85, 4.47, 8.98, 11.9, 14.34, 17.55, 20.74, 24.9, 28.33,
          31.29, 33.84, 36.96, 39.48, 41.8, 43.22, 46.69, 49.7, 52, 53.39]

def face(tile, t, level, roundness, times=times, values=values, blinks=blinks):
    i = bisect_right(times, t+.10)-1
    u = min(1, (t+.10-times[i])/.22)
    k = u*u*(3-2*u)
    lift, arch, opening, gaze, smile = values[max(0,i-1)]*(1-k)+values[i]*k
    opening *= min(1, min(abs(t-b) for b in blinks)/.088)**1.6
    patch = tile.copy()
    d = ImageDraw.Draw(patch)
    # Coordinates follow the head tilt in the original stage artwork.
    def pt(x,y):
        return (306+.97*x+.243*y,310-.243*x+.97*y)
    def arc(a,b,c):
        return [(a[0]*(1-u)**2+2*b[0]*u*(1-u)+c[0]*u**2,
                 a[1]*(1-u)**2+2*b[1]*u*(1-u)+c[1]*u**2) for u in np.linspace(0,1,21)]
    for side in (-1,1):
        x = side*66
        h = max(2,32*opening)
        eye = [pt(x+gaze+18*math.cos(a),h*math.sin(a)) for a in np.linspace(0,math.tau,42)]
        d.polygon(eye,fill=ink)
        y = -57-lift-side*arch
        tilt = 8 if smile < 0 else -4
        brow = arc(pt(x-side*39,y+tilt),pt(x,y-23-arch*side*.55),pt(x+side*39,y-tilt))
        d.line(brow,fill=ink,width=10,joint='curve')
    w = 55+18*level+smile*.38-roundness*level*25
    h = level*(54+14*roundness)
    a,b = pt(-w,77-smile*.44),pt(w,77-smile*.56)
    upper = arc(a,pt(0,77+smile*.9-h*.72),b)
    lower = arc(a,pt(0,77+smile*.9+h*1.28),b)
    d.polygon(upper+lower[::-1],fill="#390e1a")
    if h>18:
        def stripe(p,q):
            return [(x*(1-p)+xx*p,y*(1-p)+yy*p) for (x,y),(xx,yy) in zip(upper,lower)][q:-q]
        d.polygon(stripe(0,2)+stripe(.26,2)[::-1],fill="#fff5e6")
        d.polygon(stripe(.72,5)+stripe(1,5)[::-1],fill="#ce4751")
    d.line(upper+lower[::-1],fill=ink,width=7,joint='curve')
    return patch.resize((300,300),Image.Resampling.LANCZOS)

def scene():
    stage = Image.open(Path(ROOT)/"open-mic/stage.png").convert("RGB").resize((1080,1717))
    tile = stage.crop((350,365,650,665)).resize((600,600))
    d = ImageDraw.Draw(tile)
    # Cover just the painted facial features, leaving hair, jaw and microphone intact.
    skin = "#ffe1be"
    for box in [(246,243,282,285),(159,251,279,313),(201,274,280,379),(291,211,350,263),
                (309,179,416,250),(330,249,407,346),(270,381,369,421),
                (318,358,430,449),(386,313,448,419)]:
        d.ellipse(box,fill=skin)
    d.polygon([(296,385),(412,322),(429,332),(421,402),(381,444),(321,423)],fill=skin)
    return stage,tile

def render(preview=False, folder=folder, performer=None):
    track,infos,mouth = load_performance(folder,(folder/"script.txt").read_text().splitlines(),FPS)
    stage,tile = scene()
    actor = performer(stage, tile) if performer else None
    phrases = [p for info in infos for p in info["phrases"]]
    starts = [t for t,_ in phrases]
    accents = getattr(actor, "accents", {"hamesha"})
    captions = [stage_caption(s, s.endswith("!") or s in accents).resize((934,260),Image.Resampling.LANCZOS) for _,s in phrases]
    # Vowel energy opens the jaw. High-frequency consonants keep the lips closer.
    import wave
    with wave.open(track) as wav:
        x = np.frombuffer(wav.readframes(wav.getnframes()),'<i2').astype(float)
        stride = wav.getframerate()//FPS
    frames = np.pad(x,(0,-len(x)%stride)).reshape(-1,stride)
    spectrum = abs(np.fft.rfft(frames*np.hanning(stride)))**2
    energy = spectrum.sum(axis=1)+1
    low = spectrum[:,3:32].sum(axis=1)/energy
    mouth = np.convolve(mouth * np.sqrt(spectrum[:,3:95].sum(axis=1)/energy),[.14,.72,.14],"same")
    def frame(n):
        t = n/FPS
        img = stage.copy()
        level = min(1,mouth[n]*1.15)
        if actor:
            actor.draw(img,t,level,low[n])
        else:
            img.paste(face(tile,t,level,low[n]),(350,365))
        cap = captions[bisect_right(starts,t)-1]
        img.paste(cap,(73,1230),cap)
        return img.crop((57,0,1023,1717))
    if preview:
        grid=Image.new('RGB',(1200,1066))
        for j,t in enumerate(actor.samples if actor else [.7,10,13.67,19.6,27.86,29.6,38,57.7]):
            grid.paste(frame(round(t*FPS)).resize((300,533)),(j%4*300,j//4*533))
        grid.save('/tmp/lala-preview.png')
        return
    cmd = [FFMPEG,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','966x1717',
           '-r',str(FPS),'-i','-','-i',track,'-vf','scale=1080:1920,setsar=1','-pix_fmt','yuv420p',
           '-c:v','libx264','-crf','17','-preset','veryfast','-c:a','aac','-ar','48000','-b:a','128k',
           '-movflags','+faststart',str(folder/'reel.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for n in range(len(mouth)):
            proc.stdin.write(frame(n).tobytes())
    if proc.returncode:
        raise RuntimeError("Video export failed")

if __name__ == "__main__":
    render()
