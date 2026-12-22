# Qython

Bahasa pemrograman baru yang **mirip Python** (keyword dan sintaks Python), ditulis seluruhnya dengan
[Objective-Quartz](#struktur-proyek) dan dikompilasi menjadi binary native (x86_64 dan ARM64).
Qython **bukan CPython**: ia tidak menjalankan library Python asli. Library tambahan berupa modul `.qy`
atau shared library `.so` yang dibangun dengan C/C++ memakai ABI Qython sendiri (lihat [Ekstensi C/C++](#ekstensi-cc-so)).

```python
class Hewan:
    def __init__(self, nama):
        self.nama = nama
    def sapa(self):
        return f"Halo, saya {self.nama}!"

for n in ["Tom", "Rex"]:
    print(Hewan(n).sapa())
```

## Daftar isi
1. [Memulai](#memulai) · 2. [Keyword](#keyword) · 3. [Tipe data](#tipe-data-dan-literal) · 4. [Operator](#operator) ·
5. [Fungsi bawaan](#fungsi-bawaan) · 6. [Method](#method-bawaan) · 7. [Pernyataan](#pernyataan-dengan-contoh) ·
8. [f-string](#f-string) · 9. [Modul dan paket](#modul-dan-paket) · 10. [Ekstensi C/C++](#ekstensi-cc-so) ·
11. [Contoh program](#contoh-program) · 12. [Pesan error](#pesan-error) · 13. [Batasan](#batasan) ·
14. [Tes](#tes) · 15. [Struktur proyek](#struktur-proyek)

## Memulai

Binary siap pakai ada di `bin/`:

| File | Platform |
|---|---|
| `qython-x86_64` | Linux x86_64 |
| `qython-aarch64` | Linux ARM64 (dinamis, butuh glibc yang cukup baru) |
| `qython-aarch64-static` | Linux ARM64 statis (tanpa dependensi glibc, tetapi **ekstensi `.so` tidak andal**) |

```bash
./qython program.qy          # jalankan file
./qython - < program.qy      # baca dari stdin
./qython --help              # petunjuk;  --version untuk versi
```
Tanpa argumen dan stdin berupa terminal, qython menampilkan petunjuk lalu keluar (tidak menunggu diam-diam).

Build dari sumber (butuh binary `qua` Objective-Quartz, `g++` >= 11):
```bash
qua compile qython.obq -o qython                                                        # x86_64
qua compile qython.obq --arch arm64 --cxx aarch64-linux-gnu-g++ --isa v8a -o qython-aarch64   # ARM64
```

## Keyword

Qython memakai 35 keyword Python yang sama. Status dan contoh:

| Keyword | Status | Contoh |
|---|---|---|
| `True` `False` `None` | didukung | `x = None` |
| `and` `or` `not` | didukung (hubung singkat) | `if a and not b:` |
| `if` `elif` `else` | didukung (+ ekspresi `x if c else y`) | `if n > 0:` |
| `for` `in` | didukung: `range(...)`, list, tuple, string, dict; target `a, b`; `for ... else` | `for k, v in d.items():` |
| `while` | didukung (+ `else`) | `while n > 0:` |
| `break` `continue` | didukung | `if x: break` |
| `pass` | didukung | `class Kosong: pass` |
| `def` `return` | didukung: rekursi, banyak nilai, parameter default, argumen kata kunci | `def f(a, b=2): return a, b` |
| `global` | didukung | `global hitung` |
| `class` | didukung (pewarisan tunggal, `super()`) | `class Anjing(Hewan):` |
| `try` `except` `finally` `as` | didukung | `except ValueError as e:` |
| `raise` | didukung | `raise MyErr("pesan")` |
| `assert` | didukung | `assert x > 0, "harus positif"` |
| `import` `from` `as` | didukung | `from paket import f as g` |
| `is` `is not` `in` `not in` | didukung | `x is None`, `3 not in lst` |
| `lambda` | didukung (tanpa menangkap variabel fungsi luar) | `lambda x, y=1: x + y` |
| `del` | didukung untuk nama, `a[i]`, `d[k]` | `del d["kunci"]` |
| `with` `nonlocal` | **belum** ([kenapa?](#kenapa-ada-batasan)) | |
| `yield` `async` `await` | **belum** ([kenapa?](#kenapa-ada-batasan)) | |

Soft keyword Python (`match`, `case`, `type`, `_`) diperlakukan sebagai nama biasa.

## Tipe data dan literal

| Tipe | Contoh | Catatan |
|---|---|---|
| `int` | `42`, `1_000`, `0xFF`, `0b101`, `0o17` | rentang +-2^52 (~4,5e15); di luar itu `OverflowError` |
| `float` | `3.14`, `1e-3`, `.5` | presisi ganda; dicetak seperti `repr` Python |
| `bool` | `True`, `False` | bertipe sendiri (`True + True` = `2`) |
| `None` | `None` | |
| `str` | `"a"`, `'a'`, `"""banyak baris"""`, `r"\d"` | escape `\n \t \r \\ \' \"`; indeks per byte |
| `list` | `[1, 2, 3]` | bisa diubah |
| `tuple` | `(1, 2)`, `(4,)`, `()` | |
| `dict` | `{"a": 1}` | urutan penyisipan terjaga; kunci: int, str, bool |
| instance / class | `Kucing("Tom")` | lihat bagian class |

## Operator

Dari prioritas terendah ke tertinggi:

| Operator | Keterangan |
|---|---|
| `lambda ...: expr` | fungsi anonim |
| `x if c else y` | ekspresi kondisi |
| `or` | |
| `and` | |
| `not x` | |
| `<` `<=` `==` `!=` `>` `>=` `in` `not in` `is` `is not` | banding berantai didukung: `0 < x < 10` |
| `+` `-` | `+` juga menggabung str/list/tuple |
| `*` `/` `//` `%` | `*` juga mengulang str/list; `/` selalu menghasilkan float |
| `-x` `+x` | unary |
| `**` | menyambung ke kanan: `2 ** 3 ** 2` = 512 |
| `a[i]` `a[i:j]` `a.attr` `f(x, k=v)` | indeks, slice, atribut, panggilan (argumen kata kunci boleh) |
| `[e for x in it if c]` `{k: v for ...}` | comprehension (boleh beberapa `for` dan `if`) |

Beberapa pernyataan sebaris dipisah `;` (`a = 1; b = 2`).

Penugasan: `=`, `+= -= *= /= //= %= **=`, unpack `a, b = b, a`, dan target `obj.attr`, `lst[i]`, `d[k]`.

## Fungsi bawaan

| Fungsi | Keterangan |
|---|---|
| `print(a, b, ...)` | cetak dipisah spasi |
| `len(x)` | panjang str/list/tuple/dict |
| `str(x)` `repr(x)` | ke string |
| `int(x)` `float(x)` `bool(x)` | konversi (`int("12")`, `float("1.5")`) |
| `abs(x)` `round(x[, n])` | `round` mengikuti pembulatan genap |
| `min(...)` `max(...)` `sum(lst)` | boleh satu list atau beberapa argumen |
| `range(a[, b[, step]])` | menghasilkan list |
| `list(x)` `tuple(x)` `sorted(x)` | |
| `chr(n)` `ord(s)` | |
| `sorted(x, key=f, reverse=b)` | stabil; `key` boleh `lambda` |
| `enumerate(x, start=0)` `zip(a, b[, c])` | menghasilkan list (bukan iterator) |
| `any(x)` `all(x)` `reversed(x)` `map(f, x)` `filter(f, x)` | `map`/`filter` menghasilkan list |
| `print(..., sep=" ", end="\n")` | argumen kata kunci `sep` dan `end` |

**Modul `math`** (bawaan, tidak perlu file): `math.sqrt exp log(x[, basis]) sin cos tan tanh floor ceil pow fabs`, konstanta `math.pi` dan `math.e`.
Bisa `import math` atau `from math import sqrt as akar`.

**Modul `time`** (bawaan, native): mengukur waktu dalam detik, milidetik, nanodetik, dan menit.
Keluarannya angka mentah, satuan lain tinggal dihitung:

| Fungsi | Hasil |
|---|---|
| `time.time()` | detik sejak epoch (float) |
| `time.perf_counter()` `time.monotonic()` | detik (float), jam monoton resolusi tinggi, nol di awal program |
| `time.perf_counter_ns()` `time.monotonic_ns()` | nanodetik (int), relatif terhadap awal program |
| `time.process_time()` `time.process_time_ns()` | waktu CPU proses: detik (float) / nanodetik (int) |
| `time.sleep(detik)` | tidur (boleh pecahan, mis. `0.05`) |
| `time.time_ms()` | **ekstensi Qython:** milidetik sejak epoch (int) |
| `time.perf_counter_ms()` | **ekstensi Qython:** milidetik (float) sejak awal program |

```python
import time
mulai = time.perf_counter()
mulai_ns = time.perf_counter_ns()
... # pekerjaan
detik = time.perf_counter() - mulai
ms = detik * 1000                      # milidetik
menit = detik / 60                     # menit
ns = time.perf_counter_ns() - mulai_ns # nanodetik
```
Catatan: karena int Qython dibatasi +-2^52, `time.time_ns()` (nanodetik sejak epoch, ~1,7e18) melempar `OverflowError`;
untuk durasi pakai `perf_counter_ns()`, yang muat sampai ~52 hari sejak program mulai. Contoh: `examples/14_waktu.qy`.

Fungsi `enumerate zip any all reversed map filter sorted` ditulis dalam Qython sendiri (`prelude.qy`) dan dikompilasi di depan program Anda.

Class exception bawaan: `Exception`, `ValueError`, `TypeError`, `ZeroDivisionError`, `IndexError`, `KeyError`,
`NameError`, `AttributeError`, `RuntimeError`, `RecursionError`, `AssertionError`, `OverflowError`.

Banding tuple/list bekerja leksikografis, jadi `sorted(data, key=lambda s: (s[1], s[0]))` dan `max([(1, 5), (1, 7)])` valid.

## Method bawaan

- **str**: `upper() lower() strip() split([sep]) join(iterable) replace(a, b) startswith(s) endswith(s) find(s)`
- **list**: `append(x) pop([i]) extend(it) insert(i, x) index(x) count(x) sort() reverse()`
- **dict**: `get(k[, default]) keys() values() items() pop(k[, default])` (`keys/values/items` mengembalikan list)

## Pernyataan dengan contoh

**Percabangan dan loop** (`examples/02_kontrol.qy`)
```python
for i in range(10):
    if i == 2: continue
    if i == 5: break
    print("i =", i)
while n > 0:
    n -= 3
hasil = "genap" if total % 2 == 0 else "ganjil"
```

**Fungsi** (`examples/03_fungsi.qy`)
```python
def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a

hitung = 0
def tambah():
    global hitung      # tanpa global, penugasan membuat variabel lokal
    hitung += 1
```

**Class dan pewarisan** (`examples/06_class.qy`)
```python
class Hewan:
    def __init__(self, nama):
        self.nama = nama
    def suara(self):
        return "..."

class Kucing(Hewan):
    def __init__(self, nama):
        super().__init__(nama)
        self.mainan = []
    def suara(self):
        return "meong"
```
Di dalam `class` hanya `def` dan `pass` yang boleh. Metode dipanggil `obj.metode(args)`, atribut dibaca/ditulis `obj.x`.

**Exception** (`examples/07_exception.qy`)
```python
class SaldoKurang(Exception):
    pass

try:
    raise SaldoKurang("saldo kurang")
except (ValueError, SaldoKurang) as e:
    print("galat:", e)
finally:
    print("selesai")
```
Exception yang tidak tertangkap dicetak ke stderr sebagai `NamaError: pesan` dan program keluar dengan kode 1.

## f-string

```python
print(f"{nama} berumur {umur + 1} tahun")
print(f"{3.14159:.2f} | {42:>6} | {'kiri':<6}| {7:03d}")   # 3.14 |     42 | kiri  | 007
```
Spesifikasi format: `[[isi]rata][0][lebar][.presisi][tipe]` dengan rata `<` `>` `^` dan tipe `f` `d` `x` `s`.

## Modul dan paket

```
proyek/
  main.qy
  matematika.qy            # import matematika
  hewan/
    __init__.qy            # dijalankan saat `import hewan`
    kucing.qy              # import hewan.kucing
```
```python
import matematika                       # matematika.luas_lingkaran(2)
import hewan.kucing as hk               # hk.Kucing("Tom")
from matematika import rata_rata as avg
```
- Pencarian: direktori skrip, `.`, `qython_modules/`, dan direktori di variabel lingkungan `QYPATH` (dipisah `:`).
  Per direktori dicoba `nama.qy`, `nama/__init__.qy`, lalu `nama.so`.
- Modul dijalankan sekali, saat `import` pertama. Modul punya namespace sendiri.
- `import` hanya boleh di tingkat modul (bukan di dalam fungsi). Atribut modul hanya bisa dibaca (`m.x`).

Contoh lengkap: `examples/09_modul/`.

## Ekstensi C/C++ (.so)

Karena Qython bukan CPython, ekstensi memakai ABI sederhana milik Qython (`include/qython.h`), bukan C-API CPython.
Ekstensi mengekspor satu fungsi `qy_module_init` yang mengembalikan daftar fungsinya:

```c
#include "qython.h"
static qy_int kuadrat(const qy_int* a, int n) { return a[0] * a[0]; }
static const QyFunc funcs[] = { {"kuadrat", kuadrat, 1}, {0, 0, 0} };   // nama, fungsi, jumlah argumen (-1 = bebas)
const QyFunc* qy_module_init(const QyHost* host) { return funcs; }
```
```bash
gcc -shared -fPIC -Iinclude statistik.c -o statistik.so      # C++: g++ ... dan bungkus init dengan extern "C"
```
```python
import statistik
print(statistik.kuadrat(12))      # 144
```
- Semua nilai berupa `int64`. Untuk string, simpan `host` dari `qy_module_init` lalu pakai `host->str_get(nilai)`
  (baca) dan `host->str_new("teks")` (buat). Contoh: `kapital` dan `ulang` di `examples/10_ekstensi/statistik.c`.
- Jumlah argumen yang salah menghasilkan `TypeError`. Ekstensi dimuat saat compile, jadi file `.so` harus sudah ada.
- Hanya int dan string yang bisa melewati batas ini (belum float/list).
- Jangan pakai binary statis (`-static`) bila butuh ekstensi, karena `dlopen` pada binary statis tidak andal.

Contoh lengkap C dan C++: `examples/10_ekstensi/` (`build.sh` membangun kedua `.so`).

## Contoh program

Semua ada di `examples/`, masing-masing punya file `.exp` berisi keluaran yang diharapkan (ditulis tangan):

| File | Isi |
|---|---|
| `01_halo.qy` | variabel, angka, float, bool, f-string |
| `02_kontrol.qy` | if/elif/else, for, while, break, continue |
| `03_fungsi.qy` | fungsi, rekursi, `global`, banyak nilai balik |
| `04_string.qy` | method string, slicing, f-string berformat |
| `05_koleksi.qy` | list, tuple, dict, for-in, unpack, matriks |
| `06_class.qy` | class, pewarisan, `super()` |
| `07_exception.qy` | try/except/finally, raise, exception sendiri, assert |
| `08_algoritma.qy` | gcd, bilangan prima, bubble sort, balik string, biner, FizzBuzz |
| `09_modul/` | modul, paket dengan `__init__.qy`, alias |
| `10_ekstensi/` | ekstensi C dan C++ (`.so`) |
| `11_urut_array.qy` | bubble, selection, insertion, merge, quick, counting sort + pencarian biner + `sorted(key=...)` |
| `12_machine_learning.qy` | regresi linear, regresi logistik, k-means, jaringan saraf 2-4-1 untuk XOR (tanpa library) |
| `14_waktu.qy` | modul `time`: durasi dalam detik, milidetik, nanodetik, menit; `sleep` |
| `13_fitur_baru.qy` | comprehension, lambda, parameter default, kwargs, `math`, `enumerate/zip/map/filter`, `for-else`, `del` |

Jalankan semuanya: `examples/run_examples.sh`.

## Pesan error

| Jenis | Contoh keluaran (stderr, kode keluar 1) |
|---|---|
| Sintaks | `SyntaxError: ekspresi tidak valid: '=' (baris 1)` |
| Lexer (pesan resmi CPython) | `SyntaxError: unterminated string literal (detected at line 1) (baris 1)`, `'(' was never closed`, `invalid decimal literal`, `unindent does not match any outer indentation level` |
| Runtime tak tertangkap | `ZeroDivisionError: integer division or modulo by zero` |
| Nama tak ada | `NameError: name 'zzz' is not defined` |
| Modul tak ada | `RuntimeError: ModuleNotFoundError: tidak ada modul 'nonexist'` |

Belum ada traceback bertingkat dan nomor baris untuk error runtime.

## Batasan

Qython sengaja tidak mencoba menjadi CPython penuh (alasannya ada di [Kenapa ada batasan](#kenapa-ada-batasan)).
Yang belum ada:

- **Bahasa:** generator/`yield`, `async/await`, `with`, `nonlocal`, closure (fungsi dalam yang menangkap variabel fungsi luar),
  `def`/`class` bersarang, decorator, `*args`/`**kwargs`, penugasan berantai (`a = b = 1`), `else` pada `try`,
  variabel di level class, `__str__`/operator overloading, `isinstance`/`type`, slice dengan step, format `%` dan `str.format`,
  bilangan kompleks, string bytes, `set`.
- **Scope:** variabel lokal ditentukan saat penugasan pertama muncul di teks fungsi (di Python: oleh seluruh isi fungsi).
  Variabel hasil comprehension "bocor" ke scope sekitarnya.
- **Lambda:** tidak menangkap variabel lokal fungsi luar (variabel itu dibaca sebagai global); parameter default harus literal.
- **Angka:** int dibatasi +-2^52 (bukan bigint); melewatinya melempar `OverflowError`. Step pada `for ... in range(a, b, step)` harus literal.
- **Try:** `return`, `break`, dan `continue` di dalam `try ... finally` tidak menjalankan blok `finally`.
- **Koleksi:** tuple disimpan seperti list (dicetak sebagai tuple); kunci dict float/tuple dibandingkan per identitas;
  `keys()/values()/items()`, `range`, `map`, `filter`, `zip`, `enumerate` mengembalikan list, bukan iterator/view (tidak malas).
- **String:** indeks, panjang, dan slice dihitung per byte, jadi karakter non-ASCII (UTF-8) tidak diperlakukan sebagai satu karakter.
- **Memori:** tidak ada garbage collector; objek (string, float, list) tidak dibebaskan sampai program selesai.
- **Lexer:** t-string (`t"..."`) dikenali lexer tetapi ditolak compiler; identifier Unicode tidak divalidasi; `f"{x=}"` dan `!r` di dalam f-string belum didukung compiler.
- **Modul:** hanya `.qy`, `.so` ABI Qython, serta `math` dan `time` bawaan (`time.time_ns()` tidak tersedia, lihat di atas). Library Python asli (numpy, dll.) tidak didukung.

## Kenapa ada batasan

Pertanyaan wajar: Python punya semuanya, kenapa Qython tidak? Ada empat alasan, dari yang paling mendasar.

1. **Qython ditulis dari nol, bukan salinan CPython.** CPython adalah ratusan ribu baris yang dikembangkan lebih dari 30 tahun.
   Qython sekitar 4200 baris (lexer, compiler, VM, nilai, dan runtime). Tiap fitur harus ditulis, diuji, dan dijaga sendiri. Yang ada sekarang dipilih karena paling
   sering dipakai (dan dibuktikan: contoh `01`-`08` dan `11`-`13` menghasilkan keluaran yang persis sama dengan CPython).
2. **Compiler satu lintasan tanpa AST.** Qython membaca token sekali dan langsung mengeluarkan instruksi. Ini kecil dan cepat,
   tetapi fitur yang butuh *melihat seluruh fungsi dulu* jadi sulit:
   - *closure/`nonlocal`/fungsi bersarang*: harus diketahui sebelum kode fungsi luar selesai variabel mana yang ditangkap fungsi dalam;
   - *scope Python yang persis* (lokal ditentukan oleh seluruh isi fungsi);
   - *`return` di dalam `try/finally`*: `finally` harus disisipkan di setiap jalur keluar, bukan hanya jalur normal;
   - *generator/`yield` dan `async`*: fungsi harus bisa dijeda dan dilanjutkan, artinya frame-nya harus disimpan di heap.
   Semuanya bisa dikerjakan, tetapi butuh tahap analisis tambahan (AST + analisis scope), yaitu perombakan compiler, bukan sekadar menambah baris.
3. **Representasi nilai 64-bit bertag.** Setiap nilai muat di satu `int64` (int, bool, `None`, dan penunjuk ke string/list/dict/objek).
   Ini membuat VM sederhana dan cepat, tetapi artinya int hanya 52 bit (bukan bigint tak terbatas) dan tidak ada garbage collector
   (tidak ada pelacak objek hidup). Bigint dan GC masing-masing proyek tersendiri.
4. **Pilihan sengaja soal library.** Library Python asli (numpy, dll.) bergantung pada C-API CPython: objek `PyObject`, penghitung
   referensi, GIL. Mendukungnya berarti menjadi CPython. Karena itu Qython memakai ABI ekstensi sederhana miliknya sendiri
   (`include/qython.h`), dan library harus dibuat khusus untuk Qython.

Yang paling mudah ditambah berikutnya (tanpa merombak apa pun): `*args`/`**kwargs`, `isinstance`/`type`, `set`, `str.format`/`%`,
slice dengan step, penugasan berantai, `with` sederhana. Yang butuh perombakan: closure/`nonlocal`, `finally` yang benar untuk
`return`/`break`, GC dan bigint, lalu generator/`async`.

## Tes

```bash
./run_all.sh        # QUA=/jalan/ke/qua ./run_all.sh bila `qua` tidak ada di PATH
```
Menjalankan: (1) 274 konstanta opcode vs header C CPython, (2) assembler pada 2000 program acak (dibandingkan dengan dekoder
CPython 3.12 asli), (3) lexer resmi CPython (574 file stdlib vs `tokenize` 3.12, galat vs `compile()`, f-string, fitur dev), (4) tes end-to-end Qython termasuk kasus error, (5) semua contoh di `examples/`,
(6) pembanding CPython: contoh `01`-`08` dijalankan juga oleh `python3` dan keluarannya harus sama dengan `.exp`.
Hasil harapan contoh `01`-`10` ditulis tangan; `11`-`13` dan `tests/qy/k_fitur2` diambil dari CPython (karena angka hasil
pelatihan model tidak bisa dihitung tangan). Satu-satunya perbedaan yang disengaja: `tests/qy/h_rantai` (CPython punya bigint). Contoh dan tes fitur juga diuji pada
binary ARM64 (emulator qemu-user).

## Struktur proyek

| Berkas | Isi |
|---|---|
| `qython.obq` | program utama + definisi struktur runtime |
| `lexer.obh` | adaptor: token lexer resmi CPython -> format token Qython (f-string digabung jadi satu `STRING`) |
| `cpylexer/` | **lexer resmi CPython yang ditulis ulang ke OQ** (lihat `cpylexer/README.md`) |
| `qython.obh` | compiler satu lintasan (token -> instruksi) dan VM tumpukan |
| `values.obh` | nilai bertag 64-bit, operasi runtime, builtin, method, format |
| `prelude.qy`, `gen_prelude.py` | fungsi bawaan yang ditulis dalam Qython; `python3 gen_prelude.py` menyalinnya ke `qython.obq` |
| `opcodes.obh` | 274 opcode CPython (port `opcode_ids.h` dan `opcode.h`) |
| `assemble.obh` | port `Python/assemble.c` CPython (encoding bytecode, location/exception table, jump); diuji terpisah, **belum disambungkan ke VM** |
| `include/qython.h` | ABI ekstensi C/C++ |
| `examples/`, `tests/`, `run_all.sh` | contoh dan tes |

Arsitektur: `sumber .qy` -> lexer resmi CPython (port OQ) -> compiler satu lintasan -> instruksi (nama opcode CPython) -> VM.
VM menjalankan instruksi langsung, jadi hasilnya bukan bytecode CPython. Penulisan ulang ini bukan port baris-per-baris
dari `flowgraph.c`/`symtable.c`/`codegen.c`; hanya `opcode*.h` dan `assemble.c` yang dipindahkan apa adanya.

![Built with Objective Quartz](https://img.shields.io/badge/built%20with-Objective%20Quartz-8A2BE2)
