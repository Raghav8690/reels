"""Run from ai-court with PYTHONPATH=../.bin/pylib python3 shorts/02/remake.py"""
import csv, json, wave, sys, subprocess as sp, functools, math
from pathlib import Path
import numpy as np, cv2 as cv
from PIL import Image, ImageDraw, ImageFont
D=Path('shorts/02')
R=48000
@functools.lru_cache(None)
def source(n):
    with wave.open(f'audio/m{n}.wav') as w:
        assert w.getframerate()==R and w.getnchannels()==1
        return np.frombuffer(w.readframes(w.getnframes()),'<i2')
def original_lana(line):
    # Match Claude's final two syllables in "hilaana" from scene 13.
    word=source('13')[round(22.135*R):round(22.60*R)].copy()
    word[-1450:]=(word[-1450:]*np.linspace(1,0,1450)).astype('<i2')
    pcm=['-f','s16le','-ar',str(R),'-ac','1']
    audio=sp.check_output(['../.bin/ffmpeg','-v','error',*pcm,'-i','pipe:0',
                           '-af','atempo=0.77',*pcm,'pipe:1'],input=word.tobytes())
    lana=np.frombuffer(audio,'<i2')
    cut=round(.633*R)
    fade=np.linspace(0,1,round(.020*R))
    result=np.zeros_like(line)
    result[:cut]=line[:cut]
    result[cut-len(fade):cut]=line[cut-len(fade):cut]*(1-fade)+lana[:len(fade)]*fade
    result[cut:cut+len(lana)-len(fade)]=lana[len(fade):]
    return result

pieces=[]; cues=[]; cursor=0
for row in csv.reader((D/'pilot.tsv').read_text().splitlines(),delimiter='\t'):
    if not row or row[0].startswith('#'):continue
    n,l,r,g,p,txt=row
    z=source(n)[round(float(l)*R):round(float(r)*R)].copy()
    if txt=='Original lana!':
        z=original_lana(z)
    z[:240]=(z[:240]*np.linspace(0,1,240)).astype('<i2')
    z[-480:]=(z[-480:]*np.linspace(1,0,480)).astype('<i2')
    cues.append([cursor/R,(cursor+len(z))/R,p,txt])
    gap=round(float(g)*R)
    pieces.extend([z,np.zeros(gap,dtype='<i2')])
    cursor+=len(z)+gap
a=np.pad(np.concatenate(pieces),(0,-cursor%2000))
assert 30<=len(a)/R<=45
with wave.open('audio/pilot.wav','wb') as w:
    w.setparams((1,2,R,0,'NONE',''))
    w.writeframes(a.tobytes())
Path('audio/pilot.json').write_text(json.dumps(['JOKE KISNE CHURAYA?',cues]))
def stamp(t):
    ms=round(t*1000)
    return f'00:00:{ms//1000:02},{ms%1000:03}'
with (D/'script.srt').open('w') as f:
    for ix,(start,end,who,phrase) in enumerate(cues,1):
        name='Claude' if who=='C' else 'ChatGPT'
        if ix>1: print(file=f)
        print(ix,stamp(start)+' --> '+stamp(end),name+' — '+phrase.replace('|',' ').replace('/',' '),sep='\n',file=f)
print('Duration',len(a)/R)
import runpy
sys.path.insert(0,str(Path.cwd()))
actor=runpy.run_path('court.py',init_globals={'scene_config':(2,False)})['actor']
stage=actor.__globals__
B=stage['bg']
def paint(t,j,dt,rem,p,amp,both=False):
    im=B.copy()
    im[:186]=(34,17,25)
    stage['im']=im
    stage['judgehead'](t,dt,p,amp,j,rem)
    for i in [0,1]:
        speaking='GC'[i]==p
        pose=2-i if both else (1 if j==0 else j)
        actor(i,t,pose,dt+.22 if j==0 else dt,rem,speaking or both,amp if speaking or both else 0)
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
    src=paint(1.1,1,1,1,'C',.98,True)
    for i in [0,1]:
        x=180+i*360
        mask=np.uint8(np.any(src[492:975,x-180:x+180]!=B[492:975,x-180:x+180],axis=2))*255
        mask=cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((4,4),np.uint8))
        sprite=Image.fromarray(cv.cvtColor(src[492:975,x-180:x+180],cv.COLOR_BGR2RGB))
        sprite.putalpha(Image.fromarray(mask))
        sprite=sprite.resize((790,1060),Image.Resampling.LANCZOS)
        im.paste(sprite,(-148+i*590,699),sprite)
    burst(d,540,1130,132,12,ink);burst(d,540,1130,112,12,lemon)
    write(d,540,1126,'VS',80,ink,0,145,True)
    d.polygon([(75,385),(990,337),(1013,665),(92,719)],ink)
    write(d,540,457,'JOKE KISNE',159,cream,2,850,True)
    write(d,540,608,'CHURAYA?',188,lemon,3,870,True)
    for x,word,col in [(283,'CHATGPT',teal),(800,'CLAUDE',coral)]:
        d.rounded_rectangle((x-210,1310,x+210,1415),18,ink)
        write(d,x,1361,word,62,col,0,373)
    d.rounded_rectangle((325,250,755,339),23,ink)
    write(d,540,295,'AI COURT   /   02',43,cream,1)
    im.save(D/'cover.png')
cover()
if '--cover' in sys.argv:sys.exit()
# The camera follows the speaker. Time each caption to the start of its phrase.
beats={1:1.30,4:.90,11:2.65,14:.95}
second={0:.69,2:.85,3:.94,5:1.65,6:1.25,7:.93,10:.8,13:1.43,15:.64}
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
def frame(k):
    global out
    t=k/24
    j=max(m for m,line in enumerate(cues) if line[0]<=t)
    start,end,p,txt=cues[j]
    dt=t-start;rem=end-t
    col=teal if p=='G' else coral
    base=paint(t+.52,j,dt,rem,p,min(1,rms[k]*4.4))
    # Preserve a two-shot between the close-ups and the judge's reaction.
    close=j in [0,1,3,4,7,8,10,12,13,14]
    if close:base[440:485,250:470]=cv.resize(base[484:491,250:470],(220,45))
    z=([2.03,1.83,1,1.62,1.88,1,1,1.72,2.03,1,1.88,1,2.16,1.66,2.02,1][j])
    z+=.055*min(dt,2)+(.13 if j in (0,8,12) else .05)*math.exp(-10*dt)
    x=360 if not close else (239 if p=='G' else 480)
    cy=609 if close else 552
    mat=np.float32([[z,0,346-z*x],[0,z,578-z*cy]])
    out=cv.warpAffine(base,mat,(720,1280),borderMode=cv.BORDER_REPLICATE)
    out=cv.add(layer,cv.multiply(out,shade,scale=1/255))
    if j in (0,1,4,8,12) and dt<.34:
        for side in [-1,1]:
            for m in range(9):
                yy=350+64*m
                xx=360+side*380
                edge=360+side*(209+45*math.sin(m*19)+dt*450)
                cv.fillPoly(out,[np.int32([(xx,yy),(xx,yy+9),(edge,yy+(585-yy)*.36)])],(91,221,255),cv.LINE_AA)
    if j<2:
        words('CHATGPT  vs  CLAUDE',140,32,cream)
        words('JOKE KISNE CHURAYA?',221,64,lemon,598,True,pop(t))
    elif j<=4:
        words('SABOOT  /  01',158,35,lemon)
        if j==4 and dt>.87:
            dy=int(25*math.sin(min(1,(dt-.87)*5)*math.pi))
            hand=np.int32([(306,207),(374,207),(394,246),(369,272),(353,322),(333,318),(338,272),(299,272),(290,260)])+[0,dy]
            cv.fillPoly(out,[hand.astype('int32')],(57,219,255),cv.LINE_AA)
            cv.polylines(out,[hand.astype('int32')],True,(32,15,19),6,cv.LINE_AA)
            cv.rectangle(out,(391,205+dy),(419,266+dy),(65,119,250),-1)
        else:words('Angoothe ka nishaan?' if j==3 and dt>.38 else 'Kya proof hai?',222,41,cream)
    elif j<=8:
        words('ROAST YA COPY-PASTE?' if j<7 else 'PAR ORIGINAL KISKA?',165,52,lemon,554,True)
    elif j<=11:
        words('PAR EK TWIST HAI...',158,42,lemon,590,True)
        if j>=10:words('Xerox wala joke kiska?',221,39,cream)
    elif j<15:
        words('CHATGPT  vs  CLAUDE',158,33,cream)
    else:words('TUM HO JUDGE',163,52,lemon,550,True)
    if j==7:
        words('Toh tu roz subah' if dt<1.1 else 'shutter kyun uthata',866,50,cream,555)
        if dt>1.93:words('hai mera?',937,60,col)
    elif j<15 and rem>=-.2:
        opts=txt.split('|')
        part=int(dt>=beats.get(j,999))
        lines=opts[part].split('/')
        since=dt-(beats[j] if part else 0.)
        if len(lines)==1:
            words(lines[0],908,83 if j in (4,12) else 65,col,550,j in (4,12),pop(since))
        else:
            words(lines[0],867,51,cream,556,False,pop(since))
            delay=second.get(j,.99)
            if since>=delay:words(lines[1],940,56,col,552,False,pop(since-delay))
    if j==15:
        words('Asli chor kaun hai?',860,53,cream,560)
        if dt>.55:
            words('GPT, CLAUDE YA DONO?',943,59,lemon,564,True,pop(dt-.55))
        if dt>1.33:words('Comment mein faisla do',1013,32,cream)
    return out
if '--inspect' in sys.argv:
    for i,t in enumerate([.88,3.88,5.95,8.04,9.8,14.95,17.6,19.2,22,26,28.6,30.92,35.2,38.2]):
        cv.imwrite('audio/check%02d.jpg'%i,cv.resize(frame(round(t*24)),(270,480)))
else:
    proc=sp.Popen(['../.bin/ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','720x1280','-r','24','-i','-','-i','audio/pilot.wav','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','17','-c:a','aac','-b:a','160k','-movflags','+faststart',str(D/'roast.mp4')],stdin=sp.PIPE)
    for k in range(len(rms)):proc.stdin.write(frame(k).tobytes())
    proc.stdin.close()
    assert proc.wait()==0
