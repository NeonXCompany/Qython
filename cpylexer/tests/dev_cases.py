#!/usr/bin/env python3
"""Kasus fitur yang hanya ada di lexer versi dev (t-string, '??', type comment, mode tanpa --extra, galat prefix/indentasi/batas).
Tidak ada pembanding di Python 3.12, jadi ekspektasi ditulis tangan dan ditinjau terhadap logika Parser/lexer/*.c."""
import os, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); BIN = os.path.join(HERE, "..", "cpylex")
LINE = re.compile(r"^(\w+) -?\d+:-?\d+--?\d+:-?\d+ -?\d+:-?\d+ L\d+(?: raw)?(?: incomplete)? \'(.*)\'(?: meta=\'(.*)\')?$")
def run(args, src, keep_done):
    p = subprocess.run([BIN] + args, input=src, capture_output=True)
    out = []
    for ln in p.stdout.decode().split("\n"):
        if ln.startswith("ERRORTOKEN") or ln.startswith("ENDMARKER") or not ln:
            continue
        if ln.startswith("ERROR"):
            msg = ln.split(": ", 1)[1] if ": " in ln else ""
            if msg: out.append(msg)
            if keep_done: out.append("done=" + ln.split("done=")[1].split(":")[0])
            continue
        meta = None
        if " meta='" in ln:
            ln, meta = ln.rsplit(" meta='", 1); meta = meta[:-1]
        m = re.match(r"^(\w+) -?\d+:-?\d+--?\d+:-?\d+ -?\d+:-?\d+ L\d+(?: raw)?(?: incomplete)? '(.*)'$", ln)
        if m:
            out.append(m.group(1) + ("[" + m.group(2) + "]" if m.group(2) != "<none>" else "") + ("{" + meta + "}" if meta else ""))
    return out
CASES = [
 ("t-string + meta", ["--extra"], b't"hi {name} {a:>5} {b!r} {c=}"\n',
  ['TSTRING_START[t"]', "TSTRING_MIDDLE[hi ]", "LBRACE[{]", "NAME[name]", "RBRACE[}]{name}", "TSTRING_MIDDLE[ ]", "LBRACE[{]", "NAME[a]", "COLON[:]{a}", "TSTRING_MIDDLE[>5]", "RBRACE[}]", "TSTRING_MIDDLE[ ]", "LBRACE[{]", "NAME[b]", "EXCLAMATION[!]{b}", "NAME[r]", "RBRACE[}]", "TSTRING_MIDDLE[ ]", "LBRACE[{]", "NAME[c]", "EQUAL[=]", "RBRACE[}]{c=}", 'TSTRING_END["]', "NEWLINE[]"]),
 ("?? (COALESCE) dan <> tanpa --barry", [], b"a ?? b <> c\n", ["NAME[a]", "COALESCE[??]", "NAME[b]", "LESS[<]", "GREATER[>]", "NAME[c]", "NEWLINE[]"]),
 ("<> dengan --barry", ["--barry"], b"a <> b\n", ["NAME[a]", "NOTEQUAL[<>]", "NAME[b]", "NEWLINE[]"]),
 ("type comment", ["--type-comments"], b"x = 1  # type: int\ny = 2  # type: ignore\nz = 3  # type: ignore[attr]\n",
  ["NAME[x]", "EQUAL[=]", "NUMBER[1]", "TYPE_COMMENT[int]", "NEWLINE[]", "NAME[y]", "EQUAL[=]", "NUMBER[2]", "TYPE_IGNORE[]", "NEWLINE[]", "NAME[z]", "EQUAL[=]", "NUMBER[3]", "TYPE_IGNORE[[attr]]", "NEWLINE[]"]),
 ("mode parser: komentar dan baris kosong dibuang", [], b"# c\n\nx = 1\n\n", ["NAME[x]", "EQUAL[=]", "NUMBER[1]", "NEWLINE[]"]),
 ("tanpa newline akhir + --keep-newline: tidak ada NEWLINE", ["--keep-newline"], b"x = 1", ["NAME[x]", "EQUAL[=]", "NUMBER[1]"]),
 ("tanpa newline akhir (default): NEWLINE implisit", [], b"x = 1", ["NAME[x]", "EQUAL[=]", "NUMBER[1]", "NEWLINE[]"]),
 ("string triple tak tertutup + --incomplete", ["--incomplete"], b'x = """abc', ["NAME[x]", "EQUAL[=]", "STRING", "done=30"]),
 ("prefix u+b", [], b'x = ub"a"\n', ["'u' and 'b' prefixes are incompatible"]),
 ("prefix f+b", [], b'x = fb"a"\n', ["'b' and 'f' prefixes are incompatible"]),
 ("prefix u+r", [], b'x = ur"a"\n', ["'u' and 'r' prefixes are incompatible"]),
 ("dedent tidak cocok -> E_DEDENT(21)", [], b"if x:\n    a\n  b\n", ["done=21"]),
 ("tab/spasi tidak konsisten -> E_TABSPACE(18)", [], b"if x:\n\ta\n        b\n", ["done=18"]),
 ("terlalu dalam indentasi (101) -> E_TOODEEP(20)", [], "".join(" " * i + "if x:\n" for i in range(101)).encode() + b" " * 101 + b"pass\n", ["done=20"]),
 ("byte null", [], b"x = 1\0\n", ["source code cannot contain null bytes"]),
 ("karakter non-printable", [], b"x = 1\x01\n", ["invalid non-printable character U+0001"]),
 ("201 kurung bersarang", [], b"(" * 201, ["too many nested parentheses"]),
 ("ekspresi f-string bersarang > 3", [], b'x = f"{x:{y:{z:{w}}}}"\n', ["f-string: expressions nested too deeply"]),
 ("f-string tak ditutup di EOF dalam kurung -> E_EOF(11)", [], b'x = f"abc {x\n', ["done=11"]),
 ("garis lanjutan di EOF -> E_EOF(11)", [], b"x = 1 \\", ["done=11"]),
]
bad = 0
for name, args, src, exp in CASES:
    got = run(args, src, any(e.startswith("done=") for e in exp))
    if got[-len(exp):] != exp:
        bad += 1; print(f"  BEDA {name}:\n     harapan: {exp}\n     hasil  : {got}")
print(f"kasus versi dev: {len(CASES) - bad} cocok, {bad} beda dari {len(CASES)}")
