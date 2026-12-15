# Debrief — Stack Buffer Overflow Klasik

## Alur serangan

Input melebihi buffer 64 byte dan menimpa saved RBP lalu saved RIP. Saat `vuln` kembali,
`ret` melompat ke alamat yang dikendalikan penyerang—di sini fungsi `win` yang sudah ada di
binary (ret2win). Tidak perlu shellcode karena fungsi target sudah tersedia.

## Mengapa mudah di lab

- No PIE: alamat fungsi tetap.
- Tanpa stack canary: overwrite tidak terdeteksi.
- Tanpa batas input: `read` menerima 240 byte ke buffer 64 byte.

## Mitigasi

- Stack protector + PIE + NX + RELRO.
- Fungsi input berbatas dan validasi panjang.
- Jangan menaruh rahasia di environment proses; gunakan mekanisme terpisah.
