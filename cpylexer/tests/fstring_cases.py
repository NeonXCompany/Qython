#!/usr/bin/env python3
"""Korpus f-string kasus tepi: port OQ vs tokenize 3.12 (tokenizer C resmi)."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_tokenize as C
CASES = [
 'x = f"hello {name}!"\n', 'x = f"{a}{b}{c}"\n', 'x = f"{{literal}} {x}"\n', 'x = f"{x!r} {y!s} {z!a}"\n',
 'x = f"{x:>10} {y:.2f} {z:{w}.{p}}"\n', 'x = f"{x=} {y = } {z=!r}"\n', 'x = f"{a + b * 2}"\n', 'x = f"{d[\'k\']}"\n',
 "x = f'{d[\"k\"]}'\n", 'x = f"{x if y else z}"\n', 'x = f"{lambda: 1}"\n', 'x = f"{(lambda: 1)()}"\n', 'x = f"{a != b}"\n',
 'x = f"{ {1: 2}[1] }"\n', 'x = f"{[1, 2][0]:d}"\n', 'x = f"""multi\nline {x}\nend"""\n', 'x = f"""{\n  x  # komentar\n}"""\n',
 'x = rf"\\d{x}\\w"\n', 'x = fr"\\d{x}"\n', 'x = F"{x}" + Rf"{y}"\n', 'x = f"{f\'{x}\'}"\n', 'x = f"{f\'{f"{x}"}\'}"\n',
 'x = f"\\{x}"\n', 'x = f"\\N{BULLET} {x}"\n', 'x = f"{x:%Y-%m-%d}"\n', 'x = f"{x:{y:{z}}}"\n', 'x = f"a" f"b{c}" "d"\n',
 'x = f""\n', 'x = f"{x}" if y else f"{z}"\n', 'print(f"{a}", f"{b}", sep="")\n', 'x = f"{x!r:>{w}}"\n', 'x = f"{a:}"\n',
 'x = f"{\'a\' \'b\'}"\n', 'x = f"{x}" \\\n  f"{y}"\n', 'x = (f"{a}"\n     f"{b}")\n', 'x = f"{x:\\n}"\n' if False else 'x = f"{x}"\n',
 'x = f"{3.14:.1f}{2e3}"\n', 'x = f"{a:{b}}}}"\n', 'x = f"{{}}"\n', 'x = f"{x}{{"\n', 'x = f"}}{x}"\n',
]
ok = bad = 0
for i, src in enumerate(CASES):
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f: f.write(src)
    r = C.compare(f.name); os.unlink(f.name)
    if r is None: ok += 1
    else: bad += 1; print(f"  BEDA {src!r}: {r}")
print(f"f-string: {ok} identik dengan tokenize 3.12, {bad} beda dari {len(CASES)} kasus")
