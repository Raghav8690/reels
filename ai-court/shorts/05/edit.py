"""Rebuild the fully voiced Reel 05 from ai-court.
PYTHONPATH=../.bin/pylib python3 shorts/05/edit.py
Use the original scene 14 and 17 recordings and the approved Reel 05 takes.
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
# Source time ranges, then clean rests between lines. Remove only excess
# silence inside a take, preserving the actor's intonation, breaths and tails.
cuts=[
    ('Ma14',[(4.425,5.105),(6.115,7.135)],.10),
    ('GRoast05',[(.08,3.09)],.13),
    ('Ma14',[(8.035,8.90),(9.31,10.31),(10.56,12.29)],.09),
    ('Ma14',[(13.35,16.70)],.23),
    ('GRoast05',[(3.82,5.22),(5.46,6.93)],.17),
    ('GRoast05',[(7.66,8.81)],.19),
    ('Ma17',[(.33,4.65)],.18),
    ('Ga14',[(10.63,15.20)],.17),
    ('Ma14',[(17.60,18.70),(19.05,21.43)],.12),
    ('Ga14',[(16.18,17.43),(18.22,19.84)],.12),
    ('Ma14',[(22.40,22.95),(23.38,26.24)],.16),
    ('Ga14',[(20.77,21.91)],.18),
    ('Ma14',[(27.25,28.85),(29.09,30.24)],2.55),
]

@functools.lru_cache(None)
def source(name):
    return read('audio/'+name+'.wav')

def take(name,ranges):
    pieces=[]
    for start,end in ranges:
        z=source(name)[round(start*R):round(end*R)].copy()
        assert max(abs(z[:480]).max(),abs(z[-480:]).max())<.015,(name,start,end)
        z[:480]*=np.linspace(0,1,480)
        z[-960:]*=np.linspace(1,0,960)
        pieces.append(z)
    if name=='Ma14' and ranges[0][0]==4.425:
        for z,level in zip(pieces,(.17,.205)):
            z*=level/np.percentile(rms(z),90)
        return np.r_[np.zeros(2640),pieces[0],np.zeros(1200),pieces[1]]
    z=np.concatenate(pieces)
    # Gently level the quiet half of each setup without normalising breaths.
    power=rms(z)
    envelope=np.sqrt(np.convolve(power**2,np.ones(37)/37,'same'))
    gain=(np.percentile(envelope,85)/np.maximum(envelope,.001))**.35
    z*=np.interp(np.arange(len(z))/480,np.arange(len(gain)),np.clip(gain,.85,1.7))
    return z*.18/np.percentile(rms(z),90)

bites=(8.45,20.87,35.84)

def mix():
    parts=[]; cues=[]; t=0
    for (p,_,en,_),(name,ranges,hold) in zip(script,cuts,strict=True):
        assert p==name[0]
        z=take(name,ranges)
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
    play(cues[-1][1]+.21,.18,.75,1.1,.73)
    play(cues[5][0],.18,.75,.46,.86)
    fx=read('audio/Popcorn05.wav')
    for at,speed in zip(bites,(.93,1.08,.98)):
        play(at-1.06,.05,.65,3.9,speed)
        play(at-.06,1.16,1.58,1.25,speed)
        play(at-.02,2.19,2.77,.43,speed)
        play(at+.25,2.94,3.23,.81,speed)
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
    else: swing=ramp((t-40.16)/.24)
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
    if .94<swing and t<40.6:
        for u,v in [(12,-24),(32,-19),(36,-3)]:
            line(553,393,553+u,393+v,'ffdb39',5)
    oval(x,y,80,80,'5c6ef3',6)
    oval(x,y,72,72,'f8f4ff')
    paste(stage['logos'][2],x,y-28)
    caught=15.52<t<16.6
    for side in (-1,1):
        u=x+side*20
        blink=t%3<.09 and t>.5
        oval(u,y+24,12,2 if blink else (14 if caught else 11),'ffffff',3)
        if not blink:oval(u+face*4,y+26,5,7,darkink)
        slope=-6 if caught else (7 if j in (2,3,6,8) else 2*side)
        line(u-side*13,y+9+slope,u+side*12,y+9-slope,darkink,6)
    if caught:line(x-13,y+52,x+13,y+52,darkink,5)
    elif amp>.07:
        oval(x,y+49,13+5*amp,4+11*amp,darkink)
        line(x-8,y+48-8*amp,x+8,y+48-8*amp,paper,3)
        if amp>.45:oval(x,y+54,8,3,'fb6399')
    else:cv.ellipse(im,pt(x,y+45),(18,10),-12,5,164,stage['c'](darkink),5,cv.LINE_AA)

def kernel(x,y,r):
    # Three lobes with a little toasted centre.
    for radius,col in [(r+1.35,'713c27'),(r,'ffda69')]:
        for dx,dy in ((-.55,.18),(.55,.17),(.07,-.58)):
            oval(x+dx*r,y+dy*r,radius,radius,col)
    oval(x-.34*r,y-.5*r,.64*r,.59*r,'fff8cf')
    oval(x+.17*r,y+.21*r,.32*r,.28*r,'cc7225')

def bucket(x,y):
    oval(x,y,54,11,'81263b',4)
    for i,level in enumerate((2,4,6)):
        for n in range(-level,level+1,2):
            kernel(x+n*7.3,y-21+8*i+math.sin(n*23)*2.2,6.8)
    poly([(x-52,y),(x+52,y),(x+39,y+85),(x-39,y+85)],'e32f43',5)
    for i in (-1,0,1):
        a=x+29*i
        b=x+22*i
        poly([(a-7,y),(a+7,y),(b+6,y+82),(b-6,y+82)],'fff6db')
    line(x-52,y+2,x+52,y+2,darkink,12)
    line(x-52,y+2,x+52,y+2,'ffefca',5)
    oval(x,y+43,34,21,'ffc833',4)
    stage['text']('POP!',x,y+43,18,darkink)

def popcorn_claude(t,im):
    beat=min(bites,key=lambda b:abs(t-b))
    d=t-beat
    # Smile grows in response to each of the judge's digs.
    grin=max(ramp((t-a)/.22)*ramp((b-t)/.32) for a,b in [
        (5.6,8.95),(9.7,12.68),(16.78,21.3),(26.04,29.69),(34.58,36.5),(39.54,42.8)])
    laugh=ramp((t-39.90)/.34)*ramp((42.9-t)/.65)
    chuckle=math.sin(22*t)*laugh
    chew=ramp((d+.04)/.12)*ramp((.70-d)/.21)*(.5+.5*math.cos(22*d))
    reach=ramp((d+1.03)/.24)
    lift=ramp((d+.69)/.66)
    back=ramp((d-.04)/.57)
    contact=ramp((d+.15)/.13)*(1-ramp((d-.03)/.10))
    dip=ramp((d+1.08)/.19)*ramp((-.30-d)/.3)
    x=538+5*math.sin(3*t)+6*chuckle-6*grin
    y=608+3*math.sin(4*t)+8*dip+3*chew-8*grin+6*chuckle
    top=y+106
    tubx=551+4*math.sin(t*2)+2*chuckle
    tuby=739+3*math.sin(t*5)-10*dip+5*chuckle
    # Keep feet planted and the forearms anchored to the shifting shoulders.
    for side in (-1,1):
        u=540+52*side
        limb(540,846,540+35*side,889,16)
        limb(540+35*side,889,u,934,16)
        oval(u-7,937,27,11,'df582d',5)
        line(u-25,941,u+11,941,paper,3)
    poly([(x-21,top-9),(x+21,top-9),(563,840),(517,840)],'df582d',5)
    poly([(x-14,top),(x+14,top),(x,top+26)],paper,3)
    limb(x+15,top,621,top+65,15)
    limb(621,top+65,tubx+43,tuby+45,15)
    oval(x,y,98,98,'df582d',7)
    oval(x,y,90,90,'ff9164');oval(x,y+3,87,86,'df582d')
    paste(stage['logos'][1],x-7,y-29)
    mx,my=x-19,y+66
    for side in (-1,1):
        u=mx+side*25
        if laugh>.32 or (t+1)%3.23<.09 or (grin>.9 and (11.25<t<12.1 or 26.6<t<27.2 or .08<d<.44)):
            cv.ellipse(im,pt(u,y+42),(13,10),0,185,355,stage['c'](darkink),6,cv.LINE_AA)
        else:
            oval(u,y+36,15,13,'ffffff',3)
            oval(u-6+dip*5,y+34-3*grin+dip*9,6,7,darkink)
        cv.ellipse(im,pt(u,y+22),(12,5),-7*side,188,352,stage['c'](darkink),5,cv.LINE_AA)
    size=round(15+8*grin)
    if laugh>.14 or contact>.1:
        opening=round(5+contact*8+(9+3*chuckle)*laugh)
        oval(mx,my,size,opening,darkink)
        oval(mx,my+opening*.46,size*.58,opening*.30,'ff7b80')
        line(mx-size*.6,my-opening*.58,mx+size*.6,my-opening*.58,paper,4)
    else:
        # Upturned crescent and a flash of teeth when the joke lands.
        cv.ellipse(im,pt(mx,my-5),(size,round(7+7*grin-3*chew)),0,0,180,stage['c'](darkink),-1,cv.LINE_AA)
        if grin>.4:line(mx-15,my-2,mx+15,my-2,paper,5)
    if laugh>.35:
        for side in (-1,1):
            for m in (-1,0,1):
                line(x+107*side,y+22*m,x+side*(124+chuckle*5),y+30*m,'ffdf54',5)
    bucket(tubx,tuby)
    oval(tubx+45,tuby+44,15,16,paper,4)
    for dy in (-6,2):line(tubx+33,tuby+44+dy,tubx+42,tuby+44+dy,darkink,2)
    # Dip the free hand into the tub and arc it up to the mouth.
    idle_x=tubx-58
    idle_y=tuby+22
    hx=(idle_x+(tubx-38-idle_x)*reach)*(1-lift)+(mx-22)*lift
    hy=(idle_y-(30-9*dip)*reach)*(1-lift)+(my+8)*lift
    hx=hx*(1-back)+idle_x*back-30*(math.sin(math.pi*lift)+math.sin(math.pi*back))
    hy=hy*(1-back)+idle_y*back-10*math.sin(math.pi*lift)
    elbow_x=x-80-15*lift*(1-back)
    elbow_y=top+56-48*lift*(1-back)
    limb(x-19,top+4,elbow_x,elbow_y,15)
    limb(elbow_x,elbow_y,hx,hy,14)
    oval(hx,hy,14,15,paper,4)
    oval(hx+9,hy-7,7,7,paper,3)
    if -.72<d<.045:kernel(hx+16,hy-10,7.8)
    if laugh:
        for idx,(vx,vy) in enumerate([(-81,204),(77,194),(-48,225)]):
            secs=t-40.21-.05*idx
            if 0<secs<.68:
                kernel(tubx-31+idx*26+vx*secs,tuby-19-vy*secs+345*secs**2,6)

def paint(t,j,dt,rem,p,amp,shot_gpt=False):
    im=B.copy()
    im[:186]=(34,17,25)
    stage['im']=im
    judge(t,j,dt,rem,im,amp if p=='M' else 0)
    mood='sheepish' if j in (3,6,8) else ('smug' if j==7 else None)
    if t>=39.56:
        actor(0,2.1,1,1,1,False,0,'stunned')
    else:
        actor(0,t+.25,j,dt+.1,rem,p=='G',amp if p=='G' else 0,mood)
    if shot_gpt:return im
    if t<4.95:
        actor(1,t,int(t>=.79),dt,1,False,0,'smug')
    else:
        popcorn_claude(t,im)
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
# Onsets measured from the edited, fully voiced dialogue.
onsets=[[0,.78],[0,1.37,2.29],[0,.96,1.96,2.89],[0,.91,2.23],
        [0,1.52],[0],[0,1.02,2.33,3.27],[0,1.06,2.19,3.61],
        [0,1.21,2.46],[0,1.36,2.50],[0,.68,2.14,2.91],[0],[0,.76,2.09]]
assert all(len(ts)==len(cue[3].split('|')) and ts[-1]<cue[1]-cue[0] for ts,cue in zip(onsets,cues,strict=True))

def frame(k):
    global out
    t=k/24
    j=max(m for m,row in enumerate(cues) if row[0]<=t)
    start,end,p,txt=cues[j]
    dt=t-start;rem=end-t
    shot=['bench','gpt','bench','bench','gpt','wide','bench','gpt','bench','gpt',
          'bench','gpt','bench'][j]
    if j==0 and dt>=.78:shot='claude'
    if j==1 and dt>1.32:shot='wide'
    if j==3 and dt>.92:shot='wide'
    if j==7 and 1.08<dt<2.2:shot='wide'
    if j==8 and dt>2.25:shot='wide'
    if j==9 and dt>1.28:shot='wide'
    if j==12 and dt>2.12:shot='gpt'
    if 7.02<t<8.92 or 10.89<t<12.29 or 19.53<t<21.22 or 26.27<t<27.14 or 34.57<t<36.15 or 40.16<t<41.44:
        shot='claude'
    if t>=41.44:shot='wide'
    base=paint(t,j,dt,rem,p,min(1,voice[k]*4.8),shot=='gpt')
    z,x,y={'wide':(1.05,360,492),'bench':(2.01,353,306),'gpt':(1.96,227,610),'claude':(1.68,515,656)}[shot]
    if shot=='bench' and j in (0,3,10):z=1.66
    if shot=='bench' and j in (8,12):z=2.35
    if shot=='gpt' and j in (1,7):z=1.70
    if shot=='claude' and j==0:x=487
    if shot=='wide' and t>=41.44:y=541
    if shot=='claude' and t>=4.95:
        z=1.63
        y=668
        x=525
    if shot in ('gpt','claude'):
        base[440:485,250:470]=cv.resize(base[485:491,250:470],(220,45))
    if shot=='bench':
        base[437:]=base[436]
        base[:185]=B[186]
    z+=.038*min(2,dt)+.068*math.exp(-10*dt)
    bounce=sum(9*math.sin((t-hit)*48)*math.exp(-10*(t-hit)) for hit in (.17,15.40,40.4) if t>hit)
    mat=np.float32([[z,0,350-z*x],[0,z,571-z*y+bounce]])
    out=cv.warpAffine(base,mat,(720,1280),borderMode=cv.BORDER_REPLICATE)
    out=cv.add(layer,cv.multiply(out,shade,scale=1/255))
    if shot!='wide':
        weight=np.clip((np.arange(337,dtype=np.float32)-164)/173,0,1)[:,None,None]
        out[:337]=out[:337]*weight+dark[:337]*(1-weight)
    if j in (0,1,2,5,6,8,9) and dt<.29:
        for side in (-1,1):
            for m in range(9):
                yy=350+64*m
                xx=360+side*380
                edge=360+side*(231+37*math.sin(m*19)+dt*450)
                cv.fillPoly(out,[np.int32([(xx,yy),(xx,yy+9),(edge,yy+(585-yy)*.36)])],(91,221,255),cv.LINE_AA)
    if t>=40.51:
        words('JUDGE BIKA THA',877,57,cream,568,True)
        words('YA GPT JALA THA?',951,65,lemon,564,True,pop(t-40.51))
        for cx,col in [(104,teal),(388,blue)]:
            heart=[(cx+16*math.sin(u)**3,1014-13*math.cos(u)+5*math.cos(2*u)+2*math.cos(3*u)+math.cos(4*u)) for u in np.linspace(0,2*math.pi,48)]
            cv.fillPoly(out,[np.int32(heart)],stage['c'](col[1:]),cv.LINE_AA)
        words('CHATGPT',1016,36,teal,218,x=229)
        words('GEMINI',1016,36,blue,212,x=502)
        words('LAFDA LABS',148,34,cream)
        return out
    words('CHATGPT  vs  GEMINI',145,30,cream)
    if j<2:words('JUDGE KITNE MEIN BIKA?',214,58,lemon,563,True,pop(t))
    elif j in (2,3):words('JUDGE NE BHI ROAST KAR DIYA?!',213,52,lemon,580,True,pop(t-5.02))
    elif j==4:words('NAYA NAAM?',215,55,teal,520,True)
    elif j==5:words('CLAUDE  +  GEMINI',213,53,lemon,554,True)
    elif j==6:words('CAPS LOCK  •  ON',213,51,lemon,530,True)
    elif j in (7,8):words('SCORECARD KISNE LIKHA?',214,52,lemon,565,True)
    elif j in (9,10,11):words('“HOGA” PE LAFDA!',211,54,lemon,564,True)
    elif j==12 and dt>=2.09:words('PLACEMENT  0 / 1',212,49,lemon,534,True,pop(dt-2.09))
    if rem<-.16 and j!=12:return out
    lines=txt.split('|')
    i=max(m for m,at in enumerate(onsets[j]) if dt>=at)
    color=teal if p=='G' else blue
    drop=52 if shot=='wide' else (28 if shot=='claude' else 0)
    if len(lines)==1:
        words(lines[0],905+drop,81,color,545,True,pop(dt))
    elif j in (1,8,9) and i:
        words(lines[1],868+drop,55,cream,554)
        if i==2:words(lines[2],946+drop,60,color,564,False,pop(dt-onsets[j][i]))
    elif j==3:
        words(lines[i],905+drop,72,color,548,True,pop(dt-onsets[j][i]))
    elif j==12 and i==2:
        words(lines[i],905+drop,77,lemon,554,True,pop(dt-onsets[j][i]))
    else:
        first=i//2*2
        words(lines[first],867+drop,54,cream,550)
        if i>first:words(lines[i],943+drop,57,color,563,False,pop(dt-onsets[j][i]))
    return out

if '--inspect' in sys.argv:
    samples=[.17,1.32,2.63,4.52,6.2,7.35,7.85,8.28,8.55,9.3,10.23,11.83,
             13.1,16.22,17.50,20.67,22.57,26.69,30.1,32.9,35.91,39.7,40.61,42.21]
    thumbs=[cv.resize(frame(round(t*24)),(216,384)) for t in samples]
    cv.imwrite('audio/frames05.jpg',np.vstack([np.hstack(thumbs[i:i+6]) for i in range(0,len(thumbs),6)]))
    cv.imwrite('audio/cover05.png',cv.resize(cv.imread(str(D/'cover.png')),(360,640)))
else:
    proc=sp.Popen(['../.bin/ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-','-i','audio/five.wav','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','17','-c:a','aac','-b:a','160k','-movflags','+faststart','audio/final05.mp4'],stdin=sp.PIPE)
    for k in range(len(voice)):proc.stdin.write(frame(k).tobytes())
    proc.stdin.close()
    assert proc.wait()==0
    Path('audio/final05.mp4').replace(D/'roast.mp4')
