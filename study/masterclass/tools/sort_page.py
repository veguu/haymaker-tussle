"""A sorting round over a whole pool of sounds: numbered, in a hidden shuffled order, each marked good / ok / bad, with room for a word on what it suits.
  python tools/sort_page.py <round name> "<question>" <file ...>   ->  out/picks/<round>.html and <round>.json (which number is which file)
A word starting with @ is a heading for the files after it (for a round laid out in the order of a move, beat by beat); sounds are then shuffled only inside their group.
Every sound is brought to the same loudness over its loudest 0.4 s and cut to 3 s (SORT_SECS=6 in the environment for sounds whose tail is the point, like explosions). The owner pastes back a line starting  sort "<round> 1=g 2=b 3=o(note) ..."
(unmarked sounds are left out). Made after three rounds of my own guesses at 'what sounds like light' failed: label the pool instead of guessing.
Run from study/masterclass with Blender's python."""
import base64, json, os, random, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ladder

SR = ladder.SR
name, question, files = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs("out/picks", exist_ok=True)
groups = [["", []]]
for a in files:
    if a.startswith("@"): groups.append([a[1:], []])
    else: groups[-1][1].append(a)
order, heads = [], {}
for title, fs in groups:
    fs = fs[:]; random.Random(name + title).shuffle(fs)
    if fs and title: heads[str(len(order) + 1)] = title
    order += fs
key, sounds = {}, {}
for i, f in enumerate(order, 1):
    x = ladder.load(f)[: int(float(os.environ.get("SORT_SECS", "3")) * SR)].copy()
    if len(x) < SR // 20: continue
    k = min(len(x), SR // 10); x[-k:] *= np.linspace(1, 0, k)[:, None]
    x = x * 10 ** ((-20 - ladder.loud_hit(x)) / 20); x = x * min(1.0, 0.89 / np.abs(x).max())
    ladder.save("out/picks/_t.wav", np.pad(x, ((0, SR // 10), (0, 0))))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "out/picks/_t.wav", "out/picks/_t.flac"])
    sounds[str(i)] = "data:audio/flac;base64," + base64.b64encode(open("out/picks/_t.flac", "rb").read()).decode(); key[str(i)] = f
os.remove("out/picks/_t.wav"); os.remove("out/picks/_t.flac")
json.dump(key, open("out/picks/%s.json" % name, "w"), indent=1)

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sorting: __NAME__</title>
<style>
:root{color-scheme:light dark;--bg:#f6f5f2;--card:#fff;--ink:#1d1c1a;--soft:#6b6861;--line:#dcd9d2;--key:#ecebe6;--on:#1f6feb;--onink:#fff;--good:#1a7f37;--bad:#b3261e}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--card:#201f1e;--ink:#ecebe7;--soft:#a09d95;--line:#383634;--key:#2c2b29;--on:#5b9dff;--onink:#0c0c0c;--good:#3fb950;--bad:#f2695f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,Segoe UI,sans-serif}
main{max-width:900px;margin:0 auto;padding:28px 20px 60px}h1{font-size:24px;margin:0 0 8px}p{margin:0 0 12px}.soft{color:var(--soft)}
.row{display:flex;align-items:center;gap:8px;flex-wrap:wrap;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:6px 10px;margin:0 0 6px}
.row.cur{border-color:var(--on)}
.head{margin:18px 0 6px;font-weight:600}.head small{display:block;font-weight:400;color:var(--soft)}
button{font:600 14px system-ui;border-radius:8px;border:1px solid var(--line);background:var(--key);color:var(--ink);cursor:pointer;height:38px;padding:0 12px}
button:hover{border-color:var(--on)}button.play{width:58px;font-size:16px}button.playing{background:var(--on);color:var(--onink);border-color:var(--on)}
button.on[data-a=g]{background:var(--good);color:#fff;border-color:var(--good)}button.on[data-a=o]{background:var(--on);color:var(--onink);border-color:var(--on)}button.on[data-a=b]{background:var(--bad);color:#fff;border-color:var(--bad)}
input[type=text],select{font:14px system-ui;padding:8px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}
input[type=text]{flex:1;min-width:180px}
.out{display:flex;gap:10px;margin-top:8px}#line{flex:1;font:13px ui-monospace,Consolas,monospace;padding:10px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--ink);resize:none;height:110px}
#copy{background:var(--on);color:var(--onink);border:0;height:auto}#count{position:sticky;top:0;background:var(--bg);padding:8px 0;z-index:1}
</style></head><body><main>
<h1>__QUESTION__</h1>
<p>__INTRO__ Press a number to hear it, then mark it good, ok or bad. If a good one suits something (light, a beam, a heavy hit, a charge), type a word. Keys work on the highlighted row: space plays it, G / O / B mark it and move on. You can stop any time: unmarked sounds are simply left out. Then press Copy and paste the line into the chat.</p>
<p><label class="soft">What are you listening on right now? <select id="on"><option value="">choose</option><option>headphones</option><option>earbuds</option><option>laptop speakers</option><option>desktop speakers</option><option>monitor or TV speakers</option></select></label></p>
<p id="count" class="soft"></p>
<div id="rows"></div>
<p class="soft">Your answers:</p>
<div class="out"><textarea id="line" readonly></textarea><button id="copy">Copy</button></div>
</main><script>
const SOUNDS=__SOUNDS__, NAME="__NAME__"; let current=null, cur=0; const ans={}, holder=document.getElementById('rows'), ids=Object.keys(SOUNDS), HEADS=__HEADS__; const R=()=>[...holder.querySelectorAll('.row')];
ids.forEach(n=>{if(HEADS[n]){const h=document.createElement('div'); h.className='head'; const [a,b]=HEADS[n].split('|'); h.innerHTML=a+(b?'<small>'+b+'</small>':''); holder.appendChild(h)} const r=document.createElement('div'); r.className='row'; r.dataset.n=n;
  r.innerHTML=`<button class="play">${n}</button><button data-a="g">good</button><button data-a="o">ok</button><button data-a="b">bad</button><input type="text" placeholder="optional: what it suits, or what is off">`; holder.appendChild(r)});
function setCur(i){cur=Math.max(0,Math.min(ids.length-1,i)); R().forEach((r,k)=>r.classList.toggle('cur',k==cur)); R()[cur].scrollIntoView({block:'nearest'})}
function play(r){if(current){current.audio.pause();current.btn.classList.remove('playing')} const b=r.querySelector('.play'), audio=new Audio(SOUNDS[r.dataset.n]); current={audio,btn:b}; b.classList.add('playing'); audio.onended=()=>b.classList.remove('playing'); audio.play()}
function mark(r,a){ans[r.dataset.n]=a; r.querySelectorAll('button[data-a]').forEach(x=>x.classList.toggle('on',x.dataset.a==a)); line()}
holder.addEventListener('click',e=>{const b=e.target, r=b.closest('.row'); if(!r)return; setCur(R().indexOf(r)); if(b.tagName!='BUTTON')return;
  if(b.classList.contains('play'))play(r); else mark(r,b.dataset.a)});
document.addEventListener('keydown',e=>{if(e.target.matches('input,select,textarea'))return; const r=R()[cur], k=e.key.toLowerCase();
  if(k==' '){e.preventDefault();play(r)} else if('gob'.includes(k)&&k.length==1){mark(r,k); setCur(cur+1); play(R()[cur])} else if(k=='arrowdown'){e.preventDefault();setCur(cur+1)} else if(k=='arrowup'){e.preventDefault();setCur(cur-1)}});
function line(){const done=R().filter(r=>ans[r.dataset.n]);
  document.getElementById('count').textContent=done.length+' of '+ids.length+' marked';
  document.getElementById('line').value='sort "'+NAME+' '+done.map(r=>{const t=r.querySelector('input').value.trim(); return r.dataset.n+'='+ans[r.dataset.n]+(t?'('+t+')':'')}).join(' ')+' | on='+(document.getElementById('on').value||'?')+'"'}
document.addEventListener('input',line); document.addEventListener('change',line);
document.getElementById('copy').onclick=()=>{const t=document.getElementById('line');t.select();navigator.clipboard?navigator.clipboard.writeText(t.value).catch(()=>document.execCommand('copy')):document.execCommand('copy');document.getElementById('copy').textContent='Copied'};
setCur(0); line();
</script></body></html>"""
INTRO = ("These sounds are grouped by the beat of the move they are for, in the order of the move, at the same loudness. Each heading says what is on screen at that moment: mark a sound good only if it fits THAT beat. A sound that is too long can be cut, so judge what it is and how it starts."
         if heads else "These sounds are in a shuffled order and at the same loudness.")
html = PAGE.replace("__INTRO__", INTRO).replace("__HEADS__", json.dumps({k: v for k, v in heads.items() if k in sounds})).replace("__SOUNDS__", json.dumps(sounds)).replace("__NAME__", name).replace("__QUESTION__", question)
open("out/picks/%s.html" % name, "w", encoding="utf-8").write(html)
print("out/picks/%s.html" % name, round(len(html) / 1e6, 1), "MB,", len(sounds), "sounds")
