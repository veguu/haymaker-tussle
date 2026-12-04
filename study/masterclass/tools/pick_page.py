"""A quick-pick round: several sounds under blind letters, one question, three answers each.
  python tools/pick_page.py <round name> "<question>" <file ...>   ->  out/picks/<round>.html and out/picks/<round>.json (which letter is which file)
Every sound is brought to the same loudness over its loudest 0.4 s, and the order is shuffled (the same shuffle every run).
The owner pastes back a line starting  picks "<round> A=yes B=no ..."  . Run from study/masterclass with Blender's python."""
import base64, json, os, random, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ladder

SR = ladder.SR


def loud(x, window=0.4):
    X, f, n = ladder.spectrum(x)
    k = ladder.shelf(f, 1681, 4, high=True) * ladder.highpass(f + 1e-9, 38, 0.5)
    y = (np.fft.irfft(X * k[:, None], n, axis=0)[: len(x)] ** 2).sum(1)
    w = min(len(y), int(window * SR)); c = np.cumsum(np.concatenate([[0], y]))
    return 10 * np.log10((c[w:] - c[:-w]).max() / w + 1e-20)


name, question, files = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs("out/picks", exist_ok=True)
order = files[:]; random.Random(name).shuffle(order)
xs = [ladder.load(f) for f in order]; ls = [loud(x) for x in xs]
xs = [x * 10 ** ((min(ls) - l) / 20) for x, l in zip(xs, ls)]
room = 0.89 / max(np.abs(x).max() for x in xs)
key, sounds = {}, {}
for i, (f, x) in enumerate(zip(order, xs)):
    L = "ABCDEFGHIJKLMNOP"[i]; ladder.save("out/picks/_t.wav", np.pad(x * room, ((0, SR // 10), (0, 0))))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "out/picks/_t.wav", "out/picks/_t.flac"])
    sounds[L] = "data:audio/flac;base64," + base64.b64encode(open("out/picks/_t.flac", "rb").read()).decode(); key[L] = f
os.remove("out/picks/_t.wav"); os.remove("out/picks/_t.flac")
json.dump(key, open("out/picks/%s.json" % name, "w"), indent=1)

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Quick picks: __NAME__</title>
<style>
:root{color-scheme:light dark;--bg:#f6f5f2;--card:#fff;--ink:#1d1c1a;--soft:#6b6861;--line:#dcd9d2;--key:#ecebe6;--on:#1f6feb;--onink:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--card:#201f1e;--ink:#ecebe7;--soft:#a09d95;--line:#383634;--key:#2c2b29;--on:#5b9dff;--onink:#0c0c0c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,Segoe UI,sans-serif}
main{max-width:820px;margin:0 auto;padding:28px 20px 60px}h1{font-size:24px;margin:0 0 8px}p{margin:0 0 12px}.soft{color:var(--soft)}
.row{display:flex;align-items:center;gap:10px;flex-wrap:wrap;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 12px;margin:0 0 8px}
button{font:600 15px system-ui;border-radius:9px;border:1px solid var(--line);background:var(--key);color:var(--ink);cursor:pointer;height:44px;padding:0 14px}
button:hover{border-color:var(--on)}button.play{width:64px;font-size:18px}button.playing,button.on{background:var(--on);color:var(--onink);border-color:var(--on)}
input[type=text],select{font:15px system-ui;padding:9px 8px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}
input[type=text]{flex:1;min-width:180px}
.out{display:flex;gap:10px;margin-top:8px}#line{flex:1;font:13px ui-monospace,Consolas,monospace;padding:10px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--ink);resize:none;height:70px}
#copy{background:var(--on);color:var(--onink);border:0;height:auto}
</style></head><body><main>
<h1>__QUESTION__</h1>
<p>Press a letter to hear it, then answer yes, almost or no. Add a word or two if something stands out. All are the same loudness. Then press Copy and paste the line into the chat.</p>
<p><label class="soft">What are you listening on right now? <select id="on"><option value="">choose</option><option>headphones</option><option>earbuds</option><option>laptop speakers</option><option>desktop speakers</option><option>monitor or TV speakers</option></select></label></p>
<div id="rows"></div>
<p class="soft">Your answers:</p>
<div class="out"><textarea id="line" readonly></textarea><button id="copy">Copy</button></div>
</main><script>
const SOUNDS=__SOUNDS__, NAME="__NAME__"; let current=null; const ans={}, holder=document.getElementById('rows');
Object.keys(SOUNDS).forEach(L=>{const r=document.createElement('div'); r.className='row'; r.dataset.l=L;
  r.innerHTML=`<button class="play">${L}</button><button data-a="yes">yes</button><button data-a="almost">almost</button><button data-a="no">no</button><input type="text" placeholder="optional: what is off, or what you like">`; holder.appendChild(r)});
holder.addEventListener('click',e=>{const b=e.target, r=b.closest('.row'); if(!r||b.tagName!='BUTTON')return;
  if(b.classList.contains('play')){if(current){current.audio.pause();current.btn.classList.remove('playing')} const audio=new Audio(SOUNDS[r.dataset.l]); current={audio,btn:b}; b.classList.add('playing'); audio.onended=()=>b.classList.remove('playing'); audio.play()}
  else{ans[r.dataset.l]=b.dataset.a; r.querySelectorAll('button[data-a]').forEach(x=>x.classList.toggle('on',x==b)); line()}});
function line(){document.getElementById('line').value='picks "'+NAME+' '+[...holder.children].map(r=>{const t=r.querySelector('input').value.trim(); return r.dataset.l+'='+(ans[r.dataset.l]||'?')+(t?'('+t+')':'')}).join(' ')+' | on='+(document.getElementById('on').value||'?')+'"'}
document.addEventListener('input',line); document.addEventListener('change',line);
document.getElementById('copy').onclick=()=>{const t=document.getElementById('line');t.select();navigator.clipboard?navigator.clipboard.writeText(t.value).catch(()=>document.execCommand('copy')):document.execCommand('copy');document.getElementById('copy').textContent='Copied'};
line();
</script></body></html>"""
open("out/picks/%s.html" % name, "w", encoding="utf-8").write(PAGE.replace("__SOUNDS__", json.dumps(sounds)).replace("__NAME__", name).replace("__QUESTION__", question))
print("out/picks/%s.html" % name); print(json.dumps(key, indent=1))
