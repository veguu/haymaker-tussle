"""Records animation asset ids uploaded another way (Studio MCP Open Cloud, which needs no API key) into
animations/uploaded.json and regenerates src/shared/Config/AnimAssetIds.luau, the same files upload_clips.py keeps.

    python animations/record_upload.py Name 123 [Name 456 ...]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import upload_clips  # noqa: E402

pairs = sys.argv[1:]
record = upload_clips.load_record()
for name, asset in zip(pairs[0::2], pairs[1::2]):
    record[name] = int(asset)
upload_clips.save(record)
print(len(record), "clips recorded")
