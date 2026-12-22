#!/usr/bin/env python3
"""Bandingkan token port OQ (cpylex --extra) dengan modul tokenize Python 3.12 (berbasis tokenizer C resmi).
Normalisasi: operator -> OP; posisi byte -> kolom karakter; NEWLINE/NL hanya tipe+awal; INDENT hanya teks;
DEDENT/ENDMARKER hanya tipe; FSTRING_MIDDLE: teks+awal (3.12 menggeser akhir untuk '{{' dan '}}')."""
import io, re, subprocess, sys, tokenize, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(HERE, "..", "cpylex")
NAMES = None
LINE = re.compile(r"^(\w+) (-?\d+):(-?\d+)-(-?\d+):(-?\d+) (-?\d+):(-?\d+) L(\d+)")

def our_tokens(data: bytes):
    p = subprocess.run([BIN, "--extra"], input=data, capture_output=True, timeout=60)
    out = []
    for ln in p.stdout.decode("utf-8", "replace").split("\n"):
        m = LINE.match(ln)
        if m: out.append(m.groups())
        elif ln.startswith("ERROR"): out.append(("ERROR", ln))
    return out, p.returncode

OPS = None
def op_names():
    global OPS
    if OPS is None:
        txt = open(os.path.join(HERE, "..", "pytokens.obh")).read()
        names = re.findall(r'is (\d+):\n      return "(\w+)"', txt)
        d = {int(i): n for i, n in names}
        lo = [i for i, n in d.items() if n == "LPAR"][0]; hi = [i for i, n in d.items() if n == "COALESCE"][0]
        OPS = {d[i] for i in range(lo, hi + 1)}
    return OPS

def compare(path):
    data = open(path, "rb").read()
    if b"\r" in data: return "lewati (CR)"
    text = data.decode("utf-8")
    lines = data.split(b"\n")
    def ccol(row, bcol):
        if bcol < 0: return bcol
        return len(lines[row - 1][:bcol].decode("utf-8", "replace"))
    ours, rc = our_tokens(data)
    try:
        ref = [t for t in tokenize.generate_tokens(io.StringIO(text).readline)]
    except Exception as e:
        return f"lewati (tokenize 3.12 gagal: {type(e).__name__})"
    ops = op_names()
    A = []
    for g in ours:
        if g[0] == "ERROR": return "ERROR dari port: " + g[1]
        name, sl, sc, el, ec, s, e, lvl = g
        sl, sc, el, ec, s, e = int(sl), int(sc), int(el), int(ec), int(s), int(e)
        t = "OP" if name in ops else name
        A.append((t, data[s:e].decode("utf-8", "replace") if s >= 0 else "", (sl, ccol(sl, sc)), (el, ccol(el, ec))))
    B = []
    for tk in ref:
        n = tokenize.tok_name[tk.type]
        if n == "ENCODING": continue
        B.append((n, tk.string, tk.start, tk.end))
    if len(A) != len(B):
        return f"jumlah token beda: port={len(A)} tokenize={len(B)}"
    for i, (a, b) in enumerate(zip(A, B)):
        if a[0] != b[0]: return f"token {i}: tipe {a[0]} != {b[0]} di {b[2]} ({b[1]!r})"
        t = a[0]
        if t in ("ENDMARKER", "DEDENT"): continue
        if t in ("NEWLINE", "NL"):
            if a[2] != b[2]: return f"token {i}: {t} awal {a[2]} != {b[2]}"
            continue
        if t == "INDENT":
            if a[1] != b[1]: return f"token {i}: INDENT teks {a[1]!r} != {b[1]!r}"
            continue
        if a[1] != b[1]: return f"token {i}: teks {a[1]!r} != {b[1]!r} di {b[2]}"
        if a[2] != b[2]: return f"token {i} {t} {b[1]!r}: awal {a[2]} != {b[2]}"
        if t != "FSTRING_MIDDLE" and a[3] != b[3]: return f"token {i} {t} {b[1]!r}: akhir {a[3]} != {b[3]}"
    return None

if __name__ == "__main__":
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(os.path.dirname(os.__file__), "**", "*.py"), recursive=True))
    ok = skip = 0; bad = []
    for f in files:
        r = compare(f)
        if r is None: ok += 1
        elif r.startswith("lewati"): skip += 1
        else: bad.append((f, r))
    print(f"{len(files)} file: {ok} identik dengan tokenize 3.12, {skip} dilewati, {len(bad)} beda")
    for f, r in bad[:15]: print("  ", os.path.basename(f), "->", r)
