"""Cut Studio recordings of Roblox's own sound library into files: python tools/cut_pse.py <recording.mp4 in order ...>
Each recording: a marker punch, then 11 sounds, one every 2.35 s from 0.6 s after the marker. -> out/sfx/pse/<role>_<id>.wav"""
import sys,os; sys.path.insert(0,os.path.expanduser("~/.claude/tools/ear")); import ear,numpy as np,wave
IDS="9114277757 9114277402 9114277623 9116275998 9116276946 9120985853 9126082854 9126082657 9126068434 9126069487 9126069469 9119841134 9114314399 9114314601 9114314604 9117167920 9125973984 9125973882 9125973433 9125974640 9125974435 9119749145 9126013644 9126013382 9120996290 9120972321 9120629528 9120995562 9120704978 9119740811 9119741493 9126283592 9120585252 9120585530 9120611452 9120611634 9119477742 9114587338 9119478063 9125647212 9125646918 9116418039 9114369623 9119447936 9119448154 9114428748 9114428740 9117985933 9117983605 9117987278 9114447022 9114439761 9120589933 9120590838 9113663566 9120590829 9117982449 9117982781 9125484367 9113220677 9120314645".split()
ROLE=["zap"]*6+["thunder"]*6+["beam"]*4+["charge"]*5+["slash"]*7+["whoosh"]*4+["splash"]*7+["magic"]*6+["fire"]*7+["splat"]*4+["boom"]*5
SR=48000; os.makedirs("out/sfx/pse",exist_ok=True)
for k,f in enumerate(sys.argv[1:]):
    x=ear.load(f); on=int((np.abs(x)>.02).argmax())/SR; print(os.path.basename(f),"marker at %.2f"%on,end="  ")
    for i in range(11):
        n=k*11+i
        if n>=len(IDS): break
        a=on+.6+i*2.35-.02; y=x[int(a*SR):int((a+2.27)*SR)].copy(); p=np.abs(y).max()
        if p<.003: print("silent",IDS[n],end=" "); continue
        b=int((np.abs(y)>.03*p).argmax()); y=y[max(0,b-300):]; e=np.abs(y)>.006*p; y=y[:len(y)-int(e[::-1].argmax())]/p*.9; y[-960:]*=np.linspace(1,0,len(y[-960:]))
        with wave.open("out/sfx/pse/%s_%s.wav"%(ROLE[n],IDS[n]),"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes())
    print()
