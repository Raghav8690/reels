import cv2 as cv,numpy as np,sys,math,wave,json,functools,subprocess as sp,os
from sequence import order,appeal
order=order+appeal
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,pi
cv.setNumThreads(1)
n,wide=globals().get('scene_config') or (int(sys.argv[1]),sys.argv[2]=='wide')
W,H=(1280,720) if wide else (720,1280)
X=W//2
appeal=n>=14
ice='a7d7ff'
preview=appeal and '--preview' in sys.argv
src=('audio/layout' if preview else 'audio/m')+str(n)
title,cues=json.load(open(src+'.json'))
w=wave.open(src+'.wav')
v=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float).reshape(-1,2000)/32768
vol=np.sqrt((v*v).mean(1))
A=cv.LINE_AA
ink='161224';paper='ffefd4';gold='ffce6e';mint='64ffe0';peach='ff9164'
@functools.lru_cache(None)
def c(h):return tuple(bytes.fromhex(h)[::-1])
def pt(x,y):return (round(x),round(y))
def line(x,y,u,v,col=ink,d=4):
    cv.line(im,pt(x,y),pt(u,v),c(col),d,A)
def box(x,y,u,v,col):cv.rectangle(im,pt(x,y),pt(u,v),c(col),-1)
def oval(x,y,r,s,col,edge=0):
    cv.ellipse(im,pt(x,y),pt(r,s),0,0,360,c(col),-1,A)
    if edge:cv.ellipse(im,pt(x,y),pt(r,s),0,0,360,c(ink),edge,A)
def poly(points,col,edge=0):
    p=np.int32(points)
    cv.fillPoly(im,[p],c(col),A)
    if edge:cv.polylines(im,[p],True,c(ink),edge,A)
def paste(buf,x,y):
    h,w=buf.shape[:2];x,y=pt(x-w/2,y-h/2)
    crop=im[max(0,y):y+h,max(0,x):x+w]
    if crop.size==0:return
    b=buf[max(0,-y):max(0,-y)+len(crop),max(0,-x):max(0,-x)+crop.shape[1]]
    cv.copyTo(b[:,:,:3],b[:,:,3],crop)
@functools.lru_cache(600)
def label(txt,size,col,stroke):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
    l,t,r,b=f.getbbox(txt,stroke_width=stroke)
    img=Image.new('RGBA',(r-l+4,b-t+4))
    ImageDraw.Draw(img).text((2-l,2-t),txt,font=f,fill='#'+col,stroke_width=stroke,stroke_fill='#'+ink)
    a=cv.cvtColor(np.asarray(img),cv.COLOR_RGBA2BGRA)
    a[:,:,3]=(a[:,:,3]>95)*255
    return a
def text(txt,x,y,size,col=paper,stroke=0):paste(label(txt,size,col,stroke),x,y)
def panel(x,y,u,v):
    for i,col in enumerate(['271324','b56a3e','6a3030','34182a','8a4434','602936']):
        z=[0,3,6,11,15,18][i];box(x+z,y+z,u-z,v-z,col)
def trim(y):
    for i,col in enumerate(['2e1325','eea557','ac5434','6b3434','32182b']):box(0,y+i*5,W,y+i*5+5,col)
def plaque(x,y,w,txt,col=gold):
    box(x-w,y-19,x+w,y+19,ink);box(x-w+3,y-16,x+w-3,y+16,'c88347');box(x-w+5,y-14,x+w-5,y+14,'271829')
    for s in [-1,1]:oval(x+s*(w-11),y,2,2,gold)
    text(txt,x,y,19,col)
floor=535 if wide else 897
judge=115 if wide else 300
rail=judge+108
foot=floor+48
im=np.full((H,W,3),c('381c31'),np.uint8)
for x in range(X-960,W,120):panel(x,0,x+120,floor)
for side in (-1,1):
    x=X+side*(470 if wide else 294)
    y=judge-80
    oval(x,y+82,104,104,'ee9756',10)
    box(x-104,y+82,x+104,floor,'ffa25c')
    for i in range(12):box(x-95,y+82+i*27,x+95,y+109+i*27,['ffebac','ffe19b','ffda8a','ffd282','ffca78','ffc370','ffb866','ffb165','f6a15b','ed9057','e88048','df7344'][i])
    for dx in (-62,0,62):line(x+dx,y+5,x+dx,floor,'612d32',9)
    for dy in [80,171,262,353]:line(x-104,y+dy,x+104,y+dy,'612d32',10)
    for dx in (-125,125):
        a=x+dx
        for i,col in enumerate(['3c1b31','743535','b86a44','f1af64','c47a4b','934b3b','713133','502535']):
            box(a-32+i*8,0,a-24+i*8,floor,col)
        for j in range(3):box(a-43+j*3,y+j*10,a+43-j*3,y+10+j*10,['401c2b','e69953','803d31'][j])
trim(0);trim(floor-85)
for x in range(-50,W,100):panel(x,floor-62,x+100,floor+6)
box(0,floor,W,H,'965037')
for y in range(floor,H,40):line(0,y,W,y,'663032',3)
for x in range(-W,W*2,112):line(x,floor,X+(x-X)*2,H,'6c3435',2)
poly([(X-108,floor),(X+108,floor),(X+290,H),(X-290,H)],'592036')
for s in [-1,1]:
    line(X+s*99,floor,X+s*277,H,'d58d4a',4)
    line(X+s*93,floor,X+s*271,H,'bd6941',2)
# High-backed chair, robes and raised bench
oval(X,judge,99,95,'bd733f',6);box(X-98,judge,X+98,rail,'b76e3e')
oval(X,judge,88,84,'511934',4);box(X-87,judge,X+87,rail,'511934')
poly([(X-43,judge+39),(X-85,rail),(X+85,rail),(X+43,judge+39)],'262039',5)
poly([(X-30,judge+42),(X,rail-3),(X+30,judge+42)],paper,4)
for i in range(-1,2):panel(X-225+150*(i+1),rail,X-75+150*(i+1),floor-12)
for j,col in enumerate([ink,'f3b260','ab5638','572433',ink]):box(X-242,rail+j*6,X+242,rail+6+j*6,col)
plaque(X,rail+52,105,'JUSTICE GEMINI')
# Scales of justice
y=rail+132
oval(X,y,53,53,ink);oval(X,y,49,49,'ca7b44');oval(X,y,44,44,'522638')
line(X,y-28,X,y+25,gold);line(X-22,y+26,X+22,y+26,gold);line(X-28,y-15,X+28,y-15,gold)
for s in [-1,1]:
    u=X+s*24
    for a in [-12,12]:line(u,y-15,u+a,y+6,gold,2)
    poly([(u-14,y+5),(u+14,y+5),(u+7,y+14),(u-7,y+14)],gold)
if not wide:
    trim(161)
    box(0,24,W,161,'221529')
    text('CHATGPT',154,74,43,mint);text('VS',360,74,31,gold);text('GEMINI' if appeal else 'CLAUDE',552,74,43,ice if appeal else peach)
    text('CASE %02d    /    '%(n-9 if appeal else n)+title,X,128,25)

for s in [-1,1]:
    x=X+s*(310 if wide else 180)
    oval(x,foot+5,130,16,'512837')
    if not wide:plaque(x,foot+44,86,'CHATGPT' if s==-1 else 'CLAUDE',mint if s==-1 else peach)
if not wide:
    for y in range(1000,H):im[y]=im[y]*(1-min(.83,(y-1000)/140))
bg=im.copy()
logos=[]
for i,name in enumerate(['openai','claude-color','gemini-color']):
    a=cv.imread('assets/'+name+'.png',-1);z=[113,116,85][i]
    a=cv.resize(a,(z,z),interpolation=cv.INTER_AREA)
    if i==1:a[:,:,:3]=255
    a[:,:,3]=(a[:,:,3]>100)*255
    logos.append(a)
def limb(x,y,u,v,d):
    line(x,y,u,v,ink,d)
    oval(u,v,d//2,d//2,ink)
def judgehead(t,dt,p,amp,j,rem):
    nod=(1-cos(min(2*pi,max(0,dt-.12)*8)))*5
    y=judge+nod
    if not appeal:
        oval(X,y,65,65,paper,6);paste(logos[2],X,y-9)
        for side in [-1,1]:oval(X+side*13,y+33,4,5 if t%3>.12 else 1,ink)
        return
    active=p=='M'
    k=max(0,min(1,dt*5,rem*5+0.7)) if active else 0
    focus=1 if n==14 and j<2 else -1
    x=X+focus*(k*12+sin(t*3)*3)
    y+=4-amp*6*k
    # Raise the gavel and point across the bench on stressed words.
    for side in [-1,1]:
        reach=k if side==focus else k*.38
        sy=judge+81
        ex=X+side*99
        ey=sy+7-reach*17
        hx=ex+side*(15+46*reach)
        hy=sy+4-reach*(75+12*sin(8*t))
        limb(X+side*44,sy-16,ex,ey,21)
        limb(ex,ey,hx,hy,17)
        if side==1:
            line(hx,hy+8,hx+4,hy-49,ink,11)
            line(hx,hy+6,hx+4,hy-49,'ad5938',5)
            box(hx-22,hy-58,hx+30,hy-32,ink)
            box(hx-18,hy-54,hx+26,hy-36,'ae5233')
            box(hx-6,hy-54,hx+13,hy-36,gold)
        elif k>.48:
            limb(hx,hy,hx-33,hy+18,14)
            line(hx,hy,hx-33,hy+18,paper,7)
        oval(hx,hy,14,15,paper,4)
    oval(x,y,80,80,'5c6ef3',6)
    oval(x,y,72,72,'f8f4ff')
    paste(logos[2],x,y-28)
    for side in [-1,1]:
        u=x+side*20
        oval(u,y+24,12,10 if t%3>.10 else 2,'ffffff',3)
        if t%3>.1:oval(u+focus*4,y+26,5,7,ink)
        line(u-side*13,y+10+k*5,u+side*12,y+9-k*6,ink,6)
    if active and amp>.07:
        oval(x,y+49,14+amp*4,4+amp*10,ink)
        line(x-8,y+47-amp*6,x+8,y+47-amp*6,paper,3)
        if amp>.5:oval(x,y+55,8,3,'ff5685')
    else:cv.ellipse(im,pt(x,y+44),pt(16,9),-10,5,162,c(ink),4,A)
def trophy(x,y):
    for side in [-1,1]:
        oval(x+side*28,y+8,15,18,gold,4)
        oval(x+side*28,y+8,7,9,ink)
    line(x,y+18,x,y+57,ink,17);line(x,y+18,x,y+57,gold,10)
    poly([(x-32,y-8),(x+32,y-8),(x+23,y+23),(x,y+38),(x-23,y+23)],'ffb727',5)
    line(x-26,y-2,x+26,y-2,'fff7a8',5)
    text('1',x,y+12,26,ink)
    box(x-27,y+50,x+27,y+67,ink)
    box(x-20,y+55,x+20,y+62,gold)
def bench_gaze(i,t):
    if i: return 0.
    # Hold eye contact through replies. Ease back toward Claude after a direct address.
    if appeal: return 1.
    for first,last in {1:[(0,1)],13:[(3,6)]}.get(n,[]):
        start,end=cues[first][0],cues[last][1]
        u=max(0., min(1.,(t-start+.35)/.24,(end+.34-t)/.29))
        if u: return u*u*(3-2*u)
    return 0.

def actor(i,t,j,dt,rem,active,amp,expression=None,cup_lift=0):
    global im
    gaze=bench_gaze(i,t)
    s=1-2*i; accent=[mint,peach][i];base=['008c7a','df582d'][i]
    x=X-s*(310 if wide else 180);y=foot
    beat=sin(t*10+i)
    turn=max(0,min(1,dt*6,rem*6+.8))
    k=turn if active else 0
    if expression=="sheepish": k*=.12
    shock=(1 if not active else 0)*max(0,1-abs(rem-.02)*2)
    lean=s*(k*(19+beat*5)-shock*14+3*sin(t*3+i))
    hip=y-99
    top=hip-102+4*sin(t*4+i)-amp*8
    if not wide:top-=28
    a=x+lean; h=a+lean*.42; b=top-105
    h-=s*gaze*8
    b-=gaze*(6+2*k)
    for d in [-1,1]:
        u=x+52*d
        limb(x,hip,x+35*d,hip+43,16);limb(x+35*d,hip+43,u,y-11,16)
        oval(u+7*s,y-8,27,11,base,5);line(u-18+7*s,y-4,u+18+7*s,y-4,paper,3)
    limb(x,hip,a,top-13,21)
    pose=(j+i+n)%4
    for d in [-1,1]:
        f=d*s
        e=a+f*56; ey=top+52
        u=a+f*43; v=top+95
        won=appeal and i==1 and d==1 and (n!=14 or j>=1)
        if won:
            u=a-100+36*cup_lift;v=top+35+sin(t*4)*6-48*cup_lift
            e=a-44;ey=top+62
            trophy(u,v-46)
        elif d==1:
            reach=[135,105,68,126][pose]
            lift=[-25,17,-49,-5][pose]
            reach+=gaze*(129-reach)
            lift-=gaze*(54+lift+14*(pose==2))
            u+=s*k*(reach-43+10*beat);v+=k*(lift-95+beat*12-amp*11)
            e+=s*k*(reach*.48-56);ey-=k*(31+beat*8)
            if not active:v-=shock*72
        else:
            u+=f*k*(64 if pose==1 else 6);v-=k*(91 if pose==1 else 26);e+=f*12
        limb(a,top,e,ey,14);limb(e,ey,u,v,14)
        if k>.48 and (d==1 or pose==1):
            for m in range(1 if pose in (0,2) else 3):
                dx,dy=[(32,-13),(29,-17+m*13),(10,-34),(31,-22+m*13)][pose]
                if gaze and d==1:
                    angle=math.atan2(judge-v,X-u)+(.21*(m-1) if pose in (1,3) else 0)
                    dx+=gaze*(f*36*cos(angle)-dx)
                    dy+=gaze*(36*sin(angle)-dy)
                for col,width in [(ink,14),(paper,6)]:line(u,v,u+dx*f,v+dy,col,width)
        oval(u,v,15,15,paper,5)
    poly([(a-21,top-9),(a+21,top-9),(x+23,hip-6),(x-23,hip-6)],base,5)
    poly([(a-14,top),(a+14,top),(a,top+26)],paper,3)
    poly([(a,top+13),(a+8,top+24),(a-s*6,top+64),(a-s*16,top+54)],ink)
    if gaze:
        # Draw the head separately so the neck stays anchored while the chin lifts.
        canvas=im
        cx,cy=pt(h,b)
        tilt=s*gaze*((16 if wide else 27)+2.3*sin(4*t)+k*3)
        im=np.zeros((218,218,3),np.uint8)
        h=b=109
    oval(h,b,98,98,base,7);oval(h,b,90,90,accent);oval(h,b+3,87,86,base)
    paste(logos[i],h+s*7,b-29)
    face=h+s*(19+gaze*7)
    if expression=="sheepish":
        poly([(h-65,b+5),(h-73,b+21),(h-65,b+27),(h-57,b+21)],'89edff',2)
    for d in [-1,1]:
        u=face+d*25
        blink=(t+i*.83)%2.83<.1
        if blink:line(u-12,b+37,u+12,b+37,ink,5)
        else:
            oval(u,b+37,15,13+shock*4,'ffffff',3);oval(u+s*(5+gaze*(3 if wide else 1)),b+38-gaze*(4 if wide else 5),6,7,ink)
        if not blink and expression in ('sheepish','stunned'):
            oval(u,b+37,15,16,'ffffff',3)
            oval(u+2,b+(45 if expression=='sheepish' else 35),5,6,ink)
        r=7*k+2-6*shock if active else 4*d-7*shock
        if expression in ('sheepish','stunned'): r=-6
        if expression=='smug' and d==1: r=-5; u+=1
        line(u-d*15,b+20+r,u+d*14,b+20-r,ink,7)
    if appeal and i==1 and (n!=14 or j>=1):
        for sign in (-1,1):
            u=face+sign*24
            box(u-22,b+25,u+22,b+42,ink)
            oval(u,b+40,22,14,ink)
            line(u-10,b+44,u+1,b+31,'716995',4)
        line(face-15,b+32,face+15,b+32,ink,6)
    if active and amp>.09:
        oval(face,b+66,18+amp*5,5+amp*14,ink)
        if amp>.42:oval(face,b+71+amp*5,11,4,'fe6675')
        line(face-11,b+65-amp*9,face+11,b+65-amp*9,paper,4)
    elif expression in ('sheepish','stunned'):line(face-12,b+64,face+12,b+64,ink,5)
    elif shock>.45:oval(face,b+67,8,10,ink)
    else:cv.ellipse(im,pt(face,b+61),pt(21,10),s*-10,10,161, c(ink),4,A)
    if gaze:
        rot=cv.getRotationMatrix2D((109,109),tilt,1.)
        head=cv.warpAffine(im,rot,(218,218))
        im=canvas
        region=im[cy-109:cy+109,cx-109:cx+109]
        cv.copyTo(head,head[:,:,1].copy().clip(0,1),region)
def captions(en,frac,p):
    chunks=[];q=''
    for word in en.split():
        if len(q+' '+word)>24 or (len(q)>10 and q[-1] in '.?!,'):
            chunks.append(q);q=''
        q=(q+' '+word).strip()
    chunks.append(q)
    idx=np.searchsorted(np.cumsum(list(map(len,chunks))),frac*sum(map(len,chunks)))
    msg=chunks[min(idx,len(chunks)-1)]
    size=41 if wide else 46
    while label(msg,size,paper,5).shape[1]> (820 if wide else W-92):size-=2
    text(msg,X,674 if wide else 1068,size,{'G':mint,'M':ice,'C':peach}[p],5)
def frame(k):
    global im
    im=bg.copy();t=k/24
    j=max(i for i,row in enumerate(cues) if row[0]<=t or i==0)
    start,end,p,en=cues[j];dt=t-start;rem=end-t
    if n==13 and j in [4,5,6]:
        judgehead(t,max(0,1.26-rem),p,0,j,rem)
    else:
        judgehead(t,dt,p,min(1,vol[k]*4),j,rem)
    for i in [0,1]:
        actor(i,t,j,dt,rem,'GC'[i]==p,min(1,vol[k]*4) if 'GC'[i]==p else 0)
    if wide:
        # A modest push on the last phrase of a jab, followed by a pullback.
        strength=max(0,min(1,dt*2,(rem+0.15)*3,(1.9-rem)*1.3))
        if j%3!=0 or j+1==len(cues):
            scale=1+strength**2*(3-2*strength)*.085
            dx=round(W-W/scale); dy=round(H-H/scale)
            left=round(dx*(.19 if p=='G' else (.5 if p=='M' else .81)))
            top=round(dy*(.05 if appeal else .27))
            im=cv.resize(im[top:top+H-dy,left:left+W-dx],(W,H))

        plaque(130,647,86,'CHATGPT',mint)
        plaque(W-130,647,86,'CLAUDE',peach)
        text('AI COURT   /   %02d'%(order.index(n)+1),152,51,22,paper,4)
        text(title,W-195,51,21,gold,4)
    if appeal:
        if n==17 and j==9 and rem<.22:
            plaque(X,rail+108,124,'LIMIT REACHED','ff887a')
        if n==18 and j>=11:
            plaque(X,rail+106,128,'CLAUDE   /   1 MSG',peach)
    frac=max(0,min(.999,dt/(end-start)))
    if preview and p=='M' and dt>=0 and rem>-.10:
        # Silent storyboard of the judge's lines while casting is pending.
        words=en.split()
        groups=[]
        while words:
            row=words.pop(0)
            while words and len(row)+1+len(words[0])<=25:
                row+=' '+words.pop(0)
            groups.append(row)
        pages=[groups[i:i+2] for i in range(0,len(groups),2)]
        page=pages[min(len(pages)-1,int(frac*len(pages)))]
        y=rail+45 if not wide else rail+155
        w=245 if not wide else 193
        for inset,col in [(0,ink),(6,ice),(10,'181632')]:
            box(X-w+inset,y-55+inset,X+w-inset,y+55-inset,col)
        poly([(X-19,y-52),(X+19,y-52),(X,y-74)],ice)
        text('GEMINI',X,y-33,15,ice)
        for index,msg in enumerate(page):
            size=25 if not wide else 23
            while label(msg,size,paper,0).shape[1]>w*2-32:size-=1
            text(msg,X,y+9+30*(index-(len(page)-1)/2),size,paper)
    elif dt>=0 and rem>-.10:captions(en,frac,p)
    return im
if __name__!='__main__':
    pass
elif sys.argv[3]=='test':
    cv.imwrite('audio/'+sys.argv[2]+'.jpg',frame(int(sys.argv[4])))
else:
    proc=sp.Popen(['../.bin/ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-i',src+'.wav','-c:v','libx264','-threads','3','-preset','veryfast','-crf','22','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',sys.argv[3]],stdin=sp.PIPE)
    for k in range(len(vol)):proc.stdin.write(frame(k).tobytes())
    proc.stdin.close();sys.exit(proc.wait())
