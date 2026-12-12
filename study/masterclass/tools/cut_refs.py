"""Cut the recordings of the downloads' own sounds (out/sfx/ear1..4.wav, played in Studio and recorded) into one file each: out/sfx/ref/<name>.wav"""
import json, os, re, sys, wave
import numpy as np
SR=48000
T={1:"88967797911082 0.001 139481660862096 1.201 82337225796108 2.467 4306994267 5.251 4306994664 5.883 4306994923 6.601 4306995205 7.232 3932504231 7.884 3932505023 8.750 3932506183 9.601 3932506625 10.402 4306980885 11.251 9118613208 12.083 7128851174 14.517 621550413 17.399 17810284810 18.232 1060191237 21.050 8595975458 23.116 8595977193 23.900 9114430253 25.332 - 27.6",
2:"7978512250 0.000 2814355743 2.247 9116546326 4.447 3059775245 6.881 330595293 8.630 9113305631 9.930 4571259077 11.898 5645906305 12.447 283389905 13.163 5645905885 14.130 5507782816 14.731 5507815764 15.997 5507829691 17.065 5507830073 18.130 5507830449 19.516 5507830815 20.679 4847027956 21.849 4847026667 22.729 155288625 23.711 4847027566 24.546 159504677 25.648 704141469 26.764 314390675 27.663 - 28.3",
3:"6006851551 0.001 9119227893 1.165 9118613457 1.914 262562442 5.315 8595974357 7.897 9118614717 9.081 9105467029 12.405 9126220638 13.747 5801257793 14.797 698224146 16.630 1741599172 18.463 6776044661 21.446 6767836089 22.353 17641902155 23.681 - 25.2",
4:"3755635916 0.000 935843979 2.083 9113764330 3.149 8295266373 5.817 4953120382 7.334 1428541279 9.635 4056972363 10.766 4516507328 11.450 3929467229 14.534 5789211405 15.567 220833976 15.966 8120249833 17.151 6823153536 18.367 4612375802 21.867 - 23.8"}
names={d["id"]:re.sub(r"[^A-Za-z0-9]+","_",d["name"]).strip("_") for d in json.load(open("out/sfx/ref_list.json"))}
os.makedirs("out/sfx/ref",exist_ok=True)
for k,s in T.items():
    w=wave.open("out/sfx/ear%d.wav"%k); x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768; s=s.split(); L=[(a,float(b)) for a,b in zip(s[::2],s[1::2])]
    first=int((np.abs(x)>.004).argmax())/SR; off=first-.02                     # the first sound of every recording starts at once
    for (i,t),(_,t2) in zip(L,L[1:]):
        y=x[int((off+t-.03)*SR):int((off+t2-.06)*SR)].copy()
        if len(y)<500 or abs(y).max()<.002: print("silent",names[i]); continue
        on=int((np.abs(y)>.02*abs(y).max()).argmax()); y=y[max(0,on-240):]; env=np.abs(y)>.004*abs(y).max(); y=y[:len(y)-int(env[::-1].argmax())+480]; y=y/abs(y).max()*.9
        with wave.open("out/sfx/ref/%s.wav"%names[i],"wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y*32767).astype(np.int16).tobytes())
    print(k,"first sound at",round(first,3),"of",round(len(x)/SR,1))
