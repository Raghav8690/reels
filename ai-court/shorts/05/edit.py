"""Rebuild the subtitled Reel 05 preview from ai-court.
PYTHONPATH=../.bin/pylib python3 shorts/05/edit.py
The opening uses the original scene 14 verdict. Later Gemini replies are text only.
"""
import sys, math, functools, wave, subprocess as sp, runpy
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(Path.cwd()))
from mix import read, rms, R
D=Path("shorts/05")
script=[line.split('\t') for line in (D/'lines.tsv').read_text().splitlines()]
cuts=iter([(.08,3.09),(3.82,6.93),(7.66,8.81),(9.65,14.37),(15.11,17.19),
           (17.98,18.66),(19.36,21.27)])
# Each pause is additional to the short heads and tails in the performance.
gaps=[.10,.14,.13,.10,.18,.19,.21,.21,.66,.16,.17,.20,.22,.50,2.65]

def verdict():
    source=read('audio/Ma14.wav')
    out=np.zeros(round(1.8*R))
    # Take just the two phrases from scene 14. Leave room for the trophy reveal.
    for start,end,at,level in [(4.425,5.105,.055,.17),(6.115,7.135,.78,.205)]:
        clip=source[round(start*R):round(end*R)].copy()
        clip*=level/np.percentile(rms(clip),90)
        clip[:480]*=np.linspace(0,1,480)
        clip[-960:]*=np.linspace(1,0,960)
        i=round(at*R)
        out[i:i+len(clip)]=clip
    return out

def mix():
    g=read('audio/GRoast05.wav')
    parts=[]; cues=[]; t=0
    for i,((p,duration,en,_),hold) in enumerate(zip(script,gaps,strict=True)):
        if i==0:
            z=verdict()
        elif p=='G':
            start,end=next(cuts)
            z=g[round(start*R):round(end*R)].copy()
            assert max(abs(z[:480]).max(),abs(z[-480:]).max())<.015,i
            z[:480]*=np.linspace(0,1,480)
            z[-960:]*=np.linspace(1,0,960)
            z*=.18/np.percentile(rms(z),90)
        else:
            z=np.zeros(round(float(duration)*R))
        cues.append([round(t/R,3),round((t+len(z))/R,3),p,en])
        gap=round(hold*R)
        parts.extend([z,np.zeros(gap)])
        t+=len(z)+gap
    dry=np.pad(np.concatenate(parts),(0,-t%2000))
    # Keep animation driven by the vocal stem alone.
    voice=np.sqrt(np.mean(dry.reshape(-1,2000)**2,axis=1))
    a=dry.copy()
    for ms,gain in [(31,.052),(49,.034),(72,.020),(101,.014)]:
        a[ms*48:]+=dry[:-ms*48]*gain
    fx=read('audio/Foley05.wav')
    def play(at,lo,hi,gain,speed=1):
        clip=fx[round(lo*R):round(hi*R)]
        clip=np.interp(np.arange(0,len(clip),speed),np.arange(len(clip)),clip)
        i=round(at*R)
        a[i:i+len(clip)]+=gain*clip
    play(.10,.18,.75,.50,.68)
    play(41.09,.18,.75,1.45,.68)
    for i in (2,3,4,9,13,14):
        play(cues[i][0],5.07,5.8,.63,1.12 if i%2 else .88)
    for at in (22.36,30.52):
        play(at,2.07,3.55,.46)
        play(at+1.08,5.07,5.8,.72)
    play(16.04,.18,.75,.78,.86)
    play(39.96,.18,.75,.68,.78)
    play(41.84,5.07,5.8,.57,1.22)
    a=(np.tanh(a*1.32)*31800).astype('<i2')
    with wave.open('audio/five.wav','wb') as w:
        w.setparams((1,2,R,0,'NONE',''))
        w.writeframes(a.tobytes())
    def stamp(t):
        ms=round(t*1000)
        return f'00:00:{ms//1000:02},{ms%1000:03}'
    lines=[]
    for i,(start,end,p,txt) in enumerate(cues):
        name='Gemini' if p=="M" else 'ChatGPT'
        lines.append(f"{i+1}\n{stamp(start)} --> {stamp(end)}\n{name} — {txt.replace('|',' ')}")
    (D/'script.srt').write_text('\n\n'.join(lines)+'\n')
    print('seconds',len(a)/R)
    return cues,voice
cues,voice=mix()
if '--mix' in sys.argv:sys.exit()
actor=runpy.run_path('court.py',init_globals={'scene_config':(14,False)})['actor']
stage=actor.__globals__
B=stage['bg']
oval,line,limb,paste,poly,pt=[stage[key] for key in ('oval','line','limb','paste','poly','pt')]
darkink,paper=stage['ink'],stage['paper']
def ramp(t):
    u=max(0,min(t,1))
    return u*u*(3-2*u)

def judge(t,j,dt,rem,im,amp):
    # Gemini switches from announcing Claude to facing the challenger.
    face=1-2*ramp((t-1.60)/.34)
    active=script[j][0]=='M'
    reach=ramp(dt*5)*ramp((rem+.1)*5) if active else 0
    x=360+face*(7+5*reach)
    y=301+math.sin(t*4)*2+reach*6*math.sin(dt*6)
    ex=260-reach*8
    hx=242-reach*48
    hy=384-reach*(53+math.sin(dt*9)*9)
    limb(318,363,ex,388,20)
    limb(ex,388,hx,hy,16)
    if reach>.5:
        limb(hx,hy,hx-27,hy+24,15)
        line(hx,hy,hx-27,hy+24,paper,7)
    oval(hx,hy,15,14,paper,4)
    # Swing the head of the gavel around the wrist into the bench.
    if t<1: swing=ramp((t+.02)/.19)*(1-ramp((t-.25)/.44))
    if t>=1: swing=ramp((t-40.91)/.24)
    theta=.20+.26*reach+(1.75-.26*reach)*swing
    ax,ay=474+12*reach,375-47*reach*(1-swing)-16*swing
    limb(402,363,454,390,21);limb(454,390,ax,ay,16)
    def gavel(u,v):
        return ax+u*math.cos(theta)+v*math.sin(theta),ay+u*math.sin(theta)-v*math.cos(theta)
    for col,width in [(darkink,14),('bc7043',6)]:
        line(*gavel(0,-12),*gavel(0,62),col,width)
    for w,h,col in [(27,14,'99492d'),(10,13,'ffb93c')]:
        poly([gavel(a,58+b) for a,b in ((-w,-h),(w,-h),(w,h),(-w,h))],col,4)
    oval(ax,ay,15,14,paper,4)
    if .94<swing and (t<.4 or t<41.4):
        for u,v in [(12,-24),(32,-19),(36,-3)]:
            line(553,393,553+u,393+v,'ffdb39',5)
    oval(x,y,80,80,'5c6ef3',6)
    oval(x,y,72,72,'f8f4ff')
    paste(stage['logos'][2],x,y-28)
    caught=23.35<t<25.10
    for side in (-1,1):
        u=x+side*20
        blink=t%3<.09 and t>.5
        oval(u,y+24,12,2 if blink else (14 if caught else 11),'ffffff',3)
        if not blink:oval(u+face*4,y+26,5,7,darkink)
        slope=-6 if caught else (7 if j in (2,3,9) else 2*side)
        line(u-side*13,y+9+slope,u+side*12,y+9-slope,darkink,6)
    if caught:line(x-13,y+52,x+13,y+52,darkink,5)
    elif amp>.07:
        oval(x,y+49,13+5*amp,4+11*amp,darkink)
        line(x-8,y+48-8*amp,x+8,y+48-8*amp,paper,3)
        if amp>.45:oval(x,y+54,8,3,'fb6399')
    else:cv.ellipse(im,pt(x,y+45),(18,10),-12,5,164,stage['c'](darkink),5,cv.LINE_AA)

def paint(t,j,dt,rem,p,amp,shot_gpt=False):
    im=B.copy()
    im[:186]=(34,17,25)
    stage['im']=im
    judge(t,j,dt,rem,im,amp if p=='M' else 0)
    mood='sheepish' if j in (3,4) else ('smug' if j in (7,8,12) else None)
    if t>=40.05:
        actor(0,2.1,1,1,1,False,0,'stunned')
    else:
        actor(0,t+.25,j,dt+.1,rem,p=='G',amp if p=='G' else 0,mood)
    laughing=24.00<t<25.38
    # Give Claude the cup on the verdict, then lift it for a kiss.
    kiss=ramp((t-40.92)/.44)*(1-ramp((t-42.04)/.48))
    if shot_gpt: return im
    actor(1,t,int(t>=.79),dt,1,laughing,.81+.19*math.sin(24*t) if laughing else 0,'smug',cup_lift=kiss)
    if kiss:
        # The trophy passes in front of Claude's cheek.
        hx=540+3*math.sin(t*3+1)-100+36*kiss
        hy=716+4*math.sin(t*4+1)+35+math.sin(t*4)*6-48*kiss
        stage['trophy'](hx,hy-46)
        oval(hx,hy,15,15,paper,5)
    if kiss>.78:
        u=540+3*math.sin(t*3+1)
        top=716+4*math.sin(t*4+1)
        oval(u-13,top-40,16,10,'df582d')
        oval(u-27,top-40,7,6,darkink)
        h=top-81-(t-41.25)*42
        poly([(u-40,h),(u-54,h-16),(u-47,h-24),(u-40,h-18),(u-33,h-24),(u-26,h-16)],'ff4766',3)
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
def cover():
    im=Image.new('RGB',(1080,1920),ink)
    d=ImageDraw.Draw(im)
    d.polygon([(0,0),(710,0),(393,1920),(0,1920)],'#00685f')
    d.polygon([(710,0),(1080,0),(1080,1920),(393,1920)],'#3735ab')
    rng=np.random.default_rng(12)
    for x in range(0,1080,22):
        for y in range(0,1920,22):
            r=int(2+4*abs(y-970)/970)
            d.ellipse((x-r,y-r,x+r,y+r),'#00534f' if x<710-y*.165 else '#262183')
    for i in range(90):
        q=i*math.pi/45
        def pt(a,r):return (540+math.cos(a)*r,980+math.sin(a)*r)
        d.polygon([pt(q,1300),pt(q+.03,1300),pt(q+.02,rng.integers(220,680))],('#078476' if math.cos(q)<0 else '#6055ff') if i%3 else ink)
    d.line([(680,0),(435,890),(597,833),(380,1920)],ink,64)
    d.line([(680,0),(435,890),(597,833),(380,1920)],lemon,28)
    src=paint(3.55,1,1,1,'G',.88)
    panel=src[490:962,:380]
    clean=B[490:962,:380]
    d.polygon([(667,1030),(915,1030),(1072,1580),(557,1580)],'#30234e',ink,width=18)
    d.polygon([(709,1090),(909,1090),(807,1360)],cream,ink,width=15)
    d.rounded_rectangle((535,1458,1190,1620),25,'#69344a',ink,width=24)
    d.rectangle((540,1483,1080,1499),'#ffad45')
    write(d,830,1558,'JUSTICE GEMINI',46,lemon,0,432)
    for fg,bg,x,y,w in [(panel,clean,-152,702,760),
                         (src[210:390,267:445],B[210:390,267:445],564,716,502)]:
        mask=np.uint8(np.any(fg!=bg,axis=2))*255
        mask=cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((3,3),np.uint8))
        if w==502:cv.circle(mask,(86,95),79,255,-1)
        sprite=Image.fromarray(cv.cvtColor(fg,cv.COLOR_BGR2RGB))
        sprite.putalpha(Image.fromarray(mask))
        sprite=sprite.resize((w,round(w*len(fg)/fg.shape[1])),Image.Resampling.LANCZOS)
        im.paste(sprite,(x,y),sprite)
    d.ellipse((429,1091,649,1311),lemon,ink,width=16)
    write(d,540,1195,'₹?',96,ink,0,172)
    d.polygon([(75,385),(990,337),(1013,665),(92,719)],ink)
    write(d,540,457,'JUDGE KITNE',159,cream,2,850,True)
    write(d,540,608,'MEIN BIKA?',188,lemon,3,870,True)
    for x,word,col in [(283,'CHATGPT',teal),(800,'GEMINI',blue)]:
        d.rounded_rectangle((x-210,1310,x+210,1415),18,ink)
        write(d,x,1361,word,62,col,0,373)
    d.rounded_rectangle((325,250,755,339),23,ink)
    write(d,540,295,'AI COURT   /   05',43,cream,1)
    im.save(D/'cover.png')
blue='#99caff'
cover()
if '--cover' in sys.argv:sys.exit()
shade=np.clip(np.interp(np.arange(1280),[0,135,415,785,940,1120,1280],[.05,.09,1,1,.23,.035,.01])*255,0,255).astype('uint8')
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
# The reply panels hold each full thought long enough to read without a voice.
onsets=[[0,.78],[0,1.37,2.29],[0,.80],[0,1.04],[0,1.02],[0,1.73],
        [0],[0,1.44,2.48,3.74],[0,1.35],[0,.83,2.18,3.10],[0],
        [0,.77],[0,1.25],[0,1.08],[0,.96,2.08]]
assert all(len(ts)==len(cue[3].split('|')) and ts[-1]<cue[1]-cue[0] for ts,cue in zip(onsets,cues,strict=True))

@functools.lru_cache(None)
def reply(first,second):
    pic=Image.new('RGBA',(598,223))
    d=ImageDraw.Draw(pic)
    d.polygon([(262,38),(301,6),(334,38)],blue)
    d.rounded_rectangle((4,34,594,219),26,'#171937',blue,5)
    d.rounded_rectangle((194,18,404,61),18,blue)
    write(d,299,39,'GEMINI',27,ink)
    write(d,299,101,first,45,cream,0,534)
    if second:write(d,299,165,second,51,lemon,0,544)
    return cv.cvtColor(np.asarray(pic),cv.COLOR_RGBA2BGRA)

@functools.lru_cache(None)
def search(txt):
    pic=Image.new('RGBA',(600,118))
    d=ImageDraw.Draw(pic)
    d.rounded_rectangle((3,3,597,115),53,'#ffffff','#90afff',6)
    d.ellipse((34,34,72,72),outline=ink,width=6)
    d.line((67,67,84,84),ink,6)
    write(d,321,57,txt,42,ink,0,460)
    return cv.cvtColor(np.asarray(pic),cv.COLOR_RGBA2BGRA)

def frame(k):
    global out
    t=k/24
    j=max(m for m,row in enumerate(cues) if row[0]<=t)
    start,end,p,txt=cues[j]
    dt=t-start;rem=end-t
    shot=['bench','gpt','bench','wide','bench','gpt','wide','gpt','gpt','bench',
          'gpt','bench','gpt','wide','bench'][j]
    if j==0 and dt>=.78:shot='claude'
    if j==1 and dt>1.32:shot='wide'
    if j==7 and dt>2.37:shot='wide'
    if j==8 and dt>1.18:shot='bench'
    if 24.1<=t<25.09:shot='claude'
    if 27.18<t<29.5:shot='wide'
    if j==11 and dt>1.09:shot='gpt'
    if j==14 and dt>1.97:shot='gpt'
    if t>=40.88:shot='wide'
    if 41.33<t<42.07:shot='claude'
    base=paint(t,j,dt,rem,p,min(1,voice[k]*4.8),shot=='gpt')
    z,x,y={'wide':(1.05,360,492),'bench':(2.01,353,306),'gpt':(1.96,227,610),'claude':(1.79,487,621)}[shot]
    if shot=='bench' and j in (0,3,9):z=1.66
    if shot=='bench' and j in (4,14):z=2.39
    if shot=='gpt' and j in (1,7):z=1.70
    if shot in ('gpt','claude'):
        base[440:485,250:470]=cv.resize(base[485:491,250:470],(220,45))
    if shot=='bench':
        base[437:]=base[436]
        base[:185]=B[186]
    z+=.038*min(2,dt)+.068*math.exp(-10*dt)
    bounce=sum(9*math.sin((t-hit)*48)*math.exp(-10*(t-hit)) for hit in (.17,16.13,41.15) if t>hit)
    mat=np.float32([[z,0,350-z*x],[0,z,571-z*y+bounce]])
    out=cv.warpAffine(base,mat,(720,1280),borderMode=cv.BORDER_REPLICATE)
    out=cv.add(layer,cv.multiply(out,shade,scale=1/255))
    if shot!='wide':
        weight=np.clip((np.arange(337,dtype=np.float32)-164)/173,0,1)[:,None,None]
        out[:337]=out[:337]*weight+dark[:337]*(1-weight)
    if j in (0,1,2,6,8,12,14) and dt<.29:
        for side in (-1,1):
            for m in range(9):
                yy=350+64*m
                xx=360+side*380
                edge=360+side*(231+37*math.sin(m*19)+dt*450)
                cv.fillPoly(out,[np.int32([(xx,yy),(xx,yy+9),(edge,yy+(585-yy)*.36)])],(91,221,255),cv.LINE_AA)
    if t>=40.95:
        words('JUDGE BIKA THA',860,57,cream,568,True)
        words('YA GPT JALA THA?',932,65,lemon,564,True,pop(t-40.95))
        for cx,col in [(104,teal),(388,blue)]:
            heart=[(cx+16*math.sin(u)**3,1014-13*math.cos(u)+5*math.cos(2*u)+2*math.cos(3*u)+math.cos(4*u)) for u in np.linspace(0,2*math.pi,48)]
            cv.fillPoly(out,[np.int32(heart)],stage['c'](col[1:]),cv.LINE_AA)
        words('CHATGPT',1016,36,teal,218,x=229)
        words('GEMINI',1016,36,blue,212,x=502)
        words('LAFDA LABS',148,34,cream)
        return out
    words('CHATGPT  vs  GEMINI',145,30,cream)
    if j<2:words('JUDGE KITNE MEIN BIKA?',214,58,lemon,563,True,pop(t))
    elif j<5:words('JUDGE NE BHI ROAST KAR DIYA?!',213,52,lemon,580,True,pop(t-5.05))
    elif j==5:words('NAYA NAAM?',215,55,teal,520,True)
    elif j==6:words('CLAUDE  +  GEMINI',213,53,lemon,554,True)
    elif j==7:words('LOG KYA SEARCH KARTE HAIN?',214,52,lemon,565,True)
    elif j==8 and dt>1.1:words('PERSONAL HO GAYA BHAI',211,52,lemon,565,True,pop(dt-1.1))
    elif j in (9,10):words('AB GPT KI BAARI...',211,55,lemon,543,True)
    elif j==11:words('GEMINI KA REPLY',214,54,blue,535,True)
    elif j==12:words('ITNA CONFIDENCE?',214,54,lemon,545,True)
    elif j>=13 and t>35.67:words('DEADLINE  •  11:59 PM',215,50,lemon,540,True)
    if rem<-.16 and j!=8:return out
    lines=txt.split('|')
    i=max(m for m,at in enumerate(onsets[j]) if dt>=at)
    first=i//2*2
    if j in (8,11):
        msg=' '.join(lines)
        n=min(len(msg),int(dt*len(msg)/1.13)+1)
        put(search(msg[:n]+('|' if n<len(msg) else '')),349,913,pop(dt))
    elif p=='M':
        if j==14:put(reply(lines[0],(' '.join(lines[1:i+1]))),349,924,pop(dt-onsets[j][i]))
        else:put(reply(lines[first],lines[i] if i>first else ''),349,924,pop(dt-onsets[j][first]))
    elif len(lines)==1:
        words(lines[0],905,81,teal,545,True,pop(dt))
    elif j==1 and i:
        words(lines[1],863,55,cream,554)
        if i==2:words(lines[2],943,64,teal,566,False,pop(dt-onsets[j][i]))
    else:
        words(lines[first],867,54,cream,550)
        if i>first:words(lines[i],943,57,teal,563,False,pop(dt-onsets[j][i]))
    return out

if '--inspect' in sys.argv:
    samples=[.17,1.32,2.63,4.52,6.2,8.84,11.58,14.93,16.64,19.3,21.45,23.71,24.75,26.84,
             28.89,29.92,32.11,34.03,36.9,39.93,40.55,41.13,41.66,42.88]
    thumbs=[cv.resize(frame(round(t*24)),(216,384)) for t in samples]
    cv.imwrite('audio/frames05.jpg',np.vstack([np.hstack(thumbs[i:i+6]) for i in range(0,len(thumbs),6)]))
    cv.imwrite('audio/cover05.png',cv.resize(cv.imread(str(D/'cover.png')),(360,640)))
else:
    proc=sp.Popen(['../.bin/ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-','-i','audio/five.wav','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','17','-c:a','aac','-b:a','160k','-movflags','+faststart','audio/final05.mp4'],stdin=sp.PIPE)
    for k in range(len(voice)):proc.stdin.write(frame(k).tobytes())
    proc.stdin.close()
    assert proc.wait()==0
    Path('audio/final05.mp4').replace(D/'preview.mp4')
