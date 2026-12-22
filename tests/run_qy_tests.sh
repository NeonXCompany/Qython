#!/bin/bash
# tes end-to-end: program Qython -> tokenizer -> compiler -> VM; keluaran dibandingkan dengan .exp / .err tulisan tangan
cd "$(dirname "$0")/qy"; pass=0; fail=0
for f in [a-df-z]_*.qy; do b=${f%.qy}
  ../../qython_bin < $f > /tmp/$b.out 2>/tmp/$b.stderr
  if diff -q /tmp/$b.out $b.exp >/dev/null && [ ! -s /tmp/$b.stderr ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "GAGAL: $b"; diff /tmp/$b.out $b.exp | head -6; head -3 /tmp/$b.stderr; fi; done
for f in e*.qy; do b=${f%.qy}
  ../../qython_bin < $f > /dev/null 2>/tmp/$b.stderr; rc=$?
  if [ $rc -eq 1 ] && diff -q /tmp/$b.stderr $b.err >/dev/null; then pass=$((pass+1)); else fail=$((fail+1)); echo "GAGAL: $b (rc=$rc)"; cat /tmp/$b.stderr | head -3; fi; done
cd ../lib
../../qython_bin < main.qy > /tmp/lib_main.out 2>/dev/null && diff -q /tmp/lib_main.out main.exp >/dev/null && pass=$((pass+1)) || { fail=$((fail+1)); echo "GAGAL: lib/main"; }
../../qython_bin < err_nomod.qy >/dev/null 2>/tmp/lib_err.out; diff -q /tmp/lib_err.out err_nomod.err >/dev/null && pass=$((pass+1)) || { fail=$((fail+1)); echo "GAGAL: lib/err_nomod"; }
../../qython_bin main.qy > /tmp/lib_arg.out 2>/dev/null && diff -q /tmp/lib_arg.out main.exp >/dev/null && pass=$((pass+1)) || { fail=$((fail+1)); echo "GAGAL: lib/main (argumen file)"; }
echo "qython: $pass lulus, $fail gagal"
