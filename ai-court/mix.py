import sys,json,numpy as np,wave,os
R=48000
def read(name):
    w=wave.open(name)
    assert w.getframerate()==R
    return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float).reshape(-1,w.getnchannels()).mean(1)/32768
def rms(a,n=480):
    return np.sqrt(np.mean(a[:len(a)//n*n].reshape(-1,n)**2,axis=1))
def voice(p,n):
    f='audio/'+(('Gb' if n in (9,15,18) else 'Ga') if p=='G' else ('Ma' if p=='M' else 'C'))+str(n)
    a=read(f+'.wav')
    ts=json.load(open(f+'.json'))
    vol=rms(a)
    cuts=[0]
    for (_,b),(c,_) in zip(ts,ts[1:]):
        i=int((b+c)*50)
        v=np.convolve(vol,np.ones(9),'same')[i-29:i+30]
        cuts.append((i-29+np.argmin(v+np.abs(np.arange(-29,30))*.001))*480)
    cuts.append(len(a))
    for l,h in zip(cuts,cuts[1:]):
        z=a[l:h]
        # A cut must be quiet on both sides, even before the fade.
        if n>=14:
            assert min(len(z),R)>R*.25
            for edge in [z[:960],z[-960:]]:
                if abs(edge).max()>.023: raise ValueError((p,n,l/R,h/R,'check cut'))
        if p=='G' and n==8 and l < 17*R < h:
            z=np.r_[a[l:int(16.68*R)],a[int(17.78*R):h]]
        v=rms(z)
        q=np.percentile(v,92)
        ix=np.where(v>q*.044)[0]
        z=z[max(0,(ix[0]-7)*480):(ix[-1]+12)*480].copy()
        z[:720]*=np.linspace(0,1,720)
        z[-960:]*=np.linspace(1,0,960)
        yield z*.19/q
def mix(n,preview=False):
    lines=open(str(n)+'.txt').read().strip().splitlines()
    title=lines.pop(0)
    src={p:voice(p,n) for p in 'GCM'}
    parts=[]; cues=[]; t=.14
    for j,line in enumerate(lines):
        p,s,en,hi=line.split('|')
        z=np.zeros(round(float(s)*R)) if preview and p=="M" else next(src[p])
        switch=j+1<len(lines) and lines[j+1][0]!=p
        pause=(.265 if switch else .16) if n<14 else (.32 if switch else .18)
        beats={14:{0:.48,1:.57,3:.52,5:.43,10:.37,11:.48},
               15:{2:.45,5:.42,8:.38,10:.62},
               16:{4:.46,9:.53,10:.41},
               17:{1:.36,4:.44,6:.46,9:.88},
               18:{1:.48,3:.44,7:.45,9:.55,10:.61,11:.61}}
        if j==len(lines)-1:pause=1.04
        elif n>=14:pause=beats[n].get(j,pause)
        elif en.endswith('...'):pause=.38
        elif j in (2,5,8):pause=.42
        parts.append((t,z))
        cues.append([round(t,3),round(t+len(z)/R,3),p,en])
        t+=len(z)/R+pause
    if n>=14: assert t<59.95,t
    a=np.zeros(int(np.ceil(t*24))*2000)
    for t,z in parts:a[round(t*R):round(t*R)+len(z)]+=z
    # Low, short reflections keep both at the same bench distance.
    dry=a.copy()
    for ms,gain in [(31,.052),(49,.034),(72,.02),(101,.014)]:
        a[48*ms:]+=dry[:-48*ms]*gain
    a=np.tanh(a*1.32)
    name=('audio/layout' if preview else 'audio/m')+str(n)
    with wave.open(name+'.wav','wb') as w:
        w.setparams((1,2,R,0,'NONE',''))
        w.writeframes((a*31800).astype('<i2').tobytes())
    json.dump([title,cues],open(name+'.json','w'))
    print(n,title,len(a)/R)
if __name__=='__main__':
    for n in sys.argv[1:]:
        if n!='--preview':mix(int(n),'--preview' in sys.argv)
