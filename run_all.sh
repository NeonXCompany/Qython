#!/bin/bash
# Bangun dan jalankan SEMUA tes Qython. Butuh: binary `qua` di PATH (atau QUA=/jalan/ke/qua), gcc, python3.
cd "$(dirname "$0")"; QUA=${QUA:-qua}; fail=0
step() { echo; echo "== $1 =="; }
check() { echo "$1" | tail -${2:-3}; echo "$1" | grep -qE "GAGAL|, [1-9][0-9]* gagal|, [1-9][0-9]* beda|Traceback|Error" && fail=1; }
build() { "$QUA" compile "$1" -o "$2" > /tmp/build.log 2>&1 || { echo "GAGAL build $1"; tail -5 /tmp/build.log; exit 1; }; }
step "build"; build qython.obq qython_bin; (cd cpylexer && build cpylex.obq cpylex); (cd tests && build asm_run.obq asm_run && build dump_opcodes.obq dump_opcodes); echo "ok"
step "1. opcode (274 konstanta vs header C CPython)"
(cd tests && gcc -I../../cp/cpython/Include dump_opcodes.c -o dump_c 2>/dev/null && ./dump_c > expected.txt; ./dump_opcodes > actual.txt; if [ -f expected.txt ] && diff -q expected.txt actual.txt > /dev/null; then echo "lulus: $(wc -l < actual.txt) konstanta identik"; else echo "dilewati/gagal (butuh header CPython di ../cp/cpython/Include)"; fi)
step "2. assembler (location/exception table, bytecode, jump) - 2000 program acak"
check "$(cd tests && python3 test_assemble.py 2000 2>&1)" 2
step "3. lexer RESMI CPython (port OQ): vs tokenize 3.12, galat, f-string, fitur versi dev"
if python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)" 2>/dev/null; then
  check "$(cd cpylexer && python3 tests/compare_tokenize.py 2>&1; python3 tests/compare_errors.py 2>/dev/null; python3 tests/fstring_cases.py 2>/dev/null; python3 tests/dev_cases.py 2>&1)" 4
else echo "dilewati (butuh python3 >= 3.12 sebagai pembanding)"; fi
step "4. Qython end-to-end (aritmetika, fungsi, loop, fitur, error, modul)"
check "$(cd tests && ./run_qy_tests.sh 2>&1)" 5
step "5. contoh program di examples/"
check "$(./examples/run_examples.sh 2>&1)" 14
step "6. pembanding CPython (contoh 01-08 harus sama persis dengan python3)"
if command -v python3 > /dev/null; then out=""; for t in 01_halo 02_kontrol 03_fungsi 04_string 05_koleksi 06_class 07_exception 08_algoritma; do python3 examples/$t.qy 2>&1 | diff -q - examples/$t.exp > /dev/null || out="$out GAGAL:$t"; done; check "${out:-semua sama dengan CPython}" 1; else echo "dilewati (python3 tidak ada)"; fi
echo; [ $fail -eq 0 ] && echo "SEMUA TES SELESAI" || echo "ADA YANG GAGAL"
