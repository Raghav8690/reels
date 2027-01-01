import sys,json,numpy as np,wave,os
R=48000
def read(name):
    w=wave.open(name)
    assert w.getframerate()==R
    return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float).reshape(-1,w.getnchannels()).mean(1)/32768
def rms(a,n=480):
    return np.sqrt(np.mean(a[:len(a)//n*n].reshape(-1,n)**2,axis=1))
def voice(p,n):
    f='audio/'+(('Gb' if n==9 else 'Ga') if p=='G' else 'C')+str(n)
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
        if p=='G' and n==8 and l < 17*R < h:
            z=np.r_[a[l:int(16.68*R)],a[int(17.78*R):h]]
        v=rms(z)
        q=np.percentile(v,92)
        ix=np.where(v>q*.044)[0]
        z=z[max(0,(ix[0]-7)*480):(ix[-1]+12)*480].copy()
        z[:720]*=np.linspace(0,1,720)
        z[-960:]*=np.linspace(1,0,960)
        yield z*.19/q
def mix(n):
    lines=open(str(n)+'.txt').read().strip().splitlines()
    title=lines.pop(0)
    src={p:voice(p,n) for p in 'GC'}
    parts=[]; cues=[]; t=.14
    for j,line in enumerate(lines):
        p,s,en,hi=line.split('|')
        z=next(src[p])
        pause=.085 if len(en)>19 else .13
        if j==len(lines)-1:pause=1.04
        elif en.endswith('...'):pause=.23
        elif j in (2,5,8):pause=.31
        parts.append((t,z))
        cues.append([round(t,3),round(t+len(z)/R,3),p,en])
        t+=len(z)/R+pause
    a=np.zeros(int(np.ceil(t*24))*2000)
    for t,z in parts:a[round(t*R):round(t*R)+len(z)]+=z
    # Low, short reflections keep both at the same bench distance.
    dry=a.copy()
    for ms,gain in [(31,.052),(49,.034),(72,.02),(101,.014)]:
        a[48*ms:]+=dry[:-48*ms]*gain
    a=np.tanh(a*1.32)
    name='audio/m'+str(n)
    with wave.open(name+'.wav','wb') as w:
        w.setparams((1,2,R,0,'NONE',''))
        w.writeframes((a*31800).astype('<i2').tobytes())
    json.dump([title,cues],open(name+'.json','w'))
    print(n,title,len(a)/R)
for n in sys.argv[1:]:mix(int(n))
