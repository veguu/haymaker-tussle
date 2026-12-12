"""How crisp is it?  python tools/crisp.py <wav ...>   the loudest hits of each file, measured the same way
attack = ms from quiet to full | air = how far the first 60 ms above 5 kHz sits under the whole hit (dB; higher = crisper) | top = the frequency 99% of the hit lies under
wide = how different left and right are (0 = mono) | dense = average under peak in the first 150 ms (dB; small = powerful) | body = length until it is 20 dB down"""
import sys,os,subprocess,warnings,numpy as np; warnings.filterwarnings("ignore")
SR=48000
def load(f): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-vn","-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def hits(x,n=6,gap=.25):
    m=np.abs(x).max(1); h=240; e=np.array([m[i:i+h].max() for i in range(0,len(m)-h,h)]); p=np.maximum.accumulate(e)*0; d=np.zeros(len(e))
    for i in range(6,len(e)-1): d[i]=e[i:i+3].max()-e[i-6:i-1].mean()
    out=[]
    for i in np.argsort(-d):
        if all(abs(i-j)*h/SR>gap for j in out): out.append(i)
        if len(out)==n: break
    return sorted(int(i*h) for i in out)
def measure(x,i):
    y=np.pad(x[max(0,i-480):i+int(1.2*SR)],((0,SR),(0,0)))[:int(1.21*SR)]; m=y.mean(1); a=np.abs(y).max(1); pk=a.max(); w=48; e=np.array([a[k:k+w].max() for k in range(0,len(a)-w,w)]); t=e.argmax() if e.argmax()<250 else e[:250].argmax()
    lo=next((k for k in range(t,-1,-1) if e[k]<.1*e[t]),0); on=lo*w
    s=m[on:on+int(.4*SR)]; S=np.abs(np.fft.rfft(s*np.hanning(len(s)*2)[len(s):]))**2; F=np.fft.rfftfreq(len(s),1/SR); c=np.cumsum(S)/S.sum(); top=F[(c>.99).argmax()]
    f=m[on:on+2880]; T=np.abs(np.fft.rfft(f))**2; G=np.fft.rfftfreq(len(f),1/SR); air=10*np.log10(T[G>5000].sum()/T.sum()+1e-9); sub=10*np.log10(S[F<120].sum()/S.sum()+1e-9)
    q=y[on:on+int(.4*SR)]; wide=np.sqrt(((q[:,0]-q[:,1])**2).mean())/(np.sqrt(((q[:,0]+q[:,1])**2).mean())+1e-9); r=y[on:on+7200]; dense=20*np.log10(np.abs(r).max()/(np.sqrt((r**2).mean())+1e-9))
    z=np.array([np.sqrt((y[k:k+480]**2).mean()) for k in range(on,len(y)-480,480)]); z/=z.max(); b=next((k for k in range(z.argmax(),len(z)) if z[k]<.1),len(z))*.01
    return [(t-lo)*1.,air,top/1000,wide,dense,b,sub]
if __name__=="__main__":
    print("%-26s %6s %6s %6s %6s %6s %6s %6s"%("middle of the 6 biggest hits","attack","air","top","wide","dense","body","sub"))
    for f in sys.argv[1:]:
        x=load(f); M=np.array([measure(x,i) for i in hits(x)]); print("%-28s %4.0fms %5.0fdB %4.1fk %6.2f %5.1fdB %5.2fs %4.0fdB"%((os.path.basename(f)[:-4],)+tuple(np.nanmedian(M,0))))
