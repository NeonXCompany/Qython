#!/usr/bin/env python3
"""Bandingkan pesan galat tokenizer port OQ (mode parser, tanpa --extra) dengan compile() CPython 3.12."""
import re, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__)); BIN = os.path.join(HERE, "..", "cpylex")
CASES = [
 'x = "abc', 'x = """abc', 'x = 0x', 'x = 0o9', 'x = 0b12', 'x = 1__0', 'x = 1abc', 'x = 0123', 'x = 1)', 'x = (1]',
 'x = (1,\n 2]', 'x = \x01', 'f"{"', 'f"}"', 'x = 1_', 'x = 1e', 'x = 0b', 'x = 0o', "x = 'abc\ny = 1\n", 'x = 1.5e+',
 'x = 0xg', 'x = 0_7', 'x = 09.5j', 'x = ]', 'x = }', 'a = "x\\"', 'x = 1if 2else 3', 'x = 0x1for 1', 'x = 1_000_', 'x = 12abc',
 "x = f'{x'", 'x = [1, 2)', 'x = {1: 2]',
]
def ours(src):
    p = subprocess.run([BIN], input=src.encode(), capture_output=True)
    m = re.search(rb"ERROR line (\d+) col (-?\d+) done=(\d+): (.*)", p.stdout)
    return (int(m.group(1)), m.group(4).decode()) if m else None
def ref(src):
    try: compile(src, "<s>", "exec")
    except SyntaxError as e: return (e.lineno, e.msg)
    return None
ok = bad = 0
for s in CASES:
    a, b = ours(s), ref(s)
    if a is None and b is None: ok += 1; continue           # keduanya tidak galat di tahap tokenizer
    if b is not None and a is not None and a[1] == b[1] and a[0] == b[0]: ok += 1; continue
    if b is not None and a is not None and a[0] == b[0] and a[1] == b[1] + "; perhaps you escaped the end quote?": ok += 1; continue   # petunjuk baru di versi dev
    bad += 1; print(f"  BEDA {s!r}: port={a}  cpython3.12={b}")
print(f"galat tokenizer: {ok} cocok, {bad} beda dari {len(CASES)} kasus")
