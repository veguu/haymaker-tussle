"""Lay the same moments of two slowed recordings side by side.
python tools/moments.py <slow> <out.jpg> <crop w:h:x:y> <gap to the second firing, s of real time> <video> [video ...]"""
import sys, subprocess, os, tempfile, numpy as np
slow,out,crop,gap=float(sys.argv[1]),sys.argv[2],sys.argv[3],float(sys.argv[4]); vids=sys.argv[5:]
W,H,FPS=396,140,20
def frames(v):
    raw=subprocess.run(["ffmpeg","-v","error","-i",v,"-map","0:v:0","-vf","fps=%d,scale=%d:%d"%(FPS,W,H),"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).astype(np.float32)/255
def onset(v):
    f=frames(v); mx,mn=f.max(3),f.min(3); lit=((mx-mn>.5)&(mx>.65)).mean((1,2))*100
    for i in range(int(FPS*1.2),len(lit)-int(FPS*slow*(gap+.35))):
        if lit[i]>.25 and lit[i-int(FPS*1.2):i].max()<.12: return i/FPS,lit
    i=int(np.argmax(np.diff(lit))); return i/FPS,lit
T=[.01,.03,.06,.1,.15,.22,.35]; tmp=tempfile.mkdtemp(); rows=[]
FONT="fontfile='C\:/Windows/Fonts/arialbd.ttf'"
for v in vids:
    t0,lit=onset(v); print(os.path.basename(v),"fires at %.2f"%t0,"lit area % of the picture:",[round(float(lit[min(len(lit)-1,int((t0+t*slow)*FPS))]),1) for t in T+[gap+t for t in T]])
    cells=[]
    for n,t in enumerate(T+[gap+t for t in T]):
        p=os.path.join(tmp,"%s_%02d.jpg"%(os.path.basename(v),n)); cells.append(p)
        subprocess.run(["ffmpeg","-v","error","-y","-ss","%.3f"%(t0+t*slow),"-i",v,"-map","0:v:0","-vf","crop=%s,scale=560:-1,drawtext=%s:text='%s %.2f s':fontsize=24:fontcolor=white:borderw=2:x=8:y=8"%(crop,FONT,"cut 1" if t<gap else "cut 2",t if t<gap else t-gap),"-frames:v","1",p])
    rows.append(cells)
n=0
for a in range(0,len(rows[0])):
    for r in rows:
        os.replace(r[a],os.path.join(tmp,"z%03d.jpg"%n)); n+=1
subprocess.run(["ffmpeg","-v","error","-y","-framerate","1","-i",os.path.join(tmp,"z%03d.jpg"),"-vf","tile=%dx%d"%(2*len(rows),-(-n//(2*len(rows)))),"-frames:v","1",out])
