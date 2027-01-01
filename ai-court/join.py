from sequence import order
import sys
from sequence import appeal,voiced
if "--original" not in sys.argv: order=order+(appeal if "--preview" in sys.argv else voiced)
import wave, json, subprocess as sp
def stamp(t):
    ms=round(t*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
preview='--preview' in sys.argv
suffix='-preview' if preview else ''
clock=0
idx=0
timeline=[]
with wave.open('audio/full.wav','wb') as out,open('audio/list','w') as files,open('chapters'+suffix+'.txt','w') as chapter,open('court'+suffix+'.srt','w') as sub:
    out.setparams((1,2,48000,0,'NONE',''))
    for n in order:
        layout=preview and n in appeal and n not in voiced
        name=('audio/layout' if layout else 'audio/m')+str(n)
        video=('layout' if layout else 'f')+str(n)+'.mp4'
        title,cues=json.load(open(name+'.json'))
        with wave.open(name+'.wav') as w:
            frames=w.getnframes()
            count=int(sp.check_output(['../.bin/ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0','audio/'+video]))
            assert frames==count*2000
            timeline.append([n,count,[title,cues]])
            out.writeframes(w.readframes(frames))
        print(f"file {video}\nduration {frames/48000:.8f}",file=files)
        print(stamp(clock)[3:8],title.title().replace('Chatgpt','ChatGPT').replace(' Ai',' AI'),file=chapter)
        for a,b,p,en in cues:
            idx+=1
            print(idx,stamp(clock+a)+' --> '+stamp(clock+b),{'G':'ChatGPT','M':'Gemini','C':'Claude'}[p]+' — '+en+'\n',sep='\n',file=sub)
        clock+=frames/48000
with open("court"+suffix+".srt","rb+") as f:
    f.seek(-1,2)
    f.truncate()
print(clock)
json.dump(timeline,open("timeline"+suffix+".json","w"),indent=2)
sp.run(['../.bin/ffmpeg','-loglevel','error','-y','-itsoffset','-0.021333','-f','concat','-safe','0','-i','audio/list','-i','audio/full.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','AI-Court'+suffix+'.mp4'],check=True)
