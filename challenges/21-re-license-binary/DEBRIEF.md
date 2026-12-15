# Debrief — Reverse Engineering Pemeriksa Lisensi

## Teknik

Binary ter-strip menghilangkan nama simbol, tetapi string error dan instruksi tetap ada.
Dengan membaca `main` di disassembler, terlihat panjang target (24) dan operasi `xor eax,0x5a`
sebelum perbandingan dengan tabel di `.rodata`. Membalik operasi XOR identik (involutif)
langsung memulihkan kode lisensi.

## Pelajaran

- Obfuscation statis bukan kontrol keamanan.
- Stripping hanya menaikkan biaya analisis, bukan mencegahnya.
- Lisensi yang baik menggunakan verifikasi tanda tangan asimetris sehingga klien tidak
  menyimpan rahasia yang bisa diekstrak.

## Mitigasi

- Terapkan signed license dengan kunci publik tertanam dan kunci privat di server.
- Tambahkan pemeriksaan integritas dan rotasi kunci.
