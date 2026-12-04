"""Download finished ElevenLabs takes by their generation ids, reading the signed links out of this chat's own log (so nobody has to copy them).
  python tools/fetch_gen.py <chat.jsonl> <folder in out/sfx> <generation id>=<name> ...   ->  out/sfx/<folder>/<name>.wav (48 kHz stereo)
The links come from creative_get_generations results and expire after about two hours. Run from study/masterclass with Blender's python."""
import os, re, subprocess, sys

log, folder, wants = sys.argv[1], sys.argv[2], dict(a.split("=") for a in sys.argv[3:])
text = open(log, encoding="utf-8", errors="ignore").read()
for _ in range(3): text = text.replace('\\"', '"').replace("\\\\", "\\")
text = text.replace("\\u0026", "&")
os.makedirs("out/sfx/" + folder, exist_ok=True)
for gid, name in wants.items():
    m = re.findall(r'"generation_id":"%s"[^}]*?"preview_url":"([^"]+)"' % re.escape(gid), text)
    if not m: print("no link yet for", name, gid); continue
    mp3 = "out/sfx/%s/%s.mp3" % (folder, name)
    subprocess.run(["curl", "-s", "-o", mp3, m[-1]]); r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ac", "2", "-ar", "48000", mp3[:-4] + ".wav"], capture_output=True, text=True)
    print(name, "ok" if not r.stderr else r.stderr[:80])
