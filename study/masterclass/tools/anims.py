"""Collect every KeyframeSequence (with stored easing) + the Moon file into out/clips.json in r6_clips format."""
import os, sys, glob, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx
D=__import__("os").path.expanduser(r"~\Downloads")
ST=["Linear","Constant","Elastic","Cubic","Bounce","CubicV2"]; DR=["In","Out","InOut"]  # PoseEasingDirection enum: In 0, Out 1, InOut 2
out=[]; 
for f in sorted(glob.glob(D+r"\*.rbx[ml]")):
    r,i=rbx.load(f); b=os.path.basename(f)
    for x in i.values():
        if x.cls!="KeyframeSequence": continue
        keys=[]; ez=collections.Counter(); w=0
        for k in x.children:
            if k.cls!="Keyframe": continue
            poses={}
            for p in k.walk():
                if p.cls=="Pose":
                    if p.props.get("Weight",1)==0: w+=1; continue
                    s=ST[p.props["EasingStyle"]]; d=DR[p.props["EasingDirection"]]
                    poses[str(p.name)]={"cf":list(p.props["CFrame"]),"style":s,"dir":d}
                    ez[s+("/"+d if s!="Linear" else "")]+=1
            keys.append({"t":k.props["Time"],"name":k.name,"poses":poses})
        keys.sort(key=lambda k:k["t"])
        if not keys: continue
        own=x.parent.parent.name if x.parent is not None and x.parent.name=="AnimSaves" and x.parent.parent else (x.parent.name if x.parent is not None else "")
        parts=set(p for k in keys for p in k["poses"])
        out.append({"id":b+"|"+str(x.name)+"|"+str(own)+"|%d"%x.ref,"name":str(x.name),"file":b,"owner":str(own),"priority":x.props.get("Priority"),"loop":x.props.get("Loop"),"keys":keys,"easing":dict(ez),"zero_weight":w})
        r6="R6" if parts&{"Left Arm","Right Arm"} else "R15" if "UpperTorso" in parts or "LeftHand" in parts else "other"
        gaps=sorted(round((b2["t"]-a["t"])*60,1) for a,b2 in zip(keys,keys[1:]))
        med=gaps[len(gaps)//2] if gaps else 0
        print("%-30s %-24s %-14s %s keys%4d len%.2f medgap%sf %s"%(b[:30],str(x.name)[:24],str(own)[:14],r6,len(keys),keys[-1]["t"],med,dict(ez.most_common(4))))
json.dump(out,open("out/clips.json","w"))
print(len(out))
