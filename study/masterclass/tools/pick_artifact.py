"""Make a pick page (from pick_page.py) ready to publish as a claude.ai artifact, so the owner can open it inside the app.

    python tools/pick_artifact.py out/picks/<round>.html

Writes out/picks/<round>.artifact.html: the same page with every embedded sound re-encoded as MP3 (artifact pages are
reviewed for sharing only with MP3/WAV audio; FLAC blocks the review) and the page's search description added.
Publish that file with the artifacts tool (publish_files, as index.html).
"""

import base64
import re
import subprocess
import sys

src = sys.argv[1]
dst = src[: -len(".html")] + ".artifact.html"
html = open(src, encoding="utf-8").read()


def to_mp3(m: re.Match) -> str:
    raw = base64.b64decode(m.group(2))
    mp3 = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", m.group(1), "-i", "-", "-c:a", "libmp3lame", "-b:a", "192k", "-f", "mp3", "-"],
        input=raw,
        capture_output=True,
        check=True,
    ).stdout
    return "data:audio/mpeg;base64," + base64.b64encode(mp3).decode()


html, n = re.subn(r"data:audio/(flac|wav|ogg);base64,([A-Za-z0-9+/=]+)", to_mp3, html)
round_name = re.search(r"<title>Quick picks: ([^<]*)", html)
name = round_name.group(1) if round_name else "sound round"
meta = (
    '<meta name="claude:search" content="A blind sound picking page for one game sound round (%s). '
    "The listener plays each lettered sound, marks it yes, almost or no with a note, and copies one picks line "
    'to paste back. A plain list of audio players with answer buttons, like a listening test.">' % name
)
if "claude:search" not in html:
    html = re.sub(r"(</title>)", r"\1" + meta, html, count=1)
open(dst, "w", encoding="utf-8").write(html)
print(n, "sounds re-encoded ->", dst)
