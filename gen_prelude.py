#!/usr/bin/env python3
"""Menyalin prelude.qy ke qython.obq (antara penanda PRELUDE-BEGIN dan PRELUDE-END)."""
import re
src = open("prelude.qy").read()
lines = ['// PRELUDE-BEGIN', 'static const std::string g_prelude =']
for ln in src.split("\n")[:-1] if src.endswith("\n") else src.split("\n"):
    esc = ln.replace("\\", "\\\\").replace('"', '\\"')
    lines.append(f'"{esc}\\n"')
lines += [';', '// PRELUDE-END']
q = open("qython.obq").read()
q = re.sub(r"// PRELUDE-BEGIN.*?// PRELUDE-END", lambda m: "\n".join(lines), q, flags=re.S)
open("qython.obq", "w").write(q)
print("prelude disalin:", len(lines) - 4, "baris")
