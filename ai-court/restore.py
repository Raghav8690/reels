"""Recover the timed scene mixes from a checkout of the final master."""
import json, subprocess as sp, wave
from pathlib import Path
Path('audio').mkdir(mode=0o700,exist_ok=True)
with sp.Popen(['../.bin/ffmpeg','-v','error','-i','AI-Court.mp4','-vn','-ac','1','-ar','48000','-f','s16le','-'],stdout=sp.PIPE) as proc:
    for n,frames,data in json.load(open('timeline.json')):
        buf=proc.stdout.read(frames*4000)
        assert len(buf)==frames*4000
        name='audio/m'+str(n)
        if not Path(name+'.wav').exists():
            with wave.open(name+'.wav','wb') as f:
                f.setparams((1,2,48000,0,'NONE',''))
                f.writeframes(buf)
        if not Path(name+'.json').exists():
            Path(name+'.json').write_text(json.dumps(data))
    proc.stdout.read()
assert proc.returncode==0
