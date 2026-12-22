import re
src = "/home/claude/cp/cpython/Include/"
defs = []
for f in ("opcode_ids.h", "opcode.h"):
    for line in open(src + f):
        m = re.match(r'#define\s+([A-Z_0-9]+)\s+(\d+)\s*$', line)
        if m: defs.append((m.group(1), int(m.group(2))))
seen = set(); uniq = []
for n, v in defs:
    if n not in seen: seen.add(n); uniq.append((n, v))
out = ["\\\\ Qython: tabel opcode, port dari Include/opcode_ids.h dan Include/opcode.h (CPython)",
       "\\\\ File ini dihasilkan oleh gen_opcodes.py, jangan diedit manual", ""]
for n, v in uniq:
    out.append(f"const var {n} = {v}")
    out.append(f"set({n} == int) = true")
open("opcodes.obh", "w").write("\n".join(out) + "\n")
# tes: program OQ cetak semua nama=nilai, C cetak hal yang sama dari header asli
t = ["#include<stdio.h>", "#include<iostream>", "#use(../opcodes.obh)", "int main:"]
for n, v in uniq: t.append(f'  printf/n("{n}" {n})')
t += ["return end"]
open("tests/dump_opcodes.obq", "w").write("\n".join(t) + "\n")
c = ['#include <stdio.h>', '#include "opcode.h"', 'int main(void){']
for n, v in uniq: c.append(f'  printf("{n} %d\\n", {n});')
c += ['  return 0;', '}']
open("tests/dump_opcodes.c", "w").write("\n".join(c) + "\n")
print(len(uniq), "konstanta")
