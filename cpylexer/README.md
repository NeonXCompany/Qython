# cpylexer: lexer resmi CPython yang ditulis ulang ke Objective-Quartz

Port setia dari lexer CPython (`Parser/lexer/*.c` + `Parser/token.c`, versi dev dengan t-string dan `??`).
Dipakai Qython sebagai tokenizer-nya (lewat adaptor `../lexer.obh`), jadi Qython membaca kode dengan aturan lexer yang sama
dengan Python: indentasi, angka, string, f-string, pesan galat.

## Pemetaan berkas

| Sumber CPython (`orig/`) | Port | Isi |
|---|---|---|
| `Grammar/Tokens`, `Parser/token.c` | `pytokens.obh` (**dihasilkan** oleh `gen_tokens.py`) | 71 token, nama token, operator 1/2/3 karakter |
| `lexer/state.c`, `lexer/layout.c` | `lexer.obh` | tumpukan indentasi, INDENT/DEDENT, NEWLINE/NL, penyambung baris, tumpukan f-string |
| `lexer/number.c` | `lexer.obh` (`lx_scan_number`) | angka desimal/hex/oct/biner, `_`, float, eksponen, imaginer, galat literal |
| `lexer/string.c` | `lexer.obh` (`lx_scan_string`, `lx_get_ftstring`, ...) | string, f-string, t-string, bersarang, spesifikasi format, ekspresi debug `=` |
| `lexer/lexer.c` | `lexer.obh` (`lx_get_normal`, `lx_tokenizer_get`) | loop token utama, komentar, type comment, nama, operator, tanda kurung |
| `tokenizer/reader.c`, `decoder.c`, `source.c` (jalur string) | `lexer.obh` (`lx_prepare`, `lx_underflow`, `lx_refill`) | penyiapan sumber (newline, newline implisit), pembacaan per baris |
| `cpylex.obq` | driver | mencetak token (tipe, posisi, offset, level, teks, metadata) |

`goto` di C (`nextline`, `again`, `fraction`, `exponent`, `imaginary`, `emit_middle`) diubah menjadi loop bersarang,
mesin status kecil, dan fungsi bantu, dengan perilaku yang sama.

## Yang tidak dicakup

- **Lapisan I/O CPython:** pembaca file/`readline`, mode interaktif, deteksi encoding/BOM (`decoder.c`). Input selalu string UTF-8
  yang sudah ada di memori (setara `_PyTokenizer_FromUTF8`, juga yang dipakai modul `tokenize`).
- **Validasi identifier Unicode** (`verify_identifier`, butuh database Unicode): identifier non-ASCII diterima apa adanya.
- **Objek exception:** `_PyTokenizer_syntaxerror*` membuat `SyntaxError`; di sini pesan, baris, dan kolom dicatat ke `tok.errmsg/errline/errcol`.
- **Peringatan** (`SyntaxWarning` untuk angka yang menempel keyword, escape tidak valid): dihitung (`tok.warns`) tetapi tidak dilaporkan.
- Kolom galat dihitung dalam byte, bukan karakter.

## Memakai

```bash
qua compile cpylex.obq -o cpylex
./cpylex [--extra] [--type-comments] [--keep-newline|--append-newline] [--preserve-crlf] [--incomplete] [--barry] < file.py
```
`--extra` = mode `tokenize` (COMMENT dan NL ikut dikeluarkan). Tiap baris keluaran:
`TIPE baris:kol-baris:kol awal:akhir Llevel [raw] [incomplete] 'teks' [meta='...']`.

Membuat ulang tabel token dari sumber asli: `python3 gen_tokens.py orig/Parser/token.c`.

## Pengujian (semua ada di `tests/`)

| Skrip | Pembanding | Hasil |
|---|---|---|
| `compare_tokenize.py` | `tokenize` Python 3.12 (modul ini memakai tokenizer C resmi) | seluruh pohon stdlib: **574 dari 574** file identik (tipe, teks, posisi) |
| `compare_errors.py` | `compile()` CPython 3.12 (pesan dan baris) | 33 kasus galat cocok |
| `fstring_cases.py` | `tokenize` 3.12 | 41 kasus tepi f-string identik |
| `dev_cases.py` | ditulis tangan, ditinjau terhadap `lexer.c` | 20 kasus: t-string, `??`, `<>`, type comment, mode parser, galat prefix/indentasi/batas |

Catatan perbandingan: posisi INDENT/DEDENT, teks NEWLINE/NL/ENDMARKER, dan akhir token `FSTRING_MIDDLE` untuk `{{`/`}}` tidak
dibandingkan, karena modul `tokenize` 3.12 menyesuaikannya sendiri di lapisan Python-nya.
Fitur yang hanya ada di versi dev (t-string, `??`, petunjuk "perhaps you escaped the end quote?") tidak punya pembanding di 3.12, itulah
alasan `dev_cases.py` ditulis tangan. Keluaran lexer juga dicek identik antara x86_64 dan ARM64 (emulator) pada 60 file stdlib.

## Catatan teknis

Penerjemah Objective-Quartz mengubah `;` di dalam string literal tertentu. Titik koma dalam pesan galat ditulis `\x3b`.
