"""Rewrite a Studio .rbxm/.rbxl as an uncompressed copy that Lune 0.8 can read.

Studio saves with zstd chunks and newer property types. This unpacks every chunk, drops Tags, turns the new
TextureContent / MeshContent properties back into Texture / MeshId, and writes a flipbook's custom grid ("5x5") into
FlipbookIncompatible, because Lune 0.8 cannot read FlipbookSizeX / Y. The copy is for READING only; the file it came
from is never changed.

Run with Blender's Python (no system Python on this PC):
  "C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" -I unpack.py <in.rbxm> <out.rbxm>
"""

import struct
import sys

import zstandard

ZSTD_MAGIC = bytes([0x28, 0xB5, 0x2F, 0xFD])


def lz4_block(data, size):
    out = bytearray()
    i = 0
    while i < len(data):
        token = data[i]
        i += 1
        length = token >> 4
        if length == 15:
            while True:
                extra = data[i]
                i += 1
                length += extra
                if extra != 255:
                    break
        out += data[i : i + length]
        i += length
        if i >= len(data):
            break
        offset = data[i] | data[i + 1] << 8
        i += 2
        match = token & 15
        if match == 15:
            while True:
                extra = data[i]
                i += 1
                match += extra
                if extra != 255:
                    break
        start = len(out) - offset
        for k in range(match + 4):
            out.append(out[start + k])
    if len(out) != size:
        raise ValueError(f"lz4 gave {len(out)} bytes, expected {size}")
    return bytes(out)


def interleaved(data, count):
    """count big-endian ints stored byte-plane by byte-plane, zigzag coded."""
    values = []
    for i in range(count):
        raw = 0
        for plane in range(4):
            raw = raw << 8 | data[plane * count + i]
        values.append(raw >> 1 if raw & 1 == 0 else -(raw >> 1) - 1)
    return values


def strings(values):
    return b"".join(struct.pack("<I", len(v)) + v for v in values)


def content_uris(data, count):
    kinds = interleaved(data, count)
    at = count * 4
    total = struct.unpack("<I", data[at : at + 4])[0]
    at += 4
    uris = []
    for _ in range(total):
        length = struct.unpack("<I", data[at : at + 4])[0]
        uris.append(data[at + 4 : at + 4 + length])
        at += 4 + length
    queue = iter(uris)
    return [next(queue) if kind == 1 else b"" for kind in kinds]


CONTENT = {
    (b"TextureContent", b"MeshPart"): b"TextureID",
    (b"TextureContent", b"SpecialMesh"): b"TextureId",
}


def main(source, target):
    data = open(source, "rb").read()
    if data[:8] != b"<roblox!":
        raise ValueError("not a binary Roblox file")
    out = bytearray(data[:32])
    at = 32
    classes = {}
    grids = {}
    while at < len(data):
        name = data[at : at + 4]
        packed, size, reserved = struct.unpack("<III", data[at + 4 : at + 16])
        at += 16
        body = data[at : at + (packed or size)]
        at += packed or size
        if packed:
            if body[:4] == ZSTD_MAGIC:
                body = zstandard.ZstdDecompressor().decompress(body, max_output_size=size)
            else:
                body = lz4_block(body, size)
        if name == b"INST":
            index, length = struct.unpack("<II", body[:8])
            count = struct.unpack("<I", body[9 + length : 13 + length])[0]
            classes[index] = (body[8 : 8 + length], count)
        if name == b"PROP":
            index, length = struct.unpack("<II", body[:8])
            prop = body[8 : 8 + length]
            kind = body[8 + length]
            values = body[9 + length :]
            owner, count = classes[index]
            if prop == b"Tags":
                continue
            if prop in (b"FlipbookSizeX", b"FlipbookSizeY"):
                grids[prop] = interleaved(values, count)
                if len(grids) == 2:
                    text = [f"{x}x{y}".encode() for x, y in zip(*[grids[k] for k in sorted(grids)])]
                    prop, kind, values = b"FlipbookIncompatible", 1, strings(text)
                else:
                    continue
            elif prop == b"FlipbookIncompatible":
                continue
            elif kind == 0x22:
                if prop not in (b"TextureContent", b"MeshContent"):
                    continue
                values = strings(content_uris(values, count))
                kind = 1
                prop = CONTENT.get((prop, owner), b"Texture" if prop == b"TextureContent" else b"MeshId")
            body = struct.pack("<II", index, len(prop)) + prop + bytes([kind]) + values
        out += name + struct.pack("<III", 0, len(body), reserved) + body
        if name[:3] == b"END":
            break
    open(target, "wb").write(out)


main(sys.argv[1], sys.argv[2])
