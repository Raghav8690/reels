"""Render from ai-court with PYTHONPATH=../.bin/pylib python3 shorts/03/edit.py."""
import sys, math, functools, wave, subprocess as sp, runpy, json
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(Path.cwd()))
from mix import read, rms, R
D=Path("shorts/03")
script=[line.split('\t') for line in (D/'lines.tsv').read_text().splitlines()]
def takes(p):
    stem='audio/'+p+'Roast03'
    audio=read(stem+'.wav')
    marks=json.load(open(stem+'.json'))
    cuts=[0]+[round((b+c)*R/2) for (_,b),(c,_) in zip(marks,marks[1:])]+[len(audio)]
    return iter([audio[i:j] for i,j in zip(cuts,cuts[1:])])
def clean(x):
    v=rms(x)
    q=np.percentile(v,90)
    idx=np.flatnonzero(v>q*.048)
    start=max(0,idx[0]-5)*480
    end=min(len(x),(idx[-1]+10)*480)
    z=x[start:end].copy()
    z[:480]*=np.linspace(0,1,480)
    z[-960:]*=np.linspace(1,0,960)
    return z*.19/q

def mix():
    voices={p:takes(p) for p in 'CG'}
    parts=[]; cues=[]; t=0
    # Gaps are in addition to the preserved consonant tails and breaths.
    gaps=[.13,.16,.22,.08,.20,.09,.09,.13,.35,.09,.13,.18,.24,.46,1.32]
    # Shorten the long rests inside phrases while retaining the comic beats.
    cuts={0:(1.21,1.30),3:(.84,.94),5:(.71,1.01),6:(1.88,2.04),
          7:(.88,1.00),8:(.80,1.10),11:(1.08,1.32),12:(.68,.85)}
    for i,(p,_,en,_) in enumerate(script):
        raw=next(voices[p])
        if i in (7,14) and Path('audio/GEnglish03.wav').exists():
            x=read('audio/GEnglish03.wav')
            raw=x[:3*R] if i==7 else x[3*R:6*R]
        z=clean(raw)
        if i in cuts:
            l,r=[round(R*t) for t in cuts[i]]
            assert np.max(abs(z[l:r]))<.04, i
            z=np.r_[z[:l],z[r:]]
        if i==14:z*=.78
        cues.append([round(t/R,3),round((t+len(z))/R,3),p,en])
        gap=round(gaps[i]*R)
        parts.extend([z,np.zeros(gap)])
        t+=len(z)+gap
    dry=np.pad(np.concatenate(parts),(0,-t%2000))
    a=dry.copy()
    for ms,g in [(31,.052),(49,.034),(72,.020),(101,.014)]:
        a[ms*48:]+=dry[:-ms*48]*g
    a=(np.tanh(a*1.32)*31800).astype('<i2')
    with wave.open('audio/three.wav','wb') as w:
        w.setparams((1,2,R,0,'NONE',''))
        w.writeframes(a.tobytes())
    def stamp(t):
        ms=round(t*1000)
        return f'00:00:{ms//1000:02},{ms%1000:03}'
    lines=[]
    for i,(start,end,p,txt) in enumerate(cues):
        name='Claude' if p=='C' else 'ChatGPT'
        lines.append(f"{i+1}\n{stamp(start)} --> {stamp(end)}\n{name} — {txt.replace('|',' ')}")
    (D/'script.srt').write_text('\n\n'.join(lines)+'\n')
    print('seconds',len(a)/R)
    return cues,a
cues,a=mix()
if '--mix' in sys.argv:sys.exit()
actor=runpy.run_path('court.py',init_globals={'scene_config':(3,False)})['actor']
stage=actor.__globals__
B=stage['bg']
def paint(t,j,dt,rem,p,amp,both=False):
    im=B.copy()
    im[:186]=(34,17,25)
    stage['im']=im
    stage['judgehead'](t,dt,p,amp,j,rem)
    if 23.25<t<24.95:
        # Gemini suppresses a laugh at the lunch break punchline.
        y=300+5*(1-math.cos(min(math.tau,max(0,dt-.12)*8)))+math.sin(31*t)*3
        stage['oval'](360,y,65,65,'ffefd4',6)
        stage['paste'](stage['logos'][2],360,y-13)
        for side in (-1,1):
            cv.ellipse(im,(360+side*15,round(y+27)),(8,5),0,180,360,(32,13,20),4,cv.LINE_AA)
        stage['limb'](419,395,372,y+45,16)
        stage['oval'](369,y+44,17,14,'ffefd4',4)
    for i in [0,1]:
        speaking='GC'[i]==p
        pose=2-i if both else (1 if j==0 else j)
        mood=None
        if i==1 and j in (2,13):mood='smug'
        if i==0 and j==13 and rem<.08:
            actor(0,2.1,0,1,1,False,0,'stunned')
            continue
        if i==0 and j==14:mood='sheepish'
        actor(i,t,pose,dt+.22 if j==0 else dt,rem,speaking or both,amp if speaking or both else 0,mood)
    return im
ink='#140e22'; cream='#fff9e9'; lemon='#ffdb39'; teal='#6dffde'; coral='#ff9262'
def font(sz,cond=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSansNarrow-BoldItalic.ttf' if cond else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',sz)
def fit(msg,size,width,cond=False):
    while font(size,cond).getlength(msg)>width:size-=1
    return font(size,cond)
def write(d,x,y,msg,size,color=cream,edge=0,width=940,cond=False):
    f=fit(msg,size,width,cond)
    l,b,r,h=f.getbbox(msg)
    d.text((x-(l+r)/2,y-(b+h)/2),msg,font=f,fill=color,stroke_fill=ink,stroke_width=edge)
def burst(d,x,y,r,n,color):
    d.polygon([(x+math.cos(i*math.pi/n)*r*(.70 if i%2 else 1),y+math.sin(i*math.pi/n)*r*(.70 if i%2 else 1)) for i in range(n*2)],color)
def cover():
    im=Image.new('RGB',(1080,1920),ink)
    d=ImageDraw.Draw(im)
    d.polygon([(0,0),(710,0),(393,1920),(0,1920)],'#00685f')
    d.polygon([(710,0),(1080,0),(1080,1920),(393,1920)],'#b8321b')
    rng=np.random.default_rng(12)
    for x in range(0,1080,22):
        for y in range(0,1920,22):
            r=int(2+4*abs(y-970)/970)
            d.ellipse((x-r,y-r,x+r,y+r),'#00534f' if x<710-y*.165 else '#98241e')
    for i in range(90):
        q=i*math.pi/45
        def pt(a,r):return (540+math.cos(a)*r,980+math.sin(a)*r)
        d.polygon([pt(q,1300),pt(q+.03,1300),pt(q+.02,rng.integers(220,680))],('#078476' if math.cos(q)<0 else '#e84b22') if i%3 else ink)
    d.line([(680,0),(435,890),(597,833),(380,1920)],ink,64)
    d.line([(680,0),(435,890),(597,833),(380,1920)],lemon,28)
    src=paint(1.1,14,1,1,'C',.98,False)
    for i in [0,1]:
        x=180+i*360
        mask=np.uint8(np.any(src[492:975,x-180:x+180]!=B[492:975,x-180:x+180],axis=2))*255
        mask=cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((4,4),np.uint8))
        sprite=Image.fromarray(cv.cvtColor(src[492:975,x-180:x+180],cv.COLOR_BGR2RGB))
        sprite.putalpha(Image.fromarray(mask))
        sprite=sprite.resize((790,1060),Image.Resampling.LANCZOS)
        im.paste(sprite,(-148+i*590,699),sprite)
    burst(d,540,1130,132,12,ink);burst(d,540,1130,112,12,lemon)
    write(d,540,1126,'?!',80,ink,0,145,True)
    d.polygon([(75,385),(990,337),(1013,665),(92,719)],ink)
    write(d,540,457,'CHATGPT KI',159,cream,2,850,True)
    write(d,540,608,'BOLTI BAND?!',188,lemon,3,870,True)
    for x,word,col in [(283,'CHATGPT',teal),(800,'CLAUDE',coral)]:
        d.rounded_rectangle((x-210,1310,x+210,1415),18,ink)
        write(d,x,1361,word,62,col,0,373)
    d.rounded_rectangle((325,250,755,339),23,ink)
    write(d,540,295,'AI COURT   /   03',43,cream,1)
    im.save(D/'cover.png')
cover()
if '--cover' in sys.argv:sys.exit()
rms=np.sqrt(np.mean((a.reshape(-1,2000)/32768.)**2,axis=1))
shade=np.clip(np.interp(np.arange(1280),[0,135,415,715,900,1120,1280],[.05,.09,1,1,.24,.035,.01])*255,0,255).astype('uint8')
shade=np.repeat(shade[:,None,None],720,1).repeat(3,2)
dark=np.full((1280,720,3),(30,12,18),np.uint8)
layer=cv.multiply(dark,255-shade,scale=1/255)
@functools.lru_cache(None)
def graphic(words,color,size,width,cond=False):
    f=fit(words,size,width,cond)
    l,t,r,b=f.getbbox(words)
    pic=Image.new('RGBA',(r-l+32,b-t+40))
    d=ImageDraw.Draw(pic)
    for dy,col,edge in [(6,ink,9),(0,color,6)]:
        d.text((16-l,16-t+dy),words,col,font=f,stroke_width=edge,stroke_fill=ink)
    return cv.cvtColor(np.array(pic),cv.COLOR_RGBA2BGRA)
def put(buf,x,y,s=1):
    if s!=1:buf=cv.resize(buf,None,fx=s,fy=s,interpolation=cv.INTER_LINEAR)
    h,w=buf.shape[:2];x=round(x-w/2);y=round(y-h/2)
    roi=out[y:y+h,x:x+w]
    alpha=buf[:,:,3:]/255.
    roi[:]=(1-alpha)*roi+alpha*buf[:,:,:3]
def pop(t):return 1+.06*math.exp(-15*max(0,t))
def words(txt,y,size,col=cream,width=588,cond=False,scale=1,x=351):
    put(graphic(txt,col,size,width,cond),x,y,scale)
# Caption onsets relative to each line, so each reply lands on its own syllables.
onsets=[[0,1.25,2.12,3.19],[0],[0],[0,.90,2.08],[0,1.18,2.09],
        [0,.82,1.62],[0,1.26,2.02,2.63],[0,.91],[0,1.47],
        [0,1.32],[0,1.2],[0,1.19,2.29],[0,.89,1.69],[0],[0]]
def frame(k):
    global out
    t=k/24
    j=max(m for m,row in enumerate(cues) if row[0]<=t)
    start,end,p,txt=cues[j]
    dt=t-start;rem=end-t
    color=teal if p=='G' else coral
    base=paint(t+.52,j,dt,rem,p,min(1,rms[k]*4.5))
    z=[1.93,1.75,2.12,1.10,1.68,1.86,1.01,1.65,1.87,1.86,2.02,1.07,1.87,2.17,2.03][j]
    x=360 if z<1.3 else (237 if p=='G' else 481)
    y=555 if z<1.3 else 609
    z+=.05*min(2,dt)+.11*math.exp(-9*dt)
    if 22.88<=t<24.04:
        z,x,y=2.57,360,304
    if 35.84<t<=36.37:
        z,x,y=2.11,201,609
    if t>=38.22:
        z,x,y=1.08,360,562
    if z>1.3 and y!=304:
        base[440:485,250:470]=cv.resize(base[484:491,250:470],(220,45))
    mat=np.float32([[z,0,350-z*x],[0,z,578-z*y]])
    out=cv.warpAffine(base,mat,(720,1280),borderMode=cv.BORDER_REPLICATE)
    out=cv.add(layer,cv.multiply(out,shade,scale=1/255))
    if j in (0,2,8,10,13) and dt<.29:
        for side in [-1,1]:
            for m in range(9):
                yy=350+64*m
                xx=360+side*380
                edge=360+side*(231+37*math.sin(m*19)+dt*450)
                cv.fillPoly(out,[np.int32([(xx,yy),(xx,yy+9),(edge,yy+(585-yy)*.36)])],(91,221,255),cv.LINE_AA)
    if t>=38.22:
        words('CLAUDE  1–0  CHATGPT?',852,60,lemon,572,True,pop(t-38.22))
        words('Team ChatGPT ya Claude?',946,39,cream,556)
        return out
    words('CHATGPT  vs  CLAUDE',149,30,cream)
    if j<2:words('SIRF 3 WORDS?',227,76,lemon,579,True,pop(t))
    elif j==2 or j==13:
        for m,w in enumerate(('ARE','YOU','SURE?')):
            if dt>=[0,.20,.45][m]:
                words(w,231,63,lemon,204,True,pop(dt-[0,.20,.45][m]),[169,332,527][m])
    elif j in (3,4):words('ROUND  01',228,48,coral,520,True)
    elif j==5:words('GPT KA JAWAAB',228,57,teal,540,True)
    elif j==6:
        for m in range(1+int(dt>.32)):
            x=202+m*294
            cv.rectangle(out,(x-80,199),(x+80,262),(65,56,219),-1)
            words(str(m+1)+'.PDF',230,36,cream,136,x=x)
    elif j==7:words('LIMIT REACHED',232,65,coral,570,True)
    elif j==8 and t>22.52:words('LUNCH BREAK',230,63,lemon,580,True)
    elif 9<=j<=11:words('WOH 3 WORDS YAAD HAIN?',217,49,lemon,584,True)
    elif j==12:words('ITNA CONFIDENCE?',224,54,lemon,563,True)
    elif j==14:words('GPT',220,49,teal)
    if rem<-.11 or (j==13 and t>35.84):return out
    i=max(m for m,at in enumerate(onsets[j]) if dt>=at)
    lines=txt.split('|')
    if j==14:
        if dt<.42:words("You're...",895,55,teal)
        else:
            words("You're absolutely",868,53,cream)
            if dt>1.23:words('right...',950,68,teal)
    elif j in (2,13):
        pass
    elif len(lines)==1:
        words(lines[0],902,67,color,550,True,pop(dt))
    else:
        first=i//2*2
        words(lines[first],865,54,cream if first+1<len(lines) else color,550)
        if i>first:words(lines[i],943,57,color,563,False,pop(dt-onsets[j][i]))
    return out
if '--inspect' in sys.argv:
    thumbs=[cv.resize(frame(round(t*24)),(225,400)) for t in (.1,2.64,5.75,16.38,17.76,20,23.34,28.21,35.54,36.16,37.88,38.64)]
    cv.imwrite('audio/frames03.jpg',np.vstack([np.hstack(thumbs[:6]),np.hstack(thumbs[6:])]))
    cv.imwrite('audio/cover03.jpg',cv.resize(cv.imread(str(D/'cover.png')),(360,640)))
else:
    proc=sp.Popen(['../.bin/ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-','-i','audio/three.wav','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','17','-c:a','aac','-b:a','160k','-movflags','+faststart','audio/final03.mp4'],stdin=sp.PIPE)
    for k in range(len(rms)):proc.stdin.write(frame(k).tobytes())
    proc.stdin.close()
    assert proc.wait()==0
    Path('audio/final03.mp4').replace(D/'roast.mp4')
