import sys, os, collections, glob, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import positions as PO, flowprint as F, unbake_all as A, speedcurve as SC
R=F.R; seen=set(); P=[];S=[];names=[]
for d in A.sources():
    c=R.Clip(d)
    if c.hash in seen or not c.r6 or c.length<0.3 or c.length>3: continue
    seen.add(c.hash); x=PO.study(c)
    if x and "Arm" in x["limb"] and x["reach"]>1.6 and x["reachside"]<1.6 and abs(x["height"])<1.6 and x["path"]<3.2:
        P.append(x); S+=SC.rows(c); names.append(c.name)
PO.rep("PRO PUNCHES",P); SC.rep("PRO PUNCHES",S); print(names)
o=[];s=[]
for f in glob.glob("../../animations/export/*Hit[123].rbxm"):
    for c in F.fromrbxm(f):
        x=PO.study(c)
        if x and "Arm" in x["limb"]: o.append(x); s+=SC.rows(c)
PO.rep("OUR M1 PUNCHES",o); SC.rep("OUR M1",s)
