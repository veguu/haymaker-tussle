"""Download the newest ElevenLabs takes named in this chat's log: python tools/fetch_takes.py <chat.jsonl>  ->  out/sfx/gen_<label><n>.wav"""
import sys,json,re,subprocess,collections
KEY={"energy beam":"beam","energy charging":"charge","Lightning bolt":"zap","claw slash":"claw","ink splash":"ink","Cosmic magic":"galaxy","Thunder punch":"thunder","Flaming sword":"fireslash"}
if len(sys.argv)>2: KEY=dict(a.split("=") for a in sys.argv[2:])
got={}
for l in open(sys.argv[1],encoding="utf-8"):
    if "content_generation" not in l: continue
    s=l.replace('\\\\"','"').replace('\\"','"')
    for m in re.finditer(r'"id":"(\w+)","status":"completed"[^}]*?"prompt":"([^"]+)".*?"thumbnail_url":"([^"]+)"',s): got[m[1]]=(m[2],m[3].replace("\u0026","&"))
n=collections.Counter()
for i,(p,u) in got.items():
    k=next((v for a,v in KEY.items() if a in p),None)
    if not k: continue
    n[k]+=1; f="out/sfx/st/gen_%s%d.wav"%(k,n[k]); r=subprocess.run(["ffmpeg","-v","error","-y","-i",u,"-ac","2","-ar","48000",f],capture_output=True,text=True); print(f,r.stderr[:80])
