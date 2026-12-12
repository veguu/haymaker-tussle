"""Uploads the candy look's Blender renders (design/ui_style/icons/out/*.png) to Roblox as images under the group that
owns the game (the same Open Cloud route and key as animations/upload_clips.py), and records the ids in
design/ui_style/icons/uploaded.json. The ids are then copied into src/client/Ui/Icons.luau by hand-checked edit.

    <python> design/ui_style/icons/upload_icons.py [name ...]     names are file stems, e.g. coin portrait_Boxer

The key comes from ROBLOX_API_KEY (environment or the registry) and is never printed. Images upload as "Decal", the
Open Cloud type for pictures; the id printed is checked for its asset type afterwards, since a decal id drawn in an
ImageLabel shows nothing (vault 15 AI Tools/AI Pitfalls - Assets and Import, section 5).
"""

import json
import os
import sys
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "animations"))
from upload_clips import GROUP_ID, ASSETS_URL, OPERATION_URL, api_key  # noqa: E402

OUT = os.path.join(HERE, "out")
RECORD = os.path.join(HERE, "uploaded.json")


def upload(stem, key):
    with open(os.path.join(OUT, stem + ".png"), "rb") as f:
        data = f.read()
    request = {
        "assetType": "Decal",
        "displayName": f"HT_ui_{stem}",
        "description": "Haymaker Tussle UI image.",
        "creationContext": {"creator": {"groupId": GROUP_ID}},
    }
    files = {
        "request": (None, json.dumps(request), "application/json"),
        "fileContent": (stem + ".png", data, "image/png"),
    }
    for attempt in range(5):
        r = requests.post(ASSETS_URL, headers={"x-api-key": key}, files=files, timeout=120)
        if r.status_code != 429:
            break
        time.sleep(2 ** (attempt + 2))
    if r.status_code >= 400:
        sys.exit(f"{stem}: upload refused, {r.status_code}: {r.text[:400]}")
    body = r.json()
    op = body.get("path") or ("operations/" + body.get("operationId", ""))
    delay = 1.5
    for _ in range(40):
        time.sleep(delay)
        delay = min(delay * 1.4, 10)
        p = requests.get(OPERATION_URL + op, headers={"x-api-key": key}, timeout=60)
        if p.status_code == 429:
            continue
        if p.status_code >= 400:
            sys.exit(f"{stem}: checking failed, {p.status_code}: {p.text[:400]}")
        state = p.json()
        if state.get("done"):
            if "error" in state:
                sys.exit(f"{stem}: rejected: {json.dumps(state['error'])[:400]}")
            res = state.get("response", {})
            return int(res["assetId"]), res.get("moderationResult", {}).get("moderationState", "unknown")
    sys.exit(f"{stem}: still processing ({op}); run again later")


def main():
    key = api_key()
    if not key:
        sys.exit("No ROBLOX_API_KEY.")
    record = json.load(open(RECORD, encoding="utf-8")) if os.path.exists(RECORD) else {}
    stems = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(OUT) if f.endswith(".png"))
    for stem in stems:
        if stem in record:
            print(stem, "already", record[stem]["id"])
            continue
        asset, moderation = upload(stem, key)
        record[stem] = {"id": asset, "moderation": moderation}
        with open(RECORD, "w", encoding="utf-8", newline="\n") as f:
            json.dump(record, f, indent=1, sort_keys=True)
        print(stem, asset, moderation)
        time.sleep(1.0)


if __name__ == "__main__":
    main()
