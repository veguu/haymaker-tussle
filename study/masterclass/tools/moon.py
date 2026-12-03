import os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbx
D=__import__("os").path.expanduser(r"~\Downloads")
r,i=rbx.load(D+r"\AnimationOS.rbxl")
for x in r:
    if x.cls in("ServerStorage","Workspace","ReplicatedStorage"):
        print(x.cls,[ (c.cls,c.name,len(list(c.walk()))) for c in x.children][:20])
def show(x,d,mx):
    v=x.props.get("Value")
    print("  "*d+x.cls,x.name,(str(v)[:200] if v is not None else ""),x.attrs or "")
    if d<mx:
        for c in x.children[:14]: show(c,d+1,mx)
ss=[x for x in r if x.cls=="ServerStorage"][0]
for c in ss.children: show(c,0,6)
print("=====")
def full(x,d,lim=[0]):
    lim[0]+=1
    if lim[0]>90: return
    v=x.props.get("Value")
    print("  "*d+x.cls,x.name,repr(v)[:160] if v is not None else "")
    for c in x.children: full(c,d+1)
k=[x for x in ss.children[1].walk() if x.name=="_keyframes"]
print([len(a.children) for a in k], [len(a.children[0].children) for a in k])
full(k[0],0)
print(ss.children[1].children[0].props["Value"][:1500])
