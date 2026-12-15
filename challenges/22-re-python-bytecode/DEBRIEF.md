# Debrief — Reverse Engineering Bytecode Python

## Teknik

`.pyc` dapat dimuat dengan `marshal.loads` setelah header, lalu ditelusuri dengan `dis` atau
inspeksi `co_consts`/`co_code`. Konstanta besar seperti tuple `_T` langsung terlihat. XOR
dengan konstanta tunggal mudah dibalik.

## Mitigasi

- Bytecode bukan mekanisme keamanan.
- Gunakan verifikasi kriptografis (signed challenge-response) atau server-side validation.
- Lindungi pipeline distribusi agar kode tidak dimodifikasi.
