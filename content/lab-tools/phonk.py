# Original drift-phonk beat, numpy only. 130 BPM, F minor. Writes phonk.wav (48k stereo)
import numpy as np, soundfile as sf, sys
SR=48000; BPM=130; B=60/BPM; DUR=float(sys.argv[1]) if len(sys.argv)>1 else 32
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def add(sig,t,g=1.0,pan=0.0):
    i=int(t*SR); 
    if i>=N: return
    s=sig[:N-i]*g; L[i:i+len(s)]+=s*(1-max(pan,0)); R[i:i+len(s)]+=s*(1+min(pan,0))
def env(n,a=0.002,d=0.2):
    t=np.arange(n)/SR; e=np.minimum(t/a,1)*np.exp(-t/d); return e
def kick():
    n=int(.45*SR); t=np.arange(n)/SR; f=45+120*np.exp(-t*30)
    ph=2*np.pi*np.cumsum(f)/SR; return np.tanh(2.5*np.sin(ph)*np.exp(-t*7))
def clap():
    n=int(.25*SR); x=rng.standard_normal(n)
    from scipy.signal import butter,lfilter
    b,a=butter(2,[900/(SR/2),5000/(SR/2)],'band'); x=lfilter(b,a,x)
    e=np.zeros(n)
    for o in (0,.011,.022): e+=env(n-int(o*SR),.001,.05) if False else 0
    t=np.arange(n)/SR; e=np.exp(-t*18)+0.6*np.exp(-np.maximum(t-.012,0)*40)*(t>.012)
    return 0.8*x*e/np.max(np.abs(x))
def hat(d=.04):
    from scipy.signal import butter,lfilter
    n=int(d*4*SR); x=rng.standard_normal(n); b,a=butter(2,7000/(SR/2),'high'); x=lfilter(b,a,x)
    return x*np.exp(-np.arange(n)/SR/d)*0.35
def cowbell(f):
    n=int(.35*SR); t=np.arange(n)/SR
    s=np.sign(np.sin(2*np.pi*f*t))*0.5+np.sign(np.sin(2*np.pi*f*1.48*t))*0.5
    from scipy.signal import butter,lfilter
    b,a=butter(2,[400/(SR/2),4000/(SR/2)],'band'); s=lfilter(b,a,s)
    return 0.55*s*np.exp(-t*9)
def b808(f,d):
    n=int(d*SR); t=np.arange(n)/SR; fr=f*(1+0.8*np.exp(-t*40))
    ph=2*np.pi*np.cumsum(fr)/SR; s=np.sin(ph)
    return np.tanh(3*s)*np.minimum(t/.005,1)*np.exp(-t/ max(d,0.3)*1.2)*0.75
def pad(f,d):
    n=int(d*SR); t=np.arange(n)/SR; s=sum(np.sin(2*np.pi*f*m*t+ m) /m for m in (1,1.5,2,3))
    return 0.12*s*np.minimum(t/0.6,1)*np.minimum((d-t)/0.6,1)
# F minor: F2=87.3. Cowbell riff in F minor (Hz around 500-900)
notes={'F':698.5,'Ab':830.6,'C':523.3,'Eb':622.3,'G':784.0,'Db':554.4}
riff=['F','F','Ab','F','C','Eb','F','Db','F','F','Ab','G','F','Eb','C','C']
bars=int(DUR/(4*B))+1
intro=4*B*2  # 2 bars intro (pad + cowbell only), drop at bar 3
for bar in range(bars):
    t0=bar*4*B
    add(pad(87.3*2 if bar%2==0 else 77.8*2,4*B),t0,1.0)
    for i,nm in enumerate(riff):
        tt=t0+i*B/4
        if i%16 in (0,3,6,8,10,11,14): add(cowbell(notes[nm]),tt,0.9 if bar*4*B>=intro else 0.6,pan=0.25 if i%2 else -0.25)
    if t0<intro: continue
    for k in (0,1.5,2.5,3): add(kick(),t0+k*B,0.9)
    add(clap(),t0+B,0.8); add(clap(),t0+3*B,0.8)
    root=87.3/2*(1 if bar%2==0 else 0.891)
    add(b808(root,1.4*B),t0,1.0); add(b808(root,0.9*B),t0+1.5*B,0.9); add(b808(root*1.19,1.2*B),t0+2.5*B,0.9)
    for h in range(8):
        add(hat(),t0+h*B/2,0.8,pan=0.3)
    if bar%2==1:
        for h in range(6): add(hat(.02),t0+3*B+h*B/6,0.7,pan=0.3)
mix=np.stack([L,R],1); mix=np.tanh(mix*1.1); mix/=np.max(np.abs(mix))*1.12
fade=int(1.0*SR); mix[-fade:]*=np.linspace(1,0,fade)[:,None]
sf.write('phonk.wav',mix,SR); print('phonk', DUR,'s drop at',intro)
