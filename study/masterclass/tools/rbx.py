"""Full reader for Studio binary files (.rbxm / .rbxl). Keeps every property, attribute and script.

root = load(path) -> list of Inst. Inst: .cls .name .props (dict) .attrs (dict) .children .parent .path()
Nothing in the file is executed.
"""
import os
import struct
import sys

import zstandard

sys.setrecursionlimit(10000)


def lz4(data, size):
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        tok = data[i]; i += 1
        ln = tok >> 4
        if ln == 15:
            while True:
                e = data[i]; i += 1; ln += e
                if e != 255: break
        out += data[i:i + ln]; i += ln
        if i >= n: break
        off = data[i] | data[i + 1] << 8; i += 2
        m = tok & 15
        if m == 15:
            while True:
                e = data[i]; i += 1; m += e
                if e != 255: break
        s = len(out) - off
        m += 4
        if off >= m:
            out += out[s:s + m]
        else:
            for k in range(m): out.append(out[s + k])
    return bytes(out)


def u32s(d, n):
    return [d[i] << 24 | d[n + i] << 16 | d[2 * n + i] << 8 | d[3 * n + i] for i in range(n)]


def i32s(d, n):
    return [(v >> 1) ^ -(v & 1) for v in u32s(d, n)]


def f32s(d, n):
    out = []
    for v in u32s(d, n):
        out.append(struct.unpack(">f", struct.pack(">I", (v >> 1) | ((v & 1) << 31)))[0])
    return out


def refs(d, n):
    a = i32s(d, n); t = 0; out = []
    for v in a: t += v; out.append(t)
    return out


def i64s(d, n):
    out = []
    for i in range(n):
        v = 0
        for b in range(8): v = v << 8 | d[b * n + i]
        out.append((v >> 1) ^ -(v & 1))
    return out


class R:
    def __init__(s, d): s.d = d; s.i = 0
    def u8(s): v = s.d[s.i]; s.i += 1; return v
    def u32(s): v = struct.unpack_from("<I", s.d, s.i)[0]; s.i += 4; return v
    def f(s): v = struct.unpack_from("<f", s.d, s.i)[0]; s.i += 4; return v
    def dbl(s): v = struct.unpack_from("<d", s.d, s.i)[0]; s.i += 8; return v
    def raw(s, n): v = s.d[s.i:s.i + n]; s.i += n; return v
    def st(s): return s.raw(s.u32())


ROT = {}
def _build():
    # Roblox's 24 axis-aligned rotation ids: id-1 = 6*xnormal + ynormal
    ax = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1)]
    for i in range(1, 37):
        x, y = ax[(i - 1) // 6], ax[(i - 1) % 6]
        z = (x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0])
        if any(z): ROT[i] = (x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2])
_build()


def cframes(d, n):
    r = R(d); rots = []
    for _ in range(n):
        k = r.u8()
        rots.append(ROT.get(k, (1, 0, 0, 0, 1, 0, 0, 0, 1)) if k else tuple(struct.unpack("<9f", r.raw(36))))
    rest = d[r.i:]
    x, y, z = f32s(rest, n), f32s(rest[4 * n:], n), f32s(rest[8 * n:], n)
    return [(x[i], y[i], z[i]) + rots[i] for i in range(n)], r.i + 12 * n


def txt(b):
    try: return b.decode("utf-8")
    except UnicodeDecodeError: return b


def attrs(b):
    """AttributesSerialize blob -> dict"""
    out = {}
    if not b: return out
    r = R(b if isinstance(b, bytes) else b.encode("utf-8"))
    try:
        for _ in range(r.u32()):
            k = txt(r.st()); t = r.u8()
            if t == 0x02: v = txt(r.st())
            elif t == 0x03: v = bool(r.u8())
            elif t == 0x04: v = struct.unpack("<i", r.raw(4))[0]
            elif t == 0x05: v = r.f()
            elif t == 0x06: v = r.dbl()
            elif t == 0x09: v = ("UDim", r.f(), struct.unpack("<i", r.raw(4))[0])
            elif t == 0x0A: v = ("UDim2", r.f(), r.u32(), r.f(), r.u32())
            elif t == 0x0E: v = ("BrickColor", r.u32())
            elif t == 0x0F: v = ("Color3", r.f(), r.f(), r.f())
            elif t == 0x10: v = ("V2", r.f(), r.f())
            elif t == 0x11: v = ("V3", r.f(), r.f(), r.f())
            elif t == 0x14:
                p = (r.f(), r.f(), r.f()); k2 = r.u8()
                v = ("CF",) + p + (ROT.get(k2, ()) if k2 else tuple(struct.unpack("<9f", r.raw(36))))
            elif t == 0x15: e = txt(r.st()); v = ("Enum", e, r.u32())
            elif t == 0x17:
                n = r.u32(); v = []
                for _ in range(n):
                    env, tm, val = r.f(), r.f(), r.f(); v.append((tm, val, env))
            elif t == 0x19:
                n = r.u32(); v = []
                for _ in range(n):
                    env, tm = r.f(), r.f(); v.append((tm, r.f(), r.f(), r.f()))
            elif t == 0x1B: v = (r.f(), r.f())
            elif t == 0x1C: v = ("Rect", r.f(), r.f(), r.f(), r.f())
            elif t == 0x21:
                w, s = struct.unpack("<HB", r.raw(3)); v = ("Font", txt(r.st()), w, s, txt(r.st()))
            else: out["?" + str(k)] = t; break
            out[k] = v
    except Exception as e:
        out["_err"] = repr(e)
    return out


class Inst:
    __slots__ = ("cls", "name", "props", "children", "parent", "ref", "_a")
    def __init__(s, cls, ref): s.cls = cls; s.name = cls; s.props = {}; s.children = []; s.parent = None; s.ref = ref; s._a = None
    @property
    def attrs(s):
        if s._a is None: s._a = attrs(s.props.get("AttributesSerialize") or b"")
        return s._a
    def path(s):
        p = []; x = s
        while x is not None: p.append(str(x.name)); x = x.parent
        return "/".join(reversed(p))
    def walk(s):
        yield s
        for c in s.children: yield from c.walk()
    def find(s, name):
        for c in s.children:
            if c.name == name: return c
    def up(s, *cls):
        x = s.parent
        while x is not None and x.cls not in cls: x = x.parent
        return x


TYPES = {}  # (class, property) -> type id, for the writer


def decode(t, d, n, shared):
    if t == 0x01:
        r = R(d); return [txt(r.st()) for _ in range(n)]
    if t == 0x02: return [bool(b) for b in d[:n]]
    if t == 0x03: return i32s(d, n)
    if t == 0x04: return f32s(d, n)
    if t == 0x05: return list(struct.unpack("<%dd" % n, d[:8 * n]))
    if t == 0x06: return list(zip(f32s(d, n), i32s(d[4 * n:], n)))
    if t == 0x07:
        return list(zip(f32s(d, n), f32s(d[4 * n:], n), i32s(d[8 * n:], n), i32s(d[12 * n:], n)))
    if t in (0x09, 0x0A): return list(d[:n])
    if t in (0x0B, 0x12): return u32s(d, n)
    if t in (0x0C, 0x0E): return list(zip(f32s(d, n), f32s(d[4 * n:], n), f32s(d[8 * n:], n)))
    if t == 0x0D: return list(zip(f32s(d, n), f32s(d[4 * n:], n)))
    if t == 0x10: return cframes(d, n)[0]
    if t == 0x13: return refs(d, n)
    if t == 0x15:
        r = R(d); out = []
        for _ in range(n):
            out.append([(r.f(), r.f(), r.f()) for _ in range(r.u32())])
        return out
    if t == 0x16:
        r = R(d); out = []
        for _ in range(n):
            k = []
            for _ in range(r.u32()):
                k.append((r.f(), r.f(), r.f(), r.f())); r.f()
            out.append(k)
        return out
    if t == 0x17: return [struct.unpack_from("<2f", d, 8 * i) for i in range(n)]
    if t == 0x1A: return [(d[i] / 255, d[n + i] / 255, d[2 * n + i] / 255) for i in range(n)]
    if t == 0x1B: return i64s(d, n)
    if t == 0x1C: return [shared[i] if i < len(shared) else None for i in u32s(d, n)]
    if t == 0x1F: return None
    if t == 0x21: return i64s(d, n)
    if t == 0x1E:
        cf, used = cframes(d[1:], n); return cf
    if t == 0x22:  # Content: source types, uri strings, refs
        src = i32s(d, n); r = R(d[4 * n:]); uris = [txt(r.st()) for _ in range(r.u32())]
        out = []; j = 0
        for s in src:
            if s == 1: out.append(uris[j]); j += 1
            else: out.append(None)
        return out
    return None


def load(path):
    b = open(path, "rb").read()
    assert b[:8] == b"<roblox!", path
    i = 32
    types = {}; insts = {}; shared = []; roots = []
    while i < len(b):
        name = b[i:i + 4].rstrip(b"\0"); c, u = struct.unpack_from("<II", b, i + 4); i += 16
        if c:
            d = b[i:i + c]; i += c
            d = zstandard.ZstdDecompressor().decompress(d, max_output_size=u) if d[:4] == b"\x28\xb5\x2f\xfd" else lz4(d, u)
        else:
            d = b[i:i + u]; i += u
        if name == b"SSTR":
            r = R(d); r.u32()
            for _ in range(r.u32()): r.raw(16); shared.append(r.st())
        elif name == b"INST":
            r = R(d); ti = r.u32(); cls = txt(r.st()); r.u8(); n = r.u32(); ids = refs(d[r.i:], n)
            types[ti] = ids
            for k in ids: insts[k] = Inst(cls, k)
        elif name == b"PROP":
            r = R(d); ti = r.u32(); pn = txt(r.st()); ids = types[ti]
            if r.i >= len(d): continue
            t = r.u8(); TYPES[(insts[ids[0]].cls if ids else "", pn)] = t
            try: vals = decode(t, d[r.i:], len(ids), shared)
            except Exception as e: vals = None; print("prop", pn, hex(t), e, file=sys.stderr)
            if vals is None: continue
            for k, v in zip(ids, vals): insts[k].props[pn] = v
        elif name == b"PRNT":
            r = R(d); r.u8(); n = r.u32(); ch = refs(d[r.i:], n); pa = refs(d[r.i + 4 * n:], n)
            for c_, p_ in zip(ch, pa):
                x = insts[c_]
                if p_ in insts: x.parent = insts[p_]; insts[p_].children.append(x)
                else: roots.append(x)
        elif name == b"END": break
    for x in insts.values():
        x.name = x.props.get("Name", x.cls)
    return roots, insts


def safe(s): return "".join(c if c.isalnum() or c in "-_." else "_" for c in str(s))[:80]
