# ids.py <transcript> : puts every uploaded clip's newest id into AnimAssetIds.luau and uploaded.json
import sys,json,re
use,op,got={}, {}, {}
for l in open(sys.argv[1],encoding="utf8"):
    if "open_cloud_invoke" not in l and "operationId" not in l: continue
    try: d=json.loads(l)
    except: continue
    c=(d.get("message") or {}).get("content")
    if not isinstance(c,list): continue
    for x in c:
        if x.get("type")=="tool_use" and x["name"].endswith("open_cloud_invoke") and x["input"].get("method")=="POST":
            m=re.search(r'"displayName":\s*"HT_(\w+)"',x["input"].get("body") or "")
            if m: use[x["id"]]=m.group(1)
        if x.get("type")=="tool_result":
            t=json.dumps(x.get("content")).replace('\\"','"')
            o=re.search(r'"operationId":"([\w-]+)"',t)
            if not o: continue
            if x["tool_use_id"] in use: op[o.group(1)]=use[x["tool_use_id"]]
            a=re.search(r'"assetId":"(\d+)"',t)
            if a and o.group(1) in op: got[op[o.group(1)]]=(o.group(1),a.group(1))
changed=0
for path,pat in (("src/shared/Config/AnimAssetIds.luau",r"(\n\t%s = )(\d+)(,)"),("animations/uploaded.json",r'("%s": )(\d+)()')):
    s=open(path,newline="",encoding="utf8").read()
    for n,(_,i) in got.items():
        new,k=re.subn(pat%n,lambda m:m.group(1)+i+m.group(3),s)
        if k!=1: print("not found once",path,n,k); continue
        changed+=new!=s; s=new
    open(path,"w",newline="",encoding="utf8").write(s)
print(len(got),"clips known,",changed,"lines changed")
