"""From ai-court, run PYTHONPATH=../.bin/pylib python3 shorts/04/edit.py."""
import sys, math, functools, wave, subprocess as sp, runpy
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0,str(Path.cwd()))
from mix import read, rms, R
D=Path("shorts/04")
script=[line.split('\t') for line in (D/'lines.tsv').read_text().splitlines()]

# Take, in, out, extra hold. Include breaths and final consonants in each cut.
edits=[
    ('GOpen',.235,2.37,.11),
    ('CRoast',.37,2.03,.065),
    ('CRoast',2.68,5.85,.12),
    ('GOpen',2.92,4.69,.13),
    ('GRoast',5.46,9.28,.055),
    ('GRoast',10.09,12.97,.105),
    ('GRoast',13.75,17.5,.21),
    ('CRoast',6.59,9.41,.075),
    ('CRoast',10.16,12.8,.075),
    ('CRoast',13.71,16.53,.25),
    ('CRoast',17.65,19.93,.22),
    ('GRoast',18.46,23.63,.25),
    ('CRoast',20.94,21.90,.43),
    ('CRoast',22.87,24.09,2.18),
]

def mix():
    takes={name:read('audio/'+name+'04.wav') for name,*_ in edits}
    parts=[]; cues=[]; t=0
    for i,((name,start,end,hold),(p,_,en,_)) in enumerate(zip(edits,script,strict=True)):
        assert name[0]==p
        z=takes[name][round(start*R):round(end*R)].copy()
        assert max(abs(z[:480]).max(),abs(z[-480:]).max()) < .012, i
        z[:480]*=np.linspace(0,1,480)
        z[-960:]*=np.linspace(1,0,960)
        z*=.18/np.percentile(rms(z),90)
        if i in (12,13):z*=.88
        cues.append([round(t/R,3),round((t+len(z))/R,3),p,en])
        gap=round(hold*R)
        parts.extend([z,np.zeros(gap)])
        t+=len(z)+gap
    dry=np.pad(np.concatenate(parts),(0,-t%2000))
    a=dry.copy()
    for ms,g in [(31,.052),(49,.034),(72,.020),(101,.014)]:
        a[ms*48:]+=dry[:-ms*48]*g
    a=(np.tanh(a*1.32)*31800).astype('<i2')
    with wave.open('audio/four.wav','wb') as w:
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
actor=runpy.run_path('court.py',init_globals={'scene_config':(4,False)})['actor']
stage=actor.__globals__
B=stage['bg']

def look_up(i,t):
    # Claude turns to Gemini to make the objection, then turns back to GPT.
    if not i:return 0
    t-=.36
    u=max(0,min(1,(t-2.06)/.29,(4.78-t)/.40))
    return u*u*(3-2*u)
stage['bench_gaze']=look_up

def paint(t,j,dt,rem,p,amp):
    im=B.copy()
    im[:186]=(34,17,25)
    stage['im']=im
    if t<39.06:
        stage['judgehead'](t,dt,p,amp,j,rem)
    else:
        # Gemini ducks his head and tries to hide a laugh.
        u=min(1,(t-39.06)*5)
        y=300+(6+math.sin(27*t)*3)*u
        stage['oval'](360,y,65,65,'ffefd4',6)
        stage['paste'](stage['logos'][2],360,y-13)
        for side in (-1,1):
            cv.ellipse(im,(360+side*15,round(y+27)),(8,5),0,180,360,(32,13,20),4,cv.LINE_AA)
        stage['limb'](419,395,422-50*u,397-46*u,16)
        stage['oval'](422-50*u,397-46*u,17,14,'ffefd4',4)
    for i in (0,1):
        speaking='GC'[i]==p
        mood=None
        if i and j in (2,7,9,10,12,13):mood='smug'
        if not i and j in (2,9,10):mood='sheepish'
        if not i and t>=38.67:
            actor(0,2.1,0,1,1,False,0,'stunned')
            continue
        pose=[0,3,2,2,1,2,0,2,0,1,3,0,1,2][j]
        if j==11 and dt>1.68:pose=1
        actor(i,t+.36,pose,dt+.23 if j==0 else dt,rem,speaking,amp if speaking else 0,mood)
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
def coupon(scale):
    ticket=Image.new('RGBA',(328,160))
    d=ImageDraw.Draw(ticket)
    d.rounded_rectangle((6,6,322,154),18,lemon,ink,11)
    for x in (5,323):d.ellipse((x-22,58,x+22,102),(0,0,0,0),ink,8)
    for y in range(16,143,19):d.line((251,y,251,y+9),ink,4)
    write(d,140,80,'-50%',95,ink,0,196,True)
    for x in (264,268,276,279,287,291):
        d.line((x,36,x,123),ink,2 if x%2 else 4)
    return ticket.resize((round(328*scale),round(160*scale)),Image.Resampling.LANCZOS)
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
    src=paint(5.85,2,1,1,'C',.95)
    for i in [0,1]:
        x=180+i*360
        mask=np.uint8(np.any(src[492:975,x-180:x+180]!=B[492:975,x-180:x+180],axis=2))*255
        mask=cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((4,4),np.uint8))
        sprite=Image.fromarray(cv.cvtColor(src[492:975,x-180:x+180],cv.COLOR_BGR2RGB))
        sprite.putalpha(Image.fromarray(mask))
        sprite=sprite.resize((790,1060),Image.Resampling.LANCZOS)
        im.paste(sprite,(-148+i*590,699),sprite)
    # A perforated discount ticket between the two rivals.
    im2=coupon(1.0).rotate(13,expand=True,resample=Image.Resampling.BICUBIC)
    im.paste(im2,(540-im2.width//2,1162-im2.height//2),im2)
    d.polygon([(75,385),(990,337),(1013,665),(92,719)],ink)
    write(d,540,457,'GAALI DI YA',159,cream,2,850,True)
    write(d,540,608,'COUPON CODE?',188,lemon,3,870,True)
    for x,word,col in [(283,'CHATGPT',teal),(800,'CLAUDE',coral)]:
        d.rounded_rectangle((x-210,1310,x+210,1415),18,ink)
        write(d,x,1361,word,62,col,0,373)
    d.rounded_rectangle((325,250,755,339),23,ink)
    write(d,540,295,'AI COURT   /   04',43,cream,1)
    im.save(D/'cover.png')
cover()
if '--cover' in sys.argv:sys.exit()
rms=np.sqrt(np.mean((a.reshape(-1,2000)/32768.)**2,axis=1))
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
# New text lands with the spoken phrase. Longer turns get a second page.
onsets=[[0,1.07],[0,.8],[0,1.13,2.37],[0,.67],[0,1.47,2.50],[0,1.1,1.8],
        [0,.97,2.24,3.03],[0,1.40],[0,1.39],[0,1.36],[0,1.00],
        [0,1.93,2.9,3.93],[0],[0]]
assert all(len(ts)==len(cue[3].split('|')) and ts[-1]<cue[1]-cue[0] for ts,cue in zip(onsets,cues,strict=True))
ticket=cv.cvtColor(np.asarray(coupon(.65).rotate(9,expand=True,resample=Image.Resampling.BICUBIC)),cv.COLOR_RGBA2BGRA)

@functools.lru_cache(None)
def chat(girl,typing):
    # Two different chats expose GPT giving opposite advice.
    pic=Image.new('RGBA',(580,181))
    d=ImageDraw.Draw(pic)
    d.rounded_rectangle((4,4,575,176),28,ink,teal,4)
    d.rounded_rectangle((17,67,562,162),20,'#eafff9')
    d.ellipse((28,19,64,55),coral if girl else lemon)
    write(d,292,36,'Ladki ke phone pe,' if girl else 'Ladke ke phone pe,',31,cream)
    reply='Queen, you deserve better!' if girl else 'Bhai, block kar usko!'
    write(d,290,114,'Typing...' if typing else reply,40,ink,0,505)
    return cv.cvtColor(np.asarray(pic),cv.COLOR_RGBA2BGRA)

def frame(k):
    global out
    t=k/24
    j=max(m for m,row in enumerate(cues) if row[0]<=t)
    start,end,p,txt=cues[j]
    dt=t-start;rem=end-t
    color=teal if p=='G' else coral
    base=paint(t,j,dt,rem,p,min(1,rms[k]*4.8))
    z=[1.83,1.04,1.73,2.03,1.04,1.77,1.94,1.9,1.75,1.77,1.96,1.04,1.76,2.1][j]
    if (j==2 and dt>1.94) or (j==6 and dt<2.18):z=1.05
    if j==11 and dt>1.77:z=1.87
    x=360 if z<1.3 else (237 if p=='G' else 481)
    y=495 if z<1.3 else 609
    z+=.047*min(2,dt)+.08*math.exp(-9*dt)
    if 37.51<t<37.97 or 39.09<=t<39.62:z,x,y=2.03,201,609
    if 39.62<=t<40.03:z,x,y=2.4,360,301
    if t>=40.03:z,x,y=1.12,360,504
    if z>1.3 and y==609:
        base[440:485,250:470]=cv.resize(base[484:491,250:470],(220,45))
    mat=np.float32([[z,0,350-z*x],[0,z,578-z*y]])
    out=cv.warpAffine(base,mat,(720,1280),borderMode=cv.BORDER_REPLICATE)
    out=cv.add(layer,cv.multiply(out,shade,scale=1/255))
    # Keep the bench out of the top titles during tight shots.
    if y==609:
        weight=np.clip((np.arange(325,dtype=np.float32)-150)/175,0,1)[:,None,None]
        out[:325]=out[:325]*weight+dark[:325]*(1-weight)
    if j in (0,3,7,10,11,13) and dt<.29:
        for side in (-1,1):
            for m in range(9):
                yy=350+64*m
                xx=360+side*380
                edge=360+side*(231+37*math.sin(m*19)+dt*450)
                cv.fillPoly(out,[np.int32([(xx,yy),(xx,yy+9),(edge,yy+(585-yy)*.36)])],(91,221,255),cv.LINE_AA)
    if t>=39.35:
        words('DONO MEIN SE BADA',853,54,cream,568,True)
        words('DALLA KAUN HAI?',928,69,lemon,564,True,pop(t-39.35))
        for cx,col in [(104,teal),(388,coral)]:
            heart=[(cx+16*math.sin(u)**3,1014-13*math.cos(u)+5*math.cos(2*u)+2*math.cos(3*u)+math.cos(4*u)) for u in np.linspace(0,2*math.pi,48)]
            cv.fillPoly(out,[np.int32(heart)],stage['c'](col[1:]),cv.LINE_AA)
        words('CHATGPT',1016,36,teal,218,x=229)
        words('CLAUDE',1016,36,coral,218,x=502)
        words('LAFDA LABS',148,34,cream)
        return out
    if j in (8,9):
        words('CHATGPT  vs  CLAUDE',145,30,cream)
        words('EK BREAKUP, DO CHATS?',220,53,lemon,560,True)
    else:
        words('CHATGPT  vs  CLAUDE',145,30,cream)
        if j==0:
            words('GAALI DI YA COUPON CODE?',223,56,lemon,562,True,pop(dt))
            if dt>.54:put(ticket,536,358,pop(dt-.54))
        elif j==1:words('OBJECTION!',210,51,coral,500,True)
        elif j==2 and dt>1.04:words('SELF GOAL?!',208,63,lemon,500,True,pop(dt-1.04))
        elif j==3:put(ticket,350,247,pop(dt))
        elif j in (4,5):words('CLAUDE NE KYA BOLA?',209,50,lemon,550,True)
        elif j==6:words('VAKIL KISKA HAI?',220,52,teal,550,True)
        elif j==7:words('EK BREAKUP, DO CHATS?',220,53,lemon,560,True)
        elif j==10 and dt>1.20:words('DOUBLE GAME!',222,59,lemon,530,True,pop(dt-1.2))
        elif j==11 and dt>2.55:words('PENALTY KISKO MILEGI?',219,51,lemon,560,True)
        elif j==12 and t>=37.51:words('?!',234,80,lemon)
    if rem<-.11:return out
    i=max(m for m,at in enumerate(onsets[j]) if dt>=at)
    lines=txt.split('|')
    if j in (8,9):
        put(chat(j==9,i==0),350,915,pop(dt-onsets[j][i]))
    elif len(lines)==1:
        words(lines[0],902,74,color,550,True,pop(dt))
    elif len(lines)==3 and i:
        words(lines[1],865,53,cream,554)
        if i==2:words(lines[2],943,56,color,566,False,pop(dt-onsets[j][i]))
    else:
        first=i//2*2
        words(lines[first],865,54,cream,550)
        if i>first:words(lines[i],943,57,color,563,False,pop(dt-onsets[j][i]))
    return out

if '--inspect' in sys.argv:
    samples=[.08,1.3,3.4,5.6,6.62,8.57,12.4,15.08,18.83,21.9,24.9,27.83,
             30.1,32.7,35.6,37,37.66,38.57,39.25,39.83,40.9]
    thumbs=[cv.resize(frame(round(t*24)),(216,384)) for t in samples]
    cv.imwrite('audio/frames04.jpg',np.vstack([np.hstack(thumbs[i:i+7]) for i in range(0,len(thumbs),7)]))
else:
    proc=sp.Popen(['../.bin/ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-','-i','audio/four.wav','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','17','-c:a','aac','-b:a','160k','-movflags','+faststart','audio/final04.mp4'],stdin=sp.PIPE)
    for k in range(len(rms)):proc.stdin.write(frame(k).tobytes())
    proc.stdin.close()
    assert proc.wait()==0
    Path('audio/final04.mp4').replace(D/'roast.mp4')
