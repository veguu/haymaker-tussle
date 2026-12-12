"""One self-contained page for scoring ladders by ear: python tools/ladder_page.py [ladders.json] [page.html]  ->  out/ladder/ladder.html
The json may carry its own titles, intro, which step is the original (orig) and a yardstick sound to compare against.
The sounds are stored inside the page (lossless), so it opens anywhere with a double click. Run from study/masterclass with Blender's python."""
import base64, json, os, subprocess, sys

TITLES = {
    "fire.body": ("Fire hit: low body", "the thud, about 90 to 300 Hz"),
    "fire.sub": ("Fire hit: sub", "the boom you feel, under about 75 Hz"),
    "punch.body": ("Generated punch: low body", "the thud, about 90 to 300 Hz"),
    "punch.sub": ("Generated punch: sub", "the boom you feel, under about 75 Hz"),
}
SRC = sys.argv[1] if len(sys.argv) > 1 else "out/ladder/ladder.json"; OUT = sys.argv[2] if len(sys.argv) > 2 else "out/ladder/ladder.html"
J = json.load(open(SRC)); book = J["ladders"]; TITLES.update({k: tuple(v) for k, v in J.get("titles", {}).items()}); ORIG = J.get("orig", 4)
INTRO = J.get("intro", "Each row is one sound in seven versions. Only one thing changes along a row, and every version is the same loudness. Number 4 (dashed) is the sound as it is now; lower numbers have less of the thing, higher numbers have more.")
sounds, rows = {}, []
for key, steps in book.items():
    ids = []
    for s in steps:
        name = key.split(".")[0] + "_4" if s["step"] == 4 and ORIG == 4 else s["file"].split("/")[-1][:-4]      # step 4 is the same file in both ladders of a sound
        if name not in sounds:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", s["file"], "out/ladder/_t.flac"])      # to a file, not a pipe, so the header holds its length
            flac = open("out/ladder/_t.flac", "rb").read(); os.remove("out/ladder/_t.flac")
            sounds[name] = "data:audio/flac;base64," + base64.b64encode(flac).decode()
        ids.append(name)
    rows.append(dict(key=key, title=TITLES[key][0], what=TITLES[key][1], ids=ids))

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sound ladders: low body and sub</title>
<style>
:root{color-scheme:light dark;--bg:#f6f5f2;--card:#fff;--ink:#1d1c1a;--soft:#6b6861;--line:#dcd9d2;--key:#ecebe6;--on:#1f6feb;--onink:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#161615;--card:#201f1e;--ink:#ecebe7;--soft:#a09d95;--line:#383634;--key:#2c2b29;--on:#5b9dff;--onink:#0c0c0c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,Segoe UI,sans-serif}
main{max-width:860px;margin:0 auto;padding:28px 20px 60px}
h1{font-size:24px;margin:0 0 8px}p{margin:0 0 10px}.soft{color:var(--soft)}
ol{margin:0 0 22px;padding-left:22px}li{margin:2px 0}
section{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin:0 0 14px}
section.active{border-color:var(--on)}
h2{font-size:18px;margin:0}.what{color:var(--soft);font-size:14px;margin:0 0 12px}
.steps{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0 0 14px}
.steps span{color:var(--soft);font-size:13px}
.steps button{width:52px;height:52px;border-radius:10px;border:1px solid var(--line);background:var(--key);color:var(--ink);font:600 18px system-ui;cursor:pointer}
.steps button:hover{border-color:var(--on)}.steps button.playing{background:var(--on);color:var(--onink);border-color:var(--on)}
.steps button.orig{border-style:dashed}
.answers{display:flex;gap:14px;flex-wrap:wrap;align-items:end}
label{display:flex;flex-direction:column;font-size:13px;color:var(--soft);gap:4px}
select,input[type=text]{font:15px system-ui;padding:7px 8px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink)}
input[type=text]{min-width:260px}label.grow{flex:1}label.grow input{width:100%}
.out{display:flex;gap:10px;align-items:stretch;margin-top:8px}
#line{flex:1;font:13px ui-monospace,Consolas,monospace;padding:10px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--ink);resize:none;height:84px}
#yard{margin-top:12px;height:44px;padding:0 16px;border-radius:10px;border:1px solid var(--line);background:var(--key);color:var(--ink);font:600 15px system-ui;cursor:pointer}#yard.playing{background:var(--on);color:var(--onink)}
#copy{padding:0 18px;border-radius:8px;border:0;background:var(--on);color:var(--onink);font:600 15px system-ui;cursor:pointer}
</style></head><body><main>
<h1>Sound ladders: low body and sub</h1>
<p>__INTRO__</p>
<ol>
<li>Click a number to hear it, or click a row and press keys 1 to 7.</li>
<li>For each row choose the one that sounds best, then the lowest and highest numbers you would still accept.</li>
<li>If the best one would be off the end of the row, choose "less than 1" or "more than 7".</li>
<li>Press Copy and paste the line into the chat.</li>
</ol>
<section><label>What are you listening on right now?
<select id="on"><option value="">choose</option><option>headphones</option><option>earbuds</option><option>laptop speakers</option><option>desktop speakers</option><option>monitor or TV speakers</option></select></label>__YARD__</section>
<div id="rows"></div>
<p class="soft">Your answers:</p>
<div class="out"><textarea id="line" readonly></textarea><button id="copy">Copy</button></div>
</main>
<script>
const ROWS=__ROWS__, SOUNDS=__SOUNDS__;
let current=null, active=0;
const holder=document.getElementById('rows');
function opts(list){return list.map(v=>`<option value="${v[0]}">${v[1]}</option>`).join('')}
const nums=[1,2,3,4,5,6,7].map(n=>[String(n),String(n)]);
ROWS.forEach((r,i)=>{
  const s=document.createElement('section'); s.dataset.i=i;
  s.innerHTML=`<h2>${r.title}</h2><p class="what">${r.what}</p>
  <div class="steps"><span>less</span>${r.ids.map((id,n)=>`<button data-id="${id}" class="${n==__ORIG__-1?'orig':''}">${n+1}</button>`).join('')}<span>more</span></div>
  <div class="answers">
   <label>Best<select class="best">${opts([['','choose'],['<1','less than 1'],...nums,['>7','more than 7']])}</select></label>
   <label>Lowest you would accept<select class="lo">${opts([['','choose'],...nums])}</select></label>
   <label>Highest you would accept<select class="hi">${opts([['','choose'],...nums])}</select></label>
   <label class="grow">Anything you noticed (optional)<input type="text" class="note" placeholder="e.g. 6 starts to sound like a drum"></label>
  </div>`;
  holder.appendChild(s);
  s.addEventListener('click',()=>setActive(i));
});
function setActive(i){active=i;document.querySelectorAll('#rows section').forEach((s,k)=>s.classList.toggle('active',k==i))}
function play(btn){
  if(current){current.audio.pause();current.btn.classList.remove('playing')}
  const audio=new Audio(SOUNDS[btn.dataset.id]); current={audio,btn}; btn.classList.add('playing');
  audio.onended=()=>btn.classList.remove('playing'); audio.play();
}
holder.addEventListener('click',e=>{if(e.target.matches('.steps button'))play(e.target)});
document.addEventListener('keydown',e=>{
  if(e.target.matches('input,select,textarea'))return;
  if(e.key>='1'&&e.key<='7'){play(document.querySelectorAll('#rows section')[active].querySelectorAll('.steps button')[e.key-1])}
  if(e.key=='ArrowDown'||e.key=='ArrowUp'){e.preventDefault();setActive((active+(e.key=='ArrowDown'?1:ROWS.length-1))%ROWS.length)}
});
function line(){
  const parts=ROWS.map((r,i)=>{const s=holder.children[i],v=c=>s.querySelector(c).value.trim();
    return `${r.key} best=${v('.best')||'?'} ok=${v('.lo')||'?'}-${v('.hi')||'?'}`+(v('.note')?` note=(${v('.note')})`:'')});
  document.getElementById('line').value='ladder "'+parts.join(' | ')+' | on='+(document.getElementById('on').value||'?')+'"';
}
document.addEventListener('input',line); document.addEventListener('change',line);
document.getElementById('copy').onclick=()=>{const t=document.getElementById('line');t.select();navigator.clipboard?navigator.clipboard.writeText(t.value).catch(()=>document.execCommand('copy')):document.execCommand('copy');document.getElementById('copy').textContent='Copied'};
const yb=document.getElementById('yard'); if(yb){yb.dataset.id='yardstick'; yb.onclick=()=>play(yb)}
setActive(0); line();
</script></body></html>"""
YARD = ""
if J.get("yardstick"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", J["yardstick"], "out/ladder/_t.flac"])
    sounds["yardstick"] = "data:audio/flac;base64," + base64.b64encode(open("out/ladder/_t.flac", "rb").read()).decode(); os.remove("out/ladder/_t.flac")
    YARD = '<br><button id="yard">Play the yardstick: the punch you called impactful</button>'
html = PAGE.replace("__ROWS__", json.dumps(rows)).replace("__SOUNDS__", json.dumps(sounds)).replace("__INTRO__", INTRO).replace("__ORIG__", str(ORIG)).replace("__YARD__", YARD)
open(OUT, "w", encoding="utf-8").write(html)
print(OUT, round(len(html) / 1e6, 1), "MB,", len(sounds), "sounds")
