"""Render the widescreen special as matched scenes with a single audio clock."""
from open_mic import ROOT, FFMPEG, face, emotions, scene
from salary_emi import Comic, hip, elbow, wrist, turn
from performance import seconds
from pathlib import Path
import json, math, subprocess, sys
import cv2 as cv
import numpy as np

cv.setNumThreads(1)
D=Path(ROOT)/'youtube/lala-company'
WORK=D/'audio'
WORK.mkdir(exist_ok=True)
FPS=24
scenes=json.loads((D/'scenes.json').read_text())
starts=[round(t*FPS) for t,d in scenes]
starts.append(round(sum(scenes[-1])*FPS))
# All performance cues are relative to the start of their respective scene.
directions=[
'0 story 3 firm 6.8 sheepish 10 doubt 12 flat 14 wry 17 story 21 bright 24 flat 27 doubt 30 story 34 firm',
'0 bright 2 story 5 doubt 8 bright 11 wry 13 firm 16 stern 19 flat 22 story 25 wry 26 doubt 30 firm 33 flat',
'0 story 2.5 stern 5 wry 8 story 11.6 shock 13 bright 18 sheepish 20 bright 22 flat 25 stern 29 doubt 31.3 flat 33 wry',
'0 story 4 stern 6 sheepish 9 bright 12 story 15 wry 17 shock 20 stern 22 sheepish 25 story 27 firm 29 doubt 33 bright',
'0 firm 3.6 flat 6 story 9 bright 12 shock 15 sheepish 17 story 21 doubt 24 flat 27 wry 30 stern 32 doubt',
'0 doubt 5 bright 6.4 aside 9 stern 12 wry 15 firm 17 sheepish 20 bright 23 story 25 shock 27 flat 28 doubt 30 stern 32 story 34 wry',
'0 firm 4 story 7 bright 10 flat 13 sheepish 16 wry 18 story 22 bright 25 story 29 sheepish 33 flat',
'0 story 3 stern 5 sheepish 9 aside 11 stern 15 story 18 firm 21 shock 24 flat 28 stern 31 doubt 33 shock',
'0 story 3 aside 6 firm 8 doubt 11 bright 14 shock 16 wry 18 story 22 stern 26 shock 30 wry 33 firm',
'0 story 3 bright 6 firm 8 sheepish 9 sleepy 11.6 bright 15 firm 17 sleepy 18.6 shock 21 flat 23 doubt 25 stern 28 firm 31 flat 33 doubt 35 wry',
'0 story 4 sheepish 8 bright 12 firm 14 story 18 wry 20 bright 23 doubt 26 flat 27.6 sheepish 31 firm 34 story 36.8 flat 40 bright']
expressions=dict(emotions,sleepy=(0,2,.11,0,9))
events=[]
for (start,_),row in zip(scenes,directions):
    parts=row.split()
    events.extend((start+float(x),expressions[y]) for x,y in zip(parts[::2],parts[1::2]))
times,values=zip(*events)
values=np.asarray(values)
rng=np.random.default_rng(8)
blinks=np.cumsum(rng.uniform(2.25,5,145))
subs=[block.splitlines() for block in (D/'subtitles.srt').read_text().strip().split('\n\n')]
beats=np.array([seconds(sub[1].split()[0]) for sub in subs])
# The last reply is held still, then an appreciative nod.
holds=[(11.88,13.5),(104,105.6),(226.98,227.78),(397.6,400.45)]
def pose(t):
    j=max(0,np.searchsorted(beats,t+.13)-1)
    u=t-beats[max(0,j)]
    accent=math.exp(-((u-.42)/.46)**2)
    direction=(-1 if j%3==1 else 1)
    k=min(1,min(max(a-t,t-b,0) for a,b in holds)*2)
    lean=(.92*math.sin(t*1.22)+.65*math.sin(t*.55)+direction*accent)*k
    shrug=accent*(.45+.4*math.sin(j*1.6))+.22*math.sin(t*2.2)
    if 58.3<t<62.2:
        shrug+=.48*math.sin((t-58.3)*8)
    return lean,k*(9*shrug-2),k*(6*shrug+3*math.sin(t*1.5)),round(k*(1.8*math.sin(2*t)-4*shrug)+6*math.exp(-((t-401)/.43)**2))

def transform(img,angle,pivot,dy=0):
    m=cv.getRotationMatrix2D(pivot,angle,1)
    m[1,2]+=dy
    return cv.warpAffine(img,m,(img.shape[1],img.shape[0]))
def over(base,layer):
    cv.copyTo(layer[:,:,:3],cv.threshold(layer[:,:,3],125,255,cv.THRESH_BINARY)[1],base)

def setup():
    global body,hand,back,tile,wide,energy,low
    stage,tile=scene()
    rig=Comic(stage,tile)
    back=np.asarray(rig.back)
    body=np.dstack((rig.source,rig.body))
    hand=np.asarray(rig.palm)
    # Extend the curtains and footlights beyond the portrait stage, without repeating props.
    raw=np.asarray(stage)
    wide=np.zeros((1717,3200,3),np.uint8)
    for edge,strip in [(0,raw[:,:72][:,::-1]),(2140,raw[:,1012:][:,::-1])]:
        extension=cv.resize(np.concatenate([strip,strip[:,::-1]]*2,axis=1),(1060,1717))
        if edge==0:extension=extension[:,::-1]
        wide[:,edge:edge+1060]=extension
    wide[:,1060:2140]=raw
    # Keep floorboards continuous and let the house lights fall off at both sides.
    for i in range(1,701):
        k=min(1,i/230)
        for edge,sign in [(1060,-1),(2139,1)]:
            dst=edge+sign*i
            wide[1045:,dst]=wide[1045:,edge-sign*(i%65)]*(1-k)+wide[1045:,dst]*k
    shade=np.clip((np.abs(np.arange(3200)-1600)-403)/930,0,1)
    wide[:]=(wide*(1-.88*shade**.8)[None,:,None]).astype('uint8')
    energy,low=np.load(D/'mouth.npy')
def picture(n):
    t=n/FPS
    lean,arm,tilt,drop=pose(t)
    a=body.copy()
    a[15:315,50:350,:3]=np.asarray(face(tile,t,float(energy[n]),low[n],times,values,blinks))
    b=back.copy()
    x,y=turn((106,355),hip,lean)
    curve=np.array([(x*(1-u)**2+2*(x-22)*u*(1-u)+77*u*u,(y+drop)*(1-u)**2+842*u*(1-u)+584*u*u) for u in np.linspace(0,1,36)],np.int32)
    cv.polylines(b,[curve],False,(16,7,10),5,cv.LINE_AA)
    palm=transform(hand,tilt,wrist)
    cv.line(palm,elbow,wrist,(15,6,8,255),15,cv.LINE_AA)
    cv.line(palm,elbow,wrist,(255,225,190,255),7,cv.LINE_AA)
    palm=transform(palm,arm,elbow)
    cv.copyTo(a,cv.threshold(a[:,:,3],120,255,cv.THRESH_BINARY)[1],palm)
    over(b,transform(palm,lean,hip,drop))
    wide[350:950,1360:1910]=b
    # Continuous eased camera moves. No change of framing on a scene boundary.
    keys=[(0,2080),(9,1130),(19,2170),(38,2050),(60,1410),(82,1510),(101,1220),(117,1810),(131,1300),(154,2070),(178,1370),(205,1210),(228,1640),(247,1190),(266,1340),(281,1980),(302,1310),(324,1870),(341,1300),(364,2050),(381,1470),(399,1160),(404,2060)]
    j=max(0,min(len(keys)-2,np.searchsorted([p[0] for p in keys],t)-1))
    (l,w1),(r,w2)=keys[j:j+2]
    u=min(1,(t-l)/(r-l))
    w=w1+(w2-w1)*u*u*(3-2*u)
    h=w*9/16
    x=1588+41*math.sin(t*.127)-w/2
    y=320-226*min(1,max(0,(w-1230)/650))
    return cv.warpAffine(wide,np.array([[w/1280,0,x],[0,h/720,y]]),(1280,720),flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP)
def encode(j):
    dst=WORK/f'scene-{j:02}.mp4'
    args=[FFMPEG,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(FPS),'-i','-',
          '-vf',"setpts=PTS+"+str(starts[j])+",subtitles=subtitles.srt:force_style='Fontname=DejaVu Sans,Fontsize=16,Bold=1,Outline=1.6,Shadow=0.6,MarginV=23',setpts=PTS-STARTPTS",
          '-c:v','libx264','-threads','2','-crf','19','-preset','veryfast','-pix_fmt','yuv420p',str(dst)]
    with subprocess.Popen(args,stdin=subprocess.PIPE,cwd=D) as proc:
        for n in range(starts[j],starts[j+1]):
            proc.stdin.write(picture(n).tobytes())
    if proc.returncode:raise RuntimeError(j)
    print('scene',j+1,flush=True)
def join():
    (WORK/'list.txt').write_text(''.join(f"file 'scene-{i:02}.mp4'\n" for i in range(len(scenes))))
    subprocess.run([FFMPEG,'-v','error','-y','-f','concat','-i','audio/list.txt','-i','performance.wav',
                    '-c:v','copy','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart','lala-company.mp4'],cwd=D,check=True)
if __name__=='__main__':
    from multiprocessing import get_context
    if 'join' in sys.argv: join()
    elif 'preview' in sys.argv:
        setup()
        for n in [0,19,106,205,399]:
            ImageArray=picture(n*FPS)
            cv.imwrite(f'/tmp/show{n}.jpg',cv.resize(ImageArray,(640,360))[:,:,::-1])
    else:
        selection=range(len(scenes)) if not sys.argv[1:] else [int(i)-1 for i in sys.argv[1:]]
        with get_context("spawn").Pool(3,initializer=setup) as pool:pool.map(encode,selection)
        if not sys.argv[1:]:join()
