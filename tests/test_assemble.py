"""Uji assemble.obh. Pembanding: dekoder CPython asli (co_positions, dis._parse_exception_table)
untuk location table dan exception table; invarian semantik untuk bytecode dan jump."""
import random, subprocess, sys, types, dis
QUA = "/home/claude/qua"
HERE = "/home/claude/qython/tests"
def ids():
    d = {}
    import re
    for f in ("opcode_ids.h",):
        for l in open("/home/claude/cp/cpython/Include/" + f):
            m = re.match(r'#define\s+([A-Z_0-9]+)\s+(\d+)\s*$', l)
            if m: d[m.group(1)] = int(m.group(2))
    return d
OP = ids()
CACHES = {"LOAD_GLOBAL":4,"LOAD_ATTR":5,"BINARY_OP":5,"STORE_ATTR":4,"CALL":3,"CALL_KW":3,"TO_BOOL":3,
 "COMPARE_OP":1,"CONTAINS_OP":1,"FOR_ITER":1,"SEND":1,"STORE_SUBSCR":1,"UNPACK_SEQUENCE":1,"LOAD_SUPER_ATTR":1,
 "JUMP_BACKWARD":1,"POP_JUMP_IF_FALSE":1,"POP_JUMP_IF_NONE":1,"POP_JUMP_IF_NOT_NONE":1,"POP_JUMP_IF_TRUE":1}
CACHE_BY_ID = {OP[k]: v for k, v in CACHES.items()}
NOLOC = (-1,-1,-1,-1); NEXT = (-2,-2,-2,-2)
PLAIN = ["NOP","LOAD_CONST","LOAD_FAST","LOAD_GLOBAL","LOAD_ATTR","BINARY_OP","CALL","COMPARE_OP","STORE_SUBSCR","TO_BOOL","RETURN_VALUE","RAISE_VARARGS","RERAISE","CALL_KW"]
FWD = ["POP_JUMP_IF_FALSE","POP_JUMP_IF_TRUE","POP_JUMP_IF_NONE","POP_JUMP_IF_NOT_NONE","FOR_ITER","JUMP_FORWARD"]

def rand_loc(rng, prev_line):
    k = rng.random()
    if k < 0.08: return NOLOC
    if k < 0.16: return NEXT
    line = max(1, prev_line + rng.choice([0,0,0,1,1,2,3,-1,-5,40]))
    if k < 0.28:  # tanpa kolom
        return (line, line, -1, -1) if rng.random() < .7 else (line, -1, -1, -1)
    if k < 0.40:  # multi-baris
        return (line, line + rng.randint(1,5), rng.randint(0,200), rng.randint(0,200))
    col = rng.choice([rng.randint(0,79), rng.randint(0,127), rng.randint(0,400)])
    end = col + rng.choice([0,1,5,15,16,30,rng.randint(0,300)])
    return (line, line, col, end)

def gen(rng):
    n = rng.randint(1, 40)
    ops = []
    for i in range(n):
        r = rng.random()
        if r < .55: name = rng.choice(PLAIN)
        elif r < .8: name = rng.choice(FWD)
        elif r < .9: name = rng.choice(["JUMP","JUMP_NO_INTERRUPT"])
        else: name = "JUMP_BACKWARD"
        ops.append(name)
    ins = []
    line = rng.randint(1, 50)
    for i, name in enumerate(ops):
        loc = rand_loc(rng, line)
        if loc[0] > 0: line = loc[0]
        if name in FWD:
            if i == n - 1: name = "NOP"; arg = 0
            else: arg = rng.randint(i + 1, n - 1)
        elif name == "JUMP_BACKWARD": arg = rng.randint(0, i)
        elif name in ("JUMP", "JUMP_NO_INTERRUPT"): arg = rng.randint(0, n - 1)
        elif name == "NOP": arg = 0
        else: arg = rng.choice([0,5,200,255,256,300,65535,65536,70000,16777215,16777216,3000000,100000000])
        ins.append(dict(name=name, op=OP[name], arg=arg, loc=loc, h=None))
    # NEXT_LOCATION pada instruksi terakhir tidak valid kecuali terminator
    last = ins[-1]
    if last["loc"] == NEXT and last["name"] not in ("RETURN_VALUE","RAISE_VARARGS","RERAISE","JUMP","JUMP_NO_INTERRUPT","JUMP_FORWARD","JUMP_BACKWARD"):
        last["loc"] = NOLOC
    # exception handler: rentang kontigu dengan label yang sama
    i = 0
    while i < n:
        if rng.random() < .35:
            ln = rng.randint(1, min(6, n - i)); lab = rng.randint(0, n - 1)
            la = rng.randint(0, 1); h = (lab, rng.randint(1 + la, 20), la)
            for j in range(i, i + ln): ins[j]["h"] = h
            i += ln
        else: i += 1
    # handler yang sama harus punya depth/lasti sama
    seen = {}
    for x in ins:
        if x["h"]:
            x["h"] = seen.setdefault(x["h"][0], x["h"])
    return ins

def size(x):
    a = x["arg"]
    return (a > 0xFFFFFF) + (a > 0xFFFF) + (a > 0xFF) + 1 + CACHE_BY_ID.get(x["op"], 0)

def run(ins, first):
    lines = [str(len(ins)), str(first)]
    for x in ins:
        h = x["h"] or (-1, 0, 0)
        lines.append(" ".join(map(str, [x["op"], x["arg"], *x["loc"], *h, 0, 0])))
    p = subprocess.run([HERE + "/asm_run"], input="\n".join(lines) + "\n", capture_output=True, text=True)
    if p.returncode != 0: raise RuntimeError(p.stdout + p.stderr)
    out = p.stdout.rstrip("\n").split("\n")
    nums = lambda s: [int(v) for v in s.split()]
    return bytes(nums(out[0])), bytes(nums(out[1])), bytes(nums(out[2])), [tuple(nums(l)) for l in out[3:]]

def check_case(ins, first, seed):
    code, lnt, ext, res = run(ins, first)
    n = len(ins)
    # --- ukuran/offset ---
    sizes = [size(x) for x in ins]
    # jump bisa mengubah ukuran; hitung ulang dari hasil akhir (arg akhir ada di res)
    fsizes = []
    for x, (op, arg, off) in zip(ins, res):
        fsizes.append((arg > 0xFFFFFF) + (arg > 0xFFFF) + (arg > 0xFF) + 1 + CACHE_BY_ID.get(op, 0))
    offs = [0]
    for s in fsizes: offs.append(offs[-1] + s)
    assert [r[2] for r in res] == offs[:-1], ("offset salah", seed)
    assert len(code) == 2 * offs[-1], ("panjang bytecode", seed)
    # --- decode bytecode: EXTENDED_ARG + cache + invarian jump ---
    pos = 0
    for i, (x, (op, arg, off)) in enumerate(zip(ins, res)):
        ext_arg = 0; k = 0
        while code[pos] == OP["EXTENDED_ARG"] and op != OP["EXTENDED_ARG"]:
            ext_arg = (ext_arg << 8) | code[pos + 1]; pos += 2
        assert code[pos] == op, ("opcode", seed, i)
        assert ((ext_arg << 8) | code[pos + 1]) == arg, ("oparg", seed, i)
        pos += 2
        for _ in range(CACHE_BY_ID.get(op, 0)):
            assert code[pos] == OP["CACHE"] and code[pos + 1] == 0; pos += 2
        if x["name"] in FWD + ["JUMP_BACKWARD","JUMP","JUMP_NO_INTERRUPT"]:
            after = offs[i + 1]
            tgt = offs[x["arg"]]
            if op in (OP["JUMP_BACKWARD"], OP["JUMP_BACKWARD_NO_INTERRUPT"]): assert after - arg == tgt, ("jump mundur", seed, i)
            else: assert after + arg == tgt, ("jump maju", seed, i)
            if x["name"] == "JUMP": assert op == (OP["JUMP_FORWARD"] if x["arg"] > i else OP["JUMP_BACKWARD"])
            if x["name"] == "JUMP_NO_INTERRUPT": assert op == (OP["JUMP_FORWARD"] if x["arg"] > i else OP["JUMP_BACKWARD_NO_INTERRUPT"])
    assert pos == len(code)
    # --- location table lewat dekoder CPython asli ---
    exp = []
    locs = [x["loc"] for x in ins]
    for i in range(n - 1, -1, -1):
        if locs[i] == NEXT:
            term = ins[i]["name"] in ("RETURN_VALUE","RAISE_VARARGS","RERAISE","JUMP","JUMP_NO_INTERRUPT","JUMP_FORWARD","JUMP_BACKWARD")
            locs[i] = NOLOC if term else locs[i + 1]
    for l, s in zip(locs, fsizes):
        if l == NOLOC: pos4 = (None,) * 4
        else:
            ln, eln, c, ec = l
            if c < 0 or ec < 0:
                pos4 = (ln, ln, None, None) if (eln == ln or eln < 0) else (ln, eln, None if c < 0 else c, None if ec < 0 else ec)
            else: pos4 = (ln, eln, c, ec)
        exp += [pos4] * s
    base = (lambda: None).__code__
    co = base.replace(co_code=bytes([OP["NOP"] if False else 9, 0]) * offs[-1], co_linetable=lnt, co_firstlineno=first,
                      co_exceptiontable=ext)
    got = list(co.co_positions())
    assert got == exp, ("location table", seed, got[:6], exp[:6])
    # --- exception table lewat dis._parse_exception_table ---
    exp_ex = []; cur = None; start = 0
    for i, x in enumerate(ins):
        lab = x["h"][0] if x["h"] else -1
        if cur is None or lab != cur[0]:
            if cur is not None and cur[0] >= 0: exp_ex.append((start, offs[i], cur))
            cur = (lab, x["h"]); start = offs[i]
    if cur is not None and cur[0] >= 0: exp_ex.append((start, offs[n], cur))
    want = []
    for s, e, (lab, h) in exp_ex:
        depth = h[1] - 1 - (1 if h[2] else 0)
        want.append((s * 2, e * 2, offs[lab] * 2, depth, bool(h[2])))
    have = [(t.start, t.end, t.target, t.depth, t.lasti) for t in dis._parse_exception_table(co)]
    assert have == want, ("exception table", seed, have[:3], want[:3])

if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    for seed in range(N):
        rng = random.Random(seed)
        ins = gen(rng)
        check_case(ins, rng.randint(1, 100), seed)
    print(f"LULUS: {N} program acak, location table + exception table + bytecode + jump semua cocok")
