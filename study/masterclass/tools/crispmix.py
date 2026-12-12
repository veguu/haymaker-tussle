"""A stereo mix with a finish on every hit, built to match measured JoJo and JJK sound design (tools/crisp.py).
Those hits are wide (0.2 to 0.45), carry deep bass (-1 to -4 dB), keep their top end and ring for about a second. Mine were mono, thin, dulled and dry."""
import glob, os, subprocess, wave
import numpy as np
SR=48000; LIB=os.path.expanduser("~/SFX Library")
def load(name,a=0.,b=None):
    """a file in out/sfx (any folder), or part of a name in the sound library. Always stereo, full quality"""
    f="out/sfx/%s.wav"%name
    if not os.path.exists(f): f=next(p for p in glob.glob(LIB+"/**/*.wav",recursive=True) if name in os.path.basename(p))
    c=["ffmpeg","-v","error","-ss",str(a),"-i",f]+(["-t",str(b-a)] if b else [])+["-vn","-ac","2","-ar",str(SR),"-f","f32le","-"]
    x=np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).reshape(-1,2).astype(float); p=np.abs(x).max(); x=x/p
    on=int((np.abs(x).max(1)>.02).argmax()); return x[max(0,on-96):]                  # starts on its first sample
def band(x,lo=0,hi=0,order=4):
    n=len(x)+4800; f=np.fft.rfftfreq(n,1/SR)+1e-6; g=np.ones_like(f)
    if lo: g/=1+(lo/f)**order
    if hi: g/=1+(f/hi)**order
    return np.fft.irfft(np.fft.rfft(x,n,axis=0)*g[:,None],n,axis=0)[:len(x)]
def fade(x,seconds,out=.1):
    n=int((seconds+out)*SR); x=np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n].copy(); k=int(seconds*SR); x[k:]*=np.cos(np.linspace(0,np.pi/2,n-k))[:,None]; return x
_rng=np.random.default_rng(4)
def finish(x,at=0.,crack=.5,sub=.55,f=(95,42),long=.38,room=.16,tail=.7,glue=1.5):
    """at = where the hit lies in the sound, in seconds. crack = a sharper front; sub = a short low thump; room = a bright stereo tail; glue = denser"""
    n=len(x)+int(tail*1.4*SR); y=np.zeros((n,2)); y[:len(x)]=x; i=int(at*SR); t=np.arange(n-i)/SR
    if crack: h=band(y,lo=3500); e=np.zeros(n); e[i:]=np.exp(-t/.022); y+=h*(e*crack*2.2)[:,None]
    if sub: p=2*np.pi*np.cumsum(f[1]+(f[0]-f[1])*np.exp(-t/.045))/SR; s=np.tanh(1.6*np.sin(p))*np.minimum(1,t/.004)*np.exp(-t/(long*.5)); y[i:]+=(s*sub)[:,None]
    if room:
        k=int(tail*SR); ir=_rng.standard_normal((k,2))*np.exp(-np.arange(k)/SR/(tail/5))[:,None]; ir[:int(.006*SR)]=0; ir=band(ir,lo=350,hi=9500); ir/=np.sqrt((ir**2).sum(0)); m=n+k
        y+=room*np.fft.irfft(np.fft.rfft(y,m,axis=0)*np.fft.rfft(ir,m,axis=0),m,axis=0)[:n]*1.6
    if glue: y=np.tanh(y/np.abs(y).max()*glue)/np.tanh(glue)
    return y/np.abs(y).max()
class Mix:
    def __init__(s,seconds): s.x=np.zeros((int(seconds*SR),2))
    def put(s,x,frame,db,at=0.):
        """the moment `at` seconds into the sound lands on that frame"""
        i=int(frame/60*SR-at*SR); x=x/np.abs(x).max()*10**(db/20)
        if i<0: x,i=x[-i:],0
        x=x[:max(0,len(s.x)-i)]; s.x[i:i+len(x)]+=x
    def hush(s,a,b):
        """quiet between two frames: what comes next needs something to be loud against"""
        i,j=int(a/60*SR),int(b/60*SR); k=min(1400,i); s.x[i-k:i]*=np.linspace(1,0,k)[:,None]; s.x[i:j]=0
    def save(s,name,gain=1.):
        y=s.x*gain; n=int(.4*SR); y[-n:]*=np.linspace(1,0,n)[:,None]
        with wave.open("out/sfx/%s.wav"%name,"wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-.98,.98)*32767).astype(np.int16).tobytes())
def top(x):
    """where the loudest moment starts, in seconds"""
    e=np.convolve(np.abs(x).max(1),np.ones(240)/240,"same"); k=int(e.argmax()); j=k
    while j>0 and e[j]>.25*e[k]: j-=1
    return j/SR
CRACKS=dict(electric=("ELECMisc_Impact Electric Tonal",0,.6),snap=("Transition Frantic Shaker Snap",.15,1.),slice=("DSGNStngr_Action Deploy Units Sword",.1,1.2),shimmer=("DSGNStngr_Power Up Bright",0,1.1),punch=("FGHTImpt_Combat Punch Impact Light Hit",0,.7))
def hit(body,crack=None,level=.5,long=.12,bass=1.):
    """a designed hit: one body, with the first instant of a bright sound on its front. Both start together"""
    b=load(body) if isinstance(body,str) else body
    if bass!=1.: b=b+(bass-1)*band(b,hi=120)
    if not crack: return b/np.abs(b).max()
    c=load(*CRACKS[crack]); i=max(0,int((top(c)-.004)*SR)); c=band(c[i:i+int((long+.15)*SR)],lo=1400); c=fade(c,long,.14); c/=np.abs(c).max()
    k=int(top(b)*SR); y=np.zeros((max(len(b),k+len(c)),2)); y[:len(b)]=b/np.abs(b).max(); y[k:k+len(c)]+=c*level; return y/np.abs(y).max()
