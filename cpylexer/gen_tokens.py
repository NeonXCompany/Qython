#!/usr/bin/env python3
"""Menghasilkan pytokens.obh dari Parser/token.c resmi CPython:
konstanta token (TK_*), nama token, dan fungsi operator 1/2/3 karakter. Tidak ada angka yang diketik manual."""
import re, sys
src = open(sys.argv[1] if len(sys.argv) > 1 else "orig/Parser/token.c").read()
names = re.findall(r'^\s*"([^"]+)",\s*$', src.split("_PyParser_TokenNames[]")[1].split("};")[0], re.M)
names = [n.strip("<>") for n in names]
out = ["\\\\ DIHASILKAN oleh gen_tokens.py dari Parser/token.c CPython. Jangan diedit manual.", ""]
for i, n in enumerate(names):
    out += [f"const var TK_{n} = {i}", f"set(TK_{n} == i64) = true"]
out += ["", "func(tok_name(i64 t)) -> strings:", "  when t:"]
for i, n in enumerate(names):
    out += [f"    is {i}:", f'      return "{n}"']
out += ['    else:', '      return "?"', "  end", "end", ""]

def body(fn):
    m = re.search(r"\n" + fn + r"\(.*?\n}\n", src, re.S)
    return m.group(0)
# 1 karakter
one = re.findall(r"case '(.)': return (\w+);", body("_PyToken_OneChar"))
out += ["func(tok_one(i64 c)) -> i64:"]
for ch, nm in one:
    out += [f"  if c == '{ch}':", f"    return TK_{nm}", "  end"]
out += ["  return TK_OP", "end", ""]
# 2 karakter
two = []; c1 = None
for line in body("_PyToken_TwoChars").split("\n"):
    m = re.match(r"^    case '(.)':", line)
    if m: c1 = m.group(1)
    m = re.match(r"^        case '(.)': return (.+);", line)
    if m: two.append((c1, m.group(1), m.group(2)))
out += ["func(tok_two(i64 c1, i64 c2, i64 barry)) -> i64:"]
for a, b, r in two:
    if "BARRY_AS_BDFL" in r:
        nm = re.search(r"\? (\w+) :", r).group(1)
        out += [f"  if c1 == '{a}' and c2 == '{b}':", "    if barry != 0:", f"      return TK_{nm}", "    end", "    return TK_OP", "  end"]
    else:
        out += [f"  if c1 == '{a}' and c2 == '{b}':", f"    return TK_{r}", "  end"]
out += ["  return TK_OP", "end", ""]
# 3 karakter
three = []; c1 = c2 = None
for line in body("_PyToken_ThreeChars").split("\n"):
    m = re.match(r"^    case '(.)':", line)
    if m: c1 = m.group(1)
    m = re.match(r"^        case '(.)':", line)
    if m: c2 = m.group(1)
    m = re.match(r"^            case '(.)': return (\w+);", line)
    if m: three.append((c1, c2, m.group(1), m.group(2)))
out += ["func(tok_three(i64 c1, i64 c2, i64 c3)) -> i64:"]
for a, b, c, r in three:
    out += [f"  if c1 == '{a}' and c2 == '{b}' and c3 == '{c}':", f"    return TK_{r}", "  end"]
out += ["  return TK_OP", "end"]
open("pytokens.obh", "w").write("\n".join(out) + "\n")
print(f"{len(names)} token, {len(one)} satu-karakter, {len(two)} dua-karakter, {len(three)} tiga-karakter")
