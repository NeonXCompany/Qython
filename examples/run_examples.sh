#!/bin/bash
# jalankan semua contoh dan bandingkan dengan file .exp (keluaran yang ditulis tangan)
cd "$(dirname "$0")"; Q="$(pwd)/../qython_bin"; pass=0; fail=0
bash 10_ekstensi/build.sh || { echo "GAGAL: build ekstensi"; exit 1; }
run() { # $1 direktori kerja, $2 file program, $3 file harapan
  (cd "$1" && "$Q" "$2" > /tmp/ex.out 2> /tmp/ex.err)
  if diff -q /tmp/ex.out "$1/$3" > /dev/null && [ ! -s /tmp/ex.err ]; then pass=$((pass+1)); echo "  lulus  $1/$2"
  else fail=$((fail+1)); echo "  GAGAL  $1/$2"; diff /tmp/ex.out "$1/$3" | head -6; head -3 /tmp/ex.err; fi
}
for f in [0-9][0-9]_*.qy; do run . "$f" "${f%.qy}.exp"; done
run 09_modul main.qy main.exp
run 10_ekstensi main.qy main.exp
echo "contoh: $pass lulus, $fail gagal"; [ $fail -eq 0 ]
